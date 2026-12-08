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


def selection_alpha(p):
    # The dark themes' accents are light, so a stronger selection lifts the background too far
    # under the text: 24% is the most that keeps 4.5:1 in all three (Bluefin is the tightest).
    return 0.24 if p["base"] == "dark" else 0.20


def check(slug, p):
    rules = [("fg", s, BODY) for s in ("editor", "bg", "sidebar", "wt")] + [("fg", "card", CARD)]
    rules += [("mfg", s, SECONDARY) for s in ("editor", "bg", "sidebar", "wt")]
    rules += [("fg", "accentbg", SECONDARY), ("pfg", "primary", SECONDARY)]
    rules += [(k, s, SYNTAX) for k in SYNTAX_KEYS + ["var", "punct"] for s in ("editor", "bg")]
    rules += [("comment", s, COMMENT) for s in ("editor", "bg")]
    rules += [(k, "sidebar", GIT_DECORATION) for k in ("string", "type", "red", "func", "comment")]
    failures = [
        f"{slug}: {fg} on {bg} is {contrast(p[fg], p[bg]):.2f}:1, needs {need}:1"
        for fg, bg, need in rules
        if contrast(p[fg], p[bg]) < need
    ]
    # Text over the editor selection, as Orca checks it: the translucent fill painted over the editor.
    selected = over(p["primary"], selection_alpha(p), p["editor"])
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
    term = [(k, SECONDARY) for k in ANSI_HUES + ["bright" + h.title() for h in ANSI_HUES]] + [("brightBlack", COMMENT)]
    failures += [
        f"{slug}: terminal {k} is {contrast(a[k], p['term']):.2f}:1, needs {need}:1"
        for k, need in term
        if contrast(a[k], p["term"]) < need
    ]
    if contrast(p["fg"], p["term"]) < BODY:
        failures.append(f"{slug}: terminal text is {contrast(p['fg'], p['term']):.2f}:1, needs {BODY}:1")
    if contrast(p["fg"], a["selectionBackground"]) < SECONDARY:
        failures.append(f"{slug}: text on the terminal selection is {contrast(p['fg'], a['selectionBackground']):.2f}:1")
    failures += [f"{slug}: chat {name} is {ratio:.2f}:1, needs {SECONDARY}:1, so Orca would drop the chat colours"
                 for name, ratio in chat_contrasts(p).items() if ratio < SECONDARY]
    return failures


def chat_contrasts(p):
    """Orca drops a theme colour when one of its pairs falls under 4.5:1 (plugin-theme-contrast-rules.ts), and
    a dropped --muted-foreground even takes --background with it, which paints the agent chat black. These are
    the pairs a mid-tone theme is most likely to miss, with the chat colours mixed as Orca's main.css mixes them."""
    dark = p["base"] == "dark"
    canvas = over(p["fg"], 0.05 if dark else 0.0, p["bg"])
    code = over(p["fg"], 0.035 if dark else 0.02, canvas)
    user = over(p["fg"], 0.07 if dark else 0.04, canvas)
    muted = p.get("chatMuted") or over(p["mfg"], 0.83 if dark else 1.0, canvas)
    pairs = {
        "secondary text on quiet fills": contrast(p["mfg"], p["muted"]),
        "secondary text on host badges": contrast(p["mfg"], over(p["accentbg"], 0.8 if dark else 1.0, p["wt"])),
        "secondary text": contrast(muted, canvas),
        "secondary text on code blocks": contrast(muted, code),
        "text on code blocks": contrast(over(p["fg"], 0.88, canvas), code),
        "code": contrast(over(p["fg"], 0.85, canvas), code),
        "your messages": contrast(over(p["fg"], 0.98, canvas), user),
    }
    if dark:
        pairs["selected text in your messages"] = contrast(p["fg"], over(p["primary"], DARK_CHAT_SELECTION_ALPHA, user))
        pairs["inline code in your messages"] = contrast(over(p["fg"], 0.85, canvas), p["editor"])
        # Chat diff rows: the diff hue mixed 70% into the text, on the theme's line tint over the chat.
        for side, key in (("added", "string"), ("removed", "red")):
            pairs[f"{side} lines in chat diffs"] = contrast(over(p[key], 0.7, p["fg"]), over(p[key], DARK_DIFF_ALPHA, canvas))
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
        "--text-link": p["func"],
        "--editor-selection": p["primary"] + f"{round(selection_alpha(p) * 255):02x}",
        "--diff-added": p["string"],
        "--diff-removed": p["red"],
        "--git-decoration-added": p["string"],
        "--git-decoration-untracked": p["string"],
        "--git-decoration-modified": p["type"],
        "--git-decoration-deleted": p["red"],
        "--git-decoration-renamed": p["func"],
        "--git-decoration-copied": p["func"],
        "--git-decoration-ignored": p["comment"],
        **(dark_chat_tokens(p) if p["base"] == "dark" else {}),
    }


# How strongly the dark themes' chat selection and diff lines tint the chat. Orca's own derived tints are
# made for a near-black canvas; on a mid-tone one they leave the text on them under 4.5:1, and Orca then
# drops the theme's colours (a dropped --muted-foreground even takes --background, and the chat goes black).
DARK_CHAT_SELECTION_ALPHA = 0.13
DARK_DIFF_ALPHA = 0.07


def dark_chat_tokens(p):
    return {
        # The chat's secondary text sits on a canvas a step lighter than --background.
        "--chat-muted-foreground": p["chatMuted"],
        # Inline code sits on your own messages too: the darker editor colour keeps it readable there.
        "--chat-inline-code": p["editor"],
        "--chat-selection": p["primary"] + f"{round(DARK_CHAT_SELECTION_ALPHA * 255):02x}",
        "--diff-added-background": p["string"] + f"{round(DARK_DIFF_ALPHA * 255):02x}",
        "--diff-removed-background": p["red"] + f"{round(DARK_DIFF_ALPHA * 255):02x}",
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
