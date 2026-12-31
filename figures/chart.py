"""Data graphics for the releases. Text and marks share one coordinate system."""

import csv
from functools import cache
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

INK = "#141a22"
GRAY = "#505965"
MUTED = "#7a8391"
GRID = "#e8ebee"
BLUE = "#1681f5"
WIDTH = 2000
HEIGHT = 1280
SCALE = 2
STYLES = {
    "astra": ("OpenAI", "#087f9d", "square"),
    "fable": ("Anthropic", "#bf542d", "circle"),
    "gemma": ("Google", "#418e50", 4),
    "llama": ("Meta", "#4465c4", 3),
    "qwen": ("Qwen", "#8751b4", 6),
}


def read(path):
    with path.open() as src:
        return list(csv.DictReader(src))


@cache
def face(size, weight):
    f = ImageFont.truetype(Path(__file__).parent / "fonts/Inter.ttf", size * SCALE)
    f.set_variation_by_axes([min(32, max(14, size // 2)), weight])
    return f


def px(*points):
    return tuple(round(v * SCALE) for v in points)


class Canvas:
    def __init__(self, height=HEIGHT):
        self.height = height
        self.image = Image.new("RGB", px(WIDTH, height), "white")
        self.d = ImageDraw.Draw(self.image)

    def text(self, x, y, text, size=28, color=INK, weight=420, align="l", limit=2000):
        f = face(size, weight)
        at = px(x, y)
        box = self.d.textbbox(at, text, font=f, anchor=align + "m")
        if (
            min(box[:2]) < 0
            or box[2] > WIDTH * SCALE
            or box[3] > self.height * SCALE
            or box[2] - box[0] > limit * SCALE
        ):
            raise ValueError(f"Chart label exceeds its bounds: {text} at {box}")
        self.d.text(at, text, font=f, fill=color, anchor=align + "m")
        return box[2] / SCALE

    def line(self, x1, y1, x2, y2, color=GRID, width=2):
        self.d.line(px(x1, y1, x2, y2), fill=color, width=round(SCALE * width))

    def rect(self, x1, y1, x2, y2, color):
        self.d.rectangle(px(x1, y1, x2, y2), fill=color)

    def mark(self, name, x, y, r=15):
        _, color, kind = STYLES[name]
        if kind == "circle":
            self.d.ellipse(px(x - r, y - r, x + r, y + r), fill=color)
        elif kind == "square":
            self.d.rounded_rectangle(px(x - r, y - r, x + r, y + r), radius=4 * SCALE, fill=color)
        else:
            radius = 1.28 * r if kind == 3 else 1.17 * r
            self.d.polygon(
                [
                    px(x + radius * sin(2 * pi * j / kind), y - radius * cos(2 * pi * j / kind))
                    for j in range(kind)
                ],
                fill=color,
            )

    def footer(self, note):
        self.text(68, self.height - 43, note, 24, MUTED, 420, limit=1430)
        self.text(1932, self.height - 43, "github.com/marco-trotta1/mosaic-eval", 23, GRAY, 510, "r", 445)

    def save(self, path):
        self.image.resize((WIDTH, self.height), Image.Resampling.LANCZOS).save(path, optimize=True)


class Plot(Canvas):
    left, right, top, bottom = 206, 1930, 211, 1096

    def __init__(self, title, *, names, metric, labels, ticks, bounds, note, xlabel="", legend=None):
        super().__init__()
        self.lo, self.hi = bounds
        self.text(68, 82, title, 60, INK, 730, limit=1870)
        x = 81
        for name in names:
            self.mark(name, x, 153, 12)
            x = self.text(x + 25, 153, (legend or {}).get(name, STYLES[name][0]), 28, GRAY, 435) + 63
        self.text(x - 14, 153, "Bars show 95% intervals", 28, GRAY)
        for t in ticks:
            y = self.y(t)
            self.line(self.left, y, self.right, y, "#bdc5cd" if t == 0 else GRID, 2.4 if t == 0 else 1.5)
            self.text(self.left - 25, y, f"{t:g}".replace("-", "−"), 26, MUTED, 425, "r")
        for x, description in labels:
            self.text(self.x(x), 1139, description, 27, GRAY, 460, "m")
        self.text(1068, 1190, xlabel, 26, GRAY, 570, "m")
        f = face(28, 565)
        box = f.getbbox(metric)
        layer = Image.new("L", (box[2] - box[0] + 8, box[3] - box[1] + 8))
        ImageDraw.Draw(layer).text((4 - box[0], 4 - box[1]), metric, font=f, fill=255)
        mask = layer.transpose(Image.Transpose.ROTATE_90)
        self.image.paste(GRAY, px(59, (self.bottom + self.top - mask.height / SCALE) / 2), mask)
        self.footer(note)

    def y(self, value):
        return self.bottom - (self.bottom - self.top) * (value - self.lo) / (self.hi - self.lo)

    def x(self, position):
        return self.left + (self.right - self.left) * position

    def dot(self, name, position, estimate, label="", *, left=False, r=15, shift=0):
        value, lo, hi = estimate
        if not self.lo <= lo <= hi <= self.hi:
            raise ValueError(f"Bounds exclude {name} {estimate}")
        x = self.x(position)
        y = self.y(value)
        color = STYLES[name][1]
        light = "#" + "".join(
            f"{round(0.38 * int(color[i : i + 2], 16) + 0.62 * 255):02x}" for i in (1, 3, 5)
        )
        self.line(x, self.y(lo), x, self.y(hi), light, 5)
        for end in (lo, hi):
            self.line(x - 13, self.y(end), x + 13, self.y(end), light, 5)
        self.mark(name, x, y, r)
        if label:
            self.text(x - 28 if left else x + 28, y + shift, label, 30, INK, 615, "r" if left else "l")


def matrix(path, *, title, models, sections, note, focus=0):
    """Each row gives label, unit, rendered cells, and optional exact numeric marks for highlighting."""
    count = sum(len(rows) for _, rows in sections)
    height = 221 + count * 67 + 87
    c = Canvas(height)
    start = 745
    step = (1942 - start) / len(models)
    c.text(58, 65, title, 52, INK, 715, limit=1870)
    c.text(276, 162, "Benchmark", 31, INK, 680)
    c.rect(start + focus * step, 111, start + (focus + 1) * step, 220, "#eaf3ff")
    for i, name in enumerate(models):
        text = name.split("|")
        for j, word in enumerate(text):
            c.text(
                start + step * (i + 0.5),
                165 + 33 * (j - (len(text) - 1) / 2),
                word,
                29,
                "#105baa" if i == focus else INK,
                680,
                "m",
                step - 12,
            )
    y = 221
    for category, rows in sections:
        c.text(58, y + 34, category, 25, MUTED, 430, limit=204)
        for j, (label, unit, cells, values) in enumerate(rows):
            c.text(276, y + 34, label, 26, INK, 465, limit=330)
            c.text(start - 22, y + 34, unit, 21, MUTED, 435, "r", 145)
            for i, cell in enumerate(cells):
                x = start + i * step
                win = values is not None and values[i] == max(values)
                if i == focus or win:
                    color = ("#abd1f8" if win else "#deedfd") if i == focus else "#ecf0f4"
                    c.rect(x, y, x + step, y + 67, color)
                c.text(x + step / 2, y + 34, cell, 26, INK, 690 if win else 450, "m", step - 9)
            c.line(57 if not j else 263, y, 1942, y, "#bfc9d0" if not j else GRID, 1.8 if not j else 1.3)
            y += 67
    c.line(57, y, 1942, y, "#bfc9d0")
    c.d.rectangle(
        px(start + focus * step, 111, start + (focus + 1) * step, y), outline=BLUE, width=3 * SCALE
    )
    c.footer(note)
    c.save(path)
