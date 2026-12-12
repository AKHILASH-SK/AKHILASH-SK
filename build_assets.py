"""Generates every SVG in ./assets from the data below.
Edit the DATA section, run `python build_assets.py`, commit the new SVGs.
"""
from pathlib import Path
from xml.sax.saxutils import escape as esc

OUT = Path(__file__).parent / "assets"
OUT.mkdir(exist_ok=True)

# palette lifted from the portfolio (navy + blue/teal gradient)
BG, PANEL, LINE = "#061330", "#0b1d40", "#1d3359"
TXT, MUTED = "#e8eefb", "#8da2c8"
BLUE, TEAL = "#5aa2ff", "#5fe0cf"
SANS = "'Segoe UI', -apple-system, Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, monospace"
W = 830

DEFS = f"""<defs>
<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{TEAL}"/></linearGradient>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#081a40"/><stop offset="1" stop-color="{BG}"/></linearGradient>
<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#1b3158"/></pattern>
</defs>"""


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(title)}">{DEFS}{body}</svg>')


def chip(x, y, label, color=BLUE, size=11):
    w = int(len(label) * size * 0.62 + 18)
    return (f'<rect x="{x}" y="{y}" width="{w}" height="22" rx="11" fill="{color}" fill-opacity=".10" '
            f'stroke="{color}" stroke-opacity=".45"/>'
            f'<text x="{x + w/2}" y="{y + 15}" text-anchor="middle" font-family="{MONO}" font-size="{size}" '
            f'fill="{TXT}">{esc(label)}</text>'), w


# ───────────────────────── DATA ─────────────────────────
ROLES = ["AI & Data Science Student", "AI/ML Engineer", "Full-Stack Developer", "DevOps Enthusiast"]

STATS = [  # (big number, label)
    ("8.87", "CGPA · B.Tech AI & DS"),
    ("50+", "LeetCode problems"),
    ("7", "hackathon results"),
    ("94%", "SQL-agent accuracy"),
    ("97.9%", "phishing pages caught"),
]

PROJECTS = [
    dict(file="project-deepspot", name="DeepSpot.ai", kind="Internship · Hyperready Technology",
         tagline="AI decision-intelligence platform: ask your data questions in plain English.",
         stat=("94%", "plain-English→SQL accuracy"), stat2=("22s → 0.8s", "dashboard widget rearranging"),
         stack=["React", "Mastra", "AI agents", "SQL", "SSE"]),
    dict(file="project-trustshield", name="Trust Shield", kind="Android + Chrome extension + forensic portal",
         tagline="Checks every link in an isolated browser before it opens; traces phishing emails.",
         stat=("97.9%", "held-out phishing pages flagged"), stat2=("0 / 42", "legitimate links blocked"),
         stack=["Python", "Flask", "LightGBM", "Playwright", "Kotlin"]),
    dict(file="project-datum", name="DATUM", kind="Team project · AI schedule matching",
         tagline="Links messy site reports to Primavera P6 activities; log work by typing one message.",
         stat=("64% → 98%", "match accuracy"), stat2=("94%", "precision on auto-linked reports"),
         stack=["React", "TypeScript", "Node.js", "Gemini API", "SQLite"]),
]

STACK = [
    ("Languages", ["Java", "JavaScript", "TypeScript", "Python", "SQL", "Kotlin", "C"], BLUE),
    ("Frontend", ["React", "Tailwind CSS", "D3.js", "HTML/CSS"], TEAL),
    ("Backend", ["Node.js", "NestJS", "Flask", "FastAPI", "REST APIs"], BLUE),
    ("Data", ["PostgreSQL", "Redis", "MongoDB", "Prisma"], TEAL),
    ("AI / ML", ["Mastra", "LightGBM", "Scikit-learn", "NLP", "RAG", "Agentic AI"], BLUE),
    ("Tools", ["Git", "Playwright", "CI/CD", "Microservices", "System Design"], TEAL),
]


# ───────────────────────── HERO ─────────────────────────
def hero():
    n = len(ROLES)
    dur = n * 3
    css = f"""<style>
.role{{opacity:0;animation:cycle {dur}s infinite}}
{''.join(f'.r{i}{{animation-delay:{i*3}s}}' for i in range(n))}
@keyframes cycle{{0%{{opacity:0;transform:translateY(8px)}}4%,{100/n-4:.1f}%{{opacity:1;transform:translateY(0)}}{100/n:.1f}%,100%{{opacity:0;transform:translateY(-8px)}}}}
.pulse{{animation:pulse 2.2s ease-in-out infinite}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
</style>"""
    roles = "".join(
        f'<text class="role r{i}" x="48" y="152" font-family="{MONO}" font-size="20" fill="url(#g)">'
        f'&gt; {esc(r)}</text>' for i, r in enumerate(ROLES))
    body = f"""{css}
<rect width="{W}" height="270" rx="18" fill="url(#bg)" stroke="{LINE}"/>
<rect width="{W}" height="270" rx="18" fill="url(#dots)"/>
<text x="48" y="64" font-family="{MONO}" font-size="14" fill="{MUTED}">// hello, world. I'm</text>
<text x="46" y="112" font-family="{SANS}" font-size="52" font-weight="700" fill="{TXT}" letter-spacing="-1">Akhilash S</text>
{roles}
<text x="48" y="190" font-family="{SANS}" font-size="15" fill="{MUTED}">I build AI-powered products and scalable full-stack apps.</text>
<rect x="48" y="214" width="340" height="30" rx="15" fill="{TEAL}" fill-opacity=".10" stroke="{TEAL}" stroke-opacity=".5"/>
<circle class="pulse" cx="68" cy="229" r="4.5" fill="{TEAL}"/>
<text x="82" y="234" font-family="{MONO}" font-size="12" fill="{TXT}">Open to internships &amp; full-time roles · 2028</text>
<text x="406" y="234" font-family="{MONO}" font-size="12" fill="{MUTED}">📍 Coimbatore, India</text>
<g transform="translate(640 62)">
  <rect width="140" height="140" rx="34" fill="url(#g)"/>
  <path d="M58 52 36 72l22 20M82 52l22 20-22 20" fill="none" stroke="#04122c" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" transform="translate(-6 -2) scale(1.16)"/>
</g>"""
    return svg(W, 270, body, "Akhilash S, AI/ML engineer and full-stack developer")


# ───────────────────────── STATS ─────────────────────────
def stats():
    gap = 12
    tw = (W - gap * (len(STATS) - 1)) / len(STATS)
    parts = []
    for i, (big, label) in enumerate(STATS):
        x = i * (tw + gap)
        parts.append(f"""<g transform="translate({x:.1f} 0)">
<rect width="{tw:.1f}" height="96" rx="14" fill="{PANEL}" stroke="{LINE}"/>
<rect x="18" y="0" width="30" height="3" rx="1.5" fill="url(#g)"/>
<text x="18" y="46" font-family="{SANS}" font-size="30" font-weight="700" fill="url(#g)">{esc(big)}</text>
<text x="18" y="70" font-family="{MONO}" font-size="10.5" fill="{MUTED}">{esc(label)}</text></g>""")
    return svg(W, 96, "".join(parts), "Key numbers")


# ───────────────────────── PROJECT CARDS ─────────────────────────
def project(p):
    cx, cy = 48, 120
    chips = ""
    for s in p["stack"]:
        c, w = chip(cx, cy, s)
        chips += c
        cx += w + 8
    big, blab = p["stat"]
    big2, blab2 = p["stat2"]
    body = f"""<rect width="{W}" height="164" rx="16" fill="{PANEL}" stroke="{LINE}"/>
<rect x="0" y="22" width="4" height="120" rx="2" fill="url(#g)"/>
<text x="28" y="40" font-family="{MONO}" font-size="11" fill="{TEAL}">{esc(p['kind'].upper())}</text>
<text x="28" y="72" font-family="{SANS}" font-size="26" font-weight="700" fill="{TXT}">{esc(p['name'])}</text>
<text x="28" y="96" font-family="{SANS}" font-size="13" fill="{MUTED}">{esc(p['tagline'])}</text>
<g transform="translate(-20 0)">{chips}</g>
<line x1="590" y1="28" x2="590" y2="136" stroke="{LINE}"/>
<text x="616" y="64" font-family="{SANS}" font-size="28" font-weight="700" fill="url(#g)">{esc(big)}</text>
<text x="616" y="82" font-family="{MONO}" font-size="10" fill="{MUTED}">{esc(blab)}</text>
<text x="616" y="116" font-family="{SANS}" font-size="20" font-weight="700" fill="{TXT}">{esc(big2)}</text>
<text x="616" y="134" font-family="{MONO}" font-size="10" fill="{MUTED}">{esc(blab2)}</text>"""
    return svg(W, 164, body, f"{p['name']}: {p['tagline']}")


# ───────────────────────── STACK ─────────────────────────
def stack():
    row_h, y = 44, 0
    parts = []
    for label, items, color in STACK:
        cx = 150
        chips = ""
        for it in items:
            c, w = chip(cx, y + 10, it, color)
            chips += c
            cx += w + 8
        parts.append(f'<text x="8" y="{y+26}" font-family="{MONO}" font-size="12" fill="{MUTED}">{esc(label)}</text>{chips}'
                     f'<line x1="0" y1="{y+row_h-2}" x2="{W}" y2="{y+row_h-2}" stroke="{LINE}" stroke-opacity=".5"/>')
        y += row_h
    body = f'<rect width="{W}" height="{y}" rx="16" fill="{PANEL}" stroke="{LINE}"/><g transform="translate(20 0)">{"".join(parts)}</g>'
    return svg(W, y, body, "Tech stack: " + "; ".join(f"{l}: {', '.join(i)}" for l, i, _ in STACK))


def divider():
    body = f'<rect x="0" y="5" width="{W}" height="1" fill="{LINE}"/><rect x="{W/2-40}" y="4" width="80" height="3" rx="1.5" fill="url(#g)"/>'
    return svg(W, 10, body, "")


files = {"hero": hero(), "stats": stats(), "stack": stack(), "divider": divider()}
for p in PROJECTS:
    files[p["file"]] = project(p)
for name, content in files.items():
    (OUT / f"{name}.svg").write_text(content, encoding="utf-8")
print("wrote", ", ".join(sorted(files)))
