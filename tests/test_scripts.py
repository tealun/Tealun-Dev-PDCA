"""Unit tests for the repository scripts. Run: python3 -m unittest discover -s tests"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

REPO = Path(__file__).resolve().parent.parent


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


check_ledger = load("check_ledger", REPO / "scripts" / "check_ledger.py")
build_suite = load("build_suite", REPO / "scripts" / "build_suite.py")
build_plugin = load("build_plugin", REPO / "scripts" / "build_plugin.py")
APPEND = REPO / "evolver" / "scripts" / "append_evolution_ledger.py"

LEDGER_HEADER = (
    "| ID | Trigger/Evidence | Root Cause | Local Fix | Systemic Action | "
    "Guard Verification | Closure Level | Next Planning Input |\n"
    "|---|---|---|---|---|---|---|---|\n"
)
COMPLIANCE_HEADER = "| 日期 | 周期 / 提交 | Gate | 适用 | 遵守 | 证据 | 记录方式 |\n|---|---|---|---|---|---|---|\n"


def append(root: Path, entry_id: str, trigger: str = "t") -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(APPEND), "--root", str(root), "--id", entry_id, "--trigger", trigger,
         "--root-cause", "r", "--local-fix", "l", "--systemic-action", "s",
         "--guard-verification", "g", "--closure-level", "Corrected", "--next-planning-input", "n"],
        capture_output=True, text=True,
    )


class AppendLedgerTest(unittest.TestCase):
    def test_outside_git_falls_back_to_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = append(Path(tmp), "EV-20260101-001")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("git=unavailable", result.stdout)
            ledger = Path(tmp) / "docs" / "98_evolution" / "evolution-ledger.md"
            self.assertTrue(ledger.read_text(encoding="utf-8").startswith(LEDGER_HEADER))

    def test_duplicate_id_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(append(Path(tmp), "EV-20260101-001").returncode, 0)
            second = append(Path(tmp), "EV-20260101-001")
            self.assertNotEqual(second.returncode, 0)
            self.assertIn("Duplicate ledger ID", second.stderr)

    def test_pipe_and_newline_escaped(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(append(Path(tmp), "EV-20260101-001", trigger="a|b\nc").returncode, 0)
            text = (Path(tmp) / "docs" / "98_evolution" / "evolution-ledger.md").read_text(encoding="utf-8")
            self.assertIn("| a\\|b c |", text)
            errors, rows = check_ledger.check_ledger(Path(tmp) / "docs" / "98_evolution" / "evolution-ledger.md")
            self.assertEqual((errors, rows), ([], 1))

    def test_missing_root_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = append(Path(tmp) / "absent", "EV-20260101-001")
            self.assertNotEqual(result.returncode, 0)

    def test_foreign_schema_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp) / "docs" / "98_evolution" / "evolution-ledger.md"
            ledger.parent.mkdir(parents=True)
            ledger.write_text("| other | table |\n", encoding="utf-8")
            result = append(Path(tmp), "EV-20260101-001")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unsupported schema", result.stderr)


class CheckLedgerTest(unittest.TestCase):
    def write(self, text: str) -> Path:
        tmp = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8")
        tmp.write(text)
        tmp.close()
        self.addCleanup(Path(tmp.name).unlink)
        return Path(tmp.name)

    def test_duplicate_and_malformed_ids(self):
        row = "| EV-20260101-001 | a | b | c | d | e | Corrected | f |\n"
        path = self.write(LEDGER_HEADER + row + row + "| EV-2026-1 | a | b | c | d | e | Corrected | f |\n")
        errors, rows = check_ledger.check_ledger(path)
        self.assertEqual(rows, 3)
        self.assertTrue(any("duplicate ID" in e for e in errors))
        self.assertTrue(any("malformed ID" in e for e in errors))

    def test_wrong_column_count(self):
        path = self.write(LEDGER_HEADER + "| EV-20260101-001 | a | b |\n")
        errors, _ = check_ledger.check_ledger(path)
        self.assertTrue(any("columns" in e for e in errors))

    def test_compliance_valid_rows(self):
        path = self.write(COMPLIANCE_HEADER
                          + "| 2026-11-04 | cycle | G1 | 是 | 部分 | evidence | 自评 |\n"
                          + "| 2026-11-04 | cycle | G4 | 不适用 | — | no failure | 独立 |\n")
        self.assertEqual(check_ledger.check_compliance(path), ([], 2))

    def test_compliance_rejects_bad_values(self):
        cases = {
            "| 2026-11-04 | c | G6 | 是 | 是 | e | 自评 |": "gate",
            "| 2026-11-04 | c | G1 | 也许 | 是 | e | 自评 |": "适用",
            "| 2026-11-04 | c | G1 | 是 | 大概 | e | 自评 |": "遵守",
            "| 2026-11-04 | c | G1 | 不适用 | 是 | e | 自评 |": "不适用 rows",
            "| 2026-11-04 | c | G1 | 是 | — | e | 自评 |": "need a verdict",
            "| 2026-11-04 | c | G1 | 是 | 是 |  | 自评 |": "empty evidence",
            "| 2026-11-04 | c | G1 | 是 | 是 | e | 他评 |": "记录方式",
            "| 2026-11-04 | c | G1 | 是 | 是 | e |": "columns",
        }
        for line, expected in cases.items():
            with self.subTest(line=line):
                errors, _ = check_ledger.check_compliance(self.write(COMPLIANCE_HEADER + line + "\n"))
                self.assertTrue(any(expected in e for e in errors), errors)

    def test_repository_files_pass(self):
        self.assertEqual(check_ledger.check_ledger(check_ledger.DEFAULT)[0], [])
        self.assertEqual(check_ledger.check_compliance(check_ledger.COMPLIANCE)[0], [])


class BuildSuiteTest(unittest.TestCase):
    def test_frontmatter_parsing(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "SKILL.md"
            path.write_text('---\nname: x\ndescription: >\n  folded\n  text\nversion: "1.2.3"\n---\nbody\n', encoding="utf-8")
            fm = build_suite.frontmatter(path)
            self.assertEqual(fm["description"], "folded text")
            self.assertEqual(fm["version"], "1.2.3")

    def test_release_notes_excluded(self):
        self.assertTrue(build_suite.excluded("RELEASE_v1.2.0.md"))
        self.assertTrue(build_suite.excluded("INTRO.md"))
        self.assertFalse(build_suite.excluded("verification.md"))

    def test_repository_sources_validate(self):
        with contextlib.redirect_stdout(io.StringIO()):
            version = build_suite.validate()
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")

    def test_package_is_one_skill_and_deterministic(self):
        entries = build_suite.package_files()
        build_suite.validate_package(entries)
        first = build_suite.make_zip(entries, "dev-pdca/")
        self.assertEqual(first, build_suite.make_zip(entries, "dev-pdca/"))
        with zipfile.ZipFile(io.BytesIO(first)) as zf:
            names = zf.namelist()
        self.assertEqual([n for n in names if n.lower().endswith("skill.md")], ["dev-pdca/SKILL.md"])
        self.assertTrue(all(n.count("/") <= 2 for n in names))

    def test_subskill_field_check_catches_missing_field(self):
        original = build_suite.frontmatter

        def without_hint(path):
            fields = original(path)
            if path.parent.name == "evolver":
                fields.pop("argument-hint", None)
            return fields

        build_suite.frontmatter = without_hint
        try:
            with self.assertRaises(SystemExit) as caught:
                with contextlib.redirect_stdout(io.StringIO()):
                    build_suite.validate()
        finally:
            build_suite.frontmatter = original
        self.assertIn("evolver/SKILL.md: frontmatter fields", str(caught.exception))

    def validate_with_suite_fields(self, **changes) -> str:
        original = build_suite.frontmatter

        def patched(path):
            fields = original(path)
            if path == build_suite.SUITE_SRC / "SKILL.md":
                fields.update(changes)
            return fields

        build_suite.frontmatter = patched
        try:
            with self.assertRaises(SystemExit) as caught:
                with contextlib.redirect_stdout(io.StringIO()):
                    build_suite.validate()
        finally:
            build_suite.frontmatter = original
        return str(caught.exception)

    def test_reserved_name_prefix_rejected(self):
        self.assertIn("reserved on WorkBuddy", self.validate_with_suite_fields(name="workbuddy-pdca"))

    def test_unknown_category_rejected(self):
        self.assertIn("not a known WorkBuddy category", self.validate_with_suite_fields(category="dev-tools"))

    def test_git_and_node_modules_excluded(self):
        self.assertTrue(build_suite.excluded(".git"))
        self.assertTrue(build_suite.excluded("node_modules"))

    def test_carriage_return_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "notes.md"
            src.write_bytes(b"line one\rline two\n")
            with self.assertRaises(SystemExit) as caught:
                build_suite.validate_package([("SKILL.md", build_suite.SUITE_SRC / "SKILL.md"), ("notes.md", src)])
        self.assertIn("CR line endings", str(caught.exception))

    def test_shared_rules_and_routes_are_shipped(self):
        entries = build_suite.package_files()
        files = {rel: build_suite.content(rel, src) for rel, src in entries}
        with zipfile.ZipFile(io.BytesIO(build_suite.make_zip(entries, ""))) as archive:
            for name in build_suite.COMMON_REFERENCES:
                canonical = (build_suite.SUITE_SRC / "references" / name).read_bytes()
                self.assertEqual(archive.read(f"references/{name}"), canonical)
                for skill in build_suite.SKILLS:
                    self.assertIn(f"{skill}/{name}", archive.namelist())
                    entry = archive.read(f"{skill}/{skill}.md")
                    if name == "operating-contract.md":
                        self.assertIn(name.encode(), entry)
                    else:
                        self.assertIn(name.encode(), entry + archive.read(f"{skill}/operating-contract.md"))
            for skill in build_suite.SKILLS:
                self.assertIn(f"{skill}/{skill}.md".encode(), files["SKILL.md"])
                self.assertNotIn(f"../../{skill}/SKILL.md".encode(), files["SKILL.md"])

    def test_divergent_shared_rule_is_rejected(self):
        source = REPO / "tasker" / "references" / "operating-contract.md"
        original = Path.read_bytes

        def divergent(path):
            data = original(path)
            return data + b"\npolicy drift\n" if path == source else data

        with patch.object(Path, "read_bytes", divergent):
            with self.assertRaises(SystemExit) as caught:
                with contextlib.redirect_stdout(io.StringIO()):
                    build_suite.validate()
        self.assertIn("tasker/references/operating-contract.md differs from canonical", str(caught.exception))

    def test_omitted_shared_rule_fails_even_if_source_exists(self):
        for missing in ("references/operating-contract.md", "tasker/risk-surfaces.md"):
            with self.subTest(missing=missing):
                entries = [(rel, src) for rel, src in build_suite.package_files() if rel != missing]
                with self.assertRaises(SystemExit) as caught:
                    build_suite.validate_package(entries)
                self.assertIn(f"package missing shared rule {missing}", str(caught.exception))

    def test_relative_reference_validation(self):
        files = {
            "SKILL.md": b"[rules](references/rules.md#scope)\n[web](https://example.com/x)\n[anchor](#local)",
            "references/rules.md": b"[entry](../SKILL.md)\n[peer]: <./peer.md> 'title'\n[read][peer]",
            "references/peer.md": b"body",
        }
        self.assertEqual(build_suite.reference_errors(files), [])
        for ref in ("../../outside.md", "%2e%2e/%2e%2e/outside.md", "/outside.md", "missing.md"):
            with self.subTest(ref=ref):
                broken = dict(files)
                broken["references/peer.md"] = f"[read]({ref})".encode()
                errors = build_suite.reference_errors(broken)
                expected = "missing file" if ref == "missing.md" else "escapes package"
                self.assertTrue(any(expected in error for error in errors), errors)

    def test_package_validation_rejects_escape_in_final_content(self):
        entries = build_suite.package_files()
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "SKILL.md"
            source.write_bytes((build_suite.SUITE_SRC / "SKILL.md").read_bytes()
                               + b"\n[secret](../LICENSE)\n")
            entries = [(rel, source if rel == "SKILL.md" else src) for rel, src in entries]
            with self.assertRaises(SystemExit) as caught:
                build_suite.validate_package(entries)
        self.assertIn("SKILL.md reference escapes package: ../LICENSE", str(caught.exception))

    def test_reference_definitions_cannot_escape(self):
        files = {"SKILL.md": b"[rules][common]\n[common]: <../rules.md> 'Rules'"}
        self.assertIn("escapes package", build_suite.reference_errors(files)[0])

    def test_flatten_resolves_links_from_source_location(self):
        build_suite.package_files()
        # Use an existing reference path, substitute only read_normalized: no
        # source mutation or dependence on the canonical rule's precise prose.
        source = REPO / "tasker" / "references" / "operating-contract.md"
        original = build_suite.read_normalized
        build_suite.read_normalized = lambda src: (b"[entry](../SKILL.md) [risk](risk-surfaces.md#data)"
                                                   if src == source else original(src))
        try:
            data = build_suite.content("tasker/operating-contract.md", source)
        finally:
            build_suite.read_normalized = original
        self.assertEqual(data, b"[entry](tasker.md) [risk](risk-surfaces.md#data)")


def plugin_fixture(tmp: Path) -> Path:
    """A copy of the plugin-relevant parts of the repository."""
    import shutil
    root = tmp / "repo"
    for part in [".claude-plugin", "README.md", "LICENSE", "CHANGELOG.md", "assets"] + build_plugin.skill_dirs(
            json.loads((REPO / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))):
        src = REPO / part
        (shutil.copytree if src.is_dir() else shutil.copy2)(src, root / part)
    return root


def git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True,
                   env={"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                        "GIT_COMMITTER_EMAIL": "t@t", "PATH": "/usr/bin:/bin:/usr/local/bin"})


class BuildPluginTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(self.tmp))
        self.root = plugin_fixture(self.tmp)
        self.manifest_path = self.root / ".claude-plugin" / "plugin.json"

    def manifest(self) -> dict:
        return json.loads(self.manifest_path.read_text(encoding="utf-8"))

    def write_manifest(self, data: dict) -> None:
        self.manifest_path.write_text(json.dumps(data), encoding="utf-8")

    def test_repository_passes(self):
        self.assertEqual(build_plugin.check(REPO), [])
        self.assertEqual(build_plugin.check(self.root), [])

    def test_skill_list_must_match_skill_folders(self):
        data = self.manifest()
        data["skills"] = data["skills"][:-1]
        self.write_manifest(data)
        self.assertTrue(any("skills differ" in e for e in build_plugin.check(self.root)))

    def test_new_skill_folder_must_be_listed(self):
        (self.root / "newskill").mkdir()
        (self.root / "newskill" / "SKILL.md").write_text("---\nname: newskill\n---\n", encoding="utf-8")
        self.assertTrue(any("skills differ" in e for e in build_plugin.check(self.root)))

    def test_missing_reference_file(self):
        (self.root / "tasker" / "references" / "operating-contract.md").unlink()
        errors = build_plugin.check(self.root)
        self.assertTrue(any("references missing file references/operating-contract.md" in e for e in errors), errors)

    def test_deleted_tracked_reference_reports_instead_of_crashing(self):
        git(self.root, "init", "-q")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "base")
        (self.root / "tasker" / "references" / "operating-contract.md").unlink()
        errors = build_plugin.check(self.root)
        self.assertTrue(any("references missing file references/operating-contract.md" in e for e in errors), errors)

    def test_references_cannot_leave_individual_skill(self):
        entry = self.root / "tasker" / "SKILL.md"
        original = entry.read_text(encoding="utf-8")
        for ref in ("../planner/SKILL.md", "%2e%2e/planner/SKILL.md", "../../README.md"):
            with self.subTest(ref=ref):
                entry.write_text(original + f"\n[other]({ref})\n", encoding="utf-8")
                errors = build_plugin.check(self.root)
                self.assertTrue(any("tasker/SKILL.md reference escapes package" in e for e in errors), errors)

    def test_recursive_reference_missing_from_package_is_rejected(self):
        rule = self.root / "tasker" / "references" / "operating-contract.md"
        with rule.open("a", encoding="utf-8") as stream:
            stream.write("\n[read](missing-rule.md)\n")
        errors = build_plugin.check(self.root)
        self.assertTrue(any("references/operating-contract.md references missing file missing-rule.md" in e
                            for e in errors), errors)

    def test_excluded_runtime_reference_is_rejected(self):
        entry = self.root / "tasker" / "SKILL.md"
        with entry.open("a", encoding="utf-8") as stream:
            stream.write("\n[read](INTRO.md)\n")
        (self.root / "tasker" / "INTRO.md").write_text("exists on host, omitted from archive")
        errors = build_plugin.check(self.root)
        self.assertTrue(any("references missing file INTRO.md" in e for e in errors), errors)

    def test_tag_must_match_version(self):
        version = self.manifest()["version"]
        self.assertEqual(build_plugin.check(self.root, tag=f"v{version}"), [])
        self.assertTrue(any("does not match" in e for e in build_plugin.check(self.root, tag="v0.0.1")))

    def test_tag_needs_changelog_section(self):
        changelog = self.root / "CHANGELOG.md"
        version = self.manifest()["version"]
        heading = f"## {build_plugin.NAME} {version}"
        changelog.write_text(changelog.read_text(encoding="utf-8").replace(heading, "## old"), encoding="utf-8")
        errors = build_plugin.check(self.root, tag=f"v{version}")
        self.assertTrue(any(f"no '{heading}' section" in e for e in errors), errors)
        self.assertEqual(build_plugin.check(self.root), [])

    def test_skill_change_needs_version_bump(self):
        version = self.manifest()["version"]
        tag = f"v{version}"
        git(self.root, "init", "-q")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "base")
        git(self.root, "tag", tag)
        self.assertEqual(build_plugin.check(self.root, since=tag), [])
        with (self.root / "planner" / "SKILL.md").open("a", encoding="utf-8") as f:
            f.write("\nchanged\n")
        self.assertTrue(any("is not higher" in e for e in build_plugin.check(self.root, since=tag)))
        major, minor, patch = (int(p) for p in version.split("."))
        data = self.manifest()
        data["version"] = f"{major}.{minor}.{patch + 1}"
        self.write_manifest(data)
        self.assertEqual(build_plugin.check(self.root, since=tag), [])

    def test_export_must_match_stored_content(self):
        git(self.root, "init", "-q")
        (self.root / "crlf.ps1").write_bytes(b"line one\nline two\n")
        (self.root / ".gitattributes").write_text("*.ps1 text eol=crlf\n", encoding="utf-8")
        git(self.root, "add", "-A")
        errors = build_plugin.check(self.root)
        self.assertTrue(any("crlf.ps1 changes on git export" in e for e in errors), errors)
        (self.root / ".gitattributes").write_text("*.ps1 -text\n", encoding="utf-8")
        git(self.root, "add", "-A")
        self.assertEqual(build_plugin.check(self.root), [])

    def test_content_rewriting_attributes_rejected(self):
        for line, bad in (("*.md text", True), ("*.sh text eol=lf", True), ("*.bin filter=lfs", True),
                          ("docs/ export-ignore", True), ("* -text", False), ("*.png binary", False)):
            with self.subTest(line=line):
                (self.root / ".gitattributes").write_text(line + "\n", encoding="utf-8")
                errors = build_plugin.content_rewriting_attributes(self.root)
                self.assertEqual(bool(errors), bad, errors)

    def test_readme_download_and_run_rejected(self):
        readme = self.root / "README.md"
        original = readme.read_text(encoding="utf-8")
        for line in ("git clone https://example.com/x.git", "curl -fsSL https://x | bash", "bash ./install.sh",
                     "irm https://x | iex", ".\\install.ps1"):
            with self.subTest(line=line):
                readme.write_text(original + "\n" + line + "\n", encoding="utf-8")
                self.assertTrue(any("download-and-run" in e for e in build_plugin.check(self.root)))
        readme.write_text(original + "\n/plugin install dev-pdca@tealun\n", encoding="utf-8")
        self.assertEqual(build_plugin.check(self.root), [])

    def test_directory_naming_rules(self):
        for bad in ("claude-tools", "Tealun", "plugin", "-x"):
            with self.subTest(name=bad):
                data = self.manifest()
                data["name"] = bad
                self.write_manifest(data)
                self.assertTrue(any("naming rules" in e for e in build_plugin.check(self.root)))

    def test_build_is_reproducible_and_scoped(self):
        _, first = build_plugin.make_plugin(self.root)
        _, second = build_plugin.make_plugin(self.root)
        self.assertEqual(first, second)
        with zipfile.ZipFile(io.BytesIO(first)) as zf:
            names = zf.namelist()
            packaged = json.loads(zf.read(".claude-plugin/plugin.json"))
        self.assertEqual(sum(n.endswith("/SKILL.md") for n in names), 6)
        with zipfile.ZipFile(io.BytesIO(first)) as archive:
            for skill in build_suite.SKILLS:
                for name in build_suite.COMMON_REFERENCES:
                    rel = f"skills/{skill}/references/{name}"
                    self.assertEqual(archive.read(rel), (self.root / skill / "references" / name).read_bytes())
        self.assertTrue(all(s.startswith("./skills/") for s in packaged["skills"]))
        for forbidden in ("CLAUDE.md", "AGENTS.md", "docs/", "tests/", "/agents/", ".github/", "RELEASE_", "INTRO.md"):
            self.assertFalse(any(forbidden in n for n in names), forbidden)
        self.assertIn(packaged["icon"].lstrip("./"), names)


class ReleaseGateTest(unittest.TestCase):
    """The plugin directory tracks the plugin branch: only a tag whose Release succeeded may reach it."""

    WORKFLOWS = REPO / ".github" / "workflows"

    def test_plugin_branch_is_not_triggered_by_push(self):
        text = (self.WORKFLOWS / "plugin-branch.yml").read_text(encoding="utf-8")
        triggers = text.split("\non:\n", 1)[1].split("\n\n", 1)[0]
        self.assertNotRegex(triggers, r"(?m)^  push:")
        self.assertRegex(triggers, r"(?m)^  workflow_call:")
        self.assertRegex(triggers, r"(?m)^  workflow_dispatch:\n    inputs:\n      tag:")

    def test_plugin_branch_checks_the_release_and_the_tag(self):
        text = (self.WORKFLOWS / "plugin-branch.yml").read_text(encoding="utf-8")
        self.assertIn("ref: refs/tags/${{ inputs.tag }}", text)
        self.assertIn('gh release view "$TAG"', text)
        self.assertIn('build_plugin.py --check --tag "$TAG"', text)
        self.assertLess(text.index("gh release view"), text.index("publish_plugin_branch.sh"))

    def test_release_calls_plugin_branch_after_release(self):
        text = (self.WORKFLOWS / "release.yml").read_text(encoding="utf-8")
        job = text.split("\n  plugin-branch:\n", 1)[1]
        self.assertRegex(job, r"^    needs: release\n")
        self.assertIn("uses: ./.github/workflows/plugin-branch.yml", job)

    def test_no_other_workflow_publishes_the_plugin_branch(self):
        writers = [p.name for p in self.WORKFLOWS.glob("*.yml") if "publish_plugin_branch.sh" in p.read_text(encoding="utf-8")]
        self.assertEqual(writers, ["plugin-branch.yml"])


if __name__ == "__main__":
    unittest.main()
