"""Seat a visitor at the campfire and redraw it.

The workflow passes ISSUE_TITLE and ISSUE_USER as environment variables.
"""
import json
import os
import random
import re
import sys
from pathlib import Path

from pixels import ANIMALS, Canvas, animal, campfire, document, tree

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "visitors.json"
# Seats closest to the fire fill first: three on each side, in two rows
SEATS = [(114, 70), (186, 70), (114, 44), (186, 44), (70, 70), (230, 70),
         (70, 44), (230, 44), (24, 70), (276, 70), (24, 44), (276, 44)]


def join(visitors, title, user):
    """Each person has one seat; joining again changes their animal."""
    match = re.fullmatch(r"join:\s*([a-z]+)", title.strip().lower())
    if not match or match[1] not in ANIMALS:
        raise ValueError("Unknown animal")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", user):
        raise ValueError("Unexpected username")
    return [v for v in visitors if v["user"] != user] + [{"user": user, "animal": match[1]}]


def draw(visitors):
    rng, c = random.Random(8), Canvas()
    c.rect(0, 0, 300, 82, "#1f2450").rect(0, 18, 300, 64, "#2f4a48")
    for x in range(-4, 300, 14):
        tree(night := Canvas(True), x, 24, blossom=False)
        c.px.update({p: v for p, v in night.px.items() if 0 <= p[0] < 300})
    for _ in range(55):
        c.rect(rng.randint(0, 297), rng.randint(28, 80), 2, 1, "#3b5a52")
    for _ in range(22):
        c.rect(rng.randint(0, 299), rng.randint(0, 7), 1, 1, "#fff5ec")
    parts = [c.svg()]
    for r in (66, 46, 27):
        parts.append(f'<ellipse cx="150" cy="58" rx="{r}" ry="{r * .36:.1f}" fill="#ffb35c" opacity=".13"/>')
    parts.append(f'<g transform="translate(-151 -114) scale(2)">{campfire(144, 90)}</g>')
    for i, (v, (x, y)) in enumerate(zip(reversed(visitors), SEATS)):
        name = v["user"] if len(v["user"]) <= 14 else v["user"][:13] + "…"
        parts.append(f'<g class="hop" style="animation-delay:-{i * .37:.2f}s">{animal(v["animal"], x - 6, y)}</g>'
                     f'<text x="{x}" y="{y + 7}" text-anchor="middle" font-family="Menlo,Consolas,monospace" '
                     f'font-size="5" font-weight="700" fill="#fff1d0">{name}</text>')
    return document(300, 82, f"Campfire with {len(visitors)} visitor{'s' * (len(visitors) != 1)} so far", parts)


if __name__ == "__main__":
    try:
        visitors = join(json.loads(DATA.read_text()), os.environ.get("ISSUE_TITLE", ""), os.environ.get("ISSUE_USER", ""))
    except ValueError as error:
        sys.exit(str(error))
    DATA.write_text(json.dumps(visitors, indent=2) + "\n")
    (ROOT / "assets" / "campfire.svg").write_text(draw(visitors))
