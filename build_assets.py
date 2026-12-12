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
LEETCODE_COUNT = "50+"                 # update tomorrow when you hit your final number
ROLES = ["AI/ML Engineer", "Full-Stack Developer", "AI & Data Science Student", "DevOps Enthusiast"]

LINKS = [  # (file, label, url is set in README)
    ("link-portfolio", "Portfolio"),
    ("link-linkedin", "LinkedIn"),
    ("link-leetcode", f"LeetCode · {LEETCODE_COUNT}"),
    ("link-gfg", "GeeksforGeeks"),
    ("link-email", "Email"),
]

REPOS = [  # (name, language colour) for the scrolling "More on GitHub" card
    ("Captain-s-Call", "#3178c6"), ("overdrive-fantasy", "#d4b106"), ("EDA-Assignment", "#da5b0b"),
    ("HOME_EASE", "#d4b106"), ("TRUST-SHEILD", "#3572a5"), ("PORTFOLIO", "#e34c26"), ("3d_World", "#d4b106"),
]

AWARDS = [  # (rank chip, event, host, year, medal colour key)
    ("1", "Techno Kreaction 3.0 Hackathon", "PPG College", "2025", "gold"),
    ("2", "Hackering 2.0 Hackathon", "RV Institute of Technology and Management", "2026", "silver"),
    ("3", "Dev Spark Hackathon", "KPR Institute of Engineering and Technology", "2025", "bronze"),
    ("10", "THREX Hackathon · Top 10 of 750", "SRM University", "2026", "teal"),
]

STACK = [
    ("Languages", ["Java", "JavaScript", "TypeScript", "Python", "SQL", "Kotlin", "C"], "teal"),
    ("Frontend", ["React", "Tailwind CSS", "D3.js", "HTML / CSS"], "amber"),
    ("Backend", ["Node.js", "NestJS", "Flask", "FastAPI", "REST APIs"], "teal"),
    ("Data", ["PostgreSQL", "Redis", "MongoDB", "Prisma"], "amber"),
    ("AI / ML", ["Mastra", "LightGBM", "Scikit-learn", "NLP", "RAG", "Agentic AI"], "teal"),
    ("Tools", ["Git", "Playwright", "CI/CD", "Microservices", "System Design"], "amber"),
]

# ───────────────────────── THEMES ─────────────────────────
THEMES = {
    "dark": dict(ink="#e6edf3", muted="#9198a1", faint="#6e7681", card="#151b23", inset="#0d1117",
                 line="#30363d", teal="#2dd4bf", amber="#e3b341", danger="#ff7b72",
                 gold="#e3b341", silver="#b1bac4", bronze="#d08a54",
                 heat=["#161b22", "#0b4a45", "#117a70", "#1fb5a5", "#5eead4"]),
    "light": dict(ink="#1f2328", muted="#59636e", faint="#818b98", card="#f6f8fa", inset="#ffffff",
                  line="#d1d9e0", teal="#0f766e", amber="#9a6700", danger="#cf222e",
                  gold="#bf8700", silver="#6e7781", bronze="#a0572a",
                  heat=["#ebedf0", "#b8ece4", "#6dd5c8", "#2aa89a", "#0f766e"]),
}
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "'SFMono-Regular', ui-monospace, Consolas, 'Liberation Mono', monospace"
W = 830


def svg(w, h, body, title, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title><style>{css}</style>{body}</svg>')


def tw(text, size, factor=0.6):
    return len(text) * size * factor


def chip(t, x, y, label, color):
    w = int(tw(label, 11, 0.62) + 20)
    return (f'<rect x="{x}" y="{y}" width="{w}" height="22" rx="11" fill="{t[color]}" fill-opacity=".10" '
            f'stroke="{t[color]}" stroke-opacity=".5"/>'
            f'<text x="{x + w/2}" y="{y + 15}" text-anchor="middle" font-family="{MONO}" font-size="11" '
            f'fill="{t["ink"]}">{esc(label)}</text>'), w


# ───────────────────────── HERO ─────────────────────────
def hero(t):
    n = len(ROLES)
    dur = n * 3
    keep = 100 / n
    css = f"""
.role{{opacity:0;animation:cycle {dur}s infinite}}
{''.join(f'.r{i}{{animation-delay:{i*3}s}}' for i in range(n))}
@keyframes cycle{{0%{{opacity:0;transform:translateY(8px)}}4%,{keep-4:.1f}%{{opacity:1;transform:translateY(0)}}{keep:.1f}%,100%{{opacity:0;transform:translateY(-8px)}}}}
.cur{{animation:blink 1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
.pulse{{animation:pulse 2.2s ease-in-out infinite}}@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.3}}}}
.o1{{transform-origin:700px 112px;animation:spin 16s linear infinite}}
.o2{{transform-origin:700px 112px;animation:spin 26s linear infinite reverse}}
.o3{{transform-origin:700px 112px;animation:spin 40s linear infinite}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}"""
    roles = "".join(
        f'<text class="role r{i}" x="4" y="158" font-family="{MONO}" font-size="20" fill="{t["teal"]}">'
        f'{esc(r)}<tspan class="cur">_</tspan></text>' for i, r in enumerate(ROLES))
    body = f"""
<rect x="2" y="12" width="330" height="28" rx="14" fill="{t['teal']}" fill-opacity=".10" stroke="{t['teal']}" stroke-opacity=".5"/>
<circle class="pulse" cx="20" cy="26" r="4" fill="{t['teal']}"/>
<text x="34" y="31" font-family="{MONO}" font-size="12" fill="{t['ink']}">Open to internships &amp; full-time roles</text>
<text x="2" y="108" font-family="{SANS}" font-size="56" font-weight="700" letter-spacing="-1.5" fill="{t['ink']}">Akhilash S</text>
{roles}
<text x="4" y="192" font-family="{SANS}" font-size="15.5" fill="{t['muted']}">Building AI-powered products and scalable full-stack apps.</text>
<text x="4" y="218" font-family="{MONO}" font-size="12" fill="{t['faint']}">B.Tech AI &amp; Data Science · KPRIET · Coimbatore · Class of 2028</text>
<g fill="none">
  <circle cx="700" cy="112" r="38" stroke="{t['line']}"/>
  <circle cx="700" cy="112" r="70" stroke="{t['line']}" stroke-dasharray="2 6"/>
  <circle cx="700" cy="112" r="102" stroke="{t['line']}"/>
</g>
<g class="o1"><circle cx="738" cy="112" r="3.5" fill="{t['faint']}"/></g>
<g class="o2"><circle cx="770" cy="112" r="5" fill="{t['teal']}"/></g>
<g class="o3"><circle cx="802" cy="112" r="4" fill="{t['amber']}"/></g>
<circle cx="700" cy="112" r="6" fill="{t['ink']}"/>
<rect x="0" y="236" width="{W}" height="1" fill="{t['line']}"/>"""
    return svg(W, 240, body, "Akhilash S, AI/ML engineer and full-stack developer", css)


# ───────────────────────── LINK PILLS ─────────────────────────
def pill(t, label):
    w = int(tw(label, 13, 0.56) + 54)
    body = (f'<rect x=".5" y=".5" width="{w-1}" height="35" rx="18" fill="{t["card"]}" stroke="{t["line"]}"/>'
            f'<text x="20" y="23" font-family="{SANS}" font-size="13.5" font-weight="600" fill="{t["ink"]}">{esc(label)}</text>'
            f'<text x="{w-20}" y="23.5" text-anchor="end" font-family="{SANS}" font-size="14" fill="{t["teal"]}">↗</text>')
    return svg(w, 36, body, label)


# ───────────────────────── PROJECT CARDS ─────────────────────────
CW, CH = 407, 318


def card(t, idx, title, tag, desc, scene_css, scene, footer, alt):
    tag_w = int(tw(tag, 10, 0.62) + 20)
    body = f"""
<rect x=".5" y=".5" width="{CW-1}" height="{CH-1}" rx="14" fill="{t['card']}" stroke="{t['line']}"/>
<text x="22" y="34" font-family="{MONO}" font-size="12" font-weight="700" fill="{t['amber']}">{idx}</text>
<rect x="{CW-22-tag_w}" y="18" width="{tag_w}" height="22" rx="11" fill="none" stroke="{t['line']}"/>
<text x="{CW-22-tag_w/2}" y="33" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{t['muted']}">{esc(tag)}</text>
<text x="22" y="72" font-family="{SANS}" font-size="25" font-weight="700" letter-spacing="-.4" fill="{t['ink']}">{esc(title)}</text>
<text x="22" y="95" font-family="{SANS}" font-size="13" fill="{t['muted']}">{esc(desc)}</text>
<g transform="translate(20 110)">
  <clipPath id="clip"><rect width="367" height="150" rx="10"/></clipPath>
  <rect width="367" height="150" rx="10" fill="{t['inset']}" stroke="{t['line']}"/>
  <g clip-path="url(#clip)">{scene}</g>
</g>
<text x="22" y="292" font-family="{MONO}" font-size="11.5" fill="{t['muted']}">{esc(footer)}</text>
<text x="{CW-22}" y="294" text-anchor="end" font-family="{SANS}" font-size="18" fill="{t['teal']}">↗</text>"""
    return svg(CW, CH, body, alt, scene_css)


def scene_trustshield(t):
    css = f"""
.lkA,.lkB,.scA,.scB,.vA,.vB{{opacity:0}}
.lkA,.lkB{{animation:lk 8s ease-in-out infinite}}
.scA,.scB{{animation:scan 8s linear infinite}}
.vA,.vB{{animation:vd 8s ease-out infinite;transform-box:fill-box;transform-origin:center}}
.lkB,.scB,.vB{{animation-delay:4s}}
@keyframes lk{{0%{{opacity:0;transform:translateX(-10px)}}4%{{opacity:1;transform:translateX(0)}}12%{{opacity:1;transform:translateX(26px)}}16%,100%{{opacity:0;transform:translateX(34px)}}}}
@keyframes scan{{0%,15%{{opacity:0;transform:translateY(0)}}17%{{opacity:1}}23%{{transform:translateY(40px)}}29%{{transform:translateY(0);opacity:1}}31%,100%{{opacity:0}}}}
@keyframes vd{{0%,30%{{opacity:0;transform:scale(.85)}}34%{{opacity:1;transform:scale(1)}}46%{{opacity:1}}49%,100%{{opacity:0}}}}"""
    mono = f'font-family="{MONO}"'

    def pillbox(cls, text):
        return (f'<g class="{cls}"><rect x="12" y="62" width="128" height="26" rx="13" fill="{t["card"]}" stroke="{t["line"]}"/>'
                f'<text x="76" y="79" text-anchor="middle" {mono} font-size="9.5" fill="{t["ink"]}">{text}</text></g>')

    def verdict(cls, text, colour):
        return (f'<g class="{cls}"><rect x="262" y="62" width="92" height="26" rx="13" fill="{t[colour]}" fill-opacity=".14" stroke="{t[colour]}"/>'
                f'<text x="308" y="79" text-anchor="middle" {mono} font-size="10" font-weight="700" fill="{t[colour]}">{text}</text></g>')

    body = f"""
<path d="M142 75h24M250 75h12" stroke="{t['line']}" stroke-width="1.5" stroke-dasharray="3 3"/>
<rect x="166" y="22" width="84" height="106" rx="10" fill="none" stroke="{t['teal']}" stroke-opacity=".7" stroke-dasharray="4 4"/>
<rect x="178" y="38" width="60" height="46" rx="5" fill="none" stroke="{t['faint']}"/>
<path d="M178 48h60" stroke="{t['faint']}"/>
<circle cx="185" cy="43" r="1.5" fill="{t['faint']}"/><circle cx="191" cy="43" r="1.5" fill="{t['faint']}"/>
<path d="M186 58h30M186 66h44M186 74h22" stroke="{t['line']}" stroke-width="3" stroke-linecap="round"/>
<rect class="scA" x="172" y="45" width="72" height="2.5" rx="1" fill="{t['teal']}"/>
<rect class="scB" x="172" y="45" width="72" height="2.5" rx="1" fill="{t['teal']}"/>
<text x="208" y="108" text-anchor="middle" {mono} font-size="8" fill="{t['faint']}">ISOLATED</text>
<text x="208" y="119" text-anchor="middle" {mono} font-size="8" fill="{t['faint']}">CHROMIUM</text>
<text x="12" y="140" {mono} font-size="8" fill="{t['faint']}">LINK IN</text>
<text x="262" y="108" {mono} font-size="8" fill="{t['faint']}">VERDICT</text>
{pillbox('lkA', 'linked1n.vercel.app')}{pillbox('lkB', 'linkedin.com/jobs')}
{verdict('vA', 'DANGEROUS', 'danger')}{verdict('vB', 'SAFE', 'teal')}"""
    return css, body


def scene_datum(t):
    css = f"""
.ln{{stroke-dasharray:100;stroke-dashoffset:100;animation:draw 9s ease-in-out infinite}}
.hit{{opacity:0;animation:hit 9s ease-out infinite;transform-box:fill-box;transform-origin:center}}
.d1{{animation-delay:.4s}}.d2{{animation-delay:1.6s}}.d3{{animation-delay:2.8s}}
@keyframes draw{{0%{{stroke-dashoffset:100;opacity:1}}14%,84%{{stroke-dashoffset:0;opacity:1}}94%,100%{{stroke-dashoffset:0;opacity:0}}}}
@keyframes hit{{0%,13%{{opacity:0;transform:scale(.9)}}18%{{opacity:1;transform:scale(1)}}84%{{opacity:1}}94%,100%{{opacity:0}}}}"""
    mono = f'font-family="{MONO}"'
    left = ["dug the shoring pit", "raft pour done", "axel counter test"]
    right = ["Excavate shoring", "Cast base slab", "Calibrate AC-118"]
    ys = [28, 72, 116]
    out = [f'<text x="10" y="16" {mono} font-size="8" fill="{t["faint"]}">SITE REPORT</text>',
           f'<text x="217" y="16" {mono} font-size="8" fill="{t["faint"]}">P6 ACTIVITY</text>']
    for y, txt in zip(ys, left):
        out.append(f'<rect x="10" y="{y}" width="140" height="26" rx="6" fill="{t["card"]}" stroke="{t["line"]}"/>'
                   f'<text x="19" y="{y+17}" {mono} font-size="9.5" fill="{t["ink"]}">{txt}</text>')
    for y, txt in zip(ys, right):
        out.append(f'<rect x="217" y="{y}" width="140" height="26" rx="6" fill="{t["card"]}" stroke="{t["line"]}"/>'
                   f'<text x="226" y="{y+17}" {mono} font-size="9.5" fill="{t["ink"]}">{txt}</text>')
    # (from-row, to-row, colour, delay class, badge)
    routes = [(0, 1, "teal", "d1", "✓"), (1, 0, "teal", "d2", "✓"), (2, 2, "amber", "d3", "?")]
    for a, b, c, d, badge in routes:
        y1, y2 = ys[a] + 13, ys[b] + 13
        out.append(f'<path class="ln {d}" pathLength="100" d="M150 {y1} C184 {y1} 183 {y2} 217 {y2}" fill="none" '
                   f'stroke="{t[c]}" stroke-width="1.8" stroke-linecap="round"/>')
        out.append(f'<g class="hit {d}"><rect x="217" y="{ys[b]}" width="140" height="26" rx="6" fill="{t[c]}" fill-opacity=".12" stroke="{t[c]}"/>'
                   f'<circle cx="343" cy="{ys[b]+13}" r="8" fill="{t[c]}"/>'
                   f'<text x="343" y="{ys[b]+17}" text-anchor="middle" font-family="{SANS}" font-size="11" font-weight="700" fill="{t["inset"]}">{badge}</text></g>')
    return css, "".join(out)


def scene_captain(t):
    css = f"""
.seat{{opacity:0;animation:seat 8s ease-out infinite;transform-box:fill-box;transform-origin:center}}
@keyframes seat{{0%{{opacity:0;transform:scale(.6)}}6%{{opacity:1;transform:scale(1)}}86%{{opacity:1}}95%,100%{{opacity:0}}}}
.ball{{animation:roll 3.2s ease-in-out infinite alternate}}
@keyframes roll{{from{{transform:translateX(0)}}to{{transform:translateX(176px)}}}}
.blink{{animation:bl 1.2s steps(1) infinite}}@keyframes bl{{50%{{opacity:.25}}}}"""
    mono = f'font-family="{MONO}"'
    out = [f'<rect x="12" y="20" width="128" height="104" rx="8" fill="{t["card"]}" stroke="{t["line"]}"/>',
           f'<text x="24" y="42" {mono} font-size="8.5" fill="{t["faint"]}">JOIN CODE</text>',
           f'<text x="24" y="72" {mono} font-size="21" font-weight="700" fill="{t["amber"]}">7K2QXM<tspan class="blink" fill="{t["amber"]}">_</tspan></text>',
           f'<text x="24" y="96" {mono} font-size="9" fill="{t["muted"]}">2–12 managers</text>',
           f'<text x="24" y="110" {mono} font-size="9" fill="{t["teal"]}">invite link ↗</text>']
    cols, rows = [196, 256, 316], [48, 98]
    i = 0
    for cy in rows:
        for cx in cols:
            colour = "teal" if i % 2 == 0 else "amber"
            out.append(f'<circle cx="{cx}" cy="{cy}" r="17" fill="none" stroke="{t["line"]}" stroke-dasharray="3 3"/>')
            out.append(f'<g class="seat" style="animation-delay:{0.5 + i*0.55:.2f}s">'
                       f'<circle cx="{cx}" cy="{cy}" r="17" fill="{t[colour]}" fill-opacity=".16" stroke="{t[colour]}"/>'
                       f'<circle cx="{cx}" cy="{cy-4}" r="4.5" fill="{t[colour]}"/>'
                       f'<path d="M{cx-8} {cy+10}a8 7 0 0 1 16 0z" fill="{t[colour]}"/></g>')
            i += 1
    out.append(f'<path d="M164 140h192" stroke="{t["line"]}" stroke-dasharray="2 5"/>')
    out.append(f'<g class="ball"><circle cx="168" cy="134" r="6.5" fill="{t["danger"]}"/>'
               f'<path d="M163 131.5q5 2.5 10 0M163 136.5q5-2.5 10 0" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width=".9"/></g>')
    return css, "".join(out)


def scene_more(t):
    css = f"""
.colA{{animation:up 16s linear infinite}}
.colB{{animation:down 16s linear infinite}}
@keyframes up{{from{{transform:translateY(0)}}to{{transform:translateY(-210px)}}}}
@keyframes down{{from{{transform:translateY(-210px)}}to{{transform:translateY(0)}}}}"""
    mono = f'font-family="{MONO}"'

    def column(cls, x, order):
        rows = ""
        for k, (name, colour) in enumerate(order * 2):
            y = 8 + k * 30
            rows += (f'<rect x="{x}" y="{y}" width="163" height="24" rx="6" fill="{t["card"]}" stroke="{t["line"]}"/>'
                     f'<circle cx="{x+13}" cy="{y+12}" r="4" fill="{colour}"/>'
                     f'<text x="{x+25}" y="{y+16}" {mono} font-size="11" fill="{t["ink"]}">{esc(name)}</text>')
        return f'<g class="{cls}">{rows}</g>'

    shifted = REPOS[3:] + REPOS[:3]
    fade = (f'<defs><linearGradient id="ft" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["inset"]}"/>'
            f'<stop offset="1" stop-color="{t["inset"]}" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="fb" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{t["inset"]}"/>'
            f'<stop offset="1" stop-color="{t["inset"]}" stop-opacity="0"/></linearGradient></defs>'
            f'<rect width="367" height="32" fill="url(#ft)"/><rect y="118" width="367" height="32" fill="url(#fb)"/>')
    return css, column("colA", 10, REPOS) + column("colB", 194, shifted) + fade


def project_cards(t):
    out = {}
    c, s = scene_trustshield(t)
    out["card-trustshield"] = card(t, "01", "Trust Shield", "SECURITY · ML", "Checks every link in a sandbox before it opens.", c, s,
                                   "Python · Flask · LightGBM · Playwright · Kotlin",
                                   "Trust Shield: a link is checked in an isolated browser, then marked safe or dangerous")
    c, s = scene_datum(t)
    out["card-datum"] = card(t, "02", "DATUM", "AI PIPELINE", "Links site reports to Primavera P6 schedules.", c, s,
                             "React · TypeScript · Node.js · Gemini API",
                             "DATUM: daily report lines linked to schedule activities, doubtful ones sent to a planner")
    c, s = scene_captain(t)
    out["card-captain"] = card(t, "03", "Captain's Call", "FULL-STACK · IN PROGRESS", "Cricket league and fantasy game for friends.", c, s,
                               "React 19 · TypeScript · Node.js · MongoDB · Socket.IO",
                               "Captain's Call: a league lobby with a join code where managers take their seats")
    c, s = scene_more(t)
    out["card-more"] = card(t, "04", "More on GitHub", "ALL REPOS", "Full-stack apps, ML notebooks and experiments.", c, s,
                            "Browse all repositories",
                            "More repositories on GitHub")
    return out


# ───────────────────────── EXPERIENCE TIMELINE ─────────────────────────
def experience(t):
    css = f".pulse{{animation:pulse 2.2s ease-in-out infinite}}@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.25}}}}"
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
    y = 20
    out = []
    node_x = 196
    first_y = y
    for e in entries:
        h = 62 + 19 * len(e["lines"])
        out.append(f'<text x="4" y="{y+12}" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{t["amber"]}">{e["cat"]}</text>')
        if e["period"]:
            out.append(f'<text x="4" y="{y+30}" font-family="{MONO}" font-size="11" fill="{t["muted"]}">{esc(e["period"])}</text>')
        cls = ' class="pulse"' if e["live"] else ""
        out.append(f'<circle cx="{node_x}" cy="{y+8}" r="6" fill="{t["inset"]}" stroke="{t["teal"]}" stroke-width="2"/>'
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
    css = f".row{{opacity:0;animation:in .7s ease-out forwards}}@keyframes in{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}"
    out = []
    for i, (rank, event, host, year, colour) in enumerate(AWARDS):
        y = i * 66
        label = rank if rank != "10" else "10"
        suffix = {"1": "st", "2": "nd", "3": "rd"}.get(rank, "")
        c = t[colour]
        out.append(f"""<g class="row" style="animation-delay:{i*0.15:.2f}s">
<rect x=".5" y="{y+.5}" width="{W-1}" height="58" rx="12" fill="{t['card']}" stroke="{t['line']}"/>
<circle cx="40" cy="{y+29}" r="20" fill="{c}" fill-opacity=".14" stroke="{c}" stroke-width="1.5"/>
<text x="40" y="{y+35}" text-anchor="middle" font-family="{SANS}" font-size="{17 if len(label)==1 else 14}" font-weight="700" fill="{c}">{label}<tspan font-size="9" dy="-5">{suffix if suffix else ''}</tspan></text>
<text x="78" y="{y+26}" font-family="{SANS}" font-size="15.5" font-weight="600" fill="{t['ink']}">{esc(event)}</text>
<text x="78" y="{y+45}" font-family="{SANS}" font-size="12.5" fill="{t['muted']}">{esc(host)}</text>
<text x="{W-24}" y="{y+34}" text-anchor="end" font-family="{MONO}" font-size="12.5" fill="{t['faint']}">{year}</text></g>""")
    h = len(AWARDS) * 66 - 7
    return svg(W, h, "".join(out), "Hackathon awards: 1st Techno Kreaction 3.0, 2nd Hackering 2.0, 3rd Dev Spark, Top 10 of 750 at THREX", css)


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
        sep = f'<line x1="0" y1="{y+row_h}" x2="{W-40}" y2="{y+row_h}" stroke="{t["line"]}"/>' if label != STACK[-1][0] else ""
        parts.append(f'<text x="2" y="{y+28}" font-family="{MONO}" font-size="12" fill="{t["muted"]}">{esc(label)}</text>{chips}{sep}')
        y += row_h
    body = (f'<rect x=".5" y=".5" width="{W-1}" height="{y+1}" rx="14" fill="{t["card"]}" stroke="{t["line"]}"/>'
            f'<g transform="translate(22 0)">{"".join(parts)}</g>')
    return svg(W, y + 2, body, "Tech stack: " + "; ".join(f"{l}: {', '.join(i)}" for l, i, _ in STACK))


# ───────────────────────── LEETCODE ─────────────────────────
def leetcode(t):
    css = ""
    body = f"""
<rect x=".5" y=".5" width="{W-1}" height="114" rx="14" fill="{t['card']}" stroke="{t['line']}"/>
<text x="28" y="72" font-family="{SANS}" font-size="52" font-weight="700" letter-spacing="-1.5" fill="{t['teal']}">{esc(LEETCODE_COUNT)}</text>
<text x="{36 + tw(LEETCODE_COUNT, 52, 0.58):.0f}" y="46" font-family="{MONO}" font-size="11" fill="{t['amber']}">PROBLEM SOLVING</text>
<text x="{36 + tw(LEETCODE_COUNT, 52, 0.58):.0f}" y="68" font-family="{SANS}" font-size="16" font-weight="600" fill="{t['ink']}">problems solved on LeetCode</text>
<text x="{36 + tw(LEETCODE_COUNT, 52, 0.58):.0f}" y="88" font-family="{SANS}" font-size="12.5" fill="{t['muted']}">plus daily practice on GeeksforGeeks</text>
<text x="440" y="50" font-family="{MONO}" font-size="10" fill="{t['faint']}">CORE TOPICS</text>
<g>{''.join(chip(t, x, 60, l, c)[0] for x, l, c in [(440, 'DSA', 'teal'), (488, 'OOP', 'amber'), (536, 'OS', 'teal'), (572, 'DBMS', 'amber'), (630, 'ML', 'teal')])}</g>
<text x="{W-26}" y="98" text-anchor="end" font-family="{SANS}" font-size="18" fill="{t['teal']}">↗</text>"""
    return svg(W, 116, body, f"{LEETCODE_COUNT} problems solved on LeetCode", css)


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
    weeks = 0
    cells, months, last_month = [], [], None
    for d, count, lvl in days:
        dt = date.fromisoformat(d)
        wk = (dt - sun0).days // 7
        wd = (dt.weekday() + 1) % 7
        weeks = max(weeks, wk + 1)
        x, y = gx0 + wk * pitch, gy0 + wd * pitch
        cells.append(f'<rect class="c" style="animation-delay:{wk*0.03:.2f}s" x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{t["heat"][lvl]}"/>')
        if wd == 0 and dt.day <= 7 and dt.month != last_month and wk > 0:
            months.append(f'<text x="{x}" y="{gy0-10}" font-family="{MONO}" font-size="10" fill="{t["faint"]}">{dt.strftime("%b")}</text>')
            last_month = dt.month
    css = ".c{opacity:0;animation:pop .5s ease-out forwards;transform-box:fill-box;transform-origin:center}@keyframes pop{from{opacity:0;transform:scale(.3)}to{opacity:1;transform:scale(1)}}"
    labels = "".join(f'<text x="4" y="{gy0+i*pitch+9}" font-family="{MONO}" font-size="9.5" fill="{t["faint"]}">{n}</text>'
                     for i, n in [(1, "Mon"), (3, "Wed"), (5, "Fri")])
    legend_x = W - 22 - 5 * 16 - 70
    legend = (f'<text x="{legend_x}" y="246" font-family="{MONO}" font-size="10" fill="{t["faint"]}">Less</text>'
              + "".join(f'<rect x="{legend_x+34+i*16}" y="236" width="11" height="11" rx="2.5" fill="{t["heat"][i]}"/>' for i in range(5))
              + f'<text x="{legend_x+34+5*16+4}" y="246" font-family="{MONO}" font-size="10" fill="{t["faint"]}">More</text>')
    body = f"""
<rect x=".5" y=".5" width="{W-1}" height="268" rx="14" fill="{t['card']}" stroke="{t['line']}"/>
<text x="24" y="38" font-family="{MONO}" font-size="10.5" fill="{t['amber']}">SHIPPING TO PRODUCTION</text>
<text x="24" y="62" font-family="{SANS}" font-size="19" font-weight="700" fill="{t['ink']}">Contributions to DeepSpot.ai</text>
<text x="24" y="80" font-family="{MONO}" font-size="11" fill="{t['muted']}">@{esc(WORK_ACCOUNT)} · commits, pull requests and reviews in the Deepspot-AI org</text>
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
    write("hero", hero)
    for fname, label in LINKS:
        write(fname, pill, label)
    for mode, t in THEMES.items():
        for name, content in project_cards(t).items():
            (OUT / f"{name}-{mode}.svg").write_text(content, encoding="utf-8")
    write("experience", experience)
    write("awards", awards)
    write("stack", stack)
    write("leetcode", leetcode)
    print("wrote", len(list(OUT.glob('*.svg'))), "svgs")


if __name__ == "__main__":
    main()
