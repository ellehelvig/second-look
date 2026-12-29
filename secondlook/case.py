"""The case record and the rules that move it from decision to closed review.

Every rule that matters is enforced here, in code, not left to a reviewer's
memory or a model's instructions:

- An adverse decision starts a clock for the plain-language explanation.
- A person can ask for their data, a correction, and a human review.
- A review request starts two clocks: one to acknowledge it, one to finish it.
  A finish date can be extended once, with a reason, while the outcome is on hold.
- A reviewer is recorded with their authority, training, and independence, and
  a review cannot be assigned without them.
- The reviewer cannot be the person who made the original decision, and
  cannot be the tool.
- A reconsideration needs a written rationale, and must say how any
  correction the person asked for was handled.
- Records carry a retention date.

Deadlines that the source law does not set are organization policy, passed in
through Policy, so nobody mistakes a policy choice for a legal requirement.
Standard library only.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta

TOOL_ACTOR = "tool"


class CaseError(ValueError):
    """Raised when a step would break one of the case rules."""


@dataclass(frozen=True)
class Policy:
    """Example timing values, read from the adopted Colorado rules listed in
    docs/requirements-map.md. A qualified reviewer must confirm them before use."""

    explanation_days: int = 30        # Rule 7.4(A): after the adverse decision
    retention_years: int = 3          # C.R.S. 6-1-1702, referenced by Rule 8.7(H)
    data_response_days: int = 45      # Rules 8.3, 8.4 and 8.6: access and correction
    acknowledge_days: int = 10        # Rule 8.7(G)(1): confirm receipt of a review request
    review_days: int = 45             # Rule 8.7(G)(2): finish the review and respond
    review_extension_days: int = 45   # Rule 8.7(G)(3): one extension, conditions apply


@dataclass(frozen=True)
class Reviewer:
    """Who reviews, and why their review can count. Follows Rule 8.7(C) and (H)."""

    name: str
    authority: str                  # What they can do, for example "Can reverse a screening decision"
    training: str                   # Training on the tool, the evidence, and the subject
    independence: str               # How they are kept free of pressure or retaliation

    def __post_init__(self) -> None:
        for label in ("authority", "training", "independence"):
            if not getattr(self, label).strip():
                raise CaseError(f"Record the reviewer's {label} before assigning the review.")


@dataclass
class Decision:
    """What happened, in terms a person can check."""

    subject: str                    # Fictional person the decision is about
    decision_type: str              # For example "application screening"
    outcome: str                    # For example "not advanced to interview"
    adverse: bool
    decided_on: date
    decided_by: str                 # The accountable person, never the tool
    tool_name: str
    tool_role: str                  # What the tool did, in plain words
    factors: list[str]              # Main factors the tool's output reflected
    data_used: dict[str, str]       # Data field to value, as the tool saw it
    other_inputs: list[str] = field(default_factory=list)  # What the person also weighed
    intended_use: str = ""          # What the tool is for, shown to the reviewer
    limitations: str = ""           # Known limits, shown to the reviewer

    def __post_init__(self) -> None:
        if self.decided_by.strip().lower() in {"", TOOL_ACTOR, self.tool_name.strip().lower()}:
            raise CaseError("A person must own the decision. The tool cannot be the decision owner.")
        if not self.factors:
            raise CaseError("Record the main factors, or the explanation cannot say anything useful.")


@dataclass
class Request:
    kind: str                       # "data_access", "correction", or "review"
    received_on: date
    detail: str = ""
    field_name: str | None = None   # For a correction: which data field
    corrected_value: str | None = None
    resolved_on: date | None = None
    resolution: str = ""
    acknowledged_on: date | None = None   # Review requests only
    extended_on: date | None = None       # Review requests only
    extension_reason: str = ""


@dataclass
class Event:
    on: date
    actor: str
    what: str


@dataclass
class Case:
    case_id: str
    decision: Decision
    policy: Policy = field(default_factory=Policy)
    notice_given_on: date | None = None
    explanation_sent_on: date | None = None
    requests: list[Request] = field(default_factory=list)
    reviewer: Reviewer | None = None
    review_assigned_on: date | None = None
    outcome_on_hold: bool = False         # True while an extended review is open
    review_evidence: list[str] = field(default_factory=list)
    review_outcome: str | None = None     # "upheld" or "changed"
    review_rationale: str = ""
    log: list[Event] = field(default_factory=list)

    # ----- steps -----------------------------------------------------------

    def give_notice(self, on: date, by: str) -> None:
        """Notice that a covered tool is in use, at the point of interaction."""
        if on > self.decision.decided_on:
            raise CaseError("Notice must come at or before the point of interaction, not after the decision.")
        self._check_event_date(on, before_decision=True)
        self.notice_given_on = on
        self._record(on, by, "Notice given that an automated tool is used in this decision.")

    def send_explanation(self, on: date, by: str) -> str:
        self._check_event_date(on)
        if not self.decision.adverse:
            raise CaseError("Explanations in this flow are for adverse decisions.")
        from .explain import explanation_text

        text = explanation_text(self)
        self.explanation_sent_on = on
        late = " (late)" if on > self.explanation_due else ""
        self._record(on, by, f"Plain-language explanation sent{late}.")
        return text

    def receive_request(self, request: Request) -> None:
        self._check_event_date(request.received_on)
        if request.kind not in {"data_access", "correction", "review"}:
            raise CaseError(f"Unknown request type: {request.kind}")
        if request.kind == "correction":
            if request.field_name not in self.decision.data_used:
                raise CaseError("A correction must name a data field the tool used.")
            if not request.corrected_value:
                raise CaseError("A correction must say what the value should be.")
        if request.kind == "review" and not self.decision.adverse:
            raise CaseError("Human review in this flow is for adverse decisions.")
        self.requests.append(request)
        self._record(request.received_on, self.decision.subject, f"Requested {request.kind.replace('_', ' ')}.")

    def answer_data_access(self, on: date, by: str) -> dict[str, str]:
        self._check_event_date(on)
        request = self._open("data_access")
        request.resolved_on, request.resolution = on, "Data the tool used was sent."
        self._record(on, by, "Sent the data the tool used.")
        return dict(self.decision.data_used)

    def decide_correction(self, on: date, by: str, accept: bool, reason: str) -> None:
        self._check_event_date(on)
        if not reason.strip():
            raise CaseError("Say why a correction was accepted or declined.")
        request = self._open("correction")
        if accept:
            self.decision.data_used[request.field_name] = request.corrected_value
        request.resolved_on = on
        request.resolution = ("Accepted: " if accept else "Declined: ") + reason
        self._record(on, by, f"Correction to '{request.field_name}' {'accepted' if accept else 'declined'}.")

    def acknowledge_review(self, on: date, by: str, next_steps: str) -> None:
        """Confirm receipt and say how the review will run."""
        self._check_event_date(on)
        request = self._open("review")
        if request.acknowledged_on is not None:
            raise CaseError("This review request was already acknowledged.")
        if not next_steps.strip():
            raise CaseError("Say how the review will run, not only that the request arrived.")
        late = " (late)" if on > self.acknowledge_by(request) else ""
        request.acknowledged_on = on
        self._record(on, by, f"Review request acknowledged{late}. {next_steps.strip()}")

    def extend_review(self, on: date, by: str, reason: str, *, hold_outcome: bool) -> None:
        """Extend the review once. The adverse outcome is on hold until it closes."""
        self._check_event_date(on)
        request = self._open("review")
        if request.extended_on is not None:
            raise CaseError("A review can be extended only once.")
        if on > self.due_date(request):
            raise CaseError("Extend before the review is due, not after.")
        if request.acknowledged_on is None or request.acknowledged_on > self.acknowledge_by(request):
            raise CaseError("An extension needs an on-time acknowledgment. Earlier deadlines must be met first.")
        if self.decision.adverse and (self.explanation_sent_on or on) > self.explanation_due:
            raise CaseError("An extension is not available when the explanation is late.")
        if len(reason.split()) < 5:
            raise CaseError("Record a specific reason for the extension.")
        if not hold_outcome:
            raise CaseError("Put the adverse outcome on hold before extending the review.")
        request.extended_on, request.extension_reason = on, reason.strip()
        self.outcome_on_hold = True
        self._record(on, by, f"Review extended to {self.due_date(request).isoformat()}, outcome on hold. Reason: {reason.strip()}")

    def assign_reviewer(self, on: date, reviewer: Reviewer) -> None:
        self._check_event_date(on)
        self._open("review")
        name = reviewer.name.strip()
        if name.lower() in {"", TOOL_ACTOR, self.decision.tool_name.strip().lower()}:
            raise CaseError("A person must do the review. The tool cannot review its own output.")
        if name.lower() == self.decision.decided_by.strip().lower():
            raise CaseError("The reviewer cannot be the person who made the original decision.")
        if not self.decision.intended_use.strip() or not self.decision.limitations.strip():
            raise CaseError("Give the reviewer the tool's intended use and known limits first.")
        self.reviewer, self.review_assigned_on = reviewer, on
        self._record(on, "HR operations", f"Review assigned to {name}.")

    def reconsider(self, on: date, reviewer: str, outcome: str, rationale: str,
                   evidence: list[str]) -> str:
        """Record the review and return the response sent to the person."""
        self._check_event_date(on)
        request = self._open("review")
        if self.reviewer is None or reviewer != self.reviewer.name:
            raise CaseError("Only the assigned reviewer can record the review.")
        if outcome not in {"upheld", "changed"}:
            raise CaseError("Outcome must be 'upheld' or 'changed'.")
        if len(rationale.split()) < 10:
            raise CaseError("Write a rationale someone else could follow, not a one-line sign-off.")
        if not [e for e in evidence if e.strip()]:
            raise CaseError("List the primary evidence the reviewer looked at.")
        if any(r.kind == "correction" and r.resolved_on is None for r in self.requests):
            raise CaseError("Decide every pending correction before the review, so the review sees the right data.")
        corrected = [r.field_name for r in self.requests if r.kind == "correction" and r.resolution.startswith("Accepted")]
        if corrected and not all(f.lower() in rationale.lower() for f in corrected):
            raise CaseError(f"The rationale must say how the corrected data was weighed: {', '.join(corrected)}.")
        late = " (late)" if on > self.due_date(request) else ""
        self.review_outcome, self.review_rationale = outcome, rationale
        self.review_evidence = [e for e in evidence if e.strip()]
        self.outcome_on_hold = False
        request.resolved_on, request.resolution = on, f"Review {outcome}."
        self._record(on, reviewer, f"Human review completed{late}: decision {outcome}.")
        from .explain import review_response_text

        return review_response_text(self)

    def review_record(self) -> dict[str, object]:
        """The facts to keep about a finished review, in one place."""
        if self.reviewer is None or self.review_outcome is None:
            raise CaseError("There is no finished review to record.")
        request = [r for r in self.requests if r.kind == "review" and r.resolved_on][-1]
        return {
            "reviewer": self.reviewer.name,
            "authority": self.reviewer.authority,
            "training": self.reviewer.training,
            "independence": self.reviewer.independence,
            "received_on": request.received_on.isoformat(),
            "acknowledged_on": request.acknowledged_on.isoformat() if request.acknowledged_on else None,
            "assigned_on": self.review_assigned_on.isoformat(),
            "completed_on": request.resolved_on.isoformat(),
            "extension_reason": request.extension_reason or None,
            "evidence": list(self.review_evidence),
            "person_provided": request.detail or None,
            "tool_intended_use": self.decision.intended_use,
            "tool_limitations": self.decision.limitations,
            "tool_inputs": dict(self.decision.data_used),
            "tool_factors": list(self.decision.factors),
            "outcome": self.review_outcome,
            "justification": self.review_rationale,
            "keep_until": self.review_retain_until.isoformat(),
        }

    # ----- dates and status ------------------------------------------------

    @property
    def explanation_due(self) -> date:
        return self.decision.decided_on + timedelta(days=self.policy.explanation_days)

    @property
    def retain_until(self) -> date:
        return self._years_after(self.decision.decided_on)

    @property
    def review_retain_until(self) -> date:
        """Counted from the end of the review, the more cautious reading."""
        done = [r.resolved_on for r in self.requests if r.kind == "review" and r.resolved_on]
        return self._years_after(max(done)) if done else self.retain_until

    def acknowledge_by(self, request: Request) -> date:
        return request.received_on + timedelta(days=self.policy.acknowledge_days)

    def due_date(self, request: Request) -> date:
        days = self.policy.review_days if request.kind == "review" else self.policy.data_response_days
        if request.extended_on is not None:
            days += self.policy.review_extension_days
        return request.received_on + timedelta(days=days)

    def overdue(self, today: date) -> list[str]:
        items = []
        if self.decision.adverse and self.explanation_sent_on is None and today > self.explanation_due:
            items.append(f"Explanation was due {self.explanation_due.isoformat()}.")
        for r in self.requests:
            if r.kind == "review" and r.resolved_on is None and r.acknowledged_on is None and today > self.acknowledge_by(r):
                items.append(f"Review acknowledgment was due {self.acknowledge_by(r).isoformat()}.")
            if r.resolved_on is None and today > self.due_date(r):
                items.append(f"{r.kind.replace('_', ' ').capitalize()} request was due {self.due_date(r).isoformat()}.")
        return items

    # ----- helpers -----------------------------------------------------------

    def _years_after(self, d: date) -> date:
        try:
            return d.replace(year=d.year + self.policy.retention_years)
        except ValueError:  # 29 February
            return d.replace(year=d.year + self.policy.retention_years, day=28)

    def _check_event_date(self, on: date, before_decision: bool = False) -> None:
        """Validate before mutating state; the case history is chronological."""
        if not before_decision and on < self.decision.decided_on:
            raise CaseError("A case step cannot precede the decision.")
        if self.log and on < self.log[-1].on:
            raise CaseError("A case step cannot precede the latest recorded event.")

    def _open(self, kind: str) -> Request:
        for r in self.requests:
            if r.kind == kind and r.resolved_on is None:
                return r
        raise CaseError(f"No open {kind.replace('_', ' ')} request.")

    def _record(self, on: date, actor: str, what: str) -> None:
        self.log.append(Event(on, actor, what))
