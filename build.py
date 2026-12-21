"""Builds the animated SVGs and the README for the GitHub profile.

    python3 build.py

Everything animates with SMIL, which GitHub keeps when it shows an SVG as
an image (it allows no scripts and no web fonts). Edit MESSAGES, PROJECTS or
LINKS below and run it again. Each image URL in the README carries a hash of
the file, so browsers fetch a fresh copy whenever a file changes.
"""
import hashlib
import json
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

ROOT = Path(__file__).parent
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

THEME = """
  .fg{fill:#1F2328} .mut{fill:#6E7781}
  .st{stroke:#1F2328} .sl{stroke:#E1E4E8} .bg{fill:#FFFFFF} .sb{stroke:#FFFFFF}
  @media (prefers-color-scheme: dark){
    .fg{fill:#E6EDF3} .mut{fill:#8B949E}
    .st{stroke:#E6EDF3} .sl{stroke:#262C34} .bg{fill:#0D1117} .sb{stroke:#0D1117}
  }
"""
EASE = 'calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"'

# ----------------------------------------------------------------- hero ---

MESSAGES = [
    ("Hey, I'm Abdul Sami.", "I build production AI, not demos."),
    ("Backend and AI agents.", "Plus OSINT systems and the DevOps to run them."),
    ("Backend & AI engineer", "at Intrace, working with 150+ data sources."),
    ("I also built Ignitic AI:", "12 agents and 15 MCP servers for ecommerce."),
    ("“…the work of 6 people”", "Cole McLain, Head of Data & Analytics, Intrace"),
    ("Top Rated Plus on Upwork.", "40+ clients in 12 countries."),
    ("My projects are on the right.", "Or say hi on LinkedIn."),
]
SLOT = 5.2          # seconds each message owns
WORD = 0.16         # seconds between words
HERO_H = 540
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
                mouth += [(t, 5), (t + WORD * 0.55, 1.2)]
                t += WORD
            size, cls, weight, y = (25, "fg", 650, 48) if li == 0 else (15.5, "mut", 400, 80)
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


def draw(delay, dur=0.9):
    """Line-draw on load; if SMIL is off the line simply shows in full."""
    return (f'pathLength="1" stroke-dasharray="1 1"><animate attributeName="stroke-dashoffset" values="1;1;0" '
            f'keyTimes="0;{delay / (delay + dur):.3f};1" dur="{delay + dur}s" fill="freeze" {EASE}/>')


def appear(at):
    return f'opacity="0"><animate attributeName="opacity" values="0;0;1" keyTimes="0;{at / (at + 0.4):.3f};1" dur="{at + 0.4}s" fill="freeze"/>'


def hero():
    words, mouth_anim = speech()
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 460 {HERO_H}" width="460" height="{HERO_H}" role="img" aria-label="A line drawing of a bearded engineer at a laptop, introducing Abdul Sami">
<style>{THEME}</style>
<g transform="translate(0 8)">
{words}
<g transform="translate(0 -44)">

<g fill="none" stroke-linecap="round" stroke-linejoin="round">
  <animateTransform attributeName="transform" type="translate" values="0 0;0 -2.5;0 0" keyTimes="0;.5;1" dur="4.2s" repeatCount="indefinite" {EASE}/>
  <!-- shoulders and neck -->
  <path class="st" stroke-width="2.8" d="M108 424 C114 380 160 362 206 354 C214 368 246 368 254 354 C300 362 346 380 352 424" {draw(0.1, 1.1)}</path>
  <path fill="#E8BB98" d="M212 326 H248 V356 C240 364 220 364 212 356 Z" {appear(0.5)}</path>
  <path class="st" stroke-width="2.8" d="M212 330 V354 M248 330 V354" {draw(0.4, 0.4)}</path>
  <!-- head, with a slow tilt -->
  <g>
    <animateTransform attributeName="transform" type="rotate" values="0 230 340;-1.5 230 340;0 230 340;1.2 230 340;0 230 340" dur="10s" repeatCount="indefinite"/>
    <path fill="#EDC3A2" d="M178 244 C166 242 164 268 180 268 Z M282 244 C294 242 296 268 280 268 Z" {appear(0.6)}</path>
    <path fill="#EDC3A2" d="M178 236 C178 200 200 184 230 184 C260 184 282 200 282 236 L281 282 C279 312 258 334 230 336 C202 334 181 312 179 282 Z" {appear(0.3)}</path>
    <path class="st" stroke-width="2.8" d="M178 244 C166 242 164 268 180 268 M282 244 C294 242 296 268 280 268" {draw(0.6, 0.4)}</path>
    <path class="st" stroke-width="2.8" d="M178 236 C178 200 200 184 230 184 C260 184 282 200 282 236 L281 282 C279 312 258 334 230 336 C202 334 181 312 179 282 Z" {draw(0.2, 1.0)}</path>
    <!-- short hair, swept up -->
    <path fill="#2A221E" d="M176 246 C172 214 182 192 200 182 C210 164 240 156 262 164 C282 172 292 194 286 228 L284 246 C281 230 276 220 268 214 C252 220 216 222 194 214 C186 222 180 232 178 246 Z" {appear(0.9)}</path>
    <g opacity=".5"><path stroke="#5A4C43" stroke-width="1.6" d="M208 182 C222 171 242 169 258 176 M204 196 C220 187 240 185 256 190" {appear(1.0)}</path></g>
    <!-- beard and moustache -->
    <path fill="#2A221E" d="M179 258 L180 286 C183 314 204 334 230 336 C256 334 277 314 280 286 L281 258 C278 276 274 288 266 296 C256 290 246 288 230 290 C214 288 204 290 194 296 C186 288 182 276 179 258 Z" {appear(1.1)}</path>
    <path fill="#2A221E" d="M208 297 C216 289 244 289 252 297 C244 300 236 298 230 300 C224 298 216 300 208 297 Z" {appear(1.1)}</path>
    <path stroke="#E8BB98" stroke-width="2.6" d="M218 307 Q230 313 242 307" {appear(1.2)}</path>
    <ellipse fill="#5A2320" stroke="#E8BB98" stroke-width="1.6" cx="230" cy="309" rx="7" ry="1">{mouth_anim}</ellipse>
    <!-- brows, glasses, eyes, nose -->
    <path stroke="#2A221E" stroke-width="4.2" d="M196 233 L220 231 M240 231 L264 233" {draw(1.0, 0.3)}</path>
    <g stroke="#1F2328" stroke-width="2.8">
      <rect x="193" y="243" width="30" height="22" rx="7" {draw(0.8, 0.5)}</rect>
      <rect x="237" y="243" width="30" height="22" rx="7" {draw(0.9, 0.5)}</rect>
      <path d="M223 252 Q230 248 237 252 M193 251 L180 248 M267 251 L280 248" {draw(1.0, 0.3)}</path>
    </g>
    <g fill="#1F2328">
      <ellipse cx="208" cy="255" rx="2.8" ry="3.2"><animate attributeName="ry" values="3.2;3.2;.3;3.2" keyTimes="0;.94;.97;1" dur="4.6s" repeatCount="indefinite"/></ellipse>
      <ellipse cx="252" cy="255" rx="2.8" ry="3.2"><animate attributeName="ry" values="3.2;3.2;.3;3.2" keyTimes="0;.94;.97;1" dur="4.6s" repeatCount="indefinite"/></ellipse>
    </g>
    <path stroke="#B9805F" stroke-width="2.4" d="M230 264 L226 279 L233 280" {draw(1.1, 0.3)}</path>
  </g>
</g>

<!-- laptop, seen from behind -->
<rect class="bg st" x="120" y="402" width="220" height="132" rx="12" stroke-width="2.8" {draw(0.2, 1.1)}</rect>
<circle class="st" cx="230" cy="468" r="8" fill="none" stroke-width="2.4" {draw(0.9, 0.4)}</circle>
<path class="st" stroke-width="3.2" stroke-linecap="round" d="M96 536 H364" {draw(0.5, 0.7)}</path>
</g>
</g>
</svg>
"""


# ------------------------------------------------------------- projects ---

PROJECTS = [
    ("Intrace", "OSINT platform for government intel teams", "https://intrace.ai"),
    ("Ignitic AI", "Agentic ecommerce platform, Go and Python", "https://github.com/Ignitic-AI/ignitic"),
    ("Cadensend", "AI email courses with cited sources", "https://github.com/HinterBuild/cadensend"),
    ("Ocherfort", "Security scanner that runs on your machine", "https://hinterbuild.com/products/ocherfort"),
    ("PK Agent Skills", "Agent skills for Pakistan's public data", "https://github.com/AbdulSami455/pakistan-agent-skills"),
    ("LuminaAI", "AI product photography for online stores", "https://luminaai.hinterbuild.com"),
    ("APIGen", "Turns a prompt or YAML file into an API", "https://www.producthunt.com/products/apigen"),
    ("PSX API", "Open API for the Pakistan Stock Exchange", "https://github.com/AbdulSami455/psx-api"),
    ("FindIntrovs", "People matching on a Neo4j graph", "https://github.com/AbdulSami455/Findintrovs-Golang-Neo4j"),
    ("NustDevs", "Directory of NUST developers", "https://github.com/AbdulSami455/Nust-devs"),
    ("Crewqo", "Runs an agency: team, payroll, clients", "https://crewqo.com"),
]
STEP = 1.4
ROW_H = 32


def row(i, name, desc):
    # Each row is its own image with its own clock, and browsers keep a cached
    # image's clock running, so rows can't be held in lockstep. On a fresh load
    # they underline top to bottom; after that each row repeats on its own
    # period, so any drift reads as calm activity rather than a broken sequence.
    period = 12 + ((i * 7) % len(PROJECTS)) * 0.8
    a = 1.8 / period
    keys = f"0;0.03;{a - 0.03:.4f};{a:.4f};1"
    on = (f'dur="{period:.1f}s" begin="{0.6 + i * STEP:.1f}s" repeatCount="indefinite" keyTimes="{keys}" '
          f'calcMode="spline" keySplines=".4 0 .2 1;0 0 1 1;.4 0 .2 1;0 0 1 1"')
    underline = round(len(name) * 8.0)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 460 {ROW_H}" width="460" height="{ROW_H}" role="img" aria-label="{escape(name)}: {escape(desc)}">
<style>{THEME}</style>
<text class="fg" x="2" y="20" font-family="{SANS}" font-size="15" font-weight="600">{escape(name)}</text>
<rect class="fg" x="2" y="24.5" height="1.5" rx=".8" width="0"><animate attributeName="width" {on} values="0;{underline};{underline};0;0"/></rect>
<text class="mut" x="136" y="20" font-family="{SANS}" font-size="13">{escape(desc)}</text>
<text class="mut" x="456" y="20" text-anchor="end" font-family="{SANS}" font-size="14">↗<animateTransform attributeName="transform" type="translate" {on} values="0 0;2 -2;2 -2;0 0;0 0"/></text>
<path class="sl" d="M0 31.5 H460" stroke-width="1"/>
</svg>
"""


HEADER = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 460 {ROW_H}" width="460" height="{ROW_H}" role="img" aria-label="Projects">
<style>{THEME}</style>
<text class="mut" x="2" y="20" font-family="{SANS}" font-size="13">Projects</text>
<path class="sl" d="M0 31.5 H460" stroke-width="1"/>
</svg>
"""

# ---------------------------------------------------------------- README ---

ALT = ("Hey, I'm Abdul Sami, backend and AI engineer at Intrace. I build AI agents, OSINT systems "
       "and the DevOps that runs them. Top Rated Plus on Upwork, 40+ clients in 12 countries.")
LINKEDIN = "https://linkedin.com/in/abdul-sami-a48b78234"
# (category, [(name, Simple Icons slug or None)]). Logos come from Simple Icons
# (CC0), saved in stack-icons.json; None draws a plain mark, for concepts and
# for brands that asked Simple Icons to drop their logo (OpenAI, AWS, Pinecone).
STACK = [
    ("AI and LLMs", [("OpenAI", None), ("Anthropic", "anthropic"), ("Gemini", "googlegemini"), ("LangChain", "langchain"),
                     ("LangGraph", "langgraph"), ("Vercel AI SDK", "vercel"), ("Hugging Face", "huggingface"),
                     ("MCP", "modelcontextprotocol"), ("RAG and vector search", None)]),
    ("Frontend", [("Next.js", "nextdotjs"), ("React", "react"), ("TypeScript", "typescript"), ("JavaScript", "javascript"),
                  ("Tailwind CSS", "tailwindcss"), ("shadcn/ui", "shadcnui"), ("Framer Motion", "framer")]),
    ("Backend and APIs", [("Python", "python"), ("FastAPI", "fastapi"), ("Node.js", "nodedotjs"), ("Express", "express"),
                          ("NestJS", "nestjs"), ("REST APIs", None), ("WebSockets", None)]),
    ("Data", [("PostgreSQL", "postgresql"), ("Supabase", "supabase"), ("MongoDB", "mongodb"), ("Redis", "redis"),
              ("pgvector", None), ("Pinecone", None), ("Qdrant", "qdrant"), ("Prisma", "prisma")]),
    ("Automation", [("n8n", "n8n"), ("Make", "make"), ("HubSpot", "hubspot"), ("Stripe", "stripe"), ("Webhooks", None)]),
    ("Cloud and DevOps", [("Docker", "docker"), ("AWS", None), ("Vercel", "vercel"), ("GitHub Actions", "githubactions"),
                          ("Kubernetes", "kubernetes"), ("Jenkins", "jenkins"), ("Git", "git")]),
    ("AI-assisted dev", [("Claude Code", "claude"), ("Cursor", "cursor"), ("GitHub Copilot", "githubcopilot")]),
]
ICON_PATHS = json.loads((ROOT / "stack-icons.json").read_text())


def text_width(text, size):
    """Rough width of system sans text, enough to space items without overlap."""
    w = 0.0
    for c in text:
        if c in "ijlI.,:;'|!tfr/":
            w += 0.32
        elif c == " ":
            w += 0.28
        elif c in "MWmw":
            w += 0.84
        elif c.isupper():
            w += 0.67
        elif c.isdigit():
            w += 0.57
        else:
            w += 0.56
    return w * size


def stack_svg():
    W, LABEL_W, X0, X1 = 920, 168, 176, 916
    ICON, FONT, GAP, LINE = 17, 14.5, 26, 32
    parts, y = [], 0
    parts.append(f'<text class="mut" x="2" y="20" font-family="{SANS}" font-size="13">Stack</text>'
                 f'<path class="sl" d="M0 31.5 H{W}" stroke-width="1"/>')
    y = 32
    for r, (label, items) in enumerate(STACK):
        x, line, cells = X0, 0, []
        for name, slug in items:
            w = ICON + 8 + text_width(name, FONT)
            if x + w > X1:
                x, line = X0, line + 1
            cy = y + 22 + line * LINE
            if slug:
                k = ICON / 24
                cells.append(f'<path class="fg" transform="translate({x:.1f} {cy - ICON / 2:.1f}) scale({k:.4f})" d="{ICON_PATHS[slug]}"/>')
            else:
                cells.append(f'<circle class="sm" cx="{x + ICON / 2:.1f}" cy="{cy:.1f}" r="6.5" fill="none" stroke-width="1.6"/>'
                             f'<circle class="mut" cx="{x + ICON / 2:.1f}" cy="{cy:.1f}" r="2"/>')
            cells.append(f'<text class="fg" x="{x + ICON + 8:.1f}" y="{cy + 4.6:.1f}" font-family="{SANS}" font-size="{FONT}">{escape(name)}</text>')
            x += w + GAP
        h = 22 + line * LINE + 18
        begin = 0.15 + r * 0.12
        parts.append(
            f'<g opacity="0"><animate attributeName="opacity" values="0;1" begin="{begin:.2f}s" dur=".7s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 6;0 0" begin="{begin:.2f}s" dur=".7s" fill="freeze" {EASE}/>'
            f'<text class="mut" x="2" y="{y + 26.6:.1f}" font-family="{SANS}" font-size="13">{escape(label)}</text>'
            f'{"".join(cells)}</g>'
            f'<path class="sl" d="M0 {y + h - 0.5:.1f} H{W}" stroke-width="1"/>'
        )
        y += h
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {y}" width="{W}" height="{y}" role="img" aria-label="Tech stack">'
            f'<style>{THEME} .sm{{stroke:#6E7781}} @media (prefers-color-scheme: dark){{ .sm{{stroke:#8B949E}} }}</style>'
            f'{"".join(parts)}</svg>\n')


LINKS = [
    ("LinkedIn", LINKEDIN),
    ("X", "https://twitter.com/abdulsami1211"),
    ("Upwork", "https://www.upwork.com/freelancers/muhammadabduls"),
    ("Medium", "https://medium.com/@as1987137"),
    ("Email", "mailto:as1987137@gmail.com"),
    ("Recommendations", "https://www.linkedin.com/in/abdul-sami-a48b78234/details/recommendations/"),
]


def write(name, svg):
    (OUT / name).write_text(svg)
    return f"assets/{name}?v={hashlib.sha1(svg.encode()).hexdigest()[:8]}"


for old in OUT.glob("*.svg"):
    old.unlink()
mascot = write("mascot.svg", hero())
header = write("projects.svg", HEADER)
rows = [(write(f"p{i + 1:02d}.svg", row(i, n, d)), n, d, url) for i, (n, d, url) in enumerate(PROJECTS)]

readme = [
    "<p>",
    f'<a href="{LINKEDIN}"><img src="{mascot}" width="47%" align="left" alt={quoteattr(ALT)}></a>',
    f'<img src="{header}" width="49%" alt="Projects"><br>',
]
readme += [f'<a href="{url}"><img src="{src}" width="49%" alt={quoteattr(f"{n}: {d}")}></a><br>' for src, n, d, url in rows]
readme[-1] = readme[-1].removesuffix("<br>")
stack = write("stack.svg", stack_svg())
stack_alt = "Tech stack. " + " ".join(f"{k}: {', '.join(n for n, _ in v)}." for k, v in STACK)
readme += ["</p>", '<br clear="left">', "", f'<img src="{stack}" width="100%" alt={quoteattr(stack_alt)}>', "", '<p align="center">',
           " &nbsp;·&nbsp;\n".join(f'<a href="{u}">{t}</a>' for t, u in LINKS), "</p>", ""]
(ROOT / "README.md").write_text("\n".join(readme))
print("built", len(rows) + 2, "images and README.md")
