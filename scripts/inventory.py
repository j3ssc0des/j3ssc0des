"""Pixel item slots for the tools listed in tools.json."""
from html import escape

from pixels import Canvas, document

GEAR = ["....SSSS....", ".SS.SSSS.SS.", ".SSSSSSSSSS.", "..SSSSSSSS..", "SSSSS..SSSSS", "SSSS....SSSS"]
COLORS = {"G": "#7dbb6a", "L": "#c5e59a", "K": "#1a1a2e", "W": "#fff8e6", "R": "#e8605a", "B": "#69aee0",
          "Y": "#ffd95a", "O": "#f0803c", "S": "#c9cfe6"}
# Up to 12x12. A tool in tools.json picks one of these as its "icon", or gives 1-2 letters instead.
ITEMS = {
    "snake": ["....GGGG....", "...GGGGGG...", "...GKGGKG...", "...GGGGGG...", "....GRRG....", "....LLLL....",
              "..GGGGGGGG..", ".GGLLLLLLGG.", ".GGGGGGGGGG.", "GGLLLLLLLLGG", "GGGGGGGGGGGG"],
    "panda": [".KK......KK.", "KKKWWWWWWKKK", "KKWWWWWWWWKK", ".WWWWWWWWWW.", ".WKKWWWWKKW.", ".WKWKWWKWKW.",
              ".WKKWWWWKKW.", ".WWWWKKWWWW.", ".WWWWWWWWWW.", "..WWWWWWWW.."],
    "globe": ["....BBBB....", "..BGGBBBBB..", ".BGGGGBBGGB.", ".GGGGBBGGGB.", "BGGGBBBGGGGB", "BBGGBBBBGGGB",
              "BBBGGBBBBGBB", "BBBGGGBBBBBB", ".BBGGGBBGGB.", ".BBGGBBBGBB.", "..BGBBBBBB..", "....BBBB...."],
    "map": ["....RRR.....", "...RRRRR....", "...RRWRR....", "...RRRRR....", "YYY.RRR.YYYY", "YGYY.R.YYBBY",
            "YGGYYRYYBBYY", "YYGGYYYBBYYY", "YYYGGYYBYYGY", "YGYYYYBBYGGY", "YYYYYBBYYYYY"],
    "tag": ["OOOOOOOOOOOO", "OOOOOOOOOOOO", "OOOWOOOOWOOO", "OOWOOOOOOWOO", "OWOOOOOOOOWO", "OOWOOOOOOWOO",
            "OOOWOOOOWOOO", "OOOOOOOOOOOO", ".OOOOOOOOOO.", "...OOOOOO..."],
    "database": ["..SSSSSSSS..", ".SSSSSSSSSS.", "BSSSSSSSSSSB", "BBBSSSSSSBBB", "BBBBBBBBBBBB", "SBBBBBBBBBBS",
                 "BSSSSSSSSSSB", "BBBBBBBBBBBB", "SBBBBBBBBBBS", "BSSSSSSSSSSB", ".BBBBBBBBBB.", "..BBBBBBBB.."],
    "gear": GEAR + GEAR[::-1],
}


def draw(tool):
    """One tool per picture, so the row can wrap on phones and stay readable."""
    c = Canvas().rect(0, 0, 40, 36, "#55303f")
    c.rect(8, 2, 24, 24, "#151833").rect(9, 3, 22, 22, "#e9a9b8").rect(11, 5, 18, 18, "#7d4d62")
    if tool["icon"] in ITEMS:
        rows = ITEMS[tool["icon"]]
        c.sprite(rows, 14, 14 - len(rows) // 2, COLORS)
    else:
        c.rect(13, 7, 14, 14, "#ffd95a").text(tool["icon"][:2], 20, 11, "#1a1a2e", center=True)
    name = escape(tool["name"])
    label = (f'<text x="20" y="32.5" text-anchor="middle" font-family="Menlo,Consolas,monospace" font-size="6" '
             f'font-weight="700" fill="#fff1d0">{name}</text>')
    return document(40, 36, name, [c.svg(), label])
