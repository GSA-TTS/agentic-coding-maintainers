"""Pure, bounded candidate format rules. No imports from selected source inputs."""

from __future__ import annotations

import gzip
import hashlib
import io
import json
import re
import tarfile
import unicodedata
from typing import Any

MAX_FILE = 2 * 1024 * 1024
MAX_EXPANDED = 8 * 1024 * 1024
MAX_COMPRESSED = 2 * 1024 * 1024
MAX_MEMBERS = 64
MAX_PATH = 240
OWNER = "GSA-TTS/agentic-coding-maintainers"
PAYLOAD = ("LICENSE", "docs/PACKAGE-WORKSPACE-CONTRACT.md", "version.txt")
INPUTS = tuple(sorted((
    *PAYLOAD, ".release-please-manifest.json", "pyproject.toml",
    "docs/PACKAGE-BUILD.md", "packaging/inventory.json",
    "packaging/build_rules.py", "packaging/build_io.py", "packaging/hatch_hook.py",
    "scripts/package-inventory.py", "scripts/build-workspace-payload.py",
    "scripts/check-packaging.py", "tests/check-packaging-test.py",
    "src/agentic_workflows/__init__.py", "src/agentic_workflows/cli.py",
    "tests/package-inventory-test.py", "tests/fixtures/package-inventory/source-members.txt",
    "tests/fixtures/package-inventory/expected-selection.json",
    "tests/packaging/test_build.py", "tests/packaging/expected-artifacts.json",
    "tools/packaging/README.md", "tools/packaging/build-requirements.lock",
)))
RECIPE = ("packaging/build_rules.py", "packaging/build_io.py", "packaging/hatch_hook.py",
          "scripts/build-workspace-payload.py", "scripts/package-inventory.py", "pyproject.toml")
RESOURCE = "src/agentic_workflows/resources/"
BINDING = RESOURCE + "build-identity.json"
REPORT = "packaging/source-report.json"
GENERATED = (BINDING, REPORT, RESOURCE + "payload.tar.gz", RESOURCE + "manifest.json")


class Refused(ValueError):
    """Input fails the candidate contract."""


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise Refused(reason)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical(value: Any) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
            + "\n").encode("ascii")


def paths(names: list[str]) -> None:
    seen: set[str] = set()
    require(len(names) <= MAX_MEMBERS, "member limit")
    for name in names:
        require(isinstance(name, str) and 0 < len(name.encode()) <= MAX_PATH, "path length")
        require(unicodedata.normalize("NFC", name) == name, "path normalization")
        require(not any(ord(c) < 32 or ord(c) == 127 or c in "\\:" for c in name), "path character")
        require(all(p not in ("", ".", "..") and p == p.rstrip(" .")
                    for p in name.split("/")), "path component")
        key = unicodedata.normalize("NFC", name.casefold())
        require(key not in seen, "path collision")
        seen.add(key)
    for name in seen:
        parts = name.split("/")
        require(not any("/".join(parts[:i]) in seen for i in range(1, len(parts))), "prefix collision")


def bounded(files: dict[str, bytes]) -> None:
    paths(list(files))
    require(all(len(data) <= MAX_FILE for data in files.values()), "file limit")
    require(sum(map(len, files.values())) <= MAX_EXPANDED, "expanded limit")


def json_object(data: bytes) -> dict[str, Any]:
    require(len(data) <= MAX_FILE, "JSON limit")

    def unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            require(key not in result, "duplicate JSON key")
            result[key] = value
        return result

    try:
        result = json.loads(data, object_pairs_hook=unique)
    except (ValueError, RecursionError) as exc:
        raise Refused("invalid JSON") from exc
    require(isinstance(result, dict), "JSON object required")
    return result


def archive(files: dict[str, bytes]) -> bytes:
    bounded(files)
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for name, data in sorted(files.items()):
            member = tarfile.TarInfo(name)
            member.size, member.mode, member.mtime = len(data), 0o644, 0
            tar.addfile(member, io.BytesIO(data))
    require(raw.tell() <= MAX_EXPANDED, "tar expanded limit")
    compressed = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=compressed, mtime=0, compresslevel=9) as stream:
        stream.write(raw.getvalue())
    result = compressed.getvalue()
    require(len(result) <= MAX_COMPRESSED, "compressed limit")
    return result


def read_archive(data: bytes) -> dict[str, bytes]:
    """Read into bounded memory, never extract. Canonical payload or sdist file tar."""
    require(len(data) <= MAX_COMPRESSED, "compressed limit")
    try:
        with gzip.GzipFile(fileobj=io.BytesIO(data)) as stream:
            raw = stream.read(MAX_EXPANDED + 1)
        require(len(raw) <= MAX_EXPANDED, "expanded limit")
        require(len(raw) % 512 == 0 and raw.endswith(b"\0" * 1024), "truncated tar")
        files: dict[str, bytes] = {}
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as tar:
            for member in tar:
                paths([*files, member.name])
                require(member.type in (tarfile.REGTYPE, tarfile.AREGTYPE), "link or special member")
                require(member.mode == 0o644, "member mode")
                require(0 <= member.size <= MAX_FILE, "member size")
                require(not member.linkname, "member linkname")
                stream = tar.extractfile(member)
                require(stream is not None, "missing member data")
                assert stream is not None
                content = stream.read(MAX_FILE + 1)
                require(len(content) == member.size, "member truncation")
                files[member.name] = content
            require(len(raw) - tar.offset >= 1024 and not any(raw[tar.offset:]),
                    "nonzero trailing tar data or missing terminator")
        bounded(files)
        return files
    except (OSError, EOFError, tarfile.TarError) as exc:
        raise Refused("invalid compressed tar") from exc


def input_rows(inputs: dict[str, bytes]) -> list[dict[str, Any]]:
    require(set(inputs) == set(INPUTS), "exact input closure")
    bounded(inputs)
    return [{"path": name, "mode": "0644", "size": len(inputs[name]),
             "sha256": digest(inputs[name])} for name in INPUTS]


def recipe_digest(inputs: dict[str, bytes]) -> str:
    return digest(canonical({name: digest(inputs[name]) for name in RECIPE}))


def identity(inputs: dict[str, bytes], report: bytes, revision: str) -> dict[str, Any]:
    require(re.fullmatch("[0-9a-f]{40}", revision) is not None, "revision")
    version = inputs["version.txt"].decode("ascii").strip()
    require(re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version) is not None, "version")
    require(json_object(inputs[".release-please-manifest.json"]) == {".": version}, "release version")
    return {"format": 1, "distribution": "gsa-agentic-workflows", "version": version,
            "source_revision": revision, "source_revision_basis": "caller-trusted-expected-revision",
            "git_cleanliness": "not-verified-by-builder", "publisher_trust": "external-reference-required",
            "source_report_sha256": digest(report), "inputs": input_rows(inputs),
            "recipe_sha256": recipe_digest(inputs), "backend": "hatchling==1.33.0",
            "builder_lock_sha256": digest(inputs["tools/packaging/build-requirements.lock"])}


def resources(inputs: dict[str, bytes], binding: dict[str, Any]) -> dict[str, bytes]:
    descriptor = {"format": 1, "source_revision": binding["source_revision"],
                  "version": binding["version"], "installed_dispatch": [],
                  "inventory_sha256": digest(inputs["packaging/inventory.json"])}
    files = {name: inputs[name] for name in PAYLOAD}
    files["metadata/inspection.json"] = canonical(descriptor)
    payload = archive(files)
    rows = [{"path": name, "type": "file", "mode": "0644", "size": len(content),
             "sha256": digest(content), "origin": name if name in PAYLOAD else "recipe:inspection-descriptor-v1",
             "owner": OWNER, "owned": True} for name, content in sorted(files.items())]
    manifest = {"format": 1, "payload_sha256": digest(payload), "compressed_size": len(payload),
                "content_size": sum(map(len, files.values())), "members": rows}
    return {RESOURCE + "payload.tar.gz": payload, RESOURCE + "manifest.json": canonical(manifest)}


def validate_closure(files: dict[str, bytes], expected_binding: str) -> None:
    require(set(files) == set(INPUTS) | set(GENERATED), "staged closure membership")
    bounded(files)
    require(re.fullmatch("[0-9a-f]{64}", expected_binding) is not None, "external binding required")
    require(digest(files[BINDING]) == expected_binding, "external binding mismatch")
    inputs = {name: files[name] for name in INPUTS}
    binding = json_object(files[BINDING])
    require(files[BINDING] == canonical(identity(inputs, files[REPORT], binding["source_revision"])),
            "input or provenance mismatch")
    for name, data in resources(inputs, binding).items():
        require(files[name] == data, "generated resource mismatch")
    payload = files[RESOURCE + "payload.tar.gz"]
    require(archive(read_archive(payload)) == payload, "noncanonical payload")
