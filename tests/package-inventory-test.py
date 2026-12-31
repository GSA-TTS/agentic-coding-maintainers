"""Offline inventory regressions; execute only in the workspace sandbox."""

from __future__ import annotations

import contextlib
import copy
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

if not sys.flags.isolated or not sys.dont_write_bytecode:
    raise SystemExit("Run this sandbox test with python3 -I -B")

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("package_inventory", ROOT / "scripts/package-inventory.py")
assert SPEC is not None and SPEC.loader is not None
inventory = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(inventory)
FIXTURES = ROOT / "tests/fixtures/package-inventory"


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        # Copy only the independently enumerated sources, not classifier output.
        members = [p for p in (FIXTURES / "source-members.txt").read_text().splitlines()
                   if p and not p.startswith("#")]
        extra = ["LICENSE", "version.txt", "docs/PACKAGE-WORKSPACE-CONTRACT.md",
                 "scripts/package-inventory.py", "tests/package-inventory-test.py",
                  "tests/fixtures/package-inventory/source-members.txt",
                  "tests/fixtures/package-inventory/expected-selection.json",
                  ".release-please-manifest.json", "pyproject.toml", "docs/PACKAGE-BUILD.md",
                  "scripts/build-workspace-payload.py", "tests/packaging/test_build.py",
                  "tests/packaging/expected-artifacts.json", "tools/packaging/README.md",
                   "tools/packaging/build-requirements.lock", "scripts/check-packaging.py",
                   "tests/check-packaging-test.py"]
        for name in sorted(set(members + extra)):
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)
            target.chmod(0o644)
        for skill in ("cross-repo-epic", "workspace-orchestrator"):
            (self.root / f".agents/skills/{skill}/run.sh").chmod(0o755)
        self.config_path = self.root / "packaging/inventory.json"
        self.config = json.loads(self.config_path.read_text())

    def write_config(self):
        self.config_path.write_text(json.dumps(self.config))

    def refuses(self):
        with self.assertRaises((inventory.Refused, OSError)):
            inventory.check(self.root)

    def test_reviewed_source(self):
        result = inventory.check(ROOT)
        self.assertEqual(result["status"], "classified")
        self.assertEqual(sum(r["decision"] == "ship" for r in result["files"]), 3)

    def test_independent_exact_selection(self):
        result = inventory.check(self.root)
        self.assertEqual(
            [(r["origin"], r["destination"], r["mode"]) for r in result["files"]
             if r["decision"] == "ship"],
            [("LICENSE", "LICENSE", "0644"),
             ("docs/PACKAGE-WORKSPACE-CONTRACT.md", "docs/PACKAGE-WORKSPACE-CONTRACT.md", "0644"),
             ("version.txt", "version.txt", "0644")])
        self.assertEqual(result["generated"][0]["destination"], "metadata/inspection.json")
        for row in result["files"]:
            self.assertTrue(row["reason"])
            self.assertTrue(row["owner"])
            self.assertTrue(row["provenance"])
            if row["origin"].startswith((".agents/", ".opencode/")):
                self.assertEqual(row["decision"], "exclude")
                self.assertIsNone(row["destination"])

    def test_extra_skill(self):
        extra = self.root / ".agents/skills/unreviewed/SKILL.md"
        extra.parent.mkdir()
        extra.write_text("unreviewed")
        self.refuses()

    def test_extra_skill_member(self):
        (self.root / ".agents/skills/cross-repo-epic/extra.md").write_text("extra")
        self.refuses()

    def test_extra_inventory_fixture(self):
        (self.root / "tests/fixtures/package-inventory/extra.json").write_text("{}")
        self.refuses()

    def test_hidden_extra_and_empty_directory(self):
        path = self.root / ".opencode/.unexpected"
        path.mkdir()
        self.refuses()
        (path / "file").write_text("extra")
        self.refuses()

    def test_unknown_root(self):
        (self.root / "unexpected-package-root").mkdir()
        self.refuses()

    def test_missing_expected_source_member(self):
        (self.root / ".agents/skills/cross-repo-epic/SKILL.md").unlink()
        self.refuses()

    def test_omitted_manifest_member(self):
        self.config["files"] = self.config["files"][1:]
        self.write_config()
        self.refuses()

    def test_selection_cannot_expand(self):
        self.config["files"].append({"origin": "AGENTS.md", "decision": "ship",
                                     "destination": "AGENTS.md", "mode": "0644",
                                     "reason": "unreviewed expansion"})
        self.write_config()
        self.refuses()

    def test_destination_collisions(self):
        for paths in (["x", "x"], ["X", "x"], ["Straße", "STRASSE"],
                      ["é", "e\u0301"], ["folder", "FOLDER/file"]):
            with self.subTest(paths=paths), self.assertRaises(inventory.Refused):
                inventory.check_paths(paths)
        self.config["files"][1]["destination"] = "license"
        self.write_config()
        self.refuses()

    def test_unsafe_paths(self):
        for path in ("", "/root", "../x", "a/../b", "a//b", "C:/x", "a\\b",
                     "a/./b", "a/", "a\x00b", "a\nb", "a "):
            with self.subTest(path=path), self.assertRaises(inventory.Refused):
                inventory.safe_path(path)

    def test_all_six_modified_role_copies(self):
        roles = ["backlog-project-monitor", "implementation-worker", "orchestration-qa",
                 "pr-review-coordinator", "qa-reviewer", "security-reviewer"]
        for role in roles:
            path = self.root / f".opencode/agents/{role}.md"
            original = path.read_bytes()
            path.write_bytes(original + b"changed\n")
            with self.subTest(role=role):
                self.refuses()
            path.write_bytes(original)

    def test_modified_command_copy(self):
        path = self.root / ".opencode/commands/orchestrate-start.md"
        path.write_text("changed")
        self.refuses()

    def test_missing_copy_check_cannot_bypass(self):
        self.config["copy_pairs"].pop()
        self.write_config()
        self.refuses()

    def test_wrong_executable_mode(self):
        path = self.root / ".agents/skills/cross-repo-epic/run.sh"
        path.chmod(0o644)
        self.refuses()

    def test_wrong_shipped_mode(self):
        (self.root / "LICENSE").chmod(0o755)
        self.refuses()

    def test_private_marker_in_ship_and_build_input(self):
        for name in ("LICENSE", "tests/package-inventory-test.py"):
            path = self.root / name
            data = path.read_bytes()
            path.write_bytes(data + b"PACKAGE_" + b"PRIVATE_MARKER")
            with self.subTest(path=name):
                self.refuses()
            path.write_bytes(data)

    def test_opaque_private_trees_are_not_read(self):
        private = self.root / ".orchestrator"
        private.mkdir()
        (private / "task.json").write_bytes(b"PACKAGE_" + b"PRIVATE_MARKER")
        (private / "escape").symlink_to("/not/read")
        result = inventory.check(self.root)
        self.assertIn(".orchestrator", result["opaque_exclusions"])
        self.assertFalse(any("task.json" in r["origin"] for r in result["files"]))

    def test_known_generated_private_roots_are_not_read(self):
        for name in (".import", "tmp"):
            private = self.root / name
            private.mkdir()
            (private / "marker").write_bytes(b"PACKAGE_" + b"PRIVATE_MARKER")
            (private / "escape").symlink_to("/not/read")
        original_read = inventory.Source.read
        original_walk = inventory.Source.walk

        def reject_private(path):
            self.assertNotIn(path.split("/")[0], (".import", "tmp"))

        def guarded_read(source, path):
            reject_private(path)
            return original_read(source, path)

        def guarded_walk(source, path):
            reject_private(path)
            return original_walk(source, path)

        with mock.patch.object(inventory.Source, "read", guarded_read), \
                mock.patch.object(inventory.Source, "walk", guarded_walk):
            result = inventory.check(self.root)
        for name in (".import", "tmp"):
            self.assertIn(name, result["opaque_exclusions"])
            self.assertFalse(any(r["origin"].startswith(name + "/") for r in result["files"]))
        (self.root / ".unknown-generated-root").mkdir()
        self.refuses()

    def test_missing_and_empty_provenance(self):
        path = self.root / ".agents/skills/federal-authority-research/PROVENANCE.md"
        path.write_bytes(b"")
        self.refuses()
        path.unlink()
        self.refuses()

    def test_file_and_directory_symlinks(self):
        path = self.root / "LICENSE"
        path.unlink()
        path.symlink_to(ROOT / "LICENSE")
        self.refuses()
        path.unlink()
        shutil.copyfile(ROOT / "LICENSE", path)
        directory = self.root / ".opencode/agents"
        shutil.rmtree(directory)
        directory.symlink_to(ROOT / ".opencode/agents", target_is_directory=True)
        self.refuses()

    def test_hardlink_and_special_file(self):
        path = self.root / "LICENSE"
        scratch = self.root / ".scratch"
        scratch.mkdir()
        os.link(path, scratch / "linked")
        self.refuses()
        (scratch / "linked").unlink()
        path.unlink()
        os.mkfifo(path)
        self.refuses()

    def test_limits(self):
        for length in (inventory.MAX_PATH - 1, inventory.MAX_PATH):
            self.assertEqual(inventory.safe_path("a" * length), "a" * length)
        with self.assertRaises(inventory.Refused):
            inventory.safe_path("a" * (inventory.MAX_PATH + 1))
        path = self.root / "LICENSE"
        for length in (inventory.MAX_FILE - 1, inventory.MAX_FILE):
            path.write_bytes(b"x" * length)
            self.assertEqual(inventory.check(self.root)["status"], "classified")
        path.write_bytes(b"x" * (inventory.MAX_FILE + 1))
        self.refuses()

    def test_duplicate_json_key_and_invalid_schema(self):
        self.config_path.write_text('{"format":1,"format":1}')
        self.refuses()
        self.config = {"format": 1}
        self.write_config()
        self.refuses()

    def test_cli_codes_and_no_mutation(self):
        before = {str(p.relative_to(self.root)): (p.read_bytes(), p.stat().st_mode,
                                                p.stat().st_mtime_ns)
                  for p in self.root.rglob("*") if p.is_file()}
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(inventory.main(["--root", str(self.root)]), 0)
            self.assertEqual(inventory.main(["--root", str(self.root)]), 0)
        after = {str(p.relative_to(self.root)): (p.read_bytes(), p.stat().st_mode,
                                               p.stat().st_mtime_ns)
                 for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(before, after)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(inventory.main(["--root", "relative"]), 1)
            self.assertEqual(inventory.main(["--root", str(self.root / "absent")]), 3)
            with self.assertRaises(SystemExit) as raised:
                inventory.main([])
            self.assertEqual(raised.exception.code, 2)

    def test_total_and_entry_budgets(self):
        # Exercise budget edges without allocating tens of MiB or thousands of files.
        with inventory.directory(str(self.root)) as fd:
            source = inventory.Source(fd)
            size = (self.root / "LICENSE").stat().st_size
            source.total = inventory.MAX_TOTAL - size - 1
            source.read("LICENSE")
            self.assertEqual(source.total, inventory.MAX_TOTAL - 1)
            source = inventory.Source(fd)
            source.total = inventory.MAX_TOTAL - size
            source.read("LICENSE")
            self.assertEqual(source.total, inventory.MAX_TOTAL)
            with self.assertRaises(inventory.Refused):
                source.read("version.txt")
            source.entries = inventory.MAX_ENTRIES
            with self.assertRaises(inventory.Refused):
                source.names(fd)
        single = self.root / "one-entry"
        single.mkdir()
        (single / "file").write_text("inert")
        with inventory.directory(str(single)) as fd:
            source = inventory.Source(fd)
            for initial in (inventory.MAX_ENTRIES - 2, inventory.MAX_ENTRIES - 1):
                source.entries = initial
                self.assertEqual(source.names(fd), ["file"])
                self.assertEqual(source.entries, initial + 1)
            with self.assertRaises(inventory.Refused):
                source.names(fd)

    def test_generated_recipe_requires_classified_inputs(self):
        self.config["generated"][0]["inputs"] = [".orchestrator/task.json"]
        self.write_config()
        self.refuses()

    def test_cli_huge_json_integer_is_redacted(self):
        for digits in (4301, 5000):
            with self.subTest(digits=digits):
                self.config_path.write_text('{"format":' + "9" * digits + '}')
                result = subprocess.run(
                    [sys.executable, "-I", "-B", "-X", "int_max_str_digits=4300",
                     str(ROOT / "scripts/package-inventory.py"), "--root", str(self.root)],
                    capture_output=True, text=True, timeout=15, check=False)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")
                self.assertEqual(result.stderr,
                                 "REFUSED: invalid, changed or unclassified inventory input\n")

    def test_recipe_exact_inputs_not_just_classified_paths(self):
        approved = ["version.txt", "packaging/inventory.json",
                    "docs/PACKAGE-WORKSPACE-CONTRACT.md"]
        self.assertEqual(self.config["generated"][0]["inputs"], approved)
        for inputs in (["LICENSE"], approved[1:], approved + ["version.txt"],
                       ["LICENSE", *approved[1:]], list(reversed(approved))):
            with self.subTest(inputs=inputs):
                self.config["generated"][0]["inputs"] = inputs
                self.write_config()
                self.refuses()

    def test_oversized_metadata_refused_before_row_expansion(self):
        original = copy.deepcopy(self.config)
        cases = [(["owner"], "x" * 1_000_000), (["owner"], "x" * 129),
                 (["source_repository"], "a/" + "b" * 200),
                 (["reviewed_base"], "a" * 41),
                 (["files", 0, "reason"], "r" * 513),
                 (["generated", 0, "reason"], "r" * 513),
                 (["exclude_groups", ".agents/skills/workspace-orchestrator"], "r" * 513),
                 (["opaque_exclusions", ".scratch"], "r" * 513)]
        for keys, value in cases:
            with self.subTest(keys=keys, size=len(value)):
                self.config = copy.deepcopy(original)
                target = self.config
                for key in keys[:-1]:
                    target = target[key]
                target[keys[-1]] = value
                self.write_config()
                self.refuses()

    def test_metadata_limits_accept_boundary(self):
        for offset in (-1, 0):
            self.config["owner"] = "o" * (128 + offset)
            self.config["source_repository"] = "a/" + "b" * (199 + offset)
            self.config["files"][0]["reason"] = "r" * (512 + offset)
            self.write_config()
            self.assertEqual(inventory.check(self.root)["status"], "classified")

    def test_metadata_schema_types_and_identity_syntax(self):
        original = copy.deepcopy(self.config)
        for field, value in (("owner", []), ("source_repository", {}),
                             ("reviewed_base", True), ("owner", "bad\nowner"),
                             ("source_repository", "not-a-slug"),
                             ("reviewed_base", "z" * 40), ("copy_pairs", {}),
                             ("provenance", "not-a-list")):
            with self.subTest(field=field, value=value):
                self.config = copy.deepcopy(original)
                self.config[field] = value
                self.write_config()
                out, err = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    self.assertEqual(inventory.main(["--root", str(self.root)]), 1)
                self.assertEqual(out.getvalue(), "")
                self.assertEqual(err.getvalue(),
                                 "REFUSED: invalid, changed or unclassified inventory input\n")

    def test_expected_metadata_schema_bounds(self):
        path = self.root / "tests/fixtures/package-inventory/expected-selection.json"
        expected = json.loads(path.read_text())
        for field, value in (("roles", "not-a-list"), ("skills", ["s" * 65]),
                             ("commands", ["c"] * 65), ("ship", []),
                             ("recipe_inputs", [])):
            with self.subTest(field=field):
                changed = copy.deepcopy(expected)
                changed[field] = value
                path.write_text(json.dumps(changed))
                self.refuses()

    def test_serialized_output_budget_with_valid_report(self):
        # Independent encoding expectation includes the CLI's trailing newline.
        result = inventory.check(self.root)
        expected = json.dumps(result, sort_keys=True, indent=2) + "\n"
        size = len(expected.encode("utf-8"))
        self.assertLess(size, 1024 * 1024)
        for budget in (size + 1, size, size - 1):
            with self.subTest(budget=budget):
                out, err = io.StringIO(), io.StringIO()
                # create=True lets the old script demonstrate ignored-budget failure.
                with mock.patch.object(inventory, "MAX_OUTPUT", budget, create=True), \
                        contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    code = inventory.main(["--root", str(self.root)])
                if budget >= size:
                    self.assertEqual(code, 0)
                    self.assertEqual(out.getvalue(), expected)
                    self.assertEqual(err.getvalue(), "")
                else:
                    self.assertEqual(code, 1)
                    self.assertEqual(out.getvalue(), "")
                    self.assertEqual(err.getvalue(),
                                     "REFUSED: invalid, changed or unclassified inventory input\n")

    def test_output_serializer_hard_limit_edges(self):
        # Keep these edges independent of report membership and digest changes.
        overhead = len((json.dumps({"padding": ""}, sort_keys=True, indent=2) + "\n").encode())
        for size in (1024 * 1024 - 1, 1024 * 1024, 1024 * 1024 + 1):
            report = {"padding": "x" * (size - overhead)}
            with self.subTest(size=size):
                if size <= 1024 * 1024:
                    self.assertEqual(len(inventory.serialize_report(report).encode()), size)
                else:
                    with self.assertRaises(inventory.Refused):
                        inventory.serialize_report(report)

    def test_root_ancestry_symlink_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            alias = Path(directory).resolve() / "alias"
            alias.symlink_to(self.root.parent, target_is_directory=True)
            with self.assertRaises((inventory.Refused, OSError)):
                inventory.check(alias / self.root.name)


if __name__ == "__main__":
    unittest.main()
