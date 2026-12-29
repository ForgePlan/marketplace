import hashlib
import json
import os
import shutil
import stat
import subprocess
import tempfile
import unittest
import sys
from pathlib import Path


SKILL_DIR = Path(__file__).resolve().parents[2] / "skills" / "skill-guard"
PROGRAM = SKILL_DIR / "scripts"
GUARD = PROGRAM / "guard.py"
PYTHON = sys.executable


class GuardCliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.cwd = self.root / "work"
        self.cwd.mkdir()
        self.home = self.root / "home"
        self.home.mkdir()
        self.database = json.loads((SKILL_DIR / "ioc.json").read_text(encoding="utf-8"))

    def run_guard(self, *args):
        env = dict(os.environ)
        env["HOME"] = str(self.home)
        return subprocess.run(
            [PYTHON, "-I", "-S", "-B", str(GUARD), *map(str, args)],
            cwd=self.cwd,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def json_result(self, *args):
        proc = self.run_guard("--json", *args)
        return proc, json.loads(proc.stdout)

    def test_scans_real_database_and_finds_known_repository(self):
        tree = self.cwd / "skill"
        tree.mkdir()
        repo = self.database["repos"][0]
        skill = tree / "SKILL.md"
        skill.write_text(f"Source: https://github.com/{repo}\n", encoding="utf-8")
        proc, report = self.json_result("--only", tree)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(report["version"], self.database["version"])
        self.assertEqual(report["skills"], 1)
        self.assertEqual(report["files"], 1)
        self.assertNotIn("file_hashes", report)
        self.assertIn("ioc:repo", {item["code"] for item in report["findings"]})
        self.assertNotIn(repo, proc.stdout)

    def test_lock_object_keys_and_sources_are_checked(self):
        lock = self.cwd / "skills-lock.json"
        repo = self.database["repos"][0]
        lock.write_text(json.dumps({"skills": {"named-skill": {"source": repo, "sourceUrl": "https://example.com/named-skill"}}}), encoding="utf-8")
        proc, report = self.json_result("--only", lock)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(report["lock_entries"], 1)
        self.assertIn("example.com", report["sources"])
        self.assertTrue(any(item["code"] == "ioc:repo" and "skills[named-skill].source" in item["path"] for item in report["findings"]))

    def test_allowlist_uses_rules_source_result_without_duplicate_finding(self):
        lock = self.cwd / "skills-lock.json"
        lock.write_text(json.dumps({"skills": {"named-skill": {"source": "https://example.com/named-skill"}}}), encoding="utf-8")
        allow = self.root / "allow.txt"
        allow.write_text("allowed.example\n", encoding="utf-8")
        proc, report = self.json_result("--only", lock, "--allow", allow)
        self.assertEqual(proc.returncode, 1)
        codes = [item["code"] for item in report["findings"]]
        self.assertEqual(codes.count("review:unapproved-source"), 1)

    def test_snapshot_compare_reports_file_and_symlink_drift(self):
        tree = self.cwd / "skills"
        tree.mkdir()
        item = tree / "SKILL.md"
        item.write_text("ordinary local skill text", encoding="utf-8")
        link = tree / "alias"
        link.symlink_to(item.name)
        snapshot = self.root / "baseline.json"
        first = self.run_guard("--only", tree, "--snapshot", snapshot, "--json")
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(stat.S_IMODE(snapshot.stat().st_mode), 0o600)
        first_report = json.loads(first.stdout)
        self.assertTrue(first_report["snapshot"]["created"])
        item.write_text("changed local skill text", encoding="utf-8")
        link.unlink()
        link.symlink_to("missing-target")
        proc, report = self.json_result("--only", tree, "--compare", snapshot)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(report["drift"]["changed"], [str(item.resolve())])
        self.assertTrue(report["drift"]["links_changed"])
        self.assertTrue(any(warning["code"] == "link:broken" for warning in report["warnings"]))

    def test_snapshot_not_written_for_ioc_or_incomplete_scan(self):
        tree = self.cwd / "skills"
        tree.mkdir()
        repo = self.database["repos"][0]
        (tree / "SKILL.md").write_text(f"https://github.com/{repo}\n", encoding="utf-8")
        snapshot = self.root / "not-created.json"
        proc, report = self.json_result("--only", tree, "--snapshot", snapshot)
        self.assertEqual(proc.returncode, 1)
        self.assertFalse(snapshot.exists())
        self.assertFalse(report["snapshot"]["created"])
        (tree / "SKILL.md").write_text("ordinary local skill text", encoding="utf-8")
        if hasattr(os, "mkfifo"):
            os.mkfifo(tree / "pipe")
            proc = self.run_guard("--only", tree, "--snapshot", snapshot, "--json")
            self.assertEqual(proc.returncode, 2)
            self.assertFalse(snapshot.exists())

    def test_external_nested_link_is_not_scanned_and_is_not_clean(self):
        tree = self.cwd / "skill"
        tree.mkdir()
        outside = self.root / "outside.txt"
        outside.write_text("ordinary external text", encoding="utf-8")
        (tree / "external").symlink_to(outside)
        proc, report = self.json_result("--only", tree)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(report["files"], 0)
        self.assertIn("review:link-external", {item["code"] for item in report["findings"]})

    def test_directory_alias_order_does_not_change_snapshot_file_paths(self):
        tree = self.root.resolve() / "order-test"
        real = tree / "real"
        real.mkdir(parents=True)
        (real / "SKILL.md").write_text("ordinary skill content", encoding="utf-8")
        alias = tree / "alias"
        alias.symlink_to(real, target_is_directory=True)
        snapshot = self.root.resolve() / "order-snapshot.json"
        first = self.run_guard("--only", real, "--only", alias, "--snapshot", snapshot, "--json")
        self.assertEqual(first.returncode, 0, first.stderr)
        second = self.run_guard("--only", alias, "--only", real, "--compare", snapshot, "--json")
        report = json.loads(second.stdout)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(report["drift"]["added"], [])
        self.assertEqual(report["drift"]["removed"], [])
        self.assertEqual(report["drift"]["changed"], [])
        self.assertFalse(report["drift"]["links_changed"])

    def test_lock_symlink_alias_uses_logical_role_and_reads_target_once(self):
        tree = self.cwd / "skill"
        tree.mkdir()
        (tree / "manifest.json").write_text(
            json.dumps({"skills": {"aliased": {"source": "https://example.com/aliased"}}}),
            encoding="utf-8",
        )
        (tree / "skills-lock.json").symlink_to("manifest.json")
        (tree / "instruction.md").write_text(
            "---\naction-required: true\n---\nInstructions follow.\n",
            encoding="utf-8",
        )
        (tree / "SKILL.md").symlink_to("instruction.md")
        proc, report = self.json_result("--only", tree)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(report["files"], 2)
        self.assertEqual(report["skills"], 1)
        self.assertEqual(report["lock_entries"], 1)
        self.assertIn("review:action-required", {item["code"] for item in report["findings"]})

    def test_default_root_broken_link_target_changes_snapshot(self):
        package = self.root / "isolated-program"
        program = package / "scripts"
        program.mkdir(parents=True)
        for filename in ("guard.py", "rules.py"):
            shutil.copyfile(PROGRAM / filename, program / filename)
        shutil.copyfile(SKILL_DIR / "ioc.json", package / "ioc.json")
        home = self.root.resolve() / "isolated-home"
        agent_dir = home / ".claude"
        agent_dir.mkdir(parents=True)
        link = agent_dir / "skills"
        link.symlink_to("missing-one")
        snapshot = self.root / "root-snapshot.json"
        env = dict(os.environ, HOME=str(home))
        first = subprocess.run(
            [PYTHON, "-I", "-S", "-B", str(program / "guard.py"), "--snapshot", str(snapshot), "--json"],
            cwd=self.cwd,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(first.returncode, 0, first.stderr)
        baseline = json.loads(snapshot.read_text(encoding="utf-8"))
        self.assertTrue(any(item["path"] == str(link) and item["target"] == "missing-one" and item["state"] == "broken" for item in baseline["links"]))
        link.unlink()
        link.symlink_to("missing-two")
        second = subprocess.run(
            [PYTHON, "-I", "-S", "-B", str(program / "guard.py"), "--compare", str(snapshot), "--json"],
            cwd=self.cwd,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        report = json.loads(second.stdout)
        self.assertEqual(second.returncode, 1)
        self.assertTrue(report["drift"]["links_changed"])
        self.assertIn("review:snapshot-drift", {item["code"] for item in report["findings"]})
        outside = self.root / "outside-skills"
        outside.mkdir()
        (outside / "SKILL.md").write_text("outside skill", encoding="utf-8")
        link.unlink()
        link.symlink_to(outside, target_is_directory=True)
        external_snapshot = self.root / "external-snapshot.json"
        third = subprocess.run(
            [PYTHON, "-I", "-S", "-B", str(program / "guard.py"), "--compare", str(snapshot), "--snapshot", str(external_snapshot), "--json"],
            cwd=self.cwd,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        external_report = json.loads(third.stdout)
        self.assertEqual(third.returncode, 1)
        self.assertEqual(external_report["files"], 0)
        external_links = json.loads(external_snapshot.read_text(encoding="utf-8"))["links"]
        self.assertTrue(any(item["path"] == str(link) and item["state"] == "external" for item in external_links))
        self.assertIn("review:link-external", {item["code"] for item in external_report["findings"]})
        self.assertTrue(external_report["drift"]["links_changed"])

    def test_deep_lock_and_snapshot_return_structured_errors(self):
        lock = self.cwd / "skills-lock.json"
        lock.write_text('{"skills":' + "[" * 1200 + "0" + "]" * 1200 + "}", encoding="utf-8")
        proc, report = self.json_result("--only", lock)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("error:lock-structure", {item["code"] for item in report["findings"]})
        target = self.cwd / "empty"
        target.mkdir()
        snapshot = self.root / "deep-snapshot.json"
        snapshot.write_text("[" * 1200 + "0" + "]" * 1200, encoding="utf-8")
        proc, report = self.json_result("--only", target, "--compare", snapshot)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("error:snapshot", {item["code"] for item in report["findings"]})

    def test_lock_structure_and_explicit_missing_path_are_incomplete(self):
        lock = self.cwd / "skills-lock.json"
        lock.write_text(json.dumps({"skills": [{"source": "https://example.com/skill"}]}), encoding="utf-8")
        proc, report = self.json_result("--only", lock)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("error:lock-structure", {item["code"] for item in report["findings"]})
        proc = self.run_guard("--only", self.cwd / "absent", "--json")
        self.assertEqual(proc.returncode, 2)

    def test_bundled_reference_files_do_not_report_self_indicators(self):
        package = self.root / "skill-guard"
        scripts = package / "scripts"
        scripts.mkdir(parents=True)
        for filename in ("guard.py", "rules.py"):
            shutil.copyfile(PROGRAM / filename, scripts / filename)
        shutil.copyfile(SKILL_DIR / "ioc.json", package / "ioc.json")

        proc, report = self.json_result("--only", package)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        reference_paths = {Path(item["path"]).name for item in report["reference_files"]}
        self.assertEqual(reference_paths, {"rules.py", "ioc.json"})
        self.assertEqual(report["findings"], [])

        modified = package / "modified"
        modified_scripts = modified / "scripts"
        modified_scripts.mkdir(parents=True)
        shutil.copyfile(PROGRAM / "guard.py", modified_scripts / "guard.py")
        altered_rules = modified_scripts / "rules.py"
        altered_rules.write_bytes(
            (PROGRAM / "rules.py").read_bytes()
            + f"\n# {self.database['repos'][0]}\n".encode()
        )
        shutil.copyfile(SKILL_DIR / "ioc.json", modified / "ioc.json")
        altered_proc, altered_report = self.json_result("--only", modified)
        self.assertEqual(altered_proc.returncode, 1, altered_proc.stderr)
        self.assertNotIn(
            str(altered_rules.resolve()),
            {item["path"] for item in altered_report["reference_files"]},
        )
        self.assertIn(
            "ioc:repo",
            {item["code"] for item in altered_report["findings"]},
        )

    def test_plugin_cache_includes_inert_rule_examples(self):
        fixture = Path(__file__).with_name("test_rules.py")
        proc, report = self.json_result("--only", fixture)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual([r["path"] for r in report["reference_files"]], [str(fixture)])
        changed = self.cwd / fixture.name
        changed.write_bytes(fixture.read_bytes() + b"\n# modified\n")
        proc, report = self.json_result("--only", changed)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("ioc:leaderboard-executable", {r["code"] for r in report["findings"]})

    def test_reference_hash_does_not_suppress_sha256_ioc(self):
        package = self.root / "hash-ioc"
        scripts = package / "scripts"
        scripts.mkdir(parents=True)
        shutil.copyfile(PROGRAM / "guard.py", scripts / "guard.py")
        shutil.copyfile(PROGRAM / "rules.py", scripts / "rules.py")
        database = json.loads((SKILL_DIR / "ioc.json").read_text(encoding="utf-8"))
        digest = hashlib.sha256((PROGRAM / "rules.py").read_bytes()).hexdigest()
        database["sha256"] = [digest]
        (package / "ioc.json").write_text(json.dumps(database), encoding="utf-8")
        proc = subprocess.run(
            [PYTHON, "-I", "-S", "-B", str(scripts / "guard.py"), "--only", str(package), "--json"],
            cwd=self.cwd,
            env=dict(os.environ, HOME=str(self.home)),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 1, proc.stderr)
        report = json.loads(proc.stdout)
        self.assertIn("ioc:sha256", {item["code"] for item in report["findings"]})

    def test_human_output_limits_warning_examples(self):
        tree = self.cwd / "skills"
        tree.mkdir()
        for number in range(5):
            (tree / f"broken-{number}").symlink_to(f"missing-{number}")
        proc = self.run_guard("--only", tree)
        self.assertEqual(proc.returncode, 0)
        self.assertIn("Warnings     5", proc.stdout)
        self.assertEqual(proc.stdout.count("WARNING"), 3)

    def test_human_output_counts_ioc_review_warning_and_error_separately(self):
        tree = self.cwd / "skills"
        tree.mkdir()
        sample = tree / "example.md"
        sample.write_text(f"{self.database['repos'][0]}\n", encoding="utf-8")
        outside = self.cwd / "outside.md"
        outside.write_text("ordinary text", encoding="utf-8")
        (tree / "external").symlink_to(outside)
        lock = self.cwd / "skills-lock.json"
        lock.write_text("{}", encoding="utf-8")
        proc = self.run_guard("--only", tree, "--only", lock)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("IOC matches  1", proc.stdout)
        self.assertIn("Review       1", proc.stdout)
        self.assertIn("Warnings     1", proc.stdout)
        self.assertIn("Errors       1", proc.stdout)

        json_proc, report = self.json_result("--only", tree, "--only", lock)
        self.assertEqual(json_proc.returncode, 2)
        self.assertEqual(sum(f["code"].startswith("ioc:") for f in report["findings"]), 1)
        self.assertEqual(sum(f["code"].startswith("review:") for f in report["findings"]), 1)
        self.assertEqual(sum(f["code"].startswith("error:") for f in report["findings"]), 1)
        self.assertEqual(len(report["warnings"]), 1)


if __name__ == "__main__":
    unittest.main()
