# Documentation cleanup and layout

Use the existing layout for a cleanup unless the owner asks to restructure it. A guide earns its place by helping someone perform a task, understand a project-specific decision, or recover safely.

## Audit each guide

1. Compare names, paths, settings, commands, and stated behavior with the current source. For host-specific facts, use read-only checks when available. Mark assumptions that cannot be verified.
2. Remove obsolete instructions, duplicated explanations, long inventories, generic examples, historical detail, and logs that add no diagnostic value. Do not replace them with new boilerplate.
3. Keep prerequisites, security implications, recovery paths, and the reason for non-obvious settings. Put warnings before actions. Do not infer that a command is safe from a fixed slot number or device name; explain how to verify it.
4. Present the shortest usable path: outcome first, concrete steps, and how to check the result. Distinguish an enrolled setting from verified end-to-end behavior.
5. Apply the variation test to extra material: would it be useful here, and is it specific to this project or necessary for its readers? Do not remove a required safety explanation just because another project may need it too.

## Common guides

Use these names when standardizing, but do not create empty or generic files just to satisfy a skeleton:

| File | Keep when useful |
| --- | --- |
| `docs/architecture.md` | Component boundaries, important data flows, and non-obvious decisions or invariants |
| `docs/deployment.md` | Project-specific install, operation, upgrades, and recovery |
| `docs/development.md` | Actual prerequisites, build and test commands, and contributor-specific constraints |
| `docs/configuration.md` | Settings and environment variables that need a separate reference |

Use a diagram only when it clarifies a real relationship; prefer Mermaid over ASCII art. Link to [Delnegend/actions](https://github.com/Delnegend/actions) for shared release behavior instead of duplicating it. Keep meaningful project-specific exceptions locally.

## Verification

- Resolve local links and verify documented commands against the project. Run only safe, appropriate checks; report unexecuted commands rather than claiming they work.
- For `stencil` projects, run `stencil sync` after editing `README.yml`, then `stencil check`. Link every `docs/**/*.md` file from the generated `README.md` through `README.yml`.
- Check for stale placeholders, empty sections, em dashes, and unnecessary duplication. Keep root `README.md` under 100 lines and each main guide under 120 where practical; safety and accuracy come first.
- Check Git status and ignored files. Do not silently remove, force-add, overwrite, or publish files outside the request. Report ignored documentation separately.
