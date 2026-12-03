import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts import validate_skill


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        temporary_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_dir.cleanup)
        self.root = Path(temporary_dir.name).resolve()
        self.skill = self.root / "skill"
        self.report = self.root / "reports"

    def write(self, relative_path, content):
        path = self.root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def test_evidence_allows_backticked_ids_and_ignores_fenced_examples(self):
        self.write(
            "reports/evidence-index.md",
            "| ID | Claim |\n|---|---|\n| `E-001` | A finding |\n",
        )
        self.write("reports/topic.md", "Use `E-001`.\n\n```text\nExample E-999\n```\n")

        result = validate_skill.Result()
        validate_skill.check_evidence(self.report, self.skill, result)

        self.assertFalse(result.failed, result.items)

    def test_evidence_rejects_duplicate_rows_and_prose_only_ids(self):
        self.write(
            "reports/evidence-index.md",
            "See E-002.\n\n| ID | Claim |\n|---|---|\n"
            "| E-001 | First finding |\n| `E-001` | Duplicate finding |\n"
            "| Missing ID | Another mention of E-004 |\n\n"
            "~~~markdown\n| ID | Claim |\n|---|---|\n| E-003 | Example |\n~~~\n",
        )
        self.write("reports/flow/startup.md", "First paragraph.\nSee E-001, E-002, E-003 and E-004.\n")

        result = validate_skill.Result()
        validate_skill.check_evidence(self.report, self.skill, result)
        failures = "\n".join(message for status, message in result.items if status == validate_skill.FAIL)

        self.assertIn("duplicate evidence IDs", failures)
        self.assertIn("E-001 (lines 5 and 6)", failures)
        self.assertIn("flow/startup.md:2 (E-002)", failures)
        self.assertIn("flow/startup.md:2 (E-003)", failures)
        self.assertIn("flow/startup.md:2 (E-004)", failures)

    def test_missing_report_is_an_error_when_explicitly_requested(self):
        required = validate_skill.Result()
        validate_skill.check_evidence(self.report, self.skill, required, required=True)
        self.assertTrue(required.failed)

        implicit = validate_skill.Result()
        validate_skill.check_evidence(self.report, self.skill, implicit)
        self.assertFalse(implicit.failed)
        self.assertEqual(implicit.items[0][0], validate_skill.SKIP)

    def test_evidence_ignores_rows_from_unrelated_tables(self):
        self.write(
            "reports/evidence-index.md",
            "证据 ID | Finding\n---|---\nE-001 | A finding\n\n"
            "| `eViDeNcE  ID` | Finding |\n|---|---|\n| E-002 | Another finding |\n\n"
            "| Example | Notes |\n|---|---|\n| E-003 | An unrelated row |\n",
        )
        self.write("reports/topic.md", "See E-001, E-002 and E-003.\n")

        result = validate_skill.Result()
        validate_skill.check_evidence(self.report, self.skill, result)
        failures = [message for status, message in result.items if status == validate_skill.FAIL]

        self.assertEqual(failures, ["dangling evidence ID references: topic.md:1 (E-003)"])

    def test_evidence_checks_real_paths_and_optional_line_ranges(self):
        self.write("snapshot/空间 with spaces/start.py", "one\ntwo\nlast")
        self.write(
            "reports/evidence-index.md",
            "| ID | Claim | 证据锚点 |\n|---|---|---|\n"
            "| E-001 | Escaped \\| separator | `空间 with spaces/start.py#L2-L3` |\n"
            "| E-002 | File anchor | `空间 with spaces/start.py` |\n",
        )
        self.write("reports/flow.md", "Follow E-001 and E-002.\n")
        result = validate_skill.Result()
        validate_skill.check_evidence(
            self.report, self.skill, result, source_root=self.root / "snapshot",
        )
        self.assertFalse(result.failed, result.items)
        self.assertIn((validate_skill.PASS, "verified 2 source evidence anchor(s)"), result.items)

    def test_evidence_rejects_unresolvable_source_anchors(self):
        self.write("snapshot/start.py", "one\ntwo\n")
        self.write("outside.txt", "outside\n")
        cases = {
            "missing.py#L1": "source file does not exist",
            "start.py#L3": "line range exceeds",
            "start.py#L2-L1": "line range ends before",
            "start.py#L0": "expected #Lx",
            "../outside.txt": "expected a repository-relative file path",
            "D:/outside.txt": "expected a repository-relative file path",
            ".env.local#L1": "sensitive-looking source path",
            "": "expected a repository-relative file path",
        }
        for anchor, message in cases.items():
            with self.subTest(anchor=anchor):
                self.write(
                    "reports/evidence-index.md",
                    f"| ID | Evidence anchor |\n|---|---|\n| E-001 | `{anchor}` |\n",
                )
                result = validate_skill.Result()
                validate_skill.check_evidence(
                    self.report, self.skill, result, source_root=self.root / "snapshot",
                )
                failures = [text for status, text in result.items if status == validate_skill.FAIL]
                self.assertEqual(len(failures), 1, result.items)
                self.assertIn(f"evidence-index.md:3 (E-001): {message}", failures[0])

    def test_evidence_rejects_links_to_files_outside_source_root(self):
        self.write("outside.txt", "outside\n")
        source = self.root / "snapshot"
        source.mkdir()
        try:
            (source / "link.txt").symlink_to(self.root / "outside.txt")
        except OSError as error:
            self.skipTest(f"filesystem does not allow creating symlinks: {error}")

        self.assertEqual(
            validate_skill.check_anchor("link.txt#L1", source),
            "path cannot be resolved inside the source checkout",
        )

    def test_version_only_comes_from_metadata_in_frontmatter(self):
        contents = "---\nname: test\nunrelated:\n  version: 1.1.1\n---\n  version: 1.2.3\n"
        self.assertNotIn("metadata.version", validate_skill.parse_frontmatter(contents))

    def test_description_block_marker_is_not_a_valid_inline_description(self):
        contents = "---\nname: test\ndescription: >-\n  Real description.\n---\n"
        with self.assertRaisesRegex(ValueError, "description must be an inline scalar"):
            validate_skill.parse_frontmatter(contents)

    def test_reference_links_resolve_from_the_referencing_document(self):
        self.write("outside.md", "Outside Skill")
        self.write(
            "skill/SKILL.md",
            '[reference](references/my%20reference.md "A title")\n'
            "```markdown\n[example](nonexistent.md)\n```\n",
        )
        self.write("skill/references/my reference.md", "[escape](../../outside.md)\n")

        result = validate_skill.Result()
        validate_skill.check_links(self.skill, result)

        self.assertEqual([status for status, _ in result.items], [validate_skill.PASS, validate_skill.FAIL])
        self.assertIn("references/my reference.md:1", result.items[1][1])

    @unittest.skipUnless(shutil.which("git"), "Git is required by this fixture")
    def test_tracked_sensitive_names_support_unicode_spaces_and_subdirectories(self):
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        self.write("空间 with spaces/.env.production", "fixture")
        self.write("空间 with spaces/.env.example", "fixture")
        self.write("untracked/secrets.txt", "fixture")
        subprocess.run(["git", "add", "-f", "--", "空间 with spaces"], cwd=self.root, check=True)

        result = validate_skill.Result()
        validate_skill.check_secrets(self.root, result)

        self.assertEqual(result.items, [
            (validate_skill.FAIL, "sensitive-looking files present: 空间 with spaces/.env.production"),
        ])


if __name__ == "__main__":
    unittest.main()
