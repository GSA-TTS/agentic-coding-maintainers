"""Offline wrapper control-flow tests; no dependency installs or actual pytest runs."""

import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

if not sys.flags.isolated or not sys.dont_write_bytecode:
    raise SystemExit("Run this sandbox test with python3 -I -B")

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("check_packaging", ROOT / "scripts/check-packaging.py")
assert SPEC is not None and SPEC.loader is not None
gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gate)
EXPECTED = {"build": "1.6.1", "hatchling": "1.33.0", "iniconfig": "2.3.1",
            "packaging": "26.4", "pathspec": "1.1.1", "pluggy": "1.7.0",
            "pygments": "2.21.1", "pyproject-hooks": "1.3.3", "pytest": "9.2.0",
            "tomlkit": "0.15.3", "trove-classifiers": "2026.9.21.13"}


class PackagingGateTests(unittest.TestCase):
    def setUp(self):
        self.observed = {"versions": dict(EXPECTED), "implementation": "cpython",
                         "python": [3, 12], "isolated": True, "venv": True}
        self.env = {"WORKFLOWS_BUILD_PYTHON": sys.executable,
                    "PYTEST_ADDOPTS": "-p hostile", "PYTEST_PLUGINS": "hostile",
                    "PYTHONPATH": "/untrusted", "PYTHONSTARTUP": "/untrusted/startup"}

    def invoke(self, observed=None, status=0, args=None, probe_status=0):
        probe = subprocess.CompletedProcess([], probe_status, json.dumps(
            self.observed if observed is None else observed), "")
        with mock.patch.dict(os.environ, self.env, clear=True), \
                mock.patch.object(gate.subprocess, "run", side_effect=[probe, subprocess.CompletedProcess([], status)]) as run, \
                contextlib.redirect_stderr(io.StringIO()) as error:
            code = gate.main([] if args is None else args)
        return code, run.call_args_list, error.getvalue()

    def test_exact_lock_and_single_selected_interpreter_invocation(self):
        self.assertEqual(gate.locked_versions(ROOT / "tools/packaging/build-requirements.lock"), EXPECTED)
        code, calls, error = self.invoke()
        self.assertEqual((code, len(calls), error), (0, 2, ""))
        self.assertEqual(calls[0].args[0][:4], [sys.executable, "-I", "-B", "-c"])
        self.assertEqual(json.loads(calls[0].args[0][-1]), sorted(EXPECTED))
        self.assertEqual(calls[1].args[0], [sys.executable, "-I", "-B", "-m", "pytest",
                                          "-p", "no:cacheprovider", "-c", os.devnull,
                                          "--rootdir", str(ROOT), "--noconftest",
                                          "tests/packaging/test_build.py"])
        for call in calls:
            env = call.kwargs["env"]
            self.assertEqual(env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"], "1")
            self.assertEqual(env["PYTHONDONTWRITEBYTECODE"], "1")
            self.assertFalse(set(env) & {"PYTEST_ADDOPTS", "PYTEST_PLUGINS", "PYTHONPATH", "PYTHONSTARTUP"})
            self.assertEqual(call.kwargs["cwd"], ROOT)

    def test_missing_relative_or_unavailable_python_never_dispatches(self):
        for value in ("", "python3", "/definitely-absent/build-python"):
            with self.subTest(value=value):
                self.env["WORKFLOWS_BUILD_PYTHON"] = value
                code, calls, error = self.invoke()
                self.assertEqual((code, calls), (3, []))
                self.assertIn("UNVERIFIED", error)

    def test_wrong_or_missing_tool_never_runs_suite(self):
        for name in EXPECTED:
            for value in (None, "0.0.0"):
                with self.subTest(name=name, value=value):
                    versions = dict(EXPECTED)
                    if value is None:
                        del versions[name]
                    else:
                        versions[name] = value
                    code, calls, _ = self.invoke({**self.observed, "versions": versions})
                    self.assertEqual((code, len(calls)), (3, 1))
        code, calls, _ = self.invoke(probe_status=3)
        self.assertEqual((code, len(calls)), (3, 1))

    def test_interpreter_and_probe_failures(self):
        for field, value in (("implementation", "pypy"), ("python", [3, 13]),
                             ("isolated", False), ("venv", False)):
            code, calls, _ = self.invoke({**self.observed, field: value})
            self.assertEqual((code, len(calls)), (3, 1))
        for failure in (OSError(), subprocess.TimeoutExpired("probe", 30)):
            with mock.patch.dict(os.environ, self.env, clear=True), \
                    mock.patch.object(gate.subprocess, "run", side_effect=failure) as run, \
                    contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(gate.main([]), 3)
                self.assertEqual(run.call_count, 1)

    def test_pytest_exit_and_tools_only(self):
        for status in (1, 2, 3, 4, 5, 19, -15):
            code, calls, _ = self.invoke(status=status)
            self.assertEqual(code, status if status >= 0 else 143)
            self.assertEqual(len(calls), 2)
        code, calls, _ = self.invoke(args=["--tools-only"])
        self.assertEqual((code, len(calls)), (0, 1))

    def test_malformed_probe_and_interpreter_disappearing(self):
        for responses, expected_calls in (([subprocess.CompletedProcess([], 0, "not JSON", "")], 1),
                                           ([subprocess.CompletedProcess([], 0, json.dumps(self.observed), ""),
                                             OSError()], 2)):
            with mock.patch.dict(os.environ, self.env, clear=True), \
                    mock.patch.object(gate.subprocess, "run", side_effect=responses) as run, \
                    contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(gate.main([]), 3)
                self.assertEqual(run.call_count, expected_calls)

    def test_bad_lock_stops_before_process_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            lock = root / "tools/packaging/build-requirements.lock"
            lock.parent.mkdir(parents=True)
            for content in ("", "pytest>=9\n", "pytest==9.2.0 --hash=sha256:bad\n"):
                lock.write_text(content)
                before = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
                with mock.patch.object(gate, "ROOT", root):
                    code, calls, _ = self.invoke()
                self.assertEqual((code, calls), (3, []))
                self.assertEqual(before, {p.relative_to(root): p.read_bytes()
                                          for p in root.rglob("*") if p.is_file()})


if __name__ == "__main__":
    unittest.main()
