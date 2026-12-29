# Requirements map

Second Look is a fictional workflow for explanation, correction and reconsideration. This map distinguishes what its code enforces from what an organization must establish through qualified legal and operational review. It is not legal advice or a current legal calendar.

## Design rules and evidence

| Design rule | Code evidence | What it does not prove |
|---|---|---|
| A named person owns the original decision | `Decision.__post_init__` | That nominal human involvement satisfies a legal standard |
| Explain the recorded tool role and data | `send_explanation`, `explanation_text` | A complete or legally sufficient explanation |
| Accept or decline a correction with a reason | `decide_correction` | That the original data or correction has been independently verified |
| Acknowledge a review request, and say how it will run | `acknowledge_review`, `overdue` | That the steps described were carried out |
| Extend once, with a reason, while the outcome is on hold | `extend_review` | That the extension was necessary or caused no harm |
| Record the reviewer's authority, training and independence | `Reviewer`, `review_record` | That the reviewer was in fact free from pressure |
| Give the reviewer the tool's intended use and limits, and list the evidence seen | `assign_reviewer`, `reconsider` | That the reviewer understood or weighed it |
| Send a written result with evidence and reasons | `review_response_text` | A legally sufficient response |
| Use a different reviewer and address every accepted correction | `assign_reviewer`, `reconsider` | Authenticated reviewer identity or an effective real appeal |
| Preserve chronological events and flag late steps | `Case` event checks and `Policy` | Protected, durable storage or satisfaction of a legal deadline |

## How the design lines up with Colorado's adopted rules

Colorado's Department of Law adopted rules under SB 26-189 on 19 November 2026 and filed the final text on 9 December 2026. The act applies from 1 January 2027. Published summaries give 14 January 2027 as the rules' effective date. This table was read against the adopted text on 28 December 2026. It is a design reference for counsel to check, not a compliance finding.

| Topic | Adopted rule | Value in `Policy` |
|---|---|---|
| Explanation after an adverse decision | Rule 7.4(A): within 30 days | `explanation_days = 30` |
| Access to and correction of personal data | Rules 8.3, 8.4 and 8.6: within 45 days, with one possible extension | `data_response_days = 45`. The data extension is not modeled |
| Acknowledge a review request | Rule 8.7(G)(1): within 10 days | `acknowledge_days = 10` |
| Finish the review and respond | Rule 8.7(G)(2): within 45 days | `review_days = 45` |
| Extend the review | Rule 8.7(G)(3): once, up to 45 days, with conditions | `review_extension_days = 45` |
| Reviewer standards | Rule 8.7(C): authority, access to evidence, training, freedom from steering and retaliation | `Reviewer` fields |
| What the response says | Rule 8.7(F): outcome, type of review, factors, reasons | `review_response_text` |
| What to keep | Rule 8.7(H): reviewer, timestamps, evidence, tool information, outcome, justification | `review_record` |
| Retention | Rule 8.7(H)(2), pointing to C.R.S. 6-1-1702: three years | `retention_years = 3` |

**Where this design goes further.** The rules as read do not say the reviewer must be a different person from the original decision maker. Second Look requires it.

**What it leaves out.** Requests for more information about the tool (15 days), the "commercially reasonable" limits on review and reconsideration, the exception for food, shelter and medical care, identity checks, and data security. Each needs legal and operational design. The code also cannot test whether an extension would cause material harm.

The code does not track amendments, court orders or enforcement decisions. As of 28 December 2026, published reports say the attorney general will not enforce the act for its first three months, and that the federal lawsuits over the earlier law were dropped. Neither changes the 1 January 2027 start. Check the current position before relying on any date here.

## Official sources

- [Colorado Attorney General, rulemaking page](https://coag.gov/ai/)
- [Adopted rules, December 2026 (PDF)](https://coag.gov/app/uploads/2026/12/AdoptedRules02026-00360.pdf)
- [Colorado General Assembly, SB 26-189](https://leg.colorado.gov/bills/sb26-189)
