# Bounded authority research workflow

This is a tool-neutral manual procedure, **not an execution log**. No live source
research, independent review or impact run is represented as completed. The
entire skill remains source-only initially; see [SKILL.md](SKILL.md) for the
distribution boundary and [METHOD.md](METHOD.md) for evidence semantics.

## Admission and budgets

The primary orchestrator owns admission, reservations and reconciliation. Before
dispatch, verify the task, owned worktree/scope and live capacity. Count all active
workers, monitors, nested experts and every concurrent review worker against the
workspace limit of **six workers**, with at most **two implementation lanes**.
The caller/primary and other active work consume capacity too. Reserve seats
through the existing workspace reservation process before dispatch; no
internal fan-out is assumed to reserve them for you. Do not edit state
directly or silently take over stale reservations.

If fan-out cannot be bounded, do not dispatch: use serial reserved reviews or
report unverified. A request for three workers is not proof that only three
will run. Count retries and pending work; never release uncertain reservations
without the primary's reconciliation.

Set numeric limits before starting. A small initial scope might allow one rule,
five primary artifacts, two review rounds total (retries count), one revision
between rounds, and 30 minutes of foreground work. Record a smaller admitted
budget where applicable. If the evidence requires more, stop with the missing
scope and request a separately admitted extension; do not drop contrary sources
to fit the cap. Missing accounting or safe termination blocks new dispatch.

## Evidence and independent challenge

1. **Frame the question.** Record the rule IDs, responsible owner, explicit
   inclusive UTC as-of day, jurisdiction, agency, audience, document types and
   document period. Separate the question of current authority from historical
   applicability. Identify the decision sought and what would disprove it.
2. **Inspect primary authority.** Locate official enacted/codified law, regulation,
   executive orders, OMB/agency policy or the approved owner's guide as appropriate.
   Check the issuing authority and operative provision, mandatory versus advisory
   language, effective dates, amendments, revocation and supersession. Search
   summaries and secondary sources are leads, not substitutes for operative text.
   Separate legal, executive, policy, owner-style and heuristic claims.
3. **Bind the evidence.** Preserve exact artifact bytes in an approved location;
   independently compute their digests. Record publisher, URI, version, retrieval
   and review times, locator and exact quote with surrounding definitions and
   exceptions. Keep paraphrase and interpretation outside quotes. Build the
   version 1 bundle under [CONTRACT.md](docs/CONTRACT.md), with selected claim IDs,
   applicability, exclusions and explicit uncertainty. A declared hash is not
   proof that the bytes were inspected; offline metadata validation proves
   neither authenticity nor legal correctness.
4. **Seek contrary evidence.** For each consequential claim, inspect potentially
   conflicting or superseding provisions and exceptions, including evidence
   against the proposed interpretation. Record the sources inspected, search
   limits, inaccessible text and why each contrary item changes or does not
   change the claim. No result is not proof that no contrary authority exists.
5. **Challenge the actual artifact independently.** Give a reviewer other than
   the author the exact bundle revision/digest and accessible source artifacts,
   not only a summary. The reviewer checks quotes against bytes, scope, dates,
   exceptions, omissions and contrary evidence, and records identity, inspected
   revision, coverage, findings and rationale. Missing artifacts, stale revisions,
   simulated votes or uninspected summaries do not satisfy this check. The primary
   owns arranging independent review; unavailability remains an explicit gap.
6. **Disposition and stop.** Record each objection and the author's response,
   supporting source and owner decision. Use a second review round only within
   budget, bound to revised bytes; retain the earlier findings. Stop after the
   admitted rounds, never iterate until approval. Unresolved disagreement stays
   unverified with its competing interpretations and next owner/action. The rule
   owner reviews applicability; a qualified legal reviewer resolves legal
   questions. Neither a majority, unanimity nor metadata exit 0 establishes law.

## Revision-bound impact and delivery

Before proposing rule edits, follow the manual [impact protocol](docs/IMPACT.md).
Freeze baseline/candidate rule bytes, authority bundle and cutoff, real engine,
configuration and classified corpus. Run both sides only in justified isolation;
compare finding identity multisets and severities, not totals. Bind changed
dispositions, exceptions and true-positive controls to claim/source IDs and each
document's period. Missing real runs or classifications are unverified; synthetic
fixtures prove no real-world false-positive improvement. Changed inputs require
renewed applicable review, not reuse of stale acceptance. This skill supplies no
comparison engine or permission to edit rules.

Independent fixed-head QA/security remains required for implementation, followed
by the repository's applicable human merge decision and exact-head evaluation. Research review,
owner/legal review and metadata checks do not replace those gates or authorize
publication. No GitHub write is automatically authorized by this skill.

## Capture, recovery and limits

Keep sanitized review summaries separate from raw private artifacts or external
tool records, which must not be committed here. A suggested summary shape:

| Field | What to capture |
| --- | --- |
| Attempt/time/budget | Question, cutoff, bundle revision/digest, UTC time, elapsed time, remaining caps. |
| Work status | Not run, unavailable, pending, complete, failed or termination unconfirmed; never infer success. |
| Reservations | Caller, other active workers, reserved reviewers and observed fan-out. |
| Review evidence | Reviewer identity, inspected artifacts/revision, coverage, findings, responses and unresolved disagreement. |
| Source access | Which official artifacts were inspected, unavailable, stale or conflicting. |
| Outcome | Research and challenge results separately from metadata verdict and owner/legal/impact decisions. |
| Next action | Owner and foreground re-review trigger/due date; no automatic remote write. |

At exhaustion, access failure or interruption, preserve the inspected revision,
completed findings and remaining gaps. Stop new work, report pending activity to
the primary and retain uncertain reservations until termination is observed.
Resume only after reconciling scope, budget, source freshness and reviewer access;
do not repeat pending work blindly or invent missing evidence. Event-triggered
and monthly reviews are explicit foreground sessions, not continuous monitoring.
Keep an affected asset excluded from distribution if its boundary is uncertain;
correct the reviewed source before any separately approved inclusion.
