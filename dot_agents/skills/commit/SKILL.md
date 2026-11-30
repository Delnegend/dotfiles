---
name: commit
description: Stage and sign a detailed conventional commit, optionally selecting only requested files or changes.
---

# Commit

1. Inspect `git status`, `git diff`, and `git diff --cached`. For `/commit` without a scope, commit the existing staged changes; if none are staged, ask what to include. For a described scope, select only matching changes and preserve unrelated staged and unstaged work.
2. Stage non-interactively. For mixed files, prefer a reviewed patch applied to the index with `git apply --cached`; do not temporarily discard or overwrite working-tree changes. Generate unstaged patches against the index (`git diff`), not `git diff HEAD`. If the patch does not apply cleanly, stop and inspect rather than overwriting unrelated edits. Never clean shared temporary directories.
3. Review the staged diff and status before committing. If unrelated changes are already staged, ask before altering the index or including them.
4. Use a signed commit (`git commit -S`) with a conventional subject and a detailed, relevant bullet-point body. Examples of types include `feat`, `fix`, `refactor`, `docs`, `chore`, `style`, `perf`, `bench`, and `build`. Put backticks around paths, commands, configuration fields, keywords, and application names. Never add agent attribution.
5. When atomic commits are requested, group each behavior with its tests and keep each commit independently verifiable. Do not split dependent changes merely to reduce line count.
6. Report the commit, files, checks, and anything left uncommitted. Do not push without authorization.
