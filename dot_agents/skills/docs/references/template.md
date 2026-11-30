# README source and generation

For repositories using [`stencil`](https://github.com/Delnegend/stencil), `README.yml` is the source for `README.md` and `LICENSE*`. Inspect the repository's existing manifest and the current stencil schema before modifying it. Run `stencil sync`, then `stencil check`; do not hand-edit generated files. Preserve existing license terms and attribution. `stencil sync` can also change managed Rust and Bun settings, so inspect those changes and preserve unrelated work.

The generated README uses four sections: Quick Start, Highlights, Documentation, and License. Keep it short and focused on outcomes:

- **Tagline:** one plain sentence about what the project does and for whom.
- **Quick Start:** at most three practical steps to install, use, and verify. State prerequisites and use commands that exist in this project.
- **Highlights:** 3-5 meaningful user benefits, not an inventory of libraries.
- **Documentation:** link the useful guides. The stencil manifest has `architecture`, `development`, and `deployment` slots; link additional `docs/**/*.md` files in descriptions or Quick Start so the generated README references them.
- **Badges:** use stencil's CI, release, and license settings and `badgers.space` for custom badges. Only advertise workflows or releases that exist.

For a CLI with a Homebrew formula, prefer `brew install <owner>/tap/<formula>` on Linux and macOS. Otherwise use the project's actual recommended installation method, such as a latest-release asset or a source build. Libraries, containers, plugins, and dotfiles need their own appropriate Quick Start; never invent a Homebrew formula or runnable command.

For a CLI without a formula, prefer a supported latest-release asset over a source build; avoid an install URL pinned to an old release. Do not invent a release asset or installation mechanism.

## Starting a manifest

Use the current schema and replace the illustrative values with verified project facts:

```yaml
$schema: "https://raw.githubusercontent.com/Delnegend/stencil/main/README.schema.json"
name: Example
repo: owner/example
tagline: A short description of the project.
badges:
  ci: true
  release: false
  license: true
quick_start: |
  Use the project's verified install and run commands here.
highlights:
  - A concrete user benefit.
documentation:
  architecture: Component boundaries and design.
  development: Prerequisites and checks.
  deployment: Installation and operation.
license:
  type: [MIT]
  holder: Example holder
```

Documentation slots accept descriptions or objects with `title`, `path`, and `description`. Set `license.type` to the project's existing license list (for example `[MIT]` or `[MIT, APACHE-2.0]`) or `false` for an unlicensed project. CI badges can specify a workflow and branch; enable badges only for existing services. Check the current schema before using optional fields.

Some repositories, including dotfiles, `homebrew-tap`, and `Delnegend/actions`, use hand-authored READMEs. Preserve that choice unless asked to change it; use the same concise principles without adding a generator or unnecessary sections.
