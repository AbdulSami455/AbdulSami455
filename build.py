"""Builds the animated SVGs for the GitHub profile README.

    python3 build.py assets

Everything animates with SMIL, which GitHub keeps when it shows an SVG as
an image (it allows no scripts and no web fonts). Edit MESSAGES or PROJECTS
below and run the command again.
"""
import sys
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "assets")
OUT.mkdir(parents=True, exist_ok=True)

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

THEME = """
  .fg{fill:#1F2328} .mut{fill:#59636E} .acc{fill:#1A7F37}
  .bub{fill:#FFFFFF;stroke:#D0D7DE} .card{fill:#F6F8FA;stroke:#D8DEE4} .line{stroke:#D8DEE4}
  .chip{fill:#FFFFFF;stroke:#D0D7DE} .lid{fill:#E7EBEF;stroke:#C4CCD4} .base{fill:#C9D1D9}
  .steam{stroke:#8C959F}
  @media (prefers-color-scheme: dark){
    .fg{fill:#E6EDF3} .mut{fill:#9198A1} .acc{fill:#3FB950}
    .bub{fill:#161B22;stroke:#30363D} .card{fill:#0D1117;stroke:#262C34} .line{stroke:#30363D}
    .chip{fill:#161B22;stroke:#30363D} .lid{fill:#22272E;stroke:#3A424C} .base{fill:#2D333B}
    .steam{stroke:#6E7681}
  }
"""

# ----------------------------------------------------------------- hero ---

MESSAGES = [
    ("Hey, I'm Abdul Sami.", "I ship production AI, not demos."),
    ("Backend, AI agents, OSINT systems", "and the DevOps that runs them."),
    ("Founding engineer at Intrace:", "150+ sources, 50K entities."),
    ("12 agents, 15 MCP servers and", "150+ tools in Ignitic AI."),
    ('"He will do the work of 6 people."', "  - Cole McLain, Intrace"),
    ("Top Rated Plus on Upwork.", "40+ clients in 12 countries."),
    ("Pick a project on the right →", "or say hi on LinkedIn."),
]
SLOT = 5.0          # seconds each message owns
CHAR = 0.045        # seconds per typed character
FONT = 16.5
CW = 10.0           # forced width of one monospace character (textLength)
TX, TY = (40, 40), (62, 100)    # x and baseline y of the two bubble lines
CYCLE = SLOT * len(MESSAGES)
HERO_H = 772

# rotating lines in the "now" card under the stats
NOW = [
    "Launching Crewqo on Product Hunt",
    "Growing PK Agent Skills, 147 and counting",
    "Taking freelance work, Top Rated Plus on Upwork",
]
NOW_SLOT = 3.5


def kt(t):
    return f"{min(max(t / CYCLE, 0), 1):.5f}"


def discrete(points, start_value):
    """points: [(time, value)] sorted -> SMIL keyTimes and values."""
    times, vals = [], []
    for t, v in [(0.0, start_value)] + points:
        k = kt(t)
        if times and times[-1] == k:
            vals[-1] = v
        else:
            times.append(k)
            vals.append(v)
    return ";".join(times), ";".join(str(v) for v in vals)


def anim(attr, keys, vals):
    return (f'<animate attributeName="{attr}" dur="{CYCLE}s" repeatCount="indefinite" '
            f'calcMode="discrete" keyTimes="{keys}" values="{vals}"/>')


def bubble_text():
    clips, texts, cursor, mouth = [], [], [], []
    for m, lines in enumerate(MESSAGES):
        start = m * SLOT
        t = start + 0.3
        for li, line in enumerate(lines):
            n, x, y = len(line), TX[li], TY[li]
            cid = f"c{m}{li}"
            steps = [(start, 0)]
            for i in range(n + 1):
                steps.append((t + i * CHAR, round(i * CW + (2 if i else 0), 1)))
                cursor.append((t + i * CHAR, x + i * CW + 2, y - 15))
                mouth.append((t + i * CHAR, 5 if i % 3 else 1))
            steps.append((start + SLOT - 0.15, 0))
            keys, vals = discrete(steps, 0)
            clips.append(f'<clipPath id="{cid}"><rect x="{x - 2}" y="{y - 20}" height="28" width="0">'
                         f'{anim("width", keys, vals)}</rect></clipPath>')
            texts.append(f'<text x="{x}" y="{y}" clip-path="url(#{cid})" class="fg" font-family="{MONO}" '
                         f'font-size="{FONT}" textLength="{n * CW}" lengthAdjust="spacingAndGlyphs" '
                         f'xml:space="preserve">{escape(line)}</text>')
            t += n * CHAR + 0.25
            mouth.append((t - 0.25, 1))
    ck, cx = discrete([(a, b) for a, b, _ in cursor], TX[0] + 2)
    _, cy = discrete([(a, c) for a, _, c in cursor], TY[0] - 15)
    mk, mv = discrete(mouth, 1)
    cursor_el = (f'<rect class="acc" width="8" height="18" rx="1">{anim("x", ck, cx)}{anim("y", ck, cy)}'
                 f'<animate attributeName="opacity" dur="0.9s" repeatCount="indefinite" calcMode="discrete" values="1;0"/></rect>')
    return "".join(clips), "".join(texts) + cursor_el, anim("ry", mk, mv)


def chip(x, y, label, color, dur, delay):
    w = len(label) * 7.4 + 30
    return f"""<g>
  <animateTransform attributeName="transform" type="translate" dur="{dur}s" begin="{delay}s" repeatCount="indefinite" values="0 0;0 -5;0 0" keyTimes="0;.5;1" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>
  <rect class="chip" x="{x}" y="{y}" width="{w:.0f}" height="28" rx="14" stroke-width="1.2"/>
  <circle cx="{x + 15}" cy="{y + 14}" r="4" fill="{color}"/>
  <text class="fg" x="{x + 25}" y="{y + 18.5}" font-family="{SANS}" font-size="12.5" font-weight="600">{label}</text>
</g>"""


def hero():
    clips, texts, mouth_anim = bubble_text()
    # lens reflection: lines of "code" scrolling up behind the glasses
    bars = "".join(
        f'<rect x="{lx - 9}" y="{214 + k * 6}" width="{(10, 15, 7, 13)[k % 4]}" height="2" rx="1"/>'
        for lx in (212, 248) for k in range(9)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 460 {HERO_H}" width="460" height="{HERO_H}" role="img" aria-label="An engineer at a laptop introducing Abdul Sami">
<style>{THEME}</style>
<defs>
  {clips}
  <clipPath id="lens"><circle cx="212" cy="224" r="11.5"/><circle cx="248" cy="224" r="11.5"/></clipPath>
  <radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#3FB950" stop-opacity=".35"/><stop offset="1" stop-color="#3FB950" stop-opacity="0"/></radialGradient>
</defs>

<!-- speech bubble -->
<path class="bub" stroke-width="1.5" d="M36 12 H424 a20 20 0 0 1 20 20 V112 a20 20 0 0 1 -20 20 H250 L232 160 L222 132 H36 a20 20 0 0 1 -20 -20 V32 a20 20 0 0 1 20 -20 Z"/>
{texts}

<!-- floating stack chips -->
{chip(30, 196, "Go", "#00ADD8", 3.2, 0)}
{chip(318, 186, "Python", "#3572A5", 3.6, 0.6)}
{chip(22, 278, "LangGraph", "#A371F7", 3.4, 1.2)}
{chip(330, 268, "K8s", "#326CE5", 3.0, 0.3)}

<!-- engineer -->
<g>
  <animateTransform attributeName="transform" type="translate" dur="3s" repeatCount="indefinite" values="0 0;0 -2.5;0 0" keyTimes="0;.5;1" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>
  <!-- hoodie -->
  <path fill="#2B3646" d="M196 290 C200 304 260 304 264 290 L300 300 C320 306 330 322 332 346 H128 C130 322 140 306 160 300 Z"/>
  <path fill="#3A4A60" d="M150 304 C160 298 176 294 196 292 C206 310 254 310 264 292 C284 294 300 298 310 304 C324 312 330 326 332 346 H128 C130 326 136 312 150 304 Z"/>
  <path d="M220 304 V330 M240 304 V330" stroke="#C9D1D9" stroke-width="2" stroke-linecap="round"/>
  <circle cx="220" cy="332" r="2.4" fill="#C9D1D9"/><circle cx="240" cy="332" r="2.4" fill="#C9D1D9"/>
  <!-- neck + headphones -->
  <rect x="216" y="262" width="28" height="36" rx="10" fill="#D79F79"/>
  <path d="M194 286 C198 312 262 312 266 286" fill="none" stroke="#1F2328" stroke-width="6" stroke-linecap="round"/>
  <rect x="182" y="276" width="16" height="22" rx="7" fill="#1A7F37"/><rect x="262" y="276" width="16" height="22" rx="7" fill="#1A7F37"/>
  <!-- head -->
  <g transform="translate(0 8)">
    <ellipse cx="190" cy="226" rx="7" ry="11" fill="#E2A985"/><ellipse cx="270" cy="226" rx="7" ry="11" fill="#E2A985"/>
    <ellipse cx="230" cy="228" rx="40" ry="46" fill="#EDB993"/>
    <path fill="#2A1F1A" opacity=".28" d="M192 236 C194 260 210 274 230 274 C250 274 266 260 268 236 C262 252 250 262 230 262 C210 262 198 252 192 236 Z"/>
    <path fill="#221B17" d="M190 226 C186 198 196 180 214 174 C222 164 246 160 258 170 C272 176 276 198 270 226 C266 212 262 202 254 198 C240 204 214 204 200 200 C196 206 192 214 190 226 Z"/>
    <path fill="#221B17" d="M208 180 C212 156 246 150 260 166 C248 160 232 162 220 174 Z"/>
    <path d="M203 207 Q211 203 219 206 M241 206 Q249 203 257 207" stroke="#221B17" stroke-width="3.2" stroke-linecap="round" fill="none"/>
    <g fill="#1F2328">
      <ellipse cx="212" cy="225" rx="3.2" ry="3.8"><animate attributeName="ry" dur="4.4s" repeatCount="indefinite" values="3.8;3.8;.4;3.8" keyTimes="0;.93;.96;1"/></ellipse>
      <ellipse cx="248" cy="225" rx="3.2" ry="3.8"><animate attributeName="ry" dur="4.4s" repeatCount="indefinite" values="3.8;3.8;.4;3.8" keyTimes="0;.93;.96;1"/></ellipse>
    </g>
    <g clip-path="url(#lens)" fill="#3FB950" opacity=".55">
      <g>{bars}<animateTransform attributeName="transform" type="translate" dur="1.4s" repeatCount="indefinite" values="0 0;0 -24"/></g>
    </g>
    <g fill="#FFFFFF" fill-opacity=".14" stroke="#1F2328" stroke-width="3">
      <circle cx="212" cy="224" r="13"/><circle cx="248" cy="224" r="13"/>
    </g>
    <path d="M225 222 Q230 218 235 222 M199 221 L191 218 M261 221 L269 218" stroke="#1F2328" stroke-width="3" stroke-linecap="round" fill="none"/>
    <path d="M230 232 L226 243 L233 244" stroke="#C98B66" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    <circle cx="203" cy="245" r="6" fill="#F28B82" opacity=".3"/><circle cx="257" cy="245" r="6" fill="#F28B82" opacity=".3"/>
    <ellipse cx="230" cy="257" rx="6" ry="1" fill="#5A2A22">{mouth_anim}</ellipse>
    <path d="M220 253 Q230 260 240 253" stroke="#6B3A2E" stroke-width="2.5" stroke-linecap="round" fill="none"/>
  </g>
</g>

<!-- laptop (seen from behind) -->
<ellipse cx="230" cy="470" rx="140" ry="8" fill="#000" opacity=".08"/>
<rect class="lid" x="128" y="336" width="204" height="122" rx="12" stroke-width="1.5"/>
<circle cx="230" cy="397" r="46" fill="url(#glow)"><animate attributeName="opacity" dur="2.6s" repeatCount="indefinite" values=".5;1;.5"/></circle>
<text class="acc" x="230" y="407" text-anchor="middle" font-family="{MONO}" font-size="27" font-weight="700">&lt;/&gt;</text>
<g transform="rotate(-12 158 362)"><circle cx="158" cy="362" r="13" fill="#DB61A2"/><text x="158" y="368" text-anchor="middle" font-family="{SANS}" font-size="15" font-weight="700" fill="#fff">λ</text></g>
<g transform="rotate(8 300 434)"><rect x="282" y="424" width="36" height="20" rx="6" fill="#D29922"/><text x="300" y="438.5" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="700" fill="#fff">{{ }}</text></g>
<g transform="rotate(6 304 358)"><path d="M304 345 L316 352 V366 L304 373 L292 366 V352 Z" fill="#2F81F7"/><text x="304" y="363.5" text-anchor="middle" font-family="{SANS}" font-size="10" font-weight="800" fill="#fff">AI</text></g>
<path class="base" d="M108 458 H352 L344 470 H116 Z"/>
<path class="line" d="M24 470 H436" stroke-width="1.5"/>

<!-- rubber duck -->
<g>
  <animateTransform attributeName="transform" type="rotate" dur="3.4s" repeatCount="indefinite" values="0 82 470;-7 82 470;0 82 470;0 82 470" keyTimes="0;.15;.3;1"/>
  <ellipse cx="80" cy="455" rx="24" ry="15" fill="#F7C948"/>
  <circle cx="92" cy="434" r="13" fill="#F7C948"/>
  <path d="M103 433 L114 436 L103 440 Z" fill="#F0883E"/>
  <circle cx="95" cy="431" r="2.2" fill="#1F2328"/>
  <path d="M64 452 Q76 446 86 454" stroke="#E0A82E" stroke-width="2.5" fill="none" stroke-linecap="round"/>
</g>

<!-- mug -->
<g class="steam" fill="none" stroke-width="2.2" stroke-linecap="round">
  <path d="M376 412 C370 404 382 398 376 390"><animate attributeName="opacity" dur="2.4s" repeatCount="indefinite" values="0;.9;0"/><animateTransform attributeName="transform" type="translate" dur="2.4s" repeatCount="indefinite" values="0 4;0 -6"/></path>
  <path d="M390 412 C384 404 396 398 390 390"><animate attributeName="opacity" dur="2.4s" begin="1.2s" repeatCount="indefinite" values="0;.9;0"/><animateTransform attributeName="transform" type="translate" dur="2.4s" begin="1.2s" repeatCount="indefinite" values="0 4;0 -6"/></path>
</g>
<rect x="364" y="420" width="40" height="50" rx="7" fill="#F6F8FA" stroke="#57606A" stroke-width="2"/>
<path d="M404 432 C418 432 418 456 404 456" fill="none" stroke="#57606A" stroke-width="2.5"/>
<text x="384" y="450" text-anchor="middle" font-family="{MONO}" font-size="13" font-weight="700" fill="#1A7F37">&gt;_</text>

<!-- stats -->
<rect class="card" x="16" y="510" width="428" height="112" rx="18" stroke-width="1.2"/>
<path class="line" d="M159 534 V598 M301 534 V598" stroke-width="1"/>
<g font-family="{SANS}" text-anchor="middle">
  <text class="fg" x="87" y="566" font-size="28" font-weight="700">50+</text><text class="mut" x="87" y="590" font-size="12.5">projects shipped</text>
  <text class="fg" x="230" y="566" font-size="28" font-weight="700">40+</text><text class="mut" x="230" y="590" font-size="12.5">clients</text>
  <text class="fg" x="373" y="566" font-size="28" font-weight="700">12</text><text class="mut" x="373" y="590" font-size="12.5">countries</text>
</g>

<!-- now -->
<rect class="card" x="16" y="640" width="428" height="72" rx="18" stroke-width="1.2"/>
<circle class="acc" cx="44" cy="676" r="5"><animate attributeName="opacity" dur="1.6s" repeatCount="indefinite" values="1;.25;1"/></circle>
<circle class="acc" cx="44" cy="676" r="5" fill-opacity=".35"><animate attributeName="r" dur="1.6s" repeatCount="indefinite" values="5;11"/><animate attributeName="opacity" dur="1.6s" repeatCount="indefinite" values=".6;0"/></circle>
<text class="acc" x="60" y="680.5" font-family="{MONO}" font-size="12" font-weight="700" letter-spacing="1.5">NOW</text>
{now_lines()}
</svg>
"""


def now_lines():
    total = NOW_SLOT * len(NOW)
    out = []
    for i, line in enumerate(NOW):
        a, b = i / len(NOW), (i + 1) / len(NOW)
        f = 0.25 / total
        keys = f"0;{a:.4f};{a + f:.4f};{b - f:.4f};{b:.4f};1"
        out.append(
            f'<text class="fg" x="102" y="681" font-family="{SANS}" font-size="13.5" font-weight="500" opacity="0">{escape(line)}'
            f'<animate attributeName="opacity" dur="{total}s" repeatCount="indefinite" keyTimes="{keys}" values="0;0;1;1;0;0"/>'
            f'<animateTransform attributeName="transform" type="translate" dur="{total}s" repeatCount="indefinite" keyTimes="{keys}" values="0 6;0 6;0 0;0 0;0 -6;0 -6"/></text>'
        )
    return "".join(out)


# ------------------------------------------------------------- projects ---

ICONS = {
    "radar": '<circle cx="31" cy="26" r="7.5"/><circle cx="31" cy="26" r="3.5"/><path d="M31 26 L37 20"/>',
    "agents": '<circle cx="31" cy="19.5" r="2.6"/><circle cx="24.5" cy="31" r="2.6"/><circle cx="37.5" cy="31" r="2.6"/><path d="M29.7 21.8 L25.8 28.7 M32.3 21.8 L36.2 28.7 M27.2 31 H34.8"/>',
    "mail": '<rect x="22" y="20" width="18" height="13" rx="2.5"/><path d="M22.5 21.5 L31 27.5 L39.5 21.5"/>',
    "shield": '<path d="M31 18 L38.5 21 V26.5 C38.5 30.5 35.5 33.3 31 34.5 C26.5 33.3 23.5 30.5 23.5 26.5 V21 Z"/><path d="M27.5 26.3 L30 28.8 L34.6 24"/>',
    "spark": '<path d="M31 18 L33 24 L39 26 L33 28 L31 34 L29 28 L23 26 L29 24 Z"/>',
    "camera": '<rect x="22" y="21.5" width="18" height="12.5" rx="2.5"/><circle cx="31" cy="27.7" r="3.6"/><path d="M27 21.5 L28.5 19 H33.5 L35 21.5"/>',
    "braces": '<path d="M27 19 C24 19 25 25 22.5 26 C25 27 24 33 27 33 M35 19 C38 19 37 25 39.5 26 C37 27 38 33 35 33"/>',
    "chart": '<path d="M22.5 32 L28 25.5 L32 28.5 L39.5 20"/><path d="M35 20 H39.5 V24.5"/>',
    "match": '<circle cx="27.5" cy="26" r="5.5"/><circle cx="34.5" cy="26" r="5.5"/>',
    "cap": '<path d="M22 24 L31 20 L40 24 L31 28 Z"/><path d="M26 26 V30.5 C28.5 32.5 33.5 32.5 36 30.5 V26"/>',
    "grid": '<rect x="23" y="18.5" width="6.5" height="6.5" rx="1.8"/><rect x="32.5" y="18.5" width="6.5" height="6.5" rx="1.8"/><rect x="23" y="28" width="6.5" height="6.5" rx="1.8"/><rect x="32.5" y="28" width="6.5" height="6.5" rx="1.8"/>',
}

PROJECTS = [
    ("Intrace", "AI OSINT for govt & intel · 150+ sources", "OSINT", "radar", "#2F81F7"),
    ("Ignitic AI", "Agentic commerce · 12 agents · 150+ tools", "Agents", "agents", "#F0883E"),
    ("Cadensend", "AI email courses with cited sources", "RAG", "mail", "#A371F7"),
    ("Ocherfort", "Local-first security CLI · 6 scanners", "Security", "shield", "#D29922"),
    ("PK Agent Skills", "147 agent skills for Pakistan data", "Open source", "spark", "#2DA44E"),
    ("LuminaAI", "AI product photos · 1,500+ generations", "GenAI", "camera", "#DB61A2"),
    ("APIGen", "Prompt or YAML → deployed API + SDKs", "DevTools", "braces", "#1B9AAA"),
    ("PSX API", "Open-source Pakistan stock exchange API", "Open source", "chart", "#E5534B"),
    ("FindIntrovs", "Graph-based matching on Go + Neo4j", "Graph", "match", "#6E7BF2"),
    ("NustDevs", "NUST developer index · LangGraph", "Search", "cap", "#2AA198"),
    ("Crewqo", "Team OS for agencies · payroll to portal", "SaaS", "grid", "#7CB342"),
]
STEP = 1.4
ROW_H = 52


def row(i, name, desc, tag, icon, color):
    # Each row is its own image with its own clock, and browsers keep a cached
    # image's clock running, so rows can't be held in lockstep. On a fresh load
    # they light up 01 -> 11 in order; after that each row repeats on its own
    # period, so any drift reads as live activity rather than a broken sequence.
    period = 12 + ((i * 7) % len(PROJECTS)) * 0.8
    a = 1.6 / period
    keys = f"0;0.02;{a - 0.02:.4f};{a:.4f};1"
    on = f'dur="{period:.1f}s" begin="{0.4 + i * STEP:.1f}s" repeatCount="indefinite" keyTimes="{keys}"'
    tw = len(tag) * 6.3 + 18
    tx = 418 - tw
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 460 {ROW_H}" width="460" height="{ROW_H}" role="img" aria-label="{escape(name)}: {escape(desc)}">
<style>{THEME}</style>
<rect x="0" y="3" width="460" height="46" rx="12" fill="{color}" opacity="0"><animate attributeName="opacity" {on} values="0;.11;.11;0;0"/></rect>
<rect x="0" y="14" width="3" height="24" rx="1.5" fill="{color}" opacity="0"><animate attributeName="opacity" {on} values="0;1;1;0;0"/></rect>
<rect x="60" y="46" height="2" rx="1" width="0" fill="{color}"><animate attributeName="width" {on} values="0;0;360;0;0"/></rect>
<rect x="14" y="9" width="34" height="34" rx="10" fill="{color}" fill-opacity=".14"/>
<g fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{ICONS[icon]}</g>
<text class="fg" x="60" y="23" font-family="{SANS}" font-size="14.5" font-weight="600">{escape(name)}</text>
<text class="mut" x="60" y="40" font-family="{SANS}" font-size="12">{escape(desc)}</text>
<rect x="{tx:.0f}" y="16" width="{tw:.0f}" height="20" rx="10" fill="{color}" fill-opacity=".13"/>
<text x="{tx + tw / 2:.0f}" y="29.5" text-anchor="middle" font-family="{SANS}" font-size="10.5" font-weight="600" fill="{color}">{escape(tag)}</text>
<text class="mut" x="432" y="31" font-family="{SANS}" font-size="15">↗<animateTransform attributeName="transform" type="translate" {on} values="0 0;3 -3;3 -3;0 0;0 0"/></text>
</svg>
"""


HEADER = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 460 44" width="460" height="44" role="img" aria-label="Projects">
<style>{THEME}</style>
<circle class="acc" cx="20" cy="21" r="5"><animate attributeName="opacity" dur="1.6s" repeatCount="indefinite" values="1;.25;1"/></circle>
<circle class="acc" cx="20" cy="21" r="5" fill-opacity=".35"><animate attributeName="r" dur="1.6s" repeatCount="indefinite" values="5;10"/><animate attributeName="opacity" dur="1.6s" repeatCount="indefinite" values=".6;0"/></circle>
<text class="fg" x="36" y="26" font-family="{MONO}" font-size="13" font-weight="700" letter-spacing="2">PROJECTS</text>
<text class="mut" x="446" y="26" text-anchor="end" font-family="{SANS}" font-size="12.5">{len(PROJECTS)} builds · tap one to open</text>
<path class="line" d="M12 42 H448" stroke-width="1"/>
</svg>
"""

(OUT / "mascot.svg").write_text(hero())
(OUT / "projects.svg").write_text(HEADER)
for i, p in enumerate(PROJECTS):
    (OUT / f"p{i + 1:02d}.svg").write_text(row(i, *p))
print("built", len(PROJECTS) + 2, "files in", OUT)
