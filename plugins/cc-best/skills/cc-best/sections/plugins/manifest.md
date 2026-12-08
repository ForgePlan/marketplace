# Plugin manifest — plugin.json fields and components

## Where it lives

Every plugin has exactly one manifest at `.claude-plugin/plugin.json` inside the plugin directory. Note the dot-prefix: it is `plugins/your-plugin/.claude-plugin/plugin.json`, not `plugins/your-plugin/plugin.json`. The validator's first check is `if [ ! -f "$plugin_dir/.claude-plugin/plugin.json" ]` — wrong location = hard FAIL.

## Required fields — three, no more

CI fails the build if any of these is empty:

| Field | Type | Example |
|-------|------|---------|
| `name` | string | `"cc-best"` (kebab-case, matches the directory name) |
| `version` | string | `"1.0.0"` (semver — see `versioning.md`) |
| `description` | string | one sentence stating what the plugin does |

```json
{
  "name": "your-plugin-name",
  "version": "1.0.0",
  "description": "Brief description of what the plugin does"
}
```

That is a complete, valid manifest. Everything below is optional metadata.

## Optional metadata — recommended

```json
{
  "author":   { "name": "ForgePlan" },
  "homepage":  "https://github.com/ForgePlan/marketplace",
  "license":   "MIT",
  "keywords":  ["forgeplan", "workflow"]
}
```

## Unsupported manifest fields

Do not add `category` or `components` to `.claude-plugin/plugin.json`. Claude Code's
manifest schema does not accept either field. `category` belongs in the plugin's
marketplace catalog entry, not its manifest.

Describe the shipped commands, agents, skills and hooks in the plugin README.
Claude Code discovers the conventional component directories; a `components` inventory
does not wire them. ForgePlan removed both unsupported fields in marketplace#246.

For custom component paths, use the supported manifest fields from the
[official plugin reference](https://code.claude.com/docs/en/plugins-reference#plugin-manifest-schema).
Validate the result with `claude plugin validate --strict <plugin-directory>`.
The shared `official-plugin-validate` gate runs this check when the CLI is installed
and reports SKIPPED when it is unavailable; a skipped check is not schema validation.

## Related

- `structure.md` — where the component files live on disk
- `versioning.md` — the `version` field's bump policy
- `validation.md` — the CI checks that read this file
