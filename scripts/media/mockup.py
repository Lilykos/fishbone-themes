"""Mockups of each fishbone theme: an Orca-like window drawn in the theme's colours, for the listing images.
Not a real screenshot: Orca isn't involved. render.sh runs it.

    python3 scripts/media/mockup.py <out dir>    writes <slug>.html and <slug>.png (the window alone, 1520x920)
"""
import html, json, os, subprocess, sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.abspath(sys.argv[1])
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
P = json.load(open(os.environ.get("PALETTES") or os.path.join(REPO, "palettes.json")))  # PALETTES=<file> for candidates
os.makedirs(OUT, exist_ok=True)

K, S, F, TY, N, C, D, PU, V, CO = "keyword", "string", "func", "type", "number", "const", "deco", "punct", "var", "comment"
CODE = [
    [(CO, "// fishbone Progress: keep the dashboard live")],
    [(K, "import"), (PU, " { "), (V, "readFile"), (PU, " } "), (K, "from "), (S, '"node:fs/promises"'), (PU, ";")],
    [],
    [(D, "@panel"), (PU, "("), (S, '"progress"'), (PU, ")")],
    [(K, "export class "), (TY, "ProgressBoard"), (K, " implements "), (TY, "Board"), (PU, " {")],
    [(K, "  private readonly "), (V, "steps"), (PU, ": "), (TY, "Step"), (PU, "[] = [];")],
    [(K, "  static "), (C, "MAX_STEPS"), (PU, " = "), (N, "42"), (PU, ";")],
    [],
    [(K, "  async "), (F, "load"), (PU, "("), (V, "path"), (PU, ": "), (TY, "string"), (PU, "): "), (TY, "Promise"), (PU, "<"), (TY, "number"), (PU, "> {")],
    [(K, "    const "), (V, "raw"), (PU, " = "), (K, "await "), (F, "readFile"), (PU, "("), (V, "path"), (PU, ", "), (S, '"utf8"'), (PU, ");")],
    [(K, "    const "), ("sel", "done"), (PU, " = "), (V, "raw"), (PU, "."), (F, "match"), (PU, "("), (S, "/^- \\[x\\]/gm"), (PU, ")?."), (V, "length"), (PU, " ?? "), (N, "0"), (PU, ";")],
    [(CO, "    // never more than the board can show")],
    [(K, "    return "), (TY, "Math"), (PU, "."), (F, "min"), (PU, "("), (V, "done"), (PU, ", "), (TY, "ProgressBoard"), (PU, "."), (C, "MAX_STEPS"), (PU, ");")],
    [(PU, "  }")],
    [(PU, "}")],
]
TERM = [
    [("cyan", "❯ "), ("fg", "git log --oneline -3")],
    [("yellow", "d513edf "), ("cyan", "(HEAD -> "), ("green", "fishbone-ui"), ("cyan", ") "), ("fg", "Darker editors")],
    [("yellow", "b9ba252 "), ("fg", "Add matching terminal palettes")],
    [("cyan", "❯ "), ("fg", "python3 scripts/build.py --check")],
    [("fg", "Contrast check "), ("green", "passed"), ("fg", " for 10 themes.")],
    [("cyan", "❯ "), ("cursor", "")],
]
FILES = [("▾ themes", 0, None), ("bluefin.json", 1, "modified"), ("harbor-fog.json", 1, None), ("oyster.json", 1, "modified"),
         ("shoal.json", 1, None), ("▾ terminal", 0, None), ("shoal.json", 1, "added"), ("old-palette.json", 1, "deleted"),
         ("▾ scripts", 0, None), ("build.py", 1, "modified"), ("palettes.json", 0, None), (".DS_Store", 0, "ignored")]
GIT = {"modified": "type", "added": "string", "deleted": "red", "ignored": "comment"}
WORKTREES = [("fishbone-themes", "fishbone-ui", "primary", True), ("fishbone-progress", "main", "string", False),
             ("fishbone-design", "main", "type", False), ("fishbone-usage", "main", "string", False)]


def esc(t):
    return html.escape(t)


def page(slug, p):
    a = p["ansi"]
    v = {**{k: p[k] for k in ("bg", "editor", "term", "sidebar", "wt", "card", "border", "accentbg", "fg", "mfg",
                              "primary", "pfg", "comment", "keyword", "string", "func", "type", "number", "const",
                              "deco", "punct", "var", "red")}, **{f"a-{k}": c for k, c in a.items()}}
    sel_alpha = 0.24 if p["base"] == "dark" else 0.20
    style = ";".join(f"--{k}:{c}" for k, c in v.items())
    code = "".join(
        f'<div class="ln{" cur" if i == 10 else ""}"><span class="no">{i}</span><span>'
        + ("".join(f'<span class="t-{c}">{esc(t)}</span>' for c, t in line) or "&nbsp;") + "</span></div>"
        for i, line in enumerate(CODE, 1))
    swatches = "".join(f'<i style="background:var(--a-{n})"></i>' for n in
                       ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]) + "<br>" + "".join(
        f'<i style="background:var(--a-{n})"></i>' for n in
        ["brightBlack", "brightRed", "brightGreen", "brightYellow", "brightBlue", "brightMagenta", "brightCyan", "brightWhite"])
    term = "".join("<div>" + "".join(
        f'<span class="cursor"></span>' if c == "cursor" else f'<span style="color:var(--{"fg" if c == "fg" else "a-" + c})">{esc(t)}</span>'
        for c, t in line) + "</div>" for line in TERM)
    files = "".join(
        f'<div class="f{" on" if n == "build.py" else ""}" style="padding-left:{8 + d * 12}px;{"color:var(--" + GIT[g] + ")" if g else ""}'
        f'{";text-decoration:line-through" if g == "deleted" else ""}">{esc(n)}{"<b>" + g[0].upper() + "</b>" if g and g != "ignored" else ""}</div>'
        for n, d, g in FILES)
    wts = "".join(f'<div class="wt{" on" if on else ""}"><span class="dot" style="background:var(--{c})"></span><div>'
                  f'<div class="wn">{n}</div><div class="wb">⎇ {b}</div></div></div>' for n, b, c, on in WORKTREES)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0}}
html,body{{width:760px;height:460px;overflow:hidden;background:transparent}}
body{{font:11px/1.4 -apple-system,BlinkMacSystemFont,"Helvetica Neue",sans-serif}}
.win{{width:760px;height:460px;border-radius:10px;overflow:hidden;background:var(--bg);color:var(--fg);border:1px solid var(--border);
  display:flex;flex-direction:column}}
.bar{{height:28px;display:flex;align-items:center;gap:6px;padding:0 10px;background:var(--wt);border-bottom:1px solid var(--border);flex:none}}
.tl{{width:10px;height:10px;border-radius:50%;background:var(--border)}}
.ttl{{flex:1;text-align:center;color:var(--mfg);font-size:10.5px}}
.pill{{font-size:10px;padding:2px 8px;border-radius:99px;background:var(--primary);color:var(--pfg);font-weight:600}}
.body{{flex:1;display:flex;min-height:0}}
aside{{padding:8px 6px;font-size:10.5px;flex:none}}
.wts{{width:150px;background:var(--wt);border-right:1px solid var(--border)}}
.tree{{width:132px;background:var(--sidebar);border-right:1px solid var(--border)}}
.lab{{font-size:9px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--mfg);padding:2px 6px 6px}}
.wt{{display:flex;gap:7px;padding:5px 6px;border-radius:6px;margin-bottom:2px}}.wt.on{{background:var(--accentbg)}}
.wn{{white-space:nowrap}}.wb{{color:var(--mfg);font-size:9.5px}}
.dot{{width:7px;height:7px;border-radius:50%;margin-top:4px;flex:none}}
.f{{padding:2.5px 6px;border-radius:5px;white-space:nowrap;display:flex;justify-content:space-between}}.f.on{{background:var(--accentbg)}}
.f b{{font-weight:600;font-size:9.5px}}
main{{flex:1;min-width:0;display:flex;flex-direction:column;background:var(--editor)}}
.tabs{{display:flex;background:var(--bg);border-bottom:1px solid var(--border);font-size:10.5px;flex:none}}
.tab{{padding:6px 12px;color:var(--mfg);border-right:1px solid var(--border)}}
.tab.on{{background:var(--editor);color:var(--fg);box-shadow:inset 0 2px 0 var(--primary)}}
.term-tab .tab.on{{background:var(--term)}}
.code{{flex:1;padding:4px 0;font:10.5px/1.5 "SF Mono",ui-monospace,Menlo,monospace;overflow:hidden}}
.ln{{display:flex;white-space:pre}}.ln.cur{{background:color-mix(in srgb,var(--fg) 7%,transparent)}}
.no{{width:32px;text-align:right;padding-right:12px;color:var(--mfg);opacity:.75;flex:none}}.cur .no{{color:var(--fg);opacity:1}}
.t-comment{{color:var(--comment);font-style:italic}}.t-keyword{{color:var(--keyword)}}.t-string{{color:var(--string)}}.t-func{{color:var(--func)}}
.t-type{{color:var(--type)}}.t-number{{color:var(--number)}}.t-const{{color:var(--const)}}.t-deco{{color:var(--deco)}}.t-punct{{color:var(--punct)}}.t-var{{color:var(--var)}}
.t-sel{{color:var(--var);background:color-mix(in srgb,var(--primary) {round(sel_alpha * 100)}%,transparent);border-radius:2px}}
.term-tab{{border-top:1px solid var(--border)}}
.term{{height:112px;flex:none;background:var(--term);padding:8px 12px;font:10.5px/1.5 "SF Mono",ui-monospace,Menlo,monospace;display:flex;gap:18px}}
.term .out div{{white-space:pre}}
.sw{{line-height:0;flex:none}}.sw i{{display:inline-block;width:16px;height:16px;border-radius:3px;margin:0 3px 3px 0}}
.cursor{{display:inline-block;width:6px;height:12px;vertical-align:-2px;background:var(--a-cursor)}}
.status{{height:20px;display:flex;align-items:center;gap:14px;padding:0 10px;font-size:9.5px;background:var(--wt);color:var(--mfg);border-top:1px solid var(--border);flex:none}}
.status .sp{{flex:1}}
</style></head><body style="{style}"><div class="win">
<div class="bar"><span class="tl"></span><span class="tl"></span><span class="tl"></span><span class="ttl">fishbone-themes — Orca</span><span class="pill">{esc(p['title'])}</span></div>
<div class="body">
 <aside class="wts"><div class="lab">Workspaces</div>{wts}</aside>
 <aside class="tree"><div class="lab">Explorer</div>{files}</aside>
 <main>
  <div class="tabs"><div class="tab on">progress-board.ts</div><div class="tab">palettes.json</div><div class="tab">README.md</div></div>
  <div class="code">{code}</div>
  <div class="tabs term-tab"><div class="tab on">Terminal</div><div class="tab">Output</div></div>
  <div class="term"><div class="sw">{swatches}</div><div class="out">{term}</div></div>
 </main>
</div>
<div class="status"><span>⎇ fishbone-ui</span><span>TypeScript</span><span>Ln 11, Col 11</span><span class="sp"></span><span>fishbone {esc(p['title'])}</span></div>
</div></body></html>"""


for slug, p in P.items():
    src = os.path.join(OUT, f"{slug}.html")
    open(src, "w").write(page(slug, p))
    png = os.path.join(OUT, f"{slug}.png")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    "--window-size=760,460", "--default-background-color=00000000", f"--screenshot={png}", f"file://{src}"], capture_output=True, check=True)
    print(png, os.path.getsize(png))
