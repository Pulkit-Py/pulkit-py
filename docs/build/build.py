"""Builds the README artwork: every SVG in docs/assets, in light and dark.

  pip install fonttools uharfbuzz
  python docs/build/build.py --cities path/to/worldcities.db --fonts path/to/fonts

--cities  the database that ships with geopointdb (GeoNames data, CC BY 4.0)
--fonts   folder with anek.ttf (Anek Latin) and mono.ttf (JetBrains Mono), both OFL variable fonts

Text is converted to outlines, so the files need no web fonts. Without animation
support, or with reduced motion on, each file shows its finished state.
"""
import argparse, base64, math, re, sqlite3
from collections import Counter, defaultdict
from pathlib import Path
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen

ap = argparse.ArgumentParser()
ap.add_argument("--cities", required=True)
ap.add_argument("--fonts", required=True)
args = ap.parse_args()
OUT = Path(__file__).resolve().parents[1] / "assets"

THEMES = {
    "dark": dict(bg="#17133D", panel="#211B54", ink="#F3F0FF", mute="#B3ACDF", line="#5A51A6",
                 dots="#8379D6", accent="#FF8145", onaccent="#17133D", medal="#3A4157"),
    "light": dict(bg="#ECEBFA", panel="#F1F0FC", ink="#1E1850", mute="#5C5594", line="#A9A3DC",
                  dots="#7A72C4", accent="#C54E1B", onaccent="#FFFFFF", medal="#3A4157"),
}
STYLES = {  # name: (font, weight, width)
    "display": ("anek", 700, 112), "head": ("anek", 600, 100), "body": ("anek", 450, 100),
    "mono": ("mono", 450, None),
}
faces = {n: hb.Face(hb.Blob.from_file_path(str(Path(args.fonts) / f"{n}.ttf"))) for n in ("anek", "mono")}
fonts = {}
for name, (face, wght, wdth) in STYLES.items():
    f = hb.Font(faces[face])
    f.set_variations({"wght": wght, **({"wdth": wdth} if wdth else {})})
    fonts[name] = f


class Art:
    def __init__(self, w, h, theme, title, desc, css=""):
        self.w, self.h, self.c = w, h, THEMES[theme]
        self.title, self.desc, self.css = title, desc, css
        self.body, self.glyphs = [], {}

    def add(self, *s):
        self.body += s

    def shape(self, s, style):
        buf = hb.Buffer(); buf.add_str(s); buf.guess_segment_properties()
        hb.shape(fonts[style], buf, {"liga": False, "calt": False} if style == "mono" else {})
        return buf.glyph_infos, buf.glyph_positions

    def width(self, s, size, style):
        return sum(p.x_advance for p in self.shape(s, style)[1]) * size / faces[STYLES[style][0]].upem

    def text(self, x, y, s, size, style="body", fill="ink", anchor="start", cls="", type_at=None, step=.05):
        """Draw s as outlines. With type_at, characters appear one by one from that second."""
        infos, pos = self.shape(s, style)
        k = size / faces[STYLES[style][0]].upem
        if anchor != "start":
            x -= self.width(s, size, style) * (.5 if anchor == "middle" else 1)
        out, cx = [], 0
        for i, (g, p) in enumerate(zip(infos, pos)):
            key = f"{style[0]}{g.codepoint}"
            if key not in self.glyphs:
                pen = SVGPathPen(None, ntos=lambda v: str(round(v)))
                fonts[style].draw_glyph_with_pen(g.codepoint, pen)
                self.glyphs[key] = pen.getCommands()
            if self.glyphs[key]:
                t = f' class="ch" style="animation-delay:{type_at + i * step:.2f}s"' if type_at is not None else ""
                out.append(f'<use href="#{key}" x="{cx + p.x_offset}"{t}/>')
            cx += p.x_advance
        c = f' class="{cls}"' if cls else ""
        # The outer group carries animation so CSS transforms never replace the placement.
        self.add(f'<g{c}><g fill="{self.c[fill]}" transform="translate({x:.1f} {y}) scale({k:.5f} {-k:.5f})">{"".join(out)}</g></g>')

    def save(self, path):
        defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in self.glyphs.items() if d)
        css = self.css + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        p = OUT / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img" '
            f'aria-labelledby="t d"><title id="t">{self.title}</title><desc id="d">{self.desc}</desc>'
            f"<style>{css}</style><defs>{defs}</defs>{''.join(self.body)}</svg>", encoding="utf-8")


FLOW = """
.flow{opacity:0;animation:flow 6s linear infinite}
@keyframes flow{0%{stroke-dashoffset:104;opacity:1}96%{opacity:1}100%{stroke-dashoffset:0;opacity:0}}
"""


def flow(d, color, delay=0, dur=6, w=5):
    """A short pulse that travels along path d."""
    return (f'<path d="{d}" pathLength="100" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" '
            f'stroke-dasharray="4 100" class="flow" style="animation-delay:{delay}s;animation-duration:{dur}s"/>')


# ---------------------------------------------------------------- hero
rows = sqlite3.connect(f"file:{args.cities}?mode=ro", uri=True).execute("select lat, lon from cities").fetchall()
W, H, SX, LON0, LAT0 = 1280, 680, 3.95, -140, 72
HOME = (29.86632, 77.89118)  # Roorkee, from the same dataset


def project(lat, lon):
    return (lon - LON0) * SX, 24 + (LAT0 - lat) * SX * 1.06


G = 7.4
cells = Counter()
for lat, lon in rows:
    if -37 < lat < 72:
        x, y = project(lat, lon)
        j = round(y / (G * .87))
        i = round(x / G - (j % 2) / 2)
        cells[(i, j)] += 1
hx, hy = project(*HOME)


def hero(theme):
    a = Art(W, H, theme, "Pulkit Saini",
            f"A world map made of dots, drawn from the {len(rows):,} places in geopointdb, spreading out from Roorkee, India.",
            """
.b{animation:in .9s ease-out both}@keyframes in{from{opacity:0}}
.ring{opacity:0;animation:ring 3.2s cubic-bezier(.2,.6,.4,1) .3s both}@keyframes ring{0%{transform:scale(0);opacity:.9}100%{transform:scale(1);opacity:0}}
.t1,.t2,.t3{animation:in .8s ease-out both}.t1{animation-delay:.2s}.t2{animation-delay:1s}.t3{animation-delay:2.4s}
""")
    c = a.c
    a.add(f'<clipPath id="k"><rect width="{W}" height="{H}" rx="18"/></clipPath><g clip-path="url(#k)"><rect width="{W}" height="{H}" fill="{c["bg"]}"/>')
    bands = defaultdict(list)
    for (i, j), n in cells.items():
        x, y = (i + (j % 2) / 2) * G, j * G * .87
        if not 4 < x < W - 4 or (y > 428 and x < 960):  # keep the name clear of dots
            continue
        tier = 0 if n < 4 else 1 if n < 25 else 2
        bands[(int(math.hypot(x - hx, y - hy) // 60), tier)].append(f"M{x:.1f} {y:.1f}h0")
    for (b, tier), pts in sorted(bands.items()):
        a.add(f'<path class="b" style="animation-delay:{.3 + b * .13:.2f}s" d="{"".join(pts)}" stroke="{c["dots"]}" '
              f'stroke-width="{(2.4, 3.9, 5.6)[tier]}" stroke-opacity="{(.5, .8, 1)[tier]}" stroke-linecap="round"/>')
    a.add(f'<g transform="translate({hx:.1f} {hy:.1f})"><circle class="ring" r="900" fill="none" stroke="{c["accent"]}" stroke-width="3"/></g>')
    ly = 392
    a.add(f'<g class="t3"><path d="M{hx:.1f} {hy:.1f}V{ly - 26}" stroke="{c["accent"]}" stroke-width="2.5"/></g>'
          f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="8.5" fill="{c["accent"]}" stroke="{c["bg"]}" stroke-width="3"/>')
    a.text(hx, ly, "Roorkee, India", 27, "head", "accent" if theme == "dark" else "ink", "middle", "t3")
    a.text(48, 556, "Pulkit Saini", 158, "display", cls="t1")
    a.text(54, 628, "I build the software that businesses run on.", 40, "body", cls="t2")
    a.add("</g>")
    a.save(f"banners/hero-{theme}.svg")


# ---------------------------------------------------------------- products
LOGOS = Path(__file__).resolve().parent / "logos"  # official logo files, embedded unchanged


def logo(name, x, y, size):
    f = next(LOGOS.glob(f"{name}.*"))
    if f.suffix == ".svg":
        s = f.read_text(encoding="utf-8")
        box = re.search(r'viewBox="([^"]+)"', s).group(1)
        inner = s[s.index(">", s.index("<svg")) + 1:s.rindex("</svg>")]
        return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="{box}">{inner}</svg>'
    data = base64.b64encode(f.read_bytes()).decode()
    return f'<image x="{x}" y="{y}" width="{size}" height="{size}" href="data:image/png;base64,{data}"/>'


def products(theme):
    a = Art(1280, 390, theme, "Four products", "The logos of Py Connects, Q-Message, Q-Reward and Py School on one line.",
            FLOW + """
.lift{animation:lift 9s ease-in-out infinite}@keyframes lift{0%,9%,100%{transform:none}4%{transform:translateY(-14px)}}
""")
    c = a.c
    base, S, top = "M0 240H1280", 168, 38
    a.add(f'<path d="{base}" stroke="{c["line"]}" stroke-width="3" fill="none"/>', flow(base, c["accent"], 0, 9, 6))
    for x, file, n, d in ((160, "py-connects", "Py Connects", "Mail, chat, calendar, files"), (480, "q-message", "Q-Message", "One shared WhatsApp inbox"),
                          (800, "q-reward", "Q-Reward", "QR rewards for karigars"), (1120, "py-school", "Py School", "Records, fees, attendance")):
        lx, art = x - S / 2, logo(file, x - S / 2, top, S)
        if file == "q-reward":  # app icon: same corner radius the other icons have
            art = f'<clipPath id="q"><rect x="{lx}" y="{top}" width="{S}" height="{S}" rx="38"/></clipPath><g clip-path="url(#q)">{art}</g>'
        if file == "py-school":  # line logo made for dark backgrounds
            art = f'<rect x="{lx}" y="{top}" width="{S}" height="{S}" rx="38" fill="#211B54"/>' + logo(file, lx + 14, top + 14, S - 28)
        # each logo lifts as the pulse on the line passes beneath it
        a.add(f'<g class="lift" style="animation-delay:{x / 1280 * 9 * .96 - .36:.2f}s">{art}</g>')
        a.text(x, 304, n, 42, "head", anchor="middle")
        a.text(x, 346, d, 25, "body", "mute", "middle")
    a.save(f"animations/products-{theme}.svg")


# ---------------------------------------------------------------- agent loop
def agent(theme):
    a = Art(1280, 520, theme, "How a pyforgeai agent runs",
            "Input and memory become a prompt. The model answers, or calls a tool and is asked again with the result. The answer is saved to memory, and the engine repeats the cycle.",
            FLOW)
    c = a.c
    P = dict(i=(120, 250), p=(410, 250), m=(730, 250), f=(1120, 250), mem=(760, 74), t=(730, 428))
    paths = [("M190 250H318", 0), ("M502 250H638", .6), ("M822 250H1024", 2.6),
             ("M700 300V384", 1.4), ("M760 384V300", 2.0),
             ("M1120 206V94Q1120 74 1100 74H892", 3.4), ("M628 74H430Q410 74 410 94V206", 4.0)]
    a.add(f'<defs><marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="{c["mute"]}"/></marker></defs>')
    for d, _ in paths:
        a.add(f'<path d="{d}" fill="none" stroke="{c["line"]}" stroke-width="4" marker-end="url(#ar)"/>')
    a.css += ".hop{opacity:0;animation:hop 6s linear infinite}@keyframes hop{0%{stroke-dashoffset:228;opacity:1}13%{stroke-dashoffset:114;opacity:1}14%,100%{stroke-dashoffset:114;opacity:0}}"
    for d, t in paths:
        a.add(f'<path d="{d}" pathLength="100" fill="none" stroke="{c["accent"]}" stroke-width="8" stroke-linecap="round" stroke-dasharray="14 200" class="hop" style="animation-delay:{t}s"/>')

    def node(k, label, w, sub=None, fill="panel", ink="ink", rx=14):
        x, y = P[k]
        a.add(f'<rect x="{x - w / 2}" y="{y - 44}" width="{w}" height="88" rx="{rx}" fill="{c[fill]}" stroke="{c["accent"] if fill == "accent" else c["line"]}" stroke-width="3"/>')
        a.text(x, y + (1 if sub else 11), label, 33, "head", ink, "middle")
        if sub:
            a.text(x, y + 29, sub, 22, "body", ink if fill == "accent" else "mute", "middle")
    node("i", "Your input", 176, rx=44)
    node("p", "Prompt", 184, "role, goal, tools")
    node("m", "Model", 184, "any of six", "accent", "onaccent")
    node("f", "Answer", 192, rx=44)
    node("mem", "Memory", 264, "what happened so far")
    node("t", "Tool", 184, "Python, or yours")
    a.text(684, 350, "needs a tool", 23, "body", "mute", "end")
    a.text(778, 350, "result", 23, "body", "mute")
    a.text(1216, 424, "The engine repeats the cycle", 25, "body", "ink", "end")
    a.text(1216, 456, "until the answer settles.", 25, "body", "ink", "end")
    a.text(32, 424, "Failed steps are retried,", 25, "body", "ink")
    a.text(32, 456, "and every step is logged.", 25, "body", "ink")
    a.save(f"diagrams/agent-{theme}.svg")


# ---------------------------------------------------------------- converter
def converter(theme):
    a = Art(1280, 590, theme, "A Postman request converted to OpenAPI",
            "The request name becomes the summary, the path and method become an operation, and the example body becomes a typed schema.",
            FLOW)
    c = a.c
    left = ['{', '  "name": "Create order",', '  "request": {', '    "method": "POST",', '    "url": {"path": ["orders"]},',
            '    "body": {', '      "mode": "raw",', r'''      "raw": "{\"sku\":\"A12\",\"qty\":3}"''', '    }', '  }', '}']
    right = ['paths:', '  /orders:', '    post:', '      summary: Create order', '      requestBody:', '        content:',
             '          application/json:', '            schema:', '              type: object', '              properties:',
             '                sku:', '                  type: string', '                qty:', '                  type: integer']
    fs, lh, x1, x2, y1, y2 = 21, 33, 24, 790, 150, 98
    a.text(24, 40, "Postman collection", 33, "head")
    a.text(790, 40, "OpenAPI 3.0", 33, "head")
    links = [(1, 3), (3, 2), (4, 1), (7, 10), (7, 12)]
    hl, hr = {l for l, _ in links}, {r for _, r in links}
    for n, s in enumerate(left):
        a.text(x1, y1 + n * lh, s, fs, "mono", "ink" if n in hl else "mute")
    for n, s in enumerate(right):
        a.text(x2, y2 + n * lh, s, fs, "mono", "ink" if n in hr else "mute")
    cw = a.width("0", fs, "mono")
    for k, (l, r) in enumerate(links):
        sx, sy = x1 + len(left[l]) * cw + 14, y1 + l * lh - 7
        ex, ey = x2 + (len(right[r]) - len(right[r].lstrip())) * cw - 14, y2 + r * lh - 7
        d = f"M{sx:.0f} {sy}C{sx + 110:.0f} {sy} {ex - 130:.0f} {ey} {ex:.0f} {ey}"
        a.add(f'<path d="{d}" fill="none" stroke="{c["line"]}" stroke-width="3"/><circle cx="{sx:.0f}" cy="{sy}" r="5" fill="{c["accent"]}"/><circle cx="{ex:.0f}" cy="{ey}" r="5" fill="{c["accent"]}"/>',
              flow(d, c["accent"], k * .7, 4.5, 6))
    a.save(f"diagrams/postman2openapi-{theme}.svg")


# ---------------------------------------------------------------- terminal
def terminal(theme):
    a = Art(1280, 490, theme, "geopointdb in a Python session",
            "Looking up Tokyo returns (35.6895, 139.69171). Searching for Roorkee returns its country, latitude and longitude.",
            ".ch,.out{animation:show 18s linear infinite both}@keyframes show{0%{opacity:0}.1%,88%{opacity:1}88.1%,100%{opacity:0}}")
    c = a.c
    a.add(f'<rect x="1.5" y="1.5" width="1277" height="487" rx="16" fill="{c["panel"]}" stroke="{c["line"]}" stroke-width="3"/>')
    fs, x, y, t = 25, 40, 66, .6
    cw = a.width("0", fs, "mono")
    for kind, s in (("$", "pip install geopointdb"), ("$", "python"), (">>>", "from geopointdb import LatLonFinder"), (">>>", "cities = LatLonFinder()"),
                    (">>>", 'cities.get_coordinates("Tokyo")'), ("", "(35.6895, 139.69171)"),
                    (">>>", 'cities.find_city("Roorkee")'), ("", "[{'city': 'Roorkee', 'country': 'India', 'lat': 29.86632, 'lon': 77.89118}]")):
        if kind:
            a.text(x, y, kind, fs, "mono", "accent")
            a.text(x + (len(kind) + 1) * cw, y, s, fs, "mono", type_at=t, step=.045)
            t += len(s) * .045 + .5
        else:
            i = len(a.body)
            a.text(x, y, s, fs, "mono", "accent" if theme == "dark" else "ink", cls="out")
            a.body[i] = a.body[i].replace('class="out"', f'class="out" style="animation-delay:{t:.2f}s"')
            t += .9
        y += 54
    a.save(f"animations/geopointdb-{theme}.svg")


# ---------------------------------------------------------------- journey
def journey(theme):
    a = Art(1280, 430, theme, "2017 to 2026",
            "2017 first paid program, 2020 first marketing client, 2023 work starts on Py School, 2024 Py Digital Solution registered, 2026 own products launch.",
            FLOW)
    c = a.c
    pts = [(110, 330, "2017", "First paid program,", "a chatbot"), (400, 290, "2020", "First client in", "digital marketing"),
           (670, 232, "2023", "Work starts on", "Py School"), (900, 172, "2024", "Py Digital Solution", "is registered"),
           (1160, 82, "2026", "Our own products", "launch")]
    d = "M20 338C60 336 80 334 110 330S330 304 400 290S600 252 670 232S840 192 900 172S1100 108 1160 82S1230 48 1262 30"
    a.add(f'<path d="{d}" fill="none" stroke="{c["line"]}" stroke-width="5" stroke-linecap="round"/>', flow(d, c["accent"], 0, 8, 8))
    for x, y, yr, l1, l2 in pts:
        last = yr == "2026"
        a.add(f'<circle cx="{x}" cy="{y}" r="{13 if last else 10}" fill="{c["accent"]}"/>')
        if y > 250:  # early years sit above the line, later ones below it
            a.text(x, y - 98, yr, 46, "head", anchor="middle"); a.text(x, y - 62, l1, 25, "body", "mute", "middle"); a.text(x, y - 32, l2, 25, "body", "mute", "middle")
        else:
            a.text(x, y + 66, yr, 46, "head", anchor="middle"); a.text(x, y + 100, l1, 25, "body", "mute", "middle"); a.text(x, y + 130, l2, 25, "body", "mute", "middle")
    a.save(f"diagrams/journey-{theme}.svg")


# ---------------------------------------------------------------- recognition
def recognition(theme):
    a = Art(1280, 740, theme, "Certifications and awards",
            "Microsoft Certified Azure AI Fundamentals 2021, Microsoft MTA Security Fundamentals 2021, R training from IIT Bombay 2022, "
            "first runner-up at Startup Conclave and at Technomax 2022, and Smart India Hackathon 2023.",
            """
.swing{animation:swing 9s ease-in-out infinite}
@keyframes swing{0%,16%,100%{transform:rotate(0)}3%{transform:rotate(7deg)}7%{transform:rotate(-5deg)}11%{transform:rotate(2.5deg)}}
""")
    c, X, S = a.c, (225, 640, 1055), 196

    def item(col, top, art, name, l1, l2, order):
        x = X[col]  # each badge swings from its top edge, one after another
        a.add(f'<g class="swing" style="transform-origin:{x}px {top}px;animation-delay:{.8 + order * 1.1:.1f}s">{art}</g>')
        a.text(x, top + S + 56, name, 36, "head", anchor="middle")
        a.text(x, top + S + 92, l1, 25, "body", "mute", "middle")
        a.text(x, top + S + 122, l2, 25, "body", "mute", "middle")

    def tile(x, top, file, pad):
        return f'<rect x="{x - S / 2}" y="{top}" width="{S}" height="{S}" rx="38" fill="#FFFFFF" stroke="{c["line"]}" stroke-width="3"/>' + logo(file, x - S / 2 + pad, top + pad, S - 2 * pad)

    def medal(x, top):  # drawn here: silver, for second place
        i = len(a.body)
        a.text(x, top + 152, "2", 74, "display", "medal", "middle")
        two = a.body.pop(i)
        return (f'<path d="M{x - 52} {top}H{x - 8}L{x + 22} {top + 74}L{x - 14} {top + 84}Z" fill="{c["accent"]}"/>'
                f'<path d="M{x + 52} {top}H{x + 8}L{x - 22} {top + 74}L{x + 14} {top + 84}Z" fill="{c["line"]}"/>'
                f'<circle cx="{x}" cy="{top + 128}" r="66" fill="#A9B0C2"/><circle cx="{x}" cy="{top + 128}" r="57" fill="#E3E7F0"/>'
                f'<circle cx="{x}" cy="{top + 128}" r="47" fill="none" stroke="#A9B0C2" stroke-width="3"/>{two}')
    t1, t2 = 16, 390
    b = lambda x, top, f: logo(f, x - S / 2, top, S)
    item(0, t1, b(X[0], t1, "microsoft-fundamentals"), "Azure AI Fundamentals", "Microsoft Certified", "December 2021", 0)
    item(1, t1, b(X[1], t1, "mta-security"), "Security Fundamentals", "Microsoft Technology Associate", "March 2021", 1)
    item(2, t1, tile(X[2], t1, "edupyramids", 14), "R Training", "Spoken Tutorial, IIT Bombay", "May 2022", 2)
    item(0, t2, medal(X[0], t2), "First runner-up", "Startup Conclave", "Uttarakhand", 3)
    item(1, t2, medal(X[1], t2), "First runner-up", "Technomax 2022", "RIT Roorkee", 4)
    item(2, t2, tile(X[2], t2, "smart-india-hackathon", 12), "Smart India Hackathon", "Presented 5 prototypes", "2023", 5)
    a.save(f"animations/recognition-{theme}.svg")


def button(theme):
    a = Art(340, 84, theme, "Book a call", "Button: book a call with Pulkit")
    a.add(f'<rect width="340" height="84" rx="42" fill="{a.c["accent"]}"/>')
    a.text(170, 54, "Book a call", 38, "head", "onaccent", "middle")
    a.save(f"icons/book-a-call-{theme}.svg")


for th in THEMES:
    for draw in (hero, products, agent, converter, terminal, journey, recognition, button):
        draw(th)
for f in sorted(OUT.rglob("*.svg")):
    print(f"{f.relative_to(OUT)}  {f.stat().st_size / 1024:.0f} KB")
