"""90x90 scenes for the places on the profile. Each returns a list of SVG parts."""
import random

from pixels import Canvas, animal, bush, house, pine, smoke


def sky(c, w, h, colors):
    """Flat color bands with a checkered row between them."""
    band = h // len(colors) + 1
    for i, color in enumerate(colors):
        c.rect(0, i * band, w, band, color)
        if i:
            for x in range(0, w, 2):
                c.rect(x, i * band - 1, 1, 1, color).rect(x + 1, i * band, 1, 1, colors[i - 1])


def moon(c, x, y, r):
    for dy in range(-r, r + 1):
        w = int((r * r - dy * dy) ** .5 + .4)
        c.rect(x - w, y + dy, 2 * w + 1, 1, "#fff1bd")


def stars(c, w, bottom, count, seed):
    rng = random.Random(seed)
    for _ in range(count):
        c.rect(rng.randint(1, w - 2), rng.randint(2, bottom), 1, 1, "#fff5ec")


def hop(svg):
    return f'<g class="hop">{svg}</g>'


def name_bar(c, label, color="#4a332c", edge="#7c5a48"):
    c.rect(0, 73, 90, 17, color).rect(0, 73, 90, 1, edge).text(label, 45, 78, "#fff1d0", center=True)


def soon_sign(c, x, y):
    c.rect(x + 15, y + 12, 3, 12, "#7c4c35").rect(x, y, 33, 13, "#7c4c35").rect(x + 1, y + 1, 31, 11, "#d9ad78")
    c.text("SOON", x + 17, y + 3, "#4a2f25", center=True)


def skyline(label):
    """New York at sunset, with a bouncing map pin."""
    c, base = Canvas(), 65
    sky(c, 90, 50, ["#4a3a68", "#b56f8e", "#f2b5a8"])
    c.rect(0, 50, 90, 23, "#4f8260").rect(0, 66, 90, 7, "#5d9cc0")
    for x in range(3, 88, 11):
        c.rect(x, 69, 5, 1, "#a8d3e6")
    for x, h, w, color in [(15, 24, 10, "#7d94ad"), (26, 33, 9, "#b5806f"), (52, 30, 10, "#c29d66"), (63, 22, 11, "#7d94ad")]:
        c.rect(x, base - h, w, h, color)
        for i, wy in enumerate(range(base - h + 3, base - 4, 4)):
            for k, wx in enumerate(range(x + 2, x + w - 2, 3)):
                if (i * 2 + k + x) % 3:
                    c.rect(wx, wy, 2, 2, "#ffe69a")
    # Stepped tower with a spire, in the spirit of the Empire State Building
    for x, h, w in [(36, 26, 15), (38, 32, 11), (40, 36, 7), (42, 39, 3), (43, 45, 1)]:
        c.rect(x, base - h, w, h, "#a5b1d0")
    for wy in range(base - 24, base - 4, 4):
        for wx in (39, 43, 47):
            c.rect(wx, wy, 1, 2, "#ffe69a")
    bush(c, 1, 64)
    bush(c, 76, 64)
    name_bar(c, label)
    pin = Canvas()
    for i, w in enumerate([5, 9, 11, 11, 11, 11, 9, 9, 7, 5, 3, 3, 1]):
        pin.rect(67 - w // 2, 8 + i, w, 1, "#e8504a")
    pin.rect(65, 11, 5, 3, "#fff8e6").rect(66, 10, 3, 5, "#fff8e6")
    return [c.svg(), hop(pin.svg())]


def cottage(label, roof, icon):
    """Plain cottage with a shop sign, for projects without a scene of their own."""
    c = Canvas()
    sky(c, 90, 50, ["#1b2a4e", "#2a4a68", "#4d7082"])
    stars(c, 90, 28, 9, 3)
    c.rect(0, 50, 90, 23, "#3f7455").rect(38, 62, 14, 11, "#a58a6a")
    bush(c, 1, 60)
    pine(c, 77, 58)
    chimney = house(c, 20, 64, 50, 30, roof, icon)
    name_bar(c, label)
    return [c.svg(), smoke(*chimney)]


def frog_pond():
    c = Canvas()
    sky(c, 90, 40, ["#122a40", "#1d4652", "#2d6462"])
    stars(c, 90, 24, 9, 4)
    moon(c, 72, 12, 6)
    c.rect(0, 38, 90, 35, "#2f6d5a")
    for x in (-2, 8, 66, 78):
        pine(c, x, 42, 20)
    for j in range(24):
        w = int(76 - abs(j - 12) ** 1.5 * 1.1)
        c.rect(45 - w // 2, 47 + j, w, 1, "#3f86a6")
    for x, y, w in [(20, 53, 8), (56, 51, 9), (28, 66, 6), (60, 65, 7)]:
        c.rect(x, y, w, 1, "#8cc6d6")
    for x, y in [(18, 59), (62, 58), (48, 67)]:
        c.rect(x, y, 11, 3, "#6fb35f").rect(x + 4, y - 2, 3, 2, "#f2b8c0")
    for x in (5, 9, 82):
        c.rect(x, 48, 1, 14, "#7fae5d").rect(x - 1, 45, 3, 6, "#8a5a3c")
    soon_sign(c, 28, 32)
    name_bar(c, "FROG POND", "#23444a", "#3b6b70")
    return [c.svg(), hop(animal("frog", 17, 59))]


def mushroom(c, x, base, size, color="#d9574f"):
    w = size * 2 + 3
    c.rect(x + size - 1, base - size, 5, size, "#f3e2c8")
    for i in range(size):
        row = w - 2 * max(0, size // 2 - i)
        c.rect(x + (w - row) // 2, base - 2 * size + i, row, 1, color)
    for dx, dy in [(2, size - 3), (size, 1), (w - 5, size - 2)]:
        c.rect(x + dx, base - 2 * size + dy, 2, 2, "#fff1d6")


def mushroom_wood():
    c = Canvas()
    sky(c, 90, 40, ["#1f1d3d", "#35305c", "#514a78"])
    stars(c, 90, 20, 8, 9)
    c.rect(0, 40, 90, 33, "#3f5c4a")
    for x in range(0, 90, 9):
        c.rect(x, 25 + x % 4, 3, 18, "#2b2a45")
    for x, base, size, color in [(2, 62, 12, "#d9574f"), (63, 60, 11, "#c98a4a"), (52, 70, 5, "#7fa8d9"),
                                 (19, 71, 4, "#d9574f"), (76, 71, 4, "#d9574f")]:
        mushroom(c, x, base, size, color)
    soon_sign(c, 30, 38)
    name_bar(c, "MUSHROOM WOOD", "#3a2f4a", "#5d4d73")
    bugs = [f'<g class="bug" style="animation-delay:-{i * 1.3:.1f}s">{Canvas().rect(x, y, 1, 1, "#fff08a").svg()}</g>'
            for i, (x, y) in enumerate([(12, 30), (40, 24), (58, 33), (74, 28), (84, 45)])]
    return [c.svg(), *bugs, hop(animal("bunny", 34, 72))]
