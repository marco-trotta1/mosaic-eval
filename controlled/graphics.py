"""Render the shareable charts from the scored tables. No inference or network access."""

import csv
from functools import cache
from pathlib import Path

from matplotlib import get_data_path
from PIL import Image, ImageColor, ImageDraw, ImageFont

from mosaic.tasks import Task, generate
from .analysis import NAMES

PAPER, INK = "#f8f6ee", "#102e32"
TEAL, MINT, RUST, PEACH = "#006e63", "#61e6bc", "#b54522", "#ff996a"
FONTS = Path(get_data_path()) / "fonts/ttf"
SANS, BOLD, MONO, TITLE = "DejaVuSans", "DejaVuSans-Bold", "DejaVuSansMono", "STIXGeneralBol"
REPO = "https://github.com/marco-trotta1/mosaic-eval"
URL = REPO + "/tree/v0.3.0/results/controlled"


@cache
def font(face, size):
    return ImageFont.truetype(FONTS / (face + ".ttf"), size)


def rows(folder, name):
    with (folder / (name + ".csv")).open() as src:
        return list(csv.DictReader(src))


def sign(n):
    return f"{float(n):+.1f}".replace("-", "−")


class Chart:
    def __init__(self, index, section, title, sub, *, dark=False):
        self.bg, self.ink = (INK, PAPER) if dark else (PAPER, INK)
        self.soft, self.grid = ("#b4cac7", "#385356") if dark else ("#4f6768", "#cbd5cd")
        self.green, self.orange = (MINT, PEACH) if dark else (TEAL, RUST)
        self.image = Image.new("RGB", (1600, 900), self.bg)
        self.d = ImageDraw.Draw(self.image)
        for i, color in enumerate([self.green, self.orange, self.ink, self.green]):
            x, y = 72 + 21*(i % 2), 48 + 21*(i // 2)
            self.d.rectangle((x, y, x+16, y+16), fill=color)
        self.text(126, 68, "Mosaic Eval", 34, BOLD)
        self.text(1528, 68, f"{section.upper()}     /     {index:02}   OF   08", 26, MONO, self.soft, "r")
        self.rule(111)
        self.text(70, 176, title, 75, TITLE)
        self.text(73, 250, sub, 33, SANS, self.soft)
        self.rule(805)
        self.text(72, 849, "github.com/marco-trotta1/mosaic-eval", 25, MONO, self.soft)
        self.text(1528, 849, "v0.3.0     /     RELAY  ·  MEET  ·  BOOK", 24, MONO, self.soft, "r")

    def text(self, x, y, s, size, face=SANS, color=None, align="l"):
        f = font(face, size)
        box = self.d.textbbox((x, y), s, font=f, anchor=align+"m")
        if box[0] < 36 or box[2] > 1564 or box[1] < 10 or box[3] > 890:
            raise ValueError(f"Text outside the chart margin: {s}")
        self.d.text((x, y), s, fill=color or self.ink, font=f, anchor=align+"m")

    def rule(self, y, x=72, end=1528):
        self.d.line((x, y, end, y), fill=self.grid, width=2)

    def label(self, x, y, s, align="l"):
        self.text(x, y, s.upper(), 25, MONO, self.soft, align)

    def dot(self, x, y, color, r=12):
        self.d.ellipse((x-r, y-r, x+r, y+r), fill=color)

    def save(self, folder, name):
        self.image.save(folder / (name+".png"), optimize=True)


def effects(out, data):
    c = Chart(1, "Peer effect", "How much does sharing help?",
              "Eight workers. Live minus silent in percentage points. Whiskers show 95% intervals.", dark=True)
    c.label(72, 335, "Model")
    c.label(1528, 335, "Gain    [95% CI]", "r")

    def x(number):
        return 533 + 7.28*float(number)

    for tick in (0, 20, 40, 60, 80):
        c.d.line((x(tick), 365, x(tick), 753), fill=c.soft if not tick else c.grid, width=2)
        c.label(x(tick), 335, str(tick), "m")
    for i, r in enumerate(sorted(data, key=lambda r: -float(r["peer_pp"]))):
        y, color = 401+78*i, c.green if r["model"] in NAMES[:2] else c.orange
        c.text(72, y, r["model"], 35, BOLD)
        lo, hi = x(r["low"]), x(r["high"])
        c.d.line((lo, y, hi, y), fill=color, width=6)
        for end in (lo, hi):
            c.d.line((end, y-12, end, y+12), fill=color, width=4)
        c.dot(x(r["peer_pp"]), y, color, 14)
        c.text(1280, y, sign(r["peer_pp"]), 39, BOLD, color, "r")
        ci = f"[{float(r['low']):.1f}, {float(r['high']):.1f}]".replace("-", "−")
        c.text(1528, y, ci, 28, MONO, c.ink, "r")
    c.label(72, 772, "16 paired seeds  /  10,000 bootstrap draws  /  cutoff at 256 reported reasoning tokens")
    c.save(out, "01-peer-effect")


def boards(out, data):
    a, b = (round(float(r["live_pct"])*3.84) for r in data[:2])
    c = Chart(2, "The controls", f"Astra earned {a} live units. Fable earned {b}.",
              "Each team of eight can earn 384 units per condition across 16 paired seeds.")
    for x, title, desc, color in [(72, "Model", "Same private cards", c.ink), (648, "Silent", "Own message", c.soft),
                                  (1015, "Live", "Team messages", c.green), (1380, "Guided", "Correct board", c.orange)]:
        align = "l" if x == 72 else "m"
        c.text(x, 334, title, 40, BOLD, color, align)
        c.text(x, 379, desc, 27, SANS, c.soft, align)
    for i, r in enumerate(data):
        y = 447+i*73
        c.rule(y-37)
        c.text(72, y, r["model"], 34, BOLD)
        for x, key, color in [(648, "silent", c.soft), (1015, "live", c.green), (1380, "guided", c.orange)]:
            value = float(r[key+"_pct"])
            c.d.rectangle((x-141, y-10, x-30, y+10), fill=c.grid)
            if value > 0:
                c.d.rectangle((x-141, y-10, x-141+1.11*value, y+10), fill=color)
            c.text(x+137, y, f"{value:.1f}%", 33, BOLD, color, "r")
    c.save(out, "02-boards")


def games(out, stats):
    c = Chart(3, "Task breakdown", "Where did sharing help or hurt?",
              "Live minus silent in percentage points. Each game has 16 seeds and eight workers.")
    for x, game, desc in [(600, "Relay", "Translate a code"), (974, "Meet", "Agree on one site"), (1348, "Book", "Avoid collisions")]:
        c.text(x, 335, game, 43, BOLD, c.ink, "m")
        c.text(x, 385, desc, 29, SANS, c.soft, "m")
    for i, name in enumerate(NAMES):
        y = 451 + i*73
        c.text(72, y, name, 34, BOLD)
        for j, game in enumerate(Task):
            x = 600 + 374*j
            v = stats[name, game, "8", "peer_pp"]
            color = c.green if v >= 0 else c.orange
            alpha = .08 + .92*abs(v)/100
            fill = tuple(round(a + (b-a)*alpha) for a, b in zip(ImageColor.getrgb(c.bg), ImageColor.getrgb(color)))
            c.d.rectangle((x-177, y-33, x+177, y+33), fill=fill)
            c.text(x, y, sign(v), 39, BOLD, PAPER if abs(v)>54 else c.ink, "m")
    c.save(out, "03-games")


def book(out, trials):
    example = {t["channel"]: t for t in trials if t["model"] == NAMES[1] and t["task"] == "book"
               and t["size"] == "8" and t["seed"] == "1103"}
    live, guided = example["live"], example["guided"]
    c = Chart(4, "One recorded trial", "Two collisions cost four bookings." if live["actions"]=="EBECACGH"
              else "How many bookings survive?",
              "Claude Fable 5.2  ·  Book  ·  Seed 1103. Each worker chooses one of two slots.", dark=True)
    cards = generate(task=Task.BOOK, seed=1103).cards
    for y, title in [(337, "Worker"), (408, "Allowed slots"), (520, "Live choices"), (648, "Guided choices")]:
        c.text(72, y, title, 34, BOLD if y>440 else SANS, c.ink if y>440 else c.soft)
    c.rule(457)
    c.label(1460, 409, "Units", "m")
    for i, card in enumerate(cards):
        x = 460+i*117
        c.text(x, 337, f"{i+1:02}", 28, MONO, c.soft, "m")
        c.text(x, 408, "/".join(card), 32, MONO, c.ink, "m")
        for y, trial in [(520, live), (648, guided)]:
            color = c.green if trial["earned"][i]=="1" else c.orange
            c.d.rectangle((x-48, y-44, x+48, y+44), fill=color)
            c.text(x, y, trial["actions"][i], 50, BOLD, c.bg, "m")
    for y, trial, color in [(520, live, c.orange), (648, guided, c.green)]:
        c.text(1460, y, trial["units"]+"/8", 55, BOLD, color, "m")
    same = live["actions"] == "EBECACGH" and guided["units"] == "8"
    note = "Workers 1 and 3 both take E. Workers 4 and 6 both take C. A supplied plan fills all eight slots."
    c.text(72, 753, note if same else "Green choices earn one unit. A duplicate or an invalid choice earns zero.", 30)
    c.save(out, "04-book")
    return live, guided


def scale(out, stats):
    c = Chart(5, "Team size", "What happens as teams grow?",
              "Live output as a share of available units. Each point covers 3 games and 16 seeds.")
    short = ["GPT-6.3 Astra", "Fable 5.2", "Llama 3.2 3B", "Gemma 3 12B", "Qwen3 14B"]
    for i, name in enumerate(NAMES):
        left = 151+i*285
        color = c.green if i<2 else c.orange
        c.text(left+103, 335, short[i], 29, BOLD, c.ink, "m")
        for v in (0, 50, 100):
            y = 662-2.46*v
            c.rule(y, left-12, left+221)
            if i==0:
                c.text(116, y, f"{v}%", 24, MONO, c.soft, "r")
        points = []
        for j, size in enumerate(("1", "2", "4", "8")):
            value = stats[name, "all", size, "live_pct"]
            x, y = left+69*j, 662-2.46*value
            points.append((x, y))
            c.text(x, 703, size, 28, MONO, c.soft, "m")
            c.text(x, y-33, f"{value:.0f}", 26, BOLD, color, "m")
        c.d.line(points, fill=color, width=6)
        for x, y in points:
            c.dot(x, y, color, 9)
    c.label(800, 766, "Workers per team   /   All panels use the same 0 to 100% scale", "m")
    c.save(out, "05-team-size")


def budget(out, limits):
    c = Chart(6, "Reasoning control", "Which answers count?",
              "Live output at six cutoffs for reported reasoning tokens. Both models use low effort.", dark=True)
    for i, name in enumerate(NAMES[:2]):
        color = c.green if i == 0 else c.orange
        start = 175+i*757
        c.text(start+251, 326, name, 37, BOLD, color, "m")
        for v in (0, 50, 100):
            y = 648 - 2.45*v
            c.rule(y, start-18, start+540)
            c.text(start-36, y, f"{v}%", 24, MONO, c.soft, "r")
        points = []
        for j, key in enumerate(("0", "32", "128", "256", "512", "all")):
            x = start+104*j
            v = float(limits[name, key]["live_pct"])
            y = 648 - 2.45*v
            if key == "256":
                c.d.line((x, 392, x, 656), fill=c.soft, width=2)
            points.append((x, y))
            c.text(x, y-31, f"{v:.1f}", 26, BOLD, color, "m")
            c.text(x, 693, key if key!="all" else "None", 27, MONO, c.ink if key=="256" else c.soft, "m")
        c.d.line(points, fill=color, width=5)
        for j, (x, y) in enumerate(points):
            if j==3:
                c.dot(x, y, c.bg, 18)
            c.dot(x, y, color, 12 if j==3 else 8)
    c.text(800, 762, "16 seeds  ·  8 workers  ·  The 256-token cutoff applies after generation. Provider compute can differ.", 27, SANS, c.ink, "m")
    c.save(out, "06-budget")


def format_check(out, earlier):
    c = Chart(7, "Pilot audit", "One parser changed a 26-unit gap to one.",
              "Eight workers on the first four seeds. The bars count live units out of 96.")
    for i, (title, field) in enumerate([("Original strict rule", "old_live"), ("Read the first line", "old_first_line"),
                                        ("Fresh JSON run", "new_live")]):
        y = 344 + i*137
        c.text(72, y+27, title, 36, BOLD)
        for j, r in enumerate(earlier[:2]):
            line = y+53*j
            v = int(r[field])
            color = c.green if j==0 else c.orange
            c.text(795, line, r["model"], 30, BOLD, color, "r")
            c.d.rectangle((829, line-16, 1405, line+16), fill=c.grid)
            c.d.rectangle((829, line-16, 829+6*v, line+16), fill=color)
            c.text(1513, line, str(v), 39, BOLD, color, "r")
    c.text(72, 735, "The first two rows score the same replies. The third uses new calls with a common schema", 30, SANS, c.soft)
    c.text(72, 774, "and a reasoning cutoff. Several settings changed together.", 30, SANS, c.soft)
    c.save(out, "07-format")


def head_to_head(out, seeds, gap):
    c = Chart(8, "Paired comparison", "How often did each team gain more?",
              "GPT-6.3 Astra minus Claude Fable 5.2 on the peer effect. Eight workers, in points.", dark=True)
    diff = []
    for seed in dict.fromkeys(r["seed"] for r in seeds):
        a, b = [int(r["live_units"])-int(r["silent_units"]) for r in seeds
                if r["seed"]==seed and r["model"] in NAMES[:2]]
        diff.append((seed, 100*(a-b)/24))
    y0 = 492
    scale_y = 107 / max(1, max(abs(d) for _, d in diff))
    c.rule(y0)
    c.text(72, 314, "Astra gains more", 28, BOLD, c.green)
    c.text(1528, 663, "Fable gains more", 28, BOLD, c.orange, "r")
    for i, (seed, d) in enumerate(diff):
        x = 121+90.6*i
        color = c.green if d>0 else c.orange if d<0 else c.soft
        y = y0-scale_y*d
        c.d.rectangle((x-25, min(y0, y), x+25, max(y, y0)+1), fill=color)
        c.text(x, y+(-25 if d>=0 else 25), sign(d) if d else "0", 24, BOLD, color, "m")
        c.text(x, 707, seed, 25, MONO, c.soft, "m")
    c.text(800, 767, f"Astra wins {gap['wins']}   /   Ties {gap['ties']}   /   Fable wins {gap['losses']}"
           f"    ·    Gap {sign(gap['gap_pp'])} pp   /   95% CI [{float(gap['low']):.1f}, {float(gap['high']):.1f}]",
           29, BOLD, c.ink, "m")
    c.save(out, "08-seeds")


def thread(out, *, data, stats, limits, prior, gap, booking):
    a, b = data[:2]
    live, guided = booking
    points = [round(float(r["live_pct"])*3.84) for r in (a,b)]
    pages = [
        (f"GPT-6.3 Astra scored {points[0]}/384. Claude Fable 5.2 scored {points[1]}/384. How much came from sharing information? "
         f"I ran five models on 16 paired seeds. With eight workers, sharing helped Astra by {float(a['peer_pp']):.1f} "
         f"percentage points and Fable by {float(b['peer_pp']):.1f}.",
         "Live minus silent, in points with 95% bootstrap intervals. " + " ".join(
             f"{r['model']} {sign(r['peer_pp'])} [{float(r['low']):.1f}, {float(r['high']):.1f}]." for r in data)),
        ("A model can show a big gain because its team struggles in silence. So I gave each team the same private cards three times. "
         "Workers saw their own message, all peer messages, or a correct board.",
         "Eight workers, 384 units per board. Silent, live and guided percentages. " + " ".join(
             r["model"]+" "+", ".join(f"{float(r[k+'_pct']):.1f}" for k in ("silent", "live", "guided"))+"." for r in data)),
        (f"Qwen’s gain from sharing was {sign(stats[NAMES[4],'relay','8','peer_pp'])} points in Relay, where workers translate a teammate’s code. "
         f"In Book, workers compete for slots. Qwen’s change was {sign(stats[NAMES[4],'book','8','peer_pp'])} points. "
         "A single average hides that difference.",
         "Live minus silent output in percentage points for Relay, Meet and Book. " + " ".join(
             name+" "+", ".join(sign(stats[name,t,"8","peer_pp"]) for t in Task)+"." for name in NAMES)),
        (f"Here is one Fable team on Book. Two workers choosing the same slot both lose credit. "
         f"The team earned {live['units']}/8 with its own proposals and {guided['units']}/8 with a supplied plan on the same cards.",
         f"Book, seed 1103. The live choices {' '.join(live['actions'])} score {live['units']}. "
         f"The guided choices {' '.join(guided['actions'])} score {guided['units']}."),
        ("Adding workers changes the task. A solo worker in Meet only has to honor one veto. "
         "Eight workers must honor everyone’s vetoes and choose the same site. These curves track the fraction of available points earned.",
         "Mean live output percentages at one, two, four and eight workers. " + " ".join(
             name+" "+", ".join(f"{stats[name,'all',s,'live_pct']:.1f}" for s in ("1","2","4","8"))+"." for name in NAMES)),
        ("Both hosted clients used low reasoning effort. I withheld messages and actions above 256 reported reasoning tokens. "
         "I also checked five other cutoffs. The clients report usage after generation, so compute can still differ.",
         "Eight-worker live percentages at 0, 32, 128, 256, 512 and no cutoff. " + " ".join(
             name+" "+", ".join(f"{float(limits[name,k]['live_pct']):.1f}" for k in ("0","32","128","256","512","all"))+"."
             for name in NAMES[:2])),
        ("The four-seed pilot taught me to check the parser. Reading the first line shrank a 26-unit gap to one on the same replies. "
         "The new run uses the same one-field JSON schema for all five models.",
         "Eight workers on the first four seeds. Strict, first-line and fresh JSON live units out of 96. " + " ".join(
             f"{r['model']} {r['old_live']}, {r['old_first_line']}, {r['new_live']}." for r in prior[:2])),
        (f"Astra gained more from sharing on {gap['wins']} seeds. Fable gained more on {gap['losses']}. They tied on {gap['ties']}. "
         f"The mean gap was {sign(gap['gap_pp'])} pp. The 95% interval runs from {float(gap['low']):.2f} to {float(gap['high']):.2f}. "
         f"Prompts, answers, tables and code are public. {URL}",
         f"Astra minus Fable on the peer effect. Each bar represents one of 16 seeds. "
         f"The mean is {sign(gap['gap_pp'])} points with a paired 95% interval from {float(gap['low']):.1f} to {float(gap['high']):.1f}."),
    ]
    text = ["# Mosaic Eval · Eight graphics for X", "", f"[Results and raw answers]({URL}) · [Code]({REPO})", "",
            "Use each PNG with the draft below it. The second paragraph supplies the image description.", ""]
    for i, (caption, alt) in enumerate(pages, 1):
        path, = out.glob(f"{i:02}-*.png")
        if len(caption)>280:
            raise ValueError("Shorten the draft for "+path.name)
        text.extend([f"## {i} · [{path.name}]({path.name})", "", f"![{alt}]({path.name})", "",
                     caption, "", f"**Alt text** · {alt}", ""])
    (out / "thread.md").write_text("\n".join(text))


def render(folder):
    out = folder / "social"
    out.mkdir(exist_ok=True)
    data = rows(folder, "summary")
    stats = {(r["model"], r["task"], r["size"], r["metric"]): float(r["estimate"]) for r in rows(folder, "estimates")}
    limits = {(r["model"], r["budget"]): r for r in rows(folder, "budgets")}
    gap = rows(folder, "contrasts")[0]
    prior = rows(folder, "previous")
    effects(out, data)
    boards(out, data)
    games(out, stats)
    booking = book(out, rows(folder, "trials"))
    scale(out, stats)
    budget(out, limits)
    format_check(out, prior)
    head_to_head(out, rows(folder, "per-seed"), gap)
    thread(out, data=data, stats=stats, limits=limits, prior=prior, gap=gap, booking=booking)
