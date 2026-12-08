# Initialise a Forgeplan Workspace

## Цель

Set up `.forgeplan/` in an existing git repository so that `forgeplan list`,
`forgeplan new`, and MCP tools all work correctly from that directory.

## Команда

```bash
cd /path/to/your/repo

# Initialise
forgeplan init

# Confirm
forgeplan health
forgeplan list
```

## Пример

```
$ forgeplan init
✅ Initialised forgeplan workspace at /path/to/your/repo/.forgeplan/
   Created: .forgeplan/config.yaml
   Created: .forgeplan/state/

$ forgeplan health
✅ .forgeplan/ found
✅ config.yaml valid
   Workspace information (CLI health does not test the attached MCP connection)
   Artifacts: 0

$ forgeplan list
(empty — no artifacts yet)
```

## What gets created

```
.forgeplan/
├── config.yaml          # workspace config (title, owner)
└── state/               # one YAML per artifact (auto-managed)
```

## .gitignore patterns

Add to `.gitignore` if you do NOT want to commit forgeplan state:
```
# Only for personal or scratch workspaces:
# .forgeplan/
```

In a shared project, track canonical artifacts and team configuration according to project policy.
Keep derived indexes, runtime state and secrets out of Git. A Constellation Git snapshot sees
only committed artifacts; registering a directory doesn't commit its contents.

## Common errors

| Error | Fix |
|-------|-----|
| `forgeplan health` reports invalid config | Inspect the named config file and fix the error. Don't reinitialize the workspace to clear it. |
| `permission denied` writing `.forgeplan/` | Confirm write access: `ls -la .` |
| `forgeplan list` fails | Read the CLI error; CLI calls do not depend on the chat's MCP connection. |
| Running in wrong directory | Always `cd` to repo root before `forgeplan` commands |

## Refs

- PRD-024 (active) — Full SDLC Pipeline with Quality Gates (foundation doc)
