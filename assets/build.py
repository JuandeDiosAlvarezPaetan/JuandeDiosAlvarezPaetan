"""Genera los SVG del perfil (claro y oscuro). Edita los datos y ejecuta:

    pip install fonttools
    python assets/build.py

El texto se convierte en trazos para que se vea igual en cualquier equipo.
Usa Bahnschrift, incluida en Windows 10/11.
"""
import json
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

OUT = Path(__file__).parent
FONT = "C:/Windows/Fonts/bahnschrift.ttf"

# ---------- Datos editables ----------
NAME = ["Juan de Dios", "Alvarez Paetan"]
ROLE = ["Desarrollador Frontend Junior", "Interés en seguridad web. Perú o remoto"]
PROJECTS = {
    "mimarket": ("MiMarket", ["Inventario y punto de venta", "para minimarkets"], "Flask / PostgreSQL / 41 pruebas"),
    "bicisegura": ("BiciSegura Lima", ["Mapa de ciclovías, riesgos", "y estacionamientos"], "JavaScript / Leaflet / CI/CD"),
    "pntd": ("Talento Digital", ["Cursos y certificados", "verificables por hash"], "C++17 / SHA-256 / Merkle"),
}
STACK = [
    ("Lenguajes", ["Python", "JavaScript", "C++", "HTML5", "CSS"]),
    ("Web y datos", ["Flask", "PostgreSQL", "Supabase", "Bootstrap", "Leaflet"]),
    ("Calidad", ["Pytest", "Jest", "ESLint", "GitHub Actions", "Vercel"]),
]
EAN = "775000000001"  # producto de prueba de MiMarket; 775 es el prefijo GS1 de Perú

THEMES = {
    # panel = fondo del glifo, hi = trazo destacado, lo = trazo secundario
    "dark": dict(card="#161B22", line="#30363D", text="#F0F3F6", muted="#A9B4C0", panel="#0B0E12", banner="#161B22", edge="#30363D", hi="#FFC20E", lo="#5B6673"),
    "light": dict(card="#FFFFFF", line="#D0D7DE", text="#15181C", muted="#4D5763", panel="#FFC20E", banner="#FFC20E", edge="#FFC20E", hi="#15181C", lo="#A87F00"),
}

# ---------- Texto a trazos ----------
_fonts = {}


def font(weight):
    if weight not in _fonts:
        f = instantiateVariableFont(TTFont(FONT), {"wght": weight, "wdth": 100})
        _fonts[weight] = (f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm)
    return _fonts[weight]


def text(x, y, size, value, fill, weight=400):
    glyphs, cmap, upm = font(weight)
    scale, pen = size / upm, SVGPathPen(glyphs, ntos=lambda n: f"{n:.1f}".rstrip("0").rstrip("."))
    for char in value:
        glyph = glyphs[cmap[ord(char)]]
        glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        x += glyph.width * scale
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


# ---------- Glifos (300 x 300) ----------
def glyph_bicisegura(t):
    streets = "M20 80H280M20 150H280M20 220H280M80 20V280M150 20V280M220 20V280"
    return (f'<g transform="rotate(-12 150 150)" fill="none" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{streets}" stroke="{t["lo"]}" stroke-width="6"/>'
            f'<path d="M80 220V150H150V80H220" stroke="{t["hi"]}" stroke-width="16"/>'
            f'<circle cx="80" cy="220" r="13" fill="{t["hi"]}" stroke="{t["hi"]}" stroke-width="8"/>'
            f'<circle cx="220" cy="80" r="21" fill="{t["panel"]}" stroke="{t["hi"]}" stroke-width="14"/></g>')


def ean13(code):
    code += str(-sum(int(d) * (3 if i % 2 else 1) for i, d in enumerate(code)) % 10)
    left = ["0001101", "0011001", "0010011", "0111101", "0100011", "0110001", "0101111", "0111011", "0110111", "0001011"]
    right = ["".join("10"[int(b)] for b in c) for c in left]
    parity = ["LLLLLL", "LLGLGG", "LLGGLG", "LLGGGL", "LGLLGG", "LGGLLG", "LGGGLL", "LGLGLG", "LGLGGL", "LGGLGL"][int(code[0])]
    first = "".join(left[int(d)] if p == "L" else right[int(d)][::-1] for d, p in zip(code[1:7], parity))
    return "101" + first + "01010" + "".join(right[int(d)] for d in code[7:]) + "101"


def glyph_mimarket(t):
    bits, w = ean13(EAN), 2.2
    x0 = (300 - len(bits) * w) / 2
    bars = "".join(f"M{x0 + i * w:.1f} 70h{w}v160h-{w}z" for i, b in enumerate(bits) if b == "1")
    return (f'<path fill="{t["lo"]}" d="{bars}"/>'
            f'<rect x="28" y="143" width="244" height="14" rx="7" fill="{t["hi"]}"/>')


def glyph_pntd(t):
    levels = [[(150, 62)], [(95, 150), (205, 150)], [(60, 238), (120, 238), (180, 238), (240, 238)]]
    path = {(0, 0), (1, 1), (2, 2)}  # de la hoja verificada a la raíz
    edges, nodes = [], []
    for lv, row in enumerate(levels):
        for i, (x, y) in enumerate(row):
            on = (lv, i) in path
            if lv:
                px, py = levels[lv - 1][i // 2]
                edges.append((on, f'<path d="M{x} {y}V{(y + py) // 2}H{px}V{py}" fill="none" stroke="{t["hi" if on else "lo"]}" stroke-width="{12 if on else 6}" stroke-linejoin="round"/>'))
            nodes.append(f'<rect x="{x - 19}" y="{y - 19}" width="38" height="38" rx="5" fill="{t["hi" if on else "panel"]}" stroke="{t["hi" if on else "lo"]}" stroke-width="6"/>')
    return "".join(e for _, e in sorted(edges)) + "".join(nodes)


GLYPHS = {"mimarket": glyph_mimarket, "bicisegura": glyph_bicisegura, "pntd": glyph_pntd}


# ---------- Piezas ----------
def svg(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f"<title>{escape(title)}</title>{body}</svg>\n")


def banner(t):
    body = f'<rect x="1" y="1" width="1198" height="398" rx="16" fill="{t["banner"]}" stroke="{t["edge"]}" stroke-width="2"/>'
    body += text(56, 128, 78, NAME[0], t["hi"], 700) + text(56, 212, 78, NAME[1], t["hi"], 700)
    ink = t["text"]
    body += text(58, 296, 28, ROLE[0], ink, 400) + text(58, 336, 28, ROLE[1], ink, 400)
    for i, key in enumerate(("bicisegura", "mimarket", "pntd")):
        body += f'<g transform="translate({655 + i * 172} 110) scale(.6)">{GLYPHS[key]({**t, "panel": t["banner"]})}</g>'
    return svg(1200, 400, " ".join(NAME) + ". " + ". ".join(ROLE), body)


def card(key, t):
    title, desc, facts = PROJECTS[key]
    body = (f'<rect x="1" y="1" width="1198" height="298" rx="16" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="2"/>'
            f'<path d="M17 0H300V300H17A16 16 0 0 1 1 284V16A16 16 0 0 1 17 0Z" fill="{t["panel"]}"/>' + GLYPHS[key](t))
    body += text(346, 94, 74, title, t["text"], 700)
    for i, line in enumerate(desc):
        body += text(350, 154 + i * 50, 43, line, t["text"], 400)
    body += text(350, 264, 34, facts, t["muted"], 400)
    return svg(1200, 300, f"{title}: {' '.join(desc)}. {facts}", body)


def stack(t):
    icons = json.loads((OUT / "icons.json").read_text(encoding="utf-8"))
    body = f'<rect x="1" y="1" width="1198" height="358" rx="16" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="2"/>'
    for r, (label, items) in enumerate(STACK):
        y = 64 + r * 116
        if r:
            body += f'<path d="M40 {y - 58}H1160" stroke="{t["line"]}" stroke-width="2"/>'
        body += text(40, y + 9, 27, label, t["muted"], 600)
        for c, name in enumerate(items):
            x = (208, 388, 590, 770, 1010)[c]
            body += f'<path transform="translate({x} {y - 17}) scale(1.42)" fill="{t["text"]}" d="{icons[name]}"/>'
            body += text(x + 46, y + 8, 23, name, t["text"], 400)
    return svg(1200, 360, "Tecnologías: " + ", ".join(i for _, items in STACK for i in items), body)


if __name__ == "__main__":
    for mode, theme in THEMES.items():
        files = {"banner": banner(theme), "stack": stack(theme)}
        files.update({f"card-{k}": card(k, theme) for k in PROJECTS})
        for name, content in files.items():
            (OUT / f"{name}-{mode}.svg").write_text(content, encoding="utf-8", newline="\n")
    print("SVG generados en", OUT)
