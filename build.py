"""Builds the animated SVGs for the GitHub profile README.

Everything animates with SMIL, which GitHub keeps when it shows an SVG
as an image (no scripts, no external fonts allowed there).
"""
import sys
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

THEME = """
  .fg{fill:#1F2328} .mut{fill:#59636E} .acc{fill:#D4691F} .accs{stroke:#D4691F}
  .bub{fill:#FFFFFF;stroke:#D0D7DE} .card{fill:#F6F8FA;stroke:#D0D7DE} .line{stroke:#D0D7DE}
  @media (prefers-color-scheme: dark){
    .fg{fill:#E6EDF3} .mut{fill:#9198A1} .acc{fill:#F0883E} .accs{stroke:#F0883E}
    .bub{fill:#161B22;stroke:#30363D} .card{fill:#0D1117;stroke:#30363D} .line{stroke:#30363D}
  }
"""

# ---------------------------------------------------------------- mascot ---

MESSAGES = [
    ("Hi! I'm Abdul Sami.", "I ship production AI, not demos."),
    ("Backend, AI agents, OSINT systems", "and the DevOps that runs them."),
    ("Python, Go, LangGraph, MCP,", "Kubernetes, Postgres, Neo4j."),
    ("Founding engineer at Intrace:", "150+ sources, 50K entities."),
    ('"He will do the work of 6 people."', "  - Cole McLain, Intrace"),
    ("Top Rated Plus on Upwork.", "40+ clients in 12 countries."),
    ("Pick a project on the right →", "or say hi on LinkedIn."),
]
SLOT = 5.0          # seconds each message owns
CHAR = 0.045        # seconds per typed character
FONT = 16.5
CW = 10.0           # forced width of one monospace character (textLength)
TX, TY = (40, 70), (40, 108)   # x and baseline y of the two bubble lines
CYCLE = SLOT * len(MESSAGES)


def kt(t):
    return f"{min(max(t / CYCLE, 0), 1):.5f}"


def discrete(points, end_value):
    """points: [(time, value)] sorted; returns keyTimes, values for SMIL."""
    pts = [(0.0, end_value)] + points
    times, vals = [], []
    for t, v in pts:
        k = kt(t)
        if times and times[-1] == k:
            vals[-1] = v
        else:
            times.append(k)
            vals.append(v)
    return ";".join(times), ";".join(str(v) for v in vals)


def mascot():
    clips, texts = [], []
    cursor = []          # (time, x, y)
    mouth = []           # (time, ry)
    for m, lines in enumerate(MESSAGES):
        start = m * SLOT
        t = start + 0.25
        for li, line in enumerate(lines):
            n = len(line)
            x, y = (TX, TY)[li]
            cid = f"c{m}{li}"
            steps = [(start, 0)]
            for i in range(n + 1):
                steps.append((t + i * CHAR, round(i * CW + (2 if i else 0), 1)))
                cursor.append((t + i * CHAR, x + i * CW + 2, y - 15))
                mouth.append((t + i * CHAR, 6 if i % 3 else 1))
            steps.append((start + SLOT - 0.15, 0))
            keys, vals = discrete(steps, 0)
            clips.append(
                f'<clipPath id="{cid}"><rect x="{x - 2}" y="{y - 20}" height="28" width="0">'
                f'<animate attributeName="width" dur="{CYCLE}s" repeatCount="indefinite" '
                f'calcMode="discrete" keyTimes="{keys}" values="{vals}"/></rect></clipPath>'
            )
            texts.append(
                f'<text x="{x}" y="{y}" clip-path="url(#{cid})" class="fg" '
                f'font-family="{MONO}" font-size="{FONT}" textLength="{n * CW}" '
                f'lengthAdjust="spacingAndGlyphs" xml:space="preserve">{escape(line)}</text>'
            )
            t += n * CHAR + 0.25
            mouth.append((t - 0.25, 1))
    ck, cx = discrete([(a, b) for a, b, _ in cursor], TX[0] + 2)
    _, cy = discrete([(a, c) for a, _, c in cursor], TY[1] - 15)
    mk, mv = discrete(mouth, 1)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 460 484" width="460" height="484" role="img" aria-label="Mascot introducing Abdul Sami">
<style>{THEME}</style>
<defs>{''.join(clips)}</defs>

<!-- speech bubble -->
<path class="bub" stroke-width="1.5" d="M36 16 H424 a20 20 0 0 1 20 20 V132 a20 20 0 0 1 -20 20 H150 L104 196 L112 152 H36 a20 20 0 0 1 -20 -20 V36 a20 20 0 0 1 20 -20 Z"/>
{''.join(texts)}
<rect class="acc" width="8" height="18" rx="1">
  <animate attributeName="x" dur="{CYCLE}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{ck}" values="{cx}"/>
  <animate attributeName="y" dur="{CYCLE}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{ck}" values="{cy}"/>
  <animate attributeName="opacity" dur="0.9s" repeatCount="indefinite" calcMode="discrete" values="1;0"/>
</rect>

<!-- cat -->
<g>
  <animateTransform attributeName="transform" type="translate" dur="2.6s" repeatCount="indefinite" values="0 0;0 -4;0 0" keyTimes="0;0.5;1" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>
  <g stroke="#3B2A1E" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">
    <path fill="#F6A04D" d="M186 430 C236 430 240 360 214 352">
      <animateTransform attributeName="transform" type="rotate" dur="1.8s" repeatCount="indefinite" values="0 186 430;10 186 430;0 186 430"/>
    </path>
    <ellipse cx="128" cy="400" rx="72" ry="62" fill="#F6A04D"/>
    <ellipse cx="128" cy="410" rx="40" ry="38" fill="#FCE3C8" stroke="none"/>
    <ellipse cx="98" cy="458" rx="20" ry="11" fill="#F6A04D"/>
    <ellipse cx="158" cy="458" rx="20" ry="11" fill="#F6A04D"/>
    <path fill="#F6A04D" d="M70 266 L76 206 L120 244 Z"/>
    <path fill="#F6A04D" d="M186 266 L180 206 L136 244 Z"/>
    <path fill="#F7C59F" stroke="none" d="M80 252 L82 220 L106 242 Z"/>
    <path fill="#F7C59F" stroke="none" d="M176 252 L174 220 L150 242 Z"/>
    <ellipse cx="128" cy="292" rx="72" ry="58" fill="#F6A04D"/>
  </g>
  <g fill="none" stroke="#D97A2B" stroke-width="4" stroke-linecap="round">
    <path d="M128 238 V254"/><path d="M114 240 L117 252"/><path d="M142 240 L139 252"/>
  </g>
  <g fill="#3B2A1E">
    <ellipse cx="104" cy="290" rx="7" ry="8"><animate attributeName="ry" dur="4.2s" repeatCount="indefinite" values="8;8;1;8" keyTimes="0;0.92;0.96;1"/></ellipse>
    <ellipse cx="152" cy="290" rx="7" ry="8"><animate attributeName="ry" dur="4.2s" repeatCount="indefinite" values="8;8;1;8" keyTimes="0;0.92;0.96;1"/></ellipse>
  </g>
  <circle cx="106.5" cy="287" r="2.2" fill="#fff"/><circle cx="154.5" cy="287" r="2.2" fill="#fff"/>
  <circle cx="84" cy="312" r="9" fill="#F28B82" opacity=".55"/><circle cx="172" cy="312" r="9" fill="#F28B82" opacity=".55"/>
  <path d="M122 304 H134 L128 311 Z" fill="#E0607E"/>
  <ellipse cx="128" cy="322" rx="8" ry="1" fill="#7A2E2E">
    <animate attributeName="ry" dur="{CYCLE}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{mk}" values="{mv}"/>
  </ellipse>
  <path d="M116 314 Q122 320 128 313 Q134 320 140 314" fill="none" stroke="#3B2A1E" stroke-width="2.5" stroke-linecap="round"/>
  <g stroke="#3B2A1E" stroke-width="2" stroke-linecap="round" opacity=".7">
    <path d="M62 302 H40"/><path d="M62 312 L42 318"/><path d="M194 302 H216"/><path d="M194 312 L214 318"/>
  </g>
</g>

<!-- info card -->
<rect class="card" x="250" y="232" width="194" height="232" rx="16" stroke-width="1.5"/>
<circle class="acc" cx="272" cy="260" r="5"><animate attributeName="opacity" dur="1.6s" repeatCount="indefinite" values="1;.25;1"/></circle>
<text class="mut" x="284" y="265" font-family="{MONO}" font-size="12">shipping now</text>
<text class="fg" x="268" y="296" font-family="{SANS}" font-size="15" font-weight="600">Backend · AI Agents</text>
<text class="fg" x="268" y="318" font-family="{SANS}" font-size="15" font-weight="600">OSINT · DevOps</text>
<path class="line" d="M268 338 H426" stroke-width="1"/>
<g font-family="{SANS}" font-size="14">
  <text x="268" y="366"><tspan class="acc" font-weight="700">50+</tspan><tspan class="mut" dx="8">projects</tspan></text>
  <text x="268" y="392"><tspan class="acc" font-weight="700">40+</tspan><tspan class="mut" dx="8">clients</tspan></text>
  <text x="268" y="418"><tspan class="acc" font-weight="700">12</tspan><tspan class="mut" dx="8">countries</tspan></text>
  <text x="268" y="444"><tspan class="acc" font-weight="700">Top</tspan><tspan class="mut" dx="8">Rated Plus</tspan></text>
</g>
</svg>
"""


# -------------------------------------------------------------- projects ---

PROJECTS = [
    ("Intrace", "AI OSINT for govt and intel teams"),
    ("Ignitic AI", "Agentic ecommerce · 12 agents"),
    ("Cadensend", "AI email courses with cited sources"),
    ("Ocherfort", "Local-first security CLI in Go"),
    ("PK Agent Skills", "147 open agent skills, Pakistan data"),
    ("LuminaAI", "AI product photography · 151 users"),
    ("APIGen", "Prompt or YAML → deployed API"),
    ("PSX API", "Open-source Pakistan stock API"),
    ("FindIntrovs", "Graph matching · Go + Neo4j"),
    ("NustDevs", "NUST developer index"),
    ("Crewqo", "Team OS for agencies · launching"),
]
STEP = 1.4


def row(i, name, desc):
    # Each row is its own image with its own clock, and browsers keep a cached
    # image's clock running, so rows can't be held in lockstep. On a fresh load
    # they light up 01 -> 11 in order; after that each row repeats on its own
    # period, so any drift reads as live activity rather than a broken sequence.
    period = 12 + ((i * 7) % len(PROJECTS)) * 0.8
    a = 1.6 / period
    keys = f"0;0.02;{a - 0.02:.4f};{a:.4f};1"
    on = f'dur="{period:.1f}s" begin="{0.4 + i * STEP:.1f}s" repeatCount="indefinite" keyTimes="{keys}"'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 460 44" width="460" height="44" role="img" aria-label="{escape(name)}: {escape(desc)}">
<style>{THEME}</style>
<rect class="acc" x="0" y="2" width="460" height="40" rx="10" opacity="0"><animate attributeName="opacity" {on} values="0;.13;.13;0;0"/></rect>
<rect class="acc" x="0" y="11" width="3" height="22" rx="1.5" opacity="0"><animate attributeName="opacity" {on} values="0;1;1;0;0"/></rect>
<rect class="acc" x="10" y="39" height="2" rx="1" width="0"><animate attributeName="width" {on} values="0;0;440;0;0"/></rect>
<text class="mut" x="16" y="27" font-family="{MONO}" font-size="12">{i + 1:02d}</text>
<text class="fg" x="46" y="27" font-family="{SANS}" font-size="14.5" font-weight="600">{escape(name)}</text>
<text class="mut" x="172" y="27" font-family="{SANS}" font-size="12.5">{escape(desc)}</text>
<text class="mut" x="432" y="28" font-family="{SANS}" font-size="15">↗<animateTransform attributeName="transform" type="translate" {on} values="0 0;3 -3;3 -3;0 0;0 0"/></text>
</svg>
"""


HEADER = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 460 40" width="460" height="40" role="img" aria-label="Projects">
<style>{THEME}</style>
<circle class="acc" cx="20" cy="20" r="5"><animate attributeName="opacity" dur="1.6s" repeatCount="indefinite" values="1;.25;1"/></circle>
<text class="fg" x="34" y="25" font-family="{MONO}" font-size="13" font-weight="700" letter-spacing="2">PROJECTS</text>
<text class="mut" x="444" y="25" text-anchor="end" font-family="{SANS}" font-size="12.5">tap one to open</text>
<path class="line" d="M10 39 H450" stroke-width="1"/>
</svg>
"""

(OUT / "mascot.svg").write_text(mascot())
(OUT / "projects.svg").write_text(HEADER)
for i, (n, d) in enumerate(PROJECTS):
    (OUT / f"p{i + 1:02d}.svg").write_text(row(i, n, d))
print("built", len(PROJECTS) + 2, "files in", OUT)
