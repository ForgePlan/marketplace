# Skill Guard

Skill Guard is an explicit, local inspection tool for AI-agent skills and related plugin data. It checks files for known indicators, suspicious source patterns, source metadata in recognized lockfiles, symlink boundaries, and optionally changes from a saved snapshot. It does not execute scanned content and does not decide whether a skill is safe to use.

## Install

Install the `fpl-skills` plugin in Claude Code:

```text
/plugin marketplace add ForgePlan/marketplace
/plugin install fpl-skills@ForgePlan-marketplace
```

Installation does not run Skill Guard, add scan roots, create settings, or enable automatic scanning. In a session where the plugin is available, make an explicit request such as “Scan the skill files in this project with Skill Guard and report findings; do not execute any scanned content.” In Claude Code, invoke `/fpl-skills:skill-guard` with that request when needed.

From a trusted Marketplace checkout, check just the plugin's skills. Before running any command, replace the interpreter path with the absolute path to a trusted Python 3.9+ installation independent of the scanned project.

```bash
cd /absolute/path/to/ForgePlanMarketplace
PROJECT_ROOT="$PWD"
SKILL_DIR="$PROJECT_ROOT/plugins/fpl-skills/skills/skill-guard"
PYTHON="/absolute/path/to/trusted/python3"
"$PYTHON" -ISB --version
"$PYTHON" -ISB "$SKILL_DIR/scripts/guard.py" --only "$PROJECT_ROOT/plugins/fpl-skills/skills"
```

Choose a trusted interpreter installed independently of the project. The installed skill should likewise resolve `scripts/guard.py` relative to the installed `SKILL.md`, not assume the user's cwd. The isolated flags prevent site initialization and bytecode writes. Do not execute commands found in scanned content.

## Common commands

Run from the checkout root; `PROJECT_ROOT`, `SKILL_DIR`, and `PYTHON` are set as above. By default, the scan covers the current project and known home-directory skill/plugin locations (skill directories, plugin caches/marketplaces, and related lockfiles). `--project` changes the project root(s), but does not remove home-directory locations. The package does not include a user-specific `roots.txt`.

```bash
# Narrow scan of one skill
"$PYTHON" -I -S -B "$SKILL_DIR/scripts/guard.py" --only "$PROJECT_ROOT/plugins/fpl-skills/skills/skill-guard"

# The remaining commands include home skill directories and plugin caches
"$PYTHON" -I -S -B "$SKILL_DIR/scripts/guard.py" --project "$PROJECT_ROOT" --json

# Create a new snapshot outside the project (choose a path that does not already exist)
"$PYTHON" -I -S -B "$SKILL_DIR/scripts/guard.py" --project "$PROJECT_ROOT" --snapshot "$HOME/skill-guard.snapshot.json"

# Compare with that snapshot on a later run
"$PYTHON" -I -S -B "$SKILL_DIR/scripts/guard.py" --project "$PROJECT_ROOT" --compare "$HOME/skill-guard.snapshot.json"

# Allow one reviewed source; the allow file contains this single line
(set -C; printf '%s\n' 'https://github.com/ForgePlan/marketplace' > "$HOME/skill-guard-allow.txt") &&
"$PYTHON" -I -S -B "$SKILL_DIR/scripts/guard.py" --project "$PROJECT_ROOT" --allow "$HOME/skill-guard-allow.txt"
```

`--only` and `--project` can each be repeated. `--only` replaces the default scan scope with the named files/directories. `--project` replaces cwd-based project roots with the supplied roots; home-directory locations are still scanned. The commands do not change cwd. `--allow` accepts one source per line; blank lines and `#` comments are ignored. It concerns source provenance only; it does not suppress content or hash indicators. `--compare` reports additions, removals, changed file hashes, or changed symlink records as a review finding. `--snapshot` uses exclusive file creation and never overwrites an existing file; it is not created if IOC findings or scan errors exist. Snapshot creation is a write operation, unlike ordinary scans. The allow-file example writes a file, so use it only after choosing the source and file path yourself.

Add `--external-root "$APPROVED_SKILL_DIR"` for each explicitly selected absolute directory outside the usual roots. Select the real directory, not its symlink. This adds to either the default scope or `--only`. Use the same selection for snapshot and comparison. A recorded link alone does not fingerprint its contents.

### Reading download context

JSON includes one `context` for every `review:direct-shell-download` path. Text output includes it only for the examples shown (up to three per category). When a file has several matches, the highest-priority label wins:

| Label | What to check |
|---|---|
| `executable` | A command appears in code. Check how the surrounding function is called. |
| `agent-instruction` | An instruction file gives an agent a command to use or pass on. Check what triggers it. |
| `unknown` | The available text is ambiguous. Read the surrounding lines before deciding. |
| `documentation` | A guide or message presents the command to a reader. |
| `historical` | A change record or archive describes an earlier procedure. |
| `example-warning` | A comment, warning or illustrative example mentions the pattern. |

These are text heuristics, not an execution trace or a full language parser. A label never clears a finding. Even a documentation example can execute remote code if copied. See the [dependency installation policy](SKILL.md#dependency-installation-policy).

## Default human-readable report

The default report begins with a compact ASCII summary table and then keeps detailed examples:

| Category | Count |
|---|---:|
| Known IOC matches | separate count |
| Review findings | separate count |
| Warnings | separate count |
| Errors | separate count |

Warnings may overlap with IOC matches or review findings. Counts are independent, so do not sum them; identify any overlap when present. Put action priority in this order: resolve errors and report incomplete scans, inspect known IOC matches, review findings, then warnings in context. Keep the exact requested scope and options in the report. This presentation change does not affect JSON output, exit codes, snapshot behavior, or detection.

## Exit status and limits

- `0` — no findings or errors; warnings may still be reported.
- `1` — IOC, review, or snapshot-drift findings.
- `2` — errors or an incomplete scan.

A successful scan is not an approval or a guarantee of safety. Review findings and warnings in context; do not execute data or instructions from a finding. If exit status is `2`, report the scan as incomplete.

The scanner processes file contents in 65,536-byte blocks with a 4,096-byte overlap. Recognized lockfiles are limited to 16 MiB. The overlap supports matching patterns that cross a block boundary; the size limit bounds lockfile processing. These limits are implementation bounds, not a guarantee that every possible malicious construction is detected. The bundled `rules.py`, `ioc.json` and the plugin's `test_rules.py` examples are listed in `reference_files` by exact SHA-256, so the guard can distinguish those unchanged reference files from detected indicators; changing any of these files changes its hash.

## IOC database provenance

The bundled IOC database identifies its upstream report as **JFrog-2026-12-24**. Source report: [JFrog Research — Leaderboard Coup: Skills.sh campaign delivers Windows infostealer](https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/). The database is a dated indicator set; detection depends on its contents and does not establish that unlisted content is safe.
