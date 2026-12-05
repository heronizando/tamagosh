#!/usr/bin/env python3
"""
Creature Forge — POC do gerador procedural (escada D1-D4).

Renderizador paramétrico com:
  D1: supersampling 4x + LANCZOS, contorno 1px, luz fake-3D, brilho nos olhos
  D2: elipses/béziers no lugar de caixas (corpo, cabeça, asas membranáceas, patas 2 seg.)
  D3: padrões como máscara (pintas, listras, barriga, máscara) recortadas pelo alpha
  D4: rosto expressivo (6 estilos de olho + boca por humor)

Uso:
  python forge.py --seed 12345 --out assets/pet.png          # um pet hero
  python forge.py --sheet 24 --out assets/sheet.png          # contact sheet
  python forge.py --seed 12345 --dump-genome                 # genoma em JSON (contrato p/ Unity)

Ordem de camadas (fixa, §2.2):
  cauda/asas (atrás) -> patas traseiras -> corpo -> padrão -> barriga
  -> patas dianteiras -> braços -> cabeça -> orelhas -> chifres -> rosto
"""

import argparse
import json
import random
from PIL import Image, ImageDraw

S = 4              # supersampling
W = H = 64 * S     # canvas de desenho (256)
G = 64             # chão lógico

# ---------------------------------------------------------------- paletas ---
# 10 paletas curadas, 6 tons cada: [base, sombra, luz, barriga, detalhe, olho]
PALETTES = {
    "musgo":    ["#6aa84f", "#3d7a2e", "#93cf6b", "#d9ecc4", "#4c3b2a", "#ffd94a"],
    "oceano":   ["#4a90c2", "#2b5f8a", "#7fbde8", "#d3ecfa", "#1d3b52", "#ffe066"],
    "brasa":    ["#e07b39", "#a34d1c", "#f4a95f", "#fbe3c0", "#5a2c12", "#7ad7f0"],
    "noite":    ["#5d5c9e", "#3a3970", "#8a89c9", "#d6d5f0", "#241f3f", "#f7e9a0"],
    "candy":    ["#e878a0", "#b34a72", "#f7a8c3", "#fde3ec", "#6e2c44", "#8ee6f7"],
    "areia":    ["#d9b56b", "#a8843e", "#ecd096", "#f7ecd0", "#6b4f24", "#5fc9c9"],
    "floresta": ["#3f8f6f", "#256249", "#6cbf9a", "#d2efe0", "#2c3d22", "#ffcf5c"],
    "violeta":  ["#9673c9", "#6a4b96", "#bda0e6", "#e9ddf7", "#3d2a59", "#a2f0d6"],
    "lava":     ["#c94f4f", "#8f2e2e", "#ea8a72", "#fbdcd0", "#4a1616", "#ffd24a"],
    "gelo":     ["#8fbcd4", "#5f8ba3", "#c3e3f2", "#eef8fd", "#2f4f63", "#ffb27a"],
}
PATTERNS = ["solido", "pintas", "listras", "barriga", "mascara", "gradiente", "meias"]
EYES = ["redondo", "fenda", "sonolento", "grande", "estrela", "heterocromia"]
EAR_TYPES = ["pontuda", "redonda", "longa", "barbatana", "antena", "nenhuma"]
HORN_TYPES = ["nenhum", "reto", "curvo", "cristal", "carneiro"]
WING_TYPES = ["nenhuma", "morcego", "pena", "inseto", "nadadeira"]
TAIL_TYPES = ["nenhuma", "tufo", "leque", "espinho", "nadadeira", "longa"]
BODY_PLANS = ["bipede", "quadrupede", "hexapode", "octopode", "ave", "aquatico"]
MOODS = ["feliz", "calmo", "curioso"]


def shade(hexcol, factor):
    """Clareia (factor>1) ou escurece (factor<1) uma cor hex."""
    c = hexcol.lstrip("#")
    r, g, b = (int(c[i:i+2], 16) for i in (0, 2, 4))
    f = lambda v: max(0, min(255, int(v * factor)))
    if factor > 1:  # clarear em direção ao branco
        f = lambda v: max(0, min(255, int(v + (255 - v) * (factor - 1))))
    return (f(r), f(g), f(b))


class Gen:
    def __init__(self, seed):
        self.seed = seed
        r = random.Random(seed)
        self.plan = r.choice(BODY_PLANS)
        self.palette_name = r.choice(list(PALETTES))
        p = PALETTES[self.palette_name]
        self.base, self.shadow, self.light, self.belly, self.dark, self.eye_col = p
        self.outline = shade(self.dark, 0.55)
        self.pattern = r.choice(PATTERNS)
        self.ears = r.choice(EAR_TYPES)
        self.horns = r.choice(HORN_TYPES)
        self.wings = r.choice(WING_TYPES)
        self.tail = r.choice(TAIL_TYPES)
        self.eyes = r.choice(EYES)
        self.mood = r.choice(MOODS)
        self.size = round(r.uniform(0.85, 1.15), 3)       # proporção contínua
        self.head_ratio = round(r.uniform(0.42, 0.60), 3)
        self.leg_ratio = round(r.uniform(0.85, 1.15), 3)
        self.spots_n = r.randint(4, 9)
        # sanitize: regras de compatibilidade (§2.3)
        if self.plan == "ave" and self.horns != "nenhum":
            self.horns = "nenhum"
        if self.plan == "octopode":
            self.tail = "nenhuma"
            self.ears = "nenhuma"
            self.wings = "nenhuma"
        if self.plan == "hexapode" and self.ears not in ("antena", "nenhuma"):
            self.ears = "antena"
        if self.plan in ("aquatico",):
            self.wings = "nenhuma" if self.wings == "nenhuma" else self.wings
            self.legs_style = "barbatana"
        if self.plan == "ave" and self.wings == "nenhuma":
            self.wings = "pena"
        if self.plan == "bipede" and self.wings == "inseto":
            self.wings = "nenhuma"

    def to_json(self):
        d = {k: getattr(self, k) for k in vars(self)}
        d["palette_hex"] = PALETTES[self.palette_name]
        return d


# ------------------------------------------------------------- primitivas ---
def ellipse(d, cx, cy, rx, ry, fill, outline=None, ow=1):
    box = [(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S]
    d.ellipse(box, fill=fill, outline=outline, width=int(ow * S))


def fake3d(d, cx, cy, rx, ry, base, shadow, light, outline):
    """Elipse com arco de sombra embaixo e luz em cima (regra 3 tons)."""
    ellipse(d, cx, cy, rx, ry, base, outline=outline, ow=1.2)
    # sombra: arco inferior
    d.pieslice([(cx - rx + 1.5) * S, (cy - ry + 1.5) * S,
                (cx + rx - 1.5) * S, (cy + ry - 1.5) * S],
               start=20, end=160, fill=shadow)
    # luz: arco superior pequeno
    d.pieslice([(cx - rx + 2) * S, (cy - ry + 2) * S,
                (cx + rx - 2) * S, (cy + ry - 2) * S],
               start=200, end=340, fill=light)
    ellipse(d, cx, cy, rx, ry, None, outline=outline, ow=1.2)


def limb(d, pts, w, col, outline):
    """Membro com 2 segmentos (D2): polilinha grossa + contorno."""
    sp = [(x * S, y * S) for x, y in pts]
    d.line(sp, fill=outline, width=int((w + 2.4) * S), joint="curve")
    d.line(sp, fill=col, width=int(w * S), joint="curve")


def foot(d, x, y, w, col, outline):
    ellipse(d, x, y, w, w * 0.62, col, outline=outline, ow=1)


# ------------------------------------------------------------------ peças ---
def draw_wing_back(d, g, side, sx, sy):
    """Asas atrás do corpo (ordem de camadas). side=-1 esq, +1 dir."""
    if g.wings == "morcego":
        tipx, tipy = sx + side * 20, sy - 16
        midx, midy = sx + side * 14, sy - 4
        poly = [(sx, sy + 4), (midx, sy - 14), (tipx, tipy),
                (sx + side * 16, sy + 6), (sx + side * 8, sy + 8)]
        d.polygon([(x * S, y * S) for x, y in poly], fill=g.shadow,
                  outline=g.outline, width=int(1.1 * S))
        for t in (0.25, 0.5, 0.75):  # nervuras
            d.line([(sx * S, (sy + 2) * S),
                    ((sx + (tipx - sx) * t) * S, (sy - 14 + 12 * t) * S)],
                   fill=g.outline, width=int(0.7 * S))
    elif g.wings == "pena":
        for i, (dx, dy, rx, ry) in enumerate([(10, -2, 9, 4), (14, 2, 8, 3.5), (16, 7, 7, 3)]):
            ellipse(d, sx + side * dx, sy + dy, rx, ry,
                    g.light if i % 2 else g.base, outline=g.outline, ow=1)
    elif g.wings == "inseto":
        ellipse(d, sx + side * 12, sy - 6, 10, 6, (*shade(g.light, 1.1), 160),
                outline=g.outline, ow=0.9)
        ellipse(d, sx + side * 10, sy + 4, 7, 4.5, (*shade(g.light, 1.1), 140),
                outline=g.outline, ow=0.9)
    elif g.wings == "nadadeira":
        poly = [(sx, sy - 6), (sx + side * 14, sy - 10), (sx + side * 18, sy),
                (sx + side * 12, sy + 8), (sx, sy + 6)]
        d.polygon([(x * S, y * S) for x, y in poly], fill=g.light,
                  outline=g.outline, width=int(1.1 * S))


def draw_tail(d, g, x, y, back):
    if g.tail == "tufo":
        limb(d, [(x, y), (x - back * 8, y - 2), (x - back * 11, y - 6)], 2.6, g.shadow, g.outline)
        ellipse(d, x - back * 12, y - 7, 4, 4, g.light, outline=g.outline, ow=1)
    elif g.tail == "leque":
        poly = [(x, y), (x - back * 10, y - 10), (x - back * 16, y - 6),
                (x - back * 14, y + 2), (x - back * 6, y + 4)]
        d.polygon([(px * S, py * S) for px, py in poly], fill=g.base,
                  outline=g.outline, width=int(1.1 * S))
    elif g.tail == "espinho":
        for i in range(3):
            tx = x - back * (4 + i * 4)
            poly = [(tx, y), (tx - back * 3, y - 5 + i), (tx + back * 1, y - 1)]
            d.polygon([(px * S, py * S) for px, py in poly], fill=g.dark, outline=g.outline,
                      width=int(0.9 * S))
    elif g.tail == "nadadeira":
        poly = [(x, y), (x - back * 14, y - 8), (x - back * 10, y), (x - back * 14, y + 8)]
        d.polygon([(px * S, py * S) for px, py in poly], fill=g.light,
                  outline=g.outline, width=int(1.1 * S))
    elif g.tail == "longa":
        limb(d, [(x, y), (x - back * 10, y + 1), (x - back * 16, y - 4),
                 (x - back * 19, y - 10)], 2.2, g.shadow, g.outline)


def draw_legs(d, g, hip_y, x0, x1, n, front, ground=G):
    """Patas com 2 segmentos; front=True desenha na frente do corpo."""
    col = g.base if front else g.shadow
    xs = [x0 + (x1 - x0) * (i / max(1, n - 1)) for i in range(n)]
    lh = 10 * g.leg_ratio
    for i, lx in enumerate(xs):
        knee = lx + (1.5 if i % 2 else -1.5)
        foot_y = ground
        limb(d, [(lx, hip_y), (knee, hip_y + lh * 0.55), (lx, foot_y - 2)], 2.6, col, g.outline)
        foot(d, lx, foot_y - 1.4, 2.6, g.light if front else g.base, g.outline)
        if g.pattern == "meias" and front:
            ellipse(d, lx, foot_y - 1.4, 2.6, 1.8, "#ffffff", outline=g.outline, ow=0.8)


def draw_arms(d, g, sh_y, side):
    limb(d, [(side * 1, 0), (side * 5, 4), (side * 6, 8)], 2.2, g.shadow, g.outline)


def draw_ears(d, g, hx, hy, hw, hh):
    if g.ears == "nenhuma":
        return
    for side in (-1, 1):
        ex, ey = hx + side * hw * 0.7, hy - hh * 0.8
        if g.ears == "pontuda":
            poly = [(ex - 3, ey + 2), (ex + side * 4, ey - 9), (ex + 3.5, ey + 1)]
            d.polygon([(x * S, y * S) for x, y in poly], fill=g.base,
                      outline=g.outline, width=int(1.1 * S))
            poly2 = [(ex - 1.4, ey), (ex + side * 3.4, ey - 6.5), (ex + 2, ey)]
            d.polygon([(x * S, y * S) for x, y in poly2], fill=g.eye_col)
        elif g.ears == "redonda":
            ellipse(d, ex, ey - 4, 4.5, 4.5, g.base, outline=g.outline, ow=1.1)
            ellipse(d, ex, ey - 4, 2.4, 2.4, shade(g.eye_col, 0.9))
        elif g.ears == "longa":
            limb(d, [(ex, ey), (ex + side * 1.5, ey - 9), (ex + side * 1, ey - 14)],
                 3.2, g.base, g.outline)
            ellipse(d, ex + side, ey - 15, 2.6, 3.4, g.base, outline=g.outline, ow=1)
        elif g.ears == "barbatana":
            poly = [(ex - 2, ey + 1), (ex + side * 6, ey - 6), (ex + side * 3, ey + 2)]
            d.polygon([(x * S, y * S) for x, y in poly], fill=g.light,
                      outline=g.outline, width=int(1 * S))
        elif g.ears == "antena":
            limb(d, [(hx + side * 3, hy - hh), (hx + side * 6, hy - hh - 7)],
                 1.2, g.dark, g.outline)
            ellipse(d, hx + side * 6.5, hy - hh - 8.5, 2, 2, g.eye_col,
                    outline=g.outline, ow=0.9)


def draw_horns(d, g, hx, hy, hw, hh):
    if g.horns == "nenhum":
        return
    for side in (-1, 1):
        bx, by = hx + side * hw * 0.45, hy - hh * 0.9
        if g.horns == "reto":
            limb(d, [(bx, by), (bx + side * 2, by - 7)], 2.2, g.dark, g.outline)
        elif g.horns == "curvo":
            limb(d, [(bx, by), (bx + side * 4, by - 5), (bx + side * 3, by - 9)],
                 2, g.dark, g.outline)
        elif g.horns == "cristal":
            poly = [(bx - 2, by), (bx, by - 8), (bx + 2, by)]
            d.polygon([(x * S, y * S) for x, y in poly], fill=g.eye_col,
                      outline=g.outline, width=int(0.9 * S))
        elif g.horns == "carneiro":
            ellipse(d, bx + side * 3, by - 2, 3.4, 3.4, g.dark, outline=g.outline, ow=1)
            ellipse(d, bx + side * 3, by - 2, 1.6, 1.6, g.shadow)


def draw_face(d, g, hx, hy, hw, hh):
    """D4: rosto expressivo. Olhos grandes, brilho especular, boca por humor."""
    eye_dx = hw * 0.42
    ey = hy - hh * 0.05
    big = g.eyes in ("grande", "heterocromia")
    rx, ry = (hw * 0.30, hh * 0.34) if big else (hw * 0.24, hh * 0.27)
    cols = [g.eye_col, g.eye_col]
    if g.eyes == "heterocromia":
        cols = [g.eye_col, shade(g.eye_col, 0.6)]
    for i, side in enumerate((-1, 1)):
        cx, cy = hx + side * eye_dx, ey
        ellipse(d, cx, cy, rx, ry, "#ffffff", outline=g.outline, ow=1.1)
        if g.eyes == "fenda":
            d.rounded_rectangle([cx * S - rx * 0.45 * S, (cy - ry * 0.85) * S,
                                 cx * S + rx * 0.45 * S, (cy + ry * 0.85) * S],
                                radius=rx * 0.4 * S, fill=g.dark)
        elif g.eyes == "estrela":
            r = rx * 0.8
            pts = []
            for k in range(10):
                ang = -3.1416 / 2 + k * 3.1416 / 5
                rr = r if k % 2 == 0 else r * 0.45
                pts.append((cx + rr * __import__("math").cos(ang),
                            cy + rr * __import__("math").sin(ang)))
            d.polygon([(x * S, y * S) for x, y in pts], fill=cols[i])
        else:
            ellipse(d, cx, cy, rx * 0.72, ry * 0.78, cols[i])
        if g.eyes == "sonolento":  # pálpebra
            d.rectangle([cx * S - rx * S, (cy - ry - 1) * S,
                         cx * S + rx * S, cy * S], fill=g.base)
            ellipse(d, cx, cy + ry * 0.15, rx * 0.5, ry * 0.4, cols[i])
        # brilho especular (sempre canto sup. esquerdo — regra de luz)
        ellipse(d, cx - rx * 0.3, cy - ry * 0.35, rx * 0.22, ry * 0.22, "#ffffff")
    # boca
    my = hy + hh * 0.55
    if g.mood == "feliz":
        d.arc([(hx - hw * 0.35) * S, (my - 4) * S, (hx + hw * 0.35) * S, (my + 4) * S],
              start=20, end=160, fill=g.outline, width=int(1.2 * S))
    elif g.mood == "curioso":
        ellipse(d, hx + 2, my, 2.2, 2.2, g.outline)
    else:
        d.line([(hx - hw * 0.22) * S, my * S, (hx + hw * 0.22) * S, my * S],
               fill=g.outline, width=int(1.2 * S))
    # nariz
    ellipse(d, hx, hy + hh * 0.32, 1.4, 1.1, g.outline)


def apply_pattern(d, body_mask_boxes, g, cx, cy, rx, ry):
    """D3: padrões recortados na região do corpo."""
    if g.pattern == "pintas":
        rr = random.Random(g.seed + 7)
        for _ in range(g.spots_n):
            px = cx + rr.uniform(-rx * 0.7, rx * 0.7)
            py = cy + rr.uniform(-ry * 0.7, ry * 0.7)
            ellipse(d, px, py, rr.uniform(1.4, 2.6), rr.uniform(1.4, 2.6), g.shadow)
    elif g.pattern == "listras":
        for i in range(4):
            lx = cx - rx * 0.6 + i * rx * 0.45
            d.line([(lx * S, (cy - ry * 0.8) * S), ((lx - 2) * S, (cy + ry * 0.8) * S)],
                   fill=g.shadow, width=int(2 * S))
    elif g.pattern == "barriga":
        ellipse(d, cx, cy + ry * 0.35, rx * 0.55, ry * 0.5, g.belly)
    elif g.pattern == "gradiente":
        for i in range(6):
            yy = cy - ry + (2 * ry) * i / 6
            d.line([(cx - rx * 0.8) * S, yy * S, (cx + rx * 0.8) * S, yy * S],
                   fill=shade(g.base, 0.85 + i * 0.06), width=int(ry * 0.4 * S))
        ellipse(d, cx, cy + ry * 0.4, rx * 0.5, ry * 0.42, g.belly)


# ------------------------------------------------------------------ corpo ---
def render(g, direction="front"):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = 32
    scale = g.size
    ground = G - 1

    if g.plan in ("quadrupede", "hexapode", "octopode", "aquatico") or \
       (g.plan == "bipede" and direction == "side"):
        pass  # planos laterais abaixo

    if g.plan == "bipede":
        body_cy, brx, bry = 38, 9 * scale, 11 * scale
        head_cy = body_cy - bry - 7 * scale
        hrx, hry = 8 * scale, 7.5 * scale
        if direction == "side":
            draw_tail(d, g, cx + brx - 1, body_cy + 2, back=1)
            draw_legs(d, g, body_cy + bry - 3, cx - 3, cx + 3, 2, front=False)
        fake3d(d, cx, body_cy, brx, bry, g.base, g.shadow, g.light, g.outline)
        apply_pattern(d, None, g, cx, body_cy, brx, bry)
        if g.pattern in ("pintas", "listras", "gradiente"):
            ellipse(d, cx, body_cy + bry * 0.35, brx * 0.55, bry * 0.5, g.belly)
        if direction == "side":
            draw_wing_back(d, g, -1, cx - 2, body_cy - 4)
        draw_legs(d, g, body_cy + bry - 3, cx - 4, cx + 4, 2, front=True)
        # braços
        for side in (-1, 1):
            sx = cx + side * (brx - 1) if direction == "front" else cx + side * 2
            limb(d, [(sx, body_cy - 4), (sx + side * 4, body_cy + 1),
                     (sx + side * 4.5, body_cy + 6)], 2.2, g.shadow, g.outline)
            foot(d, sx + side * 4.5, body_cy + 7, 2, g.light, g.outline)
        fake3d(d, cx, head_cy, hrx, hry, g.base, g.shadow, g.light, g.outline)
        if g.pattern == "mascara":
            d.rectangle([(cx - hrx) * S, (head_cy - 2) * S, (cx + hrx) * S,
                         (head_cy + hry * 0.4) * S], fill=g.shadow)
        draw_ears(d, g, cx, head_cy, hrx, hry)
        draw_horns(d, g, cx, head_cy, hrx, hry)
        draw_face(d, g, cx, head_cy, hrx, hry)

    elif g.plan in ("quadrupede", "hexapode", "aquatico"):
        body_cy = 40
        brx = (15 if g.plan != "hexapode" else 13) * scale
        bry = 8 * scale
        flip = -1 if direction == "right" else 1  # cabeça para a direita por padrão
        if direction == "left":
            flip = -1
        else:
            flip = 1
        head_cx = cx + flip * (brx - 2)
        head_cy = body_cy - bry - 4 * scale
        hrx, hry = 7 * scale, 6.5 * scale
        draw_tail(d, g, cx - flip * (brx - 2), body_cy, back=-flip)
        if g.wings != "nenhuma" and g.plan != "aquatico":
            draw_wing_back(d, g, -flip, cx - flip * 4, body_cy - 4)
        n_back = 2 if g.plan == "quadrupede" else 3
        draw_legs(d, g, body_cy + bry - 4, cx - flip * (brx - 4),
                  cx - flip * (brx - 10), n_back, front=False)
        fake3d(d, cx, body_cy, brx, bry, g.base, g.shadow, g.light, g.outline)
        apply_pattern(d, None, g, cx, body_cy, brx, bry)
        if g.pattern in ("pintas", "listras", "gradiente", "barriga"):
            ellipse(d, cx, body_cy + bry * 0.45, brx * 0.7, bry * 0.42, g.belly)
        n_front = 2 if g.plan == "quadrupede" else 3
        draw_legs(d, g, body_cy + bry - 4, cx + flip * (brx - 4),
                  cx + flip * (brx - 10), n_front, front=True)
        if g.plan == "aquatico":  # barbatana dorsal
            poly = [(cx - 6, body_cy - bry + 1), (cx, body_cy - bry - 8),
                    (cx + 7, body_cy - bry + 1)]
            d.polygon([(x * S, y * S) for x, y in poly], fill=g.light,
                      outline=g.outline, width=int(1.1 * S))
        fake3d(d, head_cx, head_cy, hrx, hry, g.base, g.shadow, g.light, g.outline)
        draw_ears(d, g, head_cx, head_cy, hrx, hry)
        draw_horns(d, g, head_cx, head_cy, hrx, hry)
        draw_face(d, g, head_cx, head_cy, hrx, hry)

    elif g.plan == "octopode":
        body_cy = 30
        brx, bry = 11 * scale, 10 * scale
        fake3d(d, cx, body_cy, brx, bry, g.base, g.shadow, g.light, g.outline)
        apply_pattern(d, None, g, cx, body_cy, brx, bry)
        for i in range(8):
            t = i / 7
            x0 = cx - brx + 2 * brx * t
            sway = 3 * ((i % 2) * 2 - 1)
            limb(d, [(x0, body_cy + bry - 3), (x0 + sway, body_cy + bry + 6),
                     (x0 + sway * 1.6, ground - 2)], 2.4, g.shadow, g.outline)
        draw_face(d, g, cx, body_cy + 1, brx, bry)

    elif g.plan == "ave":
        body_cy, brx, bry = 38, 8.5 * scale, 10 * scale
        head_cy = body_cy - bry - 5 * scale
        hrx, hry = 6.5 * scale, 6 * scale
        draw_tail(d, g, cx + 6, body_cy + 2, back=1)
        draw_wing_back(d, g, -1, cx - 4, body_cy - 2)
        draw_legs(d, g, body_cy + bry - 2, cx - 3, cx + 3, 2, front=True)
        fake3d(d, cx, body_cy, brx, bry, g.base, g.shadow, g.light, g.outline)
        ellipse(d, cx, body_cy + bry * 0.3, brx * 0.6, bry * 0.55, g.belly)
        draw_wing_back(d, g, 1, cx + 4, body_cy - 2)
        fake3d(d, cx, head_cy, hrx, hry, g.base, g.shadow, g.light, g.outline)
        draw_face(d, g, cx, head_cy, hrx, hry)
        # bico
        poly = [(cx - 2.5, head_cy + hry * 0.45), (cx + 2.5, head_cy + hry * 0.45),
                (cx, head_cy + hry * 1.3)]
        d.polygon([(x * S, y * S) for x, y in poly], fill="#f2b134",
                  outline=g.outline, width=int(0.9 * S))

    # sombra no chão
    d.ellipse([(cx - 14) * S, (ground + 1) * S, (cx + 14) * S, (ground + 4) * S],
              fill=(0, 0, 0, 60))

    out = img.resize((G, G), Image.LANCZOS)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=20261205)
    ap.add_argument("--direction", default="front", choices=["front", "left", "right"])
    ap.add_argument("--out", default="assets/pet.png")
    ap.add_argument("--scale", type=int, default=6)
    ap.add_argument("--sheet", type=int, default=0)
    ap.add_argument("--dump-genome", action="store_true")
    a = ap.parse_args()

    if a.sheet:
        cols = 6
        rows = (a.sheet + cols - 1) // cols
        cell = 64 * 3
        sheet = Image.new("RGB", (cols * cell, rows * cell), "#20242c")
        for i in range(a.sheet):
            g = Gen(a.seed + i * 977)
            pet = render(g, "left" if g.plan in ("quadrupede", "hexapode", "aquatico") else "front")
            pet = pet.resize((cell, cell), Image.NEAREST)
            bg = Image.new("RGBA", pet.size, (40, 46, 58, 255))
            bg.alpha_composite(pet)
            sheet.paste(bg, ((i % cols) * cell, (i // cols) * cell))
        sheet.save(a.out)
        print(f"contact sheet -> {a.out}")
        return

    g = Gen(a.seed)
    pet = render(g, a.direction).resize((64 * a.scale, 64 * a.scale), Image.NEAREST)
    bg = Image.new("RGBA", pet.size, (34, 40, 52, 255))
    bg.alpha_composite(pet)
    bg.convert("RGB").save(a.out)
    print(f"pet (seed={a.seed}, plan={g.plan}, palette={g.palette_name}) -> {a.out}")
    if a.dump_genome:
        print(json.dumps(g.to_json(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
