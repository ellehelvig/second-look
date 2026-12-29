# Second Look

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/second-look-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="assets/second-look-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/second-look-dark.svg">
  <img alt="Second Look. When an automated decision goes against someone: notice, explanation, correction, and human review by a different person." src="assets/second-look-light.svg" width="100%">
</picture>

A candidate is turned down, and a tool played a part. Can they find out why, fix a mistake and get a real second look? This is a small, tested workflow for that moment: notice, a plain-language explanation, a chance to fix wrong data, a review by a different person, and a record that shows the review was real.

**For HR and talent teams designing an explanation and reconsideration process.** A reference design by [Elle Helvig](https://github.com/ellehelvig) on fictional data. It is not a product or legal advice. The timing values follow [Colorado's adopted rules](docs/requirements-map.md), read on 28 December 2026. Counsel should confirm them before anyone adapts this.

[Walkthrough](https://ellehelvig.github.io/walkthroughs.html#second-look) · [Run locally](#try-it) · [Evidence](docs/example-explanation.md)

## Design decisions and testing

The design makes correction and reconsideration substantive: a different reviewer must address every accepted correction, pending corrections block closure, and events must be chronological. A review cannot be assigned until the reviewer's authority, training and independence are on record. The [dated validation record](docs/portfolio-validation.md) records the fictional case and 66 passing tests. They demonstrate coded workflow rules, not legal compliance, real hiring outcomes or HR-system integration.

## The flow

```mermaid
flowchart LR
    N["Notice at the point<br/>of interaction"] --> D["Decision<br/>owned by a person"]
    D -- adverse --> E["Plain-language explanation<br/>within the example deadline"]
    E --> A["Person asks for<br/>their data"]
    E --> C["Person asks for<br/>a correction"]
    E --> R["Person asks for<br/>human review"]
    C --> R
    R --> Q["Acknowledged<br/>within 10 days"]
    Q --> V["Different reviewer<br/>reconsiders, with a rationale"]
    V --> W["Written result<br/>with evidence and reasons"]
    W --> K["Review record kept<br/>who, when, what they saw, why"]
```

## Rules the code enforces

These are checks in [secondlook/case.py](secondlook/case.py), each with a test, not reminders in a policy document.

- A named person owns every decision. The tool cannot.
- The explanation is built only from the case record, from templates. No model writes it, so it cannot claim more than the record shows.
- A correction must name data the tool actually used, and accepting or declining it needs a reason.
- The reviewer cannot be the person who made the original decision, or the tool.
- A review cannot close while a correction is pending, and its rationale must name every accepted correction and say how the corrected data was weighed. A one-line sign-off is rejected.
- A review request starts two clocks: 10 days to acknowledge it and 45 days to finish it.
- The finish date can be extended once, with a specific reason, only if earlier deadlines were met, and only while the adverse outcome is on hold.
- The reviewer must have recorded authority, training and independence, and must be given the tool's intended use and known limits.
- A review must list the evidence the reviewer looked at. The person gets the result, the evidence and the reasons in writing.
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

Expected: the fictional case `LF-2027-0142` prints a timeline, a correction accepted for SQL experience, a different reviewer changing the decision, the explanation, the written review result and the review record. The test command runs 66 tests and ends with `OK`. The example makes no network calls or changes to an HR system.

The fictional case: a screening tool sorts Jordan Rivera's application into the last group because it read 1 year of SQL instead of 4. Jordan gets the explanation, asks for a correction and a review, and a different recruiter reverses the decision. Read the [explanation, result and review record](docs/example-explanation.md).

## What each step is based on

[docs/requirements-map.md](docs/requirements-map.md) separates the example’s design rules from legal review, links the official source used as a reference, and identifies the timing values that a qualified reviewer must confirm before adaptation.

## What this does not do

- It does not decide whether a tool is covered by any law. Counsel does.
- It does not connect to an applicant tracking system or HR system.
- It does not decide whether a review is "commercially reasonable," a limit in the Colorado rules that needs evidence and legal judgment.
- It does not prove a reviewer was free from pressure. It records what the organization says.
- It does not use real candidate or employee data, and should not.
- It does not establish the current rulemaking, court or enforcement position in any jurisdiction.

## Related work

Second Look is the review step in a [connected fictional case](https://ellehelvig.github.io/connected-case.html) that follows one candidate through four related projects.

## Author

Elle Helvig. HR and talent strategist, 10+ years in enterprise technology. More work at [ellehelvig.github.io](https://ellehelvig.github.io).

Licensed under the [MIT License](LICENSE).
