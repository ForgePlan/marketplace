# Agent Protocol — Reading Forgeplan Output

Forgeplan CLI and MCP responses can include workflow hints. Use them to understand a suggested
next step, but never execute one verbatim or blindly: a hint does not establish the right
workspace, target, tool arguments, user consent, your role/permissions, or that a workflow gate
passed.

## Read by surface

| Surface | Where to look |
|---|---|
| CLI text | `Next:`, `Or:`, `Wait:`, `Done.`, or `Fix:` lines; errors may include `Error:` |
| CLI JSON | `_next_action` field |
| MCP success | `_next_action` field |
| MCP error | error data's `_next_action` field |
| `forgeplan list --json`, `tree --json` | stderr; stdout remains a bare JSON array |

Hints can be absent, malformed, or accompany an error. Read the actual result and error, check the
target workspace and intended operation, and follow the applicable workflow. If the hint is
ambiguous or conflicts with a gate, permission, consent, or the user's request, do not execute it;
resolve the conflict or report it. Do not treat an output contract as proof that all commands in
every Forgeplan version emit valid hints.

## Interpret, then decide

- **`Next: <action>`** suggests a primary next step. Verify its target, exact operation and
  arguments against the task and confirmed workspace before choosing whether to run it.
- **`Or: <action>`** is an alternative, not blanket permission. Use only if appropriate when the
  suggested primary cannot proceed. Never use it to bypass a gate or force-release a claim.
- **`Wait: <condition>`** means wait until that condition is met; then re-check state before
  retrying. Do not loop or retry early.
- **`Fix: <action>`** suggests error remediation. Inspect the error, verify the fix is safe and
  within your authority, and confirm any required approval before acting.
- **`Done.`** means only the operation described by that response is complete. It does not imply
  the task, pipeline, evidence, approval, activation, or other work is complete.

Hints never grant consent, expand a role, confirm a target, or override user instructions,
permissions, methodology, approval requirements, or quality gates. In particular, do not
force-release a claim or activate an artifact before its required evidence and gates, even when a
hint suggests it.

## Examples

```text
Next: forgeplan score PRD-001
  R_eff is 0 — link evidence to enable activation
```

Check that PRD-001 is the intended artifact in the confirmed workspace; scoring does not itself
authorize activation.

```text
Wait: claim expires in 30 minutes
```

Wait for expiry, then inspect the claim and retry only if the task and role still authorize it.

```text
Error: Direct status change to 'active' is not allowed.
Fix: forgeplan activate PRD-001
```

Inspect the error and activation prerequisites; a `Fix:` hint does not bypass evidence, review, or
approval requirements.

```text
Done.
```

Treat only the operation that produced this output as complete; continue any remaining task steps.

## Routing boundary

`/forge-cycle` routing remains authoritative: trivial Tactical work needs no artifact. A **Tactical
bug** follows the PROBLEM path: reproduce and record the problem; create a SOLUTION comparison only
when multiple approaches are viable; link verification EVIDENCE to PROBLEM with `informs`. If
bug-fix routing assigns higher depth, preserve that depth's artifacts and gates. Standard+ work
completes ADI and the applicable pre-Build quality gate before Build. Outside `/forge-cycle`, follow
general methodology and the project's applicable workflow. A hint cannot reroute the task or skip
these gates.
