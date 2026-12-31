---
title: "Solo-maintainer standing promotion and merge authority"
description: "Inert proposal for a bounded objective, retaining exact-head delivery gates"
status: "proposed"
date: "2026-12-31"
decision_makers: ["Maintainers (review pending)"]
---

# Solo-maintainer standing promotion and merge authority

**PROPOSED — not approved or activated.** This decision accompanies the candidate
policy amendment; it is not instructions for the current session.
Source date is 2026-12-31 UTC; operator direction was received on local December 30.
Authority belongs to [#66](https://github.com/GSA-TTS/agentic-coding-maintainers/issues/66);
integration belongs to [#70](https://github.com/GSA-TTS/agentic-coding-maintainers/issues/70).
No new epic, approval service or general grant is proposed.

## Goal and recommendation

The operator wants continuous delivery of the accepted Agentic Workflows
initiative while working as the solo maintainer: use the existing admission,
isolated validation, independent review and delivery processes without repeated
draft-promotion and merge prompts for covered work. Continuous delivery means
continuing eligible work, not ignoring blockers or claiming unattended monitoring.

Recommend a **narrow standing human decision for this objective**, rather than
inferring permission for arbitrary future work. It would replace repeated
per-head merge prompts only within the scope below; exact-head evidence and
normal repository enforcement would remain mandatory.

Today, [AGENTS.md](../../AGENTS.md), [CONTRIBUTING.md](../../CONTRIBUTING.md) and
the canonical [scoped autonomy contract](../SCOPED-AUTONOMY.md) require an explicit
human decision for every exact merge head. They remain controlling. This proposal
cannot merge itself, activate authority, or override loaded harness instructions.
Existing per-action implementation, publication and review authority remains
unchanged; unrelated authorized work should continue while adoption is pending.

## Proposed scope and lifetime

| Binding | Proposed boundary |
| --- | --- |
| Repository | `GSA-TTS/agentic-coding-maintainers` only, on the approved GitHub host. Identity continuity is resolved internally by the existing GitHub adapter. No inheritance after rename or into another repository. |
| Objective | The already accepted Agentic Workflows initiative and verified bounded prerequisites, explicitly recorded at adoption. Issues, task admission and agents cannot expand it. |
| Actor | Authenticated `wz-gsa`, verified by immutable publisher identity, through the admitted primary controller session. No alternate account or credential installation. |
| Effects | Promote an eligible task-owned draft PR; submit a normal expected-head-SHA-guarded **squash** merge to **`main`**; permit configured automatic deletion of that PR's merged remote task branch only. |
| Duration | This objective/session continuation while the operator remains the solo maintainer, ending on objective completion, revocation or transition to collaborative development. No perpetual or organization-wide permission. |

The proposed standing decision would retain the human instruction and identity,
policy revision, objective boundaries, session binding and permitted effects.
Each promotion/merge evaluation would separately record repository/PR identity,
exact head and base, method, evidence, authority reference and observed result.
An agent-set approval flag or model vote would never supply authority.

Revocation would stop new covered dispatch immediately; already-issued effects
would still require observation and settlement. Restart would not silently carry
authority forward: first re-establish the operator instruction through the trusted
channel, current policy, session ownership, revocation state and live remote state.
Missing or conflicting evidence would pause covered actions, not unrelated work.
Collaborative development would require the existing approval/CODEOWNER transition,
not extension of this solo exception.

A changed head would invalidate the previous review/check and merge evaluation.
Under the proposed policy, a still-covered new head could proceed after fresh
exact-head evidence and all gates, without another human merge prompt. Scope,
actor, base, method or policy changes would require a separate human decision,
not reinterpretation of the original instruction. Under today's policy, changed
heads still require new exact-head human approval.

## Gates retained for proposed operation

1. Verify task admission, branch/worktree ownership, owned paths and semantic
   independence. Integrate prerequisites in order; no dependent PR may be stranded
   by merged-branch auto-deletion.
2. Obtain actual independent adversarial QA and security inspection of the complete
   fixed head in a separate checkout. Repair supported findings and re-review;
   author self-certification, role-labelled prose and unverifiable votes do not count.
3. Complete required validation only in independently justified isolation, with
   exact source, tool and environment bindings. Verify current hosted required
   checks from the correct producers. Failed, absent, skipped, pending or
   inaccessible required checks are not passing evidence.
4. Immediately before promotion or merge, recheck authority and live head/base,
   applicable repository rules and CODEOWNER obligations, resolved threads,
   dependencies, acceptance and draft status. Promotion must be observed before
   merge eligibility; promotion itself proves neither readiness nor merge success.
   Re-evaluate if promotion triggers new checks. Submit only the normal guarded
   merge; no force-push, self-approval, review dismissal or administrator bypass.
5. Inspect PR body, all commit text reaching the base and final squash text for
   lifecycle effects. Use neutral issue references unless separate authorization
   names every affected issue. Record intended effects durably before submission.
6. Observe the remote outcome. An ambiguous merge response remains **UNKNOWN**:
   reconcile the retained request against live PR/head/merge identity before any
   further attempt; never blindly replay or create a new operation to evade the
   fence. Submission, desired-state satisfaction and proven merge are distinct.
7. Preserve local branches/worktrees, dirty operator edits, evidence, unresolved
   operations and version lineage during integration. Remote branch auto-deletion
   is not local cleanup authority or permission to rewrite historical records.

## Unchanged separate decisions and prohibitions

This proposal does not authorize issue closure/reopening (including indirect or
cross-repository closing keywords), PR closure without merge, live repository
rename/cutover, package registration or release, deployment, privileged workflows,
service/controller installation, grant activation/renewal, credentials, protection
changes, human-text overwrite, arbitrary branch deletion or scope expansion.
Auto-merge enablement and merge-queue admission remain separate human decisions;
a direct standing merge decision would authorize neither. Foreign repositories
and branches remain outside scope. Existing bypass, force-push and self-approval
prohibitions remain prohibitions, not optional gates waived by this proposal.
Policy amendments themselves would still need separately reviewed exact-head
human approval. The [existing executor candidate](../STANDING-GRANT-EXECUTOR.md)
supports synthetic issue creation/additive assignment, not this merge proposal.

## Alternatives and tradeoff

| Alternative | Benefit | Cost / disposition |
| --- | --- | --- |
| Keep per-head human decisions | Explicit human checkpoint for every revision; current rule needs no migration. | Repeated prompts interrupt the requested solo delivery flow; retained until coherent adoption. |
| Standing decision for this objective | Matches the operator's request while retaining exact-head scrutiny and bounded effects. | Requires durable scope/revocation evidence and careful restart/race handling; **recommended prospectively**. |
| Broad unbounded standing authority | Fewer intervention points across future work. | Exceeds the request and increases accidental scope/lifecycle effects; rejected. |

## Adoption checklist — all prospective

- [ ] Adopt through a coherent policy amendment at its reviewed exact head, with
  human approval under the **current** rules. This decision may accompany that
  amendment; no separate proposal-approval round is required. Approval or merge
  of this proposal alone changes no active policy and activates no standing decision.
- [ ] Review `AGENTS.md` Ownership/Coordinated Work, `CONTRIBUTING.md`,
  `docs/SCOPED-AUTONOMY.md` action matrix, lifetime and merge rules, and
  `docs/HUMAN-REVIEWED-DELIVERY.md` together. Define the narrow promotion/merge
  and automatic remote-deletion exception without weakening the default HUMAN
  classification or the separate structured-grant activation boundary.
- [ ] Review consumer entrypoints: `docs/REPOSITORY-SETUP.md`,
  `docs/PR-DESCRIPTIONS.md`, `docs/CLAIM-PUBLISHER-PROTOCOL.md`, and canonical
  `.agents/skills/workspace-orchestrator/` guidance (`SKILL.md`,
  `docs/OPERATOR-GUIDE.md`, `docs/MAINTAINER-SERVICE.md`,
  `examples/commands/orchestrate-start.md` and affected profiles). Keep reusable
  guidance consumer-neutral. Update installed `.opencode/` command/profile copies,
  provenance and hashes only where changed; verify parity and restart consumers.
- [ ] Review `tests/scoped-autonomy-contract-test.py` and
  `tests/fixtures/scoped-autonomy/{README.md,scenarios.json,grant-example.json}`.
  The current test explicitly classifies `merge` as `HUMAN` and detects changing
  it to `SCOPED`; do not simply delete that protection. Preserve default-policy
  scenarios and add explicit covered-exception and refusal scenarios below.
- [ ] Qualify any future execution path independently, including durable
  pre-submit evidence, expected-SHA races, restart/revocation and UNKNOWN recovery.
  Documentation fixtures demonstrate consistency, not a working merge executor.
  Run required repository and strict checks in the workspace sandbox and obtain
  independent QA/security on the exact amendment head before requesting approval.
- [ ] After legitimate adoption, reconcile repository and loaded harness/consumer
  instructions, explicitly retain the bounded human standing decision and verify
  current live state before first use. Conflicting instructions mean no activation.
  Retain a revocation path and preserve all historical decisions and pending effects.

### Manual review examples, not executed tests

| Hypothetical situation | Proposed result after adoption only |
| --- | --- |
| Covered task/head, verified actor, all gates met | Promote eligible draft; recheck and submit guarded squash merge to `main`; observe result. |
| Changed head with stale QA or checks | Stop; obtain fresh fixed-head review/check evidence. With unchanged covered scope, no repeated human merge prompt afterward. |
| Wrong repository/objective/actor/base/method; revoked or unreconciled restart | No covered dispatch; resolve authority separately. |
| Missing independent review, failing/skipped checks, unresolved thread or dependency | Block promotion/merge until the gate is satisfied. |
| Unauthorized closing keyword or non-merged branch deletion | Refuse that effect; obtain separate authority or remove it through authorized edits and re-review. |
| Merge response lost, including across restart/revocation | Preserve UNKNOWN and reconcile; no blind retry or evidence reset. |
| This proposal alone, green CI or an agent approval boolean | Zero new authority; current exact-head human decision remains required. |

These examples specify intended review coverage only. This document supplies no
executor, test results, live approval, activated grant or evidence of enforcement.
