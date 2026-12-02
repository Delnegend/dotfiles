---
name: rust-narrow-visibility
description: Narrows every `pub` in a Rust crate to the least visibility the compiler accepts (private, `pub(super)`, then `pub` or `pub(crate)`) with a compile-driven script, no subagents or model calls. Use when asked to audit, minimize, tighten or reduce `pub`, `pub(crate)` or `pub(super)` visibility.
---

# Narrow Rust visibility

The compiler is the decision-maker: a script strips every `pub`, then raises only the items that `cargo check --all-targets` reports as too private, one rung per round, until the crate builds. The result is the minimum, checked, with no judgement calls. Do not spawn agents or read files item by item for this.

Ladder: private, then `pub(super)`, then the top rung.

## Before running

1. Work in a git tree whose `src/` is committed (the script refuses otherwise) and where `cargo check --all-targets` already passes.
2. Pick the top rung. Check `Cargo.toml` for `[lints]`:
   - `clippy::nursery` denied, or `redundant_pub_crate` on: use plain `pub` (the default). In a private module `pub(crate)` is flagged, and in a binary crate every `pub` is crate-wide anyway.
   - Otherwise `--top pub(crate)` states the intent more clearly.
3. A crate with `src/lib.rs` has a public API that other crates may use, which the compiler cannot see. The script refuses unless `--allow-lib`; only pass it if the user confirms there are no outside users.

## Run

```bash
python3 ~/.agents/skills/rust-narrow-visibility/scripts/narrow_pub.py [--top pub|pub(crate)] [--list-top /tmp/wide.txt]
cargo fmt && just check   # or the project's equivalent: clippy -D warnings and the tests
git diff --stat
```

It prints one line per round (about 10 rounds for 300 `pub` keywords, a few seconds each after the first build) and a final count: private, `pub(super)`, top rung. On any failure it restores the original files.

## What it handles

- Items, fields, methods, `pub mod` and `pub use`; test code is included because `--all-targets` compiles it.
- Attribute macros (such as `#[poise::command]`) that report errors at the attribute line, a few lines above the item.
- Items directly under the crate root skip `pub(super)`, which would only mean crate-wide.
- A method name shared by several types (`new`, `label`): the compiler does not say which, so all are raised, then each is tightened alone.
- A type that must be as visible as the function that uses it (`private_interfaces` warnings).

## Limits to tell the user

- Anything between `pub(super)` and crate-wide, such as `pub(in path)`, is left at the top rung.
- Tuple-struct fields and enum variants are not touched.
- The script lists privacy errors it could not map to a keyword at the end; the compiler still resolved them, but check them by hand.
- It does not remove dead code. Private items that were only kept alive by `pub` now show up as `dead_code` warnings in the project's check; deleting them is a separate step.

## After

Report the counts and the diff size (it is only visibility words). Commit as one `refactor` commit only when asked, with the `commit` skill. Never push without authorization.
