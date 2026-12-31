"""Read-only source inventory; not an archive builder or workspace doctor.

Run with Python -I -B and an explicit source root in a workspace sandbox.
No subprocesses, imports from the inspected tree, Git or task-state readers.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import unicodedata
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

MAX_FILE = 2 * 1024 * 1024
MAX_TOTAL = 32 * 1024 * 1024
MAX_ENTRIES = 4096
MAX_PATH = 240
MAX_METADATA_ITEMS = 64
MAX_REASON = 512
MAX_OUTPUT = 1024 * 1024
SCAN_ROOTS = [".agents", ".opencode", "packaging", "src", "tests/fixtures/package-inventory"]
FIXTURES = "tests/fixtures/package-inventory/"
PRIVATE_MARKER = b"PACKAGE_" + b"PRIVATE_MARKER"


class Refused(ValueError):
    """Observed invalid or unclassified input."""


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise Refused(reason)


def text(value: Any, limit: int) -> str:
    require(isinstance(value, str) and 0 < len(value.encode("utf-8")) <= limit,
            "metadata text length or type")
    require(all(ord(c) >= 32 and ord(c) != 127 for c in value), "metadata control")
    require(unicodedata.normalize("NFC", value) == value, "metadata normalization")
    return value


def path_list(value: Any) -> None:
    require(isinstance(value, list) and len(value) <= MAX_METADATA_ITEMS, "metadata list")
    check_paths(value)


def expected_schema(expected: dict[str, Any]) -> None:
    require(set(expected) == {"ship", "generate", "recipe_inputs", "sdist_build_only",
                              "roles", "commands", "skills"}, "expected fields")
    for decision in ("ship", "generate"):
        mapping = expected[decision]
        require(isinstance(mapping, dict) and len(mapping) <= MAX_METADATA_ITEMS,
                "expected selection mapping")
        for origin, target in mapping.items():
            text(origin, MAX_PATH)
            if decision == "ship":
                safe_path(origin)
            require(isinstance(target, list) and len(target) == 2, "expected target")
            safe_path(target[0])
            require(target[1] in ("0644", "0755"), "expected mode")
    recipes = expected["recipe_inputs"]
    require(isinstance(recipes, dict) and set(recipes) == set(expected["generate"]),
            "expected recipe set")
    for inputs in recipes.values():
        path_list(inputs)
        require(bool(inputs), "empty expected recipe")
    path_list(expected["sdist_build_only"])
    for field in ("roles", "commands", "skills"):
        path_list(expected[field])
        for name in expected[field]:
            require(re.fullmatch(r"[a-z0-9-]{1,64}", name) is not None, "expected name")


def safe_path(value: Any) -> str:
    require(isinstance(value, str) and 0 < len(value.encode("utf-8")) <= MAX_PATH,
            "invalid path length")
    require(not any(ord(c) < 32 or ord(c) == 127 for c in value), "control in path")
    require(not any(c in value for c in "\\:"), "non-POSIX path")
    require(all(c not in ("", ".", "..") and c == c.rstrip(" .")
                for c in value.split("/")), "noncanonical path")
    require(unicodedata.normalize("NFC", value) == value, "noncanonical Unicode path")
    return value


def collision_key(path: str) -> str:
    return unicodedata.normalize("NFC", path.casefold())


def check_paths(paths: list[str]) -> None:
    seen: set[str] = set()
    for path in paths:
        key = collision_key(safe_path(path))
        require(key not in seen, "duplicate or case/Unicode collision")
        seen.add(key)
    for path in seen:
        parts = path.split("/")
        require(not any("/".join(parts[:i]) in seen for i in range(1, len(parts))),
                "file/directory prefix collision")


@contextmanager
def directory(path: str, parent: int | None = None) -> Iterator[int]:
    # Root paths are opened component-by-component too, never through a link.
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    try:
        yield fd
    finally:
        os.close(fd)


@contextmanager
def beneath(root: int, parts: list[str]) -> Iterator[int]:
    if not parts:
        yield root
    else:
        with directory(parts[0], root) as child, beneath(child, parts[1:]) as fd:
            yield fd


class Source:
    """Bounded descriptor-relative reads; caller supplies a quiescent snapshot."""

    def __init__(self, fd: int):
        self.fd = fd
        self.total = 0
        self.entries = 0
        self.cache: dict[str, bytes] = {}

    def names(self, fd: int) -> list[str]:
        names = []
        with os.scandir(fd) as entries:
            for entry in entries:
                self.entries += 1
                require(self.entries <= MAX_ENTRIES, "entry limit")
                safe_path(entry.name)
                names.append(entry.name)
        require(len({collision_key(n) for n in names}) == len(names),
                "directory name collision")
        return sorted(names)

    def info(self, path: str) -> os.stat_result:
        parts = safe_path(path).split("/")
        with beneath(self.fd, parts[:-1]) as fd:
            info = os.stat(parts[-1], dir_fd=fd, follow_symlinks=False)
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                "link or special file: " + path)
        require(stat.S_IMODE(info.st_mode) in (0o644, 0o755), "unsafe mode: " + path)
        require(info.st_size <= MAX_FILE, "file limit: " + path)
        return info

    def read(self, path: str) -> bytes:
        if path in self.cache:
            return self.cache[path]
        before = self.info(path)
        parts = safe_path(path).split("/")
        with beneath(self.fd, parts[:-1]) as parent:
            fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                         dir_fd=parent)
        with os.fdopen(fd, "rb") as stream:
            opened = os.fstat(stream.fileno())
            require((opened.st_dev, opened.st_ino, opened.st_mode, opened.st_nlink) ==
                    (before.st_dev, before.st_ino, before.st_mode, before.st_nlink),
                    "changed input: " + path)
            data = stream.read(MAX_FILE + 1)
            after = os.fstat(stream.fileno())
        require(len(data) <= MAX_FILE, "file limit: " + path)
        require((opened.st_size, opened.st_mtime_ns, opened.st_ctime_ns) ==
                (after.st_size, after.st_mtime_ns, after.st_ctime_ns),
                "changed input: " + path)
        self.total += len(data)
        require(self.total <= MAX_TOTAL, "total read limit")
        self.cache[path] = data
        return data

    def walk(self, path: str) -> list[str]:
        found = []
        with beneath(self.fd, safe_path(path).split("/")) as fd:
            for name in self.names(fd):
                child = safe_path(path + "/" + name)
                info = os.stat(name, dir_fd=fd, follow_symlinks=False)
                if stat.S_ISDIR(info.st_mode):
                    members = self.walk(child)
                    require(bool(members), "unclassified empty directory: " + child)
                    found.extend(members)
                else:
                    self.info(child)
                    found.append(child)
        return found


def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def load_json(source: Source, path: str) -> dict[str, Any]:
    data = source.read(path)
    try:
        value = json.loads(data, object_pairs_hook=unique_object)
    except ValueError as exc:
        # Includes the interpreter's integer digit limit, not just JSONDecodeError.
        # Normalize only the parser boundary; do not hide unrelated system failures.
        raise Refused("invalid JSON input") from exc
    require(isinstance(value, dict), "expected JSON object")
    return value


def inspect(source: Source, inventory: dict[str, Any]) -> dict[str, Any]:
    require(set(inventory) == {
        "format", "source_repository", "reviewed_base", "owner", "scan_roots",
        "opaque_exclusions", "exclude_groups", "files", "generated", "provenance",
        "executable_checks", "copy_pairs"}, "inventory fields")
    require(type(inventory["format"]) is int and inventory["format"] == 1,
            "inventory format")
    require(inventory["scan_roots"] == SCAN_ROOTS, "scan roots changed")
    text(inventory["owner"], 128)
    repository = text(inventory["source_repository"], 201)
    require(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository) is not None,
            "source repository slug")
    revision = text(inventory["reviewed_base"], 40)
    require(re.fullmatch(r"[0-9a-f]{40}", revision) is not None, "source revision")
    expected = load_json(source, FIXTURES + "expected-selection.json")
    expected_schema(expected)
    members = [line for line in source.read(FIXTURES + "source-members.txt").decode().splitlines()
               if line and not line.startswith("#")]
    require(len(members) <= MAX_ENTRIES, "source member limit")
    check_paths(members)
    files = inventory["files"]
    generated = inventory["generated"]
    require(isinstance(files, list) and isinstance(generated, list), "row lists required")
    require(len(files) + len(generated) <= MAX_METADATA_ITEMS, "row limit")
    destinations = []
    for index, row in enumerate(files + generated):
        required = {"origin", "decision", "destination", "mode", "reason"}
        if index >= len(files):
            required.add("inputs")
        require(isinstance(row, dict) and set(row) == required, "row fields")
        require(row["decision"] in ("ship", "generate", "exclude"), "row decision")
        require(row["mode"] in ("0644", "0755"), "row mode")
        text(row["origin"], MAX_PATH)
        text(row["reason"], MAX_REASON)
        if row["decision"] == "exclude":
            require(row["destination"] is None, "excluded destination")
        else:
            destinations.append(safe_path(row["destination"]))
    check_paths(destinations)
    check_paths([row["origin"] for row in files])
    require(all(row["decision"] != "generate" for row in files), "generated source row")
    require(all(row["decision"] == "generate" for row in generated), "generation decision")
    for decision, rows in (("ship", files), ("generate", generated)):
        selected = [r for r in rows if r["decision"] == decision]
        require(len({r["origin"] for r in selected}) == len(selected), "duplicate origin")
        require({r["origin"]: [r["destination"], r["mode"]] for r in selected} ==
                expected[decision], "independent selection mismatch: " + decision)
    require(sorted(r["origin"] for r in files if r["decision"] == "exclude") ==
            sorted(expected["sdist_build_only"]), "build-only selection mismatch")
    origins = {r["origin"] for r in files}
    for row in generated:
        path_list(row["inputs"])
        require(row["inputs"] == expected["recipe_inputs"][row["origin"]],
                "independent recipe inputs mismatch")
        require(all(safe_path(p) in origins for p in row["inputs"]), "missing recipe input")

    opaque = inventory["opaque_exclusions"]
    groups = inventory["exclude_groups"]
    require(isinstance(opaque, dict) and isinstance(groups, dict), "exclusion objects")
    for mapping in (opaque, groups):
        require(len(mapping) <= MAX_METADATA_ITEMS, "exclusion count")
        for path, reason in mapping.items():
            safe_path(path)
            text(reason, MAX_REASON)
    path_list(inventory["provenance"])
    path_list(inventory["executable_checks"])
    pairs_input = inventory["copy_pairs"]
    require(isinstance(pairs_input, list) and len(pairs_input) <= MAX_METADATA_ITEMS,
            "copy pair list")
    for pair in pairs_input:
        path_list(pair)
        require(len(pair) == 2, "copy pair length")
    require(all("/" not in p for p in opaque), "opaque exclusions must be top-level")
    require(not set(opaque).intersection(SCAN_ROOTS), "opaque scan root")
    require(not any(p.split("/")[0] in {".git", ".orchestrator", ".scratch", ".import",
                                          "tmp", "work", "clones", "orchestrator.json"}
                    for p in origins), "private input selection")
    require(set(groups) == {".opencode"} | {
        ".agents/skills/" + skill for skill in expected["skills"]}, "skill groups changed")
    allowed = set(opaque) | {p.split("/")[0] for p in SCAN_ROOTS + list(origins)}
    top = source.names(source.fd)
    require(set(top) <= allowed, "unknown root entry")
    discovered = [p for root in SCAN_ROOTS for p in source.walk(root)]
    require(set(discovered) == set(members), "source membership mismatch (missing or extra)")
    rows = []
    for path in sorted(set(discovered) | origins):
        matches = [r for r in files if r["origin"] == path]
        if matches:
            row = dict(matches[0])
        else:
            matches = [g for g in groups if path.startswith(g + "/")]
            require(len(matches) == 1, "unclassified asset: " + path)
            row = {"origin": path, "decision": "exclude", "destination": None,
                   "mode": f"{stat.S_IMODE(source.info(path).st_mode):04o}",
                   "reason": groups[matches[0]]}
        info = source.info(path)
        require(f"{stat.S_IMODE(info.st_mode):04o}" == row["mode"], "wrong mode: " + path)
        row["owner"] = inventory["owner"]
        row["provenance"] = inventory["source_repository"] + "@" + inventory["reviewed_base"]
        if path.startswith(".agents/skills/"):
            row["provenance_record"] = "/".join(path.split("/")[:3]) + "/PROVENANCE.md"
        elif path.startswith(".opencode/"):
            row["provenance_record"] = (
                ".agents/skills/workspace-orchestrator/PROVENANCE.md"
                if path != ".opencode/commands/orchestrate-status.md" else None)
        else:
            row["provenance_record"] = None
        if path in origins:
            data = source.read(path)
            require(PRIVATE_MARKER not in data, "private marker: " + path)
            row.update(size=len(data), sha256=hashlib.sha256(data).hexdigest())
        rows.append(row)

    provenance = [".agents/skills/" + s + "/PROVENANCE.md" for s in expected["skills"]]
    require(sorted(inventory["provenance"]) == sorted(provenance), "provenance set")
    for path in provenance:
        require(bool(source.read(path).strip()), "empty provenance")
    executable = [".agents/skills/" + s + "/run.sh"
                  for s in ("cross-repo-epic", "workspace-orchestrator")]
    require(inventory["executable_checks"] == executable, "executable check set")
    for path in executable:
        require(stat.S_IMODE(source.info(path).st_mode) == 0o755, "wrong executable mode")
    canonical = ".agents/skills/workspace-orchestrator/"
    pairs = [[canonical + "profiles/opencode-v1/" + r + ".md",
              ".opencode/agents/" + r + ".md"] for r in expected["roles"]]
    pairs += [[canonical + "examples/commands/" + c + ".md",
               ".opencode/commands/" + c + ".md"] for c in expected["commands"]]
    require(inventory["copy_pairs"] == pairs and len(expected["roles"]) == 6,
            "copy pair set")
    for first, second in pairs:
        require(source.read(first) == source.read(second) and bool(source.read(first)),
                "copy mismatch: " + second)
        require(stat.S_IMODE(source.info(first).st_mode) == 0o644 and
                stat.S_IMODE(source.info(second).st_mode) == 0o644, "copy mode")
    return {"format": 1, "status": "classified", "files": rows, "generated": generated,
            "opaque_exclusions": {p: opaque[p] for p in top if p in opaque},
            "measurements": {"entries": source.entries, "read_bytes": source.total},
            "omitted_checks": ["Git cleanliness and revision authentication", "canonical checksums",
                               "artifact construction", "installed execution", "publisher trust"]}


def check(root: Path) -> dict[str, Any]:
    require(root.is_absolute() and ".." not in root.parts, "absolute source root required")
    with directory("/") as anchor, beneath(anchor, list(root.parts[1:])) as fd:
        source = Source(fd)
        return inspect(source, load_json(source, "packaging/inventory.json"))


def serialize_report(result: dict[str, Any]) -> str:
    # Buffer only up to the budget; never emit a partial success document.
    chunks = []
    size = 1  # The final newline is part of the output budget.
    for chunk in json.JSONEncoder(sort_keys=True, indent=2).iterencode(result):
        size += len(chunk.encode("utf-8"))
        require(size <= MAX_OUTPUT, "serialized output limit")
        chunks.append(chunk)
    return "".join(chunks) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="explicit absolute source root")
    args = parser.parse_args(argv)
    try:
        result = check(args.root)
        output = serialize_report(result)
    except (Refused, UnicodeError, json.JSONDecodeError, KeyError, TypeError, RecursionError):
        print('REFUSED: invalid, changed or unclassified inventory input', file=sys.stderr)
        return 1
    except OSError:
        print('UNVERIFIED: required input inaccessible or unsafe path', file=sys.stderr)
        return 3
    sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
