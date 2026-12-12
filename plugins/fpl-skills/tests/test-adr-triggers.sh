#!/usr/bin/env bash
# End-to-end behavior checks for decay-reminder.sh. The fake CLI returns the
# same list/get JSON protocol as forgeplan and records the exact get key.
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
HOOK="$ROOT/plugins/fpl-skills/hooks/scripts/decay-reminder.sh"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/bin" "$TMP/.forgeplan/adrs" "$TMP/bodies"

cat > "$TMP/bin/forgeplan" <<'FAKE'
#!/usr/bin/env bash
set -euo pipefail
case "${1:-}" in
  list)
    case "${FAKE_LIST_MODE:-ok}" in
      failed) printf '%s\n' '{"error":"list unavailable"}'; exit 1 ;;
      invalid) printf '{not-json\n' ;;
      *) cat "$FAKE_LIST" ;;
    esac
    ;;
  get)
    key=${2:-}
    printf '%s\n' "$key" >> "$FAKE_CALLS"
    if [[ "$key" == NOTE-013 ]]; then
      cat "$FAKE_NOTE"
      exit
    fi
    python3 - "$FAKE_LIST" "$key" "$FAKE_BODY_DIR" <<'PY'
import json, pathlib, sys
items = json.load(open(sys.argv[1]))
key = sys.argv[2]
for item in items:
    if item.get("canonical_key") == key:
        print(json.dumps({"id": item["id"], "status": item["status"],
                          "body": pathlib.Path(sys.argv[3], item["id"] + ".json").read_text()}))
        break
else:
    raise SystemExit(2)
PY
    ;;
  *) exit 2 ;;
esac
FAKE
chmod +x "$TMP/bin/forgeplan"

# Active status/lifecycle state belongs to the CLI fixture and is checked after
# each run; the hook must only read it, never update an ADR.
printf '{"body":"- [ ] **Kind**: date — 9999-12-31 no reminder yet"}\n' > "$TMP/note.json"
export PATH="$TMP/bin:$PATH" FAKE_BODY_DIR="$TMP/bodies" FAKE_NOTE="$TMP/note.json" FAKE_LIST_MODE=ok
export FAKE_LIST="$TMP/list.json" FAKE_CALLS="$TMP/calls"

# Produce filled trigger sections from each shipped template. These must keep
# the published ANY contract while replacing example dates with historical
# dates so the hook's due-date path is exercised end to end.
python3 - "$ROOT" "$TMP/bodies" <<'PY'
import json, pathlib, re, sys
root, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
for artifact, filename, heading in [
    ("ADR-101", "adr-light.md", "Revisit Trigger"),
    ("ADR-102", "adr-full.md", "Revisit Trigger"),
    ("ADR-103", "adr-supersede.md", "Revisit Trigger"),
]:
    text = (root / "plugins/fpl-skills/templates" / filename).read_text()
    start = re.search(r"^## .*" + re.escape(heading) + r".*$", text, re.I | re.M)
    if not start:
        raise SystemExit(f"template trigger section not found: {filename}")
    end = re.search(r"^## ", text[start.end():], re.M)
    section = text[start.start():start.end() + end.start() if end else len(text)]
    policy = re.search(
        r"\bwhen\s+\*{0,2}ANY\*{0,2}\s+(?:of\s+)?(?:the\s+)?(?:parseable\s+)?triggers?\b",
        section,
        re.I,
    )
    if not policy or re.search(
        r"\bwhen\s+\*{0,2}ALL\*{0,2}\s+(?:of\s+)?(?:the\s+)?(?:parseable\s+)?triggers?\b",
        section,
        re.I,
    ):
        raise SystemExit(f"template must state ANY trigger semantics: {filename}")
    for kind, description in (
        ("date", "2000-01-01 retirement date"),
        ("metric", "p99 latency falls below 50ms"),
        ("event", "upstream API v2 is retired"),
    ):
        section = re.sub(
            rf"(?m)^(\s*-\s+\[[ xX]\]\s+\*\*Type\*\*:\s*{kind}\s*[-—–]\s*).*$",
            lambda match: match.group(1) + description,
            section,
        )
    body = "# Filled template fixture\n\n" + section
    (out / (artifact + ".json")).write_text(body)
for path in out.glob("ADR-*.json"):
    body = path.read_text()
    body = re.sub(
        r"(?m)^- \[ \] \*\*Type\*\*:\s*event",
        "- [x] **Type**: event",
        body,
        count=1,
    )
    path.write_text(body)
PY

json_body() {
  python3 -c 'import json,sys; print(json.dumps({sys.argv[1]: sys.stdin.read()}))' "$1"
}

set_case() {
  python3 - "$TMP" "$@" <<'PY'
import json, pathlib, sys
root = pathlib.Path(sys.argv[1])
records = json.loads(sys.argv[2])
bodies = json.loads(sys.argv[3])
(root / "list.json").write_text(json.dumps(records))
for name, body in bodies.items():
    (root / "bodies" / (name + ".json")).write_text(body)
(root / "calls").write_text("")
(root / "lifecycle.before").write_text(json.dumps([[r["id"], r["status"]] for r in records]))
import hashlib
(root / "bodies.before").write_text(json.dumps({
    path.name: hashlib.sha256(path.read_bytes()).hexdigest()
    for path in (root / "bodies").glob("*.json")
}))
PY
  mkdir -p "$TMP/.forgeplan"
  : > "$TMP/.forgeplan/config.yaml"
  : > "$TMP/.forgeplan/adrs"/.placeholder
  rm -f "$TMP/.forgeplan/adrs"/*.md
  HOOK_OUTPUT=$(cd "$TMP" && bash "$HOOK")
  python3 - "$TMP" <<'PY'
import hashlib, json, pathlib, sys
root = pathlib.Path(sys.argv[1])
records = json.load(open(root / "list.json"))
assert json.load(open(root / "lifecycle.before")) == [[r["id"], r["status"]] for r in records]
assert json.load(open(root / "bodies.before")) == {
    path.name: hashlib.sha256(path.read_bytes()).hexdigest()
    for path in (root / "bodies").glob("*.json")
}
PY
}

records='[
 {"id":"ADR-101","canonical_key":"root-a::ADR-101","status":"active"},
 {"id":"ADR-102","canonical_key":"root-a::ADR-102","status":"active"},
 {"id":"ADR-103","canonical_key":"root-a::ADR-103","status":"active"}]'
bodies=$(python3 - "$TMP/bodies" <<'PY'
import json, pathlib, sys
root = pathlib.Path(sys.argv[1])
print(json.dumps({f"ADR-{n}": (root / f"ADR-{n}.json").read_text() for n in (101, 102, 103)}))
PY
)
set_case "$records" "$bodies"
output=$HOOK_OUTPUT
for adr in ADR-101 ADR-102 ADR-103; do
  [[ "$output" == *"$adr trigger fired (event)"* ]] || { echo "FAIL: filled template fixture did not report fired event for $adr: $output" >&2; exit 1; }
  [[ "$output" == *"$adr date trigger past due (2000-01-01)"* ]] || { echo "FAIL: filled template fixture missed its due date for $adr: $output" >&2; exit 1; }
done
[[ "$output" != *'MALFORMED'* && "$output" != *'semantics ambiguous'* ]] || { echo "FAIL: valid template fixture classified as malformed/ambiguous: $output" >&2; exit 1; }
python3 - "$TMP/calls" <<'PY'
import sys
calls = open(sys.argv[1]).read().splitlines()
expected = {"root-a::ADR-101", "root-a::ADR-102", "root-a::ADR-103", "NOTE-013"}
assert set(calls) == expected and len(calls) == len(expected), calls
PY

# Malformed rows and tables report line numbers; prose, fences, and unrelated headings do not.
records='[{"id":"ADR-201","canonical_key":"root-a::ADR-201","status":"active"}]'
bodies=$(json_body ADR-201 <<'BODY'
## Regulatory compliance context
Use **Type**: to label a future row.

## Revisit Triggers

Re-open this ADR when ANY of the triggers below fires.
- [x] **Type**: date (RT-1) — 2000-01-01
- [x] **Type**: event — this valid condition remains observable
- [ ] **Type**: metric — valid pending condition
Trigger | State
- [ ] date — 2000-01-01 missing the Type marker
Use **Type**: in prose; this is not a trigger row.
```md
- [x] **Type**: event — fenced example
```
~~~
- [x] **Type**: event — tilde-fenced example
~~~
## Unrelated heading
- [x] **Type**: event — out of scope
BODY
)
set_case "$records" "$bodies"
output=$HOOK_OUTPUT
[[ "$output" == *'label before dash is invalid'* && "$output" == *'place labels after the separator'* ]] || { echo "FAIL: label placement repair hint missing: $output" >&2; exit 1; }
[[ "$output" == *'MALFORMED trigger at line 7'* && "$output" == *'MALFORMED trigger at line 10'* && "$output" == *'MALFORMED trigger at line 11'* && "$output" != *'MALFORMED trigger at line 12'* ]] || { echo "FAIL: malformed row/table line numbers missing or prose misclassified: $output" >&2; exit 1; }
[[ "$output" == *'trigger fired (event)'* && "$output" != *'out of scope'* && "$output" != *'fenced example'* ]] || { echo "FAIL: valid fired condition lost or excluded content included: $output" >&2; exit 1; }

records='[{"id":"ADR-202","canonical_key":"root-a::ADR-202","status":"active"}]'
bodies=$(json_body ADR-202 <<'BODY'
## Revisit Trigger

- [ ] **Type**: date — 2000-02-30
- [ ] **Type**: date — no date here
- [x] **Type**: date — due 2000-02-28
- [ ] **Type**: date — 2000-01-01-99 suffix
- [ ] **Type**: date — **2000-01-01 unmatched
BODY
)
set_case "$records" "$bodies"
output=$HOOK_OUTPUT
[[ "$output" == *'invalid calendar date'* && "$output" == *'must start with a valid YYYY-MM-DD date'* && "$output" == *'checked but date is malformed'* && "$output" != *'trigger fired (date)'* ]] || { echo "FAIL: invalid/missing/embedded dates not classified correctly: $output" >&2; exit 1; }

# A checked date can be malformed without erasing a due NOTE-013 reminder.
printf '%s\n' '{"body":"- [ ] **Kind**: date — 2000-01-01 due\n- [ ] **Kind**: finding — 2000-01-01 machine-only"}' > "$TMP/note.json"
records='[{"id":"ADR-206","canonical_key":"root-a::ADR-206","status":"active"}]'
bodies=$(json_body ADR-206 <<'BODY'
## Revisit Trigger

- [x] **Type**: date — not-a-date
BODY
)
set_case "$records" "$bodies"
output=$HOOK_OUTPUT
[[ "$output" == *'MALFORMED trigger'* && "$output" == *'NOTE-013 deferred date trigger past due'* && "$output" != *machine-only* ]] || { echo "FAIL: NOTE deferral isolation: $output" >&2; exit 1; }

records='[]'
bodies='{}'
FAKE_LIST_MODE=failed
set_case "$records" "$bodies"
output=$HOOK_OUTPUT
[[ "$output" == *'ADR scan partial'* && "$output" == *'NOTE-013 deferred date trigger past due'* ]] || { echo "FAIL: failed list call suppressed NOTE reminder: $output" >&2; exit 1; }
FAKE_LIST_MODE=invalid
set_case "$records" "$bodies"
output=$HOOK_OUTPUT
[[ "$output" == *'ADR scan partial'* && "$output" == *'NOTE-013 deferred date trigger past due'* ]] || { echo "FAIL: invalid list JSON suppressed NOTE reminder: $output" >&2; exit 1; }
FAKE_LIST_MODE=ok
printf '{"body":"- [ ] **Kind**: date — 9999-12-31 no reminder yet"}\n' > "$TMP/note.json"

# Historical explicit ALL is informational in this hook: report the observed
# checked condition, not an activation decision.
records='[{"id":"ADR-207","canonical_key":"root-a::ADR-207","status":"active"}]'
bodies=$(json_body ADR-207 <<'BODY'
## Compliance

Re-open this ADR when **ALL** of the following conditions are true.
- [x] **Type**: event — upstream v1 is retired
- [ ] **Type**: metric — p99 exceeds 200ms
BODY
)
set_case "$records" "$bodies"
output=$HOOK_OUTPUT
[[ "$output" == *'ADR-207 trigger fired (event)'* && "$output" != *'ALL satisfied'* && "$output" != *'activation'* && "$output" != *'semantics ambiguous'* ]] || { echo "FAIL: explicit historical ALL was treated as a verdict: $output" >&2; exit 1; }

records='[{"id":"ADR-203","canonical_key":"root-a::ADR-203","status":"active"}]'
bodies=$(json_body ADR-203 <<'BODY'
## Compliance

This ADR will be reconsidered based on the outcome.
BODY
)
set_case "$records" "$bodies"
output=$HOOK_OUTPUT
[[ "$output" == *'LEGACY-FORMAT'* && "$output" == *'manual review'* ]] || { echo "FAIL: prose-only trigger section did not request manual review: $output" >&2; exit 1; }

records='[{"id":"ADR-204","canonical_key":"root-a::ADR-204","status":"active"}]'
bodies=$(json_body ADR-204 <<'BODY'
## Revisit Trigger

Re-open when ANY trigger fires and when ALL triggers fire.
- [x] **Type**: event — event occurred
BODY
)
set_case "$records" "$bodies"
output=$HOOK_OUTPUT
[[ "$output" == *'semantics ambiguous'* ]] || { echo "FAIL: conflicting trigger semantics were not flagged: $output" >&2; exit 1; }

records='[{"id":"ADR-205","canonical_key":"root-a::ADR-205","status":"active"}]'
bodies=$(json_body ADR-205 <<'BODY'
## Revisit Trigger

Re-open when ANY of the triggers below fires.
- [ ] **Type**: date — 9999-12-31 future
- [x] **Type**: date — **2000-01-01** — historical bold date.
- [x] **Type**: event – event happened
BODY
)
set_case "$records" "$bodies"
output=$HOOK_OUTPUT
[[ "$output" == *'date trigger past due (2000-01-01)'* && "$output" == *'trigger fired (event)'* && "$output" != *'date trigger past due (9999-12-31)'* ]] || { echo "FAIL: date boundaries/bold token/en-dash not handled: $output" >&2; exit 1; }

bodies=$(json_body ADR-205 <<'BODY'
## Revisit Trigger
Re-open when **ANY** trigger fires.
### Dates
- [ ] **Type**: date — 9999-12-31 future
- [ ] **Type**: event — SDK emits a warning when all triggers expire
``**Type**: event — example containing `code` ``
The event values are OPEN | CLOSED.
- [ ] Verify the API documentation.
BODY
)
set_case "$records" "$bodies"
[[ -z "$HOOK_OUTPUT" ]] || { echo "FAIL: spurious observation: $HOOK_OUTPUT" >&2; exit 1; }
set_case "$records" "$(json_body ADR-205 <<'BODY'
## Revisit Trigger
Re-open when ANY trigger fires.
### Events
**Type**: event — missing checkbox
- [x] **Type**: event — observed
- [x] **Trigger**: event — API retired
RT-1 | date | 2000-01-01
BODY
)"
[[ "$HOOK_OUTPUT" == *'MALFORMED trigger at line 4'* && "$HOOK_OUTPUT" == *'trigger fired (event) at line 5'* ]] || { echo "FAIL: nested triggers: $HOOK_OUTPUT" >&2; exit 1; }
[[ "$HOOK_OUTPUT" == *'MALFORMED trigger at line 6'* && "$HOOK_OUTPUT" == *'MALFORMED trigger at line 7'* ]] || { echo "FAIL: mixed malformed syntax: $HOOK_OUTPUT" >&2; exit 1; }

# A timeout in the last, optional lookup must not discard earlier findings
# or skip the filesystem scan. Never contact GitHub.
printf '#!/usr/bin/env bash\nexec sleep 8\n' > "$TMP/bin/gh"
chmod +x "$TMP/bin/gh"
printf '%s\n' '{"body":"- [ ] **Kind**: date — 2000-01-01 due\n- [ ] **Kind**: issue — forgeplan#269"}' > "$TMP/note.json"
for created in 'created: 2026-05-24' 'created_at: 2026-05-25'; do
  printf '%s\n' '---' 'status: active' "$created" 'links:' '- target: ADR-001' '  relation: supersedes' '---' > "$TMP/.forgeplan/adrs/${created##* }.md"
done
(cd "$TMP" && python3 - "$HOOK" <<'PY'
import subprocess, sys
output = subprocess.check_output(["bash", sys.argv[1]], text=True, timeout=5)
for observation in ("MALFORMED trigger at line 4", "trigger fired (event) at line 5",
                    "NOTE-013 deferred date", "ADR scan partial", "1 supersede ADR(s)"):
    assert observation in output, output
PY
)
echo 'PASS decay-reminder trigger behavior'
