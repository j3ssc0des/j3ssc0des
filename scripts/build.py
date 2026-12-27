"""Redraw the village and update README.md from projects.json and tools.json. Run: python3 scripts/build.py"""
import json
import random
import re
from html import escape
from pathlib import Path

from campfire import draw as draw_campfire
from inventory import draw as draw_tool
from pixels import ANIMALS, Canvas, animal, bush, campfire, cherry, document, fence, house, pine, smoke
from scenes import cottage, frog_pond, hop, moon, mushroom_wood, sky, skyline

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SCENES = {"skyline": skyline}
EMPTY = [("frog pond", frog_pond), ("mushroom wood", mushroom_wood)]
ENVELOPE = ["WWWWWWWWWWWW", "WSWWWWWWWWSW", "WWSWWWWWWSWW", "WWWSWWWWSWWW", "WWWWSRRSWWWW", "WWWWWRRWWWWW", "WWWWWWWWWWWW", "WWWWWWWWWWWW"]


def banner():
    """One 410-wide scene, cut into the picture and two clickable signs."""
    rng, c = random.Random(5), Canvas()
    sky(c, 410, 80, ["#2b2148", "#4a2f5c", "#8a4f74", "#c97f95", "#f0b3b0"])
    for _ in range(60):
        x, y = rng.randint(1, 408), rng.randint(23, 48)
        if not (10 < x < 210 and 25 < y < 45):  # keep stars off the title
            c.rect(x, y, 1, 1, "#fff5ec")
    moon(c, 243, 33, 7)
    for x in range(410):  # hills
        c.rect(x, 62 - abs((x + 35) % 120 - 60) // 5, 1, 40, "#8f5f7c")
        c.rect(x, 68 - abs((x + 80) % 150 - 75) // 7, 1, 40, "#4d6b5c")
    c.rect(0, 74, 410, 26, "#3f7455")
    for _ in range(80):
        c.rect(rng.randint(0, 407), rng.randint(76, 98), 2, 1, "#356548")
    c.rect(0, 87, 410, 6, "#a58a6a")
    for x, h in ((-3, 26), (8, 20), (166, 24), (236, 22), (289, 20)):
        pine(c, x, 80, h)
    bush(c, 24, 82)
    cherry(c, 112, 86)
    fence(c, 40, 84, 66)
    chimneys = [house(c, 190, 84, 40, 20, "#b5574b"), house(c, 247, 84, 38, 22, "#4f7f98")]
    for _ in range(26):
        c.rect(rng.randint(4, 290), rng.randint(94, 98), 2, 2, rng.choice(["#f2b8c0", "#ffe07a", "#bcd7f5", "#fff5ec"]))
    for x, label in ((300, "LINKEDIN"), (355, "EMAIL")):
        c.rect(x + 9, 75, 3, 12, "#7c4c35").rect(x + 43, 75, 3, 12, "#7c4c35")
        c.rect(x + 1, 35, 53, 40, "#4a2f25").rect(x + 2, 36, 51, 38, "#ffdf80").rect(x + 3, 37, 49, 36, "#7c4c35")
        if label == "LINKEDIN":
            c.rect(x + 18, 40, 19, 18, "#2f7fc1").text("IN", x + 27, 46, "#ffffff", center=True)
        else:
            for ey, row in enumerate(ENVELOPE):
                for ex, ch in enumerate(row):
                    c.rect(x + 16 + ex * 2, 41 + ey * 2, 2, 2, {"W": "#fff8e6", "R": "#e8605a", "S": "#b9a88f"}[ch])
        c.text(label, x + 27, 62, "#fff8e6", center=True)
    c.text("JESSIE'S VILLAGE", 15, 29, "#1c1838", 2).text("JESSIE'S VILLAGE", 14, 28, "#fff1d0", 2)

    extras = [*[smoke(*xy) for xy in chimneys], campfire(66, 97),
              hop(animal("cat", 48, 97)), hop(animal("bunny", 84, 97)), hop(animal("duck", 262, 97))]
    return {
        "banner": document(300, 100, "Jessie's Village: a cozy pixel-art village at night", [crop(c, 0, 300), *extras], 22),
        "banner-linkedin": document(55, 100, "Find me on LinkedIn", [crop(c, 300, 355)], 22, 300),
        "banner-email": document(55, 100, "Email me", [crop(c, 355, 410)], 22, 355),
    }


def crop(c, left, right):
    """Only the pixels visible in one slice, as SVG."""
    part = Canvas()
    part.px = {p: color for p, color in c.px.items() if left <= p[0] < right and p[1] >= 22}
    return part.svg()


def place(project):
    if len(project["label"]) > 14:
        raise SystemExit(f'Label "{project["label"]}" is too long for its sign (14 characters at most)')
    if "scene" in project:
        parts = SCENES[project["scene"]](project["label"])
    else:
        parts = cottage(project["label"], project["roof"], project["icon"])
    return document(90, 90, escape(project["name"]), parts)


def slot(kind, frame):
    c = Canvas().rect(0, 0, 24, 24, "#3a2230").rect(1, 1, 22, 22, frame).rect(3, 3, 18, 18, "#7d4d62")
    return document(24, 24, f"Sign as a {kind}", [c.svg(), hop(animal(kind, 6, 18))])


def pictures(items):
    return "\n".join(['<p align="center">', *items, "</p>"])


if __name__ == "__main__":
    projects = json.loads((ROOT / "projects.json").read_text())
    tools = json.loads((ROOT / "tools.json").read_text())
    for pattern in ("place-*.svg", "tool-*.svg"):
        for old in ASSETS.glob(pattern):
            old.unlink()
    for name, art in banner().items():
        (ASSETS / f"{name}.svg").write_text(art)

    places = []
    for i, p in enumerate(projects, 1):
        (ASSETS / f"place-{i}.svg").write_text(place(p))
        places.append(f'<a href="{escape(p["url"])}"><img src="assets/place-{i}.svg" width="150" alt="Visit {escape(p["name"])}"></a>')
    # Fill the row of three with different "soon" scenes; a full row gets none
    for i, (name, scene) in enumerate(EMPTY[:-len(projects) % 3], 1):
        (ASSETS / f"place-soon-{i}.svg").write_text(document(90, 90, f"Coming soon: {name}", scene()))
        places.append(f'<img src="assets/place-soon-{i}.svg" width="150" alt="Coming soon: a new project at the {name}">')

    slots = []
    for i, tool in enumerate(tools, 1):
        if len(tool["name"]) > 11:
            raise SystemExit(f'"{tool["name"]}" is too long for its slot (11 characters at most)')
        (ASSETS / f"tool-{i}.svg").write_text(draw_tool(tool))
        slots.append(f'<img src="assets/tool-{i}.svg" width="76" alt="{escape(tool["name"])}">')

    for kind, frame in zip(ANIMALS, ("#e9a9b8",) * 4):
        (ASSETS / f"join-{kind}.svg").write_text(slot(kind, frame))
    (ASSETS / "campfire.svg").write_text(draw_campfire(json.loads((ROOT / "visitors.json").read_text())))

    readme = ROOT / "README.md"
    text = readme.read_text()
    for name, items in {"projects": places, "tools": slots}.items():
        start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
        text = re.sub(f"{start}.*{end}", lambda _: f"{start}\n{pictures(items)}\n{end}", text, flags=re.S)
    readme.write_text(text)
