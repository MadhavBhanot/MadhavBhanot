"""Draws the cards in the README. Change the words at the bottom, then: pip install fonttools && python assets/make.py
Text becomes outlines, because an SVG on GitHub can't load fonts. Needs Georgia (comes with Windows)."""
import math, os, random
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

HERE = os.path.dirname(os.path.abspath(__file__))

class Face:
    def __init__(self, path, tag):
        self.f = TTFont(path); self.tag = tag
        self.cmap, self.gs, self.upm = self.f.getBestCmap(), self.f.getGlyphSet(), self.f["head"].unitsPerEm
    def width(self, s, size): return sum(self.gs[self.cmap[ord(c)]].width for c in s) * size / self.upm

SCRIPT = Face(os.path.join(HERE, "pinyon.ttf"), "s")
SERIF = Face("C:/Windows/Fonts/georgiai.ttf", "g")
ROMAN = Face("C:/Windows/Fonts/georgia.ttf", "r")

# header.svg's colours, dark to light. Every tile uses only these.
NIGHT, BLUE, SKY, ICE, WHITE = "#0d1528", "#28508f", "#6ea6e6", "#d6edff", "#f7f3ec"
INKY = f'stroke="{WHITE}" stroke-width="16"'  # as thick as the name in header.svg
GAP = 12

class Card:
    """A tile w units wide, where the page is 1200. The gaps to its neighbours are see-through edges."""
    def __init__(self, name, w, h, label, left=0, right=0):
        self.name, self.w, self.h, self.label, self.left, self.right = name, w, h, label, left, right
        self.defs, self.css, self.body = {}, [], []
        random.seed(name)
    def add(self, s): self.body.append(s)
    def text(self, s, x, y, size, face=SERIF, fill=ICE, anchor="start", extra="", limit=None):
        w = face.width(s, size); x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        limit = limit or self.w - self.right - 16
        assert x + w <= limit, f"{self.name}: '{s}' ends at {x + w:.0f}, limit {limit}"
        k, pen, out = size / face.upm, 0, []
        for c in s:
            g = face.cmap[ord(c)]; key = f"{face.tag}{ord(c)}"
            if key not in self.defs:
                p = SVGPathPen(face.gs, ntos=lambda v: str(round(v))); face.gs[g].draw(p); self.defs[key] = p.getCommands()
            if self.defs[key]: out.append(f'<use href="#{key}" x="{pen}"/>')
            pen += face.gs[g].width
        self.add(f'<g fill="{fill}" {extra}><g transform="translate({x:.1f} {y}) scale({k:.4f} {-k:.4f})">{"".join(out)}</g></g>')
    def petals(self, x, y, r, opacity=1):
        """The header's blurred flower."""
        e = "".join(f'<ellipse cy="{-r*.5:.0f}" rx="{r*.21:.0f}" ry="{r*.5:.0f}" transform="rotate({a})"/>' for a in range(0, 360, 60))
        self.add(f'<g transform="translate({x} {y})" opacity="{opacity}"><g class="p" fill="{BLUE}" filter="url(#b)">{e}<circle r="{r*.24:.0f}" fill="{SKY}" opacity=".6"/></g></g>')
    def save(self):
        d = "".join(f'<path id="{k}" d="{v}"/>' for k, v in self.defs.items() if v)
        css = ".p{animation:spin 60s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}" + "".join(self.css) + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        box = f'x="{self.left}" y="{GAP}" width="{self.w-self.left-self.right}" height="{self.h-GAP}"'
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{self.label}"><style>{css}</style>'
               f'<defs><clipPath id="c"><rect {box} rx="20"/></clipPath><filter id="b" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="22"/></filter>{d}</defs>'
               f'<g clip-path="url(#c)"><rect {box} fill="{NIGHT}"/>{"".join(self.body)}</g></svg>')
        open(os.path.join(HERE, f"tile-{self.name}.svg"), "w", encoding="utf8", newline="\n").write(svg)
        print(f"{self.name:10} {len(svg)//1024} KB")

# --- one drawing per project, each centred on 0,0 ----------------------------
def gaminai(c):
    c.css.append(".g{animation:spin 90s linear infinite}")
    dots = []
    for i in range(420):
        t = random.random() ** .7; a = i % 2 * math.pi + t * 5.2 + random.gauss(0, .27); r = 12 + t * 158
        dots.append(f'<circle cx="{r*math.cos(a):.0f}" cy="{r*math.sin(a):.0f}" r="{random.uniform(1.1,3.6)*(1.15-t*.5):.1f}" fill="{random.choice([SKY, ICE, WHITE])}" opacity="{random.uniform(.45,1):.2f}"/>')
    c.add(f'<g transform="rotate(-18) scale(1 .56)"><g class="g">{"".join(dots)}</g></g>')

def swar(c):
    c.css.append(".v{transform-box:fill-box;transform-origin:center;animation:v 1.6s ease-in-out infinite alternate}@keyframes v{from{transform:scaleY(.22)}to{transform:scaleY(1)}}")
    for i in range(26):
        u = i / 25; h = 10 + 130 * math.sin(math.pi * u) ** 1.3 * (.45 + .55 * abs(math.sin(i * 1.7) * math.cos(i * .6)))
        c.add(f'<rect class="v" x="{-88+u*172:.0f}" y="{-h/2:.0f}" width="3.6" height="{h:.0f}" rx="1.8" fill="{WHITE if i%3 else SKY}" style="animation-duration:{random.uniform(.8,1.9):.2f}s;animation-delay:-{random.uniform(0,3):.2f}s"/>')

def proscape(c):
    c.css.append(".d{animation:d 60s linear infinite}@keyframes d{0%{opacity:1}100%{opacity:.16}}.h{animation:spin 60s linear infinite}")
    for i in range(60):
        long = i % 5 == 0
        c.add(f'<g transform="rotate({i*6})"><rect class="d" x="{-1.6 if long else -.9}" y="-64" width="{3.2 if long else 1.8}" height="{13 if long else 8}" rx=".9" fill="{WHITE if long else SKY}" style="animation-delay:{i-60}s"/></g>')
    c.add(f'<g class="h"><circle cy="-43" r="4" fill="{SKY}"/><path d="M0 0V-36" stroke="{WHITE}" stroke-width="2" stroke-linecap="round"/></g><circle r="3.5" fill="{WHITE}"/>')

def runaway(c):
    c.css.append(".r{animation:r .9s linear infinite}@keyframes r{from{transform:translate(20px,-240px)}to{transform:translate(0,0)}}"
                 ".a{animation:a .62s ease-in-out infinite alternate}@keyframes a{from{transform:rotate(-46deg)}to{transform:rotate(44deg)}}"
                 ".s{animation:s .62s ease-in-out infinite alternate}@keyframes s{from{transform:rotate(78deg)}to{transform:rotate(12deg)}}"
                 ".o{animation:o .31s ease-in-out infinite alternate}@keyframes o{to{transform:translateY(-9px)}}")
    drops = "".join(f'<path d="M{x:.0f} {y:.0f}l-2 {n:.0f}" opacity="{o:.2f}"/>' for x, y, n, o in ((random.uniform(-105, 110), random.uniform(-120, 120), random.uniform(10, 20), random.uniform(.2, .7)) for _ in range(34)))
    c.add(f'<g stroke="{SKY}" stroke-width="1.4" stroke-linecap="round"><g class="r">{drops}<g transform="translate(-20 240)">{drops}</g></g></g>')
    leg = lambda d: f'<g class="a" style="animation-delay:{d}s"><path d="M0 0V44"/><g transform="translate(0 44)"><g class="s" style="animation-delay:{d}s"><path d="M0 0V42"/></g></g></g>'
    arm = lambda d: f'<g class="a" style="animation-delay:{d}s"><path d="M0 0L-4 32L22 48"/></g>'
    c.add(f'<g transform="scale(.56)"><g class="o" fill="none" stroke="{WHITE}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">{leg(0)}{leg(-.62)}<path d="M0 0L14 -66"/><circle cx="21" cy="-92" r="19" fill="{WHITE}" stroke="none"/><g transform="translate(13 -58)">{arm(-.62)}{arm(0)}</g></g></g>')

def movies(c):
    c.css.append(".f{animation:f 30s linear infinite}@keyframes f{to{transform:translateX(-520px)}}")
    c.add('<g transform="rotate(-11)"><g class="f">')
    for i in range(10):
        x = -240 + i * 104
        c.add(f'<rect x="{x}" y="-46" width="105" height="92" fill="#080d1a"/><rect x="{x+5}" y="-30" width="94" height="60" rx="4" fill="{[BLUE, SKY, ICE, BLUE, SKY][i%5]}"/>'
              + "".join(f'<rect x="{x+6+j*20.8:.0f}" y="{y}" width="9" height="7" rx="2" fill="{ICE}" opacity=".75"/>' for j in range(5) for y in (-41, 34)))
    c.add("</g></g>")
    # the strip slides behind the words, so it fades out before it reaches them
    c.add(f'<linearGradient id="fade" gradientUnits="userSpaceOnUse" x1="-150" x2="-70"><stop stop-color="{NIGHT}"/><stop offset="1" stop-color="{NIGHT}" stop-opacity="0"/></linearGradient><rect x="-330" y="-120" width="270" height="240" fill="url(#fade)"/>')

# --- the words ---------------------------------------------------------------
def tile(name, w, h, draw, at, title, lines, meta, size, left=0, right=0, glow=150):
    c = Card(name, w, h, f"{title}. {' '.join(lines)} {meta}", left, right)
    c.petals(*at, glow)
    c.add(f'<g transform="translate({at[0]} {at[1]})">'); draw(c); c.add("</g>")
    x, big = left + 32, w > 450
    c.text(title, x, GAP + (92 if big else 70), size, SCRIPT, WHITE, extra=INKY)
    step, body = (34, 27) if big else (28, 22)
    for i, l in enumerate(lines): c.text(l, x, GAP + (150 if big else 116) + i * step, body)
    c.text(meta, x, h - 26, 19 if big else 17, fill=SKY)
    c.save()

tile("gaminai", 696, 262, gaminai, (520, 137), "Gaminai", ["Ask it anything. It answers", "with its sources showing."], "React, Express, pgvector, MCP", 100, right=6, glow=190)
tile("swar", 504, 262, swar, (396, 100), "Swar", ["Hold a key and speak.", "Your words land in any app."], "Rust, ONNX, on your own PC", 100, left=6, glow=160)
tile("proscape", 400, 212, proscape, (308, 128), "ProScape", ["Focus, even", "when offline."], "React 19, IndexedDB", 56, right=8, glow=120)
tile("runaway", 400, 212, runaway, (318, 146), "RunAway", ["A stickman", "in the rain."], "Canvas 2D, Web Audio", 56, left=4, right=4, glow=120)
tile("movies", 400, 212, movies, (330, 120), "Movies", ["Something to", "watch tonight."], "React, Python", 56, left=8, glow=120)

def experience(jobs):
    c = Card("experience", 1200, 262, "Work experience. " + ". ".join(f"{j[0]}, {j[1]}, {j[2]}" for j in jobs))
    c.css.append(".b{animation:b 7s ease-in-out infinite alternate}@keyframes b{from{transform:scale(.86) rotate(-8deg)}to{transform:scale(1.08) rotate(14deg)}}"
                 ".w{animation:w 9s linear infinite}@keyframes w{from{stroke-dashoffset:.12}to{stroke-dashoffset:-1.12}}")
    c.petals(52, 64, 130, .8); c.petals(632, 64, 130, .8)
    for x, (when, role, where, lines) in zip([52, 632], jobs):
        e = "".join(f'<ellipse cy="-13" rx="5" ry="12.5" transform="rotate({a})"/>' for a in range(0, 360, 60))
        c.add(f'<g transform="translate({x} 64)"><g class="b"><g fill="{ICE}">{e}</g><circle r="4.6" fill="{BLUE}"/></g></g>')
        c.text(when, x + 34, 71, 20, fill=SKY)
        line = f"M{x+50+SERIF.width(when, 20):.0f} 64H{x+516}"
        c.add(f'<g fill="none" stroke-linecap="round"><path d="{line}" stroke="{SKY}" stroke-width="1.5" opacity=".35"/><path class="w" d="{line}" pathLength="1" stroke-dasharray=".12 1.12" stroke="{ICE}" stroke-width="2"/></g>')
        c.text(role, x, 126, 28, ROMAN, WHITE, limit=x + 530); c.text(where, x, 156, 21, fill=SKY)
        for i, l in enumerate(lines): c.text(l, x, 194 + i * 30, 21, ROMAN, limit=x + 530)
    c.save()

experience([
    ("Jul to Oct 2025", "Full-stack and React developer", "Innate AI, Helsinki, remote",
     ["LLM research platform for VC advisors: agent", "interface, real-time WebSockets, RAG and evals."]),
    ("Nov 2024 to Apr 2025", "Junior full-stack developer", "Krishlabs, Bangalore",
     ["Instagram-style social app, end to end: reels,", "ranked feed, live chat and 50+ REST endpoints."]),
])
