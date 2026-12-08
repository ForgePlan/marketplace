# Changelog

All notable changes to `cc-best` are documented here.

## [1.1.7] — 2026-12-08

### Fixed
- Examples use supported Claude Code manifest fields and hook payloads, and reflect the coder's explicit checkout and claim ownership.

## Release notes migrated from the plugin manifest — 2026-09-10

Until this file existed, every release appended its notes to the `description` field in
`.claude-plugin/plugin.json`. That field is what a user reads when browsing the marketplace, and it
had grown into a changelog — for this plugin, 551 characters of it. The text below is that field,
**preserved verbatim** at the moment it was moved here; the manifest now carries a description of
what the plugin is and when to use it, per `CONTRIBUTING.md`.

Nothing was rewritten or summarised on the way across. Entries are in the order they had accumulated,
which is not strictly chronological — releases were appended wherever the previous author put them.

---

Claude Code ecosystem reference — opinionated agentic-RAG guide for CLAUDE.md, plugins, agents, hooks, MCP, and anti-patterns. Synthesises 47+ audit findings from ForgePlan marketplace work. v1.1.0: all 6 sections authored — claude-md + plugins + agents + hooks + mcp + anti-patterns (RFC-005..009 closed / DEFER-005..009). v1.1.5: the manifest section stops teaching a `components` inventory as ForgePlan's real shape — the field was removed from all 23 plugin manifests (marketplace#246) because it drifted on every skill added and nothing read it. 
