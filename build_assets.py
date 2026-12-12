"""Generates every SVG in ./assets (a dark + light version of each).

  python build_assets.py              rebuild everything (fetches live contributions if it can)
  python build_assets.py --activity   rebuild only the contribution heatmap (used by the daily workflow)

Edit the DATA section below, run the script, commit the new SVGs.
"""
import json
import re
import sys
import urllib.request
from datetime import date, timedelta
from pathlib import Path
from xml.sax.saxutils import escape as esc

ROOT = Path(__file__).parent
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)

# ───────────────────────── DATA ─────────────────────────
WORK_ACCOUNT = "akhilash-dev"          # account whose contributions are shown
LEETCODE_COUNT = "50+"                 # shown on the LeetCode card; update when your count changes
ROLES = ["AI/ML Engineer", "Full-Stack Developer", "AI & Data Science Student", "DevOps Enthusiast"]

LINKS = [  # (file, label, tile colour key or hex, glyph, glyph colour or None for theme default)
    ("link-portfolio", "Portfolio", "teal", "P", None),
    ("link-linkedin", "LinkedIn", "#0a66c2", "in", "#ffffff"),
    ("link-leetcode", "LeetCode", "#ffa116", "LC", "#1a1a1a"),
    ("link-gfg", "GeeksforGeeks", "#2f8d46", "G", "#ffffff"),
    ("link-email", "Email", "coral", "@", None),
]

REPOS = [  # (name, language colour) for the scrolling ticker
    ("Captain-s-Call", "#3178c6"), ("overdrive-fantasy", "#d4b106"), ("EDA-Assignment", "#da5b0b"),
    ("HOME_EASE", "#d4b106"), ("TRUST-SHEILD", "#3572a5"), ("PORTFOLIO", "#e34c26"), ("3d_World", "#d4b106"),
]

AWARDS = [  # (rank, place label, event lines, host lines, year, medal colour key)
    ("1", "1ST PLACE", ["Techno Kreaction", "3.0 Hackathon"], ["PPG College", ""], "2025", "gold"),
    ("2", "2ND PLACE", ["Hackering 2.0", "Hackathon"], ["RV Institute of Technology", "and Management"], "2026", "silver"),
    ("3", "3RD PLACE", ["Dev Spark", "Hackathon"], ["KPR Institute of", "Engineering and Technology"], "2025", "bronze"),
    ("10", "TOP 10 OF 750", ["THREX", "Hackathon"], ["SRM University", ""], "2026", "teal"),
]

STACK = [
    ("Languages", ["Java", "JavaScript", "TypeScript", "Python", "SQL", "Kotlin", "C"], "teal"),
    ("Frontend", ["React", "Tailwind CSS", "D3.js", "HTML / CSS"], "coral"),
    ("Backend", ["Node.js", "NestJS", "Flask", "FastAPI", "REST APIs"], "teal"),
    ("Data", ["PostgreSQL", "Redis", "MongoDB", "Prisma"], "coral"),
    ("AI / ML", ["Mastra", "LightGBM", "Scikit-learn", "NLP", "RAG", "Agentic AI"], "teal"),
    ("Tools", ["Git", "Playwright", "CI/CD", "Microservices", "System Design"], "coral"),
]

# ───────────────────────── THEMES ─────────────────────────
# `card` is the exact colour of GitHub's page background so cards blend in; `inset` is the panel inside.
THEMES = {
    "dark": dict(ink="#e6edf3", muted="#9198a1", faint="#6e7681", card="#0d1117", inset="#151b23",
                 line="#30363d", teal="#35d9be", coral="#ff8a6b", danger="#ff6b6b", onaccent="#0d1117",
                 gold="#e3b341", silver="#b1bac4", bronze="#d08a54",
                 heat=["#161b22", "#0e4a43", "#128273", "#27b8a2", "#5ff0d6"]),
    "light": dict(ink="#1f2328", muted="#59636e", faint="#818b98", card="#ffffff", inset="#f6f8fa",
                  line="#d1d9e0", teal="#0b7f72", coral="#c4452b", danger="#cf222e", onaccent="#ffffff",
                  gold="#bf8700", silver="#6e7781", bronze="#a0572a",
                  heat=["#ebedf0", "#b8ece4", "#6dd5c8", "#2aa89a", "#0f766e"]),
}
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "'SFMono-Regular', ui-monospace, Consolas, 'Liberation Mono', monospace"
W = 830


def svg(w, h, body, title, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title><style>{css}</style>{body}</svg>')


def kf(name, *frames):
    return "@keyframes %s{%s}" % (name, "".join(f"{sel}{{{body}}}" for sel, body in frames))


def tw(text, size, factor=0.6):
    return len(text) * size * factor


def chip(t, x, y, label, color):
    w = int(tw(label, 11, 0.62) + 20)
    return (f'<rect x="{x}" y="{y}" width="{w}" height="22" rx="11" fill="{t[color]}" fill-opacity=".10" '
            f'stroke="{t[color]}" stroke-opacity=".5"/>'
            f'<text x="{x + w/2}" y="{y + 15}" text-anchor="middle" font-family="{MONO}" font-size="11" '
            f'fill="{t["ink"]}">{esc(label)}</text>'), w


def quiet_chip(t, x, y, label):
    w = int(tw(label, 10.5, 0.62) + 18)
    return (f'<rect x="{x+.5}" y="{y+.5}" width="{w}" height="22" rx="6" fill="none" stroke="{t["line"]}"/>'
            f'<text x="{x + w/2 + .5}" y="{y + 15}" text-anchor="middle" font-family="{MONO}" font-size="10.5" '
            f'fill="{t["muted"]}">{esc(label)}</text>'), w + 1


# ───────────────────────── HERO ─────────────────────────
def hero(t):
    n = len(ROLES)
    keep = 100 / n
    T = 12  # demo loop length in seconds
    css = "".join([
        ".role{opacity:0;animation:cycle %ss infinite}" % (n * 3),
        "".join(f".r{i}{{animation-delay:{i*3}s}}" for i in range(n)),
        kf("cycle", ("0%", "opacity:0;transform:translateY(8px)"), (f"4%,{keep-4:.1f}%", "opacity:1;transform:translateY(0)"),
           (f"{keep:.1f}%,100%", "opacity:0;transform:translateY(-8px)")),
        ".cur{animation:blink 1s steps(1) infinite}", kf("blink", ("50%", "opacity:0")),
        ".pulse{animation:pulse 2.2s ease-in-out infinite}", kf("pulse", ("0%,100%", "opacity:1"), ("50%", "opacity:.3")),
        # demo
        f".demo{{animation:demo {T}s linear infinite}}",
        kf("demo", ("0%", "opacity:0"), ("2%,92%", "opacity:1"), ("98%,100%", "opacity:0")),
        f".c1{{animation:c1 {T}s linear infinite}}", kf("c1", ("0%,3%", "transform:translateX(0)"), ("20%,98%", "transform:translateX(304px)"), ("100%", "transform:translateX(0)")),
        f".c2{{animation:c2 {T}s linear infinite}}", kf("c2", ("0%,24%", "transform:translateX(0)"), ("38%,98%", "transform:translateX(304px)"), ("100%", "transform:translateX(0)")),
        f".c3{{animation:c3 {T}s linear infinite}}", kf("c3", ("0%,40%", "transform:translateX(0)"), ("54%,98%", "transform:translateX(304px)"), ("100%", "transform:translateX(0)")),
        f".vfy{{animation:vfy {T}s linear infinite}}", kf("vfy", ("0%,54%", "opacity:0"), ("56%,74%", "opacity:1"), ("76%,100%", "opacity:0")),
        f".ok{{animation:ok {T}s linear infinite}}", kf("ok", ("0%,76%", "opacity:0"), ("78%,94%", "opacity:1"), ("98%,100%", "opacity:0")),
        ".bar{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0)}",
    ] + [f".b{i}{{animation:b{i} {T}s ease-out infinite}}" + kf(f"b{i}", (f"0%,{58 + i * 3}%", "transform:scaleY(0)"),
                                                           (f"{68 + i * 3}%,97%", "transform:scaleY(1)"), ("100%", "transform:scaleY(0)"))
         for i in range(4)])
    roles = "".join(
        f'<text class="role r{i}" x="4" y="158" font-family="{MONO}" font-size="20" fill="{t["teal"]}">'
        f'{esc(r)}<tspan class="cur">_</tspan></text>' for i, r in enumerate(ROLES))
    heights = [20, 38, 26, 15]
    bars = "".join(
        f'<rect class="bar b{i}" x="{28 + i*38}" y="{196 - h}" width="26" height="{h}" rx="4" fill="{t["teal"] if i == 1 else t["line"]}"/>'
        f'<text x="{41 + i*38}" y="208" text-anchor="middle" font-family="{MONO}" font-size="8" fill="{t["faint"]}">{lab}</text>'
        for i, (h, lab) in enumerate(zip(heights, ["N", "S", "E", "W"])))
    demo = f"""
<g transform="translate(486 10)">
  <rect width="342" height="216" rx="14" fill="{t['inset']}" stroke="{t['line']}"/>
  <text x="18" y="26" font-family="{MONO}" font-size="9" fill="{t['faint']}">ASK YOUR DATA, IN PLAIN ENGLISH</text>
  <circle class="pulse" cx="324" cy="22" r="3" fill="{t['teal']}"/>
  <clipPath id="dc"><rect width="342" height="216" rx="14"/></clipPath>
  <g class="demo" clip-path="url(#dc)">
    <rect x="14" y="38" width="314" height="34" rx="9" fill="{t['card']}" stroke="{t['line']}"/>
    <text x="26" y="59" font-family="{MONO}" font-size="10.5" fill="{t['ink']}">Which region grew fastest last quarter?</text>
    <rect class="c1" x="20" y="43" width="304" height="24" fill="{t['card']}"/>
    <rect x="14" y="82" width="314" height="52" rx="8" fill="{t['card']}" stroke="{t['line']}"/>
    <text x="26" y="104" font-family="{MONO}" font-size="10.5" fill="{t['muted']}"><tspan fill="{t['coral']}">SELECT</tspan> region, growth</text>
    <text x="26" y="123" font-family="{MONO}" font-size="10.5" fill="{t['muted']}"><tspan fill="{t['coral']}">FROM</tspan> sales <tspan fill="{t['coral']}">ORDER BY</tspan> growth <tspan fill="{t['coral']}">DESC</tspan></text>
    <rect class="c2" x="20" y="90" width="304" height="19" fill="{t['card']}"/>
    <rect class="c3" x="20" y="110" width="304" height="19" fill="{t['card']}"/>
    <g transform="translate(0 -12)">{bars}</g>
    <text class="vfy" x="196" y="164" font-family="{MONO}" font-size="11" fill="{t['coral']}">verifying query…</text>
    <text class="ok" x="196" y="164" font-family="{MONO}" font-size="11" fill="{t['teal']}">✓ answer ready</text>
    <text x="196" y="182" font-family="{MONO}" font-size="8.5" fill="{t['faint']}">check → retry → answer</text>
  </g>
</g>"""
    body = f"""
<rect x="2" y="12" width="330" height="28" rx="14" fill="{t['teal']}" fill-opacity=".10" stroke="{t['teal']}" stroke-opacity=".5"/>
<circle class="pulse" cx="20" cy="26" r="4" fill="{t['teal']}"/>
<text x="34" y="31" font-family="{MONO}" font-size="12" fill="{t['ink']}">Open to internships &amp; full-time roles</text>
<text x="2" y="108" font-family="{SANS}" font-size="56" font-weight="700" letter-spacing="-1.5" fill="{t['ink']}">Akhilash S</text>
{roles}
<text x="4" y="192" font-family="{SANS}" font-size="15.5" fill="{t['muted']}">Building AI-powered products and scalable full-stack apps.</text>
<text x="4" y="218" font-family="{MONO}" font-size="12" fill="{t['faint']}">B.Tech AI &amp; Data Science · KPRIET · Coimbatore · Class of 2028</text>
{demo}
<rect x="0" y="236" width="{W}" height="1" fill="{t['line']}"/>"""
    return svg(W, 240, body, "Akhilash S, AI/ML engineer and full-stack developer. Open to internships and full-time roles.", css)


# ───────────────────────── LINK TILES ─────────────────────────
def link_tile(t, label, tile, glyph, glyph_colour):
    w = int(tw(label, 13.5, 0.57) + 62)
    fill = t.get(tile, tile)
    gc = glyph_colour or t["onaccent"]
    body = (f'<rect x=".5" y=".5" width="{w-1}" height="39" rx="10" fill="{t["card"]}" stroke="{t["line"]}"/>'
            f'<rect x="7" y="7" width="26" height="26" rx="7" fill="{fill}"/>'
            f'<text x="20" y="25" text-anchor="middle" font-family="{SANS}" font-size="{12 if len(glyph) == 1 else 11}" font-weight="800" fill="{gc}">{esc(glyph)}</text>'
            f'<text x="42" y="25" font-family="{SANS}" font-size="13.5" font-weight="600" fill="{t["ink"]}">{esc(label)}</text>')
    return svg(w, 40, body, label)


# ───────────────────────── WIDE PROJECT CARDS ─────────────────────────
CH = 190


def wide_card(t, idx, title, status, desc, stack_items, scene_css, scene, alt):
    chips, cx = "", 28
    for s in stack_items:
        c, w = quiet_chip(t, cx, 144, s)
        chips += c
        cx += w + 6
    lines = "".join(f'<text x="28" y="{106 + i*20}" font-family="{SANS}" font-size="13.5" fill="{t["muted"]}">{esc(l)}</text>'
                    for i, l in enumerate(desc))
    body = f"""
<rect x=".5" y=".5" width="{W-1}" height="{CH-1}" rx="14" fill="{t['card']}" stroke="{t['line']}"/>
<text x="28" y="44" font-family="{MONO}" font-size="10.5" letter-spacing=".5" fill="{t['coral']}">PROJECT {idx}<tspan fill="{t['faint']}">  ·  {esc(status)}</tspan></text>
<text x="28" y="80" font-family="{SANS}" font-size="29" font-weight="700" letter-spacing="-.6" fill="{t['ink']}">{esc(title)} <tspan fill="{t['teal']}" font-size="20">↗</tspan></text>
{lines}{chips}
<g transform="translate(424 20)">
  <clipPath id="clip"><rect width="386" height="150" rx="11"/></clipPath>
  <rect width="386" height="150" rx="11" fill="{t['inset']}" stroke="{t['line']}"/>
  <g clip-path="url(#clip)">{scene}</g>
</g>"""
    return svg(W, CH, body, alt, scene_css)


def scene_trust(t):
    T = 12
    stations = [(54, "URL CHECKS", "://"), (138, "THREAT FEEDS", "≡"), (222, "SANDBOX", "▢"), (306, "ML MODEL", "fx")]
    lit = [4, 14, 24, 34]
    css = [
        ".pk,.vd{opacity:0}",
        f".pk{{animation:pk {T}s linear infinite}}.pkB{{animation-delay:{T/2}s}}",
        kf("pk", ("0%", "opacity:0;transform:translateX(0)"), ("3%,8%", "opacity:1;transform:translateX(0)"),
           ("14%,18%", "transform:translateX(84px)"), ("24%,28%", "transform:translateX(168px)"),
           ("34%,39%", "opacity:1;transform:translateX(252px)"), ("42%,100%", "opacity:0;transform:translateX(252px)")),
        f".vd{{animation:vd {T}s ease-out infinite}}.vdB{{animation-delay:{T/2}s}}",
        kf("vd", ("0%,41%", "opacity:0;transform:translateY(6px)"), ("44%,48%", "opacity:1;transform:translateY(0)"), ("50%,100%", "opacity:0")),
        ".lit{opacity:0}",
    ]
    for i, l in enumerate(lit):
        css.append(f".lit{i}{{animation:lit{i} {T}s linear infinite}}.lit{i}.B{{animation-delay:{T/2}s}}")
        css.append(kf(f"lit{i}", (f"0%,{l-1}%", "opacity:0"), (f"{l}%,48%", "opacity:1"), ("50%,100%", "opacity:0")))
    mono = f'font-family="{MONO}"'
    out = [f'<text x="12" y="20" {mono} font-size="8.5" letter-spacing=".5" fill="{t["faint"]}">PHISHING ENGINE · EVERY LINK, BEFORE THE TAP</text>',
           f'<path d="M54 62H306" stroke="{t["line"]}" stroke-width="2" stroke-dasharray="4 4"/>']
    for x, label, glyph in stations:
        out.append(f'<circle cx="{x}" cy="62" r="14" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="1.5"/>'
                   f'<text x="{x}" y="66" text-anchor="middle" {mono} font-size="10" fill="{t["muted"]}">{glyph}</text>'
                   f'<text x="{x}" y="92" text-anchor="middle" {mono} font-size="7.5" fill="{t["faint"]}">{label}</text>')
    for suffix, cls in (("A", ""), ("B", " B")):
        for i, (x, _, glyph) in enumerate(stations):
            out.append(f'<g class="lit lit{i}{cls}"><circle cx="{x}" cy="62" r="14" fill="{t["teal"]}" fill-opacity=".18" stroke="{t["teal"]}" stroke-width="1.8"/>'
                       f'<text x="{x}" y="66" text-anchor="middle" {mono} font-size="10" font-weight="700" fill="{t["teal"]}">{glyph}</text></g>')
    for cls, url in (("pkA", "linked1n.vercel.app"), ("pkB", "linkedin.com/jobs")):
        out.append(f'<g class="pk {cls}"><g transform="translate(54 62)"><circle r="5.5" fill="{t["coral"]}"/>'
                   f'<text y="-14" text-anchor="middle" {mono} font-size="8.5" fill="{t["ink"]}">{url}</text></g></g>')
    for cls, text, colour, why in (("vdA", "DANGEROUS", "danger", "login form on a LinkedIn lookalike"),
                                   ("vdB", "SAFE", "teal", "known domain · clean in the sandbox")):
        out.append(f'<g class="vd {cls}"><rect x="133" y="102" width="120" height="26" rx="13" fill="{t[colour]}" fill-opacity=".14" stroke="{t[colour]}"/>'
                   f'<text x="193" y="119" text-anchor="middle" {mono} font-size="10.5" font-weight="700" fill="{t[colour]}">{text}</text>'
                   f'<text x="193" y="143" text-anchor="middle" {mono} font-size="8" fill="{t["faint"]}">{why}</text></g>')
    return "".join(css), "".join(out)


def scene_datum(t):
    T = 10
    rows = [(34, "dug the shoring pit", .94, "teal", "LINKED", "✓"), (74, "raft pour done", .82, "teal", "LINKED", "✓"),
            (114, "axel counter test", .58, "coral", "PLANNER REVIEW", "?")]
    mono = f'font-family="{MONO}"'
    css = [".fill{transform-box:fill-box;transform-origin:left;transform:scaleX(0)}.tag{opacity:0;transform-box:fill-box;transform-origin:center}"]
    out = [f'<text x="8" y="18" {mono} font-size="8" letter-spacing=".5" fill="{t["faint"]}">REPORT LINE</text>',
           f'<text x="148" y="18" {mono} font-size="8" letter-spacing=".5" fill="{t["faint"]}">MATCH CONFIDENCE</text>',
           f'<text x="276" y="18" {mono} font-size="8" letter-spacing=".5" fill="{t["faint"]}">ROUTE</text>',
           f'<path d="M188 26V132M223 26V132" stroke="{t["line"]}" stroke-dasharray="2 4"/>',
           f'<text x="188" y="144" text-anchor="middle" {mono} font-size="7.5" fill="{t["faint"]}">40</text>',
           f'<text x="223" y="144" text-anchor="middle" {mono} font-size="7.5" fill="{t["faint"]}">75</text>']
    for i, (y, text, score, colour, tag, badge) in enumerate(rows):
        s, e = 6 + i * 12, 20 + i * 12
        css.append(f".f{i}{{animation:f{i} {T}s ease-out infinite}}")
        css.append(kf(f"f{i}", (f"0%,{s}%", "transform:scaleX(0);opacity:1"), (f"{e}%,90%", "transform:scaleX(1);opacity:1"), ("95%,100%", "transform:scaleX(1);opacity:0")))
        css.append(f".g{i}{{animation:g{i} {T}s ease-out infinite}}")
        css.append(kf(f"g{i}", (f"0%,{e-1}%", "opacity:0;transform:scale(.9)"), (f"{e+2}%,90%", "opacity:1;transform:scale(1)"), ("95%,100%", "opacity:0")))
        out.append(f'<rect x="8" y="{y}" width="118" height="28" rx="6" fill="{t["card"]}" stroke="{t["line"]}"/>'
                   f'<text x="17" y="{y+18}" {mono} font-size="9" fill="{t["ink"]}">{text}</text>'
                   f'<path d="M126 {y+14}H148" stroke="{t["line"]}"/>'
                   f'<rect x="148" y="{y+11}" width="100" height="6" rx="3" fill="{t["line"]}"/>'
                   f'<rect class="fill f{i}" x="148" y="{y+11}" width="{100*score:.0f}" height="6" rx="3" fill="{t[colour]}"/>'
                   f'<path d="M248 {y+14}H276" stroke="{t["line"]}"/>'
                   f'<rect x="276" y="{y}" width="102" height="28" rx="6" fill="none" stroke="{t["line"]}" stroke-dasharray="3 3"/>'
                   f'<g class="tag g{i}"><rect x="276" y="{y}" width="102" height="28" rx="6" fill="{t[colour]}" fill-opacity=".13" stroke="{t[colour]}"/>'
                   f'<circle cx="290" cy="{y+14}" r="7" fill="{t[colour]}"/>'
                   f'<text x="290" y="{y+17.5}" text-anchor="middle" font-family="{SANS}" font-size="10" font-weight="800" fill="{t["card"]}">{badge}</text>'
                   f'<text x="302" y="{y+17}" {mono} font-size="8.5" font-weight="700" fill="{t[colour]}">{tag}</text></g>')
    return "".join(css), "".join(out)


def scene_captain(t):
    T = 10
    mono = f'font-family="{MONO}"'
    css = [".seat,.tk,.dl{opacity:0}.seat{transform-box:fill-box;transform-origin:center}",
           ".dlbar{transform-box:fill-box;transform-origin:left}"]
    out = [f'<rect x="8" y="12" width="116" height="56" rx="8" fill="{t["card"]}" stroke="{t["line"]}"/>',
           f'<text x="18" y="28" {mono} font-size="8" letter-spacing=".5" fill="{t["faint"]}">JOIN CODE</text>',
           f'<text x="18" y="54" {mono} font-size="20" font-weight="700" fill="{t["coral"]}">7K2QXM<tspan class="blink">_</tspan></text>']
    css.append(".blink{animation:bl 1.2s steps(1) infinite}" + kf("bl", ("50%", "opacity:.2")))
    for i in range(6):
        cx = 152 + i * 38
        colour = "teal" if i % 2 == 0 else "coral"
        a = 3 + i * 5
        css.append(f".s{i}{{animation:s{i} {T}s ease-out infinite}}")
        css.append(kf(f"s{i}", (f"0%,{a}%", "opacity:0;transform:scale(.5)"), (f"{a+3}%,90%", "opacity:1;transform:scale(1)"), ("96%,100%", "opacity:0")))
        out.append(f'<circle cx="{cx}" cy="40" r="14" fill="none" stroke="{t["line"]}" stroke-dasharray="3 3"/>'
                   f'<g class="seat s{i}"><circle cx="{cx}" cy="40" r="14" fill="{t[colour]}" fill-opacity=".16" stroke="{t[colour]}"/>'
                   f'<circle cx="{cx}" cy="36" r="4" fill="{t[colour]}"/><path d="M{cx-7} 49a7 6 0 0 1 14 0z" fill="{t[colour]}"/></g>')
    out.append(f'<text x="8" y="90" {mono} font-size="7.5" letter-spacing=".5" fill="{t["faint"]}">ROUND-ROBIN FIXTURES, CREATED WHEN EVERYONE IS READY</text>')
    for i, (x, a, b) in enumerate([(8, "Red Pandas", "Blue Whales"), (198, "Sand Foxes", "Night Owls")]):
        st = 50 + i * 6
        css.append(f".k{i}{{animation:k{i} {T}s ease-out infinite}}")
        css.append(kf(f"k{i}", (f"0%,{st}%", "opacity:0;transform:translateX(-10px)"), (f"{st+4}%,90%", "opacity:1;transform:translateX(0)"), ("96%,100%", "opacity:0")))
        out.append(f'<g class="tk k{i}"><rect x="{x}" y="98" width="180" height="24" rx="6" fill="{t["card"]}" stroke="{t["line"]}"/>'
                   f'<text x="{x+10}" y="114" {mono} font-size="8.5" fill="{t["ink"]}">{a}<tspan fill="{t["coral"]}">  vs  </tspan>{b}</text></g>')
    css.append(f".dl{{animation:dl {T}s linear infinite}}" + kf("dl", ("0%,60%", "opacity:0"), ("64%,92%", "opacity:1"), ("97%,100%", "opacity:0")))
    css.append(f".dlbar{{animation:dlb {T}s linear infinite}}" + kf("dlb", ("0%,62%", "transform:scaleX(1)"), ("92%,100%", "transform:scaleX(.5)")))
    css.append(f".ball{{animation:bb {T}s linear infinite}}" + kf("bb", ("0%,62%", "transform:translateX(0)"), ("92%,100%", "transform:translateX(-135px)")))
    out.append(f'<g class="dl"><text x="8" y="144" {mono} font-size="7.5" letter-spacing=".5" fill="{t["faint"]}">ROUND 1 DEADLINE</text>'
               f'<rect x="104" y="138" width="270" height="6" rx="3" fill="{t["line"]}"/>'
               f'<rect class="dlbar" x="104" y="138" width="270" height="6" rx="3" fill="{t["teal"]}"/>'
               f'<g class="ball"><circle cx="374" cy="141" r="6.5" fill="{t["danger"]}"/>'
               f'<path d="M369.5 139q4.5 2.5 9 0M369.5 143q4.5-2.5 9 0" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width=".9"/></g></g>')
    return "".join(css), "".join(out)


def project_cards(t):
    out = {}
    c, s = scene_trust(t)
    out["card-trustshield"] = wide_card(t, "01", "Trust Shield", "SECURITY · ML",
                                        ["Checks every link in an isolated browser before it", "opens, and traces where phishing emails came from."],
                                        ["Python", "Flask", "LightGBM", "Playwright", "Kotlin"], c, s,
                                        "Trust Shield: a link passes URL checks, threat feeds, a sandbox and an ML model, then is marked safe or dangerous")
    c, s = scene_datum(t)
    out["card-datum"] = wide_card(t, "02", "DATUM", "AI PIPELINE",
                                  ["Links messy site reports to Primavera P6 schedule", "activities and sends doubtful matches to a planner."],
                                  ["React", "TypeScript", "Node.js", "Gemini API"], c, s,
                                  "DATUM: report lines get a match confidence and are linked automatically or sent to planner review")
    c, s = scene_captain(t)
    out["card-captain"] = wide_card(t, "03", "Captain's Call", "IN PROGRESS",
                                    ["A cricket league mixed with fantasy cricket, built", "for a group of friends, with fake coins only."],
                                    ["React 19", "TypeScript", "Node.js", "MongoDB", "Socket.IO"], c, s,
                                    "Captain's Call: managers join a league with a code, then fixtures and a deadline appear")
    return out


def ticker(t):
    mono = f'font-family="{MONO}"'

    def chips(offset):
        out, x = "", offset
        for name, colour in REPOS:
            w = int(tw(name, 12, 0.62) + 44)
            out += (f'<rect x="{x+.5:g}" y="21.5" width="{w}" height="28" rx="14" fill="{t["inset"]}" stroke="{t["line"]}"/>'
                    f'<circle cx="{x+16:g}" cy="35.5" r="4.5" fill="{colour}"/>'
                    f'<text x="{x+28:g}" y="40" {mono} font-size="12" fill="{t["ink"]}">{esc(name)}</text>')
            x += w + 10
        return out, x - offset

    first, set_w = chips(0)
    second, _ = chips(set_w)
    css = (".roll{animation:roll %ss linear infinite}" % int(set_w / 38)
           + kf("roll", ("from", "transform:translateX(0)"), ("to", f"transform:translateX(-{set_w}px)")))
    body = f"""
<defs><linearGradient id="fl" x1="0" x2="1"><stop offset="0" stop-color="{t['card']}"/><stop offset="1" stop-color="{t['card']}" stop-opacity="0"/></linearGradient>
<linearGradient id="fr" x1="1" x2="0"><stop offset="0" stop-color="{t['card']}"/><stop offset="1" stop-color="{t['card']}" stop-opacity="0"/></linearGradient>
<clipPath id="tk"><rect x="196" width="{W-196}" height="72"/></clipPath></defs>
<rect x=".5" y=".5" width="{W-1}" height="71" rx="14" fill="{t['card']}" stroke="{t['line']}"/>
<g clip-path="url(#tk)"><g transform="translate(206 0)"><g class="roll">{first}{second}</g></g></g>
<text x="28" y="34" font-family="{SANS}" font-size="16" font-weight="700" fill="{t['ink']}">More on GitHub <tspan fill="{t['teal']}">↗</tspan></text>
<text x="28" y="52" {mono} font-size="10.5" fill="{t['muted']}">all repositories</text>
<rect x="196" y="1" width="40" height="70" fill="url(#fl)"/><rect x="{W-50}" y="1" width="49" height="70" fill="url(#fr)"/>"""
    return svg(W, 72, body, "More repositories on GitHub: " + ", ".join(n for n, _ in REPOS), css)


# ───────────────────────── EXPERIENCE TIMELINE ─────────────────────────
def experience(t):
    css = ".pulse{animation:pulse 2.2s ease-in-out infinite}" + kf("pulse", ("0%,100%", "opacity:1"), ("50%", "opacity:.25"))
    entries = [
        dict(cat="EXPERIENCE", period="Oct 2025 — Present", title="Junior Developer Intern", org="DeepSpot.ai · Hyperready Technology, Coimbatore", live=True,
             lines=["Backend and frontend work on an AI data-analytics platform, in a team of 10–15 developers.",
                    "Built a plain-English-to-SQL agent (94% accuracy) and a Mastra agent that summarises dashboards (88%).",
                    "Moved table sync to a background job (0% → 92% success); cut widget rearranging from 22 s to 0.8 s."]),
        dict(cat="LEADERSHIP", period="", title="Technical Head", org="Software Development Club · KPRIET", live=False,
             lines=["Ran workshops on full-stack development and AI fundamentals for 100+ students."]),
        dict(cat="EDUCATION", period="2024 — 2028", title="B.Tech Artificial Intelligence & Data Science", org="KPR Institute of Engineering and Technology", live=False,
             lines=["CGPA 8.87 / 10"]),
    ]
    y, out, node_x, first_y = 20, [], 196, 20
    for e in entries:
        h = 62 + 19 * len(e["lines"])
        out.append(f'<text x="4" y="{y+12}" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{t["coral"]}">{e["cat"]}</text>')
        if e["period"]:
            out.append(f'<text x="4" y="{y+30}" font-family="{MONO}" font-size="11" fill="{t["muted"]}">{esc(e["period"])}</text>')
        cls = ' class="pulse"' if e["live"] else ""
        out.append(f'<circle cx="{node_x}" cy="{y+8}" r="6" fill="{t["card"]}" stroke="{t["teal"]}" stroke-width="2"/>'
                   f'<circle{cls} cx="{node_x}" cy="{y+8}" r="2.5" fill="{t["teal"]}"/>')
        out.append(f'<text x="222" y="{y+13}" font-family="{SANS}" font-size="17" font-weight="700" fill="{t["ink"]}">{esc(e["title"])}</text>')
        out.append(f'<text x="222" y="{y+34}" font-family="{SANS}" font-size="13" fill="{t["teal"]}">{esc(e["org"])}</text>')
        for k, ln in enumerate(e["lines"]):
            out.append(f'<text x="222" y="{y+58+k*19}" font-family="{SANS}" font-size="13" fill="{t["muted"]}">{esc(ln)}</text>')
        y += h + 14
    last_y = y - 14 - (62 + 19 * len(entries[-1]["lines"])) + 8
    line = f'<path d="M{node_x} {first_y+16}V{last_y}" stroke="{t["line"]}" stroke-width="2"/>'
    return svg(W, y, line + "".join(out), "Experience and education: Junior Developer Intern at DeepSpot.ai, Technical Head at KPRIET Software Development Club, B.Tech AI & Data Science", css)


# ───────────────────────── AWARDS ─────────────────────────
def awards(t):
    gap = 12
    tile_w = (W - gap * 3) / 4
    css = [".shine{animation:shine 7s ease-in-out infinite}", kf("shine", ("0%", "transform:translateX(-90px) skewX(-20deg)"), ("22%,100%", f"transform:translateX({tile_w + 90:.0f}px) skewX(-20deg)"))]
    out = []
    for i, (rank, label, ev, host, year, colour) in enumerate(AWARDS):
        x = i * (tile_w + gap)
        c = t[colour]
        suffix = {"1": "st", "2": "nd", "3": "rd"}.get(rank, "")
        css.append(f".sh{i}{{animation-delay:{i*1.4}s}}")
        out.append(f"""<g transform="translate({x:.1f} 0)">
<clipPath id="tc{i}"><rect width="{tile_w:.1f}" height="156" rx="14"/></clipPath>
<rect x=".5" y=".5" width="{tile_w-1:.1f}" height="155" rx="14" fill="{t['card']}" stroke="{t['line']}"/>
<circle cx="38" cy="40" r="22" fill="{c}" fill-opacity=".14" stroke="{c}" stroke-width="1.6"/>
<text x="38" y="46" text-anchor="middle" font-family="{SANS}" font-size="{19 if len(rank)==1 else 15}" font-weight="800" fill="{c}">{rank}<tspan font-size="9" dy="-6">{suffix}</tspan></text>
<text x="70" y="36" font-family="{MONO}" font-size="9.5" letter-spacing=".4" fill="{c}">{label}</text>
<text x="70" y="51" font-family="{MONO}" font-size="10" fill="{t['faint']}">{year}</text>
<text x="18" y="92" font-family="{SANS}" font-size="15.5" font-weight="700" fill="{t['ink']}">{esc(ev[0])}</text>
<text x="18" y="110" font-family="{SANS}" font-size="15.5" font-weight="700" fill="{t['ink']}">{esc(ev[1])}</text>
<text x="18" y="132" font-family="{SANS}" font-size="11" fill="{t['muted']}">{esc(host[0])}</text>
<text x="18" y="146" font-family="{SANS}" font-size="11" fill="{t['muted']}">{esc(host[1])}</text>
<g clip-path="url(#tc{i})"><rect class="shine sh{i}" x="0" y="-10" width="46" height="180" fill="{t['ink']}" fill-opacity=".07"/></g></g>""")
    return svg(W, 157, "".join(out), "Hackathon awards: 1st Techno Kreaction 3.0, 2nd Hackering 2.0, 3rd Dev Spark, Top 10 of 750 at THREX", "".join(css))


# ───────────────────────── STACK ─────────────────────────
def stack(t):
    row_h, y = 46, 0
    parts = []
    for label, items, colour in STACK:
        cx, chips = 150, ""
        for it in items:
            c, w = chip(t, cx, y + 12, it, colour)
            chips += c
            cx += w + 8
        sep = f'<line x1="0" y1="{y+row_h}" x2="{W-44}" y2="{y+row_h}" stroke="{t["line"]}"/>' if label != STACK[-1][0] else ""
        parts.append(f'<text x="2" y="{y+28}" font-family="{MONO}" font-size="12" fill="{t["muted"]}">{esc(label)}</text>{chips}{sep}')
        y += row_h
    body = (f'<rect x=".5" y=".5" width="{W-1}" height="{y+1}" rx="14" fill="{t["card"]}" stroke="{t["line"]}"/>'
            f'<g transform="translate(22 0)">{"".join(parts)}</g>')
    return svg(W, y + 2, body, "Tech stack: " + "; ".join(f"{l}: {', '.join(i)}" for l, i, _ in STACK))


# ───────────────────────── LEETCODE ─────────────────────────
def leetcode(t):
    x0 = 36 + tw(LEETCODE_COUNT, 52, 0.58)
    chips = "".join(chip(t, x, 60, l, c)[0] for x, l, c in [(440, "DSA", "teal"), (488, "OOP", "coral"), (536, "OS", "teal"), (572, "DBMS", "coral"), (630, "ML", "teal")])
    body = f"""
<rect x=".5" y=".5" width="{W-1}" height="114" rx="14" fill="{t['card']}" stroke="{t['line']}"/>
<text x="28" y="72" font-family="{SANS}" font-size="52" font-weight="700" letter-spacing="-1.5" fill="{t['teal']}">{esc(LEETCODE_COUNT)}</text>
<text x="{x0:.0f}" y="46" font-family="{MONO}" font-size="11" fill="{t['coral']}">PROBLEM SOLVING</text>
<text x="{x0:.0f}" y="68" font-family="{SANS}" font-size="16" font-weight="600" fill="{t['ink']}">problems solved on LeetCode</text>
<text x="{x0:.0f}" y="88" font-family="{SANS}" font-size="12.5" fill="{t['muted']}">plus daily practice on GeeksforGeeks</text>
<text x="440" y="50" font-family="{MONO}" font-size="10" fill="{t['faint']}">CORE TOPICS</text>
<g>{chips}</g>
<text x="{W-26}" y="98" text-anchor="end" font-family="{SANS}" font-size="18" fill="{t['teal']}">↗</text>"""
    return svg(W, 116, body, f"{LEETCODE_COUNT} problems solved on LeetCode")


# ───────────────────────── ACTIVITY HEATMAP ─────────────────────────
def fetch_contributions():
    cache = ROOT / "assets" / "contributions.json"
    try:
        req = urllib.request.Request(f"https://github.com/users/{WORK_ACCOUNT}/contributions",
                                     headers={"User-Agent": "profile-readme-builder"})
        html = urllib.request.urlopen(req, timeout=30).read().decode("utf8")
        cells = re.findall(r'<td[^>]*?data-date="([\d-]+)"[^>]*?id="([^"]+)"[^>]*?data-level="(\d)"', html)
        tips = dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]+)</tool-tip>', html))
        days = []
        for d, cid, lvl in cells:
            m = re.match(r"(\d+) contribution", tips.get(cid, ""))
            days.append([d, int(m.group(1)) if m else 0, int(lvl)])
        if len(days) < 300:
            raise ValueError("unexpected contribution page")
        days.sort()
        cache.write_text(json.dumps(days), encoding="utf8")
        return days
    except Exception as exc:  # fall back to the last good snapshot
        print("live fetch failed, using cache:", exc)
        return json.loads(cache.read_text(encoding="utf8"))


def activity(t, days):
    total = sum(c for _, c, _ in days)
    first = date.fromisoformat(days[0][0])
    sun0 = first - timedelta(days=(first.weekday() + 1) % 7)
    gx0, gy0, pitch, cell = 46, 118, 14, 11
    weeks, cells, months, last_month = 0, [], [], None
    weekly = {}
    for d, count, lvl in days:
        dt = date.fromisoformat(d)
        wk = (dt - sun0).days // 7
        wd = (dt.weekday() + 1) % 7
        weeks = max(weeks, wk + 1)
        weekly[wk] = weekly.get(wk, 0) + count
        x, y = gx0 + wk * pitch, gy0 + wd * pitch
        cells.append(f'<rect class="c" style="animation-delay:{wk*0.03:.2f}s" x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{t["heat"][lvl]}"/>')
        if wd == 0 and dt.day <= 7 and dt.month != last_month and wk > 0:
            months.append(f'<text x="{x}" y="{gy0-10}" font-family="{MONO}" font-size="10" fill="{t["faint"]}">{dt.strftime("%b")}</text>')
            last_month = dt.month
    # weekly trend line drawn above the heatmap
    sx0, sx1, sy0, sy1 = 372, 604, 72, 30
    peak = max(weekly.values()) or 1
    pts = [(sx0 + (sx1 - sx0) * w / max(weeks - 1, 1), sy0 - (sy0 - sy1) * weekly.get(w, 0) / peak) for w in range(weeks)]
    line = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    area = line + f"L{pts[-1][0]:.1f} {sy0}L{pts[0][0]:.1f} {sy0}Z"
    css = (".c{opacity:0;animation:pop .5s ease-out forwards;transform-box:fill-box;transform-origin:center}" + kf("pop", ("from", "opacity:0;transform:scale(.3)"), ("to", "opacity:1;transform:scale(1)"))
           + ".tl{stroke-dasharray:100;stroke-dashoffset:100;animation:draw 2.6s ease-out .3s forwards}" + kf("draw", ("to", "stroke-dashoffset:0"))
           + ".ar{opacity:0;animation:fade 1.4s ease-out 1.6s forwards}" + kf("fade", ("to", "opacity:1")))
    labels = "".join(f'<text x="4" y="{gy0+i*pitch+9}" font-family="{MONO}" font-size="9.5" fill="{t["faint"]}">{n}</text>'
                     for i, n in [(1, "Mon"), (3, "Wed"), (5, "Fri")])
    legend_x = W - 22 - 5 * 16 - 70
    legend = (f'<text x="{legend_x}" y="246" font-family="{MONO}" font-size="10" fill="{t["faint"]}">Less</text>'
              + "".join(f'<rect x="{legend_x+34+i*16}" y="236" width="11" height="11" rx="2.5" fill="{t["heat"][i]}"/>' for i in range(5))
              + f'<text x="{legend_x+34+5*16+4}" y="246" font-family="{MONO}" font-size="10" fill="{t["faint"]}">More</text>')
    body = f"""
<defs><linearGradient id="sg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t['teal']}" stop-opacity=".35"/><stop offset="1" stop-color="{t['teal']}" stop-opacity="0"/></linearGradient></defs>
<rect x=".5" y=".5" width="{W-1}" height="268" rx="14" fill="{t['card']}" stroke="{t['line']}"/>
<text x="24" y="38" font-family="{MONO}" font-size="10.5" fill="{t['coral']}">SHIPPING TO PRODUCTION</text>
<text x="24" y="62" font-family="{SANS}" font-size="19" font-weight="700" fill="{t['ink']}">Contributions to DeepSpot.ai</text>
<text x="24" y="80" font-family="{MONO}" font-size="11" fill="{t['muted']}">@{esc(WORK_ACCOUNT)} · Deepspot-AI org</text>
<path class="ar" d="{area}" fill="url(#sg)"/>
<path class="tl" pathLength="100" d="{line}" fill="none" stroke="{t['teal']}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>
<text x="{sx0}" y="{sy0+14}" font-family="{MONO}" font-size="8.5" fill="{t['faint']}">WEEKLY ACTIVITY</text>
<text x="{W-24}" y="58" text-anchor="end" font-family="{SANS}" font-size="38" font-weight="700" fill="{t['teal']}">{total}</text>
<text x="{W-24}" y="76" text-anchor="end" font-family="{MONO}" font-size="10" fill="{t['muted']}">contributions in the last year</text>
<g transform="translate(14 0)">{labels}{''.join(months)}{''.join(cells)}</g>
<text x="24" y="246" font-family="{MONO}" font-size="10" fill="{t['faint']}">Live from github.com/{esc(WORK_ACCOUNT)}, refreshed daily</text>
{legend}"""
    return svg(W, 270, body, f"{total} contributions in the last year to DeepSpot.ai production repositories", css)


# ───────────────────────── BUILD ─────────────────────────
def write(name, builder, *args):
    for mode, t in THEMES.items():
        (OUT / f"{name}-{mode}.svg").write_text(builder(t, *args), encoding="utf-8")


def main():
    days = fetch_contributions()
    write("activity", activity, days)
    if "--activity" in sys.argv:
        print("wrote activity")
        return
    for old in OUT.glob("*.svg"):
        if not old.name.startswith("activity"):
            old.unlink()
    write("hero", hero)
    for fname, label, tile, glyph, gc in LINKS:
        write(fname, link_tile, label, tile, glyph, gc)
    for mode, t in THEMES.items():
        for name, content in project_cards(t).items():
            (OUT / f"{name}-{mode}.svg").write_text(content, encoding="utf-8")
    write("ticker", ticker)
    write("experience", experience)
    write("awards", awards)
    write("stack", stack)
    write("leetcode", leetcode)
    print("wrote", len(list(OUT.glob('*.svg'))), "svgs")


if __name__ == "__main__":
    main()
