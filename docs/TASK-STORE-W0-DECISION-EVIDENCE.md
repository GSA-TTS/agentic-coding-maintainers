---
title: "Task-store W0: bounded decision and evidence checkpoint"
description: "Current-source read manifest, recorded D1/D8 planning decisions and remaining W0 evidence gaps; not migration approval"
status: proposed
tier: 2
date: "2026-12-29"
source_sha: 0c548c4f0dcdf272d0f6fabf25fd64519049ce7d
---

# Task-store W0: decision and evidence checkpoint

## Scope and authority

This documentation-only checkpoint belongs to [#167](https://github.com/GSA-TTS/agentic-coding-maintainers/issues/167)
and [W0/A3](TASK-STORE-WORK-ITEMS.md). It supplements, rather than replaces, the
[historical inventory](TASK-STORE-INVENTORY.md), [first re-pin delta](TASK-STORE-REPIN-DELTA.md)
and [native/manual delta](TASK-STORE-NATIVE-DELTA.md). **W0 is not complete; W1 is
not admitted.** No historical pin, count, finding or tracker row is rewritten.

The task handoff reports PR #206 merged, #167 OPEN, and the operator's approval
to deliver #206 and continue W0 documentation. Those are reported orchestration
facts, not live GitHub observations by this author, and authorize neither D1/D8
implementation-basis adoption nor extraction. The tracker records the earlier
operator choice of a Markdown work record instead of new issues (lines 48–58 at
the source pin). That is distinct from D7's issue-creation question.

The inspected planning documents label their D1–D10 material as proposals or
recommendations. After the initial draft, the operator explicitly accepted the
D1 planning basis and set the D8 remaining-review scope, as recorded below.
Implementation adoption remains deferred. The source author did not search
issue/PR discussions or operator history; this does **not** claim that no other
decision exists elsewhere. Reconcile any additional decision with the owning
issue and retain its explicit disposition, date, revision, scope and reference.

Preserve 6 workers / 2 implementation lanes, #154's UNKNOWN evidence and pending
reservation, and #158's pause. This document activates no runtime, native creation,
backend, grant or pilot, and authorizes no lock removal or remote effect. Native
backend qualification remains separate from source support and unit fixtures.

## Bounded read manifest

All ranges below were statically read in the assigned worktree at
`0c548c4f0dcdf272d0f6fabf25fd64519049ce7d`; its `.git` pointer, worktree HEAD and
branch ref were read to corroborate the pin. These are working-tree reads, not a
historical blob comparison or a clean-tree verification. `bin/` below means
`.agents/skills/workspace-orchestrator/bin/`; all other paths are repository-relative.
Permalink form: `https://github.com/GSA-TTS/agentic-coding-maintainers/blob/0c548c4f0dcdf272d0f6fabf25fd64519049ce7d/<path>#L<start>-L<end>`.

| Source path | Actual read ranges (inclusive) | Use / limit |
| --- | --- | --- |
| `docs/TASK-STORE-INVENTORY.md` | 1–448 | Historical definitions of S/R/F/U/D and proposed migration; embedded source pin remains `159bc1fc7593fc420d0d6d580199ddc7edea08dc`. |
| `docs/TASK-STORE-REPIN-DELTA.md` | 1–310 | Historical G/X definitions and amendments; embedded source pin remains `5b137bade94121e63ba6a80284e6ee03d11ced4f`. |
| `docs/TASK-STORE-NATIVE-DELTA.md` | 1–213 | Bounded native/manual findings and recommendations at `c731688d2439e051ea08692901c613bf2a3f195a`; not renewed wholesale here. |
| `docs/TASK-STORE-WORK-ITEMS.md` | 1–172, before this edit | Conditional dependencies and operator tracking choice. |
| `docs/PORTABLE-WORK-ROADMAP.md` | 1–150 | Planning/ownership boundaries, not fresh remote reconciliation. |
| `bin/orchestrator-state.py` | 290–594; 863–892; 1017–1071; 1888–1977; 2289–2295 | Family decoding, native profiles, dual gates, lock/read/write, native release and reverse checks, enumeration. Constants at 42–43 additionally located by targeted search. |
| `bin/execution-plan.py` | 1–65 | Nine-module list, historical manifest shapes and hashing. |
| `bin/review-collect.py` | 53–88 | Separate byte decoder and bounded symlink-refusing reader. |
| `bin/foreground-delivery.py` | 560–594 | S4 uses that reader under coordinator lock; verifies reservations, then conditional writes. |
| `scripts/check-native-ownership.py` | 88–122; 429–483 | R1 decoding and physical selected-file guards, not full validator audit. |
| `scripts/assignment-dispatch.py` | 162–371 | R8 selected reads, ownership, guard, native envelope, fence and shared settlement. |
| `scripts/standing-grant-dispatch.py` | 57–144; 188–196 | Persistent gate, fence, legacy-only standing admission and shared settlement delegation. |
| `scripts/control-standing-grant.py` | 50–99 | Qualification artifact selection/hash checks; not full lifecycle. |
| `.agents/skills/workspace-orchestrator/docs/OPERATOR-GUIDE.md` | 210–354 | Recovery boundaries; this is the skill document, not a root `docs/OPERATOR-GUIDE.md`. |
| `docs/WORKSPACE-CLEANUP.md` | 90–124 | Separate `tmp/cleanup/.lock` and cleanup recovery. |
| `docs/CLAIM-PUBLISHER-PROTOCOL.md` | 350–399 | Retained UNKNOWN and explicit assignment-only abandonment deferral. |
| `docs/STANDING-GRANT-EXECUTOR.md` | 1–100 | Human qualification installation, pre-provisioned artifacts and retention requirements. |
| `docs/SCOPED-AUTONOMY.md` | 125–140 | #154/#158 preservation; not a new pilot-state observation. |
| `docs/NATIVE-PROCESS-QUALIFICATION.md` | 1–65 | Documented unqualified backend/production claims and manifest boundary. |

Targeted searches located core function definitions/constants, S4's read site,
the operator-guide path and #154/#158 documentation. No enumeration/absence/count
search from the historical inventory was rerun. No code, imports, tests, builds,
installs or commands were executed; no remote reads or writes occurred. Test
coverage below is an outstanding evidence requirement, not a passing result.

Private analyst guidance was used only to select questions to corroborate. Its
reported U1/U8/X3 reads are not this author's read manifest, retroactive
certification of the old pins, or an exhaustive Markdown census. Only the ranges
above are independently read for this checkpoint; the guidance itself is not
published as evidence.

## D1–D10: planning decisions and remaining implementation choices

Defaults in the original inventory remain planning defaults. The dated D1/D8
dispositions below are explicit human decisions; the other recommendations are
supported by bounded source observations but are not adopted here.

| ID | Recommendation for consideration | Decision / evidence still required |
| --- | --- | --- |
| D1 | Retain the historical inventory and amend the planning basis with the two deltas and this bounded checkpoint. | **Planning basis accepted, 2026-12-29; implementation adoption deferred.** See the recorded decision below. |
| D2 | Keep the minimal API provisional; forward **both** `allow_bound` and `allow_native` without widening caller permissions. Leave unexpressed held-lock windows with their owners. | API/lock choice after caller review. Core 567–590, 887–891, 1017–1031 and 2289–2294 expose the independent gates; standing gate lifetime is not a single task write (`standing-grant-dispatch.py:57–92`). |
| D3 | Require tester-assisted control-flow review of S1/S2/S4/S8 and R8/G4 before replacing sections with `apply`. | Repeated calls versus held lock remains unresolved. R8 310–367 retries coordinator entry only, with guard → evidence → barrier → settlement → barrier → re-guard → release; UNKNOWN returns with reservation pending. G4 188–194 delegates to it. Historical S1/S2 launch/receipt and S8 persist paths were not re-read here. |
| D4 | Keep reservations and ordered lifecycle effects outside the first storage seam. | Human scope disposition; preserve native full-owner/reverse-lease checks (core 1888–1961) and physical release selection (1047–1071), not merely task-id/token matching. No lifecycle migration is proposed here. |
| D5 | Document layout/family and validator authority before migrating readers; retain independent readers and account for transitive journal/core loads. | Per-reader leave/contract/route choice; full R/S15 and transitive-load refresh remains. R8 167–176 still uses R1 selected reads, not core `read_task`; the native delta's S15/R9 load findings remain bounded prior evidence. |
| D6 | Defer extraction until manifest and retained-plan/rollback effects are explicitly accepted. Hash any delegated seam module in the same change. | Human accept/defer choice, plus separate assignment-journal/standing-grant coverage decision. The nine-name list (`execution-plan.py:21–28,53–54`) contains neither module; shared settlement does not automatically include them. Preserve retained bytes; do not repair old plans by editing them. |
| D7 | Retain the conditional Markdown tracker and its recorded operator choice. | This is not authorization to create issues, admit W1–W7 or choose their implementation. Any change to that tracking choice needs its own explicit disposition. |
| D8 | Finish A3 and every affected consumer/citation/assumption/test refresh, checking competing work and relevant changes before implementation. | **Remaining review baseline and scope set, 2026-12-29:** `0c548c4f0dcdf272d0f6fabf25fd64519049ce7d`; interface selection provisional. This manifest is not the exhaustive refresh. |
| D9 | Keep S4 separate pending caller-equivalent strict-mode fixtures. | Human keep/add choice; core native physical reads do not settle equivalence. S4's byte decoder rejects duplicates/literal nonfinite constants and its reader has caller bounds/ancestor checks (review-collect 53–88; foreground-delivery 565–569). Explicitly decide the R8/G4 fence enumeration behavior too. |
| D10 | Keep root readers separate until per-reader equal-guard evidence exists. | Human keep/equal-guard choice. R1 refuses every float and bounds depth/strings/containers (88–122), with private selected directories/files (441–481); core 290–383,478–492 is not that contract. Preserve each caller's accepted inputs, refusals, sequencing and errors, or request an explicit behavior-change decision. |

### Recorded human decisions: D1 and D8 — 2026-12-29

The workspace operator (@wz-gsa) explicitly supplied the following decisions in
the maintainer orchestration conversation after reviewing the D1/D8 request.
The primary retained that direct response and added this record after the source
author's initial draft; it is not inferred from PR #206's merge or an agent vote.

> D1: Accept the inventory and supplements as the W0 planning basis; defer implementation adoption.
> D8: Complete the remaining W0 review against 0c548c4, reconcile competing work, and refresh relevant changes before implementation. Keep interface selection provisional.

The abbreviated baseline resolves to
`0c548c4f0dcdf272d0f6fabf25fd64519049ce7d`, the merged PR #206 revision. D1
accepts the inventory and supplements for finishing W0 with the gaps below
retained. D8 directs the remaining review at that baseline, including competing
work reconciliation and a relevant-change refresh before implementation. It
does not select an interface or assert that those reviews are already complete.
These decisions alone do not complete W0/A3 or admit W1; the remaining evidence
and W1's D2/D6 gates still apply. Delivery of this document needs its own
exact-head review and human merge decision.

## Remaining evidence, without duplicating the historical inventory

| IDs / work | Bounded progress and remaining gap | Next evidence owner/action |
| --- | --- | --- |
| A3; S1–S19, R1–R12, G1–G4 | Selected core/R1/R8/G4/S4 paths above corroborate the native delta. Full post-5b137ba change/call-site/citation/test reconciliation remains, including public claim codec/observer and check-order changes, journal validators and complete G bodies. A diff stat is not this audit. | W0 owner inventories the actual implementation base after live dependency reconciliation; include dynamic and in-memory consumers, not just matching task paths. |
| F1–F10 | F4's current nine-module list, selected F7 dual gates and F10 guard differences are corroborated; F2 control flows, F5 bypass enumeration, F6 transitive loads, F8 monitor probe and F9 patchable attributes still need full current mapping. F1 validator copies and F3 distributed capacity constants are not exhaustively rechecked. | Refresh findings individually; keep historical seven/eight-module and 6/2 evidence at its original pins. No old absence/count/byte-equality claim is renewed. |
| U1, U8; X3 | Prior analyst document reads do not close the historical unread list. The guide 218–223 says stale coordinator-lock recovery is separate; 320–348 supplies no removal procedure. Core 863–884 refuses an existing lock and fences normal release. Cleanup 90–119 addresses **`tmp/cleanup/.lock`**, not `locks/coordinator.lock`. | Record remaining current document ranges/census before ADR. A supported stale coordinator-lock removal procedure is not established by these reads; do not invent one. Preserve evidence and escalate recovery separately. |
| U2; X8 | Static source cannot establish contention, crash recovery, fsync outcomes or backend qualification. | Primary runs reviewed fixtures only in the approved isolated sandbox and retains exact-revision transcripts. |
| U3, U5, U7, U9 | External installs/host record populations, dynamically built paths and profile byte parity are not inspected. | Maintainer identifies installs/compatibility populations; W0 owner traces dynamic paths; primary checks parity in isolation. Do not publish private state. |
| U4; X1 | Earlier R8 refresh and this selected reread do not establish current competing-work or issue/PR state. | Orchestrator performs live owning-repository/dependency/decision reconciliation before implementation. |
| U6; X5, X10 | No current Makefile/workflow/release-file audit or aggregate-gate execution here. | Refresh runner/check-order implications within A3; classify remaining non-consumers from content, not filenames alone. |
| U10, U11; X4, X6, X7; W6/W7 | Historical located fixtures and the native delta's fixture list are not a complete current refusal matrix. R11/S15 reactions to intake, standing gates, tombstones and qualification evidence remain to qualify; mixed-family fence behavior needs discriminating fixtures. | Map cases to exact caller/guard and input family, then isolated execution before any affected reader migrates; see below. |
| X2, X11 | Only G2 artifact-selection lines 50–99 were read here. Executor docs 31–87 require operator-provisioned, retained artifacts and rechecks; this narrows the provisioning question, not the complete creator/reader/retention/cleanup lifecycle inventory. | Read complete G1/G2/G4 and trace adjacent-store lifecycle/consumers. Do not equate qualification hashes or PASS strings with actual execution. |
| X9 | Prior delta resolved its two historical core digests; this checkpoint reads the current module list, not a full manifest dictionary or checksum comparison. | Preserve the historical result; collect exact-base manifest/rollback evidence if extraction is chosen. |

**W6:** prove S4 task-path duplicate, literal nonfinite, ancestor-symlink and
caller-size refusals without weakening or silently tightening decoding. Include
its no-request status path: lock/reservation checks, no write/revision bump, and
missing slot/scope/lane and held-lock cases. Explicitly cover both fence sites
(`assignment-dispatch.py:303`, `standing-grant-dispatch.py:98`) using core
`command_list`, whose family-sensitive read is not R1's always-strict reader.

**W7:** make per-reader cases discriminate the intended guard using otherwise
valid records: duplicate keys (including escaped keys and repeated family
discriminators), floats/nonfinite/overflow, encoding, size/empty input, bounds,
symlink/private-component, regular-file/link/owner/mode and replacement/change
checks. Include mixed legacy/native families, reverse leases, reread sequencing
and caller error mappings. Do not require a formerly permissive reader to gain
new refusals under a claim of unchanged behavior. Test presence alone is not a
passing run or equal-guard proof. W6/W7 retain their existing blocked dependencies.

The publisher protocol 382–389 explicitly defers UNKNOWN abandonment; process
disappearance is not termination proof. Neither this recovery gap nor completion
of documentation reads authorizes releasing #154, resuming #158 or clearing locks.

AI assistance: GPT 6 Astra in OpenCode, static inspection and drafting, with
primary transcription of the subsequent explicit human D1/D8 decisions.
Primary-owned isolated checks and independent fixed-head review remain required
before delivery; human acceptance is separate from those checks.
