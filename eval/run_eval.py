"""
Evaluate retrieval quality and answer grounding for the RAG pipeline.

Usage:
    python eval/run_eval.py                  # retrieval metrics only, no API key needed
    python eval/run_eval.py --generate        # also runs the not-found check (needs ANTHROPIC_API_KEY)
    python eval/run_eval.py --generate --faithfulness   # also runs the faithfulness check

Mirrors the app's own retrieval and prompting (same embedding model, ChromaDB,
k=4, and the system prompt used in backend/main.py) so the numbers reflect
what a real user would get, not an idealized setup.
"""

import argparse
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

CHROMA_DIR = str(ROOT / "chroma_db")
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
CLAUDE_MODEL = "claude-haiku-4-5-20251001"
TOP_K = 4
QUESTIONS_PATH = Path(__file__).resolve().parent / "questions.json"
RESULTS_PATH = Path(__file__).resolve().parent / "results.md"

# Mirrors backend/main.py's SYSTEM_PROMPT. Kept as a literal copy (not imported)
# because importing backend.main instantiates AsyncAnthropic at module load time,
# which requires an API key even for the no-key retrieval-only run.
SYSTEM_PROMPT = (
    "You are a research assistant answering questions from a private document knowledge base. "
    "Base your answer only on the provided context. "
    "Cite sources using [1], [2], etc. "
    "If the answer isn't in the context, clearly say so — do not guess."
)

NOT_FOUND_PHRASES = [
    "don't know", "do not know", "couldn't find", "could not find",
    "doesn't contain", "does not contain", "do not contain", "no information",
    "cannot find", "can't find", "not available in", "not mentioned",
    "doesn't mention", "does not mention", "not in the provided",
    "not in the document", "isn't in the context", "is not in the context",
    "unable to find", "no mention of", "cannot answer", "can't answer",
    "unable to answer", "doesn't provide", "does not provide", "do not provide",
]


def get_retriever():
    from langchain_chroma import Chroma
    from langchain_huggingface import HuggingFaceEmbeddings

    embeddings = HuggingFaceEmbeddings(model_name=EMBED_MODEL)
    vectorstore = Chroma(persist_directory=CHROMA_DIR, embedding_function=embeddings)
    return vectorstore.as_retriever(search_kwargs={"k": TOP_K})


def format_context(docs: list) -> str:
    parts = []
    for i, d in enumerate(docs, 1):
        fname = os.path.basename(d.metadata.get("source", "unknown"))
        page = d.metadata.get("page", "?")
        parts.append(f"[{i}] {fname} (page {page})\n{d.page_content.strip()}")
    return "\n\n---\n\n".join(parts) if parts else "No documents are indexed yet."


def run_retrieval_eval(retriever, questions: list) -> dict:
    in_scope = [q for q in questions if q["in_scope"]]
    rows = []
    hits = 0
    rr_sum = 0.0

    for q in in_scope:
        docs = retriever.invoke(q["question"])
        sources = [os.path.basename(d.metadata.get("source", "")) for d in docs]
        expected = q["expected_source"]
        rank = sources.index(expected) + 1 if expected in sources else None
        hit = rank is not None
        rr = 1.0 / rank if hit else 0.0
        hits += int(hit)
        rr_sum += rr
        rows.append({
            "id": q["id"],
            "question": q["question"],
            "expected_source": expected,
            "retrieved_sources": sources,
            "hit": hit,
            "rank": rank,
            "rr": rr,
        })

    n = len(in_scope)
    return {
        "rows": rows,
        "hit_rate": hits / n if n else 0.0,
        "mrr": rr_sum / n if n else 0.0,
        "n": n,
    }


def generate_answer(client, question: str, context: str) -> str:
    resp = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=512,
        system=SYSTEM_PROMPT,
        messages=[{
            "role": "user",
            "content": f"Context:\n{context}\n\nQuestion: {question}",
        }],
    )
    return "".join(block.text for block in resp.content if block.type == "text")


def run_not_found_eval(client, retriever, questions: list) -> list:
    rows = []
    for q in questions:
        if q["in_scope"]:
            continue
        docs = retriever.invoke(q["question"])
        context = format_context(docs)
        answer = generate_answer(client, q["question"], context)
        declined = any(p in answer.lower() for p in NOT_FOUND_PHRASES)
        rows.append({
            "id": q["id"],
            "question": q["question"],
            "declined": declined,
            "answer": answer,
        })
    return rows


FAITHFULNESS_PROMPT = """\
You are checking whether an answer is fully supported by the retrieved passages below.
Reply with exactly one word on the first line — SUPPORTED or UNSUPPORTED — then a one-sentence
reason on the second line.
Mark it UNSUPPORTED if the answer states anything not present in or contradicted by the passages.

Retrieved passages:
{context}

Answer to check:
{answer}
"""


def run_faithfulness_eval(client, retriever, questions: list) -> list:
    rows = []
    for q in questions:
        if not q["in_scope"]:
            continue
        docs = retriever.invoke(q["question"])
        context = format_context(docs)
        answer = generate_answer(client, q["question"], context)
        judge_resp = client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=128,
            messages=[{
                "role": "user",
                "content": FAITHFULNESS_PROMPT.format(context=context, answer=answer),
            }],
        )
        judge_text = "".join(b.text for b in judge_resp.content if b.type == "text").strip()
        verdict = judge_text.splitlines()[0].strip().upper() if judge_text else "UNKNOWN"
        rows.append({
            "id": q["id"],
            "question": q["question"],
            "answer": answer,
            "verdict": verdict,
            "judge_text": judge_text,
        })
    return rows


def render_results_md(retrieval, not_found_rows, faithfulness_rows, ran_generate, ran_faithfulness) -> str:
    lines = ["# Evaluation Results", ""]
    lines.append(f"- Embedding model: `{EMBED_MODEL}`")
    lines.append(f"- Generation model: `{CLAUDE_MODEL}`")
    lines.append(f"- Retrieval: ChromaDB similarity search, k={TOP_K}")
    lines.append("")

    lines.append("## Retrieval (hit rate / MRR)")
    lines.append("")
    hit_pct = retrieval["hit_rate"] * 100
    lines.append(
        f"- **Hit rate**: {retrieval['hits_display']} ({hit_pct:.0f}%) — "
        f"expected source present in top-{TOP_K}"
    )
    lines.append(f"- **MRR**: {retrieval['mrr']:.3f}")
    lines.append("")
    lines.append("| ID | Question | Expected source | Hit | Rank |")
    lines.append("|---|---|---|---|---|")
    for r in retrieval["rows"]:
        q_short = r["question"] if len(r["question"]) <= 70 else r["question"][:67] + "..."
        hit_mark = "✅" if r["hit"] else "❌"
        lines.append(f"| {r['id']} | {q_short} | {r['expected_source']} | {hit_mark} | {r['rank'] or '-'} |")
    lines.append("")

    lines.append("## Not-found check (out-of-scope questions)")
    lines.append("")
    if not ran_generate:
        lines.append("_Skipped — no `ANTHROPIC_API_KEY` set, or `--generate` not passed._")
        lines.append("")
    else:
        declined_count = sum(1 for r in not_found_rows if r["declined"])
        lines.append(f"- **Correctly declined**: {declined_count}/{len(not_found_rows)}")
        lines.append("")
        lines.append("Declined is a keyword heuristic ('couldn't find', 'not mentioned', etc.) — read the")
        lines.append("actual answers below to confirm, since the heuristic can miss a soft refusal or a")
        lines.append("confident-sounding guess.")
        lines.append("")
        for r in not_found_rows:
            lines.append(f"**{r['id']}** — {r['question']}")
            lines.append(f"- Declined (heuristic): {'✅' if r['declined'] else '❌'}")
            lines.append(f"- Answer: {r['answer']}")
            lines.append("")

    lines.append("## Faithfulness check (optional)")
    lines.append("")
    if not ran_faithfulness:
        lines.append("_Skipped — pass `--generate --faithfulness` to run it._")
        lines.append("")
    else:
        supported = sum(1 for r in faithfulness_rows if r["verdict"] == "SUPPORTED")
        lines.append(f"- **Supported**: {supported}/{len(faithfulness_rows)}")
        lines.append("")
        lines.append("Judged by the same model that answers the question (`claude-haiku-4-5`), asked to")
        lines.append("check the answer against the retrieved passages. This is a cheap sanity check, not")
        lines.append("an independent or rigorous faithfulness metric — a same-model judge can share blind")
        lines.append("spots with the model it's judging.")
        lines.append("")
        for r in faithfulness_rows:
            lines.append(f"**{r['id']}** — {r['question']}")
            lines.append(f"- Verdict: {r['verdict']}")
            lines.append(f"- Answer: {r['answer']}")
            lines.append(f"- Judge: {r['judge_text']}")
            lines.append("")

    lines.append("## Notes / limitations")
    lines.append("")
    lines.append("- 17 questions total (13 in-scope, 4 out-of-scope) — small enough to read by hand,")
    lines.append("  not a statistically powered benchmark.")
    lines.append("- `docs/s41598-026-59102-9_reference (1).pdf` is a duplicate of")
    lines.append("  `s41598-026-59102-9_reference.pdf` already present in `docs/`; it was left out of")
    lines.append("  ingestion for this eval so the same content isn't double-counted under two filenames.")
    lines.append("- All three single-page PDFs retrieve almost entirely on document identity, since each")
    lines.append("  only has one page — for `s41598-026-59102-9_reference.pdf` (16 pages), page number is")
    lines.append("  a more meaningful part of the match.")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--generate", action="store_true", help="Also run the not-found check (needs an API key)")
    parser.add_argument(
        "--faithfulness", action="store_true",
        help="Also run the faithfulness check (needs --generate)",
    )
    args = parser.parse_args()

    questions = json.loads(QUESTIONS_PATH.read_text(encoding="utf-8"))

    print("Loading retriever (embedding model, ChromaDB)...")
    retriever = get_retriever()

    retrieval = run_retrieval_eval(retriever, questions)
    retrieval["hits_display"] = f"{sum(1 for r in retrieval['rows'] if r['hit'])}/{retrieval['n']}"
    hit_pct = retrieval["hit_rate"] * 100
    print(f"\nRetrieval: hit rate {retrieval['hits_display']} ({hit_pct:.0f}%), MRR {retrieval['mrr']:.3f}")

    not_found_rows = []
    faithfulness_rows = []
    ran_generate = False
    ran_faithfulness = False

    if args.generate:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            print("\n--generate was passed but ANTHROPIC_API_KEY is not set — skipping generation checks.")
        else:
            from anthropic import Anthropic
            client = Anthropic(api_key=api_key)

            print("\nRunning not-found check on out-of-scope questions...")
            not_found_rows = run_not_found_eval(client, retriever, questions)
            ran_generate = True
            declined = sum(1 for r in not_found_rows if r["declined"])
            print(f"Correctly declined: {declined}/{len(not_found_rows)}")

            if args.faithfulness:
                print("\nRunning faithfulness check on in-scope questions...")
                faithfulness_rows = run_faithfulness_eval(client, retriever, questions)
                ran_faithfulness = True
                supported = sum(1 for r in faithfulness_rows if r["verdict"] == "SUPPORTED")
                print(f"Supported: {supported}/{len(faithfulness_rows)}")
    elif args.faithfulness:
        print("\n--faithfulness requires --generate; skipping.", file=sys.stderr)

    results_md = render_results_md(retrieval, not_found_rows, faithfulness_rows, ran_generate, ran_faithfulness)
    RESULTS_PATH.write_text(results_md, encoding="utf-8")
    print(f"\nResults written to {RESULTS_PATH}")


if __name__ == "__main__":
    main()
