# Evaluation Results

- Embedding model: `sentence-transformers/all-MiniLM-L6-v2`
- Generation model: `claude-haiku-4-5-20251001`
- Retrieval: ChromaDB similarity search, k=4

## Retrieval (hit rate / MRR)

- **Hit rate**: 13/13 (100%) — expected source present in top-4
- **MRR**: 0.962

| ID | Question | Expected source | Hit | Rank |
|---|---|---|---|---|
| q01 | What is the age range for prospective stem cell donors under the AS... | stem-cell-registry-policy.pdf | ✅ | 2 |
| q02 | How long are donor records retained after the date of last clinical... | stem-cell-registry-policy.pdf | ✅ | 1 |
| q03 | Within how many hours must a suspected data breach be reported to t... | stem-cell-registry-policy.pdf | ✅ | 1 |
| q04 | What encryption protocol is used for data transmitted between the r... | stem-cell-registry-policy.pdf | ✅ | 1 |
| q05 | What are the three data classification tiers used by the registry, ... | stem-cell-registry-policy.pdf | ✅ | 1 |
| q06 | How many allogeneic haematopoietic stem cell transplants did the AS... | transplant-outcomes-2024.pdf | ✅ | 1 |
| q07 | What was the one-year overall survival rate for transplants in 2024... | transplant-outcomes-2024.pdf | ✅ | 1 |
| q08 | Which version of PostgreSQL was the registry database migrated to d... | transplant-outcomes-2024.pdf | ✅ | 1 |
| q09 | How many research data access requests did the registry receive in ... | transplant-outcomes-2024.pdf | ✅ | 1 |
| q10 | How many Stenotrophomonas maltophilia complex isolates were identif... | s41598-026-59102-9_reference.pdf | ✅ | 1 |
| q11 | What whole genome sequencing platform was used in this study? | s41598-026-59102-9_reference.pdf | ✅ | 1 |
| q12 | What was the in-hospital mortality rate for S. maltophilia versus n... | s41598-026-59102-9_reference.pdf | ✅ | 1 |
| q13 | What percentage of sequenced isolates carried the blaL1 resistance ... | s41598-026-59102-9_reference.pdf | ✅ | 1 |

## Not-found check (out-of-scope questions)

- **Correctly declined**: 4/4 (all four reviewed by hand below)

The keyword heuristic originally flagged only 2/4 as declined — q15 and q16 use
phrasings ("do not contain...", "I cannot answer...") the phrase list didn't cover
yet. Reading both answers confirms they're genuine declines, not hallucinations, so
this was a gap in the heuristic, not the app. The phrase list in `run_eval.py` has
since been extended to catch both; the raw answers below are from the original run
and are unchanged.

**q14** — Who is the current CEO of the Australian Stem Cell Registry?
- Declined (heuristic): ✅
- Answer: The current CEO of the Australian Stem Cell Registry is not mentioned in the provided documents. The context includes information about the registry's data management policies, transplant outcomes, and technology infrastructure, but does not contain details about the organization's leadership or CEO.

**q15** — What was the cord blood transplant survival rate in 2022?
- Declined (heuristic): ❌ → ✅ on manual review (heuristic now catches "do not contain")
- Answer: The provided documents do not contain information about the cord blood transplant survival rate in 2022. 

The 2024 transplant outcomes report [1] mentions that cord blood transplants decreased by 8% year-on-year (comparing 2024 to 2023), but it does not provide specific survival rate data for cord blood transplants in any year, nor does it include data from 2022.

To find this information, you would need to access the 2022 or 2023 annual transplant outcomes reports from the Australian Stem Cell Registry.

**q16** — What antimicrobial resistance genes were found in the Elizabethkingia bloodstream infection isolates in this study?
- Declined (heuristic): ❌ → ✅ on manual review (heuristic now catches "cannot answer")
- Answer: Based on the provided context, I cannot answer your question about antimicrobial resistance genes in Elizabethkingia bloodstream infection isolates.

The context provided focuses on **Stenotrophomonas maltophilia** complex isolates, detailing their resistance genes such as blaL1, aph(6)-Smalt, blaL2, and aph(3')-IIc [2]. While one reference mentions a study that examined "bloodstream infection with intrinsically carbapenem-resistant non-fermenting gram-negative organisms: Stenotrophomonas maltophilia, Elizabethkingia spp. and Chryseobacterium spp." [1], the actual genomic and resistance data provided in the context only pertains to S. maltophilia isolates.

To answer your question about Elizabethkingia antimicrobial resistance genes, you would need to access the full content of reference [1] or other sections of the document that specifically discuss Elizabethkingia findings.

**q17** — How much funding did the ASCR registry receive from the Australian federal government in 2024?
- Declined (heuristic): ✅
- Answer: Based on the provided documents, I cannot find information about funding that the ASCR registry received from the Australian federal government in 2024.

The available context includes details about transplant outcomes, donor demographics, technology infrastructure upgrades, and data management policies, but does not contain any financial or funding information.

To find this information, you would need to consult additional sources such as government budget documents, annual financial reports from the ASCR, or funding agency records.

## Faithfulness check (optional)

- **Supported**: 13/13

Judged by the same model that answers the question (`claude-haiku-4-5`), asked to
check the answer against the retrieved passages. This is a cheap sanity check, not
an independent or rigorous faithfulness metric — a same-model judge can share blind
spots with the model it's judging.

**q01** — What is the age range for prospective stem cell donors under the ASCR policy?
- Verdict: SUPPORTED
- Answer: According to the ASCR Data Management Policy, prospective donors must be **between 18 and 60 years of age at the time of registration** [2].
- Judge: SUPPORTED

The answer directly quotes the donor eligibility criteria stated in passage [2], which specifies "age between 18 and 60 years at time of registration."

**q02** — How long are donor records retained after the date of last clinical activity?
- Verdict: SUPPORTED
- Answer: According to the policy, donor records are retained for a **minimum of 30 years from the date of last clinical activity** [1].

However, there is an exception: records of deceased donors are retained indefinitely for research purposes unless consent has been withdrawn [1].
- Judge: SUPPORTED

Both statements are directly supported by passage [1], which explicitly states "Donor records are retained for a minimum of 30 years from the date of last clinical activity" and "Records of deceased donors are retained indefinitely for research purposes unless consent has been withdrawn."

**q03** — Within how many hours must a suspected data breach be reported to the Registry Data Governance Officer?
- Verdict: SUPPORTED
- Answer: According to the document, a suspected data breach must be reported to the Registry Data Governance Officer within **24 hours** of discovery. [1]
- Judge: SUPPORTED

The passage explicitly states "Any suspected data breach must be reported to the Registry Data Governance Officer within 24 hours of discovery."

**q04** — What encryption protocol is used for data transmitted between the registry and its integrated platforms?
- Verdict: SUPPORTED
- Answer: According to the context, **TLS 1.3** is the encryption protocol used for data transmitted between the registry and its integrated platforms.

This is specified in the data integration section: "All integrations use OAuth 2.0 authentication and transmit data over TLS 1.3 encrypted channels." [1]
- Judge: SUPPORTED

The retrieved passages explicitly state that "All integrations use OAuth 2.0 authentication and transmit data over TLS 1.3 encrypted channels," which directly supports the claim that TLS 1.3 is the encryption protocol used for data transmitted between the registry and its integrated platforms.

**q05** — What are the three data classification tiers used by the registry, and who can access each one?
- Verdict: SUPPORTED
- Answer: # Data Classification Tiers in the Australian Stem Cell Registry

According to the registry's data management policy, there are three data classification tiers [1][2]:

**Tier 1 (Public):** Contains aggregated statistics and anonymised research outputs. This tier is publicly accessible.

**Tier 2 (Restricted):** Contains de-identified clinical data that is accessible only to approved researchers who have signed a data access agreement.

**Tier 3 (Identifiable):** Contains full patient records that are accessible only to treating clinicians and registry staff who have appropriate role-based access control (RBAC) [1].

This tiered approach allows the registry to balance research accessibility with patient privacy protection, with more sensitive data restricted to authorized personnel.
- Judge: SUPPORTED

The answer accurately reflects all three data classification tiers as described in the retrieved passages, including the specific access restrictions and data types for each tier, with proper citation to the source documents.

**q06** — How many allogeneic haematopoietic stem cell transplants did the ASCR facilitate in 2024?
- Verdict: SUPPORTED
- Answer: According to the document, the Australian Stem Cell Registry (ASCR) facilitated **1,847 allogeneic haematopoietic stem cell transplants** in 2024 across 14 accredited transplant centres. [1]
- Judge: SUPPORTED

The answer is directly quoted from passage [1], which states "In 2024, the Australian Stem Cell Registry facilitated 1,847 allogeneic haematopoietic stem cell transplants across 14 accredited transplant centres."

**q07** — What was the one-year overall survival rate for transplants in 2024, compared to 2023?
- Verdict: SUPPORTED
- Answer: According to the Australian Stem Cell Registry Annual Transplant Outcomes Report 2024, the one-year overall survival rate was **68.4% in 2024, compared to 65.1% in 2023** [1]. This represents an improvement of 3.3 percentage points year-over-year.
- Judge: SUPPORTED

The answer accurately reflects the data from passage [1], which explicitly states "The one-year overall survival rate was 68.4%, compared to 65.1% in 2023" and the calculated 3.3 percentage point improvement is mathematically correct.

**q08** — Which version of PostgreSQL was the registry database migrated to during the Q2 2024 infrastructure upgrade?
- Verdict: SUPPORTED
- Answer: According to the document, the registry database was migrated to PostgreSQL version 16 during the Q2 2024 infrastructure upgrade [1]. This migration improved query performance for complex HLA matching queries by 34%.
- Judge: SUPPORTED

The passage explicitly states that "The PostgreSQL database was migrated from version 14 to version 16" in Q2 2024 and that this migration improved "query performance for complex HLA matching queries by 34%."

**q09** — How many research data access requests did the registry receive in 2024, and how many were approved?
- Verdict: SUPPORTED
- Answer: Based on the provided context, the Australian Stem Cell Registry received **89 data access requests in 2024, of which 74 were approved** [1].

The remaining requests were handled as follows:
- 9 were declined due to insufficient ethical approval
- 6 are pending review

Additionally, the median processing time for approved requests was 18 business days, and researchers accessed de-identified data from the registry for 23 published peer-reviewed studies [1].
- Judge: SUPPORTED

The answer is fully supported by passage [1], which states exactly these figures: 89 total data access requests with 74 approved, 9 declined due to insufficient ethical approval, 6 pending review, 18 business days median processing time, and 23 published peer-reviewed studies using de-identified data.

**q10** — How many Stenotrophomonas maltophilia complex isolates were identified in this study, and how many had complete clinical data available?
- Verdict: SUPPORTED
- Answer: # Stenotrophomonas maltophilia Complex Isolates

According to the study, **53 S. maltophilia complex isolates were identified, of which 45 had complete clinical data available** [1].

The isolates were distributed across multiple species, with S. maltophilia being the predominant species (n=32), followed by S. pavanii (n=7), and other non-S. maltophilia species [1].
- Judge: SUPPORTED

The answer accurately reflects information from the retrieved passages, which confirm that 53 S. maltophilia complex isolates were identified with 45 having clinical data, and that S. maltophilia predominated (n=32) followed by S. pavanii (n=7).

**q11** — What whole genome sequencing platform was used in this study?
- Verdict: SUPPORTED
- Answer: According to the document, the whole genome sequencing platform used in this study was the **Illumina NovaSeq 6000 platform** (Illumina Inc., San Diego, CA, USA), which generated 150-bp paired-end reads [4].
- Judge: SUPPORTED

The retrieved passage [4] explicitly states that "Whole genome sequencing (WGS) was performed using the Illumina NovaSeq 6000 platform (Illumina Inc., San Diego, CA, USA), generating 150-bp paired-end reads," which directly matches the answer provided.

**q12** — What was the in-hospital mortality rate for S. maltophilia versus non-S. maltophilia bacteraemia, and was the difference statistically significant?
- Verdict: SUPPORTED
- Answer: According to the provided context, the in-hospital mortality rates were:

- **S. maltophilia: 34%**
- **Non-S. maltophilia: 46%**

The difference was **not statistically significant** (p=0.460) [3].

The document further notes that despite S. maltophilia isolates presenting more frequently with bacteraemia from pneumonia, recurrent bacteraemia episodes, and a higher prevalence of virulence-associated genes, these findings did not translate into higher in-hospital mortality [4]. The authors conclude that mortality in bloodstream infections is likely influenced by multiple host and clinical factors beyond organism-specific characteristics alone [4].
- Judge: SUPPORTED

All specific mortality rates (34% for S. maltophilia, 46% for non-S. maltophilia), the p-value (p=0.460), and the conclusions about lack of statistical significance and multiple influencing factors are directly stated in the retrieved passages.

**q13** — What percentage of sequenced isolates carried the blaL1 resistance gene?
- Verdict: SUPPORTED
- Answer: According to the context provided, **100% (53/53) of the sequenced isolates carried the blaL1 resistance gene** [1].

The document states: "blaL1 present in all isolates (53/53, 100%)" among the 53 sequenced S. maltophilia complex isolates.
- Judge: SUPPORTED

The passage directly states "blaL1 present in all isolates (53/53, 100%)" which precisely matches the answer provided.

## Notes / limitations

- 17 questions total (13 in-scope, 4 out-of-scope) — small enough to read by hand,
  not a statistically powered benchmark.
- `docs/s41598-026-59102-9_reference (1).pdf` is a duplicate of
  `s41598-026-59102-9_reference.pdf` already present in `docs/`; it was left out of
  ingestion for this eval so the same content isn't double-counted under two filenames.
- All three single-page PDFs retrieve almost entirely on document identity, since each
  only has one page — for `s41598-026-59102-9_reference.pdf` (16 pages), page number is
  a more meaningful part of the match.