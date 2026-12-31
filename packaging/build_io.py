"""Narrow source/staging adapter. Run only as reviewed code in the sandbox."""

from __future__ import annotations

import importlib.util
import os
import stat
from email.parser import BytesParser
from pathlib import Path
from typing import Any


def load(name: str, path: Path) -> Any:
    # These are implementation-relative reviewed modules, never paths from selection JSON.
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ValueError("missing build implementation")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


HERE = Path(__file__).resolve().parent
rules = load("workflow_build_rules", HERE / "build_rules.py")
inventory = load("workflow_source_inventory", HERE.parent / "scripts/package-inventory.py")


def absolute(path: Path) -> None:
    rules.require(path.is_absolute() and ".." not in path.parts, "absolute physical path required")


def source_files(root: Path, revision: str) -> dict[str, bytes]:
    """Validate full source before excluding any skill or staging any byte."""
    absolute(root)
    with inventory.directory("/") as anchor, inventory.beneath(anchor, list(root.parts[1:])) as fd:
        source = inventory.Source(fd)
        report = inventory.inspect(source, inventory.load_json(source, "packaging/inventory.json"))
        inputs = {name: source.read(name) for name in rules.INPUTS}
        # Bind the recipe actually running, not a replacement in an inspected checkout.
        for name in rules.RECIPE:
            rules.require(inputs[name] == (HERE.parent / name).read_bytes(), "executed recipe mismatch")
        report_data = rules.canonical(report)
        binding = rules.identity(inputs, report_data, revision)
        files = {**inputs, rules.REPORT: report_data, rules.BINDING: rules.canonical(binding),
                 **rules.resources(inputs, binding)}
        rules.validate_closure(files, rules.digest(files[rules.BINDING]))
        return files


def stage(files: dict[str, bytes], destination: Path, expected_binding: str) -> None:
    """Fresh private tree only; all inputs validated in memory before first write.

    Parent must be caller-owned and quiescent. Failure leaves an unselected tree for
    the caller to inspect; no recursive deletion or existing installation changes.
    """
    rules.validate_closure(files, expected_binding)
    absolute(destination)
    rules.paths([destination.name])
    with inventory.directory("/") as anchor, inventory.beneath(
            anchor, list(destination.parent.parts[1:])) as parent:
        os.mkdir(destination.name, mode=0o700, dir_fd=parent)
        with inventory.directory(destination.name, parent) as root:
            directories: set[str] = set()
            for name, data in sorted(files.items()):
                parts = name.split("/")
                for index in range(1, len(parts)):
                    prefix = "/".join(parts[:index])
                    if prefix not in directories:
                        with inventory.beneath(root, parts[:index - 1]) as fd:
                            os.mkdir(parts[index - 1], mode=0o755, dir_fd=fd)
                        directories.add(prefix)
                with inventory.beneath(root, parts[:-1]) as fd:
                    output = os.open(parts[-1], os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                                     0o600, dir_fd=fd)
                with os.fdopen(output, "wb") as stream:
                    stream.write(data)
                    os.fchmod(stream.fileno(), 0o644)


def read_stage(root: Path, expected_binding: str) -> dict[str, bytes]:
    absolute(root)
    with inventory.directory("/") as anchor, inventory.beneath(anchor, list(root.parts[1:])) as fd:
        source = inventory.Source(fd)
        names = []
        for name in source.names(fd):
            info = os.stat(name, dir_fd=fd, follow_symlinks=False)
            names.extend(source.walk(name) if stat.S_ISDIR(info.st_mode) else [name])
        rules.paths(names)
        files = {}
        for name in names:
            info = source.info(name)
            rules.require(stat.S_IMODE(info.st_mode) == 0o644, "staged mode")
            files[name] = source.read(name)
        # Hatchling's sole extra sdist member is metadata, not an executable input.
        metadata = files.pop("PKG-INFO", None)
        rules.validate_closure(files, expected_binding)
        if metadata is not None:
            parsed = BytesParser().parsebytes(metadata)
            identity = rules.json_object(files[rules.BINDING])
            rules.require(parsed.get_all("Name") == [identity["distribution"]]
                          and parsed.get_all("Version") == [identity["version"]]
                          and not parsed.get_all("Requires-Dist"), "sdist metadata mismatch")
        return files


def sdist_files(data: bytes, expected_binding: str) -> dict[str, bytes]:
    """Validate a backend sdist in memory before staging; no extractall."""
    archived = rules.read_archive(data)
    roots = {name.split("/")[0] for name in archived}
    rules.require(len(roots) == 1 and all("/" in name for name in archived), "sdist root")
    files = {name.split("/", 1)[1]: content for name, content in archived.items()}
    metadata = files.pop("PKG-INFO", None)
    rules.require(metadata is not None, "sdist metadata missing")
    assert metadata is not None
    rules.validate_closure(files, expected_binding)
    binding = rules.json_object(files[rules.BINDING])
    rules.require(roots == {"gsa_agentic_workflows-" + binding["version"]}, "sdist identity")
    parsed = BytesParser().parsebytes(metadata)
    rules.require(parsed.get_all("Name") == [binding["distribution"]]
                  and parsed.get_all("Version") == [binding["version"]]
                  and not parsed.get_all("Requires-Dist"), "sdist metadata mismatch")
    return files
