# Validation throughput: inventory and measurement plan

Proposed first planning slice for [#205](https://github.com/GSA-TTS/agentic-coding-maintainers/issues/205),
under #190 and its execution/qualification owners #195/#197. Source inventory
refreshed on 2026-12-30 UTC from the integrated worktree supplied by the orchestrator
at main revision `52e75568e6f9af4ba49c448fda4f5d5b29d9e439`.
No scheduler, hook, timeout, resource allocation or active concurrency policy
changes are made by this document. Approval is to deliver the plan, not to
activate a benchmark or parallelism.
Keep the current serial heavy-validation default until a profile is qualified
and explicitly approved. Re-pin this inventory before implementation.

## 1. Exact inventory boundary

The source inventory is the ordered recipe text at the pinned revision, not the
number of test cases printed by a runner. Parameterized tests and child commands
mean recipe counts are not process or resource bounds.

| Stage | Authoritative source at the pin | Inventory and dependencies |
| --- | --- | --- |
| Syntax | `Makefile:114–118` | Four recipe lines at 115–118: one fixed `sh -n`, shell-file enumeration, Python AST compilation, JSON decoding. Prerequisite of both test partitions. |
| Foreground | `Makefile:10–12` | Two recipe commands at 11–12: foreground handoff and delivery suites. |
| Remaining tests | `Makefile:14–87` | 73 ordered recipe commands at 15–87; exact names/order remain in Makefile, checked against the explicit inventory and insertions in `tests/ci-partition-test.py:24–111,132–153`. Do not maintain another hand-edited test list. |
| Integrity/static | `Makefile:121–126` | Five recipe lines at 122–126: canonical skill inventory comparison, conditional ShellCheck, forbidden paths, narrow token grep, final success marker. Four gate recipes; ShellCheck can report SKIP if absent, and the marker is not a check. Runs after selected tests via recursive Make at 107–111. |
| Strict tool versions | `scripts/strict-check.sh:32–44`; `tools/precommit-versions.json:2–11` | Presence and nine exact-version checks for nine tools; the JSON also pins the generic hook revision. |
| Strict execution | `scripts/strict-check.sh:46–52` | Five top-level gate commands at 46–50: `make check`, core quality, staged Gitleaks, history Gitleaks, filesystem Trivy. Line 52 is only a success marker. Each gate has its own input contract. |
| Core quality | `scripts/core-quality-check.sh:4–21` | Six tool invocations at 10–13,18–19: Ruff, Pyright, Bandit, ShellCheck, actionlint and offline zizmor. Roots, tracked-file enumeration and workflow globs differ; line 21 is only a success marker. |
| File hooks | `.pre-commit-config.yaml:2–20` | Eight generic hooks at 5–12 pinned by revision at 3, plus one local strict hook at 15–20 (`always_run`, no filename arguments). Selection differs for all-files, staged files, merge-conflict and push invocations. |
| Managed host hook | Consumer installation, outside repository | Actual installed hook separately scans staged/pushed content and invokes the repository suite. Inventory it by digest before measuring; repository edits cannot silently replace its policy. |
| Hosted CI | `.github/workflows/ci.yml:17–90` | Two validation jobs at 17–71, each with its own checkout: foreground runs `make test-foreground` at 31; remaining runs `make check-rest`, core quality and directory Gitleaks at 53,55,71, after pinned tool installation. One always-run aggregate at 73–90 accepts only two successful jobs. Hosted scanning is not the complete local staged/history/Trivy sequence. |

The existing local `.NOTPARALLEL: test` protects one shared checkout. Hosted
parallelism does not prove that local suites are safe to run concurrently.
Method: read the full draft and the seven repository sources named in the table
as line-numbered text; manually count contiguous Make recipe lines (2 foreground,
73 remaining, 4 syntax, 5 static) and inspect the partition fixture's explicit
inventory and insertion logic. No parser, Make (including `make -n`), test, import
or candidate code was executed. The fixture source is an inventory cross-check,
not a passing test result. The revision binding is supplied by the orchestrator;
this static refresh did not independently query Git or GitHub. A future inventory
capture must retain exact source bytes and identify variable/recursive commands,
including `$(MAKE)` at `Makefile:108,111`; line counts do not expand those commands.

## 2. Inputs and isolation

Every invocation must freeze an input manifest before dispatch. At minimum:
repository and parent revisions; complete index entries/modes; working-file bytes
and modes; included untracked/ignored filesystem content by each gate's actual
scope; required Git history; submodule state; tool versions/binaries; configuration,
environment allowlist, hook selection, architecture and execution-domain identity.
Secrets are not public manifest content: use private bounded evidence and
content digests according to existing handling policy.

| Gate | Preserve these semantics when partitioning |
| --- | --- |
| `git ls-files --cached --others --exclude-standard` consumers | Both index inventory and current tracked/untracked working bytes; an archive of HEAD alone is insufficient. |
| Canonical inventory | Actual skill files, executable modes where relevant, exclusions and manifest bytes; mutable test outputs must not race the final comparison. |
| Staged Gitleaks | Original index-versus-parent delta, not a synthesized clean commit that loses the staged boundary. |
| History Gitleaks | The required original history/ref reachability; shallow or truncated transfer is not equivalent. |
| Filesystem secret scans | The same bounded intended filesystem scope, including content not selected by Git enumeration. Do not silently remove ignored files from scope. |
| Behavioral fixtures | Independent scratch/HOME/cache/socket/port namespaces; explicit shared resources and descendant cleanup. Separate directories alone do not establish isolation. |

Keep immutable source snapshots and private per-partition writable scratch in the
qualified guest. Shared caches must be proven safe or isolated. Never share a
mutable index, test-generated manifest, temporary namespace or credential-bearing
control socket merely because jobs have different names. Parent host and guest
budgets are one hierarchy, not independent pools. Preserve #194's eventual
reservation seam; initial measurement uses a fixed reviewed operation envelope.

## 3. What existing timings establish

The following observations are retained from the earlier draft; their underlying
logs were not re-read during this source-only refresh.

Retained local validation logs show that full checks are repeated by current
validation/commit/push policy. A recorded hosted run, `43958299851`, had roughly
5m33 foreground, 10m22 remaining tests and about 11 minutes elapsed under separate
hosted checkouts. These are historical observations, not measurements of the
current source or a prediction for local hardware.

A later local base-update invocation reached the fixed 1,500-second timeout
while the host was heavily contended. Its last observed progress was in
`import-sync-test.sh`; no test assertion failure or successful aggregate was
recorded. Cleanup was checked separately. Quiet guest metrics did not establish
host headroom. Retain timed-out attempts in throughput/tail statistics rather
than dropping them as outliers or counting passing prefixes as complete runs.

Illustratively, parallelizing two otherwise independent durations F and R changes
their ideal contribution from F+R to max(F,R), before transfer, startup, contention
and post-gate costs. It does not eliminate serial prerequisites or repeated hook
invocations. Do not report this arithmetic as a measured speedup.

## 4. Predeclared qualification experiment

After measurement/progress capture and separate experiment approval, first compare
**serial** against **at most two concurrent existing partitions**.
No finer sharding, adaptive scheduler, new VM allocation or receipt reuse in this
experiment. Run in one independently justified profile with declared aggregate
CPU/memory/process/storage/output/time budgets and fixed tool/source identities.
Failure to establish headroom means no launch, not an unlimited fallback.

The following thresholds are proposed acceptance targets, not activated defaults.
Numerical runtime/resource ceilings, host/guest pressure thresholds, freshness
windows and control-plane response budgets remain unresolved; all must be
predeclared for the selected profile before any experiment, not tuned afterward:

1. Freeze candidate, serial baseline, workload inventory and isolated environment.
   Measure total invocation wall time, per-stage time, CPU time, peak attributable
   memory, swap activity, storage high-water/growth and cleanup outcome.
2. Use five paired repetitions for cold-cache and five for warm-cache profiles,
   alternating serial/parallel order. Cold means disposable validation cache reset
   only, never destructive host cache flushing. Warm means the same declared cache
   provenance. Do not combine profiles or extrapolate five samples into a p99 claim.
3. Require at least **20% lower median full-invocation wall time** in each profile,
   and no greater than **10% regression in the slowest observed invocation**.
   Timeouts/failures count as unsuccessful qualification, not excluded timings.
4. Every pair must remain inside predeclared aggregate resource ceilings. Reject
   OOM, uncontrolled swap growth, exhausted scratch/inodes, leaked descendants,
   incomplete cleanup or lower control-plane responsiveness. Freeze numerical
   memory/storage/swap/control-plane response budgets for the selected environment
   before running; missing budgets block the experiment.
5. Show equivalent command/input coverage and outcomes. Measure transfer/startup
   and post-test scanner costs inside wall time. Report both elapsed benefit and
   increased resource-time cost; faster elapsed time alone is not sufficient.
6. If any target fails, preserve serial operation, report the unqualified profile,
   and diagnose before another bounded experiment. Passing an experiment does not
    activate parallel hooks or change the limits of six active workers and two
    implementation lanes, or the serial heavy-validation default.

Headroom evidence must be interval-based and cover host and guest CPU pressure,
memory pressure and swap rates, storage and uncontrolled external workload.
The initial qualification plan must name its freshness window and low/high-water
thresholds before execution; #191/#192 own these semantics. One static CPU count
or one low-load sample cannot authorize additional workload.

## 5. Dependency graph and completion semantics

Proposed local execution graph:

```text
freeze inputs + verify tools + reserve operation
  -> syntax / bounded preflight
  -> [foreground snapshot, remaining-tests snapshot] (qualified maximum two)
  -> reconcile immutable inputs and every partition result
  -> post-test integrity + required quality/security gates
  -> aggregate receipt + cleanup evidence
```

The precise placement of quality/scanners needs measured conflict analysis; do
not infer parallel safety from this diagram. Preserve each gate's original
semantics. A successful invocation runs the complete required inventory exactly
once. Every attempt accounts for unstarted, failed, skipped, cancelled, timed-out
and unverified work; any missing required success prevents aggregate success.
Syntax failure may stop downstream tests, but must not bypass required cleanup.
Process exit, cancellation request, descendant stop and durable result differ.

Bound per-stage output, expose start/completion/elapsed status incrementally, and
retain sanitized final evidence. Progress is not success. Cancellation/failure
must stop new launches and retain uncertain issued work until reconciliation.
Do not kill unrelated host tasks to achieve a benchmark result.

## 6. Discriminating negative cases

- Omit staged changes, an untracked input, required history, a submodule binding
  or scanner-visible ignored content: reject the snapshot/coverage claim.
- Mutate a source/index/config/tool after capture: refuse stale applicability;
  never let equal branch names substitute for exact inputs.
- Hold a shared fixture resource, collide on scratch/socket identity, or replace
  a directory during setup: refuse or isolate, without overwriting another job.
- Syntax failure starts no dependent tests. Partition failure, timeout, skipped
  job, unknown exit or lost receipt cannot yield a green aggregate.
- Crash before/after launch acknowledgement and during cleanup: preserve evidence
  and charges; restart cannot invent success or repeat uncertain effects.
- Inject host pressure while guest metrics look healthy: deny expansion/new work.
  Same tests with fresh healthy evidence may proceed within the qualified bound.
- Exercise omitted/duplicate inventory entries and reordered results; every
  successful receipt binds the full expected inventory, not merely two job labels.
- Replay a valid receipt against changed inputs or a narrower policy: refuse reuse.
  This tests future design refusal only; receipt reuse is not enabled here.

## 7. Delivery and authority

Proposed first implementation: minimal bounded inventory/progress and timing
capture integrated with the existing runner, with synthetic fixtures for exact
coverage/input binding.
Then an opt-in two-partition experiment after independent review of the selected
isolation/resource profile. Actual hook scheduling follows only qualified evidence
and explicit policy/rollout approval. The task's integration context records #199's
test-registration work as delivered by merged #208, not an active ownership
reservation. Reconcile current Makefile/strict-check ownership before any future
edits; this historical status is not a live GitHub verification or permission to
take over another writer's scope.

Receipt reuse across validation/commit/push is a separate policy and implementation
decision under #205. Current hooks remain mandatory even when they repeat an
unchanged tree. No environment skip, forged receipt or timeout increase is
authorized by this plan. Normal isolated checks, fixed-head QA/security, current
CI and exact-head human merge requirements remain in force.

Validation of this document so far: static source inspection and recipe counting
only. No benchmark, concurrent candidate execution or runtime qualification was
performed. AI-assisted planning with OpenCode; historical observations are labeled.

## 8. Implemented first slice: strict gate boundaries

The strict-boundary slice narrows the initial implementation to progress only;
timing and the broader measurement/qualification design above remain deferred.
The historical inventory pin and line references in section 1 are retained, not
relabelled as current measurements. This slice adds one recipe,
`python3 -I -B tests/strict-progress-test.py`, to `test-rest`, bringing remaining
test recipes from 73 to 74 (foreground remains two). The independent partition
inventory registers that recipe once. No partition or concurrency changes occur.

After the unchanged tool/version preflight, `scripts/strict-check.sh` emits fixed
stderr lines around each of its five original direct foreground commands:

```text
strict gate: start <gate-id>
strict gate: returned-zero <gate-id>
```

The ordered IDs are `make-check`, `core-quality`, `gitleaks-staged`,
`gitleaks-history`, and `trivy-filesystem`. Each ID is a literal in the script;
no command output, input metadata or environment value is interpolated. Writes
are best effort: each marker alone runs in a short-lived guarded subshell so a
closed stderr reader's SIGPIPE cannot terminate the main shell at that write.
There is no global signal-ignore trap. Commands, arguments,
order, repository-root selection, inherited environment, stdin/stdout/stderr,
index/history selection, `set -euo pipefail`, and the final `strict checks: PASS`
remain unchanged. Gates remain direct, with unchanged sessions and signal
dispositions; only marker writes gain subshells, not a supervisor. There is no
conditional gate-command wrapper, failure trap or
failure-summary inference. Validate-only and preflight failures emit no gate
boundaries. A start without returned-zero is **incomplete observation**, not a
diagnosis of failure, timeout or cancellation. Returned-zero records only that
command's zero exit, not independent validation of its findings or cleanup.

Granularity is intentionally coarse: `make check` and core quality each expose
one outer boundary, not per-test/analyzer progress. Direct invocation can expose
these lines before a gate finishes; standard pre-commit buffers hook output, so
this is **not a live hook display**. No heartbeat, elapsed time, JSONL journal,
output capture/cap, retry, scheduler, gate process/session change, skip or reusable
receipt is added to the runner. Markers are not durable or authenticated evidence.

The new guest-only fixture copies the actual strict script into a synthetic root
with fixed pins and a closed PATH. Recording make, core and scanner replacements
prevent recursive execution of the real suite. Independently specified argv and
order expectations cover all five gates and version probes; byte-level stream
assertions include stdin consumption, stdout and stderr. Distinct failure codes
test every gate's stop boundary. Fixtures also cover missing/mismatched tools,
validate-only, another starting directory, sentinel Git/Make environment, and
failed observer writes. Read-only stderr covers descriptor errors; a separate
closed-reader stderr pipe covers SIGPIPE with quiet successful gates and a
distinctive gate failure. That regression compares candidate exit, stdout and
recorded calls against a fixed verbatim original runner from base
`0372a01fc587b3ab092b7d0bf9deea1c25a84e70`, embedded in the fixture rather than
derived by stripping candidate markers or retrieved using Git at runtime.
A pipe handshake holds a gate until the test has read
its start boundary; no sleep establishes ordering. A separate interruption case
signals only a fixture-owned process group and checks for no false success.
This does not qualify production descendant cleanup, real scanner scope,
actual Git index/history contents, resource budgets or pre-commit presentation.
Those require separate sandbox validation and, where applicable, qualification.

Implementation evidence at authoring is source inspection only. The primary
orchestrator must record targeted/full guest checks and fixed-head review before
claiming validation; no benchmark or timing/speedup result is claimed here.
