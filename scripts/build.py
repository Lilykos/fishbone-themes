#!/usr/bin/env python3
"""Build themes/*.json and terminal/*.json from palettes.json, after checking every contrast target.

    python3 scripts/build.py           # check, then write the theme files
    python3 scripts/build.py --check   # check only

Edit colours in palettes.json, never in themes/ or terminal/ (they are overwritten).
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# The window and terminal sit closer to mid-grey than the editor. At L*39 even pure white
# falls short of 7:1, so reserve that target for the editor and keep 6:1 on the other surfaces.
EDITOR, BODY, SECONDARY, SYNTAX = 7.0, 6.0, 4.5, 4.5
SELECTED, COMMENT_LINE = 3.0, 3.5  # code under the selection; a comment on the current line
SYNTAX_KEYS = ["keyword", "string", "func", "type", "number", "const", "deco", "tag", "attr", "red"]


def luminance(hex_colour):
    h = hex_colour.lstrip("#")
    channels = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    hi, lo = sorted([luminance(a), luminance(b)], reverse=True)
    return (hi + 0.05) / (lo + 0.05)


GIT_DECORATION = 3.0  # Orca drops a git decoration colour under 3:1 on the sidebar
ANSI_HUES = ["red", "green", "yellow", "blue", "magenta", "cyan"]

# Orca paints a theme's code editor only when Monaco's own syntax colours (comment, string,
# keyword, type, number) still reach 3:1 on the editor background; otherwise the whole editor
# falls back to Monaco's default theme. That is why the dark themes' editors are darker than their
# mid-tone chrome and terminal. 3.1 leaves a margin for rounding.
MONACO_BUILT_IN = {"light": ["#008000", "#a31515", "#0000ff", "#008080", "#098658"],
                   "dark": ["#608b4e", "#ce9178", "#569cd6", "#3dc9b0", "#b5cea8"]}
MONACO_GATE = 3.1


def over(colour, alpha, surface):
    """`colour` at `alpha` painted over the opaque `surface`, as an opaque hex colour."""
    a = [int(colour.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    s = [int(surface.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{round(x * alpha + y * (1 - alpha)):02x}" for x, y in zip(a, s))


def check(slug, p):
    rules = [("fg", "editor", EDITOR)] + [("fg", s, BODY) for s in ("bg", "sidebar", "wt", "card", "term")]
    rules += [("mfg", s, SECONDARY) for s in ("editor", "bg", "sidebar", "wt", "muted", "accentbg")]
    rules += [("fg", "accentbg", SECONDARY), ("fg", "muted", SECONDARY), ("pfg", "primary", SECONDARY)]
    # Monaco uses the accent fill for the current line. UI links and file states have their own
    # inks so syntax needn't be pushed towards black or white to work outside the editor.
    rules += [(k, s, SYNTAX) for k in SYNTAX_KEYS + ["var", "punct"] for s in ("editor", "accentbg")]
    # Selected code only needs to stay legible: the selection is a short-lived highlight.
    rules += [(k, "selection", SELECTED) for k in SYNTAX_KEYS + ["var", "punct", "comment"]]
    rules += [("comment", "editor", SYNTAX), ("comment", "accentbg", COMMENT_LINE)]
    rules += [(k, s, SECONDARY) for k in ("added", "modified", "removed", "link") for s in ("sidebar", "bg", "accentbg")]
    rules += [("link", "editor", SECONDARY), ("comment", "sidebar", GIT_DECORATION)]
    rules += [("primary", s, 3.0) for s in ("bg", "sidebar", "wt", "term")]
    failures = [
        f"{slug}: {fg} on {bg} is {contrast(p[fg], p[bg]):.2f}:1, needs {need}:1"
        for fg, bg, need in rules
        if contrast(p[fg], p[bg]) < need
    ]
    selected = p["selection"]
    if contrast(p["fg"], selected) < SECONDARY:
        failures.append(f"{slug}: text on the editor selection is {contrast(p['fg'], selected):.2f}:1, needs {SECONDARY}:1")
    # Orca's editor gate (see MONACO_GATE).
    failures += [
        f"{slug}: Monaco's built-in {c} is {contrast(c, p['editor']):.2f}:1 on the editor, so Orca would "
        f"drop the editor colours; needs {MONACO_GATE}:1"
        for c in MONACO_BUILT_IN[p["base"]]
        if contrast(c, p["editor"]) < MONACO_GATE
    ]
    # The terminal palette, on the terminal background (its own mid-tone, not the editor's).
    a = p["ansi"]
    term = ANSI_HUES + ["bright" + h.title() for h in ANSI_HUES] + ["brightBlack"]
    failures += [
        f"{slug}: terminal {k} is {contrast(a[k], p['term']):.2f}:1, needs {SECONDARY}:1"
        for k in term
        if contrast(a[k], p["term"]) < SECONDARY
    ]
    if contrast(p["fg"], a["selectionBackground"]) < SECONDARY:
        failures.append(f"{slug}: text on the terminal selection is {contrast(p['fg'], a['selectionBackground']):.2f}:1")
    failures += [f"{slug}: chat {name} is {ratio:.2f}:1, needs {SECONDARY}:1, so Orca would drop the chat colours"
                 for name, ratio in chat_contrasts(p).items() if ratio < SECONDARY]
    return failures


# Use the actual 8-bit tint for both the checks and the emitted diff tokens.
DIFF_ALPHA = 14


def chat_contrasts(p):
    """Check Orca's derived chat colours on the surfaces emitted by tokens()."""
    dark = p["base"] == "dark"
    canvas = over(p["fg"], 0.05 if dark else 0.0, p["bg"])
    body = over(p["fg"], 0.88, canvas)
    code = over(p["fg"], 0.85, canvas)
    link = over(p["link"], 0.7, p["fg"])
    muted = p.get("chatMuted", p["mfg"])
    pairs = {
        "secondary text on host badges": contrast(p["mfg"], over(p["accentbg"], 0.8 if dark else 1.0, p["wt"])),
        "secondary text": contrast(muted, canvas),
        "body text": contrast(body, canvas),
        "links": contrast(link, canvas),
        "secondary text on code blocks": contrast(muted, p["card"]),
        "text on code blocks": contrast(body, p["card"]),
        "code": contrast(code, p["card"]),
        "your messages": contrast(over(p["fg"], 0.98, canvas), p["accentbg"]),
        "bold in your messages": contrast(body, p["accentbg"]),
        "links in your messages": contrast(link, p["accentbg"]),
        "inline code": contrast(code, p["editor"]),
        "inline links": contrast(link, p["editor"]),
    }
    for side in ("added", "removed"):
        text = over(p[side], 0.7, p["fg"])
        for name, surface in (("chat", canvas), ("code blocks", p["card"])):
            pairs[f"{side} lines in {name}"] = contrast(text, over(p[side], DIFF_ALPHA / 255, surface))
    return pairs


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
        "--worktree-sidebar-active": p["accentbg"],
        "--worktree-sidebar-accent": p["accentbg"],
        "--worktree-sidebar-accent-foreground": p["fg"],
        "--worktree-sidebar-border": p["border"],
        "--worktree-sidebar-ring": p["primary"],
        # Tabs: the strip is the chrome, the active tab is the editor it opens onto.
        "--tab-bar": p["bg"],
        "--tab-active": p["editor"],
        "--tab-active-foreground": p["fg"],
        "--tab-active-indicator": p["primary"],
        "--tab-inactive": p["bg"],
        "--tab-inactive-foreground": p["mfg"],
        "--text-link": p["link"],
        "--chat-user-message": p["accentbg"],
        "--chat-code-block": p["card"],
        "--chat-inline-code": p["editor"],
        "--chat-muted-foreground": p.get("chatMuted", p["mfg"]),
        "--chat-selection": p["primary"],
        "--chat-selection-foreground": p["pfg"],
        "--editor-selection": p["selection"],
        "--diff-added": p["added"],
        "--diff-removed": p["removed"],
        "--git-decoration-added": p["added"],
        "--git-decoration-untracked": p["added"],
        "--git-decoration-modified": p["modified"],
        "--git-decoration-deleted": p["removed"],
        "--git-decoration-renamed": p["link"],
        "--git-decoration-copied": p["link"],
        "--git-decoration-ignored": p["comment"],
        "--diff-added-background": p["added"] + f"{DIFF_ALPHA:02x}",
        "--diff-removed-background": p["removed"] + f"{DIFF_ALPHA:02x}",
    }


def terminal(p):
    return {"schemaVersion": 1, "mode": p["base"],
            "terminal": {"background": p["term"], "foreground": p["fg"], **p["ansi"]}}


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
    palettes = json.loads(Path(os.environ.get("PALETTES") or ROOT / "palettes.json").read_text())
    failures = [f for slug, p in palettes.items() for f in check(slug, p)]
    if failures:
        print("Contrast check failed:\n  " + "\n  ".join(failures))
        sys.exit(1)
    print(f"Contrast check passed for {len(palettes)} themes.")
    if "--check" in sys.argv:
        return
    (ROOT / "terminal").mkdir(exist_ok=True)
    for slug, p in palettes.items():
        theme = {"schemaVersion": 1, "base": p["base"], "tokens": tokens(p), "tokenColors": token_colors(p)}
        (ROOT / "themes" / f"{slug}.json").write_text(json.dumps(theme, indent=2) + "\n")
        (ROOT / "terminal" / f"{slug}.json").write_text(json.dumps(terminal(p), indent=2) + "\n")
        print(f"  wrote themes/{slug}.json and terminal/{slug}.json")


if __name__ == "__main__":
    main()
