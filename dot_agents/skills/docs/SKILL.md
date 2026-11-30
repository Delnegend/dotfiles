---
name: docs
description: Clean up or standardize project documentation, check it against the project, and maintain stencil-generated README files. Use for /docs, /docs-template, or requests to clean up, create, or standardize docs.
argument-hint: "[init|audit|minimal]"
---

# Documentation

Keep documentation accurate, useful, and easy to scan. A README is a short entry point; guides hold the details a reader needs to act safely. Prefer deleting noise to moving it elsewhere.

## Workflow

1. **Inspect first:** Identify the requested scope, project type, existing docs, local changes, and whether files are generated or ignored. Read the relevant code, configuration, scripts, and current documentation before changing claims. Preserve other people's work.
2. **Clean up:** Remove stale facts, duplication, implementation trivia, speculative explanations, and generic sections. Keep project-specific commands, prerequisites, operational warnings, and recovery steps. Merge overlapping material only when it remains easy to find.
3. **Correct, don't guess:** Verify paths, defaults, host-specific settings, and commands against the project or read-only system evidence. Qualify uncertain diagnoses and assumptions; report what could not be verified. Never invent a command, fixed device name, keyslot, or capability.
4. **Match the project:** For a cleanup request, improve the existing docs without imposing a new structure or expanding scope. When asked to standardize, use `references/docs-layout.md` and `references/template.md`. On repositories using [`stencil`](https://github.com/Delnegend/stencil), edit `README.yml`, then run `stencil sync`; do not hand-edit generated `README.md` or `LICENSE*`.
5. **Verify safely:** Check local links, syntax and generated-file drift; use `stencil check` where applicable. Test commands only when safe and practical. Never run destructive, privileged, remote-changing, or installation commands merely to verify documentation without authorization. Report untested commands, ignored files, and checks that could not run.

## Writing rules

- Lead with what the reader needs to know or do. Use plain words, short sections, and concrete paths or settings. Define necessary jargon in place.
- Keep one source of truth. Link to shared documentation instead of repeating it; include local details needed to make the link useful.
- Show symptoms, likely causes, and actionable recovery without presenting an unverified cause as certain. Put consequential warnings before commands, including data loss, disconnected sessions, credentials, and prerequisites.
- Avoid exhaustive inventories, log dumps, history, redundant migration notes, and examples that do not help the reader act. Retain non-obvious safety and recovery information.
- For extra sections and files, apply the variation test: keep them when they contain useful project-specific facts or are necessary for the reader, not merely to fill a template.
- Use no em dashes. Avoid placeholders and empty sections. Keep generated READMEs under 100 lines and the main architecture, deployment, and development guides under 120 lines each, unless accuracy or safety requires otherwise.

## References

- `references/docs-layout.md`: cleanup checklist, guide purposes, and verification.
- `references/template.md`: `stencil` README source, installation guidance, and non-generated exceptions.
