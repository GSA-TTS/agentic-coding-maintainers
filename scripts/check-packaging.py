"""Run the packaging gate with an explicitly prepared, locked build interpreter.

No installation or network bootstrap happens here. Execute only in a sandbox.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = {"build", "hatchling", "iniconfig", "packaging", "pathspec", "pluggy",
         "pygments", "pyproject-hooks", "pytest", "tomlkit", "trove-classifiers"}
PROBE = """
import importlib.metadata
import json
import sys
try:
    versions = {name: importlib.metadata.version(name) for name in json.loads(sys.argv[1])}
except importlib.metadata.PackageNotFoundError:
    raise SystemExit(3)
print(json.dumps({"versions": versions, "implementation": sys.implementation.name,
                  "python": list(sys.version_info[:2]), "isolated": bool(sys.flags.isolated),
                  "venv": sys.prefix != sys.base_prefix}))
"""


def locked_versions(path: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for line in path.read_text(encoding="ascii").splitlines():
        match = re.fullmatch(r"([A-Za-z0-9_-]+)==([0-9]+(?:\.[0-9]+)+) --hash=sha256:([0-9a-f]{64})", line)
        if match is None:
            raise ValueError("invalid lock row")
        name = match[1].lower().replace("_", "-")
        if name in result:
            raise ValueError("duplicate lock tool")
        result[name] = match[2]
    if set(result) != TOOLS:
        raise ValueError("unexpected lock closure")
    return result


def environment() -> dict[str, str]:
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("PYTHON", "PYTEST"))}
    env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tools-only", action="store_true", help="validate tools without running pytest")
    args = parser.parse_args(argv)
    python = os.environ.get("WORKFLOWS_BUILD_PYTHON", "")
    if not python or not Path(python).is_absolute() or not os.access(python, os.X_OK):
        print("UNVERIFIED: set WORKFLOWS_BUILD_PYTHON to the prepared venv interpreter", file=sys.stderr)
        return 3
    try:
        expected = locked_versions(ROOT / "tools/packaging/build-requirements.lock")
        env = environment()
        probe = subprocess.run([python, "-I", "-B", "-c", PROBE, json.dumps(sorted(expected))],
                               cwd=ROOT, env=env, capture_output=True, text=True,
                               timeout=30, check=False)
        if probe.returncode != 0:
            raise ValueError("tool probe failed")
        observed = json.loads(probe.stdout)
        if observed != {"versions": expected, "implementation": "cpython", "python": [3, 12],
                        "isolated": True, "venv": True}:
            raise ValueError("tool or interpreter mismatch")
    except (OSError, ValueError, subprocess.TimeoutExpired):
        print("UNVERIFIED: packaging requires the exact locked tools in a CPython 3.12 venv", file=sys.stderr)
        return 3
    if args.tools_only:
        return 0
    try:
        result = subprocess.run(
            [python, "-I", "-B", "-m", "pytest", "-p", "no:cacheprovider",
             "-c", os.devnull, "--rootdir", str(ROOT), "--noconftest",
             "tests/packaging/test_build.py"], cwd=ROOT, env=env, check=False)
    except OSError:
        print("UNVERIFIED: packaging test interpreter unavailable", file=sys.stderr)
        return 3
    # Preserve pytest's status; propagate signal termination rather than report success.
    return result.returncode if result.returncode >= 0 else 128 - result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
