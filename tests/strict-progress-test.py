"""Actual strict runner boundary fixtures; execute only in an isolated guest.

Copy the runner into a synthetic root. Closed PATH, fixed version pins, and
recording make/core/scanner stubs prevent recursion into the repository suite.
Pipe handshakes test direct invocation, not pre-commit's buffered hook display.
Fixture-owned process groups are cleanup boundaries, not descendant qualification.
"""

import json
import os
import select
import shutil
import signal
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

if not sys.flags.isolated or not sys.dont_write_bytecode:
    raise SystemExit("Run this sandbox test with python3 -I -B")

ROOT = Path(__file__).resolve().parents[1]
BASH = shutil.which("bash")
AWK = shutil.which("awk")
DIRNAME = shutil.which("dirname")
if BASH is None or AWK is None or DIRNAME is None:
    raise SystemExit("sandbox must provide Bash, awk and dirname")

# Independent contracts, never extracted from the implementation under test.
TOOLS = ["pre-commit", "ruff", "pyright", "bandit", "shellcheck", "gitleaks",
         "trivy", "actionlint", "zizmor"]
GATES = [
    ("make-check", "make", ["check"]),
    ("core-quality", "bash", ["scripts/core-quality-check.sh"]),
    ("gitleaks-staged", "gitleaks",
     ["git", ".", "--pre-commit", "--staged", "--config", ".gitleaks.toml", "--redact", "--no-banner"]),
    ("gitleaks-history", "gitleaks",
     ["git", ".", "--config", ".gitleaks.toml", "--redact", "--no-banner"]),
    ("trivy-filesystem", "trivy", ["fs", "--scanners", "secret", "--exit-code", "1", "--quiet", "."]),
]
PREFLIGHT = [(tool, ["version" if tool == "gitleaks" else "--version"]) for tool in TOOLS]
SENTINELS = {
    "GIT_INDEX_FILE": "sentinel alternate index",
    "GIT_DIR": "sentinel git directory",
    "GIT_WORK_TREE": "sentinel working tree",
    "GIT_CONFIG_COUNT": "1",
    "GIT_CONFIG_KEY_0": "fixture.sentinel",
    "GIT_CONFIG_VALUE_0": "unchanged value",
    "MAKEFLAGS": "sentinel make flags",
    "MFLAGS": "sentinel mflags",
    "MAKELEVEL": "7",
    "MAKEOVERRIDES": "sentinel overrides",
}
PASS = b"strict checks: PASS\n"
INPUT = b"abcde"

# Fixed verbatim scripts/strict-check.sh from the admitted original base
# 0372a01fc587b3ab092b7d0bf9deea1c25a84e70 (52 lines). Never derive this oracle
# by stripping candidate markers or invoke Git to obtain executable fixture code.
ORIGINAL_RUNNER = r'''#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

require_version() {
  local tool="$1" actual="$2" expected
  if ! expected="$(python3 -I -B -c 'import json,sys; print(json.load(open(sys.argv[1]))[sys.argv[2]])' \
    "${STRICT_CHECK_PIN_FILE:-tools/precommit-versions.json}" "$tool")"; then
    printf 'UNVERIFIED: %s pin could not be read\n' "$tool" >&2
    exit 3
  fi
  [[ -n "$actual" && -n "$expected" && "$expected" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || {
    printf 'UNVERIFIED: %s version measurement or pinned value is empty/malformed\n' "$tool" >&2
    exit 3
  }
  [[ "$actual" == "$expected" ]] || {
    printf 'ERROR: %s version %s; expected %s\n' "$tool" "$actual" "$expected" >&2
    exit 3
  }
}

if [[ "${STRICT_CHECK_VALIDATE_ONLY:-}" == 1 ]]; then
  # Test-only entry: exercise the same version guard without invoking local
  # scanners or external services. Never used by the pre-commit hook.
  [[ $# -eq 2 ]] || { echo 'UNVERIFIED: version test needs tool and actual value' >&2; exit 3; }
  require_version "$1" "$2"
  exit 0
fi

for tool in pre-commit ruff pyright bandit shellcheck gitleaks trivy actionlint zizmor; do
  command -v "$tool" >/dev/null 2>&1 || { echo "ERROR: missing required tool: $tool" >&2; exit 3; }
done

require_version pre-commit "$(pre-commit --version | awk '{print $2}')"
require_version ruff "$(ruff --version | awk '{print $2}')"
require_version pyright "$(pyright --version | awk '{print $2}')"
require_version bandit "$(bandit --version | awk 'NR==1{print $2}')"
require_version shellcheck "$(shellcheck --version | awk '/^version:/{print $2}')"
require_version gitleaks "$(gitleaks version)"
require_version trivy "$(trivy --version | awk 'NR==1{print $2}')"
require_version actionlint "$(actionlint --version | awk 'NR==1{print $1}')"
require_version zizmor "$(zizmor --version | awk '{print $2}')"

make check
bash scripts/core-quality-check.sh
gitleaks git . --pre-commit --staged --config .gitleaks.toml --redact --no-banner
gitleaks git . --config .gitleaks.toml --redact --no-banner
trivy fs --scanners secret --exit-code 1 --quiet .

echo 'strict checks: PASS'
'''

STUB = r'''
import json
import os
import sys
from pathlib import Path

root = Path(os.environ["FIXTURE_ROOT"])
name = Path(sys.argv[0]).name
args = sys.argv[1:]
if name != "fixture-core.py":
    keys = json.loads((root / "sentinel-keys.json").read_text())
    with (root / "events.jsonl").open("a", encoding="utf-8") as log:
        log.write(json.dumps({"name": name, "args": args, "cwd": os.getcwd(),
                              "env": {key: os.environ.get(key) for key in keys}}) + "\n")
if args in (["--version"], ["version"]):
    version = "9.9.9" if name == os.environ.get("BAD_VERSION") else "1.2.3"
    if name in ("gitleaks", "actionlint"):
        print(version)
    elif name == "shellcheck":
        print("ShellCheck\nversion: " + version)
    else:
        print(name + " " + version)
    raise SystemExit(0)
if name == "bash":
    os.execv(os.environ["REAL_BASH"], [os.environ["REAL_BASH"], *args])
stage = {"make": "make-check", "fixture-core.py": "core-quality",
         "trivy": "trivy-filesystem", "gitleaks": "gitleaks-staged"
         if "--staged" in args else "gitleaks-history"}[name]
if os.environ.get("QUIET_STDERR") != "1":
    os.write(2, ("gate stderr: " + stage + "\n").encode())
if stage == os.environ.get("BLOCK_GATE"):
    os.write(int(os.environ["READY_FD"]), b"ready\n")
# One raw byte per gate detects stdin capture/redirection or buffering changes.
token = os.read(0, 1)
os.write(1, b"gate stdout: " + stage.encode() + b":" + token + b"\x00\n")
if stage == os.environ.get("FAIL_GATE"):
    raise SystemExit(int(os.environ["FAIL_CODE"]))
'''


def marker(kind, stage):
    return f"strict gate: {kind} {stage}\n".encode()


class StrictProgressTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="strict-progress-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.bin = self.root / "fixture-bin"
        self.bin.mkdir()
        (self.root / "scripts").mkdir()
        (self.root / "tools").mkdir()
        self.cwd = self.root / "unrelated-cwd"
        self.cwd.mkdir()
        self.runner = self.root / "scripts/strict-check.sh"
        shutil.copyfile(ROOT / "scripts/strict-check.sh", self.runner)
        (self.root / "tools/precommit-versions.json").write_text(
            json.dumps(dict.fromkeys(TOOLS, "1.2.3")), encoding="utf-8")
        (self.root / "sentinel-keys.json").write_text(json.dumps(list(SENTINELS)), encoding="utf-8")
        for name, target in (("dirname", DIRNAME), ("awk", AWK), ("python3", sys.executable)):
            (self.bin / name).symlink_to(target)
        for name in [*TOOLS, "make", "bash"]:
            stub = self.bin / name
            stub.write_text(f"#!{sys.executable} -IB\n" + STUB, encoding="utf-8")
            stub.chmod(0o700)
        # Both nested gates are synthetic: no repository Makefile, core script,
        # Git operation or analyzer can run, even when make check invokes us.
        (self.root / "fixture-core.py").write_text(STUB, encoding="utf-8")
        (self.root / "scripts/core-quality-check.sh").write_text(
            'exec python3 -I -B fixture-core.py "$@"\n', encoding="utf-8")
        self.env = {"PATH": str(self.bin), "FIXTURE_ROOT": str(self.root),
                    "REAL_BASH": BASH, "LC_ALL": "C", **SENTINELS}

    def events(self):
        log = self.root / "events.jsonl"
        return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []

    def expected_events(self, commands):
        return [{"name": name, "args": args, "cwd": str(self.root), "env": SENTINELS}
                for name, args in commands]

    def run_gate(self, extra=None, args=(), stderr=subprocess.PIPE, runner=None):
        (self.root / "events.jsonl").unlink(missing_ok=True)
        return subprocess.run(
            [BASH, "--noprofile", "--norc", str(self.runner if runner is None else runner), *args], cwd=self.cwd,
            env={**self.env, **(extra or {})}, input=INPUT, stdout=subprocess.PIPE,
            stderr=stderr, timeout=30, check=False, restore_signals=True,
        )

    def expected_streams(self, count=5, failed=False):
        stdout, stderr = b"", b""
        for index, (stage, _, _) in enumerate(GATES[:count]):
            stdout += b"gate stdout: " + stage.encode() + b":" + INPUT[index:index + 1] + b"\x00\n"
            stderr += marker("start", stage) + f"gate stderr: {stage}\n".encode()
            if not (failed and index == count - 1):
                stderr += marker("returned-zero", stage)
        return stdout + (b"" if failed else PASS), stderr

    def test_exact_commands_streams_root_and_inherited_environment(self):
        result = self.run_gate()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((result.stdout, result.stderr), self.expected_streams())
        self.assertEqual(self.events(), self.expected_events(PREFLIGHT + [(name, args) for _, name, args in GATES]))

    def test_each_distinct_gate_failure_keeps_status_and_stops(self):
        for index, (stage, _, _) in enumerate(GATES):
            with self.subTest(stage=stage):
                code = 21 + index
                result = self.run_gate({"FAIL_GATE": stage, "FAIL_CODE": str(code)})
                self.assertEqual(result.returncode, code, result.stderr)
                self.assertEqual((result.stdout, result.stderr), self.expected_streams(index + 1, failed=True))
                self.assertEqual(self.events(), self.expected_events(
                    PREFLIGHT + [(name, args) for _, name, args in GATES[:index + 1]]))

    def test_preflight_failure_has_no_gate_markers(self):
        result = self.run_gate({"BAD_VERSION": "ruff"})
        self.assertEqual(result.returncode, 3)
        self.assertEqual(result.stdout, b"")
        self.assertEqual(result.stderr, b"ERROR: ruff version 9.9.9; expected 1.2.3\n")
        self.assertEqual(self.events(), self.expected_events(PREFLIGHT[:2]))
        (self.bin / "trivy").unlink()
        result = self.run_gate()
        self.assertEqual(result.returncode, 3)
        self.assertEqual(result.stdout, b"")
        self.assertEqual(result.stderr, b"ERROR: missing required tool: trivy\n")
        self.assertEqual(self.events(), [])

    def test_validate_only_has_no_markers_or_gates(self):
        for args, code in ((["ruff", "1.2.3"], 0), (["ruff", "9.9.9"], 3), ([], 3)):
            with self.subTest(args=args):
                result = self.run_gate({"STRICT_CHECK_VALIDATE_ONLY": "1"}, args=args)
                self.assertEqual(result.returncode, code)
                self.assertEqual(result.stdout, b"")
                self.assertNotIn(b"strict gate:", result.stderr)
                self.assertNotIn(PASS, result.stderr)
                self.assertEqual(self.events(), [])

    def test_observer_write_failure_cannot_replace_gate_status(self):
        sink = self.root / "read-only-stderr"
        sink.write_bytes(b"")
        for failed in (False, True):
            with self.subTest(failed=failed), sink.open("rb") as stderr:
                extra = {"QUIET_STDERR": "1"}
                if failed:
                    extra.update(FAIL_GATE="core-quality", FAIL_CODE="31")
                result = self.run_gate(extra, stderr=stderr)
                self.assertEqual(result.returncode, 31 if failed else 0)
                self.assertEqual(result.stdout, self.expected_streams(2 if failed else 5, failed=failed)[0])
                self.assertEqual(self.events(), self.expected_events(
                    PREFLIGHT + [(name, args) for _, name, args in GATES[:2 if failed else 5]]))

    def test_closed_reader_stderr_matches_original_runner(self):
        baseline = self.root / "scripts/original-strict-check.sh"
        baseline.write_text(ORIGINAL_RUNNER, encoding="utf-8")
        for failed in (False, True):
            with self.subTest(failed=failed):
                extra = {"QUIET_STDERR": "1"}
                if failed:
                    extra.update(FAIL_GATE="core-quality", FAIL_CODE="37")
                outcomes = []
                for runner in (baseline, self.runner):
                    reader, writer = os.pipe()
                    # No reader exists before launch: this is SIGPIPE/EPIPE,
                    # not the EBADF condition covered by read-only stderr.
                    os.close(reader)
                    try:
                        result = self.run_gate(extra, stderr=writer, runner=runner)
                    finally:
                        os.close(writer)
                    outcomes.append((result.returncode, result.stdout, self.events()))
                expected = (
                    37 if failed else 0,
                    self.expected_streams(2 if failed else 5, failed=failed)[0],
                    self.expected_events(PREFLIGHT + [(name, args) for _, name, args
                                                     in GATES[:2 if failed else 5]]),
                )
                self.assertEqual(outcomes[0], expected, "fixed original baseline")
                self.assertEqual(outcomes[1], outcomes[0], "candidate changed closed-reader outcome")

    def read_ready(self, descriptor):
        self.assertTrue(select.select([descriptor], [], [], 10)[0], "fixture handshake timed out")
        self.assertEqual(os.read(descriptor, 6), b"ready\n")

    def blocked_gate(self, interrupt):
        ready_read, ready_write = os.pipe()
        process = None
        try:
            process = subprocess.Popen(
                [BASH, "--noprofile", "--norc", str(self.runner)], cwd=self.cwd,
                env={**self.env, "BLOCK_GATE": "make-check", "READY_FD": str(ready_write)},
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                pass_fds=(ready_write,), start_new_session=True,
            )
            os.close(ready_write)
            ready_write = None
            self.read_ready(ready_read)
            # The gate has emitted stderr, but cannot finish until we provide
            # stdin. Read the real runner's marker before releasing that pipe.
            prefix = marker("start", "make-check") + b"gate stderr: make-check\n"
            observed = b""
            while len(observed) < len(prefix):
                self.assertTrue(select.select([process.stderr], [], [], 10)[0], "boundary not visible")
                chunk = os.read(process.stderr.fileno(), 65536)
                self.assertTrue(chunk, "stderr ended before boundary")
                observed += chunk
            self.assertEqual(observed, prefix)
            self.assertIsNone(process.poll())
            if interrupt:
                # Only this fixture's new session/group is signalled. No claim
                # about arbitrary descendants or production cancellation.
                os.killpg(process.pid, signal.SIGTERM)
            stdout, stderr = process.communicate(input=None if interrupt else INPUT, timeout=10)
            stderr = observed + stderr
            if interrupt:
                self.assertNotEqual(process.returncode, 0)
                self.assertNotIn(PASS, stdout + stderr)
                self.assertNotIn(b"returned-zero", stderr)
                self.assertNotIn(marker("start", "core-quality"), stderr)
                self.assertEqual(self.events(), self.expected_events(PREFLIGHT + [("make", ["check"])]))
            else:
                self.assertEqual(process.returncode, 0, stderr)
                self.assertEqual((stdout, stderr), self.expected_streams())
        finally:
            if process is not None and process.returncode is None:
                # Clean even failed assertions/timeouts; never signal the test
                # runner's group or a reaped leader's potentially reused PID.
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.communicate(timeout=10)
            os.close(ready_read)
            if ready_write is not None:
                os.close(ready_write)

    def test_direct_boundary_visible_before_gate_completion(self):
        self.blocked_gate(interrupt=False)

    def test_controlled_group_interruption_has_no_false_pass(self):
        self.blocked_gate(interrupt=True)


if __name__ == "__main__":
    unittest.main()
