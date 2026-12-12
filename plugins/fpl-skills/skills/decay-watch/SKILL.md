---
name: decay-watch
description: |
  Scan active ADR artifacts for fired Revisit Triggers (Evidence Decay), malformed syntax, and legacy sections. Use weekly for a full report; the independent SessionStart reminder hook runs its own limited scan.

  Triggers: "decay watch", "/decay-watch", "проверь триггеры пересмотра", "stale ADR", "revisit trigger check", "evidence decay scan"
origin: forgeplan
---

# /decay-watch — Revisit Trigger scanner

You scan all active ADR artifacts in the project's forgeplan workspace, parse their `Revisit Trigger` / `Compliance` sections, and report which triggers have fired.

## When to invoke

- **SessionStart** — `decay-reminder.sh` runs its own limited scan; run this skill directly for the full multi-source report.
- **Weekly** — user-initiated review.
- **Before merging a PR that touches an active ADR** — manual safety check.
- **Before activating a new ADR that supersedes an old one** — confirm the supersede is actually triggered.

## Procedure

### Step 1 — Enumerate active ADRs

```python
adrs = forgeplan_list(kind="adr", status="active")
```

For each ADR, fetch the full body by its source-qualified `canonical_key` when available. Use a display `id` only when it is unambiguous in the selected workspace:

```python
if adr.canonical_key is present:
    adr_key = adr.canonical_key
else:
    confirm adr.id is unique in this workspace before using it
adr_body = forgeplan_get(id=adr_key)
```

### Step 2 — Parse Revisit Trigger / Compliance section

Inspect only the `Revisit Trigger`, `Revisit Triggers`, or `Compliance` section, matching the heading names case-insensitively and excluding fenced examples and inline code spans. A literal `**Type**:` inside inline code is an explanation, not a trigger attempt. New ADRs use this canonical checkbox-line shape:

```
## Revisit Trigger (Evidence Decay) — MUST
Re-open this ADR when ANY of the triggers below fires.
- [ ] **Type**: date — <YYYY-MM-DD> <clear date-trigger condition>
- [ ] **Type**: metric — <clear measurable condition and context>
- [ ] **Type**: event — <clear event condition>
```

These are format placeholders, not parseable trigger entries; replace them before applying them to an ADR.

The full-template heading `## Compliance / Revisit Trigger — MUST` is also supported. A trigger line has a checkbox (`[ ]` or `[x]`), `**Type**:`, one of `date`, `metric`, or `event`, an em dash (`—`), en dash (`–`), or hyphen (`-`), and a nonempty single-line description. New date descriptions begin with a real ISO calendar date (`YYYY-MM-DD`); a due date on or before the scan date is DATE-FIRED. In an existing ADR, accept the leading ISO date both plain and Markdown-bolded (`**YYYY-MM-DD**`). Relative dates, invalid calendar dates, and missing dates on a date trigger are MALFORMED. Do not interpret non-ISO dates as pending.

Classify the trigger policy separately from trigger syntax:
- New ADRs produced from the canonical templates use **ANY**: one fired trigger is sufficient to require reopening and blocks reliance.
- For an existing ADR with an explicit **ALL** policy, preserve ALL: reopening and blocking reliance apply only after every listed trigger has fired. Individual fired triggers are still reported, but do not alone block reliance under ALL.
- An existing ADR with no explicit policy or conflicting/ambiguous policy requires **REVIEW-REQUIRED**. Do not infer a policy or rewrite the ADR.

A trigger table, or any attempted trigger row outside inline code spans that fails the checkbox-line shape, is **MALFORMED** (not legacy). This includes a malformed checkbox row even when `**Type**:` is missing, and trigger-table rows even if the opening `|` is missing. Report the ADR line number and a short repair tip. Do not count explanatory prose, fenced examples, or inline-code mentions of `**Type**:` as trigger attempts. Prose-only trigger wording with no attempted row or trigger table is **LEGACY-FORMAT**, for manual review. A mixture of valid entries and any malformed attempt is MALFORMED; do not silently ignore the bad entry.

### Step 2b — Scan NOTE-013 deferred items (Sprint Z5 PRD-056)

NOTE-013 «Deferred items tracker» is the central catalog of all deferred / pending work. Each row uses parseable syntax similar to ADR triggers but with `**Kind**:` instead of `**Type**:` (4 kinds: `issue` / `metric` / `date` / `event`).

```python
note_body = forgeplan_get(id="NOTE-013")
```

Parse with regex: `^- \[([ x])\] \*\*Kind\*\*:\s*(issue|metric|date|event)\s*[—\-]\s*(.+)$` (note `Kind` not `Type`; same dash tolerance as ADR triggers).

**`Kind: finding` is a SEPARATE machine track — do NOT fold it into human deferrals.** The NOTE-013 `## Machine findings (auto-tracked)` section (RFC-019 / RFC-020) holds machine-generated anomaly findings written by `/forge-insight` and acted on by `/forge-heal`. The human-deferral regex above deliberately does NOT match `finding`, so those rows are excluded from human-deferral counts and never fire a human revisit trigger. When surfacing NOTE-013 state, report them on their own line — `machine findings: N open (owned by /forge-heal)` — not folded into the human deferral total. They self-clean (auto-close on the next `/forge-insight` pass), so a churning count is expected and is not a human-action signal. (RFC-019 R-8 / RFC-020 scanner follow-up.)

For each row:
- `[x]` → CLOSED (deferred item resolved, archived)
- `[ ]` AND `kind=date` AND past ISO date → DATE-FIRED
- `[ ]` AND `kind=issue` AND issue URL present → check via `gh issue view <number> --json state`; if state=CLOSED → ISSUE-FIRED
- `[ ]` AND `kind=metric` or `event` → PENDING (cannot auto-verify)

### Step 2c — Run check-issue scripts (Sprint Z5 PRD-056)

For each script in `scripts/check-issue-*.sh`:

```bash
bash scripts/check-issue-NNN-status.sh
```

Parse output `state=OPEN|CLOSED`. If CLOSED — surface alert + point to corresponding `docs/POST-NNN-ACTIONS.md` checklist if present.

### Step 2d — ADR line-count check (Sprint Z5 PRD-056 — closes audit Finding #4)

For each active ADR, check body length vs template threshold:

```python
adr_body = forgeplan_get(id=adr.id).body
line_count = adr_body.count('\n') + 1
# Detect template by header presence:
#   Light ADR — body starts with "# ADR-NNN: <title>" + has "## Revisit Trigger (Evidence Decay)"
#   Full ADR — body has "## Compliance / Revisit Trigger" + "## Decision drivers" + "## Considered options"
if is_light_adr(adr_body) and line_count > 400:
    surface LINE-LIMIT-EXCEEDED — recommend either: (a) split into smaller decisions, or (b) migrate to adr-full template
```

Full ADRs have no hard limit (typical 800-2000 lines) — only warn if exceeds 3000 (likely scope creep).

### Step 2e — Supersede chain delta-spec verification (Sprint Z8 PRD-058)

Enumerate all active artifacts that have a `supersedes` link to another artifact. For each,
verify the body contains the mandatory OpenSpec delta-spec sections.

```python
# Fetch all active artifacts and filter those with supersedes links
active_artifacts = forgeplan_list(status="active")
for artifact in active_artifacts:
    artifact_key = artifact.canonical_key if present
    if artifact_key is absent:
        confirm artifact.id is unique in this workspace before using it
    details = forgeplan_get(id=artifact_key)
    has_supersedes_link = any(
        link.relation == "supersedes"
        for link in details.get("dependency_links", [])
    )
    if not has_supersedes_link:
        continue

    body = details.get("body", "")
    delta_markers = (
        "## Delta-spec",
        "### ADDED",
        "### MODIFIED",
        "### REMOVED",
        "### UNCHANGED",
    )
    has_delta_section = any(marker in body for marker in delta_markers)

    # Classify
    if has_delta_section:
        classification = "HAS-DELTA"        # delta-spec present — compliant
    else:
        # Determine if pre-Z8 or Z8+ by checking creation date
        created = details.get("created_at") or details.get("created") or ""
        if created >= "2026-05-25":         # Z8 epoch: Sprint Z8 PRD-058 shipped
            classification = "NO-DELTA-WHEN-REQUIRED"   # Z8+ supersede missing delta → BLOCKER
        else:
            classification = "MISSING-DELTA"            # pre-Z8 supersede → backward-compat warning
```

Classifications:

| Classification | Meaning | Action |
|---|---|---|
| **HAS-DELTA** | `## Delta-spec` or any one of the four delta subsection headings is present | Compliant — no action |
| **MISSING-DELTA** | Supersede created before Z8 (pre-2026-05-25), no delta-spec indicator | CONCERNS — backward-compatible warning; recommend adding delta retrospectively |
| **NO-DELTA-WHEN-REQUIRED** | Supersede created Z8+ (on/after 2026-05-25), no delta-spec indicator | BLOCKER — Guardian applies this severity; do not rely on the supersede until repaired and reviewed |

**Note**: pre-Z8 supersedes without delta-spec indicators are CONCERNS, not blockers, to preserve
backward compatibility. The discipline is **mandatory for new supersedes from Sprint Z8 onward**.

### Step 2f — Evidence-decay impact on scores (marketplace#263)

The name-twin tool this skill never called: `forgeplan_decay` (MCP; the CLI form `forgeplan decay`
exists but prints nothing usable) lists artifacts whose R_eff has degraded because linked evidence
expired — current vs fresh score, per artifact. It answers the question the revisit-trigger scan
cannot: not "which decisions asked to be re-checked" but "which scores already rotted".

**Cost warning, measured 2026-09-04: >2 minutes on a 385-artifact graph.** It walks scores for the
whole workspace. Run it, but run it LAST, and if this invocation is time-boxed say "decay impact
not measured this pass" rather than skipping silently. Report its rows in the same table as the
trigger findings, tagged `decay`.

### Step 3 — Classify findings and determine reliance

For each valid trigger, report `[x]` as FIRED, a due ISO date on or before the scan date as DATE-FIRED, and unchecked metric/event conditions as PENDING (human verification needed). Under ANY, any FIRED or DATE-FIRED result blocks reliance; under explicit ALL, only when every listed trigger has fired. A single fired trigger among several under ALL is reported but does not yet block reliance. Do not automatically supersede or mutate ADRs.

Classify the section as **MALFORMED** if it contains an attempted trigger entry or trigger table that does not conform, even when other entries parse. Report the ADR ID, physical line number, malformed text summary, and a concise repair tip (for example, replace the table row with `- [ ] **Type**: event — <clear condition>`). Use **LEGACY-FORMAT** only for prose-only trigger wording without attempted syntax or a trigger table; require manual review. If the policy cannot be established unambiguously, report **REVIEW-REQUIRED** and do not assume ANY or ALL.

### Step 4 — Output structured report

The SessionStart `decay-reminder.sh` hook does **not** invoke this skill. It runs its own limited scan and emits one alert for each individually observed fired trigger (including a fired condition under an explicit ALL policy), plus its own malformed/legacy/ambiguous-policy and NOTE-013 findings where detected. Those hook alerts report observations only; they do not calculate the ADR's ANY/ALL reliance verdict. The hook's final line directs users to `/decay-watch` for the full report.

When `/decay-watch` is requested directly, report the full multi-source findings below, including the policy outcome separately from every individual fired condition. A condition-level FIRED/DATE-FIRED observation is distinct from whether the ADR's ANY/ALL policy is satisfied. Do not edit or automatically supersede ADRs.

When invoked directly by user — output full multi-source report:

```markdown
## Decay Watch Report

### 1. ADR Revisit Triggers

#### FIRED / DATE-FIRED (individual trigger observations)
- **ADR-XXX**: <title> — <trigger description>; policy ANY; blocks reliance
- **ADR-YYY**: <title> — <trigger description>; policy ALL; other listed triggers remain pending, so this individual firing does not yet block reliance

#### PENDING VERIFICATION
- **ADR-ZZZ**: <title> — needs human check

#### LEGACY FORMAT (prose-only)
- **ADR-AAA**: no attempted trigger syntax or trigger table — manual review; do not infer ANY/ALL

#### MALFORMED
- **ADR-BBB line 123**: trigger table/attempted trigger syntax is not parseable — replace with a checkbox line using a supported type, dash, and nonempty description; date needs a valid ISO calendar date

#### REVIEW REQUIRED
- **ADR-CCC**: trigger-combination policy absent or ambiguous — manual review; do not infer ANY/ALL

### 2. NOTE-013 Deferred items (Sprint Z5)

#### FIRED — deferred item trigger reached
- **DEFER-NNN**: <description from NOTE-013 row>
  - Source: <url or path>
  - Action: open corresponding follow-up plan (e.g., POST-NNN-ACTIONS.md)

#### PENDING — needs human / time / external event
- Count: N (full list available in NOTE-013)

### 3. Upstream issue check-scripts

#### CLOSED upstream — action checklist ready
- **forgeplan#NNN**: closed YYYY-MM-DD — run `docs/POST-NNN-ACTIONS.md`

### 4. ADR line-count violations (Sprint Z5)

- **ADR-XXX (light)**: 432 lines — exceeds 400 limit
  - Recommend: split into 2 light ADRs, OR migrate to adr-full template

### 5. Supersede chain delta-spec (Sprint Z8)

#### NO-DELTA-WHEN-REQUIRED (Z8+ supersede — BLOCKER)
- **ADR-XXX**: supersedes ADR-YYY — created YYYY-MM-DD — missing required delta-spec sections
  - Action: repair using `templates/adr-supersede.md`, then obtain independent review before reliance

#### MISSING-DELTA (pre-Z8 supersede — CONCERNS)
- **ADR-AAA**: supersedes ADR-BBB — pre-Sprint-Z8 artifact — no delta-spec (CONCERNS; backward-compatible)
  - Recommend: add delta retrospectively when the ADR is next touched

#### HAS-DELTA (compliant)
- Count: N — all delta-specs present

### SUMMARY

- Total active ADRs: N (M light / K full)
- ADR triggers: N fired / N pending / N legacy / N malformed / N policy reviews
- NOTE-013 deferred: N total / N fired / N pending
- Upstream issues: N watched / N newly CLOSED
- Line-count violations: N
- Supersede chain delta-spec: N HAS-DELTA / N MISSING-DELTA (pre-Z8) / N NO-DELTA-WHEN-REQUIRED (Z8+)
```

## Hard rules

1. **Never auto-supersede an ADR.** Decay watch detects; orchestrator / user decides. Auto-action on Evidence Decay risks losing context.
2. **Never modify an ADR body.** Read-only skill.
3. **Date triggers must contain a real ISO calendar date** (`YYYY-MM-DD`); existing ADRs may bold that leading date. A missing or invalid calendar date is MALFORMED. A valid due date on or before the scan date is DATE-FIRED.
4. **Keep legacy distinct from malformed.** Prose-only sections require manual review as LEGACY-FORMAT; attempted but unparseable syntax or trigger tables are MALFORMED with line number and repair tip.
5. **Honor explicit policy.** ANY and ALL are not interchangeable. Existing explicit ALL stays ALL; absent or ambiguous policy is REVIEW-REQUIRED. Do not rewrite an existing ADR.
6. **The SessionStart hook is independent of this skill.** Its scan must remain silent when no supported finding exists and reports individual observations; it does not calculate the skill's ANY/ALL reliance verdict.

## What this skill does NOT do

- Does NOT supersede ADRs automatically (manual decision).
- Does NOT modify ADR bodies (no `[x]` marking on behalf of user).
- Does NOT enforce blocker behaviour — that's guardian agent Step 4b.
- Does NOT verify metrics (would need to know prod metrics, out of scope).

## Integration points

- **decay-reminder.sh hook** (`hooks/scripts/decay-reminder.sh`) — runs its own limited SessionStart scan; it does not call this skill or render ANY/ALL policy verdicts. It emits individual fired-condition observations and its supported malformed/legacy/ambiguous-policy, NOTE-013, and supersede-chain alerts. Use `/decay-watch` for the full classification and policy outcome.
- **guardian agent Step 4b** — uses the same syntax classifications and derives blocking from the linked ADR's applicable ANY/ALL policy. Under ALL, an individual fired condition is not by itself a BLOCKER; prose-only legacy or ambiguous policy is CONCERNS. Also checks NOTE-013 for related deferred items.
- **NOTE-013** (Sprint Z5 PRD-056) — central deferred catalog; Step 2b reads it.
- **`scripts/check-issue-*.sh`** — Sprint Z2/Z5 per-issue monitor scripts; Step 2c invokes them.
- **`/forge-cycle`** — could optionally call before phase advance (not in Sprint Z2 scope).

## References

- PRD-053 (Sprint Z2 scope — this skill's original introduction)
- PRD-056 (Sprint Z5) — 4-source extension (NOTE-013 / check-issue scripts / line-count)
- PRD-058 (Sprint Z8) — Step 2e supersede chain delta-spec verification
- PRD-052 / Sprint Z1 — ADR templates with parseable Revisit Trigger
- Marketplace issue #269 — prevention context for malformed-trigger detection; ADR-023 and ADR-024 are illustrative examples only, not additional format or policy authorities
- guardian agent (`plugins/agents-pro/agents/guardian.md`) Step 4b
- ADR-006 — example with full Compliance section (currently pre-Sprint-Z2 format, will be migrated when revisited)
- EPIC-001 S12 OpenSpec layer — authority for delta-spec discipline
