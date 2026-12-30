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
from pathlib import Path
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
        self.assertEqual(report["issues"], [])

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
        self.assertTrue(any(issue["code"] == "broken-skill-reference" for issue in issues))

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
        self.assertEqual(len(findings), 1)
        self.assertIn("line", findings[0])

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


if __name__ == "__main__":
    unittest.main()
