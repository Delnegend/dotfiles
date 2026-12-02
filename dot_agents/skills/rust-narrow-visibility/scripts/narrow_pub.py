#!/usr/bin/env python3
"""Narrow every `pub` in a Rust crate to the least visibility the compiler accepts.

The ladder per item is: private -> pub(super) -> top rung, where the top rung is
plain `pub` (default) or `pub(crate)`. Start with everything private, run
`cargo check --all-targets`, raise exactly the items the privacy errors name by
one rung per round, and repeat until the crate compiles. Items whose name is
shared by several declarations (a method such as `new`) are then tightened one
at a time, because rustc does not say which type was meant.

Usage (from a clean git tree that already compiles):

    python3 narrow_pub.py [--root DIR] [--src src] [--top pub|pub(crate)]
                          [--allow-lib] [--list-top FILE]

Only the visibility words are rewritten, never anything else. On any failure the
original files are restored.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ITEM = re.compile(
    r"^(?P<indent>\s*)pub(?:\([^)]*\))?\s+(?P<rest>(?:(?:async|const|unsafe|extern)\s+)*"
    r"(?:fn|struct|enum|const|static|type|trait|mod|use|union)\b.*)$"
)
FIELD = re.compile(r"^(?P<indent>\s*)pub(?:\([^)]*\))?\s+(?P<rest>[a-z_][a-z0-9_]*\s*:.*)$")
STRUCT = re.compile(r"^(?P<indent>\s*)(?:pub(?:\([^)]*\))?\s+)?struct\s+(?P<name>\w+)")
PRIVACY_ERRORS = {"E0603", "E0616", "E0624", "E0451"}
PRIVACY_LINTS = {"private_interfaces", "private_bounds"}
FIELD_MSG = re.compile(r"field `(\w+)` of struct `(?:\w+::)*(\w+)` is private")
FN_MSG = re.compile(r"(?:method|associated function) `(\w+)` is private")
CONST_MSG = re.compile(r"associated constant `(\w+)` is private")


class Site:
    """One `pub` keyword: where it is, and how wide it is allowed to be now."""

    def __init__(self, path, line, indent, rest, jump_to_top):
        self.path, self.line, self.indent, self.rest = path, line, indent, rest
        self.level = 0  # 0 private, 1 pub(super), 2 top rung
        self.jump_to_top = jump_to_top  # pub(super) would just be crate-wide here

    def render(self, top):
        prefix = ["", "pub(super) ", top + " "][self.level]
        return f"{self.indent}{prefix}{self.rest}"

    def raise_one(self):
        self.level = 2 if (self.level == 0 and self.jump_to_top) else self.level + 1

    def lower_one(self):
        self.level = 0 if (self.level == 2 and self.jump_to_top) else self.level - 1


class Narrower:
    def __init__(self, root, src, top):
        self.root, self.src, self.top = root, src, top
        self.sites = {}
        self.originals = {}
        self.ambiguous = {}

    # -- finding the `pub` keywords -------------------------------------------------
    def jump_to_top(self, path):
        """True when the parent module is the crate root, so pub(super) is crate-wide."""
        rel = path.relative_to(self.src)
        if len(rel.parts) == 1:
            return True  # src/x.rs, or main.rs / lib.rs themselves
        return len(rel.parts) == 2 and rel.name == "mod.rs"

    def collect(self):
        for path in sorted(self.src.rglob("*.rs")):
            text = path.read_text()
            self.originals[path] = text
            jump = self.jump_to_top(path)
            for number, line in enumerate(text.split("\n"), 1):
                m = ITEM.match(line) or FIELD.match(line)
                if m:
                    self.sites[(path, number)] = Site(path, number, m["indent"], m["rest"], jump)

    def write(self):
        by_file = {}
        for (path, number), site in self.sites.items():
            by_file.setdefault(path, {})[number] = site
        for path, entries in by_file.items():
            lines = self.originals[path].split("\n")
            for number, site in entries.items():
                lines[number - 1] = site.render(self.top)
            path.write_text("\n".join(lines))

    def restore(self):
        for path, text in self.originals.items():
            path.write_text(text)

    # -- the compiler --------------------------------------------------------------
    def check(self):
        proc = subprocess.run(
            ["cargo", "check", "--locked", "--all-targets", "--message-format=json"],
            cwd=self.root, capture_output=True, text=True,
        )
        out = []
        for raw in proc.stdout.split("\n"):
            if raw.startswith("{"):
                try:
                    msg = json.loads(raw)
                except ValueError:
                    continue
                if msg.get("reason") == "compiler-message":
                    out.append(msg["message"])
        return out

    def errors(self):
        return [d for d in self.check() if d["level"] == "error"]

    # -- mapping a diagnostic back to a `pub` keyword -------------------------------
    def field_index(self):
        """(struct name, field name) -> Site."""
        index = {}
        for path in sorted(self.src.rglob("*.rs")):
            lines = self.originals[path].split("\n")
            i = 0
            while i < len(lines):
                m = STRUCT.match(lines[i])
                if m and lines[i].rstrip().endswith("{"):
                    j = i + 1
                    while j < len(lines) and lines[j].rstrip() != m["indent"] + "}":
                        site = self.sites.get((path, j + 1))
                        fm = site and re.match(r"([a-z_][a-z0-9_]*)\s*:", site.rest)
                        if fm:
                            index[(m["name"], fm.group(1))] = site
                        j += 1
                    i = j
                i += 1
        return index

    def name_index(self):
        """fn or const name -> every Site declaring it."""
        index = {}
        for site in self.sites.values():
            m = re.search(r"\bfn\s+([a-z_]\w*)", site.rest) or re.search(r"\bconst\s+([A-Z_0-9]+)\s*:", site.rest)
            if m:
                index.setdefault(m.group(1), []).append(site)
        return index

    @staticmethod
    def note_spans(diag, root):
        spans = []
        for child in diag.get("children", []):
            text = child.get("message", "")
            if "defined here" in text or "only usable at visibility" in text or "declared" in text:
                for sp in child.get("spans", []):
                    spans.append((root / sp["file_name"], sp["line_start"]))
        return spans

    def site_at(self, path, line):
        if (path, line) in self.sites:
            return self.sites[(path, line)]
        try:
            text = self.originals[path].split("\n")[line - 1].strip()
        except (KeyError, IndexError):
            return None
        if text.startswith("#["):  # attribute macro (poise::command, ...): item is below
            for ahead in range(1, 10):
                if (path, line + ahead) in self.sites:
                    return self.sites[(path, line + ahead)]
        for back in range(1, 40):  # multi-line `use` list: the `pub use` line is above
            if (path, line - back) in self.sites:
                return self.sites[(path, line - back)]
        return None

    def targets(self, diag, fields, names):
        """The sites a privacy diagnostic is about."""
        found = []
        message = diag.get("message", "")
        fm = FIELD_MSG.search(message)
        if fm and (fm.group(2), fm.group(1)) in fields:
            found.append(fields[(fm.group(2), fm.group(1))])
        gm = FN_MSG.search(message) or CONST_MSG.search(message)
        if gm:
            candidates = names.get(gm.group(1), [])
            if len(candidates) > 1:
                self.ambiguous[gm.group(1)] = candidates
            found.extend(candidates)
        for path, line in self.note_spans(diag, self.root):
            site = self.site_at(path, line)
            if site:
                found.append(site)
        return found

    # -- the ladder ----------------------------------------------------------------
    def ladder(self, max_rounds):
        fields, names = self.field_index(), self.name_index()
        unmatched = []
        for round_no in range(1, max_rounds + 1):
            raised = set()
            for diag in self.check():
                code = (diag.get("code") or {}).get("code")
                if code not in PRIVACY_ERRORS | PRIVACY_LINTS:
                    continue
                sites = self.targets(diag, fields, names)
                if not sites:
                    unmatched.append((diag.get("rendered") or "")[:400])
                for site in sites:
                    key = (site.path, site.line)
                    if site.level < 2 and key not in raised:
                        site.raise_one()
                        raised.add(key)
            print(f"round {round_no}: raised {len(raised)}")
            if not raised:
                return unmatched
            self.write()
        raise SystemExit("did not converge; original files restored")

    def tighten_ambiguous(self):
        """Names with several declarations were raised together: try each alone."""
        tried = {id(s): s for sites in self.ambiguous.values() for s in sites}
        for site in tried.values():
            while site.level > 0:
                before = site.level
                site.lower_one()
                self.write()
                if self.errors():
                    while site.level < before:
                        site.raise_one()
                    self.write()
                    break

    def summary(self):
        counts = [sum(1 for s in self.sites.values() if s.level == lv) for lv in range(3)]
        print(f"private {counts[0]}, pub(super) {counts[1]}, {self.top} {counts[2]}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".", help="crate root holding Cargo.toml (default: cwd)")
    ap.add_argument("--src", default="src", help="source directory under the root")
    ap.add_argument("--top", choices=["pub", "pub(crate)"], default="pub",
                    help="widest rung. Use `pub` where clippy::redundant_pub_crate is on")
    ap.add_argument("--allow-lib", action="store_true",
                    help="run on a crate that has src/lib.rs (its public API may have outside users)")
    ap.add_argument("--max-rounds", type=int, default=20)
    ap.add_argument("--list-top", help="write the items left at the widest rung to this file")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    src = root / args.src
    if not (root / "Cargo.toml").is_file() or not src.is_dir():
        sys.exit(f"no Cargo.toml or {args.src}/ under {root}")
    if (src / "lib.rs").is_file() and not args.allow_lib:
        sys.exit("this crate has a lib.rs: its pub items may be used by other crates. Pass --allow-lib to go on.")
    dirty = subprocess.run(["git", "status", "--porcelain", "--", str(src)], cwd=root,
                           capture_output=True, text=True).stdout.strip()
    if dirty:
        sys.exit("commit or stash the changes under src/ first, so the result is a clean diff:\n" + dirty)

    narrower = Narrower(root, src, args.top)
    narrower.collect()
    print(f"{len(narrower.sites)} pub keywords found")
    if narrower.errors():
        sys.exit("the crate does not compile before any change; fix that first")
    try:
        narrower.write()
        unmatched = narrower.ladder(args.max_rounds)
        narrower.tighten_ambiguous()
        left = narrower.errors()
        if left:
            print("\n".join((d.get("rendered") or "")[:300] for d in left[:6]))
            raise SystemExit("errors remain; original files restored")
    except BaseException:
        narrower.restore()
        raise
    narrower.summary()
    if unmatched:
        print("privacy diagnostics that mapped to no `pub` keyword (handled by the compiler, check by hand):")
        for text in unmatched[:5]:
            print(text)
    if args.list_top:
        rows = [f"{s.path.relative_to(src)}:{s.line}" for s in narrower.sites.values() if s.level == 2]
        Path(args.list_top).write_text("\n".join(rows) + "\n")
    print("done. Run `cargo fmt` and the project's checks, then review `git diff`.")


if __name__ == "__main__":
    main()
