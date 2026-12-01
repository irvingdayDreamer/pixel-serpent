#!/usr/bin/env python3
"""Generate a self-contained SVG snake animation using Python's standard library."""
import argparse
import heapq
import itertools
import json
import math
from pathlib import Path
import random
import re

ROOT = Path(__file__).resolve().parent
COLS, ROWS, PITCH = 53, 7, 16
HOME = tuple((x, 3) for x in range(1, 6))
FONT = {
    "A": "01110/10001/10001/11111/10001/10001/10001",
    "B": "11110/10001/10001/11110/10001/10001/11110",
    "C": "01111/10000/10000/10000/10000/10000/01111",
    "D": "11110/10001/10001/10001/10001/10001/11110",
    "E": "11111/10000/10000/11110/10000/10000/11111",
    "F": "11111/10000/10000/11110/10000/10000/10000",
    "G": "01111/10000/10000/10111/10001/10001/01110",
    "H": "10001/10001/10001/11111/10001/10001/10001",
    "I": "11111/00100/00100/00100/00100/00100/11111",
    "J": "00111/00010/00010/00010/10010/10010/01100",
    "K": "10001/10010/10100/11000/10100/10010/10001",
    "L": "10000/10000/10000/10000/10000/10000/11111",
    "M": "10001/11011/10101/10101/10001/10001/10001",
    "N": "10001/11001/10101/10011/10001/10001/10001",
    "O": "01110/10001/10001/10001/10001/10001/01110",
    "P": "11110/10001/10001/11110/10000/10000/10000",
    "Q": "01110/10001/10001/10001/10101/10010/01101",
    "R": "11110/10001/10001/11110/10100/10010/10001",
    "S": "01111/10000/10000/01110/00001/00001/11110",
    "T": "11111/00100/00100/00100/00100/00100/00100",
    "U": "10001/10001/10001/10001/10001/10001/01110",
    "V": "10001/10001/10001/10001/10001/01010/00100",
    "W": "10001/10001/10001/10101/10101/11011/10001",
    "X": "10001/10001/01010/00100/01010/10001/10001",
    "Y": "10001/10001/01010/00100/00100/00100/00100",
    "Z": "11111/00001/00010/00100/01000/10000/11111",
    "0": "01110/10001/10011/10101/11001/10001/01110",
    "1": "00100/01100/00100/00100/00100/00100/01110",
    "2": "01110/10001/00001/00010/00100/01000/11111",
    "3": "11110/00001/00001/01110/00001/00001/11110",
    "4": "00010/00110/01010/10010/11111/00010/00010",
    "5": "11111/10000/10000/11110/00001/00001/11110",
    "6": "01110/10000/10000/11110/10001/10001/01110",
    "7": "11111/00001/00010/00100/01000/01000/01000",
    "8": "01110/10001/10001/01110/10001/10001/01110",
    "9": "01110/10001/10001/01111/00001/00001/01110",
    "-": "00000/00000/00000/11111/00000/00000/00000",
    "_": "00000/00000/00000/00000/00000/00000/11111",
    " ": "00000/00000/00000/00000/00000/00000/00000",
    "r": "00000/00000/10110/11000/10000/10000/10000",
    "e": "00000/00000/01110/10001/11111/10000/01110",
    "a": "00000/00000/01110/00001/01111/10001/01111",
    "m": "00000/00000/11010/10101/10101/10101/10101",
}


def load_config(path):
    config = json.loads(path.read_text(encoding="utf-8"))
    required = {"text", "seed", "density", "round_seconds", "background", "tiles",
                "snake", "text_gradient", "empty_tile", "grid_line"}
    if set(config) != required:
        raise ValueError("Config keys must be: " + ", ".join(sorted(required)))
    text = config["text"]
    if not isinstance(text, str) or not re.fullmatch(r"[A-Za-z0-9 _-]{1,9}", text) or not text.strip():
        raise ValueError("text must contain 1–9 letters, digits, spaces, hyphens or underscores")
    for key, low, high in [("density", .1, .85), ("round_seconds", 12, 180)]:
        value = config[key]
        if type(value) not in (int, float) or not math.isfinite(value) or not low <= value <= high:
            raise ValueError(f"{key} must be between {low} and {high}")
    if type(config["seed"]) is not int:
        raise ValueError("seed must be an integer")
    for key in ["background", "tiles", "snake", "text_gradient"]:
        colors = config[key]
        if not isinstance(colors, list) or not 2 <= len(colors) <= 8:
            raise ValueError(f"{key} must have 2–8 hex colors")
    if len(config["snake"]) != 5:
        raise ValueError("snake must have 5 colors, ordered head to tail")
    colors = [config["empty_tile"], config["grid_line"]]
    for key in ["background", "tiles", "snake", "text_gradient"]:
        colors.extend(config[key])
    if any(not isinstance(c, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", c) for c in colors):
        raise ValueError("Colors must use six-digit hex, for example #ff83ab")
    return config


def distance(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def neighbors(body):
    x, y = body[-1]
    candidates = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
    return [p for p in candidates if 0 <= p[0] < COLS and 0 <= p[1] < ROWS and p not in body]


def find_path(body, goal, rng, returning=False):
    sequence = itertools.count()
    queue = [(0, 0, next(sequence), body, [])]
    visited = {body: 0}
    while queue:
        _, cost, _, state, trail = heapq.heappop(queue)
        if cost != visited[state]:
            continue
        if (returning and state == HOME) or (not returning and state[-1] == goal):
            return trail
        candidates = neighbors(state)
        rng.shuffle(candidates)
        for point in candidates:
            after = state[1:] + (point,)
            new_cost = cost + 1
            if new_cost >= visited.get(after, math.inf):
                continue
            visited[after] = new_cost
            priority = new_cost + distance(point, goal) + rng.uniform(0, .9)
            heapq.heappush(queue, (priority, new_cost, next(sequence), after, trail + [point]))
    return None


def make_round(tiles, seed):
    rng = random.Random(seed)
    body = HOME
    route = [body[-1]]
    hits = {body[-1]: 0}
    remaining = set(tiles) - set(hits)
    while remaining:
        targets = sorted(sorted(remaining), key=lambda p: distance(body[-1], p) + rng.uniform(0, 5))
        for target in targets:
            steps = find_path(body, target, rng)
            if steps:
                break
        else:
            return None
        for point in steps:
            route.append(point)
            body = body[1:] + (point,)
            if point in remaining:
                remaining.remove(point)
                hits[point] = len(route) - 1
    last_meal = len(route) - 1
    steps = find_path(body, HOME[-1], rng, returning=True)
    if not steps:
        return None
    route.extend(steps)
    return route, hits, last_meal


def pixel_text(text):
    glyphs = [(FONT.get(c) or FONT[c.upper()]).split("/") for c in text]
    left = 32 + PITCH * ((COLS - (6 * len(text) - 1)) // 2)
    commands = []
    for i, glyph in enumerate(glyphs):
        for y, row in enumerate(glyph):
            for x, pixel in enumerate(row):
                if pixel == "1":
                    commands.append(f"M{left + PITCH * (6 * i + x)} {22 + PITCH * y}h13v13h-13z")
    return "".join(commands)


def gradient(name, colors):
    stops = "".join(f'<stop offset="{i / (len(colors) - 1):.4f}" stop-color="{color}"/>'
                    for i, color in enumerate(colors))
    return f'<linearGradient id="{name}" x1="0" x2="1" y1="0" y2="0">{stops}</linearGradient>'


def generate(config):
    rng = random.Random(config["seed"])
    tiles = {(x, y): rng.choice(config["tiles"])
             for x in range(COLS) for y in range(ROWS) if rng.random() < config["density"]}
    if not tiles:
        tiles[(26, 3)] = config["tiles"][-1]
    rounds = []
    for seed in range(config["seed"], config["seed"] + 100):
        result = make_round(tiles, seed)
        if result and len(result[0]) - result[2] > 20:
            rounds.append(result)
        if len(rounds) == 2:
            break
    if len(rounds) != 2:
        raise ValueError("Could not plan two routes. Try another seed.")
    path = rounds[0][0][:-1] + rounds[1][0][:-1]
    for i, point in enumerate(path):
        if distance(point, path[(i + 1) % len(path)]) != 1:
            raise ValueError("Route continuity check failed")
        if len({path[(i - lag) % len(path)] for lag in range(5)}) != 5:
            raise ValueError("Snake collision check failed")

    lap = config["round_seconds"]
    cycle = lap * 2
    def frames(name, prop, events):
        values = "".join(f"{100 * t / cycle:.7f}%{{{prop}:{value}}}" for t, value in events)
        return f"@keyframes {name}{{{values}}}"

    positions, reveal, restock = [], [], []
    tile_events = {point: [] for point in tiles}
    offset = 0
    for index, (route, hits, last_meal) in enumerate(rounds):
        start = index * lap
        opening, finish, home = start + .012 * lap, start + .83 * lap, start + .94 * lap
        end = start + lap
        positions.extend([(start, offset), (opening, offset), (finish, offset + last_meal),
                          (home, offset + len(route) - 1), (end, offset + len(route) - 1)])
        reveal.extend([(start, 0), (finish, 0), (finish + .032 * lap, 1),
                       (end - .024 * lap, 1), (end - .008 * lap, 0), (end, 0)])
        restock.extend([(start, 1), (end - .0082 * lap, 1), (end - .0081 * lap, 0),
                        (end - .008 * lap, 0), (end, 1)])
        for point in tiles:
            eaten = opening + (finish - opening) * hits[point] / last_meal
            tile_events[point].extend([(start, "visible"), (eaten, "hidden"),
                                       (end - .008 * lap, "visible"), (end, "visible")])
        offset += len(route) - 1

    coords = "M" + "L".join(f"{32 + PITCH * x} {22 + PITCH * y}" for x, y in path) + "Z"
    rules = [f'.snake{{offset-path:path("{coords}");offset-anchor:0px 0px;offset-rotate:0deg}}']
    for lag in range(5):
        base = (-lag) % len(path)
        events = [(t, f"{100 * (base + i) / len(path):.8f}%") for t, i in positions]
        rules.append(frames(f"s{lag}", "offset-distance", events))
        rules.append(f".s{lag}{{offset-distance:{100 * base / len(path):.8f}%;animation:s{lag} {cycle}s linear infinite}}")
    for i, events in enumerate(tile_events.values()):
        rules.append(frames(f"f{i}", "visibility", events))
    rules.extend([frames("reveal", "opacity", reveal), frames("restock", "opacity", restock),
                  f"#dream{{opacity:0;animation:reveal {cycle}s ease-in-out infinite}}",
                  f"#tiles{{animation:restock {cycle}s linear infinite}}",
                  "@media(prefers-reduced-motion:reduce){.snake,#tiles,#tiles rect,#dream{animation:none!important}#tiles{opacity:.16}#dream{opacity:1}}"])
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="908" height="164" viewBox="0 0 908 164" role="img" aria-labelledby="title">',
        f'<title id="title">Pixel Serpent — a simulated calendar clears to reveal {config["text"]}</title>',
        '<defs>', gradient("background", config["background"]), gradient("ink", config["text_gradient"]),
        f'<pattern id="grid" patternUnits="userSpaceOnUse" x="32" y="22" width="16" height="16"><rect x=".5" y=".5" width="12" height="12" rx="2" fill="{config["empty_tile"]}" fill-opacity=".46" stroke="{config["grid_line"]}" stroke-opacity=".15"/></pattern>',
        '</defs>', '<rect width="908" height="164" rx="13" fill="url(#background)"/>',
        '<rect x="32" y="22" width="845" height="109" fill="url(#grid)"/>',
        '<style><![CDATA[', *rules, ']]></style>', '<g id="tiles">',
    ]
    for i, ((x, y), color) in enumerate(tiles.items()):
        parts.append(f'<rect x="{32 + PITCH * x}" y="{22 + PITCH * y}" width="13" height="13" rx="2" fill="{color}" style="animation:f{i} {cycle}s steps(1,end) infinite"/>')
    parts.extend(['</g>', f'<path id="dream" aria-label="{config["text"]}" fill="url(#ink)" d="{pixel_text(config["text"])}"/>'])
    for lag in reversed(range(5)):
        parts.append(f'<g class="snake s{lag}"><rect width="13" height="13" rx="3" fill="{config["snake"][lag]}"/>')
        if lag == 0:
            parts.append(f'<path fill="{config["background"][0]}" d="M3 4h2v2H3zM8 4h2v2H8z"/>')
        parts.append('</g>')
    parts.append('</svg>')
    return "\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "config.json")
    parser.add_argument("--output", type=Path, default=ROOT / "assets" / "pixel-serpent.svg")
    args = parser.parse_args()
    try:
        svg = generate(load_config(args.config))
    except (ValueError, OSError) as error:
        parser.exit(2, f"Error: {error}\n")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(svg, encoding="utf-8")
    print(f"Generated {args.output}")


if __name__ == "__main__":
    main()
