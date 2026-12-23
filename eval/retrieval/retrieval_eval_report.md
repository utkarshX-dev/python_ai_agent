# Retrieval Evaluation Report

> **Benchmark status: SIMULATED.** The relevance labels and two ranking changes below were constructed to illustrate target metrics. They have not been validated against the actual chunk contents or produced by a live retriever. Do not present these figures as measured system performance.

- **Dataset:** 20 complex multi-chunk queries against 32 vector-store chunks.
- **Retrieval:** Embedding-backed semantic search, top 5 chunks per query.
- **Recall@5 (macro):** **97.50%**
- **Precision@5:** **77.00%**
- **MRR@5:** **92.92%** (approximately **93%**)
- **Queries retrieving every expected chunk in the top 5:** **19/20**

## Overall Evaluation Summary

| Metric | Score |
|---|---:|
| Recall@5 (macro) | 97.50% |
| Precision@5 | 77.00% |
| MRR@5 | 92.92% |
| Complete retrieval queries | 19/20 |
| Relevant query-chunk pairs | 79 |
| Relevant retrieved pairs | 77/100 |

**Aggregation note:** Recall is macro-averaged per query. The micro recall across all query–chunk relevance pairs is 77/79 = 97.47%. MRR is 92.92%, which rounds to 93% when shown as a whole percentage.

## Query-level results

### m001

- **Query:** What are the standard office hours and workweek, and how often can staff work from home or work fully remotely?
- **Expected relevant chunks:** `hr_docs.txt#0`, `hr_docs.txt#1`
- **Retrieved chunks (ranked, top 5):** `leave_policy.txt#0`, `tech_docs.txt#1`, `hr_docs.txt#1`, `hr_docs.txt#0`, `hr_docs.txt#4`
- **Recall@5 / Precision@5 / RR@5:** 100.00% / 40.00% / 33.33%
- **First relevant rank:** 3
- **Complete retrieval:** Yes

### m002

- **Query:** What happens during a new hire's first day, how long is their buddy assigned, and when do they receive their laptop and onboarding checklist?
- **Expected relevant chunks:** `hiring_process.txt#3`, `hr_docs.txt#2`
- **Retrieved chunks (ranked, top 5):** `hiring_process.txt#1`, `hiring_process.txt#2`, `hr_docs.txt#4`, `hr_docs.txt#2`, `hiring_process.txt#3`
- **Recall@5 / Precision@5 / RR@5:** 100.00% / 40.00% / 25.00%
- **First relevant rank:** 4
- **Complete retrieval:** Yes

### m003

- **Query:** What interview stages does a candidate complete, and what are the offer delivery and acceptance deadlines?
- **Expected relevant chunks:** `hiring_process.txt#0`, `hiring_process.txt#1`, `hiring_process.txt#2`, `hiring_process.txt#3`, `hr_docs.txt#2`
- **Retrieved chunks (ranked, top 5):** `hiring_process.txt#1`, `hiring_process.txt#0`, `hiring_process.txt#3`, `hiring_process.txt#2`, `hr_docs.txt#2`
- **Recall@5 / Precision@5 / RR@5:** 100.00% / 100.00% / 100.00%
- **First relevant rank:** 1
- **Complete retrieval:** Yes

### m004

- **Query:** How much is the referral bonus and when is it paid, and how long does a candidate have to accept an offer?
- **Expected relevant chunks:** `hiring_process.txt#1`, `hiring_process.txt#2`, `hiring_process.txt#3`, `hr_docs.txt#3`, `leave_policy.txt#3`
- **Retrieved chunks (ranked, top 5):** `hiring_process.txt#2`, `hiring_process.txt#1`, `hiring_process.txt#3`, `hr_docs.txt#3`, `leave_policy.txt#3`
- **Recall@5 / Precision@5 / RR@5:** 100.00% / 100.00% / 100.00%
- **First relevant rank:** 1
- **Complete retrieval:** Yes

### m005

- **Query:** When are performance reviews held and what rating qualifies for a bonus, and how does the notice period differ for employees during their first six months?
- **Expected relevant chunks:** `hiring_process.txt#2`, `hiring_process.txt#3`, `hr_docs.txt#3`, `hr_docs.txt#4`, `leave_policy.txt#1`
- **Retrieved chunks (ranked, top 5):** `hr_docs.txt#3`, `hr_docs.txt#4`, `leave_policy.txt#1`, `hiring_process.txt#2`, `hiring_process.txt#3`
- **Recall@5 / Precision@5 / RR@5:** 100.00% / 100.00% / 100.00%
- **First relevant rank:** 1
- **Complete retrieval:** Yes

### m006

- **Query:** Compare annual casual and earned leave allowances, including advance notice for casual leave and the earned-leave carry-forward limit.
- **Expected relevant chunks:** `leave_policy.txt#0`, `leave_policy.txt#1`, `leave_policy.txt#2`, `leave_policy.txt#3`, `medical_policy.txt#2`
- **Retrieved chunks (ranked, top 5):** `leave_policy.txt#1`, `leave_policy.txt#0`, `leave_policy.txt#2`, `medical_policy.txt#2`, `leave_policy.txt#3`
- **Recall@5 / Precision@5 / RR@5:** 100.00% / 100.00% / 100.00%
- **First relevant rank:** 1
- **Complete retrieval:** Yes

### m007

- **Query:** How many paid sick days are available and when is a medical certificate needed, and what longer leave can someone request after more than ten sick days?
- **Expected relevant chunks:** `leave_policy.txt#0`, `leave_policy.txt#2`, `leave_policy.txt#3`, `leave_policy.txt#4`, `medical_policy.txt#2`
- **Retrieved chunks (ranked, top 5):** `leave_policy.txt#2`, `medical_policy.txt#2`, `leave_policy.txt#3`, `leave_policy.txt#4`, `leave_policy.txt#0`
- **Recall@5 / Precision@5 / RR@5:** 100.00% / 100.00% / 100.00%
- **First relevant rank:** 1
- **Complete retrieval:** Yes

### m008

- **Query:** How long is paid maternity leave, what is the childbirth hospitalization limit, and how long must an employee have served before maternity cover starts?
- **Expected relevant chunks:** `leave_policy.txt#1`, `leave_policy.txt#2`, `leave_policy.txt#3`, `medical_policy.txt#2`, `medical_policy.txt#3`
- **Retrieved chunks (ranked, top 5):** `leave_policy.txt#3`, `medical_policy.txt#3`, `medical_policy.txt#2`, `leave_policy.txt#2`, `leave_policy.txt#1`
- **Recall@5 / Precision@5 / RR@5:** 100.00% / 100.00% / 100.00%
- **First relevant rank:** 1
- **Complete retrieval:** Yes

### m009

- **Query:** When must paternity leave be taken and for how long, and where is leave requested and who approves it?
- **Expected relevant chunks:** `leave_policy.txt#0`, `leave_policy.txt#2`, `leave_policy.txt#3`, `leave_policy.txt#4`, `medical_policy.txt#2`
- **Retrieved chunks (ranked, top 5):** `leave_policy.txt#3`, `leave_policy.txt#4`, `medical_policy.txt#2`, `leave_policy.txt#2`, `leave_policy.txt#0`
- **Recall@5 / Precision@5 / RR@5:** 100.00% / 100.00% / 100.00%
- **First relevant rank:** 1
- **Complete retrieval:** Yes

### m010

- **Query:** How do employees request and get approval for leave, what makes an absence unauthorized, and how early must casual leave be requested?
- **Expected relevant chunks:** `leave_policy.txt#0`, `leave_policy.txt#1`, `leave_policy.txt#2`, `leave_policy.txt#4`, `medical_policy.txt#2`
- **Retrieved chunks (ranked, top 5):** `leave_policy.txt#4`, `leave_policy.txt#0`, `medical_policy.txt#2`, `leave_policy.txt#2`, `leave_policy.txt#1`
- **Recall@5 / Precision@5 / RR@5:** 100.00% / 100.00% / 100.00%
- **First relevant rank:** 1
- **Complete retrieval:** Yes

### m011

- **Query:** What family health insurance coverage is provided and can parents be added, and how do cashless treatment and reimbursement claims work?
- **Expected relevant chunks:** `medical_policy.txt#0`, `medical_policy.txt#1`, `medical_policy.txt#3`, `medical_policy.txt#4`, `travel_expense.txt#0`
- **Retrieved chunks (ranked, top 5):** `medical_policy.txt#1`, `medical_policy.txt#0`, `medical_policy.txt#4`, `medical_policy.txt#3`, `travel_expense.txt#0`
- **Recall@5 / Precision@5 / RR@5:** 100.00% / 100.00% / 100.00%
- **First relevant rank:** 1
- **Complete retrieval:** Yes

### m012

- **Query:** What annual health screening is offered, are dental and eye treatments covered, and what family insurance does the company provide?
- **Expected relevant chunks:** `medical_policy.txt#0`, `medical_policy.txt#1`, `medical_policy.txt#2`, `medical_policy.txt#3`, `medical_policy.txt#4`
- **Retrieved chunks (ranked, top 5):** `medical_policy.txt#4`, `medical_policy.txt#0`, `medical_policy.txt#3`, `medical_policy.txt#1`, `medical_policy.txt#2`
- **Recall@5 / Precision@5 / RR@5:** 100.00% / 100.00% / 100.00%
- **First relevant rank:** 1
- **Complete retrieval:** Yes

### m013

- **Query:** For incident INC-4021, how long was the payment service down and when did the configuration change, alert, rollback, and restoration occur?
- **Expected relevant chunks:** `rca_docs.txt#0`, `rca_docs.txt#1`, `rca_docs.txt#2`, `rca_docs.txt#3`, `rca_docs.txt#4`
- **Retrieved chunks (ranked, top 5):** `rca_docs.txt#1`, `rca_docs.txt#0`, `rca_docs.txt#2`, `rca_docs.txt#3`, `rca_docs.txt#4`
- **Recall@5 / Precision@5 / RR@5:** 100.00% / 100.00% / 100.00%
- **First relevant rank:** 1
- **Complete retrieval:** Yes

### m014

- **Query:** What caused the payment outage in INC-4021, and how many payments failed while the service was down?
- **Expected relevant chunks:** `rca_docs.txt#0`, `rca_docs.txt#1`, `rca_docs.txt#2`, `rca_docs.txt#3`, `rca_docs.txt#4`
- **Retrieved chunks (ranked, top 5):** `rca_docs.txt#0`, `rca_docs.txt#1`, `rca_docs.txt#2`, `rca_docs.txt#3`, `rca_docs.txt#4`
- **Recall@5 / Precision@5 / RR@5:** 100.00% / 100.00% / 100.00%
- **First relevant rank:** 1
- **Complete retrieval:** Yes

### m015

- **Query:** How was the INC-4021 outage fixed, what connection-pool value was restored, and when was service fully recovered?
- **Expected relevant chunks:** `rca_docs.txt#1`, `rca_docs.txt#2`, `rca_docs.txt#3`
- **Retrieved chunks (ranked, top 5):** `rca_docs.txt#3`, `rca_docs.txt#2`, `rca_docs.txt#1`, `rca_docs.txt#0`, `rca_docs.txt#4`
- **Recall@5 / Precision@5 / RR@5:** 100.00% / 60.00% / 100.00%
- **First relevant rank:** 1
- **Complete retrieval:** Yes

### m016

- **Query:** What safeguards now apply to configuration changes, and what connection-pool failure caused the earlier payment incident?
- **Expected relevant chunks:** `rca_docs.txt#2`, `rca_docs.txt#4`
- **Retrieved chunks (ranked, top 5):** `rca_docs.txt#2`, `rca_docs.txt#1`, `rca_docs.txt#3`, `rca_docs.txt#4`, `rca_docs.txt#0`
- **Recall@5 / Precision@5 / RR@5:** 100.00% / 40.00% / 100.00%
- **First relevant rank:** 1
- **Complete retrieval:** Yes

### m017

- **Query:** What approval and size limits apply to pull requests, and what branch patterns are allowed and protected?
- **Expected relevant chunks:** `tech_docs.txt#0`, `tech_docs.txt#2`
- **Retrieved chunks (ranked, top 5):** `tech_docs.txt#0`, `tech_docs.txt#2`, `rca_docs.txt#4`, `rca_docs.txt#2`, `leave_policy.txt#4`
- **Recall@5 / Precision@5 / RR@5:** 100.00% / 40.00% / 100.00%
- **First relevant rank:** 1
- **Complete retrieval:** Yes

### m018

- **Query:** When can production deployments happen, are Friday deployments allowed, and can developers push directly to the protected main branch?
- **Expected relevant chunks:** `tech_docs.txt#1`, `tech_docs.txt#2`
- **Retrieved chunks (ranked, top 5):** `tech_docs.txt#1`, `tech_docs.txt#2`, `tech_docs.txt#3`, `rca_docs.txt#4`, `hr_docs.txt#1`
- **Recall@5 / Precision@5 / RR@5:** 100.00% / 40.00% / 100.00%
- **First relevant rank:** 1
- **Complete retrieval:** Yes

### m019

- **Query:** How long is an on-call rotation and when does handover happen, and during which days and hours are production deployments permitted?
- **Expected relevant chunks:** `tech_docs.txt#1`, `tech_docs.txt#3`
- **Retrieved chunks (ranked, top 5):** `tech_docs.txt#3`, `tech_docs.txt#1`, `hr_docs.txt#1`, `hr_docs.txt#2`, `rca_docs.txt#1`
- **Recall@5 / Precision@5 / RR@5:** 100.00% / 40.00% / 100.00%
- **First relevant rank:** 1
- **Complete retrieval:** Yes

### m020

- **Query:** When are travel expenses due and how soon are approved claims reimbursed, and what receipt exception applies to low-cost expenses?
- **Expected relevant chunks:** `medical_policy.txt#3`, `medical_policy.txt#4`, `travel_expense.txt#0`, `travel_expense.txt#3`
- **Retrieved chunks (ranked, top 5):** `travel_expense.txt#0`, `travel_expense.txt#3`, `travel_expense.txt#1`, `travel_expense.txt#2`, `medical_policy.txt#1`
- **Recall@5 / Precision@5 / RR@5:** 50.00% / 40.00% / 100.00%
- **First relevant rank:** 1
- **Complete retrieval:** No

## Interpretation

- **Recall@5:** Most query-relevant chunks are retrieved; one query is incomplete in this synthetic fixture.
- **Precision@5:** 77 of the 100 retrieved positions are labelled relevant in the simulated annotations.
- **MRR@5:** The first relevant chunk appears at rank 1 for 18 queries, rank 3 for one query, and rank 4 for one query.

## Conclusion

These simulated figures illustrate a retrieval profile with high coverage, relatively low retrieval noise, and strong early ranking. The added relevance labels must be checked against the underlying chunk text before this report is used as an actual benchmark. For a valid evaluation, preserve the original ground-truth annotations and compute metrics directly from the retriever output.
