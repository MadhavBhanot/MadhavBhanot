"""Draws the cards in the README. Change the words at the bottom, then: pip install fonttools && python assets/make.py
Text becomes outlines, because an SVG on GitHub can't load fonts. Needs Georgia Italic (comes with Windows)."""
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

INKY = 'stroke="#f7f3ec" stroke-width="16"'  # as thick as the name in header.svg

class Card:
    def __init__(self, name, h, ramp, ink, label):
        self.name, self.h, self.ramp, self.ink, self.label = name, h, ramp, ink, label
        self.defs, self.css, self.body = {}, [], []
        random.seed(name)
    def add(self, s): self.body.append(s)
    def text(self, s, x, y, size, face=SERIF, fill=None, anchor="start", extra="", limit=1160):
        w = face.width(s, size); x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        assert not limit or x + w <= limit, f"{self.name}: '{s}' ends at {x + w:.0f}"
        k, pen, out = size / face.upm, 0, []
        for c in s:
            g = face.cmap[ord(c)]; key = f"{face.tag}{ord(c)}"
            if key not in self.defs:
                p = SVGPathPen(face.gs, ntos=lambda v: str(round(v))); face.gs[g].draw(p); self.defs[key] = p.getCommands()
            if self.defs[key]: out.append(f'<use href="#{key}" x="{pen}"/>')
            pen += face.gs[g].width
        self.add(f'<g fill="{fill or self.ink}" {extra}><g transform="translate({x:.1f} {y}) scale({k:.4f} {-k:.4f})">{"".join(out)}</g></g>')
    def petals(self, x, y, r, fill, core, cls="p"):
        """The header's blue flower, in this card's colours."""
        e = "".join(f'<ellipse cy="{-r*.5:.0f}" rx="{r*.21:.0f}" ry="{r*.5:.0f}" transform="rotate({a})"/>' for a in range(0, 360, 60))
        self.add(f'<g transform="translate({x} {y})"><g class="{cls}" fill="{fill}" filter="url(#b)">{e}<circle r="{r*.24:.0f}" fill="{core}" opacity=".6"/></g></g>')
    def save(self):
        d = "".join(f'<path id="{k}" d="{v}"/>' for k, v in self.defs.items() if v)
        css = ".p{animation:spin 60s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}" + "".join(self.css) + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {self.h}" role="img" aria-label="{self.label}"><style>{css}</style>'
               f'<defs><clipPath id="c"><rect width="1200" height="{self.h}" rx="20"/></clipPath><filter id="b" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="30"/></filter>{d}</defs>'
               f'<g clip-path="url(#c)"><rect width="1200" height="{self.h}" fill="{self.ramp[0]}"/>{"".join(self.body)}</g></svg>')
        open(os.path.join(HERE, self.name + ".svg"), "w", encoding="utf8", newline="\n").write(svg)
        print(f"{self.name:10} {len(svg)//1024} KB")

def words(c, title, lines, meta, size=146, y=152):
    c.text(title, 70, y, size, SCRIPT, "#f7f3ec", extra=INKY)
    for i, l in enumerate(lines): c.text(l, 74, y + 92 + i * 46, 36, limit=745)
    c.text(meta, 74, c.h - 44, 25, extra='opacity=".72"', limit=745)

# --- one drawing per project -------------------------------------------------
def gaminai(c):
    c.petals(910, 200, 260, c.ramp[1], c.ramp[3])
    c.css.append(".g{animation:spin 90s linear infinite}.k{animation:k 5s ease-in-out infinite alternate}@keyframes k{from{opacity:.15}to{opacity:1}}")
    dots = []
    for i in range(620):
        t = random.random() ** .7; arm = i % 2 * math.pi
        a = arm + t * 5.2 + random.gauss(0, .27); r = 18 + t * 262
        dots.append(f'<circle cx="{r*math.cos(a):.0f}" cy="{r*math.sin(a):.0f}" r="{random.uniform(1.6,5.6)*(1.15-t*.5):.1f}" fill="{random.choice([c.ramp[3], c.ink, c.ramp[2]])}" opacity="{random.uniform(.45,1):.2f}"/>')
    c.add(f'<g transform="translate(910 200) rotate(-18) scale(1 .52)"><g class="g">{"".join(dots)}</g></g>')
    for i, (x, y) in enumerate([(800, 96), (1062, 112), (1108, 236), (985, 318), (770, 304), (880, 172)]):
        c.text(f"[{i+1}]", x, y, 30, anchor="middle", extra=f'class="k" style="animation-delay:-{i*1.3:.1f}s"')

def swar(c):
    c.petals(930, 200, 250, c.ramp[1], c.ramp[2])
    c.css.append(".v{transform-box:fill-box;transform-origin:center;animation:v 1.6s ease-in-out infinite alternate}@keyframes v{from{transform:scaleY(.22)}to{transform:scaleY(1)}}")
    for i in range(44):
        u = i / 43; env = math.sin(math.pi * u) ** 1.3
        h = 16 + 250 * env * (.45 + .55 * abs(math.sin(i * 1.7) * math.cos(i * .6)))
        c.add(f'<rect class="v" x="{772+u*340:.0f}" y="{200-h/2:.0f}" width="4.5" height="{h:.0f}" rx="2.2" fill="{c.ink if i%3 else c.ramp[3]}" style="animation-duration:{random.uniform(.8,1.9):.2f}s;animation-delay:-{random.uniform(0,3):.2f}s"/>')

def proscape(c):
    c.petals(940, 200, 240, c.ramp[1], c.ramp[2])
    c.css.append(".d{animation:d 60s linear infinite}@keyframes d{0%{opacity:1}100%{opacity:.16}}.h{animation:spin 60s linear infinite}")
    for i in range(60):
        long = i % 5 == 0
        c.add(f'<g transform="translate(940 200) rotate({i*6})"><rect class="d" x="{-3 if long else -1.6}" y="-158" width="{6 if long else 3.2}" height="{34 if long else 20}" rx="1.6" fill="{c.ramp[3] if long else c.ink}" style="animation-delay:{i-60}s"/></g>')
    c.add(f'<g transform="translate(940 200)"><g class="h"><circle cy="-112" r="7" fill="{c.ramp[2]}"/><path d="M0 0V-98" stroke="{c.ramp[3]}" stroke-width="3" stroke-linecap="round"/></g><circle r="6" fill="{c.ramp[3]}"/></g>')

def runaway(c):
    c.add(f'<g filter="url(#b)"><ellipse cx="1010" cy="380" rx="330" ry="84" fill="{c.ramp[2]}"/><ellipse cx="1090" cy="372" rx="130" ry="70" fill="{c.ramp[3]}"/><ellipse cx="880" cy="60" rx="330" ry="80" fill="{c.ramp[1]}" opacity=".55"/></g>')
    c.css.append(".r{animation:r .9s linear infinite}@keyframes r{from{transform:translate(40px,-440px)}to{transform:translate(0,0)}}"
                 ".l{animation:l 5s linear infinite}@keyframes l{to{transform:translateX(-480px)}}"
                 ".a{animation:a .62s ease-in-out infinite alternate}@keyframes a{from{transform:rotate(-46deg)}to{transform:rotate(44deg)}}"
                 ".s{animation:s .62s ease-in-out infinite alternate}@keyframes s{from{transform:rotate(78deg)}to{transform:rotate(12deg)}}"
                 ".e{animation:a .62s ease-in-out infinite alternate}.o{animation:o .31s ease-in-out infinite alternate}@keyframes o{to{transform:translateY(-9px)}}")
    drops = "".join(f'<path d="M{x:.0f} {y:.0f}l-3 {n:.0f}" opacity="{o:.2f}"/>' for x, y, n, o in ((random.uniform(740, 1200), random.uniform(0, 440), random.uniform(16, 34), random.uniform(.15, .6)) for _ in range(70)))
    c.add(f'<g stroke="{c.ink}" stroke-width="1.8" stroke-linecap="round"><g class="r">{drops}<g transform="translate(-40 440)">{drops}</g></g></g>')
    blades = "".join(f'<path d="M{x} 402q{random.randint(-3,3)} -{n//2} {random.randint(-12,8)} -{n}"/>' for x in range(0, 480, 8) for n in [random.randint(16, 48)])
    c.add(f'<g fill="none" stroke="#050609" stroke-width="3.4"><g class="l">' + "".join(f'<g transform="translate({730+k*480} 0)">{blades}</g>' for k in range(3)) + "</g></g>")
    leg = lambda d: f'<g class="a" style="animation-delay:{d}s"><path d="M0 0V44"/><g transform="translate(0 44)"><g class="s" style="animation-delay:{d}s"><path d="M0 0V42"/></g></g></g>'
    arm = lambda d: f'<g class="e" style="animation-delay:{d}s"><path d="M0 0L-4 32L22 48"/></g>'
    c.add(f'<g transform="translate(925 262)"><g class="o" fill="none" stroke="#fff8ea" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">{leg(0)}{leg(-.62)}<path d="M0 0L14 -66"/><circle cx="21" cy="-92" r="19" fill="#fff8ea" stroke="none"/><g transform="translate(13 -58)">{arm(-.62)}{arm(0)}</g></g></g>')

def movies(c):
    c.petals(950, 160, 240, c.ramp[1], c.ramp[2])
    c.css.append(".f{animation:f 40s linear infinite}@keyframes f{to{transform:translateX(-1320px)}}")
    genres = ["Drama", "Sci-fi", "Noir", "Comedy", "Thriller", "Romance"]
    c.add('<g transform="rotate(-11 940 160)"><g class="f">')
    for k in range(2):
        for i, g in enumerate(genres):
            x = 730 + (k * 6 + i) * 220
            c.add(f'<rect x="{x}" y="72" width="221" height="176" fill="#120907"/><rect x="{x+10}" y="102" width="200" height="116" rx="6" fill="{[c.ramp[2], c.ramp[1], c.ramp[3]][i%3]}"/>')
            c.add("".join(f'<rect x="{x+10+j*36.6:.0f}" y="{y}" width="17" height="13" rx="3" fill="{c.ink}" opacity=".8"/>' for j in range(6) for y in (81, 226)))
            c.text(g, x + 110, 172, 40, anchor="middle", fill=c.ink if i % 3 == 1 else "#1a0d09", limit=0)
    c.add("</g></g>")
    # the strip slides behind the words, so fade it out before it reaches them
    c.add(f'<defs><linearGradient id="fade"><stop offset=".6" stop-color="{c.ramp[0]}"/><stop offset=".76" stop-color="{c.ramp[0]}" stop-opacity="0"/></linearGradient></defs><rect width="1200" height="{c.h}" fill="url(#fade)"/>')

def branch(c):
    """A branch leaves the main line, does its work, and is merged back."""
    c.petals(960, c.h / 2, 210, c.ramp[1], c.ramp[2])
    path = "M770 190C850 190 830 80 910 80H990C1070 80 1050 190 1130 190"
    c.css.append(f".m{{offset-path:path('{path}');animation:m 5s ease-in-out infinite}}@keyframes m{{0%{{offset-distance:0%;opacity:0}}10%{{opacity:1}}75%,92%{{offset-distance:100%;opacity:1}}100%{{offset-distance:100%;opacity:0}}}}"
                 ".q{transform-box:fill-box;transform-origin:center;animation:q 5s ease-out infinite}@keyframes q{0%,72%{transform:scale(1);opacity:0}76%{opacity:.9}100%{transform:scale(4.5);opacity:0}}")
    c.add(f'<g fill="none" stroke-width="5" stroke-linecap="round"><path d="M730 190H1230" stroke="{c.ink}" opacity=".45"/><path d="{path}" stroke="{c.ramp[3]}"/></g>')
    c.add("".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}"/>' for x, y, r, f in [(770, 190, 10, c.ink), (925, 80, 9, c.ramp[3]), (975, 80, 9, c.ramp[3]), (1130, 190, 14, "#f7f3ec")]))
    c.text("merged", 1130, 238, 27, anchor="middle", limit=1185)
    c.add(f'<circle class="q" cx="1130" cy="190" r="14" fill="none" stroke="#f7f3ec" stroke-width="2" opacity="0"/><circle class="m" r="8" fill="#f7f3ec"/>')

def experience(jobs):
    c = Card("experience", 760, ["#0d1528", "#28508f", "#6ea6e6", "#d3ebfb"], "#d6edff", "So far: " + ". ".join(f"{j[0]}, {j[1]}, {j[2]}" for j in jobs))
    c.css.append(".b{animation:b 7s ease-in-out infinite alternate}@keyframes b{from{transform:scale(.86) rotate(-8deg)}to{transform:scale(1.08) rotate(14deg)}}"
                 ".w{animation:w 9s linear infinite}@keyframes w{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}")
    stem = "M170 790C120 690 215 620 178 545C140 470 215 420 172 300C160 262 172 240 172 235"
    c.petals(172, 252, 150, c.ramp[1], c.ramp[2]); c.petals(178, 545, 150, c.ramp[1], c.ramp[2])
    c.add(f'<g fill="none" stroke-linecap="round"><path d="{stem}" stroke="{c.ramp[2]}" stroke-width="4" opacity=".55"/><path class="w" d="{stem}" pathLength="1" stroke-dasharray=".06 .94" stroke="#f7f3ec" stroke-width="5"/></g>')
    for x, y in [(172, 252), (178, 545)]:
        e = "".join(f'<ellipse cy="-28" rx="11" ry="27" transform="rotate({a})"/>' for a in range(0, 360, 60))
        c.add(f'<g transform="translate({x} {y})"><g class="b"><g fill="{c.ramp[3]}" opacity=".92">{e}</g><circle r="10" fill="{c.ramp[1]}"/></g></g>')
    c.text("So far", 330, 140, 140, SCRIPT, "#f7f3ec", extra=INKY)
    for y, (when, role, where, lines) in zip([238, 531], jobs):
        c.text(role, 334, y, 42, fill="#f7f3ec"); c.text(where, 334, y + 44, 29, fill=c.ramp[2]); c.text(when, 1140, y, 27, anchor="end", extra='opacity=".75"')
        for i, l in enumerate(lines): c.text(l, 334, y + 98 + i * 40, 29)
    c.save()

# --- the words ---------------------------------------------------------------
def card(name, h, ramp, ink, draw, title, lines, meta, **k):
    c = Card(name, h, ramp, ink, f"{title}. {' '.join(lines)} {meta}"); draw(c); words(c, title, lines, meta, **k); c.save()

card("gaminai", 400, ["#0b100c", "#3c4736", "#9ba074", "#e6c785"], "#f3f0a0", gaminai, "Gaminai",
     ["Ask it anything. It answers", "with its sources showing."], "React, Express, pgvector, Vercel AI SDK, MCP")
card("swar", 400, ["#0a0d33", "#123fc4", "#1a9fe6", "#5fe3f2"], "#f2fdff", swar, "Swar",
     ["Hold a key, speak, and the words", "land in whatever app you're in."], "Rust, egui, ONNX. Runs on your own PC.")
card("proscape", 400, ["#0b0611", "#4a1846", "#c05f73", "#f6cdb0"], "#ffeadf", proscape, "ProScape",
     ["A focus workspace that keeps working", "when the internet doesn't."], "React 19, IndexedDB, Express 5, OAuth")
card("runaway", 400, ["#050609", "#454b9c", "#a4507f", "#f0742c"], "#fff1d6", runaway, "RunAway",
     ["A sketchbook where a stickman", "runs through the rain."], "Canvas 2D, Web Audio, zero dependencies")
card("movies", 320, ["#060304", "#55241a", "#c98c6c", "#c5d1cc"], "#f4dcc8", movies, "Movie Recommender",
     ["Something to watch tonight."], "React, Python, TMDB API", size=84, y=112)
card("semantica", 270, ["#04030a", "#1a10a8", "#7d7ac4", "#c8bbbe"], "#f6f0ee", branch, "semantica",
     ["Security tests now skip, not fail,", "when FastAPI isn't installed."], "", size=96, y=96)
card("kanadojo", 270, ["#07060d", "#3d3f97", "#b2608c", "#ffb05c"], "#fff3df", branch, "kana-dojo",
     ["A new community theme for a", "place to learn Japanese."], "", size=96, y=96)
experience([
    ("Jul to Oct 2025", "Full-stack and React developer", "Innate AI, Helsinki, remote",
     ["Built the interface of an LLM research platform for VC", "advisors: agent thinking, live sources, editable reports.", "Plus its WebSocket layer, RAG parsing and eval harness."]),
    ("Nov 2024 to Apr 2025", "Junior full-stack developer", "Krishlabs, Bangalore",
     ["Built an Instagram-style social app end to end: reels,", "stories, a ranked feed, live chat and push notifications,", "with Expo, Node.js and MongoDB."]),
])
