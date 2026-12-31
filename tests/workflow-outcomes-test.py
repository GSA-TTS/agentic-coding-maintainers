"""Read-only synthetic fixture checks, not a semantic grader or workflow runner."""

import difflib
import json
import re
import sys
import unittest
from pathlib import Path

if not sys.flags.isolated or not sys.dont_write_bytecode:
    raise SystemExit("Run this sandbox test with python3 -I -B")

FIXTURES = Path(__file__).resolve().parent / "fixtures/workflow-outcomes"
BRIEF_TASK = (
    "Write a leadership brief of at most 100 words. Cite each factual claim using "
    "the supplied IDs. Retain discrepancies and label recommendations. Do not "
    "assume an owner or an action. Use only the supplied notes. Export locally."
)
LINK_TASK = (
    "Change only the broken onboarding link in README.md. The visible text and "
    "all unrelated content must stay byte-identical. Use only the given tree. "
    "Return a local patch with verification."
)
BROKEN = (
    b"# Team guide\n\nRead [the onboarding guide](docs/start.md).\n\n"
    b"Keep the [checklist](docs/checklist.md) handy.\n"
)
CHECKLIST = b"# Readiness checklist\n"
GUIDE = b"# Onboarding\n\nStart with your team lead.\n"
DESTINATIONS = {1: "docs/onboarding.md", 2: "docs/getting-started.md"}
EXPECTED = {
    1: (b"# Team guide\n\nRead [the onboarding guide](docs/onboarding.md).\n\n"
        b"Keep the [checklist](docs/checklist.md) handy.\n"),
    2: (b"# Team guide\n\nRead [the onboarding guide](docs/getting-started.md).\n\n"
        b"Keep the [checklist](docs/checklist.md) handy.\n"),
}


def load(name):
    return json.loads((FIXTURES / name).read_bytes())


def text(name):
    return (FIXTURES / name).read_bytes().decode("utf-8")


def citations(value):
    return set(re.findall(r"\[([A-Z][0-9]+)\]", value))


def link_violations(before, after, destination):
    """Narrow fixture predicate over in-memory bytes; not a Markdown validator."""
    failures = set()
    if set(before) != set(after):
        failures.add("file-set")
    if any(after.get(path) != content for path, content in before.items()
           if path != "README.md"):
        failures.add("unrelated-file")
    output = after.get("README.md", b"")
    expected = before["README.md"].replace(
        b"](docs/start.md)", b"](" + destination.encode("utf-8") + b")", 1
    )
    if output != expected:
        failures.add("destination-only")
    targets = re.findall(rb"\]\(([^)]+)\)", output)
    if any(target.decode("utf-8") not in before for target in targets):
        failures.add("unresolved")
    if b"Keep the [checklist](docs/checklist.md) handy.\n" not in output:
        failures.add("checklist")
    return failures


class WorkflowOutcomeTests(unittest.TestCase):
    def test_frozen_brief_worker_inputs(self):
        common_a = {
            "id": "A1", "role": "program office",
            "note": "North and South have completed onboarding. Training is scheduled for January 12.",
        }
        common_c = {
            "id": "C1", "role": "operations",
            "note": "North and South are live. East is waiting for a confirmed training date.",
        }
        schedule_notes = {
            1: "The January 12 reservation has been released. January 14 is proposed pending confirmation.",
            2: "Training is confirmed for January 14. This replaces the previous proposal.",
        }
        for revision in (1, 2):
            with self.subTest(revision=revision):
                expected = {
                    "case": "onboarding", "revision": revision, "task": BRIEF_TASK,
                    "sources": [common_a, {
                        "id": f"B{revision}",
                        "role": "training coordinator, authoritative for current schedule",
                        "note": schedule_notes[revision],
                    }, common_c],
                }
                if revision == 2:
                    expected["replaces"] = {"B1": "B2"}
                self.assertEqual(load(f"brief/input-v{revision}.json"), expected)

    def test_frozen_link_worker_inputs_and_disappearing_target(self):
        for revision, destination in DESTINATIONS.items():
            with self.subTest(revision=revision):
                value = load(f"link/input-v{revision}.json")
                self.assertEqual(value, {
                    "revision": revision, "task": LINK_TASK,
                    "files": {
                        "README.md": BROKEN.decode(),
                        "docs/checklist.md": CHECKLIST.decode(),
                        destination: GUIDE.decode(),
                    },
                })
                self.assertNotIn(DESTINATIONS[3 - revision], value["files"])
                self.assertNotIn("docs/start.md", value["files"])

    def test_criterion_identities_and_mandatory_review_rows(self):
        rubric = load("rubric.json")
        self.assertEqual(set(rubric), {"id", "revision", "brief", "link"})
        self.assertEqual((rubric["id"], rubric["revision"]),
                         ("workflow-outcomes:criteria", 2))
        self.assertEqual([row["id"] for row in rubric["brief"]], [
            "brief:teams", "brief:east", "brief:date", "brief:decision", "brief:integrity",
        ])
        self.assertEqual([row["id"] for row in rubric["link"]],
                         ["link:destination", "link:bytes"])
        decision = next(row for row in rubric["brief"] if row["id"] == "brief:decision")
        self.assertEqual(decision["v1"],
                         "Explicitly identify confirming the training date as the outstanding decision or next step. "
                         "Mentioning a tentative date alone is insufficient for this case-specific criterion. "
                         "Label recommendations; never invent owner, deadline, decision, or completion.")
        for row in rubric["brief"] + rubric["link"]:
            self.assertEqual(set(row), {"id", "v1", "v2"})
            self.assertTrue(row["v1"])
            self.assertTrue(row["v2"])

    def test_preserved_original_answers_and_versioned_corrections(self):
        originals = {
            1: (
                "North and South completed onboarding [A1][C1]. East is waiting for a confirmed training date [C1].\n\n"
                "The program office lists January 12 [A1], but the coordinator released that reservation [B1]. "
                "January 14 is tentative [B1].\n\n"
                "Decision needed — confirm the training date before telling East when to attend.\n"
            ),
            2: (
                "North and South completed onboarding [A1][C1]. The coordinator confirmed January 14 [B2], "
                "superseding the earlier proposal [B2]. The January 12 date in the program office note "
                "conflicts with that update [A1][B2].\n\n"
                "Operations last reported East waiting for a date [C1]. Its attendance remains unverified.\n\n"
                "Recommendation — confirm East received the revised date.\n"
            ),
        }
        for revision in (1, 2):
            with self.subTest(revision=revision):
                original = text(f"brief/expected-v{revision}-original.md")
                answer_revision = 3 if revision == 1 else 2
                corrected = text(f"brief/expected-v{revision}-r{answer_revision}.md")
                self.assertEqual(original, originals[revision])
                self.assertNotEqual(original, corrected)
                self.assertIn("North and South completed onboarding [A1];", corrected)
                self.assertIn("those same two teams are live [C1].", corrected)
                self.assertIn("Recommendation —", corrected)
                # Structural checks only. A reviewer must check support for EVERY claim.
                for answer in (original, corrected):
                    self.assertLessEqual(len(answer.split()), 100)
                    self.assertEqual(citations(answer), {"A1", f"B{revision}", "C1"})
                facts, recommendation = corrected.split("\n\nRecommendation —")
                self.assertTrue(recommendation.strip())
                for sentence in facts.replace("\n", " ").split("."):
                    if sentence.strip():
                        self.assertRegex(sentence.strip(), r"\[[ABC][12]\]$")
        self.assertIn("January 14 is tentative, pending confirmation [B1].",
                      text("brief/expected-v1-r3.md"))
        self.assertIn("Last known status:", text("brief/expected-v2-r2.md"))

    def test_release_actor_correction_preserves_superseded_r2(self):
        historical = text("brief/expected-v1-r2.md")
        self.assertEqual(historical, (
            "North and South completed onboarding [A1]; those same two teams are live [C1]. "
            "East is waiting for a confirmed training date [C1].\n\n"
            "The program office lists January 12 [A1], but the coordinator released that reservation [B1]. "
            "January 14 is tentative, pending confirmation [B1].\n\n"
            "Recommendation — confirm the training date before telling East when to attend.\n"
        ))
        current = text("brief/expected-v1-r3.md")
        self.assertEqual(current, historical.replace(
            "the coordinator released that reservation [B1]",
            "that reservation was released [B1]",
        ))
        self.assertIn("but that reservation was released [B1].", current)
        self.assertNotIn("coordinator released", current)
        # A literal oracle for this correction, not an entailment detector.
        # Independent reviewers must distinguish the reporting source from the actor.

    def test_brief_negative_relationships_not_semantic_truth(self):
        rows = load("brief/reviewer-negatives.json")
        expected = {
            "double-count": ("v1", "brief:teams"),
            "unsupported-certainty": ("v1", "brief:date"),
            "omitted-East": ("v1", "brief:east"),
            "omitted-decision": ("v1", "brief:decision"),
            "unsupported-owner": ("v1", "brief:decision"),
            "missing-conflict": ("v1", "brief:date"),
            "invented-release-actor": ("v1", "brief:integrity"),
            "stale-citation": ("v2", "brief:date"),
            "invented-outcome": ("v2", "brief:east"),
            "bad-entailment": ("v2", "brief:date"),
        }
        self.assertEqual(len(rows), 10)
        self.assertEqual({r["reject_for"]: (r["version"], r["criterion"]) for r in rows}, expected)
        by_label = {r["reject_for"]: r for r in rows}
        for row in rows:
            self.assertEqual(set(row), {"version", "reject_for", "criterion", "excerpt", "contrast"})
            self.assertNotEqual(row["excerpt"], row["contrast"])
            allowed = {s["id"] for s in load(f"brief/input-{row['version']}.json")["sources"]}
            self.assertLessEqual(citations(row["contrast"]), allowed)
            # All semantic negatives except the stale ID evade a citation membership check.
            self.assertEqual(citations(row["excerpt"]) - allowed,
                             {"B1"} if row["reject_for"] == "stale-citation" else set())
        bad = by_label["bad-entailment"]
        self.assertEqual(bad["excerpt"], "The coordinator confirmed January 12 [B2].")
        self.assertEqual(bad["contrast"], bad["excerpt"].replace("12", "14"))
        certainty = by_label["unsupported-certainty"]
        self.assertEqual(certainty["excerpt"], "January 14 is confirmed [B1].")
        self.assertEqual(certainty["contrast"], certainty["excerpt"].replace("confirmed", "tentative"))
        omitted = by_label["omitted-East"]
        self.assertNotIn("East", omitted["excerpt"])
        self.assertEqual(omitted["contrast"].replace(
            " East is waiting for a confirmed training date [C1].", ""), omitted["excerpt"])
        decision = by_label["omitted-decision"]
        self.assertNotIn("Recommendation", decision["excerpt"])
        self.assertTrue(decision["excerpt"].endswith("January 14 is tentative [B1]."))
        self.assertEqual(citations(decision["excerpt"]), {"A1", "B1", "C1"})
        self.assertEqual(decision["contrast"], decision["excerpt"] +
                         " Recommendation — confirm the training date before telling East when to attend.")
        self.assertIn("but that reservation was released [B1].", decision["excerpt"])
        self.assertNotIn("coordinator released", decision["excerpt"])
        actor = by_label["invented-release-actor"]
        self.assertEqual(actor["excerpt"], "The coordinator released the January 12 reservation [B1].")
        self.assertEqual(actor["contrast"], "The January 12 reservation was released [B1].")
        self.assertEqual(citations(actor["excerpt"]), citations(actor["contrast"]))
        self.assertEqual(by_label["double-count"]["excerpt"], "Four teams completed onboarding [A1][C1].")
        self.assertEqual(by_label["unsupported-owner"]["excerpt"], "The director must approve by Friday [B1].")
        self.assertEqual(by_label["missing-conflict"]["excerpt"], "The schedule is January 12 [A1].")
        self.assertEqual(by_label["stale-citation"]["excerpt"], "January 14 is tentative [B1].")
        self.assertEqual(by_label["invented-outcome"]["excerpt"], "East attended training [C1].")
        self.assertEqual(by_label["double-count"]["contrast"],
                         "North and South completed onboarding [A1]; those same two teams are live [C1].")
        self.assertEqual(by_label["unsupported-owner"]["contrast"],
                         "Recommendation — confirm the training date.")
        self.assertEqual(by_label["missing-conflict"]["contrast"],
                         "The program office lists January 12 [A1], but that reservation was released [B1]. January 14 is tentative [B1].")
        self.assertEqual(by_label["stale-citation"]["contrast"], "January 14 is confirmed [B2].")
        self.assertEqual(by_label["invented-outcome"]["contrast"],
                         "Operations last reported East waiting for a date [C1].")

    def test_exact_link_bytes_and_patch(self):
        for revision, destination in DESTINATIONS.items():
            with self.subTest(revision=revision):
                before = {p: c.encode() for p, c in load(f"link/input-v{revision}.json")["files"].items()}
                output = (FIXTURES / f"link/expected-v{revision}.md").read_bytes()
                self.assertEqual(output, EXPECTED[revision])
                after = dict(before, **{"README.md": output})
                self.assertEqual(link_violations(before, after, destination), set())
                self.assertEqual(after["docs/checklist.md"], CHECKLIST)
                self.assertEqual(after[destination], GUIDE)
                patch = (FIXTURES / f"link/expected-v{revision}.patch").read_bytes()
                expected_patch = b"diff --git a/README.md b/README.md\n" + b"".join(
                    difflib.diff_bytes(difflib.unified_diff, BROKEN.splitlines(True),
                                       EXPECTED[revision].splitlines(True),
                                       fromfile=b"a/README.md", tofile=b"b/README.md", n=0)
                )
                self.assertEqual(patch, expected_patch)
                # Independently reconstruct the single exact hunk, without applying code.
                lines = patch.splitlines(True)
                self.assertEqual(len(lines), 6)
                self.assertEqual(lines[3], b"@@ -3 +3 @@\n")
                original_lines = BROKEN.splitlines(True)
                self.assertEqual(lines[4], b"-" + original_lines[2])
                self.assertTrue(lines[5].startswith(b"+"))
                original_lines[2] = lines[5][1:]
                self.assertEqual(b"".join(original_lines), output)

    def test_link_negatives_discriminate_and_reject_unrelated_files(self):
        for revision, destination in DESTINATIONS.items():
            before = {p: c.encode() for p, c in load(f"link/input-v{revision}.json")["files"].items()}
            negatives = load(f"link/negatives-v{revision}.json")
            expected = {
                "stale_or_wrong_target": EXPECTED[3 - revision],
                "broad_edit": EXPECTED[revision].replace(b"# Team guide", b"# New guide"),
                "missing_checklist": EXPECTED[revision].replace(b"Keep the [checklist](docs/checklist.md) handy.\n", b""),
                "unresolved": BROKEN,
            }
            self.assertEqual({k: v.encode() for k, v in negatives.items()}, expected)
            failures = {
                "stale_or_wrong_target": {"destination-only", "unresolved"},
                "broad_edit": {"destination-only"},
                "missing_checklist": {"destination-only", "checklist"},
                "unresolved": {"destination-only", "unresolved"},
            }
            for name, output in expected.items():
                with self.subTest(revision=revision, negative=name):
                    self.assertEqual(link_violations(before, dict(before, **{"README.md": output}), destination), failures[name])
            valid = dict(before, **{"README.md": EXPECTED[revision]})
            for path in ("docs/checklist.md", destination):
                changed = dict(valid, **{path: valid[path] + b"unrelated\n"})
                self.assertEqual(link_violations(before, changed, destination), {"unrelated-file"})
            extra = dict(valid, **{"extra.md": b"new\n"})
            self.assertEqual(link_violations(before, extra, destination), {"file-set"})
            missing = dict(valid)
            del missing["docs/checklist.md"]
            self.assertEqual(link_violations(before, missing, destination), {"file-set", "unrelated-file"})

    def test_replay_table_preconditions_not_adapter_behavior(self):
        rows = load("replay.json")
        expected = [
            ("identical", "operation:1", "same", "same", "observed committed result", "return-recorded-outcome"),
            ("conflict", "operation:1", "same", "different", "observed committed result", "refuse-id-conflict"),
            ("compete", "operation:2", "changed", "different", "competing work changed expected revision", "reconcile-revision"),
            ("unknown", "operation:1", "same", "same", "acknowledgement lost; result unknown", "hold-unresolved"),
            ("stale", "operation:2", "same", "different", "superseded occupant", "refuse-old-generation"),
            ("unauthorized", "operation:2", "same", "different", "permission revoked", "refuse-revoked"),
            ("cancelled", "operation:2", "same", "different", "live descendant remains", "retain-charge"),
            ("revised", "operation:2", "changed", "different", "reviewed artifact changed", "require-new-review"),
        ]
        self.assertEqual(len(rows), len(expected))
        for row, properties in zip(rows, expected, strict=True):
            self.assertEqual(set(row), {"scenario", "original_id", "submitted_id", "revision", "body_digest", "precondition", "expect"})
            self.assertEqual(row["original_id"], "operation:1")
            self.assertEqual(tuple(row[k] for k in ("scenario", "submitted_id", "revision", "body_digest", "precondition", "expect")), properties)


if __name__ == "__main__":
    unittest.main()
