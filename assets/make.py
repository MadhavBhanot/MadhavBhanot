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

# header.svg's colours, dark to light. Everything here uses only these.
NIGHT, BLUE, SKY, ICE, WHITE = "#0d1528", "#28508f", "#6ea6e6", "#d6edff", "#f7f3ec"
INKY = f'stroke="{WHITE}" stroke-width="16"'  # as thick as the name in header.svg
GAP = 12

class Slice:
    """A window onto a bar 1200 wide, from x to x+w. Slices of one bar sit side by side with no gap, so each can have its own link."""
    def __init__(self, name, h, label, x=0, w=1200):
        self.name, self.h, self.label, self.x, self.w = name, h, label, x, w
        self.defs, self.css, self.body = {}, [], []
        random.seed(name)
    def add(self, s): self.body.append(s)
    def text(self, s, x, y, size, face=SERIF, fill=ICE, anchor="start", extra=""):
        w = face.width(s, size); x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        assert self.x + 6 <= x and x + w <= self.x + self.w - 6, f"{self.name}: '{s}' spans {x:.0f} to {x + w:.0f}"
        k, pen, out = size / face.upm, 0, []
        for c in s:
            g = face.cmap[ord(c)]; key = f"{face.tag}{ord(c)}"
            if key not in self.defs:
                p = SVGPathPen(face.gs, ntos=lambda v: str(round(v))); face.gs[g].draw(p); self.defs[key] = p.getCommands()
            if self.defs[key]: out.append(f'<use href="#{key}" x="{pen}"/>')
            pen += face.gs[g].width
        self.add(f'<g fill="{fill}" {extra}><g transform="translate({x:.1f} {y}) scale({k:.4f} {-k:.4f})">{"".join(out)}</g></g>')
        return x + w
    def save(self):
        d = "".join(f'<path id="{k}" d="{v}"/>' for k, v in self.defs.items() if v)
        css = "@keyframes spin{to{transform:rotate(360deg)}}" + "".join(self.css) + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        box = f'width="1200" y="{GAP}" height="{self.h-GAP}"'
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{self.x} 0 {self.w} {self.h}" role="img" aria-label="{self.label}"><style>{css}</style>'
               f'<defs><clipPath id="c"><rect {box} rx="20"/></clipPath><filter id="b" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="30"/></filter>{d}</defs>'
               f'<g clip-path="url(#c)"><rect {box} fill="{NIGHT}"/>{"".join(self.body)}</g></svg>')
        open(os.path.join(HERE, self.name + ".svg"), "w", encoding="utf8", newline="\n").write(svg)
        print(f"{self.name:15} {len(svg)//1024} KB")

# --- projects: one line that turns into each of them -------------------------
LINE = 150  # its height
STROKE = f'fill="none" stroke="{ICE}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"'
def line(c, d, extra=""): c.add(f'<path d="{d}" {STROKE} {extra}/>')

def gaminai(c, x):
    """The line trails off a galaxy."""
    c.css.append(".g{animation:spin 80s linear infinite}")
    dots = []
    for i in range(420):
        t = random.random() ** .75; a = i % 2 * math.pi + t * 5 + random.gauss(0, .26); r = 8 + t * 92
        dots.append(f'<circle cx="{r*math.cos(a):.0f}" cy="{r*math.sin(a):.0f}" r="{random.uniform(1,3)*(1.15-t*.5):.1f}" fill="{random.choice([SKY, ICE, WHITE])}" opacity="{random.uniform(.45,1):.2f}"/>')
    c.add(f'<g transform="translate({x} {LINE-14}) rotate(-16) scale(1 .62)"><g class="g">{"".join(dots)}</g></g>')
    c.add(f'<circle cx="{x}" cy="{LINE-14}" r="5" fill="{WHITE}"/><linearGradient id="fade" gradientUnits="userSpaceOnUse" x1="{x+34}" x2="{x+104}"><stop stop-color="{ICE}" stop-opacity="0"/><stop offset="1" stop-color="{ICE}"/></linearGradient>')
    line(c, f"M{x+30} {LINE-9}C{x+60} {LINE-2} {x+80} {LINE} {x+120} {LINE}", 'style="stroke:url(#fade)"')

def swar(c, x):
    """It starts to speak."""
    c.css.append(".v{transform-origin:0 %dpx;animation:v 2.3s ease-in-out infinite alternate}@keyframes v{0%%{transform:scaleY(.25)}30%%{transform:scaleY(.9)}55%%{transform:scaleY(.4)}100%%{transform:scaleY(1)}}.u{animation-duration:3.1s;animation-delay:-1.4s}" % LINE)
    def wave(f, amp):
        p = []
        for i in range(161):
            u = i / 160; e = math.sin(math.pi * u) ** 2
            p.append(f"{x-90+180*u:.1f} {LINE - amp * e * math.sin(u * f) * (.65 + .35 * math.sin(u * 17)):.1f}")
        return "M" + "L".join(p)
    c.add(f'<g class="v u" opacity=".55">'); line(c, wave(58, 62), f'style="stroke:{SKY}"'); c.add("</g>")
    c.add('<g class="v">'); line(c, wave(74, 84)); c.add("</g>")
    line(c, f"M{x-120} {LINE}H{x-90}M{x+90} {LINE}H{x+120}")

def proscape(c, x):
    """It goes around a clock."""
    c.css.append(".d{animation:d 60s linear infinite}@keyframes d{0%{opacity:1}100%{opacity:.2}}.h{animation:spin 60s linear infinite}")
    line(c, f"M{x-120} {LINE}H{x-74}M{x+74} {LINE}H{x+120}"); c.add(f'<circle cx="{x}" cy="{LINE}" r="74" {STROKE}/>')
    c.add(f'<g transform="translate({x} {LINE})">')
    for i in range(60):
        big = i % 5 == 0
        c.add(f'<g transform="rotate({i*6})"><rect class="d" x="{-1.3 if big else -.8}" y="-64" width="{2.6 if big else 1.6}" height="{13 if big else 7}" rx=".8" fill="{WHITE if big else SKY}" style="animation-delay:{i-60}s"/></g>')
    c.add(f'<g class="h"><path d="M0 0V-42" {STROKE}/></g><circle r="4" fill="{WHITE}"/></g>')

def runaway(c, x):
    """It is the ground someone runs on."""
    c.css.append(".r{animation:r .9s linear infinite}@keyframes r{from{transform:translate(12px,-130px)}to{transform:translate(0,0)}}"
                 ".a{animation:a .62s ease-in-out infinite alternate}@keyframes a{from{transform:rotate(-46deg)}to{transform:rotate(44deg)}}"
                 ".s{animation:s .62s ease-in-out infinite alternate}@keyframes s{from{transform:rotate(78deg)}to{transform:rotate(12deg)}}"
                 ".o{animation:o .31s ease-in-out infinite alternate}@keyframes o{to{transform:translateY(-9px)}}")
    line(c, f"M{x-120} {LINE}H{x+120}")
    drops = "".join(f'<path d="M{a:.0f} {b:.0f}l-1.6 {n:.0f}" opacity="{o:.2f}"/>' for a, b, n, o in ((random.uniform(x-84, x+88), random.uniform(16, 146), random.uniform(8, 16), random.uniform(.25, .75)) for _ in range(26)))
    c.add(f'<clipPath id="k"><rect x="{x-100}" y="12" width="200" height="{LINE-14}"/></clipPath><g clip-path="url(#k)" stroke="{SKY}" stroke-width="1.5" stroke-linecap="round"><g class="r">{drops}<g transform="translate(-12 130)">{drops}</g></g></g>')
    leg = lambda d: f'<g class="a" style="animation-delay:{d}s"><path d="M0 0V44"/><g transform="translate(0 44)"><g class="s" style="animation-delay:{d}s"><path d="M0 0V42"/></g></g></g>'
    arm = lambda d: f'<g class="a" style="animation-delay:{d}s"><path d="M0 0L-4 32L22 48"/></g>'
    c.add(f'<g transform="translate({x-4} {LINE-44}) scale(.52)"><g class="o" fill="none" stroke="{WHITE}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">{leg(0)}{leg(-.62)}<path d="M0 0L14 -66"/><circle cx="21" cy="-92" r="19" fill="{WHITE}" stroke="none"/><g transform="translate(13 -58)">{arm(-.62)}{arm(0)}</g></g></g>')

def movies(c, x):
    """It ends as a film."""
    c.css.append(".f{animation:f 24s linear infinite}@keyframes f{to{transform:translateX(-300px)}}")
    line(c, f"M{x-120} {LINE}H{x-84}")
    c.add(f'<clipPath id="k"><rect x="{x-84}" y="{LINE-46}" width="168" height="92" rx="9"/></clipPath><g clip-path="url(#k)"><g class="f">')
    for i in range(9):
        a = x - 84 + i * 60
        c.add(f'<rect x="{a+4}" y="{LINE-28}" width="52" height="56" rx="4" fill="{[BLUE, SKY, BLUE, ICE, BLUE][i%5]}" opacity=".6"/>'
              + "".join(f'<rect x="{a+5+j*15}" y="{b}" width="7" height="6" rx="2" fill="{ICE}" opacity=".7"/>' for j in range(4) for b in (LINE-39, LINE+33)))
    c.add(f'</g></g><rect x="{x-84}" y="{LINE-46}" width="168" height="92" rx="9" {STROKE}/>')

def project(i, name, draw, what, made_of):
    c = Slice("work-" + name.lower(), 362, f"{name}. {what}. {made_of}.", i * 240, 240); x = i * 240 + 120
    # one soft light behind all five, the same in every slice, and still, so the joins can't show
    c.add(f'<g filter="url(#b)" fill="{BLUE}"><ellipse cx="600" cy="{LINE}" rx="560" ry="44" opacity=".75"/><ellipse cx="600" cy="{LINE}" rx="250" ry="62" fill="{SKY}" opacity=".28"/></g>')
    draw(c, x)
    c.text(name, x, 270, 52, SCRIPT, WHITE, "middle", INKY)
    c.text(what, x, 312, 19, anchor="middle"); c.text(made_of, x, 337, 17, fill=SKY, anchor="middle")
    c.save()

for i, p in enumerate([
    ("Gaminai", gaminai, "Answers with sources", "React, pgvector, MCP"),
    ("Swar", swar, "Voice typing on your PC", "Rust, ONNX"),
    ("ProScape", proscape, "Focus, even offline", "React 19, IndexedDB"),
    ("RunAway", runaway, "A run through the rain", "Canvas 2D, Web Audio"),
    ("Movies", movies, "What to watch tonight", "React, Python"),
]): project(i, *p)

# --- work experience ---------------------------------------------------------
def jobs(rows):
    c = Slice("jobs", 262, "Work experience. " + ". ".join(f"{r[1]}, {r[0]}, {r[2]}, {r[3]}" for r in rows))
    c.css.append(".p{animation:spin 60s linear infinite}")
    e = "".join(f'<ellipse cy="-110" rx="46" ry="110" transform="rotate({a})"/>' for a in range(0, 360, 60))
    c.add(f'<g transform="translate(600 137)" opacity=".7"><g class="p" fill="{BLUE}" filter="url(#b)">{e}<circle r="52" fill="{SKY}" opacity=".55"/></g></g>')
    for x, (firm, role, where, when, lines) in zip([64, 660], rows):
        c.text(firm, x, 96, 74, SCRIPT, WHITE, extra=INKY)
        c.text(role, x + 2, 142, 25, ROMAN, WHITE)
        c.text(f"{where}. {when}", x + 2, 170, 19, fill=SKY)
        for i, l in enumerate(lines): c.text(l, x + 2, 205 + i * 27, 19.5, ROMAN)
    c.save()

jobs([
    ("Innate AI", "Full-stack and React developer", "Helsinki, remote", "Jul to Oct 2025",
     ["LLM research platform for VC advisors: agent interface,", "real-time WebSockets, RAG parsing and evals."]),
    ("Krishlabs", "Junior full-stack developer", "Bangalore", "Nov 2024 to Apr 2025",
     ["Instagram-style social app, end to end: reels, ranked", "feed, live chat and 50+ REST endpoints."]),
])

# --- open source: a main line with a branch merging in at each pull request --
def merged(i, name, what):
    c = Slice("oss-" + name, 84, f"Merged into {name}: {what}", i * 600, 600); x, y = i * 600 + 64, 48
    c.add(f'<g fill="none" stroke-width="2.4" stroke-linecap="round"><path d="M{x} {y+9}H{x+58}" stroke="{ICE}"/><path d="M{x+5} {y+9}C{x+20} {y+9} {x+14} {y-11} {x+27} {y-11}S{x+36} {y+9} {x+50} {y+9}" stroke="{SKY}"/></g><circle cx="{x+27}" cy="{y-11}" r="4" fill="{SKY}"/><circle cx="{x+50}" cy="{y+9}" r="5" fill="{WHITE}"/>')
    end = c.text(f"Merged into {name}", x + 78, y + 7, 22, fill=WHITE)
    c.text(what, end + 16, y + 7, 18, fill=SKY)
    c.save()

merged(0, "semantica", "a security test fix")
merged(1, "kana-dojo", "a new theme")
