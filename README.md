# Second Look

Independent portfolio work using fictional data. No measured business outcome or production-readiness claim.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/second-look-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="assets/second-look-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/second-look-dark.svg">
  <img alt="Second Look. When an automated decision goes against someone: notice, explanation, correction, and human review by a different person." src="assets/second-look-light.svg" width="100%">
</picture>

When an automated tool helps make an employment decision that goes against someone, what happens next? Second Look is a small, tested workflow for that moment: notice, a plain-language explanation, a chance to fix wrong data, and a review by a different person.

**For HR and talent teams designing an explanation and reconsideration process.** Everything here is fictional. It is a reference design, not a product, and not legal advice. Legal coverage and timing need a separate review; this README does not maintain a legal calendar.

[Walkthrough](https://ellehelvig.github.io/walkthroughs.html#second-look) · [Run locally](#try-it) · [Evidence](docs/example-explanation.md)

The walkthrough opens in your browser and explains the workflow, what I learned, and its limits using fictional data.

## What I decided and what was tested

Built with Claude, which wrote the code and tests under my direction. I defined the problem and approve everything published here.

I made correction and reconsideration substantive: a different reviewer must address every accepted correction, pending corrections block closure, and events must be chronological. The [dated validation record](docs/portfolio-validation.md) records the fictional case and 45 passing tests. They demonstrate coded workflow rules, not legal compliance, real hiring outcomes or HR-system integration.

## The flow

```mermaid
flowchart LR
    N["Notice at the point<br/>of interaction"] --> D["Decision<br/>owned by a person"]
    D -- adverse --> E["Plain-language explanation<br/>within the example deadline"]
    E --> A["Person asks for<br/>their data"]
    E --> C["Person asks for<br/>a correction"]
    E --> R["Person asks for<br/>human review"]
    C --> R
    R --> V["Different reviewer<br/>reconsiders, with a rationale"]
    V --> K["Records kept<br/>with an example retention date"]
```

## Rules the code enforces

These are checks in [secondlook/case.py](secondlook/case.py), each with a test, not reminders in a policy document.

- A named person owns every decision. The tool cannot.
- The explanation is built only from the case record, from templates. No model writes it, so it cannot claim more than the record shows.
- A correction must name data the tool actually used, and accepting or declining it needs a reason.
- The reviewer cannot be the person who made the original decision, or the tool.
- A review cannot close while a correction is pending, and its rationale must name every accepted correction and say how the corrected data was weighed. A one-line sign-off is rejected.
- Steps cannot be recorded before the decision or out of chronological order. Notice may precede the decision.
- Deadlines are computed, and anything late is flagged.

## Try it

Requires Git and Python 3.10 or later. No packages, API keys or model access are needed. From a directory where you want the clone:

```bash
git clone https://github.com/ellehelvig/second-look.git
cd second-look
python3 -m secondlook
python3 -m unittest discover -s tests -v
```

If your supported Python installation uses `python` instead of `python3`, use that command consistently.

Expected: the fictional case `LF-2027-0142` prints a timeline, a correction accepted for SQL experience, a different reviewer changing the decision, and the explanation sent to the candidate. The test command runs 45 tests and ends with `OK`. The example makes no network calls or changes to an HR system.

The fictional case: a screening tool sorts Jordan Rivera's application into the last group because it read 1 year of SQL instead of 4. Jordan gets the explanation, asks for a correction and a review, and a different recruiter reverses the decision. Read the [generated explanation](docs/example-explanation.md).

## What each step is based on

[docs/requirements-map.md](docs/requirements-map.md) separates the example’s design rules from legal review, links the official source used as a reference, and identifies the timing values that a qualified reviewer must confirm before adaptation.

## What this does not do

- It does not decide whether a tool is covered by any law. Counsel does.
- It does not connect to an applicant tracking system or HR system.
- It does not use real candidate or employee data, and should not.
- It does not establish the current rulemaking, court or enforcement position in any jurisdiction.

## Author

Elle Helvig. HR and talent strategist, 10+ years in enterprise technology. More work at [ellehelvig.github.io](https://ellehelvig.github.io).

Licensed under the [MIT License](LICENSE).
