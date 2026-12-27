"""A tiny pixel-art canvas that writes SVG, plus the font and sprites."""
import random

_FONT = """A7E1111117E B7F49494936 C3E41414122 D7F4141413E E7F49494941 F7F09090901 G3E41415173 H7F0808087F
I00417F4100 J2040413F01 K7F08142241 L7F40404040 M7F021C027F N7F0408107F O3E4141413E P7F09090906 Q3E4151215E
R7F09192946 S2649494932 T01017F0101 U3F4040403F V1F2040201F W3F4038403F X6314081463 Y0304780403 Z6151494543
03E5149453E 100427F4000 27249494946 32141494D33 41814127F10 52745454539 63C4A494931 74121110907 83649494936
9464949291E -0808080808 _4040404040 '0000070000 .0060600000 !00005F0000 >0041221408 :0036360000 ?0201590906 +08083E0808"""
FONT = {g[0]: bytes.fromhex(g[1:]) for g in _FONT.split()}

CSS = """<style>.a{animation:f 1s steps(1) infinite}.b{animation:f 1s steps(1) -.5s infinite}
@keyframes f{0%,49%{opacity:1}50%,100%{opacity:0}}
.smoke{animation:s 5s steps(12) infinite}@keyframes s{0%{transform:translate(0,0);opacity:.8}100%{transform:translate(5px,-18px);opacity:0}}
.tw{animation:t 4s steps(4) infinite alternate}@keyframes t{from{opacity:.2}to{opacity:1}}
.cloud{animation:c 90s steps(360) infinite}@keyframes c{from{transform:translateX(-50px)}to{transform:translateX(310px)}}
.hop{animation:h 1.6s steps(1) infinite}@keyframes h{0%,49%{transform:translateY(0)}50%,100%{transform:translateY(-1px)}}
.bug{animation:g 8s steps(16) infinite}@keyframes g{0%,100%{transform:translate(0,0);opacity:0}30%,70%{opacity:1}50%{transform:translate(8px,-9px);opacity:.3}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.b{opacity:0}}</style>"""


class Canvas:
    """Pixels keyed by position. At night, everything that doesn't glow is tinted blue."""

    def __init__(self, night=False):
        self.px, self.night = {}, night

    def rect(self, x, y, w, h, color, glow=False):
        if self.night and not glow:
            rgb = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
            color = "#" + "".join(f"{int(c * .42 + n * .3):02x}" for c, n in zip(rgb, (40, 50, 120)))
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.px[i, j] = color
        return self

    def sprite(self, rows, x, y, colors, glow=False):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in colors:
                    self.rect(x + i, y + j, 1, 1, colors[ch], glow)
        return self

    def text(self, words, x, y, color, size=1, center=False):
        if center:
            x -= (len(words) * 6 - 1) * size // 2
        for n, ch in enumerate(words.upper()):
            for i, col in enumerate(FONT.get(ch, b"")):
                for j in range(7):
                    if col >> j & 1:
                        self.rect(x + (n * 6 + i) * size, y + j * size, size, size, color, True)
        return self

    def svg(self):
        """Merge horizontal runs of one color, then group by color to keep files small."""
        paths = {}
        for (x, y), c in sorted(self.px.items(), key=lambda p: (p[0][1], p[0][0])):
            runs = paths.setdefault(c, [])
            if runs and runs[-1][1] == y and runs[-1][0] + runs[-1][2] == x:
                runs[-1][2] += 1
            else:
                runs.append([x, y, 1])
        return "".join(f'<path fill="{c}" d="{"".join(f"M{x} {y}h{w}v1h-{w}z" for x, y, w in r)}"/>' for c, r in paths.items())


def document(w, h, title, parts, top=0, left=0):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{left} {top} {w} {h - top}" shape-rendering="crispEdges" role="img" '
            f'aria-labelledby="t"><title id="t">{title}</title>{CSS}{"".join(parts)}</svg>\n')


ANIMALS = {
    "cat": ([".O........O.", ".OO......OO.", ".OOOOOOOOOO.", ".OOKOOOOKOO.", ".OPOOWWOOPO.", ".OOOOOOOOOO.",
             "..OOWWWWOO..", "..OOWWWWOO..", "..OOWWWWOO..", "..OO....OO.."],
            {"O": "#f0a04b", "K": "#3a2a2a", "P": "#f58f8f", "W": "#fff1d6"}),
    "bunny": (["..WW....WW..", "..WP....PW..", "..WP....PW..", "..WWWWWWWW..", ".WWWWWWWWWW.", ".WWKWWWWKWW.",
               ".WPWWPPWWPW.", ".WWWWWWWWWW.", "..WWWWWWWW..", "..WWWWWWWW..", "..WW....WW.."],
              {"W": "#fbeee6", "P": "#f5a3b5", "K": "#3a2a2a"}),
    "frog": (["..GG....GG..", ".GWKG..GKWG.", ".GGGGGGGGGG.", "GGGGGGGGGGGG", "GPGGKKKKGGPG", ".GGGGGGGGGG.",
              ".GGLLLLLLGG.", "GGGLLLLLLGGG", "GG.GG..GG.GG"],
             {"G": "#77b255", "W": "#ffffff", "K": "#2c3a2a", "P": "#f59f9f", "L": "#dcefad"}),
    "duck": (["...YYYYYY...", "..YYYYYYYY..", "..YKYYYYKY..", "..YYOOOOYY..", "...YOOOOY...", "..YYYYYYYY..",
              ".YYYYYYYYYY.", "YYYCCCCCCYYY", ".YYCCCCCCYY.", "..YYYYYYYY..", "...OO..OO..."],
             {"Y": "#ffd95a", "K": "#3a2a2a", "O": "#f28c38", "C": "#ffe99a"}),
}

FIRE = [["....R....", "...RR....", "...ROR...", "..RROR.R.", ".RROORRR.", ".ROOYORR.", ".ROYYYOR.", "..OYYYO.."],
        [".....R...", "....RR...", "...ROR...", ".R.RORR..", ".RRROORR.", ".RROYOOR.", ".ROYYYOR.", "..OYYYO.."]]

# 9x9 shop signs. Use one of these names as a project's "icon".
ICONS = {
    "map": ["GGGBBBGGG", "GGBBGGGGG", "GBBGGRGGG", "BBGGRRRGG", "BGGGGRGGG", "BBGGGGGBB", "GBBGGGBBB", "GGBBBBBGG", "GGGGBBGGG"],
    "chart": [".........", ".......G.", ".......G.", "....Y..G.", "....Y..G.", ".R..Y..G.", ".R..Y..G.", ".R..Y..G.", "KKKKKKKKK"],
    "code": [".........", "..K...K..", ".K.....K.", "K..R.R..K", "K...R...K", "K..R.R..K", ".K.....K.", "..K...K..", "........."],
    "book": [".........", ".RRR.RRR.", "RWWWRWWWR", "RWKWRWKWR", "RWWWRWWWR", "RWKWRWKWR", "RWWWRWWWR", "RRRRRRRRR", "........."],
    "star": ["....Y....", "....Y....", "...YYY...", "YYYYYYYYY", ".YYYYYYY.", "..YYYYY..", "..YYYYY..", ".YYY.YYY.", ".Y.....Y."],
    "heart": [".........", ".RR...RR.", "RRRR.RRRR", "RRRRRRRRR", "RRRRRRRRR", ".RRRRRRR.", "..RRRRR..", "...RRR...", "....R...."],
}
ICON_COLORS = {"G": "#7dbb6a", "B": "#69aee0", "R": "#d9534f", "Y": "#eeb62f", "K": "#4a3630", "W": "#fff8e6"}


def animal(kind, x, base, night=False):
    rows, colors = ANIMALS[kind]
    return Canvas(night).sprite(rows, x, base - len(rows), colors).svg()


def campfire(x, base):
    """Animated fire about 13 wide, with its logs resting on base."""
    colors = {"R": "#e8502e", "O": "#ff9d3c", "Y": "#ffe27a"}
    out = Canvas().rect(x, base - 2, 13, 2, "#7a4b32").rect(x + 1, base - 3, 11, 1, "#935d3d").svg()
    for cls, rows in zip("ab", FIRE):
        out += f'<g class="{cls}">{Canvas().sprite(rows, x + 2, base - 10, colors, True).svg()}</g>'
    return out


def house(c, x, base, w, wall_h, roof, sign=None):
    """Cottage with a stepped roof, chimney, door and lit windows. Returns the chimney top."""
    dark = "#" + "".join(f"{int(int(roof[i:i + 2], 16) * .78):02x}" for i in (1, 3, 5))
    top, roof_h = base - wall_h, max(8, w // 4)
    cx, cy = x + w - w // 4, top - roof_h - 2
    c.rect(cx, cy, 5, roof_h, "#a5786a").rect(cx - 1, cy, 7, 2, "#825a50")
    c.rect(x, top, w, wall_h, "#f6e3c0").rect(x, base - 3, w, 3, "#b99a7c")
    for bx in (x, x + w - 2):
        c.rect(bx, top, 2, wall_h, "#8d5f43")
    for j in range(roof_h):
        inset = (roof_h - 1 - j) * 2 // 3
        c.rect(x - 3 + inset, top - roof_h + j + 1, w + 6 - inset * 2, 1, dark if j % 3 == 2 else roof)
    dx = x + w // 2 - 4
    c.rect(dx, base - 14, 8, 14, "#7c4c35").rect(dx + 1, base - 13, 6, 13, "#a3663f").rect(dx + 5, base - 7, 1, 1, "#ffd95a")
    for wx in (x + 5, x + w - 12):
        if wx + 7 < dx or wx > dx + 8:
            c.rect(wx, base - 14, 7, 7, "#8d5f43").rect(wx + 1, base - 13, 5, 5, "#ffdf80", True).rect(wx + 3, base - 13, 1, 5, "#8d5f43")
            c.rect(wx - 1, base - 7, 9, 2, "#7c4c35").rect(wx, base - 8, 2, 1, "#ee7f9b").rect(wx + 4, base - 8, 2, 1, "#ee7f9b")
    if sign:
        sx = x + w // 2 - 7
        c.rect(sx, top + 1, 13, 13, "#7c4c35").rect(sx + 1, top + 2, 11, 11, "#fff4d8", True).sprite(ICONS[sign], sx + 2, top + 3, ICON_COLORS, True)
    return cx + 1, cy


def smoke(x, y):
    puff = Canvas().rect(x, y - 3, 3, 3, "#fff5ec").svg()
    return "".join(f'<g class="smoke" style="animation-delay:-{d}s">{puff}</g>' for d in (0, 1.7, 3.4))


def bush(c, x, base):
    """Round green tree."""
    c.rect(x + 5, base - 7, 3, 7, "#6d4a3a")
    for i, w in enumerate([5, 9, 11, 13, 13, 13, 11, 9]):
        c.rect(x + 6 - w // 2, base - 15 + i, w, 1, "#5f9a63" if i < 4 else "#467a50")


def pine(c, x, base, height=22):
    c.rect(x + 5, base - 4, 3, 4, "#5a4038")
    for i in range(height - 4):
        w = 1 + 2 * (i % 6 // 2 + i // 5)
        c.rect(x + 6 - w // 2, base - height + i, w, 1, "#2f6b5e" if i % 6 < 4 else "#24544c")


def cherry(c, x, base):
    """The one big cherry tree, in the pinks of Jessie's profile picture."""
    rng, bark = random.Random(3), "#5a3a30"
    c.rect(x + 15, base - 16, 5, 16, bark).rect(x + 13, base - 3, 9, 3, bark)
    c.rect(x + 20, base - 20, 8, 3, bark).rect(x + 8, base - 15, 8, 3, bark)
    for cx, cy, rx, ry in [(8, -20, 11, 7), (30, -24, 10, 7), (18, -31, 13, 8)]:
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                if (dx / rx) ** 2 + (dy / ry) ** 2 <= 1.05:
                    c.rect(x + cx + dx, base + cy + dy, 1, 1, rng.choice(["#d295a2", "#c9899a", "#d295a2", "#b87488", "#eec7c4"]))


def fence(c, x, y, w):
    c.rect(x, y - 5, w, 1, "#c99b6b").rect(x, y - 2, w, 1, "#c99b6b")
    for i in range(x, x + w, 5):
        c.rect(i, y - 7, 2, 7, "#dcb283")
    return c
