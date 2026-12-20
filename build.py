"""Builds the animated SVGs for the GitHub profile README.

    python3 build.py assets

Everything animates with SMIL, which GitHub keeps when it shows an SVG as
an image (it allows no scripts and no web fonts). Edit MESSAGES or PROJECTS
below, run the command again, and bump the ?v= number on the image URLs in
README.md so browsers fetch the new files.
"""
import sys
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "assets")
OUT.mkdir(parents=True, exist_ok=True)

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

THEME = """
  .fg{fill:#1F2328} .mut{fill:#6E7781} .acc{fill:#0A8F5C}
  .st{stroke:#1F2328} .sa{stroke:#0A8F5C} .sl{stroke:#D8DEE4} .bg{fill:#FFFFFF}
  @media (prefers-color-scheme: dark){
    .fg{fill:#E6EDF3} .mut{fill:#8B949E} .acc{fill:#3DDC97}
    .st{stroke:#E6EDF3} .sa{stroke:#3DDC97} .sl{stroke:#2A3038} .bg{fill:#0D1117}
  }
"""
EASE = 'calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"'

# ----------------------------------------------------------------- hero ---

MESSAGES = [
    ("Hey, I'm Abdul Sami.", "I build production AI, not demos."),
    ("Backend and AI agents.", "OSINT systems, and the DevOps that runs them."),
    ("Backend & AI engineer", "at Intrace: 150+ sources, 50K entities, govt clients."),
    ("12 agents. 15 MCP servers.", "One agentic commerce platform: Ignitic AI."),
    ("“…the work of 6 people”", "Cole McLain, Head of Data & Analytics, Intrace"),
    ("Top Rated Plus.", "40+ clients across 12 countries on Upwork."),
    ("Pick a project →", "or say hi on LinkedIn."),
]
SLOT = 5.2          # seconds each message owns
WORD = 0.16         # seconds between words
HERO_H = 740
CYCLE = SLOT * len(MESSAGES)


def kt(t):
    return f"{min(max(t / CYCLE, 0), 1):.5f}"


def speech():
    """Each word fades in on its own, one after another; the mouth moves per word."""
    lines, mouth = [], [(0.0, 1)]
    for m, (big, small) in enumerate(MESSAGES):
        start, t = m * SLOT, m * SLOT + 0.35
        end = start + SLOT - 0.45
        for li, text in enumerate((big, small)):
            spans = []
            for w in text.split(" "):
                keys = f"0;{kt(start)};{kt(t)};{kt(t + 0.28)};{kt(end)};{kt(end + 0.3)};1"
                spans.append(
                    f'<tspan fill-opacity="0">{escape(w)} <animate attributeName="fill-opacity" dur="{CYCLE}s" '
                    f'repeatCount="indefinite" keyTimes="{keys}" values="0;0;0;1;1;0;0"/></tspan>'
                )
                mouth += [(t, 5), (t + WORD * 0.55, 1.5)]
                t += WORD
            size, cls, weight, y = (25, "fg", 650, 58) if li == 0 else (15.5, "mut", 400, 92)
            lines.append(f'<text class="{cls}" x="24" y="{y}" font-family="{SANS}" font-size="{size}" '
                         f'font-weight="{weight}" letter-spacing="{-0.4 if li == 0 else 0}">{"".join(spans)}</text>')
            t += 0.2
        mouth.append((t, 1))
    times, vals = [], []
    for tt, v in mouth:
        k = kt(tt)
        if times and times[-1] == k:
            vals[-1] = v
        else:
            times.append(k)
            vals.append(v)
    mouth_anim = (f'<animate attributeName="ry" dur="{CYCLE}s" repeatCount="indefinite" calcMode="discrete" '
                  f'keyTimes="{";".join(times)}" values="{";".join(map(str, vals))}"/>')
    return "".join(lines), mouth_anim


def draw(delay, dur=1.1):
    """Line-draw on load; if SMIL is off the line simply shows in full."""
    return (f'pathLength="1" stroke-dasharray="1 1"><animate attributeName="stroke-dashoffset" values="1;1;0" '
            f'keyTimes="0;{delay / (delay + dur):.3f};1" dur="{delay + dur}s" fill="freeze" {EASE}/>')


def hero():
    words, mouth_anim = speech()
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 460 {HERO_H}" width="460" height="{HERO_H}" role="img" aria-label="A line drawing of an engineer at a laptop, introducing Abdul Sami">
<style>{THEME}</style>
<defs>
  <clipPath id="lens"><circle cx="208" cy="272" r="14.5"/><circle cx="252" cy="272" r="14.5"/></clipPath>
  <radialGradient id="glow"><stop offset="0" stop-color="#3DDC97" stop-opacity=".45"/><stop offset="1" stop-color="#3DDC97" stop-opacity="0"/></radialGradient>
  <linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#8B949E" stop-opacity="0"/><stop offset=".5" stop-color="#8B949E" stop-opacity=".55"/><stop offset="1" stop-color="#8B949E" stop-opacity="0"/></linearGradient>
</defs>

{words}
<path class="sa" d="M118 116 C132 140 158 158 186 170" fill="none" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="2 6"/>

<!-- slow orbit -->
<g transform="translate(230 296)">
  <circle class="sl" r="150" fill="none" stroke-width="1.2" stroke-dasharray="1 9" stroke-linecap="round">
    <animateTransform attributeName="transform" type="rotate" values="0;360" dur="90s" repeatCount="indefinite"/>
  </circle>
  <g><animateTransform attributeName="transform" type="rotate" values="0;360" dur="14s" repeatCount="indefinite"/>
    <circle class="acc" cx="0" cy="-150" r="4"/><circle class="acc" cx="0" cy="-150" r="9" opacity=".18"/></g>
</g>

<!-- engineer -->
<g fill="none" stroke-linecap="round" stroke-linejoin="round">
  <animateTransform attributeName="transform" type="translate" values="0 0;0 -3;0 0" keyTimes="0;.5;1" dur="4s" repeatCount="indefinite" {EASE}/>
  <!-- shoulders, collar, strings -->
  <path class="st" stroke-width="2.6" d="M124 420 C130 380 166 358 206 350 C214 368 246 368 254 350 C294 358 330 380 336 420" {draw(0.1, 1.3)}</path>
  <path class="st" stroke-width="2.2" d="M221 366 V394 M239 366 V394" {draw(0.9, 0.5)}</path>
  <path class="st" stroke-width="2.6" d="M214 330 V350 M246 330 V350" {draw(0.5, 0.5)}</path>
  <!-- headphones -->
  <path class="sa" stroke-width="5" d="M190 340 C196 374 264 374 270 340" {draw(1.1, 0.6)}</path>
  <rect class="acc" x="180" y="328" width="14" height="22" rx="7" opacity="0"><animate attributeName="opacity" values="0;0;1" keyTimes="0;.8;1" dur="1.6s" fill="freeze"/></rect>
  <rect class="acc" x="266" y="328" width="14" height="22" rx="7" opacity="0"><animate attributeName="opacity" values="0;0;1" keyTimes="0;.8;1" dur="1.6s" fill="freeze"/></rect>
  <!-- head, with a slow tilt -->
  <g>
    <animateTransform attributeName="transform" type="rotate" values="0 230 330;-2 230 330;0 230 330;1.5 230 330;0 230 330" dur="9s" repeatCount="indefinite"/>
    <ellipse class="st" stroke-width="2.6" cx="230" cy="272" rx="55" ry="60" {draw(0.3, 1.2)}</ellipse>
    <path class="st" stroke-width="2.4" d="M175 262 C164 260 162 284 177 284 M285 262 C296 260 298 284 283 284" {draw(0.7, 0.5)}</path>
    <path class="fg" opacity="0" d="M174 262 C166 214 194 196 226 194 C234 180 264 176 280 192 C294 208 292 236 286 260 C280 240 270 230 258 226 C238 234 206 234 190 228 C182 236 177 248 174 262 Z"><animate attributeName="opacity" values="0;0;1" keyTimes="0;.7;1" dur="1.7s" fill="freeze"/></path>
    <path class="st" stroke-width="2.6" d="M196 248 Q208 242 220 247 M240 247 Q252 242 264 248" {draw(1.2, 0.4)}</path>
    <g class="st" stroke-width="3"><circle cx="208" cy="272" r="16" {draw(1.0, 0.6)}</circle><circle cx="252" cy="272" r="16" {draw(1.1, 0.6)}</circle></g>
    <path class="st" stroke-width="3" d="M224 270 Q230 265 236 270 M192 268 L177 264 M268 268 L283 264" {draw(1.3, 0.4)}</path>
    <g class="fg">
      <ellipse cx="208" cy="273" rx="3" ry="3.4"><animate attributeName="ry" values="3.4;3.4;.3;3.4" keyTimes="0;.94;.97;1" dur="4.6s" repeatCount="indefinite"/></ellipse>
      <ellipse cx="252" cy="273" rx="3" ry="3.4"><animate attributeName="ry" values="3.4;3.4;.3;3.4" keyTimes="0;.94;.97;1" dur="4.6s" repeatCount="indefinite"/></ellipse>
    </g>
    <g clip-path="url(#lens)"><path class="sa" stroke-width="5" opacity=".55" d="M170 300 L215 245 M250 300 L295 245">
      <animateTransform attributeName="transform" type="translate" values="-60 0;-60 0;60 0" keyTimes="0;.8;1" dur="5s" repeatCount="indefinite"/></path></g>
    <path class="st" stroke-width="2.2" d="M230 280 Q225 291 232 293" {draw(1.3, 0.3)}</path>
    <path class="st" stroke-width="2.4" d="M217 304 Q230 313 243 304" {draw(1.4, 0.3)}</path>
    <ellipse class="fg" cx="230" cy="308" rx="6" ry="1">{mouth_anim}</ellipse>
    <path class="st" stroke-width="2.4" stroke-dasharray="0.1 6" opacity=".55" d="M180 296 C188 322 208 334 230 334 C252 334 272 322 280 296"/>
  </g>
</g>

<!-- laptop, seen from behind -->
<rect class="bg st" x="126" y="398" width="208" height="136" rx="14" stroke-width="2.6" {draw(0.2, 1.2)}</rect>
<circle cx="230" cy="464" r="52" fill="url(#glow)"><animate attributeName="opacity" values=".35;.9;.35" dur="3.2s" repeatCount="indefinite" {EASE}/></circle>
<text class="acc" x="230" y="472" text-anchor="middle" font-family="{MONO}" font-size="20" font-weight="700">&lt;/&gt;</text>
<path class="st" stroke-width="3" d="M104 536 H356" {draw(0.6, 0.8)}</path>
<path d="M30 546 H430" stroke="url(#fade)" stroke-width="1"/>

<!-- numbers -->
<g font-family="{SANS}" text-anchor="middle">
  <text class="fg" x="88" y="640" font-size="30" font-weight="600" letter-spacing="-.5">50+</text><text class="mut" x="88" y="664" font-size="12.5">projects</text>
  <text class="fg" x="230" y="640" font-size="30" font-weight="600" letter-spacing="-.5">40+</text><text class="mut" x="230" y="664" font-size="12.5">clients</text>
  <text class="fg" x="372" y="640" font-size="30" font-weight="600" letter-spacing="-.5">12</text><text class="mut" x="372" y="664" font-size="12.5">countries</text>
</g>
</svg>
"""


# ------------------------------------------------------------- projects ---

PROJECTS = [
    ("Intrace", "AI OSINT platform for govt and intel teams"),
    ("Ignitic AI", "Agentic commerce: 12 agents, 150+ tools"),
    ("Cadensend", "AI email courses with cited sources"),
    ("Ocherfort", "Local-first security CLI, written in Go"),
    ("PK Agent Skills", "147 open agent skills for Pakistan data"),
    ("LuminaAI", "AI product photography, 1,500+ generations"),
    ("APIGen", "A prompt or YAML file becomes a deployed API"),
    ("PSX API", "Open-source Pakistan stock exchange API"),
    ("FindIntrovs", "Graph-based matching on Go and Neo4j"),
    ("NustDevs", "Search for NUST developers"),
    ("Crewqo", "Team OS for agencies, payroll to client portal"),
]
STEP = 1.4
ROW_H = 52


def row(i, name, desc):
    # Each row is its own image with its own clock, and browsers keep a cached
    # image's clock running, so rows can't be held in lockstep. On a fresh load
    # they light up 01 -> 11 in order; after that each row repeats on its own
    # period, so any drift reads as calm activity rather than a broken sequence.
    period = 12 + ((i * 7) % len(PROJECTS)) * 0.8
    a = 1.8 / period
    keys = f"0;0.03;{a - 0.03:.4f};{a:.4f};1"
    on = f'dur="{period:.1f}s" begin="{0.6 + i * STEP:.1f}s" repeatCount="indefinite" keyTimes="{keys}" calcMode="spline" keySplines=".4 0 .2 1;0 0 1 1;.4 0 .2 1;0 0 1 1"'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 460 {ROW_H}" width="460" height="{ROW_H}" role="img" aria-label="{escape(name)}: {escape(desc)}">
<style>{THEME}</style>
<g>
  <animateTransform attributeName="transform" type="translate" {on} values="0 0;6 0;6 0;0 0;0 0"/>
  <text class="mut" x="4" y="25" font-family="{MONO}" font-size="11">{i + 1:02d}</text>
  <text class="fg" x="36" y="25" font-family="{SANS}" font-size="17" font-weight="600" letter-spacing="-.2">{escape(name)}</text>
  <text class="acc" x="4" y="25" font-family="{MONO}" font-size="11" opacity="0">{i + 1:02d}<animate attributeName="opacity" {on} values="0;1;1;0;0"/></text>
  <text class="acc" x="36" y="25" font-family="{SANS}" font-size="17" font-weight="600" letter-spacing="-.2" opacity="0">{escape(name)}<animate attributeName="opacity" {on} values="0;1;1;0;0"/></text>
  <text class="mut" x="36" y="42" font-family="{SANS}" font-size="12.5">{escape(desc)}</text>
</g>
<text class="acc" x="452" y="30" text-anchor="end" font-family="{SANS}" font-size="16" opacity="0">→<animate attributeName="opacity" {on} values="0;1;1;0;0"/><animateTransform attributeName="transform" type="translate" {on} values="-8 0;0 0;0 0;-8 0;-8 0"/></text>
<path class="sl" d="M0 51.5 H460" stroke-width="1"/>
<rect class="acc" x="0" y="50.5" height="2" width="0"><animate attributeName="width" {on} values="0;0;460;460;0"/><animate attributeName="opacity" {on} values="1;1;1;0;1"/></rect>
</svg>
"""


HEADER = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 460 44" width="460" height="44" role="img" aria-label="Selected work">
<style>{THEME}</style>
<text class="mut" x="4" y="26" font-family="{MONO}" font-size="11" letter-spacing="2.5">SELECTED WORK</text>
<text class="mut" x="456" y="26" text-anchor="end" font-family="{MONO}" font-size="11" letter-spacing="1">{len(PROJECTS):02d}</text>
<path class="sl" d="M0 43.5 H460" stroke-width="1"/>
</svg>
"""

for old in OUT.glob("*.svg"):
    old.unlink()
(OUT / "mascot.svg").write_text(hero())
(OUT / "projects.svg").write_text(HEADER)
for i, p in enumerate(PROJECTS):
    (OUT / f"p{i + 1:02d}.svg").write_text(row(i, *p))
print("built", len(PROJECTS) + 2, "files in", OUT)
