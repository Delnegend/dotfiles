# Ecosystems: the 7-day cooldown

The quarantine window is enforced by the **package manager's own config**, not
by a bot. That matters: only the resolver sees transitive versions, so a
hand-rolled date filter on direct dependencies leaves the real attack surface
uncovered.

## At a glance

| Ecosystem        | Upgrade command                     | Where the cooldown lives                                              |
| ---------------- | ----------------------------------- | --------------------------------------------------------------------- |
| **Bun**          | `bun update`                        | `bunfig.toml` → `[install] minimumReleaseAge = 604800` (seconds)      |
| **Cargo** ≥1.100 | `cargo update`                      | `.cargo/config.toml` → `[registry] global-min-publish-age = "7 days"` |
| **npm**          | `npx npm-check-updates -u -t minor` | no config file; pass `--cooldown 7d` on the command line              |
| **pnpm**         | `pnpm update`                       | `pnpm-workspace.yaml` → `minimumReleaseAge: 10080` (**minutes**)      |
| **Go**           | `go get -u ./...`                   | **no native gate**: skip autonomous bumps                             |
| **uv / pip**     | `uv lock --upgrade`                 | **no native gate**: skip autonomous bumps                             |

## The units trap

Getting the unit wrong **silently disables the cooldown**; no error, just an
unquarantined supply chain.

| Tool              | Unit                 | 7 days     |
| ----------------- | -------------------- | ---------- |
| Bun               | seconds              | `604800`   |
| pnpm              | minutes              | `10080`    |
| Cargo             | duration string      | `"7 days"` |
| npm-check-updates | unit-suffixed string | `7d`       |

Verify the resolved value after writing it.

## Bun

```toml
[install]
# Supply chain security: quarantine any package version for 7 days (604800s)
minimumReleaseAge = 604800
# Optional: trusted packages exempt from the age gate
minimumReleaseAgeExcludes = ["@types/node", "typescript"]
```

The gate filters direct **and transitive** dependencies. When it blocks a
version, Bun runs a stability check and may prefer an older, more mature
version.

Force a critical security fix through on demand without editing `bunfig.toml`:

```bash
bun update <pkg> --minimum-release-age-excludes=<pkg>@<version>
```

The CLI flag accepts exact `<pkg>@<version>` entries (so newer unquarantined
versions of `<pkg>` stay blocked) and replaces `bunfig.toml`'s list for that
command (include any existing `bunfig.toml` excludes if needed). For a
transitive dependency, pin the fixed version in `package.json` `overrides` and
run `bun install --minimum-release-age-excludes=<pkg>@<version>`.

`Delnegend/actions/bun-cooldown` (with `update: "true"`, used by
`reusable-deps-update.yml`) restores any already-locked registry package whose
version `bun update` rolls backward, so manually fast-tracked security fixes
stay locked while the cooldown elapses.

## Cargo

Supported in stable **Cargo >= 1.100** (no `-Z`, no nightly toolchain). Two keys, and **both matter**:

- `[registry] global-min-publish-age`: the window. Accepts an integer plus
  `seconds`/`minutes`/`hours`/`days`/`weeks`/`months`, or `"0"` for no limit.
  **Default is `"0"`**, so this must be set explicitly.
- `[resolver] incompatible-publish-age`: what to do with a too-new version.
  Defaults to `"deny"` (skip it unless already in `Cargo.lock`), which is what
  you want. `"allow"` disables the quarantine entirely.

```toml
[registry]
# Supply chain security: quarantine any crate version for 7 days.
# Stable since Cargo 1.100. Requires a registry that publishes `pubtime`.
global-min-publish-age = "7 days"

[resolver]
# "deny" (the default) skips too-new versions unless already in Cargo.lock.
# Do NOT set this to "allow"; that disables the cooldown.
incompatible-publish-age = "deny"
```

Force a critical security fix through on demand, without editing the config:

```bash
CARGO_RESOLVER_INCOMPATIBLE_PUBLISH_AGE=allow cargo update -p <crate> --precise <version>
```

`Delnegend/actions/cargo-cooldown` (with `update: "true"`, used by
`reusable-deps-update.yml`) restores any already-locked registry crate whose
version `cargo update` rolls backward, so manually fast-tracked security fixes
stay locked while the cooldown elapses.

**`cargo update`, not `cargo upgrade`.** The cooldown lives in the resolver, so
it governs `cargo update`. `cargo upgrade` (cargo-edit) rewrites `Cargo.toml`
version requirements and is **not** covered by the gate.

Cargo warns on older toolchains (`warning: ignoring
registry.global-min-publish-age without -Zmin-publish-age`), which means the
cooldown is _not_ applying; a runner below 1.100 upgrades unprotected.

## npm

No config file, so the threshold and target are CLI flags:

```bash
npx npm-check-updates -u -t minor --cooldown 7d
```

`-t minor` restricts updates to patch and minor versions, keeping breaking
major upgrades out of autonomous daily PRs (Rule 7). When used with `--cooldown`,
it upgrades to the highest minor/patch version that has passed quarantine.

## pnpm

```yaml
# pnpm-workspace.yaml
minimumReleaseAge: 10080 # minutes: 7 days
```

## Ecosystems with no native gate

Go and uv/pip have no built-in age filter. Options, in order of preference:

1. Skip autonomous dependency bumps for that project entirely.
2. Renovate, which has a cross-ecosystem `minimumReleaseAge`; but adds a
   service to the stack.
3. A hand-rolled script (discouraged: misses transitive versions).

Do not quietly ship a no-op cooldown. If an ecosystem has no native gate, say
so and let the owner choose.

## Shared configuration policy (`stencil`)

`scan.yml` runs `Delnegend/stencil` on every repo (opt out of configuration policy via
`exclude: config-policy` only with a recorded reason):

- **Rust repos** (any tracked `Cargo.toml` or `.rs` file):
  - Root `clippy.toml` (tracked) must set `allow-unwrap-in-tests`,
    `allow-expect-in-tests`, `allow-panic-in-tests`, and
    `allow-indexing-slicing-in-tests` to `true`.
  - Root `.cargo/config.toml` (tracked) must set
    `registry.global-min-publish-age` to at least `"7 days"` and
    `resolver.incompatible-publish-age = "deny"`.
  - Every crate (directly or via `[lints] workspace = true`) must set Clippy
    groups `pedantic` and `nursery` to `deny` with `priority <= -1`, and set
    `unwrap_used`, `expect_used`, `indexing_slicing`, `arithmetic_side_effects`,
    `unreachable`, `unimplemented`, `unchecked_time_subtraction`, `todo`,
    `string_slice`, `panic_in_result_fn`, `panic`, `exit`, and `as_conversions`
    to `deny` or `forbid` at a higher priority.
  - Every workspace root (including standalone libraries) must set
    `[profile.release]` `lto = "thin"`, `codegen-units = 1`, `strip = true` or
    `"symbols"`, and `opt-level = 3` (or omitted).
- **Bun repos** (any tracked `bun.lock` or `bun.lockb`):
  - A sibling tracked `bunfig.toml` must set `[install] minimumReleaseAge` to an
    integer `>= 604800` (7 days in seconds). Entries in
    `minimumReleaseAgeExcludes` emit CI notices.
- **Go repos (`just check` convention)**:
  - Include `go fix -diff ./...` alongside `[ -z "$(gofmt -l .)" ]`, `go vet ./...`,
    and `go test ./...` so CI asserts Go modernization without rewriting the tree.

## Package-manager-agnostic version contract (`just version get/set`)

To keep release workflows independent of manifest formats (`Cargo.toml`,
`package.json`, `pyproject.toml`, etc.), repos define a `version` recipe in their
root `.justfile` supporting `get` and `set`:

```bash
just version get          # prints X.Y.Z (no 'v')
just version set <version> # rewrites manifest(s) to X.Y.Z, no commit/tag
```

The workflow executes `just version set "$NEXT_STRICT"`, then stages all modified
tracked files (`git add -u`). It doesn't need to know which files were edited.

### Recipes per ecosystem

| Ecosystem                | Manifest file(s)             | `version set` recipe implementation                                                    |
| ------------------------ | ---------------------------- | -------------------------------------------------------------------------------------- |
| **Bun / Node**           | `package.json`, lockfile     | `npm version --no-git-tag-version {{ver}}`                                             |
| **Cargo (single crate)** | `Cargo.toml`, `Cargo.lock`   | `sed -i -E '0,/^version = ".*"/s//version = "{{ver}}"/' Cargo.toml && cargo check`     |
| **Cargo (workspace)**    | `Cargo.toml`, `Cargo.lock`   | `sed -i -E '0,/^version = ".*"/s//version = "{{ver}}"/' Cargo.toml && cargo update -w` |
| **Python (uv)**          | `pyproject.toml`             | `uv version {{ver}}`                                                                   |
| **Python (poetry)**      | `pyproject.toml`             | `poetry version {{ver}}`                                                               |
| **Go / Tag-only**        | Git tags only (or `VERSION`) | `printf '%s\n' "{{ver}}" > VERSION`                                                    |

The workflow runs `git diff --staged --quiet` immediately after the recipe. If
`just version set` failed to modify any file, the workflow halts with an error rather
than pushing a commit that claims a version bump without touching anything.
