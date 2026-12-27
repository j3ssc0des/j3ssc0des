"""Redraw the village and update README.md from projects.json. Run: python3 scripts/build.py"""
import json
import random
import re
from html import escape
from pathlib import Path

from campfire import draw as draw_campfire
from inventory import draw as draw_inventory
from pixels import ANIMALS, Canvas, animal, campfire, document, fence, house, smoke, tree

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"


def sky(c, w, h, colors):
    """Flat color bands with a checkered row between them."""
    band = h // len(colors) + 1
    for i, color in enumerate(colors):
        c.rect(0, i * band, w, band, color, True)
        if i:
            for x in range(0, w, 2):
                c.rect(x, i * band - 1, 1, 1, color, True).rect(x + 1, i * band, 1, 1, colors[i - 1], True)


ENVELOPE = ["WWWWWWWWWWWW", "WSWWWWWWWWSW", "WWSWWWWWWSWW", "WWWSWWWWSWWW", "WWWWSRRSWWWW", "WWWWWRRWWWWW", "WWWWWWWWWWWW", "WWWWWWWWWWWW"]


def banner(night):
    rng, parts = random.Random(4), []
    c = Canvas(night)
    sky(c, 410, 80, ["#15183a", "#241f42", "#43294a", "#714457", "#a5667b"] if night
        else ["#f7a78b", "#fbb98f", "#fdcb98", "#fedca8", "#ffebc0"])
    disc = [6, 10, 12, 14, 14, 16, 16, 16, 16, 16, 16, 14, 14, 12, 10, 6]
    for j, w in enumerate(disc):
        c.rect(243 - w // 2, 25 + j, w, 1, "#fff1bd" if night else "#fff3cf", True)
    if night:
        c.rect(238, 30, 3, 3, "#e5d295", True).rect(245, 35, 2, 2, "#e5d295", True)
    for x in range(410):  # hills
        c.rect(x, 60 - abs((x + 35) % 120 - 60) // 5, 1, 40, "#d99a82")
        c.rect(x, 66 - abs((x + 80) % 150 - 75) // 7, 1, 40, "#b8a06a")
    c.rect(0, 74, 410, 26, "#93b865")
    for _ in range(95):
        c.rect(rng.randint(0, 408), rng.randint(76, 98), 2, 1, "#7da455")
    c.rect(0, 86, 410, 7, "#e2c08f")
    for _ in range(28):
        c.rect(rng.randint(0, 406), rng.randint(87, 91), 3, 1, "#cfa777")
    for x in (2, 120, 168, 234):
        tree(c, x, 78)
    chimneys = [house(c, x, 84, w, h, roof) for x, w, h, roof in
                [(186, 40, 20, "#c65f4e"), (250, 38, 22, "#5f8fa8")]]
    fence(c, 18, 84, 97)
    for _ in range(16):
        x, y = rng.randint(4, 404), rng.randint(94, 98)
        c.rect(x, y, 2, 2, rng.choice(["#f28ba5", "#ffe07a", "#fff5ec"]))
    for x in (174, 240):  # lamps
        c.rect(x + 1, 68, 1, 17, "#5a4640").rect(x, 63, 3, 5, "#ffdf80", True).rect(x - 1, 62, 5, 1, "#5a4640")
        if night:
            for d in range(6, 1, -2):
                parts.append(f'<circle cx="{x + 1.5}" cy="65.5" r="{d + 3}" fill="#ffdf80" opacity=".1"/>')
    for x, label in ((300, "LINKEDIN"), (355, "EMAIL")):  # clickable signs, one per banner slice
        c.rect(x + 9, 74, 3, 14, "#8d5f43").rect(x + 43, 74, 3, 14, "#8d5f43")
        c.rect(x + 1, 35, 53, 40, "#5a3a2c", True).rect(x + 2, 36, 51, 38, "#ffdf80", True).rect(x + 3, 37, 49, 36, "#7c4c35", True)
        if label == "LINKEDIN":
            c.rect(x + 18, 40, 19, 18, "#2f7fc1", True).text("IN", x + 27, 46, "#ffffff", center=True)
        else:
            for ey, row in enumerate(ENVELOPE):
                for ex, ch in enumerate(row):
                    c.rect(x + 16 + ex * 2, 41 + ey * 2, 2, 2, {"W": "#fff8e6", "R": "#e8605a", "S": "#b9a88f"}[ch], True)
        c.text(label, x + 27, 62, "#fff8e6", center=True)
    ink, shade = ("#fff1d0", "#2a2150") if night else ("#fff8e6", "#8b4a4f")
    for dx, dy, color in [(1, 1, shade), (0, 0, ink)]:
        c.text("JESSIE'S VILLAGE", 14 + dx, 28 + dy, color, 2)
    parts.insert(0, c.svg())
    if night:
        for i in range(34):
            star = Canvas().rect(rng.randint(2, 407), rng.randint(23, 48), 1, 1, "#ffffff").svg()
            parts.insert(1, f'<g class="tw" style="animation-delay:-{i * .7:.1f}s">{star}</g>')
        for i in range(12):
            bug = Canvas().rect(rng.randint(5, 285), rng.randint(72, 95), 1, 1, "#fff08a").svg()
            parts.append(f'<g class="bug" style="animation-delay:-{i * 1.1:.1f}s">{bug}</g>')
    else:
        for y, d in [(6, 30), (28, 68)]:
            cloud = Canvas().rect(0, y + 4, 28, 4, "#fff5ec").rect(5, y + 1, 16, 3, "#fff5ec").rect(9, y - 1, 8, 2, "#fff5ec").svg()
            parts.insert(1, f'<g class="cloud" style="animation-delay:-{d}s" opacity=".7">{cloud}</g>')
    parts += [smoke(*xy) for xy in chimneys]
    parts.append(campfire(50, 96))
    for i, (kind, x) in enumerate([("cat", 32), ("bunny", 68), ("duck", 270)]):
        parts.append(f'<g class="hop" style="animation-delay:-{i * .5}s">{animal(kind, x, 97, night)}</g>')
    return {
        "banner": document(300, 100, "Jessie's Village: a cozy pixel-art village at night", parts, 22),
        "banner-linkedin": document(55, 100, "Find me on LinkedIn", parts, 22, 300),
        "banner-email": document(55, 100, "Email me", parts, 22, 355),
    }


def skyline(c):
    """A small New York skyline with a bouncing map pin. Returns the animated pin."""
    towers = [(15, 24, 10, "#8fa3b8"), (26, 33, 9, "#c08a78"), (52, 30, 10, "#c9a46a"), (63, 22, 11, "#8fa3b8")]
    for x, h, w, color in towers:
        c.rect(x, 65 - h, w, h, color).rect(x, 65 - h, w, 1, "#f6e3c0")
        for i, wy in enumerate(range(68 - h, 61, 4)):
            for k, wx in enumerate(range(x + 2, x + w - 2, 3)):
                if (i * 2 + k + x) % 3:
                    c.rect(wx, wy, 2, 2, "#ffdf80", True)
    # Stepped tower with a spire, in the spirit of the Empire State Building
    for x, y, w in [(36, 39, 15), (38, 33, 11), (40, 29, 7), (42, 26, 3), (43, 20, 1)]:
        c.rect(x, y, w, 65 - y, "#b9c3dc")
    for wy in range(36, 61, 4):
        for wx in (39, 43, 47):
            c.rect(wx, wy, 1, 2, "#ffdf80", True)
    for x in (18, 31, 56, 66):
        c.rect(x + 2, 64, 1, 3, "#80553c").rect(x, 60, 5, 4, "#c9899a", True).rect(x + 1, 59, 3, 1, "#e9c1b7", True)
    pin = Canvas()
    for i, w in enumerate([5, 9, 11, 11, 11, 11, 9, 9, 7, 5, 3, 3, 1]):
        pin.rect(66 - w // 2, 14 + i, w, 1, "#e8504a")
    pin.rect(64, 17, 5, 3, "#fff8e6").rect(65, 16, 3, 5, "#fff8e6")
    return f'<g class="hop">{pin.svg()}</g>'


def tile(project=None):
    c = Canvas(night=True)
    sky(c, 90, 50, ["#241f42", "#43294a", "#714457"])
    for x, y in [(8, 9), (24, 20), (39, 6), (57, 14), (70, 5), (83, 22), (13, 32), (79, 36)]:
        c.rect(x, y, 1, 1, "#fff5ec", True)
    c.rect(0, 50, 90, 40, "#93b865").rect(38, 62, 14, 11, "#e2c08f").rect(0, 73, 90, 17, "#6b4636").rect(0, 73, 90, 1, "#8d5f43")
    tree(c, 1, 60)
    tree(c, 76, 58)
    extra = ""
    if project:
        if project["icon"] == "skyline":
            extra = skyline(c)
        else:
            extra = smoke(*house(c, 20, 64, 50, 30, project["roof"], project["icon"]))
        label, title = project["label"], project["name"]
    else:
        fence(c, 18, 58, 55)
        c.rect(44, 48, 3, 16, "#8d5f43").rect(28, 34, 35, 15, "#8d5f43").rect(29, 35, 33, 13, "#dcb283").text("SOON", 46, 38, "#ffdf80", center=True)
        c.rect(20, 61, 12, 3, "#a3663f").rect(22, 58, 8, 3, "#c98b5a")
        label, title = "EMPTY LOT", "Empty lot for a future project"
    c.text(label, 45, 78, "#fff1d0", center=True)
    return document(90, 90, escape(title), [c.svg(), extra])


def slot(kind):
    c = Canvas().rect(0, 0, 24, 24, "#151833").rect(1, 1, 22, 22, "#c9899a").rect(3, 3, 18, 18, "#714457")
    return document(24, 24, f"Join the campfire as a {kind}", [c.svg(), f'<g class="hop">{animal(kind, 6, 18)}</g>'])


def readme_section(projects):
    tiles = [f'<a href="{escape(p["url"])}"><img src="assets/place-{i}.svg" width="150" alt="Visit {escape(p["name"])}"></a>'
             for i, p in enumerate(projects, 1)]
    # Fill the rest of the row of three, always leaving at least one empty lot
    tiles += ['<img src="assets/place-empty.svg" width="150" alt="An empty lot for a future project">'] * (3 - len(projects) % 3)
    return "\n".join(['<p align="center">', *tiles, "</p>"])


if __name__ == "__main__":
    projects = json.loads((ROOT / "projects.json").read_text())
    for old in ASSETS.glob("place-*.svg"):
        old.unlink()
    for name, art in banner(night=True).items():
        (ASSETS / f"{name}.svg").write_text(art)
    (ASSETS / "place-empty.svg").write_text(tile())
    for i, p in enumerate(projects, 1):
        if len(p["label"]) > 14:
            raise SystemExit(f'Label "{p["label"]}" is too long for its sign (14 characters at most)')
        (ASSETS / f"place-{i}.svg").write_text(tile(p))
    for kind in ANIMALS:
        (ASSETS / f"join-{kind}.svg").write_text(slot(kind))
    (ASSETS / "campfire.svg").write_text(draw_campfire(json.loads((ROOT / "visitors.json").read_text())))
    tools = json.loads((ROOT / "tools.json").read_text())
    for old in ASSETS.glob("tool-*.svg"):
        old.unlink()
    for i, tool in enumerate(tools, 1):
        if len(tool["name"]) > 11:
            raise SystemExit(f'"{tool["name"]}" is too long for its slot (11 characters at most)')
        (ASSETS / f"tool-{i}.svg").write_text(draw_inventory(tool))
    readme = ROOT / "README.md"
    text = readme.read_text()
    slots = [f'<img src="assets/tool-{i}.svg" width="76" alt="{escape(t["name"])}">' for i, t in enumerate(tools, 1)]
    sections = {"projects": readme_section(projects), "tools": "\n".join(['<p align="center">', *slots, "</p>"])}
    for name, section in sections.items():
        start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
        text = re.sub(f"{start}.*{end}", lambda _: f"{start}\n{section}\n{end}", text, flags=re.S)
    readme.write_text(text)
