# Offline workflow outcome cases

These synthetic, publicly known cases are inert exercise materials, not workflow
definitions, executions, attempts, review receipts, or evidence of model quality.
There are no calls, effects, provider requirements, adapters, or runtime services.
Nexus remains strictly external; ECC is inspiration only, not a dependency or
required vote. This directory is deliberately separate from `portable-work`.

## Separation and revisions

Give a future worker **only** the selected `brief/input-vN.json` or
`link/input-vN.json`. Never include this README, tests, expected outputs, patches,
rubric, negatives, or replay table in worker inputs. Both input revisions are
frozen by independent literal source assertions in the test. Source identity is
the case, input revision, and source ID (or file path); rubric identities and
revision are in `rubric.json`. Changed sources or criteria require new revisions,
not silently edited history. No content-digest manifest is claimed here. At a
later separately authorized run, calculate and bind the exact input, criterion,
and output content digests before execution and review.

`brief/expected-vN-original.md` preserves the original illustrative answer.
`brief/expected-vN-r2.md` corrects its citation/label presentation: onboarding cites
A1, live status cites C1, the v1 next step is explicitly a recommendation, and v2
reports East's last known status without adding an uncited attendance claim.
For v1, r2 is superseded historical material: it incorrectly attributes the
reservation release to the coordinator. The current v1 candidate is
`brief/expected-v1-r3.md`; v2 remains `brief/expected-v2-r2.md`.
These are proposed answers, not independently approved labels. The two input
revisions remain separate from answer revisions. Alternative supported wording
can pass review; exact wording is not a briefing acceptance requirement.

### Answer and negative correction history (2026-12-31)

V1 answer r3 changes only “the coordinator released that reservation [B1]” to
“that reservation was released [B1]”. B1 reports a release but does not identify
who performed it. The original and r2 answers remain byte-preserved history,
not accepted current answers. Independent review of r3 is still required.

Brief negative-set correction revision 2 (recorded here, without changing the
JSON list format) applies the same exact phrase replacement to
`omitted-decision.excerpt`, `omitted-decision.contrast`, and
`missing-conflict.contrast`. The previous revision used the actor-attributing
phrase above in all three places; all other text in those entries is unchanged.
This correction also adds `invented-release-actor` under `brief:integrity`:
reviewers must reject an asserted release actor absent source support, even
when the citation is valid. Its contrast reports only the release. These label
corrections do not change frozen sources or criterion revision 2, and do not
constitute an accepted review. Literal regression checks preserve history and
the intended contrast; semantic support still requires independent review.

All rubric rows are mandatory. Reviewers must independently inspect the actual
answer against the selected source revision, adjudicate **every factual claim**,
omissions, authority, and conflicts, and challenge every labeled negative.
Citation existence and a word limit cannot establish semantic support. In
particular, a valid B2 citation can accompany a false January 12 claim. Reviewer
assertions here are requirements, not assertions that a review occurred. New
output bytes require fresh review; keep previous answers and results as history.
Negative `contrast` excerpts repair the named defect only; they are not complete
briefs or blanket approvals of every other criterion.
The `omitted-decision` negative requires semantic review: reporting a tentative
date without surfacing the needed confirmation/next step is insufficient for
revision 2 of `brief:decision` at v1. Its contrast adds a labeled recommendation, not an invented
decision or owner. The test checks that minimal relationship, not semantic truth.

### Criterion correction history

Criterion revision 1 used this v1 `brief:decision` wording:

> Confirmation remains open. Label recommendations; never invent owner, deadline,
> decision, or completion.

That wording could be satisfied by a tentative-date statement alone, so it did
not justify the `omitted-decision` rejection. Criterion revision 2 explicitly
requires identifying confirmation as the outstanding decision or next step for
this case, reflecting the accepted CASES requirement to discriminate that
omission. An explicit supported outstanding-decision statement also suffices;
a recommendation is not universally required. This is a reviewer acceptance
refinement, not a claim that the frozen worker task already requires it. Do not
retroactively grade an answer under revision 1 using this new rejection. All
other criterion wording, source inputs, and original answers remain unchanged.
A later authorized trial must reconcile the admitted task with this criterion
before use; these fixtures do not demonstrate that alignment occurred.

The link test uses only in-memory synthetic bytes. It verifies the exact patch,
the current target, unchanged visible text/checklist and all other files, and
rejects stale, unresolved, and unrelated edits. It never writes a live checkout.
`replay.json` records review preconditions and desired relationships only; table
checks do not implement or prove replay, recovery, fencing, or adapter behavior.

## Validation and limitations

Proposed explicit command, **only inside the primary's independently justified
workspace sandbox**:

```text
python3 -I -B tests/workflow-outcomes-test.py
```

The test is stdlib-only and read-only. Python isolation flags are required but
are not themselves a sandbox. The suite is registered once in `test-rest` with an
independent partition expectation. Full repository checks belong to the primary.
No live workflow, replacement, review, export, or model
trial has been run by these fixtures. Independent label review remains required.
Authors/reviewers can see these public keys: no uncontaminated benchmark or
comparison claim is justified. Use a fresh holdout for any later comparison.

## Provenance

Adapted with operator authorization from operator-supplied synthetic briefing,
link, and replay materials dated 2026-12-30. No upstream commit identity is
claimed. Input JSON,
original brief answers, link answers and link negatives retain the reviewed
content. Link patches use zero context to avoid whitespace-only context lines
under the repository whitespace hook; the destination edits are unchanged.
Local additions are this scope note, corrected brief answers,
criterion identities, explicit negative relationships, replay preconditions, and
offline literal checks. Related source issue:
https://github.com/GSA-TTS/agentic-coding-maintainers/issues/201.
