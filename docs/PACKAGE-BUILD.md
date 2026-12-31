# Inspection-only candidate build

This is BUILD for issue #125, not DOCTOR or release delivery. Distribution
`gsa-agentic-workflows`, import `agentic_workflows`, source version **0.7.0**;
`version.txt` must agree with `.release-please-manifest.json`. One conventional
backend: Hatchling 1.33.0. Zero runtime/optional dependencies. The console entry
supports help and `--version` only. No workspace command, installed dispatch,
source checkout discovery, provider, Nexus integration or state mutation exists.

## Three boundaries

1. **Source preflight** runs the full existing source inventory, including the
   excluded skills, copied profiles and provenance. It reads only exact selected
   files for staging. `.import`, `tmp` and the other opaque exclusions stay opaque.
   Unclassified roots and extra covered files still fail closed. Never copy an
   entire checkout into the artifact build stage to satisfy the source census.
2. **Stage/sdist closure** is the explicit `INPUTS` plus `GENERATED` set in
   `packaging/build_rules.py`. Independent artifact expectations live in
   `tests/packaging/expected-artifacts.json`. The source report is retained as
   `packaging/source-report.json`; the identity outside the payload binds its
   digest, every source input's path/mode/size/hash, recipe digest, backend, version
   and caller-expected revision. Generated files are not source inputs and are
   refused in a source snapshot: no circular hashes. Source inventory is not
   rerun in the sdist, because the excluded trees are deliberately absent.
3. **Payload** contains only LICENSE, version, the workspace contract and the
   generated inspection descriptor. A separate manifest lists sorted paths,
   ordinary file type, mode, size, SHA-256, origin, owner and owned flag. The
   identity and manifest are package resources outside the tar. No wheel hash
   is embedded in itself. No full skill, controller, local config or private kit
   is included in any layer.

The caller must retain the prebuild identity digest outside the stage and pass
it as `WORKFLOWS_BUILD_BINDING` to Hatchling. The hook refuses missing references,
extra/missing/changed inputs and regenerated resource mismatches. This is byte
consistency against a caller reference, **not publisher authentication**. A
malicious backend hook is executable code: inspect source/sdist and independently
verify the externally retained source/recipe binding *before* invoking a backend,
inside the sandbox. A digest reported by the same artifact cannot authorize it.

`--expected-revision` is explicitly a caller-trusted expected revision, not a
Git observation. This tool never invokes Git. Before losing `.git`, the primary
must independently verify the exact clean commit and bind that observation to
the retained prebuild digest. Dirty draft tests cannot supply clean-source proof.
The inventory's historical `reviewed_base` is not misrepresented as the build head.

## Sandbox procedure (primary executor only)

First qualify and retain the hashed offline builder lock described in
`tools/packaging/README.md`. With a quiescent physical source path, an empty
caller-owned build parent, network disabled, pinned CPython and locked tools:

```text
python -I -B scripts/build-workspace-payload.py --source /sandbox/source --stage /sandbox/stage-a --expected-revision <externally-verified-commit>
# Retain JSON binding_sha256 as BINDING outside the stage.
# In stage-a; write all backend outputs OUTSIDE the stage:
WORKFLOWS_BUILD_BINDING=<BINDING> python -I -B -m hatchling build -t sdist -d /sandbox/dist-a
# Using the reviewed source-side tool, NOT a script executed from an unchecked archive:
python -I -B scripts/build-workspace-payload.py --sdist /sandbox/dist-a/gsa_agentic_workflows-0.7.0.tar.gz --stage /sandbox/sdist-stage --expected-binding <BINDING>
# In sdist-stage, no .git, excluded skill trees or full checkout:
WORKFLOWS_BUILD_BINDING=<BINDING> python -I -B -m hatchling build -t wheel -d /sandbox/wheel-a
WORKFLOWS_BUILD_PYTHON=/sandbox/build-tools/bin/python python -I -B scripts/check-packaging.py
python -I -B tests/package-inventory-test.py
```

The sdist reader validates every member in bounded memory before creating a fresh
stage. It never uses extractall. The only extra sdist member is Hatchling's
`PKG-INFO`, checked for name, version and no dependencies; it is not a recipe
input. Exact closure is checked again before each backend invocation. All stage
files are 0644; the fresh root is 0700. No source writes, cleanup of existing trees,
or installations occur. A failed write leaves an unselected partial stage for
explicit caller reconciliation. Use a quiescent, caller-owned parent; a writable
hostile parent is not an isolation boundary.

Repeat from a different root with changed source timestamps/order, comparing
payload, manifest, identity, sdist and wheel bytes independently. Record every
outer difference; identical payloads alone do not prove reproducible wheels.
Retain artifact SHA-256, actual counts/sizes, source/recipe/lock identity, OS,
architecture, interpreter and timestamp policy outside artifacts. Test the **same
wheel digest** out of tree on separately qualified macOS and glibc Linux. No
installed qualification is claimed by source tests. Primary owns full `make check`,
pinned all-files pre-commit, validation of the integrated quality/pytest gates and
independent review.

## Format and limits

Payload is sorted USTAR ordinary files only, 0644, uid/gid 0, empty owner/group,
mtime 0; gzip has empty filename, mtime 0 and compression level 9. No local paths,
usernames or clock values enter generated metadata. Limits apply before staging:
64 members, 240 UTF-8 path bytes, 2 MiB per file/compressed archive, 8 MiB expanded
tar/content. They cover the exact small closure with provisional headroom, **not
measured release ceilings**. The source inventory retains its separate bounds.
The primary must record measured baseline and justify/freeze these candidate
limits before release qualification. Gzip inflation is bounded; link/hardlink,
special member, noncanonical path, case/Unicode collision, prefix conflict,
unexpected mode, hash/provenance mismatch, extra/missing and truncated inputs fail.

Archive preflight checks the bounded physical 512-byte records before tarfile's
logical iteration. Only canonical ordinary USTAR headers are admitted, using
stdlib header parsing/checksums and round-trip serialization; owner/group fields
must be normalized, unused header bytes and file padding must be zero. Physical
headers are capped at 64, data records by the expanded-byte ceiling, and at least
two zero terminator records plus entirely zero trailing bytes are required.
PAX local/global metadata and GNU long-name/link/sparse extensions are refused,
not silently resolved or omitted from the member count. A backend's PAX *format*
does not require extension records for this exact short ASCII input closure.
Actual pinned-backend regression builds must continue to pass this stricter
physical contract; no extension exception is assumed. Corrupt DEFLATE raises the
same fixed, redacted refusal as other rejected compressed input, before staging.

Independent artifact member expectations are version templates, filled only from
matching source version/release-manifest inputs. The actual backend test covers
both the current version and a matching synthetic patch-version change without
editing repository release files. Mismatching versions remain refused.

## Recovery / remaining qualification

Discard only a verified disposable stage or retain its partial state for review;
no previous installation, workspace or authority selection is changed. No version
bump, publication, release setting, CI permission or scanner change belongs here.
The primary supplied the reviewed hashed build/test lock; no uv qualification is
claimed. Pending: actual offline locked-builder sandbox results and size
measurements, clean committed source binding, outer-byte reproducibility, full
quality gates, fixed-head reviews and installed-platform proof. The dedicated
wrapper now registers the exact packaging suite in test-rest and the existing CI
check job, with separate hash-locked build tooling; see tools/packaging/README.md.
Shared gate scripts and CI remain source-only, absent from artifacts. Neither proposed
commands nor passing local fixtures substitute for those observations.
