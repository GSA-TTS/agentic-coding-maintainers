# Validation throughput: inventory and measurement plan

Proposed first planning slice for [#205](https://github.com/GSA-TTS/agentic-coding-maintainers/issues/205),
under #190 and its execution/qualification owners #195/#197. Source inspected at
`938077298a08e253f582c68637960db65a2a7df6`. No scheduler, hook, timeout, resource
allocation or active concurrency policy changes are made by this document.
Keep the current serial heavy-validation default until a profile is qualified
and explicitly approved. Re-pin this inventory before implementation.

## 1. Exact inventory boundary

The source inventory is the ordered recipe text at the pinned revision, not the
number of test cases printed by a runner. Parameterized tests and child commands
mean recipe counts are not process or resource bounds.

| Stage | Authoritative source at the pin | Inventory and dependencies |
| --- | --- | --- |
| Syntax | `Makefile:112–116` | Four recipe lines: one fixed `sh -n`, shell-file enumeration, Python AST compilation, JSON decoding. Prerequisite of both test partitions. |
| Foreground | `Makefile:10–12` | Two commands: foreground handoff and delivery suites. |
| Remaining tests | `Makefile:14–85` | 71 ordered commands; exact names/order remain in Makefile and `tests/ci-partition-test.py`. Do not maintain another hand-edited test list. |
| Integrity/static | `Makefile:119–124` | Five recipe lines: canonical skill inventory comparison, ShellCheck, forbidden paths, narrow token grep, final success marker. Four actual gates; the marker is not a check. Runs after selected tests. |
| Strict tool versions | `scripts/strict-check.sh:32–44` | Presence and exact-version checks for nine tools against `tools/precommit-versions.json`. |
| Strict execution | `scripts/strict-check.sh:46–50` | `make check`, core quality, staged Gitleaks, history Gitleaks, filesystem Trivy. Each has its own input contract. |
| File hooks | `.pre-commit-config.yaml` | Eight pinned generic hooks plus the always-run strict hook. Selection differs for all-files, staged files, merge-conflict and push invocations. |
| Managed host hook | Consumer installation, outside repository | Actual installed hook separately scans staged/pushed content and invokes the repository suite. Inventory it by digest before measuring; repository edits cannot silently replace its policy. |
| Hosted CI | `.github/workflows/ci.yml:17–90` | Separate foreground and remaining-check jobs, each with its own checkout; an always-run aggregate accepts only two successful jobs. Hosted secrets scan is directory Gitleaks, not the complete local staged/history/Trivy sequence. |

The existing local `.NOTPARALLEL: test` protects one shared checkout. Hosted
parallelism does not prove that local suites are safe to run concurrently.
`make -n` is not required for this inventory: static parsing counted 2/71/4/5
recipe lines without executing Make or candidate code. A future inventory
capture must retain exact source bytes and identify variable/recursive commands.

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

First compare **serial** against **at most two concurrent existing partitions**.
No finer sharding, adaptive scheduler, new VM allocation or receipt reuse in this
experiment. Run in one independently justified profile with declared aggregate
CPU/memory/process/storage/output/time budgets and fixed tool/source identities.
Failure to establish headroom means no launch, not an unlimited fallback.

The following thresholds are proposed acceptance targets, not activated defaults:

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
   activate parallel hooks or change ordinary 6/2 worker limits.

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

First implementation: bounded inventory/progress and timing capture integrated
with the existing runner, with synthetic fixtures for exact coverage/input binding.
Then an opt-in two-partition experiment after independent review of the selected
isolation/resource profile. Actual hook scheduling follows only qualified evidence
and explicit policy/rollout approval. Reconcile Makefile/strict-check owners before
edits; #199 currently owns test-registration changes. No parallel writer takeover.

Receipt reuse across validation/commit/push is a separate policy and implementation
decision under #205. Current hooks remain mandatory even when they repeat an
unchanged tree. No environment skip, forged receipt or timeout increase is
authorized by this plan. Normal isolated checks, fixed-head QA/security, current
CI and exact-head human merge requirements remain in force.

Validation of this document so far: static source inspection and recipe counting
only. No benchmark, concurrent candidate execution or runtime qualification was
performed. AI-assisted planning with OpenCode; historical observations are labeled.
