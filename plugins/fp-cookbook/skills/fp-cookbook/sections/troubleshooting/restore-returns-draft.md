# Restore an artifact from a receipt

On ForgePlan 0.39.1, restore uses the most recent unconsumed receipt and restores its prior status by default. It handles soft delete and status changes recorded for deprecate or supersede. Verify the returned status; do not activate or deprecate a second time just to reproduce the receipt.

```bash
forgeplan restore NOTE-007 --json
```

On `full` MCP, use `forgeplan_restore(id="NOTE-007")`. If an explicitly authorized recovery calls for another status, the MCP tool accepts `target_status`; the 0.39.1 CLI does not have that flag. If the receipt is missing, consumed, expired or conflicts with another artifact, report the refusal rather than creating a replacement.

## Historical example (Sprint J+K K2, before receipt-based restore)

```
$ forgeplan deprecate NOTE-007
NOTE-007 status: active → deprecated ✅

$ forgeplan_restore(id="NOTE-007")
NOTE-007 restored, status: draft   ← NOT deprecated

$ forgeplan activate NOTE-007
NOTE-007 status: draft → active ✅

$ forgeplan deprecate NOTE-007
NOTE-007 status: active → deprecated ✅
```

The transcript above illustrates Anomaly #13, not the current procedure. See
[the upstream issue](https://github.com/ForgePlan/forgeplan/issues/291) for context.

## Common errors

| Error | Fix |
|-------|-----|
| Recovered status differs from expectations | Inspect the receipt and returned status. Do not replay lifecycle mutations automatically. |
| `forgeplan_restore` not found | Check the selected server profile and binary. The read-only profile cannot restore. |
| Restore refuses the ID | Check the original ID, the receipt and whether a conflicting artifact already exists. |

## Refs

- Anomaly #13 — Sprint J+K EVID-063 first documentation
- forgeplan#291 — upstream issue filed 2026-05-20
- EVID-063 (active) — K2 roundtrip verification
