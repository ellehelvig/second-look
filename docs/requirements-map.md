# Requirements map

Second Look is a fictional workflow for explanation, correction and reconsideration. This map distinguishes what its code enforces from what an organization must establish through qualified legal and operational review. It is not legal advice or a current legal calendar.

## Design rules and evidence

| Design rule | Code evidence | What it does not prove |
|---|---|---|
| A named person owns the original decision | `Decision.__post_init__` | That nominal human involvement satisfies a legal standard |
| Explain the recorded tool role and data | `send_explanation`, `explanation_text` | A complete or legally sufficient explanation |
| Accept or decline a correction with a reason | `decide_correction` | That the original data or correction has been independently verified |
| Use a different reviewer and address every accepted correction | `assign_reviewer`, `reconsider` | Authenticated reviewer identity or an effective real appeal |
| Preserve chronological events and flag late steps | `Case` event checks and `Policy` | Protected, durable storage or satisfaction of a legal deadline |

The timing and retention values in `Policy` are example configuration. They were informed by the source below, but must be reviewed before adaptation. The code does not track amendments, court orders or current rulemaking.

## Official source used as a reference

The [Colorado General Assembly's enacted-act summary for SB 26-189](https://leg.colorado.gov/bills/sb26-189) describes notice, an explanation of the tool's role, access to data, correction and meaningful human review. Source checked on 17 December 2026. The legislature's summary is a design reference, not a conclusion about whether a particular employer or tool is covered.

Before adapting the example, qualified reviewers must establish jurisdiction, coverage, operative text, enforcement position, required content, timing, identity controls and record protection. No current enforcement or compliance conclusion is claimed here.
