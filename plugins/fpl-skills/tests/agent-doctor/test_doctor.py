"""Isolated CLI contract tests for agent-doctor (stdlib unittest)."""

from __future__ import annotations

import importlib.util
import json
import os
import shlex
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch
from typing import Optional

SCRIPT = Path(__file__).resolve().parents[2] / "skills" / "agent-doctor" / "scripts" / "doctor.py"
SPEC = importlib.util.spec_from_file_location("agent_doctor", SCRIPT)
DOCTOR = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = DOCTOR
SPEC.loader.exec_module(DOCTOR)


def make_skill(root: Path, parent: str, name: str, text: str, extra: Optional[dict[str, bytes]] = None) -> Path:
    directory = root / parent / name
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "SKILL.md").write_text("---\nname: %s\n---\n%s\n" % (name, text), encoding="utf-8")
    for relative, content in (extra or {}).items():
        path = directory / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    return directory


class DoctorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.project = self.root / "project"
        self.project.mkdir()
        self.home = self.root / "home"
        self.home.mkdir()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def cli(self, *args: str, project: Optional[Path] = None) -> subprocess.CompletedProcess[str]:
        env = dict(os.environ)
        env["HOME"] = str(self.home)
        return subprocess.run([sys.executable, "-I", "-S", "-B", str(SCRIPT), "--project", str(project or self.project), "--json", *args],
                              env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)

    def test_healthy_inventory_deduplicates_identical_mirrors(self) -> None:
        first = make_skill(self.project, ".agents/skills", "same", "shared", {"scripts/check.py": b"data"})
        second = make_skill(self.project, ".omp/skills", "same", "shared", {"scripts/check.py": b"data"})
        self.assertNotEqual(first, second)
        result = self.cli()
        self.assertEqual(result.returncode, 0)
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], "clean")
        self.assertEqual(report["skills"][0]["status"], "mirrored")
        self.assertEqual(len(report["skills"][0]["copies"]), 2)
        self.assertEqual([issue["severity"] for issue in report["issues"]], ["info"])

    def test_omp_versioned_aliases_classify_older_cache_and_keep_review_exit(self) -> None:
        for version, text in (("1.2.0", "older"), ("1.10.0", "newer")):
            make_skill(self.home, ".omp/plugins/cache/plugins/forgeplan-marketplace___pkg___%s/skills" % version, "versioned", text)
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        item = next(entry for entry in inventory if entry["name"] == "versioned")
        self.assertEqual(item["classification"], "older-cache-version")
        self.assertEqual(item["newest_cache_version"], "1.10.0")
        self.assertEqual(len(item["copies"]), 2)
        self.assertEqual(item["status"], "on-disk-conflict")
        self.assertTrue(any(issue["code"] == "on-disk-skill-conflict" for issue in issues))

    def test_prerelease_versions_remain_content_conflicts(self) -> None:
        for version, text in (("1.0.0-rc.1", "pre"), ("1.0.0", "stable")):
            make_skill(self.home, ".omp/plugins/cache/plugins/forgeplan-marketplace___pkg___%s/skills" % version, "pre", text)
        inventory, _ = DOCTOR._inventory(self.project, self.home)
        item = next(entry for entry in inventory if entry["name"] == "pre")
        self.assertEqual(item["classification"], "content-conflict")

    def test_different_cache_packages_remain_content_conflicts(self) -> None:
        for package, version, text in (("pkg-a", "1.0.0", "one"), ("pkg-b", "2.0.0", "two")):
            make_skill(self.home, ".omp/plugins/cache/plugins/forgeplan-marketplace___%s___%s/skills" % (package, version), "cross-provider", text)
        inventory, _ = DOCTOR._inventory(self.project, self.home)
        item = next(entry for entry in inventory if entry["name"] == "cross-provider")
        self.assertEqual(item["classification"], "content-conflict")

    def test_unreadable_skill_copy_makes_inventory_incomplete_without_mirror_certification(self) -> None:
        make_skill(self.project, ".agents/skills", "unreadable",
                   "same", {"scripts/check.py": b"first"})
        make_skill(self.home, ".codex/skills", "unreadable",
                   "same", {"scripts/check.py": b"second"})
        denied = (self.project / ".agents/skills/unreadable/scripts/check.py").resolve()
        original_open = Path.open

        def fail_selected(path: Path, *args: object, **kwargs: object):
            if path == denied:
                raise PermissionError("injected read failure")
            return original_open(path, *args, **kwargs)

        output = StringIO()
        text_output = StringIO()
        with patch.dict(os.environ, {"HOME": str(self.home)}), \
                patch.object(Path, "open", fail_selected):
            with redirect_stdout(output):
                result = DOCTOR.main(["--project", str(self.project), "--json"])
            with redirect_stdout(text_output):
                text_result = DOCTOR.main(["--project", str(self.project)])
        report = json.loads(output.getvalue())
        item = next(skill for skill in report["skills"] if skill["name"] == "unreadable")
        self.assertEqual(result, 2, report)
        self.assertEqual(report["status"], "incomplete")
        self.assertEqual(item["classification"], "incomplete")
        self.assertNotEqual(item["status"], "mirrored")
        self.assertNotIn("identical-skill-mirror", {issue["code"] for issue in report["issues"]})
        self.assertIn("skill-digest-failed", {issue["code"] for issue in report["issues"]})
        self.assertEqual(text_result, 2)
        self.assertIn("; incomplete: 1", text_output.getvalue())

    def test_codex_inventory_is_included(self) -> None:
        make_skill(self.home, ".codex/skills", "codex-only", "only")
        inventory, _ = DOCTOR._inventory(self.project, self.home)
        self.assertIn("codex-only", {item["name"] for item in inventory})
    def test_client_plugin_caches_are_not_added_to_skill_inventory(self) -> None:
        make_skill(self.home, ".codex/plugins/cache/plugin-a/1.2.3/skills", "codex-cached", "only")
        make_skill(self.home, ".claude/plugins/cache/market/plugin/1.2.3/skills", "claude-cached", "only")
        inventory, _ = DOCTOR._inventory(self.project, self.home)
        self.assertNotIn("codex-cached", {item["name"] for item in inventory})
        self.assertNotIn("claude-cached", {item["name"] for item in inventory})

    def test_name_collision_reports_different_packages(self) -> None:
        make_skill(self.home, ".omp/plugins/cache/plugins/market-a___pkg___1.0.0/skills", "clash", "one")
        make_skill(self.home, ".omp/plugins/cache/plugins/market-b___pkg___1.0.0/skills", "clash", "two")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertTrue(any(issue["code"] == "name-collision" for issue in issues))
    def test_name_collision_includes_unversioned_prerelease_cache_aliases(self) -> None:
        make_skill(self.home, ".omp/plugins/cache/plugins/market-a___pkg___1.0.0-rc.1/skills", "prerelease-clash", "one")
        make_skill(self.home, ".omp/plugins/cache/plugins/market-b___pkg___1.0.0/skills", "prerelease-clash", "two")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertTrue(any(issue["code"] == "name-collision" for issue in issues))
    def test_plain_skill_paths_do_not_produce_package_collisions(self) -> None:
        make_skill(self.project, ".agents/skills", "ordinary", "one")
        make_skill(self.project, ".omp/skills", "ordinary", "two")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertFalse(any(issue["code"] == "name-collision" for issue in issues))

    def test_cross_client_version_drift_compares_highest_cache_versions(self) -> None:
        make_skill(self.home, ".omp/plugins/cache/plugins/Market___Pkg___1.0.0/skills", "omp-only", "omp")
        make_skill(self.home, ".omp/plugins/cache/plugins/market___pkg___2.0.0/skills", "omp-only-newer", "omp")
        make_skill(self.home, ".claude/plugins/cache/market/pkg/1.3.0/skills", "not-in-inventory", "claude")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        drift = [issue for issue in issues if issue["code"] == "cross-client-version-drift"]
        self.assertEqual(len(drift), 1)
        self.assertIn("no active-version claim", drift[0]["message"])

    def test_client_specific_variant_uses_screenpipe_agent_header(self) -> None:
        codex = make_skill(self.project, ".agents/skills", "variant", "body")
        claude = make_skill(self.project, ".claude/skills", "variant", "body")
        (codex / "SKILL.md").write_text("---\nname: variant\nX-Screenpipe-Agent: codex\n---\nbody\n", encoding="utf-8")
        (claude / "SKILL.md").write_text("---\nname: variant\nX-Screenpipe-Agent: claude\n---\nbody\n", encoding="utf-8")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertTrue(any(issue["code"] == "client-specific-variant" for issue in issues))

    def test_explicit_skill_path_checks_its_indicated_root(self) -> None:
        make_skill(self.project, ".agents/skills", "deploy", "Existing Codex copy.")
        make_skill(self.project, ".agents/skills", "referrer",
                   "See `.claude/skills/deploy/SKILL.md`.")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertTrue(any(issue["code"] == "broken-skill-reference" for issue in issues))
    def test_absolute_home_skill_reference_resolves_from_home(self) -> None:
        home = self.home
        make_skill(self.project, ".agents/skills", "referrer",
                   "See `" + str(home) + "/.claude/skills/deploy/SKILL.md`.")
        make_skill(home, ".claude/skills", "deploy", "Claude skill.")
        inventory, issues = DOCTOR._inventory(self.project, home)
        DOCTOR._advisory_checks(self.project, home, inventory, issues)
        self.assertFalse(any(issue["code"] == "broken-skill-reference" for issue in issues))
    def test_relative_skill_reference_uses_owning_user_root(self) -> None:
        make_skill(self.home, ".agents/skills", "referrer", "See `.claude/skills/deploy/SKILL.md`.")
        make_skill(self.home, ".claude/skills", "deploy", "Claude skill.")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertFalse(any(issue["code"] == "broken-skill-reference" for issue in issues))

    def test_tilde_skill_reference_resolves_from_home(self) -> None:
        home = self.home
        make_skill(self.project, ".agents/skills", "referrer",
                   "See `~/.claude/skills/deploy/SKILL.md`.")
        make_skill(home, ".claude/skills", "deploy", "Claude skill.")
        inventory, issues = DOCTOR._inventory(self.project, home)
        DOCTOR._advisory_checks(self.project, home, inventory, issues)
        self.assertFalse(any(issue["code"] == "broken-skill-reference" for issue in issues))
    def test_missing_tilde_skill_reference_is_reported_under_authorized_root(self) -> None:
        home = self.home
        (home / ".claude/skills").mkdir(parents=True)
        make_skill(self.project, ".agents/skills", "referrer",
                   "See `~/.claude/skills/missing/SKILL.md`.")
        inventory, issues = DOCTOR._inventory(self.project, home)
        DOCTOR._advisory_checks(self.project, home, inventory, issues)
        self.assertTrue(any(issue["code"] == "broken-skill-reference" for issue in issues))

    def test_missing_absolute_skill_reference_is_reported_under_authorized_root(self) -> None:
        home = self.home
        (home / ".claude/skills").mkdir(parents=True)
        make_skill(self.project, ".agents/skills", "referrer",
                   "See `" + str(home) + "/.claude/skills/missing/SKILL.md`.")
        inventory, issues = DOCTOR._inventory(self.project, home)
        DOCTOR._advisory_checks(self.project, home, inventory, issues)
        finding = next(issue for issue in issues if issue["code"] == "broken-skill-reference")
        self.assertIn(str(home) + "/.claude/skills/missing/SKILL.md", finding["target"])

    def test_absolute_skill_reference_outside_configured_roots_is_ignored(self) -> None:
        make_skill(self.project, ".agents/skills", "referrer",
                   "See `/tmp/unmanaged/.claude/skills/deploy/SKILL.md`.")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertFalse(any(issue["code"] == "broken-skill-reference" for issue in issues))

    def test_broken_explicit_skill_reference_is_reported(self) -> None:
        make_skill(self.project, ".agents/skills", "referrer",
                   "See skill://not-installed. Read `screenpipe-workflow-maintenance` and the `orchestra-task-cycle` skill.")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        findings = [issue for issue in issues if issue["code"] == "broken-skill-reference"]
        self.assertEqual(
            {issue["target"] for issue in findings},
            {"not-installed", "screenpipe-workflow-maintenance", "orchestra-task-cycle"},
        )
        self.assertTrue(all("line" in issue for issue in findings))

    def test_broken_markdown_file_link_is_reported(self) -> None:
        make_skill(self.project, ".agents/skills", "linker", "See [guide](docs/missing.md).")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertTrue(any(issue["code"] == "broken-markdown-link" for issue in issues))
    def test_balanced_parentheses_in_markdown_target_are_valid(self) -> None:
        make_skill(self.project, ".agents/skills", "parentheses",
                   "See [guide](docs/setup(v2).md).", {"docs/setup(v2).md": b"guide"})
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertFalse(any(issue["code"] == "broken-markdown-link" for issue in issues))

    def test_valid_local_and_external_markdown_links_are_not_reported(self) -> None:
        make_skill(self.project, ".agents/skills", "valid-links", "See [guide](guide.md) and [site](https://example.test/guide).",
                   {"guide.md": b"guide"})
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertFalse(any(issue["code"] == "broken-markdown-link" for issue in issues))

    def test_sibling_skill_markdown_link_is_valid(self) -> None:
        make_skill(self.project, ".agents/skills", "source", "See [sibling](../sibling/SKILL.md).")
        make_skill(self.project, ".agents/skills", "sibling", "Sibling skill.")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertFalse(any(issue["code"] == "broken-markdown-link" for issue in issues))

    def test_malformed_and_fenced_markdown_links_are_ignored(self) -> None:
        body = "[]() [bad](" + chr(0) + ")\n```md\n[ignored](missing.md)\n```"
        make_skill(self.project, ".agents/skills", "fenced", body)
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertFalse(any(issue["code"] == "broken-markdown-link" for issue in issues))

    def test_zenflow_marker_drift_is_reported_for_same_named_skills(self) -> None:
        marked = make_skill(self.project, ".agents/skills", "guarded", "<!-- zenflow-context-guard:begin -->")
        make_skill(self.project, ".omp/skills", "guarded", "unmarked")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertTrue(any(issue["code"] == "runtime-guard-drift" for issue in issues))
        self.assertTrue((marked / "SKILL.md").is_file())

    def test_personal_absolute_home_path_is_reported(self) -> None:
        make_skill(self.project, ".agents/skills", "portable", "Do not use /Users/alice/private/config.")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertTrue(any(issue["code"] == "nonportable-path" for issue in issues))

    def test_ambiguous_resolution_reports_agents_and_codex_sources(self) -> None:
        make_skill(self.project, ".agents/skills", "duplicate", "project")
        make_skill(self.home, ".codex/skills", "duplicate", "user")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertTrue(any(issue["code"] == "ambiguous-resolution" for issue in issues))
    def test_home_path_prefix_deduplicates_conventional_full_target(self) -> None:
        home = Path("/Users/alice/work")
        make_skill(self.project, ".agents/skills", "home-prefix",
                   "Load /Users/alice/work/private/config.")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, home, inventory, issues)
        findings = [issue for issue in issues if issue["code"] == "nonportable-path"]
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["target"], "/Users/alice/work/private/config")

    def test_supplied_home_outside_conventional_roots_is_reported_on_boundary(self) -> None:
        home = self.root / "var" / "lib" / "agent"
        home.mkdir(parents=True)
        make_skill(self.project, ".agents/skills", "home-path", "Personal path: " + str(home) + "/private.")
        inventory, issues = DOCTOR._inventory(self.project, home)
        DOCTOR._advisory_checks(self.project, home, inventory, issues)
        issue = next(issue for issue in issues if issue["code"] == "nonportable-path")
        self.assertIn("line", issue)
    def test_home_path_match_does_not_extend_to_prefix_neighbor(self) -> None:
        home = self.root / "var" / "lib" / "agent"
        home.mkdir(parents=True)
        make_skill(self.project, ".agents/skills", "neighbor-path", "Not this path: " + str(home) + "ship/private.")
        inventory, issues = DOCTOR._inventory(self.project, home)
        DOCTOR._advisory_checks(self.project, home, inventory, issues)
        self.assertFalse(any(issue["code"] == "nonportable-path" for issue in issues))

    def test_local_markdown_link_does_not_follow_symlink(self) -> None:
        skill = make_skill(self.project, ".agents/skills", "link-symlink", "See [guide](outside.md).")
        outside = self.root / "outside.md"
        outside.write_text("outside", encoding="utf-8")
        try:
            (skill / "outside.md").symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest("symlink creation is unavailable")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertFalse(any(issue["code"] == "broken-markdown-link" for issue in issues))

    def test_codex_parent_symlink_does_not_duplicate_external_inventory(self) -> None:
        make_skill(self.home, ".agents/skills", "shared", "only")
        try:
            (self.home / ".codex").symlink_to(self.home / ".agents", target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("symlink creation is unavailable")
        inventory, _ = DOCTOR._inventory(self.project, self.home)
        item = next(entry for entry in inventory if entry["name"] == "shared")
        self.assertEqual(item["classification"], "single")
        self.assertEqual(len(item["copies"]), 1)

    def test_local_copy_and_versioned_copies_are_content_conflict(self) -> None:
        make_skill(self.project, ".agents/skills", "mixed", "local")
        make_skill(self.home, ".omp/plugins/cache/plugins/forgeplan-marketplace___pkg___1.0.0/skills", "mixed", "old")
        make_skill(self.home, ".omp/plugins/cache/plugins/forgeplan-marketplace___pkg___2.0.0/skills", "mixed", "new")
        inventory, _ = DOCTOR._inventory(self.project, self.home)
        item = next(entry for entry in inventory if entry["name"] == "mixed")
        self.assertEqual(item["classification"], "content-conflict")

    def test_older_version_count_is_printed_separately(self) -> None:
        for version, text in (("1.0.0", "old"), ("1.1.0", "new")):
            make_skill(self.home, ".omp/plugins/cache/plugins/forgeplan-marketplace___pkg___%s/skills" % version, "cached", text)
        env = dict(os.environ, HOME=str(self.home))
        result = subprocess.run([sys.executable, "-I", "-S", "-B", str(SCRIPT), "--project", str(self.project)],
                                env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
        self.assertIn("older cache versions: 1", result.stdout)
        self.assertEqual(result.stdout.count("Single:"), 1)

    def test_conflicting_mirrors_and_broken_content_symlink_are_review(self) -> None:
        first = make_skill(self.project, ".agents/skills", "conflict", "one")
        make_skill(self.project, ".claude/skills", "conflict", "two")
        broken_created = False
        try:
            broken = first / "data" / "missing.json"
            broken.parent.mkdir()
            broken.symlink_to(first / "data" / "absent.json")
            broken_created = True
        except (OSError, NotImplementedError):
            pass
        result = self.cli()
        self.assertEqual(result.returncode, 1)
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], "review")
        self.assertEqual(report["skills"][0]["status"], "on-disk-conflict")
        self.assertTrue(report["skills"][0]["scope"].startswith("on-disk inventory"))
        self.assertTrue(any(issue["code"] == "on-disk-skill-conflict" for issue in report["issues"]))
        if broken_created:
            self.assertTrue(any(issue["code"] == "broken-symlink" for issue in report["issues"]))
        self.assertFalse(any("one" in issue["message"] or "two" in issue["message"] for issue in report["issues"]))

    def test_project_may_be_relative(self) -> None:
        env = dict(os.environ)
        env["HOME"] = str(self.home)
        result = subprocess.run([sys.executable, "-I", "-S", "-B", str(SCRIPT), "--project", "project", "--json"],
                                cwd=self.root, env=env, text=True, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, check=False)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["status"], "clean")

    def test_home_equal_to_project_does_not_duplicate_roots(self) -> None:
        make_skill(self.project, ".agents/skills", "shared", "body")
        inventory, issues = DOCTOR._inventory(self.project, self.project)
        self.assertEqual(issues, [])
        self.assertEqual(len(inventory), 1)
        self.assertEqual(len(inventory[0]["copies"]), 1)

    def test_cached_plugin_dangling_skills_and_alias_links_are_reported(self) -> None:
        alias_dir = self.home / ".omp/plugins/cache/plugins"
        alias_dir.mkdir(parents=True)
        (alias_dir / "broken-alias").symlink_to(alias_dir / "missing-plugin")
        skills_link = self.home / ".cache/omp/plugins/plugin-a/skills"
        skills_link.parent.mkdir(parents=True)
        skills_link.symlink_to(skills_link.parent / "missing-skills")
        _, issues = DOCTOR._inventory(self.project, self.home)
        paths = {issue["path"] for issue in issues if issue["code"] == "broken-symlink"}
        self.assertIn(str(alias_dir / "broken-alias"), paths)
        self.assertIn(str(skills_link), paths)

    def test_agnix_empty_summary_is_incomplete(self) -> None:
        fake = self.root / "agnix"
        fake.write_text("#!/bin/sh\nprintf '%s\\n' " + shlex.quote(json.dumps({"summary": {}})) + "\nexit 1\n", encoding="utf-8")
        fake.chmod(0o755)
        result = self.cli("--agnix", str(fake))
        self.assertEqual(result.returncode, 2)
        report = json.loads(result.stdout)
        self.assertEqual(report["optional"]["agnix"], {"status": "failed", "exit_code": 1})
        self.assertTrue(any(issue["code"] == "agnix-invalid" for issue in report["issues"]))

    def test_omp_null_skill_entry_is_incomplete(self) -> None:
        omp = self.root / "omp"
        omp.write_text("#!/bin/sh\ncase \"$1\" in\n"
                       "skill) printf '%s\\n' " + shlex.quote(json.dumps({"skills": [None], "warnings": []})) + " ;;\n"
                       "render-system) printf 'render\\n' ;;\nesac\n", encoding="utf-8")
        omp.chmod(0o755)
        result = self.cli("--omp", str(omp))
        self.assertEqual(result.returncode, 2)
        report = json.loads(result.stdout)
        self.assertTrue(any(issue["code"] == "omp-skill-list-invalid" for issue in report["issues"]))


    def test_instruction_file_size_warning(self) -> None:
        (self.project / "AGENTS.md").write_bytes(b"x" * (32 * 1024 + 1))
        result = self.cli()
        self.assertEqual(result.returncode, 1)
        report = json.loads(result.stdout)
        self.assertTrue(report["instruction_files"][0]["over_codex_default_limit"])
        self.assertTrue(any(issue["code"] == "agents-md-size" for issue in report["issues"]))

    def test_missing_project_directory_is_incomplete(self) -> None:
        result = self.cli(project=self.root / "missing")
        self.assertEqual(result.returncode, 2)
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], "incomplete")
        self.assertEqual(report["issues"][0]["code"], "project-not-directory")

    def test_optional_agnix_execution_failure_is_incomplete_without_raw_output(self) -> None:
        fake = self.root / "agnix"
        fake.write_text("#!/bin/sh\necho 'internal raw output' >&2\nexit 7\n", encoding="utf-8")
        fake.chmod(0o755)
        result = self.cli("--agnix", str(fake))
        self.assertEqual(result.returncode, 2)
        report = json.loads(result.stdout)
        self.assertEqual(report["optional"]["agnix"], {"status": "failed", "exit_code": 7})
        self.assertTrue(any(issue["code"] == "agnix-failed" for issue in report["issues"]))
        self.assertNotIn("internal raw output", result.stdout)

    def test_agnix_exit_one_is_findings_without_raw_json(self) -> None:
        fake = self.root / "agnix"
        payload = {"diagnostics": [{"message": "private scanned content"}], "files_checked": 2,
                   "summary": {"errors": 6, "warnings": 4, "info": 50}}
        fake.write_text("#!/bin/sh\nprintf '%s\\n' " + shlex.quote(json.dumps(payload)) + "\nexit 1\n", encoding="utf-8")
        fake.chmod(0o755)
        result = self.cli("--agnix", str(fake))
        self.assertEqual(result.returncode, 1)
        report = json.loads(result.stdout)
        self.assertEqual(report["optional"]["agnix"], {"status": "findings", "summary": payload["summary"]})
        self.assertNotIn("private scanned content", result.stdout)

    def test_broken_agents_symlink_is_reported(self) -> None:
        try:
            (self.project / "AGENTS.md").symlink_to(self.project / "missing-instructions.md")
        except (OSError, NotImplementedError):
            self.skipTest("symlink creation is unavailable")
        result = self.cli()
        self.assertEqual(result.returncode, 1)
        report = json.loads(result.stdout)
        self.assertTrue(any(issue["code"] == "broken-symlink" and issue["path"].endswith("AGENTS.md") for issue in report["issues"]))

    def test_omp_render_counts_redirect_to_file_and_hide_is_counted(self) -> None:
        omp = self.root / "omp"
        omp.write_text("#!/bin/sh\ncase \"$1\" in\n"
                       "skill) printf '%s\\n' " + shlex.quote(json.dumps({"skills": [{"hide": False, "description": "x"}, {"hide": True, "description": ""}], "warnings": []})) + " ;;\n"
                       "render-system) printf '%150000s' '' | tr ' ' S ;;\nesac\n", encoding="utf-8")
        omp.chmod(0o755)
        calls: list[dict[str, object]] = []
        real_run = DOCTOR.subprocess.run

        def observe(command, *args, **kwargs):
            if isinstance(command, list) and "render-system" in command:
                calls.append(dict(kwargs))
                self.assertIsNot(kwargs.get("stdout"), subprocess.PIPE)
                self.assertIsNot(kwargs.get("stdout"), subprocess.DEVNULL)
                self.assertEqual(kwargs.get("cwd"), str(self.project))
            if isinstance(command, list) and command[1:4] == ["skill", "list", "--json"]:
                self.assertEqual(kwargs.get("cwd"), str(self.project))
            return real_run(command, *args, **kwargs)

        DOCTOR.subprocess.run = observe
        try:
            issues: list[dict[str, str]] = []
            report = DOCTOR._omp_diagnostics(omp, self.project, issues)
        finally:
            DOCTOR.subprocess.run = real_run
        self.assertEqual(issues, [])
        self.assertEqual(report["skill_list"], {"visible": 1, "hidden": 1, "with_description": 1, "total": 2, "warnings": 0})
        self.assertEqual(report["render_system"]["with_skills"]["bytes"], 150000)
        self.assertEqual(report["render_system"]["without_skills"]["bytes"], 150000)
        self.assertEqual(len(calls), 2)


    def test_contextual_skill_references_ignore_files_and_api_names(self) -> None:
        text = (
            "Read `composer.json` for PHP version and required extensions.\n"
            "If not — auto-detect: glob over sources, read `package.json`, fields/API names, or placeholders.\n"
            "Read `failedFields` inside `created[i]`, not at top level.\n"
            "Read `.result` for successful payloads and `.result_info.cursor` for pagination.\n"
            "For Workers development, see `cloudflare-workers` skill.\n"
            "Read `screenpipe-workflow-maintenance` before making changes.\n"
            "The `foo` skill handles this workflow.\n"
            "See skill://missing-skill.\n"
            "This pack includes examples.\n"
        )
        make_skill(self.project, ".agents/skills", "referrer", text)
        make_skill(self.project, ".agents/skills", "cloudflare-workers", "Workers guidance.")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        findings = [issue for issue in issues if issue["code"] == "broken-skill-reference"]
        self.assertEqual(
            {issue["target"] for issue in findings},
            {"screenpipe-workflow-maintenance", "foo", "missing-skill"},
        )

    def test_markdown_fences_require_matching_length_and_ignore_nested_content(self) -> None:
        markdown = self.project / "fences.md"
        markdown.write_text(
            "`````markdown\n```python\n[still fenced](missing-one.md)\n````\n"
            "[also fenced](missing-two.md)\n`````\n[visible](missing-three.md)\n",
            encoding="utf-8",
        )
        lines = list(DOCTOR._markdown_lines(markdown))
        self.assertEqual([line for _, line in lines], ["[visible](missing-three.md)"])

    def test_language_fences_follow_standard_closing_outside_templates(self) -> None:
        markdown_fence = self.project / "ordinary-markdown.md"
        markdown_fence.write_text(
            "## Output Format\n```markdown\n```python\n[literal](hidden.md)\n```\n"
            "[live](missing.md)\n",
            encoding="utf-8",
        )
        self.assertEqual(
            [line for _, line in DOCTOR._markdown_lines(markdown_fence)],
            ["## Output Format", "[live](missing.md)"],
        )
        markdown = self.project / "ordinary.md"
        markdown.write_text(
            "```text\n```python\n[inside](hidden.md)\n```\n"
            "[visible](missing.md)\n",
            encoding="utf-8",
        )
        self.assertEqual(
            [line for _, line in DOCTOR._markdown_lines(markdown)],
            ["[visible](missing.md)"],
        )
        complete = self.project / "complete-example.md"
        complete.write_text(
            "### Complete Example\n````md\n```python\n[inside](hidden.md)\n```\n"
            "[outside](also-hidden.md)\n````\n[live](missing.md)\n",
            encoding="utf-8",
        )
        self.assertEqual(
            [line for _, line in DOCTOR._markdown_lines(complete)],
            ["### Complete Example", "[live](missing.md)"],
        )

    def test_inline_code_html_id_is_not_an_anchor(self) -> None:
        make_skill(
            self.project, ".agents/skills", "inline-html",
            "See [fake](guide.md#not-real), [setup](guide.md#setup), "
            "[decoy](guide.md#decoy) and [heading](guide.md#section).",
            {"guide.md": b"`<div id=\"not-real\"></div>` and <span id=\"setup\"></span> "
                         b"and <span data-id=\"decoy\"></span>.\n# Section\n"},
        )
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        findings = [issue for issue in issues if issue["code"] == "broken-markdown-link"]
        self.assertEqual(
            {issue["target"] for issue in findings},
            {"guide.md#not-real", "guide.md#decoy"},
        )

    def test_extensionless_and_anchor_markdown_links_resolve(self) -> None:
        make_skill(
            self.project,
            ".agents/skills",
            "docs",
            "See [config](references/configuration#distributed-workers), [readme](references), "
            "[index](api), [unicode](#café-配置), [explicit](#my-id), "
            "[setext](#setext-id), and [guide](guide.md#setext-id).",
            {
                "references/configuration.md": b"Distributed Workers\n------------------\n",
                "references/README.md": b"# Intro\n",
                "api/index.md": b"# API\n",
                "guide.md": b"Named {#setext-id}\n======\n",
            },
        )
        skill_manifest = self.project / ".agents/skills/docs/SKILL.md"
        text = skill_manifest.read_text(encoding="utf-8")
        text += "\n# Café 配置\n<div id=\"my-id\"></div>\n\nNamed {#setext-id}\n======\n"
        skill_manifest.write_text(text, encoding="utf-8")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertFalse(any(issue["code"] == "broken-markdown-link" for issue in issues))

    def test_identical_mirrors_are_info_only_and_keep_zero_exit(self) -> None:
        make_skill(self.project, ".agents/skills", "mirror", "same")
        make_skill(self.project, ".omp/skills", "mirror", "same")
        result = self.cli()
        self.assertEqual(result.returncode, 0)
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], "clean")
        self.assertEqual([issue["severity"] for issue in report["issues"]], ["info"])

    def test_same_file_reports_each_distinct_missing_target(self) -> None:
        make_skill(self.project, ".agents/skills", "linker",
                   "See [one](first.md), [two](second.md) and [one again](first.md).")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        findings = [issue for issue in issues if issue["code"] == "broken-markdown-link"]
        self.assertEqual({item["target"] for item in findings}, {"first.md", "second.md"})
        self.assertTrue(all(len(item["locations"]) == 1 for item in findings))

    def test_container_hindsight_home_is_historical_info(self) -> None:
        make_skill(self.project, ".agents/skills", "container",
                   "- Fixed Docker image to chmod 755 /home/hindsight so containers run cleanly.")
        inventory, issues = DOCTOR._inventory(self.project, Path("/home/hindsight"))
        DOCTOR._advisory_checks(self.project, Path("/home/hindsight"), inventory, issues)
        finding = next(issue for issue in issues if issue["code"] == "nonportable-path")
        self.assertEqual(finding["severity"], "info")
        self.assertEqual(finding["target"], "/home/hindsight")

    def test_tilde_paths_are_not_absolute_home_paths(self) -> None:
        make_skill(
            self.project, ".agents/skills", "tilde-path",
            "The examples mention ~ and ~/private/config as portable placeholders.",
        )
        result = self.cli()
        self.assertEqual(result.returncode, 0)
        report = json.loads(result.stdout)
        self.assertFalse(any(issue["code"] == "nonportable-path" for issue in report["issues"]))

    def test_cli_flags_active_absolute_homes(self) -> None:
        make_skill(
            self.project, ".agents/skills", "active-homes",
            "Load /home/hindsight/config and /Users/alice/.config/agent.",
        )
        result = self.cli()
        self.assertEqual(result.returncode, 1)
        report = json.loads(result.stdout)
        findings = [issue for issue in report["issues"] if issue["code"] == "nonportable-path"]
        self.assertEqual(
            {issue["target"] for issue in findings},
            {"/home/hindsight/config", "/Users/alice/.config/agent"},
        )

    def test_fragment_only_markdown_link_checks_unicode_and_explicit_ids(self) -> None:
        skill = make_skill(
            self.project, ".agents/skills", "anchors",
            "See [unicode](#café-配置) and [explicit](#stable-id).",
            {"guide.md": "# Café 配置\n<a id=\"stable-id\"></a>\n".encode("utf-8")},
        )
        (skill / "SKILL.md").write_text(
            "---\nname: anchors\n---\nSee [unicode](guide#café-配置) and [explicit](guide#stable-id).\n",
            encoding="utf-8",
        )
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertFalse(any(issue["code"] == "broken-markdown-link" for issue in issues))
    def test_cross_client_identical_docs_group_same_target_and_keep_locations(self) -> None:
        body = "See [missing](missing.md).\nSee [missing](missing.md).\n"
        make_skill(self.project, ".agents/skills", "cloudflare", body)
        make_skill(self.project, ".claude/skills", "cloudflare", body)
        make_skill(self.home, ".codex/skills", "cloudflare", body)
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        findings = [issue for issue in issues if issue["code"] == "broken-markdown-link"]
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["target"], "missing.md")
        self.assertEqual(len(findings[0]["locations"]), 6)
        self.assertEqual(len({entry["path"] for entry in findings[0]["locations"]}), 3)
        self.assertEqual({entry["line"] for entry in findings[0]["locations"]}, {"4", "5"})

    def test_distinct_targets_keep_distinct_top_level_issues(self) -> None:
        make_skill(self.project, ".agents/skills", "links",
                   "See [one](missing-one.md) and [two](missing-two.md).")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        findings = [issue for issue in issues if issue["code"] == "broken-markdown-link"]
        self.assertEqual({issue["target"] for issue in findings}, {"missing-one.md", "missing-two.md"})

    def test_existing_extensionless_file_and_inline_examples_are_handled(self) -> None:
        make_skill(
            self.project, ".agents/skills", "examples",
            "Use [`guides`](guides/) and [license](LICENSE). "
            "Example: `[not a link](absent.md)`.",
            {"guides/README.md": b"# Guides\n", "LICENSE": b"license"},
        )
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertFalse(any(issue["code"] == "broken-markdown-link" for issue in issues))

    def test_markdown_slug_preserves_spaces_and_ignores_fenced_headings(self) -> None:
        skill = make_skill(
            self.project, ".agents/skills", "slug",
            "See [heading](guide.md#a--b).",
            {"guide.md": b"# A!  B\n```md\n# not-an-anchor\n```\n"},
        )
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertFalse(any(issue["code"] == "broken-markdown-link" for issue in issues))
        self.assertNotIn("not-an-anchor", DOCTOR._markdown_anchors(skill / "guide.md"))

    def test_explicit_skill_uris_ignore_name_heuristics(self) -> None:
        make_skill(self.project, ".agents/skills", "referrer",
                   "See skill://metrics and skill://api plus skill://missing-skill/README.md.")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        findings = [issue for issue in issues if issue["code"] == "broken-skill-reference"]
        self.assertEqual({issue["target"] for issue in findings}, {"metrics", "api", "missing-skill"})

    def test_skill_pack_mention_and_template_path_are_not_dependencies(self) -> None:
        make_skill(self.project, ".agents/skills", "referrer",
                   "Use the `foo` skill, while `incident-response` skill packs examples. "
                   "Template: `.claude/skills/name/SKILL.md`.")
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        findings = [issue for issue in issues if issue["code"] == "broken-skill-reference"]
        self.assertEqual({issue["target"] for issue in findings}, {"foo"})

    def test_same_line_historical_path_does_not_downgrade_live_reference(self) -> None:
        make_skill(
            self.project, ".agents/skills", "same-line-history",
            "Fixed Docker image permissions for /home/alice/docker.env. "
            "Load /home/alice/docker.env before starting the service.",
        )
        result = self.cli()
        self.assertEqual(result.returncode, 1)
        report = json.loads(result.stdout)
        finding = next(issue for issue in report["issues"] if issue["code"] == "nonportable-path")
        self.assertEqual(finding["severity"], "review")
        self.assertEqual(
            {location["severity"] for location in finding["locations"]},
            {"info", "review"},
        )

    def test_historical_container_classification_is_bound_to_path_action(self) -> None:
        make_skill(
            self.project, ".agents/skills", "bounded-history",
            "The updated Docker image reads /home/alice/docker.env at startup.\n"
            "Fixed Docker image permissions for `/home/alice/cache`; "
            "load /home/alice/config at startup.\n"
            "Copied examples from the archive; read project instructions from /home/alice/AGENTS.md.",
        )
        result = self.cli()
        self.assertEqual(result.returncode, 1)
        report = json.loads(result.stdout)
        severities = {
            issue["target"]: issue["severity"]
            for issue in report["issues"] if issue["code"] == "nonportable-path"
        }
        self.assertEqual(severities, {
            "/home/alice/docker.env": "review",
            "/home/alice/cache": "info",
            "/home/alice/config": "review",
            "/home/alice/AGENTS.md": "review",
        })

    def test_docker_historical_home_attribution_is_info_but_live_path_is_review(self) -> None:
        make_skill(
            self.project, ".agents/skills", "history",
            "Fixed Docker image to chmod 755 /home/hindsight so containers run cleanly.\n"
            "Use /home/hindsight/config for the active configuration.",
        )
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        findings = [issue for issue in issues if issue["code"] == "nonportable-path"]
        self.assertEqual({issue["target"] for issue in findings},
                         {"/home/hindsight", "/home/hindsight/config"})
        self.assertEqual({issue["severity"] for issue in findings}, {"info", "review"})

    def test_indented_and_nested_code_examples_do_not_create_link_findings(self) -> None:
        make_skill(
            self.project, ".agents/skills", "nested",
            "Examples:\n\n    - nested example:\n\n        [example](missing.md)\n"
            "Actual: [guide](guide.md).\n",
            {"guide.md": b"# Guide\n"},
        )
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        self.assertFalse(any(issue["code"] == "broken-markdown-link" for issue in issues))
    def test_url_placeholder_resolves_to_existing_markdown_file(self) -> None:
        make_skill(
            self.project, ".agents/skills", "url-file",
            "## Skill Templates\n\n[documentation](url).",
            {"url.md": b"# Real URL target\n"},
        )
        result = self.cli()
        self.assertEqual(result.returncode, 0)
        report = json.loads(result.stdout)
        self.assertFalse(any(issue["code"] in ("template-placeholder-link", "broken-markdown-link")
                             for issue in report["issues"]))

    def test_url_placeholder_outside_template_remains_actionable(self) -> None:
        make_skill(self.project, ".agents/skills", "real-url", "See [documentation](url).")
        result = self.cli()
        self.assertEqual(result.returncode, 1)
        report = json.loads(result.stdout)
        self.assertTrue(any(issue["code"] == "broken-markdown-link" for issue in report["issues"]))
        self.assertFalse(any(issue["code"] == "template-placeholder-link" for issue in report["issues"]))

    def test_template_fences_balance_nested_language_openers_and_keep_links(self) -> None:
        make_skill(
            self.project, ".agents/skills", "fence-template",
            "## Skill Templates\n\n````markdown\n```[language]\n[example](missing.md)\n"
            "````\n[Official Documentation](url)\n[Community Resources](url)\n"
            "[guide](guides/)\n````\n",
            {"guides/README.md": b"# Guide\n"},
        )
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        missing = [issue for issue in issues if issue["code"] == "broken-markdown-link"]
        placeholders = [issue for issue in issues if issue["code"] == "template-placeholder-link"]
        self.assertEqual(missing, [])
        self.assertEqual(len(placeholders), 1)
        self.assertEqual(placeholders[0]["severity"], "info")
        self.assertEqual(len(placeholders[0]["locations"]), 2)

    def test_read_dotted_filenames_and_historical_attribution(self) -> None:
        path = "/Users/author/.claude/CLAUDE.md"
        make_skill(
            self.project, ".agents/skills", "history",
            "Read `media-treatments.md` before applying a look.\n"
            "Extracted debugging framework from `%s`:" % path,
        )
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        findings = [issue for issue in issues if issue["code"] == "broken-skill-reference"]
        self.assertEqual(findings, [])
        home_findings = [issue for issue in issues if issue["code"] == "nonportable-path"]
        self.assertEqual(len(home_findings), 1)
        self.assertEqual(home_findings[0]["severity"], "info")
        self.assertEqual(home_findings[0]["target"], path)

    def test_multiple_personal_paths_on_one_line_remain_distinct(self) -> None:
        make_skill(
            self.project, ".agents/skills", "paths",
            "Compare /Users/alice/.claude/CLAUDE.md with /home/worker/.config/agent.",
        )
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        findings = [issue for issue in issues if issue["code"] == "nonportable-path"]
        self.assertEqual({issue["target"] for issue in findings}, {
            "/Users/alice/.claude/CLAUDE.md", "/home/worker/.config/agent"
        })
        self.assertTrue(all(item["severity"] == "review" for item in findings))
    def test_untruncated_paths_remain_distinct_group_targets(self) -> None:
        prefix = "/Users/alice/" + ("x" * 250)
        first = prefix + "a"
        second = prefix + "b"
        make_skill(self.project, ".agents/skills", "long-paths", "See %s and %s." % (first, second))
        inventory, issues = DOCTOR._inventory(self.project, self.home)
        DOCTOR._advisory_checks(self.project, self.home, inventory, issues)
        findings = [issue for issue in issues if issue["code"] == "nonportable-path"]
        self.assertEqual(len(findings), 2)
        self.assertEqual({issue["target"] for issue in findings}, {first, second})
        self.assertTrue(all(len(issue["target"]) > 240 for issue in findings))


    def test_long_markdown_targets_keep_full_distinct_json_details(self) -> None:
        first = ("a" * 235) + "x.md"
        second = ("a" * 235) + "y.md"
        make_skill(
            self.project, ".agents/skills", "long-links",
            "See [one](%s) and [two](%s)." % (first, second),
        )
        result = self.cli()
        report = json.loads(result.stdout)
        findings = [issue for issue in report["issues"] if issue["code"] == "broken-markdown-link"]
        self.assertEqual({issue["target"] for issue in findings}, {first, second})

    def test_text_preview_keeps_review_categories_ahead_of_mirror_info(self) -> None:
        codex = make_skill(self.project, ".agents/skills", "multi", "body")
        claude = make_skill(self.project, ".claude/skills", "multi", "body")
        (codex / "SKILL.md").write_text(
            "---\nname: multi\nX-Screenpipe-Agent: codex\n---\n"
            "<!-- zenflow-context-guard:begin -->\nSee [missing](missing.md).\n",
            encoding="utf-8",
        )
        (claude / "SKILL.md").write_text(
            "---\nname: multi\nX-Screenpipe-Agent: claude\n---\nbody\n",
            encoding="utf-8",
        )
        make_skill(self.project, ".agents/skills", "aaa-mirror", "same")
        make_skill(self.project, ".omp/skills", "aaa-mirror", "same")
        (self.project / "AGENTS.md").write_bytes(b"x" * (32 * 1024 + 1))
        outside = self.root / "outside-instructions.md"
        outside.write_text("external", encoding="utf-8")
        try:
            (self.project / "CLAUDE.md").symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest("symlink creation is unavailable")
        env = dict(os.environ, HOME=str(self.home))
        result = subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(SCRIPT), "--project", str(self.project)],
            env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("info: 1", result.stdout)
        self.assertNotIn("identical-skill-mirror", result.stdout)
        self.assertIn("broken-markdown-link", result.stdout)
        self.assertIn("... 2 more categories", result.stdout)

    def test_console_categories_rank_reviews_before_informational_findings(self) -> None:
        issues = [
            {"severity": "info", "code": "aaa-info"},
            *({"severity": "review", "code": "review-%d" % index} for index in range(5)),
        ]
        groups = DOCTOR._issue_categories(issues)
        self.assertEqual(len(groups), 5)
        self.assertTrue(all(any(issue["severity"] == "review" for issue in members)
                            for _, members in groups))

    def test_console_summary_counts_info_without_displacing_review_actions(self) -> None:
        make_skill(self.project, ".agents/skills", "mirror", "same")
        make_skill(self.project, ".omp/skills", "mirror", "same")
        (self.project / "AGENTS.md").write_bytes(b"x" * (32 * 1024 + 1))
        env = dict(os.environ, HOME=str(self.home))
        result = subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(SCRIPT), "--project", str(self.project)],
            env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("info: 1", result.stdout)
        self.assertIn("review: 1", result.stdout)
        self.assertIn("Action:", result.stdout)

if __name__ == "__main__":
    unittest.main()
