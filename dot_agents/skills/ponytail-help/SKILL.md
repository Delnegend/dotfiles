---
name: ponytail-help
description: Show a concise reference to ponytail modes and related skills without changing modes.
---

# Ponytail help

Show the user this reference without changing mode:

| Skill | Purpose |
| --- | --- |
| `/ponytail` | Prefer the simplest correct solution; levels: `lite`, `full`, `ultra` |
| `/ponytail-review` | Review a diff for unnecessary complexity |
| `/ponytail-audit` | Audit a repository for unnecessary complexity |
| `/ponytail-debt` | List existing `ponytail:` shortcut comments |
| `/ponytail-gain` | Show the published benchmark scoreboard |
| `/ponytail-help` | Show this reference |

Levels: `lite` builds the request and mentions a simpler option; `full` (default) prefers the simplest correct solution; `ultra` challenges extra complexity more aggressively. The active level lasts until changed or the session ends.

Say "stop ponytail" or "normal mode" to stop the active mode. Do not claim environment variables, config files, or update mechanisms work without verifying the current installation.
