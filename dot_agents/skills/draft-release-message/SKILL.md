---
name: draft-release-message
description: Draft a plain-markdown release message from the commits between the previous release tag and the latest tag. Use after a release is tagged or when the user says draft-release-message.
---

# Draft Release Message

Write release notes for non-technical users: what the update does for them, not how it works.

## Trigger

The user invokes this skill with `/draft-release-message` (or `draft the release notes`, `write the changelog`, etc.). Run inside the project checkout; it needs `git` and the release tags.

## Workflow

1. **Inspect**: check the repository, tags, and remote without modifying the checkout. If local tags may be stale, fetch tags only when appropriate; never pull or rebase merely to draft notes.
2. **Find the range**: identify the latest and previous release tags using the project's release convention and history. For stable `vX.Y.Z` tags, inspect `git tag -l 'v[0-9]*' --sort=-v:refname` and select exact stable versions, not prereleases. Range is `<previous>..<latest>` (HEAD may contain unreleased work). If only one release tag exists, use its history; if none exists, ask for a range.
3. **List subjects**: `git log --pretty=format:%s <previous>..<latest>`. Drop `chore(release):` bumps, CI-only (`ci:`, `ci(...)`), and docs-only changes unless they affect users.
4. **Translate**: each remaining commit becomes one plain-language bullet: user outcome first. No file names, symbol names, flags, or protocol internals. Group under `## What's new` / `## Fixes` only as needed; skip empty groups.
5. **Keep it short**: 3–7 bullets max, one line each. No preamble, no footer, no links.

## Output

Plain markdown, nothing else:

```md
## What's new

- ...

## Fixes

- ...
```
