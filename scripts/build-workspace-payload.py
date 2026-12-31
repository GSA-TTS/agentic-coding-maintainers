"""Preflight source or sdist and assemble a fresh inspection-only build stage."""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--source", type=Path)
    selection.add_argument("--sdist", type=Path)
    parser.add_argument("--stage", required=True, type=Path)
    parser.add_argument("--expected-revision", help="caller-trusted revision; NOT Git proof")
    parser.add_argument("--expected-binding", help="externally retained prebuild identity SHA-256")
    args = parser.parse_args(argv)
    if bool(args.source) != bool(args.expected_revision) or bool(args.sdist) != bool(args.expected_binding):
        parser.error("source needs only expected-revision; sdist needs only expected-binding")
    spec = importlib.util.spec_from_file_location(
        "workflow_build_io", Path(__file__).resolve().parents[1] / "packaging/build_io.py")
    if spec is None or spec.loader is None:
        raise ValueError("missing build implementation")
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    try:
        if args.source:
            files = adapter.source_files(args.source, args.expected_revision)
        else:
            adapter.absolute(args.sdist)
            with adapter.inventory.directory("/") as anchor, adapter.inventory.beneath(
                    anchor, list(args.sdist.parent.parts[1:])) as fd:
                data = adapter.inventory.Source(fd).read(args.sdist.name)
            files = adapter.sdist_files(data, args.expected_binding)
        binding = adapter.rules.digest(files[adapter.rules.BINDING])
        adapter.stage(files, args.stage, binding)
        print(json.dumps({"format": 1, "binding_sha256": binding,
                          "payload_sha256": adapter.rules.digest(files[adapter.rules.RESOURCE + "payload.tar.gz"]),
                          "git_cleanliness": "not-verified-by-builder"}, sort_keys=True))
    except (ValueError, KeyError, TypeError, UnicodeError, RecursionError):
        print("REFUSED: invalid build input or binding", file=sys.stderr)
        return 1
    except OSError:
        print("UNVERIFIED: inaccessible input or unavailable fresh stage", file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
