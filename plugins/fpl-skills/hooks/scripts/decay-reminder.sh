#!/usr/bin/env bash
# decay-reminder.sh — SessionStart hook for ADR Revisit Trigger surveillance.
#
# Authored Sprint Z2 (PRD-053) as part of Evidence Decay enforcement.
# Runs at every SessionStart and never blocks it. Reports fired-condition
# observations and trigger-format findings; it does not decide ADR activation.
# The alert points the user to /decay-watch for the full report.
#
# Exit codes:
#   0  — always (we never block SessionStart)
#
# Output (stdout):
#   silent if no trigger observations or format findings exist
#   one alert per fired condition, malformed row, legacy section, or ambiguity
#   final "Run /decay-watch for the full report." when findings exist

set -uo pipefail

# Check forgeplan CLI presence — silent skip if not installed
if ! command -v forgeplan >/dev/null 2>&1; then
    exit 0
fi

# Check we're in a forgeplan workspace — silent skip if not
if [ ! -d ".forgeplan" ]; then
    exit 0
fi

# Parse CLI responses in one Python pass so a failed list call cannot hide
# NOTE-013 findings or prevent the filesystem-only Layer 3 scan below.
python3 - <<'PYEOF' || echo "ADR scan partial: trigger scan unavailable; run /decay-watch."
import json
import re
import subprocess
from datetime import datetime, date
from time import monotonic

# SessionStart allows five seconds total. Reserve time for Python startup,
# flushing findings and the independent filesystem scan.
deadline = monotonic() + 3.5

fired_lines = []
partial_scan = False


def mark_partial():
    global partial_scan
    if not partial_scan:
        fired_lines.append("⚠️ ADR scan partial: timeout, unavailable command or invalid response")
        partial_scan = True


def read_json(args, *, optional=False):
    remaining = deadline - monotonic()
    if remaining <= 0:
        mark_partial()
        return None
    try:
        proc = subprocess.run(args, capture_output=True, text=True, timeout=remaining)
        if proc.returncode:
            if not optional:
                mark_partial()
            return None
        return json.loads(proc.stdout)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        mark_partial()
        return None


adrs = read_json(["forgeplan", "list", "--type", "adr", "--status", "active", "--json"])
if isinstance(adrs, dict):
    adrs = adrs.get("artifacts")
if not isinstance(adrs, list):
    mark_partial()
    adrs = []

SECTION_RE = re.compile(
    r"^#{1,6}\s+(?:revisit\s+triggers?\b|compliance(?:\s*$|\s*[/—–-]))",
    re.I,
)
HEADING_RE = re.compile(r"^(#{1,6})\s+")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
CANONICAL_TRIGGER_RE = re.compile(
    r"^\s*-\s+\[([ xX])\]\s+\*\*Type\*\*:\s*(date|metric|event)\s*[-—–]\s*(.*?)\s*$",
    re.I,
)
ATTEMPT_RE = re.compile(r"^\s*(?:(?:[-*+]|\d+\.)\s*)?(?:\[[^\]]*\]\s*)?\*\*Type\*\*(?:\s*:|\s+|$)", re.I)
CHECKBOX_TRIGGER_RE = re.compile(
    r"^\s*(?:[-*+]\s*)?\[[^\]]*\]\s*(?:\*\*)?(?:type|trigger|date|metric|event)\b",
    re.I,
)
POLICY_RE = re.compile(
    r"\b(?:when|if)\s+\*{0,2}(ANY|ALL)\*{0,2}\s+"
    r"(?:(?:of\s+)?(?:the\s+)?(?:parseable\s+)?(?:unchecked\s+)?triggers?\b|"
    r"of\s+the\s+following\s+conditions\s+(?:are\s+)?(?:true|met)\b)",
    re.I,
)
INLINE_CODE_RE = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)")
TABLE_CELL_RE = re.compile(
    r"(?:^|\|)\s*(?:\*\*)?(?:type|triggers?|date|metric|event)(?:\*\*)?\s*(?:\||$)",
    re.I,
)
ISO_DATE_RE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")
NOTE_DEFER_RE = re.compile(
    r'^- \[([ x])\] \*\*Kind\*\*:\s*(issue|metric|date|event)\s*[—\-]\s*(.+)$',
    re.MULTILINE,
)
ISSUE_NUM_RE = re.compile(r"(?:forgeplan)?#(\d+)")
today = date.today()


def trigger_report(adr_id, body):
    sections = []
    current = None
    fence = None
    for number, line in enumerate(body.splitlines(), 1):
        fence_match = FENCE_RE.match(line)
        if fence is not None:
            if (
                fence_match
                and fence_match.group(1)[0] == fence[0]
                and len(fence_match.group(1)) >= fence[1]
            ):
                fence = None
            continue
        if fence_match:
            fence = (fence_match.group(1)[0], len(fence_match.group(1)))
            continue

        heading = HEADING_RE.match(line)
        if heading:
            level = len(heading.group(1))
            if current and level <= current[2]:
                sections.append(current)
                current = None
            if current is None and SECTION_RE.match(line):
                current = (number, [], level)
            elif current is not None:
                current[1].append((number, line))
        elif current is not None:
            current[1].append((number, line))
    if current is not None:
        sections.append(current)

    for heading_line, section_lines, _section_level in sections:
        visible_lines = [(number, line, INLINE_CODE_RE.sub("", line))
                         for number, line in section_lines]
        policy_words = {
            match.group(1).upper()
            for _, _, text in visible_lines
            if not ATTEMPT_RE.match(text) and not CHECKBOX_TRIGGER_RE.match(text)
            and "|" not in text
            for match in POLICY_RE.finditer(text)
        }
        if len(policy_words) > 1:
            fired_lines.append(
                f"⚠️ {adr_id} trigger semantics ambiguous at line {heading_line}: "
                "both ANY and ALL are stated; review the ADR"
            )
        semantics_missing = not policy_words
        parsed = []
        malformed = []
        for line_number, line, visible_line in visible_lines:
            table_attempt = "|" in visible_line and TABLE_CELL_RE.search(visible_line)
            checkbox_attempt = CHECKBOX_TRIGGER_RE.match(visible_line)
            if not ATTEMPT_RE.match(visible_line) and not checkbox_attempt and not table_attempt:
                continue
            match = CANONICAL_TRIGGER_RE.match(line)
            if not match:
                reason = "malformed trigger syntax"
                label_before_dash = re.match(
                    r"^\s*-\s+\[[ xX]\]\s+\*\*Type\*\*:\s*(?:date|metric|event)\s+\([^)]+\)\s*[-—–]",
                    line,
                    re.I,
                )
                if label_before_dash:
                    reason = "label before dash is invalid"
                malformed.append((line_number, reason, table_attempt))
                continue
            checked, kind, desc = match.groups()
            desc = desc.strip()
            if not desc:
                malformed.append((line_number, "missing trigger description", False))
                continue
            trigger_date = None
            if kind.lower() == "date":
                date_match = re.match(
                    r"^(?:\*\*(\d{4}-\d{2}-\d{2})\*\*|(\d{4}-\d{2}-\d{2}))(?=$|\s|[.,;:—–])",
                    desc,
                )
                if not date_match:
                    reason = "date trigger must start with a valid YYYY-MM-DD date"
                    if checked.lower() == "x":
                        reason += "; checked but date is malformed"
                    malformed.append((line_number, reason, False))
                    continue
                try:
                    trigger_date = date.fromisoformat(date_match.group(1) or date_match.group(2))
                except ValueError:
                    reason = "invalid calendar date; use YYYY-MM-DD"
                    if checked.lower() == "x":
                        reason += "; checked but date is malformed"
                    malformed.append((line_number, reason, False))
                    continue
            is_fired = checked.lower() == "x"
            if trigger_date is not None and trigger_date <= today:
                is_fired = True
            parsed.append((line_number, kind.lower(), desc, is_fired, trigger_date))

        for line_number, reason, table_attempt in malformed:
            tip = "repair as `- [ ] **Type**: date|metric|event — description`"
            if table_attempt:
                tip += "; use checkbox rows, not a table"
            if "label before dash" in reason:
                tip += "; place labels after the separator and after the ISO date for date triggers"
            fired_lines.append(
                f"⚠️ {adr_id} MALFORMED trigger at line {line_number}: {reason}; {tip}"
            )
        if not parsed and not malformed:
            if any(text.strip() for _, _, text in visible_lines):
                fired_lines.append(
                    f"⚠️ {adr_id} LEGACY-FORMAT (CONCERNS) at line {heading_line}: "
                    "prose-only trigger section needs manual review"
                )
            continue
        if semantics_missing:
            fired_lines.append(
                f"⚠️ {adr_id} trigger semantics ambiguous at line {heading_line}: "
                "manual review required; do not infer the combination policy"
            )
        if not parsed:
            continue

        fired = [trigger for trigger in parsed if trigger[3]]
        for line_number, kind, desc, is_fired, trigger_date in fired:
            desc_short = desc[:60]
            if trigger_date is not None and trigger_date <= today:
                fired_lines.append(
                    f"🔔 {adr_id} date trigger past due ({trigger_date.isoformat()}) "
                    f"at line {line_number}: {desc_short}"
                )
            elif is_fired:
                fired_lines.append(
                    f"🔔 {adr_id} trigger fired ({kind}) at line {line_number}: {desc_short}"
                )


# Layer 1 — ADR Revisit Triggers (Sprint Z2)
for adr in adrs:
    if monotonic() >= deadline:
        mark_partial()
        break
    if not isinstance(adr, dict):
        mark_partial()
        continue
    adr_id = adr.get("id") or adr.get("id_display")
    adr_key = adr.get("canonical_key") or adr_id
    if not isinstance(adr_key, str) or not adr_key:
        mark_partial()
        continue
    record = read_json(["forgeplan", "get", adr_key, "--json"])
    if isinstance(record, dict) and isinstance(record.get("body"), str):
        trigger_report(adr_id or adr_key, record["body"])
    else:
        mark_partial()

# Layer 2 — NOTE-013 is optional; most workspaces do not have this note.
note = read_json(["forgeplan", "get", "NOTE-013", "--json"], optional=True)
note_body = note.get("body") if isinstance(note, dict) else None
if not isinstance(note_body, str):
    note_body = ""

for match in NOTE_DEFER_RE.finditer(note_body):
    checked, kind, desc = match.groups()
    if checked == 'x':
        continue  # Already closed deferred items — skip
    desc_short = desc.strip()[:70]

    if kind == "date":
        iso_match = ISO_DATE_RE.search(desc)
        if iso_match:
            try:
                trig_date = datetime.strptime(iso_match.group(1), "%Y-%m-%d").date()
                if trig_date <= today:
                    fired_lines.append(f"🔔 NOTE-013 deferred date trigger past due: {desc_short}")
            except ValueError:
                pass
    elif kind == "issue":
        # Check upstream issue state via gh CLI
        issue_match = ISSUE_NUM_RE.search(desc)
        if issue_match:
            issue_num = issue_match.group(1)
            gh_data = read_json(["gh", "issue", "view", issue_num, "--repo", "ForgePlan/forgeplan", "--json", "state"])
            if isinstance(gh_data, dict) and gh_data.get("state") == "CLOSED":
                fired_lines.append(f"🔔 NOTE-013 deferred issue CLOSED — forgeplan#{issue_num}: {desc_short}")

if fired_lines:
    for line in fired_lines:
        print(line)
    print("Run /decay-watch for the full report.")

PYEOF

# ─── Layer 3 (Sprint AA / PRD-070 / G8): supersede chain delta scan ──────────
# For each active ADR with a `supersedes` link, verify the body declares a
# Delta-spec block (## Delta-spec heading OR one of the four sub-section
# headings: ### ADDED / ### MODIFIED / ### REMOVED / ### UNCHANGED).
# Cutoff: only count ADRs created on or after the Sprint Z8 effective date
# (2026-05-25). Pre-Z8 supersedes are warned by /decay-watch but not by this
# hook (back-compat: don't spam every SessionStart for historical decisions).
# Filesystem-only — no forgeplan CLI invocation. Budget: <30ms on 50 ADRs.
#
# Sprint BB Wave 1B (EVID-110/111): replaced per-file grep loop (3-4 forks×N
# files → ~430ms at 50 ADRs) with a single awk pass (~10ms at 50 ADRs, ~45×
# faster). Functional equivalence verified against the previous loop on 5
# synthetic cases + real repo. State is reset per file via FNR==1; the
# previous file's state is "flushed" (evaluated and counted) before reset.
LAYER3_COUNT=0
LAYER3_CUTOFF="2026-05-25"
if [ -d ".forgeplan/adrs" ]; then
    # Use a nullglob-style guard so an empty directory doesn't pass the
    # literal pattern through to awk.
    shopt -s nullglob 2>/dev/null || true
    LAYER3_ADR_FILES=(.forgeplan/adrs/*.md)
    if [ ${#LAYER3_ADR_FILES[@]} -gt 0 ]; then
        LAYER3_COUNT=$(awk -v cutoff="$LAYER3_CUTOFF" '
            function flush(   d) {
                # Evaluate the file we just finished. Same predicate order
                # as the previous shell loop: active status → has supersede
                # → on/after cutoff (created or last_modified_at fallback)
                # → no delta-spec section.
                if (FILENAME_PREV == "") return
                if (!status_active) return
                if (!had_supersede) return
                d = (created_date != "" ? created_date : last_modified_date)
                if (d == "") return
                if (d < cutoff) return
                if (had_delta) return
                violations++
            }
            FNR == 1 {
                flush()
                FILENAME_PREV = FILENAME
                status_active = 0
                had_supersede = 0
                had_delta = 0
                created_date = ""
                last_modified_date = ""
            }
            /^status: active$/ { status_active = 1 }
            /^[[:space:]]+relation: supersedes[[:space:]]*$/ { had_supersede = 1 }
            /^## Supersedes/ { had_supersede = 1 }
            /^## Delta-spec/ { had_delta = 1 }
            /^### ADDED/ { had_delta = 1 }
            /^### MODIFIED/ { had_delta = 1 }
            /^### REMOVED/ { had_delta = 1 }
            /^### UNCHANGED/ { had_delta = 1 }
            /^created(_at)?:/ {
                v = $0
                sub(/^created(_at)?:[[:space:]]*/, "", v)
                gsub(/["[:space:]]/, "", v)
                # YYYY-MM-DD prefix (split on T for ISO timestamps).
                n = split(v, parts, "T")
                created_date = parts[1]
            }
            /^last_modified_at:/ {
                v = $0
                sub(/^last_modified_at:[[:space:]]*/, "", v)
                gsub(/["[:space:]]/, "", v)
                n = split(v, parts, "T")
                last_modified_date = parts[1]
            }
            END {
                flush()
                print violations + 0
            }
        ' "${LAYER3_ADR_FILES[@]}" 2>/dev/null)
        # Defensive: if awk failed for any reason, fall back to 0 (silent,
        # don't break SessionStart on a parsing edge case).
        [ -z "$LAYER3_COUNT" ] && LAYER3_COUNT=0
    fi
fi

if [ "$LAYER3_COUNT" -gt 0 ]; then
    echo "🔔 $LAYER3_COUNT supersede ADR(s) missing ## Delta-spec section (Sprint Z8 / PRD-058)"
    echo "Run /decay-watch for the full report."
fi

exit 0
