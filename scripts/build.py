#!/usr/bin/env python3
"""Build themes/*.json from palettes.json, after checking every contrast target.

    python3 scripts/build.py           # check, then write the theme files
    python3 scripts/build.py --check   # check only

Edit colours in palettes.json, never in themes/ (it is overwritten).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Minimum WCAG contrast ratios, measured against the surfaces each colour sits on. Cards (popovers,
# menus) are raised and lighter in the dark themes, so they get 6:1: meeting 7:1 there would push
# the dark themes' text to pure white, the glare these themes exist to avoid.
BODY, CARD, SECONDARY, SYNTAX, COMMENT = 7.0, 6.0, 4.5, 4.5, 4.2
SYNTAX_KEYS = ["keyword", "string", "func", "type", "number", "const", "deco", "tag", "attr", "red"]


def luminance(hex_colour):
    h = hex_colour.lstrip("#")
    channels = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    hi, lo = sorted([luminance(a), luminance(b)], reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def check(slug, p):
    rules = [("fg", s, BODY) for s in ("editor", "bg", "sidebar", "wt")] + [("fg", "card", CARD)]
    rules += [("mfg", s, SECONDARY) for s in ("editor", "bg", "sidebar", "wt")]
    rules += [("fg", "accentbg", SECONDARY), ("pfg", "primary", SECONDARY)]
    rules += [(k, s, SYNTAX) for k in SYNTAX_KEYS + ["var", "punct"] for s in ("editor", "bg")]
    rules += [("comment", s, COMMENT) for s in ("editor", "bg")]
    return [
        f"{slug}: {fg} on {bg} is {contrast(p[fg], p[bg]):.2f}:1, needs {need}:1"
        for fg, bg, need in rules
        if contrast(p[fg], p[bg]) < need
    ]


def tokens(p):
    return {
        "--background": p["bg"],
        "--editor-surface": p["editor"],
        "--foreground": p["fg"],
        "--card": p["card"],
        "--card-foreground": p["fg"],
        "--popover": p["card"],
        "--popover-foreground": p["fg"],
        "--primary": p["primary"],
        "--primary-foreground": p["pfg"],
        "--secondary": p["muted"],
        "--secondary-foreground": p["fg"],
        "--muted": p["muted"],
        "--muted-foreground": p["mfg"],
        "--accent": p["accentbg"],
        "--accent-foreground": p["fg"],
        "--border": p["border"],
        "--input": p["border"],
        "--ring": p["primary"],
        "--chart-1": p["primary"],
        "--chart-2": p["string"],
        "--chart-3": p["func"],
        "--chart-4": p["type"],
        "--chart-5": p["number"],
        "--sidebar": p["sidebar"],
        "--sidebar-foreground": p["fg"],
        "--sidebar-primary": p["primary"],
        "--sidebar-primary-foreground": p["pfg"],
        "--sidebar-accent": p["accentbg"],
        "--sidebar-accent-foreground": p["fg"],
        "--sidebar-border": p["border"],
        "--sidebar-ring": p["primary"],
        "--worktree-sidebar": p["wt"],
        "--worktree-sidebar-foreground": p["fg"],
        "--worktree-sidebar-accent": p["accentbg"],
        "--worktree-sidebar-accent-foreground": p["fg"],
        "--worktree-sidebar-border": p["border"],
        "--worktree-sidebar-ring": p["primary"],
    }


def rule(name, scope, colour=None, style=None):
    settings = {}
    if colour:
        settings["foreground"] = colour
    if style is not None:
        settings["fontStyle"] = style
    return {"name": name, "scope": scope, "settings": settings}


def token_colors(p):
    return [
        rule("Comments", ["comment", "punctuation.definition.comment"], p["comment"], "italic"),
        rule("Keywords", ["keyword", "storage.type", "storage.modifier", "variable.language"], p["keyword"]),
        rule("Operators", ["keyword.operator", "punctuation.accessor"], p["punct"]),
        rule("Strings", ["string", "punctuation.definition.string", "markup.inline.raw", "markup.raw"], p["string"]),
        rule("Escapes and regular expressions", ["constant.character.escape", "string.regexp"], p["const"]),
        rule("Numbers", ["constant.numeric"], p["number"]),
        rule("Constants", ["constant", "support.constant", "variable.other.constant"], p["const"]),
        rule("Functions", ["entity.name.function", "support.function", "meta.function-call", "variable.function"], p["func"]),
        rule("Types", ["entity.name.type", "entity.name.class", "entity.name.namespace", "entity.other.inherited-class", "support.type", "support.class"], p["type"]),
        rule("Variables", ["variable", "variable.parameter", "support.variable"], p["var"]),
        rule("Properties", ["variable.other.property", "variable.other.object.property", "meta.object-literal.key"], p["attr"]),
        rule("Punctuation", ["punctuation", "meta.brace"], p["punct"]),
        rule("Tags", ["entity.name.tag"], p["tag"]),
        rule("Attributes and keys", ["entity.other.attribute-name", "support.type.property-name"], p["attr"]),
        rule("Decorators", ["meta.decorator", "entity.name.function.decorator", "storage.type.annotation"], p["deco"]),
        rule("Headings", ["markup.heading", "entity.name.section"], p["func"], "bold"),
        rule("Bold", ["markup.bold"], style="bold"),
        rule("Italic", ["markup.italic"], style="italic"),
        rule("Links", ["markup.underline.link", "string.other.link"], p["func"], "underline"),
        rule("Quotes", ["markup.quote"], p["comment"], "italic"),
        rule("Inserted", ["markup.inserted"], p["string"]),
        rule("Changed", ["markup.changed"], p["type"]),
        rule("Deleted", ["markup.deleted"], p["red"]),
        rule("Invalid", ["invalid", "message.error"], p["red"]),
    ]


def main():
    palettes = json.loads((ROOT / "palettes.json").read_text())
    failures = [f for slug, p in palettes.items() for f in check(slug, p)]
    if failures:
        print("Contrast check failed:\n  " + "\n  ".join(failures))
        sys.exit(1)
    print(f"Contrast check passed for {len(palettes)} themes.")
    if "--check" in sys.argv:
        return
    for slug, p in palettes.items():
        theme = {"schemaVersion": 1, "base": p["base"], "tokens": tokens(p), "tokenColors": token_colors(p)}
        (ROOT / "themes" / f"{slug}.json").write_text(json.dumps(theme, indent=2) + "\n")
        print(f"  wrote themes/{slug}.json")


if __name__ == "__main__":
    main()
