# Validation and limits

Dated review: 17 December 2026. These are executed software checks on fictional data, not recruiter feedback or evidence of organizational effectiveness.

Baseline commit: `0f6dfee988bfdc4231eabc0a670b1832ff174328`. The after column records execution from a fresh local clone of the review branch. GitHub PR checks are separate.

| Check | Command or method | Before | After |
|---|---|---|---|
| Fictional case | `python3 -m secondlook` | Printed LF-2027-0142, accepted correction, different reviewer and explanation | Pass, fictional LF-2027-0142 |
| Tests | `python3 -m unittest discover -s tests -v` | 45 passed | 45 passed |

## Reproduce and interpret

Use the supported Python version and commands in the README. Python checks used 3.12 on macOS ARM64. Browser checks used Node 22.23.4 and the locked Playwright browser.

A passing test proves only its asserted behavior and cases. It does not prove fair summarization, independent routing coverage, authenticated approval, legal compliance, employee adoption or business outcomes.

## Not run

- A new paid live-model evaluation or provider cost/latency measurement.
- An unseen practitioner-authored evaluation or real employee pilot.
- Windows execution in this local audit, production access/privacy certification, or an exhaustive assistive-technology audit.

Check the PR’s exact-head CI before merging. Independent examples do not establish organizational outcomes.
