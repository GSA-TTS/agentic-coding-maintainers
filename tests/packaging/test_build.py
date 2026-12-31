"""Candidate boundary regressions. Execute only with reviewed sandbox tools."""

from __future__ import annotations

import copy
import gzip
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import zipfile
import zlib
from email.parser import BytesParser
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("candidate_build_io", ROOT / "packaging/build_io.py")
assert SPEC is not None and SPEC.loader is not None
adapter = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(adapter)
rules = adapter.rules
EXPECTED = json.loads((ROOT / "tests/packaging/expected-artifacts.json").read_bytes())
REVISION = "a" * 40  # Deliberately synthetic caller reference, never clean Git proof.


@pytest.fixture
def source(tmp_path):
    root = tmp_path.resolve() / "source"
    root.mkdir()
    census = (ROOT / "tests/fixtures/package-inventory/source-members.txt").read_text().splitlines()
    for name in sorted(set(rules.INPUTS) | {n for n in census if n and not n.startswith("#")}):
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
        target.chmod(0o644)
    for skill in ("cross-repo-epic", "workspace-orchestrator"):
        (root / f".agents/skills/{skill}/run.sh").chmod(0o755)
    return root


@pytest.fixture
def prepared(source):
    return adapter.source_files(source, REVISION)


def binding(files):
    return rules.digest(files[rules.BINDING])


def source_version(files):
    version = files["version.txt"].decode("ascii").strip()
    assert json.loads(files[".release-please-manifest.json"]) == {".": version}
    return version


def expected_members(kind, files):
    return [name.format(version=source_version(files)) for name in EXPECTED[kind]]


def malicious_tar(members):
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.PAX_FORMAT) as tar:
        for name, kind, mode, data in members:
            member = tarfile.TarInfo(name)
            member.type, member.mode = kind, mode
            member.size = len(data)
            if kind in (tarfile.LNKTYPE, tarfile.SYMTYPE):
                member.linkname = "outside"
            tar.addfile(member, io.BytesIO(data))
    return gzip.compress(raw.getvalue(), mtime=0)


@pytest.mark.parametrize("names", [
    ["/root"], ["../escape"], ["a/../b"], ["a//b"], ["C:/escape"], ["a\\b"],
    ["a\n"], ["a/"], ["a "], ["a", "a"], ["A", "a"], ["Straße", "STRASSE"],
    ["é", "e\u0301"], ["file", "FILE/child"],
])
def test_names_at_archive_boundary(names):
    data = malicious_tar([(n, tarfile.REGTYPE, 0o644, b"x") for n in names])
    with pytest.raises(rules.Refused):
        rules.read_archive(data)


@pytest.mark.parametrize("kind", [tarfile.SYMTYPE, tarfile.LNKTYPE, tarfile.FIFOTYPE,
                                      tarfile.CHRTYPE, tarfile.BLKTYPE, tarfile.DIRTYPE])
def test_archive_link_special(kind):
    with pytest.raises(rules.Refused):
        rules.read_archive(malicious_tar([("file", kind, 0o644, b"")]))


@pytest.mark.parametrize("mode", [0o600, 0o755, 0o777, 0o4644])
def test_archive_modes(mode):
    with pytest.raises(rules.Refused):
        rules.read_archive(malicious_tar([("file", tarfile.REGTYPE, mode, b"x")]))


def test_archive_truncation():
    data = rules.archive({"file": b"x"})
    for truncated in (data[:-1], data[:10], gzip.compress(b"\0" * 512, mtime=0)):
        with pytest.raises(rules.Refused):
            rules.read_archive(truncated)
    raw = gzip.decompress(data)
    with pytest.raises(rules.Refused):
        rules.read_archive(gzip.compress(raw + raw, mtime=0))


@pytest.mark.parametrize("kind", [tarfile.XHDTYPE, tarfile.XGLTYPE, tarfile.GNUTYPE_LONGNAME])
def test_physical_extension_records_refused(kind):
    # All three disappear in tarfile's logical member view. The logical file is
    # innocuous; rejecting it requires inspecting the physical extension header.
    content = pax_record(b"comment=hidden-metadata\n")
    if kind == tarfile.GNUTYPE_LONGNAME:
        content = b"file\0"
    extension = tarfile.TarInfo("extension")
    extension.type, extension.size = kind, len(content)
    raw = (extension.tobuf(format=tarfile.USTAR_FORMAT) + content
           + b"\0" * (-len(content) % 512) + gzip.decompress(rules.archive({"file": b"x"})))
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as logical:
        assert [member.name for member in logical] == ["file"]
    with pytest.raises(rules.Refused, match="nonordinary physical header"):
        rules.read_archive(gzip.compress(raw, mtime=0))


@pytest.mark.parametrize("position", [513, 1023])
def test_nonzero_physical_file_padding(position):
    raw = bytearray(gzip.decompress(rules.archive({"file": b"x"})))
    raw[position] = 65
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as logical:
        stream = logical.extractfile("file")
        assert stream is not None and stream.read() == b"x"
    with pytest.raises(rules.Refused, match="file padding"):
        rules.read_archive(gzip.compress(raw, mtime=0))


def test_nonzero_ignored_header_bytes():
    raw = bytearray(gzip.decompress(rules.archive({"file": b"x"})))
    raw[500] = 65  # Unused USTAR header tail; repair checksum to isolate this defect.
    raw[148:156] = b" " * 8
    raw[148:156] = f"{sum(raw[:512]):06o}\0 ".encode("ascii")
    with pytest.raises(rules.Refused, match="noncanonical physical header"):
        rules.read_archive(gzip.compress(raw, mtime=0))


def test_physical_member_count_edges():
    for count in (rules.MAX_MEMBERS - 1, rules.MAX_MEMBERS, rules.MAX_MEMBERS + 1):
        data = malicious_tar([(f"file-{i}", tarfile.REGTYPE, 0o644, b"x") for i in range(count)])
        if count <= rules.MAX_MEMBERS:
            assert len(rules.read_archive(data)) == count
        else:
            with pytest.raises(rules.Refused, match="physical member limit"):
                rules.read_archive(data)


def pax_record(value):
    size = len(value) + 3
    while len(str(size).encode() + b" " + value) != size:
        size = len(str(size).encode() + b" " + value)
    return str(size).encode() + b" " + value


@pytest.mark.parametrize("attack", ["oversized-metadata", "excess-metadata-headers", "normalized-path", "padding"])
def test_complete_sdist_physical_refusal_before_stage(prepared, tmp_path, attack):
    release = source_version(prepared)
    files = {**prepared, "PKG-INFO": (
        f"Metadata-Version: 2.4\nName: gsa-agentic-workflows\nVersion: {release}\n\n").encode()}
    prefix = f"gsa_agentic_workflows-{release}/"
    raw = gzip.decompress(rules.archive({prefix + name: data for name, data in files.items()}))
    content, count, kind = b"5 x=\n", 1, tarfile.XGLTYPE
    if attack == "oversized-metadata":
        content *= rules.MAX_FILE // len(content) + 1
        assert len(content) > rules.MAX_FILE
    elif attack == "excess-metadata-headers":
        count = rules.MAX_MEMBERS + 1
    elif attack == "normalized-path":
        # CPython silently strips this trailing slash when applying a PAX path
        # to an ordinary file. Logical membership/digest validation misses it.
        content = pax_record(f"path={prefix}{sorted(files)[0]}/\n".encode())
        kind = tarfile.XHDTYPE
    extension = tarfile.TarInfo("metadata")
    extension.type, extension.size = kind, len(content)
    record = extension.tobuf(format=tarfile.USTAR_FORMAT) + content + b"\0" * (-len(content) % 512)
    hostile_raw = record * count + raw
    if attack == "padding":
        # The first independently sorted selected source is the release manifest.
        # Keep its bytes/hash intact and alter only ignored alignment padding.
        end = 512 + len(files[sorted(files)[0]])
        assert end % 512
        modified = bytearray(raw)
        modified[end] = 65
        hostile_raw = bytes(modified)
    hostile = gzip.compress(hostile_raw, mtime=0)
    archive = tmp_path.resolve() / "hostile.tar.gz"
    archive.write_bytes(hostile)
    archive.chmod(0o644)
    stage = tmp_path.resolve() / "not-created"
    result = subprocess.run(
        [sys.executable, "-I", "-B", str(ROOT / "scripts/build-workspace-payload.py"),
         "--sdist", str(archive), "--stage", str(stage), "--expected-binding", binding(prepared)],
        capture_output=True, text=True, timeout=30, check=False)
    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr == "REFUSED: invalid build input or binding\n"
    assert not stage.exists()
    reason = "file padding" if attack == "padding" else "nonordinary physical header"
    with pytest.raises(rules.Refused, match=reason):
        adapter.sdist_files(hostile, binding(prepared))


def test_corrupt_deflate_cli_refused_without_stage(tmp_path):
    # Valid gzip header; final DEFLATE block uses reserved BTYPE=3. This raises
    # zlib.error, rather than the existing gzip CRC/truncation exception paths.
    data = bytes.fromhex("1f8b08000000000002ff") + b"\x07" + b"\0" * 8
    with pytest.raises(zlib.error):
        gzip.decompress(data)
    archive = tmp_path.resolve() / "corrupt.tar.gz"
    archive.write_bytes(data)
    archive.chmod(0o644)
    stage = tmp_path.resolve() / "not-created"
    result = subprocess.run(
        [sys.executable, "-I", "-B", str(ROOT / "scripts/build-workspace-payload.py"),
         "--sdist", str(archive), "--stage", str(stage), "--expected-binding", "a" * 64],
        capture_output=True, text=True, timeout=30, check=False)
    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr == "REFUSED: invalid build input or binding\n"
    assert not stage.exists()
    with pytest.raises(rules.Refused, match="invalid compressed tar"):
        rules.read_archive(data)


def test_limit_edges(monkeypatch):
    for length in (rules.MAX_PATH - 1, rules.MAX_PATH):
        rules.paths(["a" * length])
    with pytest.raises(rules.Refused):
        rules.paths(["a" * (rules.MAX_PATH + 1)])
    for count in (rules.MAX_MEMBERS - 1, rules.MAX_MEMBERS):
        rules.paths([f"f{i}" for i in range(count)])
    with pytest.raises(rules.Refused):
        rules.paths([f"f{i}" for i in range(rules.MAX_MEMBERS + 1)])
    for size in (rules.MAX_FILE - 1, rules.MAX_FILE):
        rules.bounded({"file": b"x" * size})
    with pytest.raises(rules.Refused):
        rules.bounded({"file": b"x" * (rules.MAX_FILE + 1)})
    oversized = malicious_tar([("file", tarfile.REGTYPE, 0o644, b"x" * (rules.MAX_FILE + 1))])
    with pytest.raises(rules.Refused):
        rules.read_archive(oversized)
    for size in (rules.MAX_EXPANDED - 1, rules.MAX_EXPANDED):
        files = {f"f{i}": b"x" * min(rules.MAX_FILE, size - i * rules.MAX_FILE)
                 for i in range((size + rules.MAX_FILE - 1) // rules.MAX_FILE)}
        rules.bounded(files)
    files["extra"] = b"x"
    with pytest.raises(rules.Refused):
        rules.bounded(files)
    data = rules.archive({"file": b"x"})
    expanded = len(gzip.decompress(data))
    for limit in (len(data) + 1, len(data), len(data) - 1):
        monkeypatch.setattr(rules, "MAX_COMPRESSED", limit)
        if limit >= len(data):
            rules.read_archive(data)
        else:
            with pytest.raises(rules.Refused):
                rules.read_archive(data)
    monkeypatch.setattr(rules, "MAX_COMPRESSED", len(data))
    for limit in (expanded + 1, expanded, expanded - 1):
        monkeypatch.setattr(rules, "MAX_EXPANDED", limit)
        if limit >= expanded:
            rules.read_archive(data)
        else:
            with pytest.raises(rules.Refused):
                rules.read_archive(data)


def test_preflight_before_staging_and_provenance(source, tmp_path):
    (source / ".agents/skills/cross-repo-epic/PROVENANCE.md").write_bytes(b"")
    destination = tmp_path / "never-created"
    with pytest.raises((adapter.inventory.Refused, rules.Refused)):
        files = adapter.source_files(source, REVISION)
        adapter.stage(files, destination, binding(files))
    assert not destination.exists()


@pytest.mark.parametrize("mutation", ["link", "hardlink", "fifo", "wrong-mode", "oversize"])
def test_source_types(source, tmp_path, mutation):
    target = source / "LICENSE"
    if mutation == "link":
        target.unlink()
        target.symlink_to(ROOT / "LICENSE")
    elif mutation == "hardlink":
        os.link(target, tmp_path / "linked")
    elif mutation == "fifo":
        target.unlink()
        os.mkfifo(target)
    elif mutation == "wrong-mode":
        target.chmod(0o755)
    else:
        target.write_bytes(b"x" * (rules.MAX_FILE + 1))
    with pytest.raises((adapter.inventory.Refused, OSError)):
        adapter.source_files(source, REVISION)


def test_marker_and_opaque_roots(source):
    for name in (".import", "tmp", ".orchestrator"):
        directory = source / name
        directory.mkdir()
        (directory / "marker").write_bytes(b"PACKAGE_" + b"PRIVATE_MARKER")
        (directory / "link").symlink_to("/not/read")
    files = adapter.source_files(source, REVISION)
    assert all(b"PACKAGE_" + b"PRIVATE_MARKER" not in data for data in files.values())
    (source / "LICENSE").write_bytes(b"PACKAGE_" + b"PRIVATE_MARKER")
    with pytest.raises(adapter.inventory.Refused):
        adapter.source_files(source, REVISION)


def test_source_unknown_and_generated_fail_closed(source):
    (source / "unknown").mkdir()
    with pytest.raises(adapter.inventory.Refused):
        adapter.source_files(source, REVISION)
    (source / "unknown").rmdir()
    (source / "src/agentic_workflows/resources").mkdir()
    (source / "src/agentic_workflows/resources/manifest.json").write_text("{}")
    with pytest.raises(adapter.inventory.Refused):
        adapter.source_files(source, REVISION)


def test_version_and_revision_binding(source):
    with pytest.raises(rules.Refused):
        adapter.source_files(source, "not-a-revision")
    current = (source / "version.txt").read_text().strip()
    major, minor, patch = current.split(".")
    (source / ".release-please-manifest.json").write_text(
        json.dumps({".": f"{major}.{minor}.{int(patch) + 1}"}))
    with pytest.raises(rules.Refused):
        adapter.source_files(source, REVISION)


def test_payload_manifest_and_revision(prepared):
    payload = rules.read_archive(prepared[rules.RESOURCE + "payload.tar.gz"])
    assert sorted(payload) == expected_members("payload", prepared)
    manifest = json.loads(prepared[rules.RESOURCE + "manifest.json"])
    assert [row["path"] for row in manifest["members"]] == expected_members("payload", prepared)
    for row in manifest["members"]:
        assert row["mode"] == "0644" and row["owned"] is True
        assert row["size"] == len(payload[row["path"]])
        assert row["sha256"] == rules.digest(payload[row["path"]])
        assert row["owner"] == "GSA-TTS/agentic-coding-maintainers"
    identity = json.loads(prepared[rules.BINDING])
    assert identity["version"] == source_version(prepared)
    assert identity["source_revision"] == REVISION
    assert identity["git_cleanliness"] == "not-verified-by-builder"
    assert identity["source_revision_basis"] == "caller-trusted-expected-revision"
    assert json.loads(payload["metadata/inspection.json"])["installed_dispatch"] == []
    assert sorted([*prepared, "PKG-INFO"]) == sorted(expected_members("sdist", prepared))


@pytest.mark.parametrize("change", ["hash", "extra", "missing", "provenance", "report", "payload", "manifest"])
def test_exact_closure_refusal(prepared, tmp_path, change):
    expected = binding(prepared)
    files = copy.deepcopy(prepared)
    if change == "extra":
        files["unexpected"] = b"x"
    elif change == "missing":
        del files["LICENSE"]
    elif change == "provenance":
        identity = json.loads(files[rules.BINDING])
        identity["source_revision"] = "b" * 40
        files[rules.BINDING] = rules.canonical(identity)
    else:
        name = {"hash": "LICENSE", "report": rules.REPORT,
                "payload": rules.RESOURCE + "payload.tar.gz",
                "manifest": rules.RESOURCE + "manifest.json"}[change]
        files[name] += b"changed"
    with pytest.raises(rules.Refused):
        adapter.stage(files, tmp_path / "rejected", expected)
    assert not (tmp_path / "rejected").exists()


def test_stage_binding_and_no_overwrite(prepared, tmp_path):
    stage = tmp_path.resolve() / "stage"
    adapter.stage(prepared, stage, binding(prepared))
    assert adapter.read_stage(stage, binding(prepared)) == prepared
    with pytest.raises(rules.Refused):
        adapter.read_stage(stage, "")
    with pytest.raises(FileExistsError):
        adapter.stage(prepared, stage, binding(prepared))
    (stage / "LICENSE").write_bytes(b"changed")
    with pytest.raises(rules.Refused):
        adapter.read_stage(stage, binding(prepared))


@pytest.mark.parametrize("change", ["hash", "extra", "missing", "provenance", "metadata", "root"])
def test_sdist_boundary_refusal(prepared, change):
    files = dict(prepared)
    version = source_version(prepared)
    files["PKG-INFO"] = f"Metadata-Version: 2.4\nName: gsa-agentic-workflows\nVersion: {version}\n\n".encode()
    root = f"gsa_agentic_workflows-{version}/"
    if change == "hash":
        files["LICENSE"] += b"changed"
    elif change == "extra":
        files["hidden"] = b"unexpected"
    elif change == "missing":
        del files["version.txt"]
    elif change == "provenance":
        del files[rules.REPORT]
    elif change == "metadata":
        files["PKG-INFO"] = f"Name: other\nVersion: {version}\n\n".encode()
    else:
        root = "other/"
    data = rules.archive({root + name: value for name, value in files.items()})
    with pytest.raises(rules.Refused):
        adapter.sdist_files(data, binding(prepared))


def test_stage_ancestry_symlink_and_special(prepared, tmp_path):
    parent = tmp_path.resolve() / "real"
    parent.mkdir()
    alias = tmp_path.resolve() / "alias"
    alias.symlink_to(parent, target_is_directory=True)
    with pytest.raises(OSError):
        adapter.stage(prepared, alias / "stage", binding(prepared))
    stage = parent / "stage"
    adapter.stage(prepared, stage, binding(prepared))
    (stage / "LICENSE").unlink()
    (stage / "LICENSE").symlink_to(ROOT / "LICENSE")
    with pytest.raises((adapter.inventory.Refused, OSError)):
        adapter.read_stage(stage, binding(prepared))


def test_deterministic_prebuild(source):
    first = adapter.source_files(source, REVISION)
    for name in rules.INPUTS:
        os.utime(source / name, (1234567890, 1234567890))
    second = adapter.source_files(source, REVISION)
    assert first == second
    assert rules.archive({"b": b"two", "a": b"one"}) == rules.archive({"a": b"one", "b": b"two"})


def backend(stage, output, target, expected):
    environment = dict(os.environ, WORKFLOWS_BUILD_BINDING=expected,
                       SOURCE_DATE_EPOCH="1580601600", PYTHONDONTWRITEBYTECODE="1")
    result = subprocess.run([sys.executable, "-I", "-B", "-m", "hatchling", "build",
                             "-t", target, "-d", str(output)], cwd=stage, env=environment,
                            capture_output=True, text=True, timeout=60, check=False)
    assert result.returncode == 0, result.stderr
    return next(output.iterdir())


@pytest.mark.parametrize("release_change", [False, True], ids=["current-version", "matching-version-change"])
def test_actual_hatchling_sdist_wheel(source, tmp_path, release_change):
    # Missing backend is a test failure, not a skipped qualification.
    from importlib.metadata import version
    assert version("hatchling") == "1.33.0"
    if release_change:
        major, minor, patch = (source / "version.txt").read_text().strip().split(".")
        changed = f"{major}.{minor}.{int(patch) + 1}"
        (source / "version.txt").write_text(changed + "\n")
        (source / ".release-please-manifest.json").write_text(json.dumps({".": changed}) + "\n")
    prepared = adapter.source_files(source, REVISION)
    release = source_version(prepared)
    wheels = []
    sdists = []
    for suffix in ("first", "unrelated-longer-second"):
        parent = tmp_path.resolve() / suffix
        parent.mkdir()
        stage = parent / "source-stage"
        adapter.stage(prepared, stage, binding(prepared))
        sdist = backend(stage, parent / "sdists", "sdist", binding(prepared))
        sdists.append(sdist.read_bytes())
        archived = rules.read_archive(sdist.read_bytes())
        assert {n.split("/", 1)[0] for n in archived} == {f"gsa_agentic_workflows-{release}"}
        assert sorted(n.split("/", 1)[1] for n in archived) == sorted(expected_members("sdist", prepared))
        files = adapter.sdist_files(sdist.read_bytes(), binding(prepared))
        assert files == prepared
        wheel_stage = parent / "wheel-stage"
        adapter.stage(files, wheel_stage, binding(prepared))
        wheel = backend(wheel_stage, parent / "wheels", "wheel", binding(prepared))
        wheels.append(wheel.read_bytes())
        with zipfile.ZipFile(wheel) as archive:
            assert sorted(archive.namelist()) == sorted(expected_members("wheel", prepared))
            for name in archive.namelist():
                assert b"PACKAGE_" + b"PRIVATE_MARKER" not in archive.read(name)
                assert str(parent).encode() not in archive.read(name)
            assert archive.read("agentic_workflows/resources/payload.tar.gz") == files[rules.RESOURCE + "payload.tar.gz"]
            metadata = BytesParser().parsebytes(archive.read(f"gsa_agentic_workflows-{release}.dist-info/METADATA"))
            assert metadata["Name"] == "gsa-agentic-workflows"
            assert metadata["Version"] == release
            assert metadata.get_all("Requires-Dist") is None
    # These are outer-byte assertions, not a payload-only reproducibility claim.
    assert sdists[0] == sdists[1]
    assert wheels[0] == wheels[1]


def test_actual_backend_refuses_missing_external_binding(prepared, tmp_path):
    stage = tmp_path.resolve() / "stage"
    adapter.stage(prepared, stage, binding(prepared))
    environment = dict(os.environ, WORKFLOWS_BUILD_BINDING="", PYTHONDONTWRITEBYTECODE="1")
    result = subprocess.run([sys.executable, "-I", "-B", "-m", "hatchling", "build",
                             "-t", "wheel", "-d", str(tmp_path / "out")],
                            cwd=stage, env=environment, capture_output=True, text=True,
                            timeout=60, check=False)
    assert result.returncode != 0
    assert "external binding required" in result.stderr
