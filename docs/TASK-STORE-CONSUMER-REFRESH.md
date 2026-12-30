---
title: "Task-store W0: consumer and fixture source supplement"
description: "Bounded S/R/G contract refresh and discriminating fixture evidence, not migration or runtime approval"
status: proposed
tier: 2
date: "2026-12-30"
review_baseline: 0c548c4f0dcdf272d0f6fabf25fd64519049ce7d
source_sha: 0372a01fc587b3ab092b7d0bf9deea1c25a84e70
---

# Task-store W0: consumer and fixture source supplement

## Scope and source binding

This consolidates the bounded S1–S19, R1–R12/G1–G4 and reader-fixture audits for
[W0/A3](TASK-STORE-WORK-ITEMS.md), with source corroboration rather than adopting
analyst conclusions as approval. It supplements the [inventory](TASK-STORE-INVENTORY.md),
[re-pin delta](TASK-STORE-REPIN-DELTA.md), [native delta](TASK-STORE-NATIVE-DELTA.md)
and [D1/D8 decision record](TASK-STORE-W0-DECISION-EVIDENCE.md#recorded-human-decisions-d1-and-d8--2026-12-29).
It covers task-store use across **all workflows**, including review, monitoring,
intake and manual publication, not only coding. Particular native/manual profiles
remain narrower than that review scope.

D1 accepts the planning basis, not implementation adoption. D8 retains
`0c548c4f0dcdf272d0f6fabf25fd64519049ce7d` as the remaining-review baseline,
requires competing-work reconciliation and relevant-change refresh before
implementation, and leaves the interface provisional. **W0 remains incomplete;
W1 is not admitted.** No tracker row, historical pin/count, D2–D10 implementation
choice, fixture, schema or runtime is changed here. No native/backend, grant or
pilot activation, lock recovery, or release of retained UNKNOWN evidence follows.

The earlier audits report complete named S/R/G body reads at that baseline; this
author reread the specific source and fixture ranges listed below in the assigned
checkout at `0372a01fc587b3ab092b7d0bf9deea1c25a84e70`. The checkout's Git pointer,
HEAD and branch ref corroborated that revision. Relevant consumer behavior was
checked against the baseline findings, including paired baseline/current reads of
the full G2/G4 files and Makefile; no contrary behavior was found in these ranges. This is
**not** a complete intervening diff or a byte-equality claim. The primary's
separate selected-path Git binding from `c731688` to `0c548c4` does not establish
the `0c548c4` → `0372a01` delta, fixture identity, or a complete consumer census.
Exact-base Git verification remains primary-owned.

Unless explicitly labeled historical, citations below use the `source_sha` above.
`bin/` = `.agents/skills/workspace-orchestrator/bin/`; `skill-tests/` =
`.agents/skills/workspace-orchestrator/tests/`; `core` = `bin/orchestrator-state.py`.
Other paths are repository-relative. A citation `path:a–b` resolves to
`https://github.com/GSA-TTS/agentic-coding-maintainers/blob/0372a01fc587b3ab092b7d0bf9deea1c25a84e70/<path>#L<a>-L<b>`.
Statements are static observations or explicitly identified inferences, not
passing test results. Private audit records were navigation aids, not published
evidence or authority.

## Contract map: preserve differences, not just function names

Here **physical** means task/lease file access; **in-memory** means a supplied
record or binding; **transitive** means effects/validation through another module.
These labels are not claims that a module has no other I/O. Default core gates
accept schema 1 (converted in memory to 2) and 2; 3 needs `allow_bound`, 4 needs
`allow_native`, and 5 needs both (core:567–590). The ordinary nine task-writing
controllers below do not opt in; their accepted paths do not run native reverse
lease checks merely because the core implements them.

### Skill consumers

| IDs / modules under `bin/` | Task surface and schema | Lock, persistence and error contract; exact evidence |
| --- | --- | --- |
| S1 `candidate-binding.py` | Physical default-core task read/write; monitor journal side effects. | Two coordinator sections with poll-lock work between. Receipt replay fsyncs but skips fresh reservation verification; new binding verifies, writes and rereads. Acknowledgment failure retains the task receipt. Local `Refused` → exit 4; other exceptions → UNVERIFIED/3 (210–317). |
| S2 `execution-observe.py` | Physical default reads/writes plus cross-task enumeration. | Unlocked early read; initial locked section; per-case authorization lock spans launcher creation **and** `started` persistence; final locked write. DISPATCHING persists before spawn. Prior-attempt paths return before fresh `verify_reservations`. Exceptions → UNVERIFIED/3 (151–163,370–492). |
| S3 `execution-plan.py` | Physical default reads/writes; hashes controller modules. | Assessment reads **around** `assess`, not two adjacent reads; mismatch becomes UNVERIFIED. Admission locks, verifies and conditionally writes. Exception handler returns 3 (330–366). Nine-name manifest includes native observer, not assignment/standing journal modules (21–28,53–54). |
| S4 `foreground-delivery.py` | Physical task bytes through S11's decoder/reader, then default core validation. | One coordinator section, including no-request status and reservation verification. Status has no persist/revision bump. Ordinary changed actions write once; repair delegates persistence and returns `changed=False`. Catch-all UNVERIFIED/3 (421–428,499–502,553–594). |
| S5 `foreground-repair.py`; S8 `repair-apply.py` | S5 receives a record but reaches task persistence through its callback and S8; also reads artifacts. S8 CLI uses default core. | Caller-held repair window. Fresh apply has **two** persists (intent fence before target writes, then result); nonterminal reconcile has one, terminal domain replay none. S5 records a new reconciliation once even on terminal domain replay. S8 prepare conditionally writes separately. S5 budget projection mirrors write fields; S8 CLI exceptions → UNVERIFIED/3 (S5:202–208,260–339; S8:299–406). |
| S6 `foreground-adopt.py`; S7 `foreground-review.py`; S13 `review-reservation.py` | In-memory task mutations/validation with physical reservation, Git, packet or handoff dependencies; task persistence belongs to caller. | Preserve caller lock. S6/S7 verify reservations; S13 can publish/fsync handoff bytes. Their local `require` raises **ValueError**, not a module-local `Unverified`; outer callers may translate it (S6:35–37,270–302; S7:25–27,185–227; S13:26–28,145–253). `reservation-history.py:1–30` is only a structural presence probe, not validation. |
| S9 `repair-proposal.py`; S10 `review-accept.py`; S11 `review-collect.py` | Physical default task reads/writes; artifact operations are separate. | Single lock/read/verify/apply/conditional-write section; exceptions → UNVERIFIED/3 (S9:267–286; S10:166–183; S11:465–481). S11's strict artifact decoder is **not** the decoder used by its own `read_task` call. |
| S12 `review-evidence.py` | Physical default task access. | Status read unlocked; mutation locked. Both retain `validate_collected_retention` after read; changed mutation writes once; exception → UNVERIFIED/3 (684–713). |
| S14 `assignment-journal.py`; S17 `monitor-journal.py` | In-memory task/binding validation plus SQLite I/O and transitive core validation. Manual task/intent/request families 3/2/1 and 5/4/3; standing request 2 delegates to G1. | S14 validates original/reserved tasks with both gates, full binding/digest and exact family; does not itself read a task file (63–97,116–158). S17 validates native intent 3/4 through S14/core **even without assignment rows** (146–207,322–433). Metadata remains versions 1–7, not native version 8. Module caches retain live attribute calls (S14:63–74; S17:642–651); preserve typed `Invalid` / `JournalError` boundaries. |
| S15 `orchestrator-monitor.py`; S16 `runtime-observation.py` | S15 physical task/slot reads remain schema 1/2, monitor-only, legacy `ps`; durable journal access loads S17 transitively. S16 observes processes, not task files. | S15 repeats unlocked ownership reads, holds its own poll lock, writes monitor state, not tasks. Its JSON writer lacks a directory fsync. Its plain reader no longer matches core family decoding (185–272,404–450,448–543). S16 retains legacy route and adds bounded record-directed native observation; unknown is not absence or release proof (26–39,197–236). |
| S18 `foreground-admission.py`; S19 `review-handoff.py` | Supplied records, transitive S7 reservation/Git/packet reads. | Outer caller holds lock/persists S18 changes; S19 export returns a non-launch-authorizing bundle, rechecking fresh guard after construction. No direct task-file reader does not mean pure or I/O-free (S18:43–67; S19:195–249). |

Core `write_task` rereads retained state, increments revision/time, validates and
uses atomic replacement; it does not acquire the coordinator itself
(core:1017–1031). Replacement followed by failed directory fsync raises
`AmbiguousWriteError`, not proof that nothing persisted (258–287). Keep live
module attributes patchable: concrete fixtures patch `atomic_json`/`write_task`
in `skill-tests/foreground-adopt-cases.py:408–438` and `write_task`/`release_dir`
in `tests/cooperative-session-binding-test.py:135–155`.

### Root and standing consumers

| IDs / modules | Task surface and schema | Lock, persistence and error distinctions; exact evidence |
| --- | --- | --- |
| R1 `scripts/check-native-ownership.py` | Independent physical validator, 2/3/4/5, **not 1**. | No coordinator; retained descriptor fingerprints; static match is not live-worker authentication. Native reverse scan covers slots/lanes, not scopes. Fixed UNVERIFIED/CONFLICT codes, exits 3/4 (402–538,575–595). |
| R2 `scripts/prepare-task-claim.py`; R3 `scripts/prepare-approved-claim.py` | Physical R1-selected reads; effective cooperative preparation 3/5, not the whole R1 schema set. | No coordinator; R2 rereads around preflight/render; R3 additionally retains/reselects scope/slot and optional lane fingerprints around preparation. Fixed-code refusals remain caller-specific (R2:37–101; R3:55–84). |
| R4 `scripts/journal-claim-intent.py`; R5 `scripts/journal-approved-claim.py`; R7 `scripts/record-claim-observation.py` | Physical 3/5 task/lease reads feeding journal writes, not task writes. | Coordinator held across guarded append/durability; do not collapse pre-network, under-lock and post-write checks. R5 allows narrowly defined parent metadata changes from its own monitor-directory creation. R7 `show` is a separate read-only journal-history path with **no current task lookup** (R4:72–134; R5:72–227; R7:66–101,130–214). R5 maps BusyError to CONFLICT/COORDINATOR_BUSY (219–220), unlike ordinary S CLI catch-all/3. |
| R6 `scripts/observe-claim-intent.py` | Physical cooperative 3/5 task/lease and journal snapshot. | Intentionally unlocked repeated reads, not atomic snapshot; refuses SQLite recovery/WAL before read-only open; no mutation/migration. Native intent family 3/4 versus legacy 1/2 (62–167). |
| R8 `scripts/assignment-dispatch.py`; R9 `scripts/publish-github-assignment.py` | R8 `Store.task` uses R1 selection plus both core gates; ownership narrows to cooperative 3/5. R9 binding validation is in-memory, native branch loads S17/core; CLI delegates to R8 and therefore has transitive task effects. | R8 binds authority/store/locks/monitor identities around coordinator sections, then task and lease reads. Native manual task/intent/request/approval = **5/4/3/3**, legacy = **3/2/1/1**; weak native intent 3 is not dispatch authority (R8:90–286). Publisher catches through fixed-code `public_failure`, with fallback DISPATCH_OR_DURABILITY_UNVERIFIED and completion UNKNOWN (R9:165–187,270–279,321–341). |
| R10 `scripts/evaluate-workflow.py` | Physical enumeration, plain byte JSON then installation-core default validator (1/2); no task writes. | No lock or retained file fingerprints; private state/tasks directories, but fewer per-file guards than R1. Decode occurs outside validation's broad catch; JSON `RecursionError` is **not** in main's handler (27–29,44–124,142–157). This is source evidence, not an executed failure. |
| R11 `scripts/review-workspace-preflight.py` | Independent 1/2 envelope, whole task/reservation-tree snapshots; no task writes. | No coordinator; bounded descriptor walk/stamp checks, distinct budgets and fixed codes, not R1 privacy/link/owner enforcement (38–43,67–175,241–313). Captures tombstone subtrees but does not interpret them as intake recovery evidence. Rejects intake kind, standing gate's incomplete owner shape, and top-level qualification-evidence inventory (185–238,278,316–384). These are source-derived reactions, not compatibility qualification. |
| R12 `Makefile`, import/sync scripts | Package/manifest coupling, not a task-record API. | `Makefile:8–87,107–126` puts syntax before behavior and static checks afterward. Import copies selected assets; sync verifies canonical manifest before installation (`scripts/import-workspace-orchestrator.sh:11–62`; `scripts/sync-agentic-workspace.sh:13–43`). No runner or import was executed here. |
| G1 `bin/standing-grant.py` | In-memory original/reserved tasks; transitive core through S14. Legacy task 3, request/binding 2, Claimed intake only. | No task-file read in request validator; only `allow_bound=True`, then exact task/marker binding. Typed validation is not grant activation (428–490). |
| G2 `scripts/control-standing-grant.py`; G3 `scripts/execute-standing-grant.py` | G2 transitive R8 task reads and journal/gate effects; separate physical qualification artifacts. G3 routes to G4, not an independent reader. | G2 checks artifact bytes before/after human interaction and under lock; activation rereads task. Revocation changes selected journal state, not artifact bytes/history. Completion waits for gate, separately retries entry/acquisition, then holds coordinator through journal persistence and direct release (G2:63–213,216–358). G3 catches via publisher (1–26). |
| G4 `scripts/standing-grant-dispatch.py` | Transitive R8 selected tasks plus core enumeration and task lifecycle writes. | Explicitly rejects native **before ownership** (135–143). Persistent effect gate spans network and shared settlement (57–92,197–279); no stale takeover. Completion calls core ordered intake lifecycle under coordinator (336–354). Both R8/G4 fences use core `command_list` with both gates, **not** R1 decoding (R8:294–307; G4:95–116; core:2289–2294). |

**Retry exception that must not be flattened:** R8 `settlement_lock` catches
BusyError only around `enter_context`; guard/write/barrier/release/exit failures
after entry are not retried (310–324). Shared `_settle` orders guard → evidence →
durability barrier → terminal settlement → barrier → re-guard → core release;
unknown outcome returns with reservation pending (331–367). G4 `release_gate`,
however, catches BusyError around the **entire `with store.locked(): release_dir`
statement**, including body/exit (69–82), despite its narrower comment. Do not
extend the settlement entry-only characterization to this loop. This corrects
the first delta's lock-timing shorthand and bounds the native delta's settlement
statement; it does not change either historical document or the implementation.

Intake completion is not one generic task write: intent, slot/scope tombstone
rename and cleanup phases, then Done consume six revisions with barriers
(core:1518–1629). X11 is narrowed, not closed: operator-provisioned reviewed
artifacts are documented (`docs/STANDING-GRANT-EXECUTOR.md:31–87`), G2 checks
them, and G4 rereads them (41–49). No production creator or archive/disposal
implementation is established by this bounded review. Revocation is not deletion;
hashes and PASS strings are not proof of execution.

### Decoder and physical-read boundaries (F10 / D9 / D10)

| Reader | Preserve accepted input as well as refusal |
| --- | --- |
| Core | UTF-8 text; 1,000,000-byte bound. Raw decoded pairs select native on any `process_identity` key or integer schema/task-schema 4/5 at any depth. Repeated schema discriminators always refuse; other unambiguous legacy duplicates remain last-wins unless strict. Native input is reselected physically after the initial pathname read; selected-file equality/identity and ancestor checks do not constitute an atomic tree snapshot. No general float/nonfinite or decoder depth/string/container budget; not every ancestor must be private (290–383,478–492). |
| R1, inherited selected reads | UTF-8; all duplicates and all floats/nonfinite rejected; depth 32, strings 16,000 UTF-8 bytes, containers 2,000 entries; 1,000,000-byte input. Private selected directories and caller-owned private single-link regular files, retained fingerprints. This is not the core's mixed-family reverse-scan contract (R1:14,88–121,441–481; core:387–463,1888–1961). |
| S4 via S11 | Byte JSON decoding, caller bound, ancestor symlink refusal and no-follow regular-file read. All duplicates and **literal** nonfinite constants refused; overflow `1e999` is not rejected by `parse_constant`. No R1-style file privacy/UID/link checks or general tree budgets. Decoder acceptance remains subject to record/domain semantics (`bin/review-collect.py:53–88`). |
| R10 | Plain `json.loads(bytes)` preserves last-wins and decoder numeric/encoding behavior before default core semantics; 100,000 bytes per record, 500 tasks, 5,000,000 total bytes. Do not silently add R1 task-file permissions/link/float guards (27–29,60–109). |
| R11 | Byte JSON rejects duplicates/literal nonfinite, not general finite or overflow floats; envelope checks are separate and permit additional fields. Tree budgets: 1,000,000/file, 64,000,000 total, 4,096 entries, depth 16. Stamp/no-follow checks do not impose R1 private-file/UID/single-link policy (38–43,79–175,241–313). |

These differences require caller-specific positive and negative characterization,
not an assumption that “strict” means equal guards. In particular, do not tighten
R10/R11 numeric, encoding or metadata acceptance under an unchanged-behavior claim.

## Fixture evidence: discriminating is not the same as named or passing

**Discriminating** here means removal of the named guard would leave an otherwise
acceptable input on the inspected path; **non-discriminating** means another
visible check can explain the same refusal. Both judgments are static. “Not
established” below means within these read bounds, not repository-wide absence.

| Caller / property | Located evidence at source pin | What it does and does not establish |
| --- | --- | --- |
| S4 task duplicate | `skill-tests/foreground-delivery-test.py:639–661` appends final `foreground_control: {}`. | **Non-discriminating:** last-wins still fails required control fields (`bin/foreground-delivery.py:219–229`). Use an otherwise valid final value, raw and escaped spellings. Request NaN/oversize at fixture 609–614 does not qualify task decoding. |
| S4 status/ownership | Same fixture:544–563,565–595,663–684. | Positive status/replay byte preservation and no-request lane-loss refusal are present. Slot-loss and held-lock cases shown use an accept request; no-request slot/scope/lock coverage is not established here. Preserve status's lock/checks and zero writes. |
| R1 duplicate/size versus numeric/bounds | `tests/check-native-ownership-test.py:355–403`. | Valid-final raw/escaped revision and owner duplicates discriminate; valid task plus whitespace discriminates size. NaN/Infinity/7.0 replacing integer revision do **not** isolate a general float guard; deep top-level array fails object/task shape anyway; 1,001-character validation string targets field length, not the 16,000-byte parser budget. Direct otherwise-valid parser float/depth/container/string cases remain needed. Positive legacy multiline prose and schema-2 no-unrelated-scan behavior must survive. |
| R11 duplicate/size | `tests/review-workspace-preflight-test.py:214–244,435–466`. | Positive schema 1/2 envelopes present. Duplicate example lacks required fields; oversize is invalid `x` bytes: **both non-discriminating** for named guards. Valid-final duplicate and valid padded JSON are needed. Existing symlink/tree-depth cases are distinct from parser depth. |
| Native family/physical guards | `skill-tests/dual-format-core-test.py:27–52,55–85,122–140,208–437`. | Valid-final pid/ticks/scope-token duplicates, escaped discriminators, symlink/release checks and mixed-family **positive legacy duplicate** behavior are present. Family-erasure cases can also fail semantics. Explicit duplicated `task_schema_version` and a non-symlink reverse-scope ownership counterexample are not established by these ranges. Native setup injects schema and mocks observation, not production creation/qualification. |
| R2–R7 inheritance and replacement | `tests/prepare-task-claim-test.py:143–172,355–385`; `tests/journal-approved-claim-test.py:169–243`. | Positive legacy/native preparation and changed-content rereads are concrete; R5's own mkdir permits size/time changes and unchanged or +1 directory nlink while preserving identity/permissions/task/leases. Do not turn that positive exception into a refusal. These examples are not a complete R1 inherited suite or same-content inode/ancestor replacement matrix for every caller. |
| R8/G4 decoding versus settlement | `tests/assignment-dispatch-test.py:455–466,979–1065`. | Native manual versions, family refusal, target-pending journal checks and settlement fault boundaries are present. Journal `TARGET_PENDING` is **not** raw task input through either fence enumerator. Generic settlement failures do not establish each decoder/physical error's public mapping. Direct `Store.task`, both fence paths, same/changed-content replacement and caller-specific no-effect/error assertions remain unestablished here. |
| R10/R11 accepted inputs | R10 fixture `tests/evaluate-workflow-test.sh:116–142,184–214`; R11 positive envelopes above; reader source table. | Positive canonical review/task and finding-disposition behavior is present, not a complete numeric/encoding/privacy characterization. Add acceptance alongside refusal characterization if W7 is admitted; do not substitute R1 expectations for these readers. |

No fixtures were implemented or executed. W6 remains conditional on W1/D9;
W7 remains conditional on W0/D10. The finite missing distinctions are task-path
S4 decoding/status checks, independent parser budgets, per-caller physical
replacement/ownership behavior, both real fence enumerators, and positive
compatibility/error mapping—not a request to begin a new implementation layer.

## Historical corrections and remaining evidence

The tables correct the inventory's S5 “no I/O” shorthand (transitive persist),
S8 “three persists” (three sites across different paths), S6/S7/S13 failure types,
R9 “no task I/O” when applied to the whole CLI, and any assumption that S15's
plain decoder still matches core. They corroborate the native delta's dual gates,
5/4/3/3 manual chain, S17 transitive load and nine-module manifest without
retroactively certifying its historical blobs or renewing old counts/absences.

A3 also includes non-task dependencies: the public claim codec permits exact
lowercase `[bot]` only for captured authors, not claim actors, and accepts finite
floats in captured JSON (`scripts/native-claim.py:63–85,135–160,242`). The observer
validates canonical numeric repository pagination links but constructs named
requests itself (`scripts/observe-github-claims.py:55–76,127–189,230–239`), rather
than following arbitrary Link URLs. These are not R1 task-parser rules. Makefile
check ordering is mapped in R12; complete transport/CI/history reconciliation is
not inferred from those excerpts.

| Remaining W0 evidence | Bounded next action, not a new admission |
| --- | --- |
| Source/history/census (A3, F/U/X) | Primary binds selected working-tree bytes to both baseline/current Git objects and identifies intervening relevant changes. Finish external inbound/wrapper/dynamic-record call chains and shared-dependency remainders (`review-run`, `review-packet`, `review-source-map`, native observer/transport); reconcile actual changed files, not just summaries. Do not renew historical enumeration counts or non-consumer classifications without their search universe. |
| Document/install census (U1/U8/X3, U3/U5/U7/U9) | Record the remaining exact Markdown ranges and installation/compatibility populations. Prior full analyst document reads do not equal exhaustive current census. Qualification artifact creation/retention/archive/disposal and stale coordinator recovery remain separately bounded questions; no automatic deletion or lock-clearing procedure is supplied here. |
| Fixtures/runtime (U2/X8, W6/W7) | Complete the distinctions above and patch-surface mapping only after existing dependencies/decisions permit it. Primary executes reviewed checks in the independently justified sandbox, retaining exact-revision transcripts and independent QA/security. Source support, fixture presence and mocked observations are not actual-backend qualification. |
| Live decisions/dependencies (U4/X1, D2–D10) | Orchestrator reconciles competing work and owning-repository state before implementation; retain explicit dispositions, D2/D6 prerequisites and provisional interface. Preserve six-worker/two-lane limits, #154 UNKNOWN/pending reservation and #158 pause. No remote state was checked here. |

## Exact author read manifest

Inclusive ranges below are the actual current-checkout reads, not the earlier
analysts' full-body manifests. Narrow searches additionally located local
`require`/reservation/persist sites in `foreground-*.py`, loader/cache sites in
S17, R9 delegation, G4 artifact recheck, core intake functions, codec login use,
observer pagination, and named tests in the R2/R5/R8/dual-format suites. Search
hits alone are not full-body inspection or exhaustive absence evidence.

| Paths (prefixes as defined above) | Read ranges |
| --- | --- |
| `docs/TASK-STORE-INVENTORY.md`; `docs/TASK-STORE-REPIN-DELTA.md`; `docs/TASK-STORE-NATIVE-DELTA.md` | 45–244; 35–186; 1–213 |
| `docs/TASK-STORE-W0-DECISION-EVIDENCE.md`; `docs/TASK-STORE-WORK-ITEMS.md`; `docs/STANDING-GRANT-EXECUTOR.md` | 1–160; 1–187 before edit; 31–91 |
| `bin/orchestrator-state.py` | 245–594; 863–893; 1017–1072; 1320–1417; 1518–1631; 1888–1976; 2289–2296 |
| `bin/candidate-binding.py`; `bin/execution-observe.py`; `bin/execution-plan.py` | 210–321; 75–166,215–272,370–496; 21–55,330–370 |
| `bin/foreground-delivery.py`; `bin/foreground-repair.py` | 45–144,201–233,421–505,540–598; 195–339 |
| `bin/foreground-adopt.py`; `bin/foreground-review.py`; `bin/repair-apply.py` | 260–302 (require also located at 35–37); 185–227 (require at 25–27); 299–406 |
| `bin/repair-proposal.py`; `bin/review-accept.py`; `bin/review-collect.py`; `bin/review-evidence.py` | 267–290; 166–187; 45–89,465–485; 684–717 |
| `bin/review-reservation.py`; `bin/reservation-history.py`; `bin/foreground-admission.py`; `bin/review-handoff.py` | 1–34,145–253; 1–30; 1–91; 195–249 |
| `bin/assignment-journal.py`; `bin/monitor-journal.py`; `bin/standing-grant.py` | 60–174; 146–209,322–433,604–621,642–653; 414–503 |
| `bin/orchestrator-monitor.py`; `bin/runtime-observation.py` | 185–275,404–551; 1–55,180–236 |
| `scripts/check-native-ownership.py`; `scripts/prepare-task-claim.py`; `scripts/prepare-approved-claim.py` | 14–28,88–127,402–570,575–599; 30–104; 45–110 |
| `scripts/journal-claim-intent.py`; `scripts/journal-approved-claim.py`; `scripts/observe-claim-intent.py`; `scripts/record-claim-observation.py` | 72–145; 68–227; 60–167; 55–102,130–214 |
| `scripts/assignment-dispatch.py`; `scripts/publish-github-assignment.py` | 90–368; 60–107,155–194,270–293,321–345 |
| `scripts/evaluate-workflow.py`; `scripts/review-workspace-preflight.py` | 1–160; 30–394 |
| `scripts/control-standing-grant.py`; `scripts/execute-standing-grant.py`; `scripts/standing-grant-dispatch.py` | 1–376; 1–26; 1–402 |
| `scripts/native-claim.py`; `scripts/observe-github-claims.py` | 60–79,135–161 (actor/author uses located at 85,242); 55–76,127–192,230–239 |
| `Makefile`; `scripts/import-workspace-orchestrator.sh`; `scripts/sync-agentic-workspace.sh` | 1–132; 1–65; 1–65 |
| `skill-tests/foreground-delivery-test.py`; `skill-tests/dual-format-core-test.py`; `skill-tests/foreground-adopt-cases.py` | 540–695; 1–440; 405–440 |
| `tests/check-native-ownership-test.py`; `tests/review-workspace-preflight-test.py`; `tests/prepare-task-claim-test.py` | 340–421; 214–253,435–479; 143–182,355–389 |
| `tests/journal-approved-claim-test.py`; `tests/assignment-dispatch-test.py` | 169–248; 455–521,979–1068 |
| `tests/evaluate-workflow-test.sh`; `tests/cooperative-session-binding-test.py` | 95–214; 112–169 |

Additional paired baseline reads: G2 `scripts/control-standing-grant.py:1–376`,
G4 `scripts/standing-grant-dispatch.py:1–402` and `Makefile:1–132` in the retained read-only audit
checkout whose HEAD was read as `0c548c4f0dcdf272d0f6fabf25fd64519049ce7d`.
No file in that checkout was edited. No commands, imports, tests, installs,
builds, staging, commits, remote operations or nested agents were used. Git
cleanliness/blob identity and validation execution are not certified by these reads.

AI assistance: GPT 6 Astra in OpenCode, source inspection and documentation only.
Primary-owned isolation, exact-head independent reviews and human delivery
decision remain required.
