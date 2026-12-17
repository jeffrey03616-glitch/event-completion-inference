"""Render the historical Group A comparison, using only the Python standard library."""

import argparse
import csv
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "historical.csv"
OUTPUT = ROOT / "figures" / "group-a.svg"
LABELS = ("False", "Unknown", "True")
COLORS = {"BASE": "#61718a", "STOP": "#006e64"}
INK, MUTED, RULE = "#162e45", "#465c70", "#dce4e9"


def counts():
    """Require one valid label for each historical Group A presentation."""
    expected = {
        (run, arm, f"A_{i:03d}")
        for run in ("R3.1", "R3.2", "R5.1", "R5.2")
        for arm in COLORS
        for i in range(1, 101)
    }
    totals = Counter()
    with SOURCE.open(encoding="utf-8", newline="") as handle:
        for r in csv.DictReader(handle):
            if not r["item_id"].startswith("A_"):
                continue
            key = r["run"], r["arm"], r["item_id"]
            if key not in expected or r["answer"] not in LABELS or r["target"] != "False":
                raise ValueError(f"Unexpected, invalid or duplicate Group A record {key}")
            expected.remove(key)
            totals[r["arm"], r["answer"]] += 1
    if expected:
        raise ValueError(f"Missing {len(expected)} Group A judgments")
    return totals


def render(totals):
    title = "Distribution of answers by prompt"
    if (totals["STOP", "False"] > totals["BASE", "False"]
            and totals["STOP", "True"] == totals["BASE", "True"]):
        rise = totals["STOP", "False"] - totals["BASE", "False"]
        same = totals["STOP", "True"]
        title = f"False answers rose by {rise}. True answers stayed at {same}."
    description = " ".join(
        f'{arm} had ' + ", ".join(f"{totals[arm, label]} {label}" for label in LABELS) + "."
        for arm in COLORS
    )
    note = "Each prompt covers 400 judgments on the same 100 items, with two orders in each of two rounds."
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 526" '
        'width="1000" height="526" role="img" aria-labelledby="title desc">',
        f'<title id="title">Group A. {escape(title)}</title>',
        f'<desc id="desc">{escape(description)} {escape(note)}</desc>',
        '<rect width="1000" height="526" fill="#ffffff"/>',
        '<g font-family="Arial, Helvetica, sans-serif">',
    ]

    def text(x, y, value, size=18, weight=400, color=INK, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{color}" text-anchor="{anchor}">{escape(value)}</text>')

    text(35, 38, "GROUP A   /   INTERRUPTED ACCOMPLISHMENTS", 16, 700, COLORS["STOP"])
    text(35, 81, title, 31, 700)
    text(35, 130, "Answer", 16, 700, MUTED)
    text(225, 130, "Prompt", 16, 700, MUTED, "end")
    text(850, 130, "Count", 16, 700, MUTED, "end")
    text(965, 130, "Share", 16, 700, MUTED, "end")

    start, width = 258, 496
    for pct in range(0, 101, 25):
        x = start + width * pct // 100
        text(x, 130, f"{pct}%", 16, 400, MUTED, "middle")
        svg.append(f'<path d="M{x} 145 V466" stroke="{RULE}"/>')
    for index, label in enumerate(LABELS):
        y = 145 + index * 107
        svg.append(f'<path d="M35 {y} H965" stroke="{RULE}"/>')
        text(35, y + 47, label, 23, 700)
        delta = totals["STOP", label] - totals["BASE", label]
        change = f"{delta:+d}".replace("-", "−") if delta else "0"
        text(35, y + 75, f"Net {change}", 17, 400, MUTED)
        for row, (arm, color) in enumerate(COLORS.items()):
            n = totals[arm, label]
            top = y + 23 + row * 37
            text(225, top + 18, arm, 16, 700, color, "end")
            svg.append(f'<rect x="{start}" y="{top}" width="{width*n/400:.2f}" '
                       f'height="24" fill="{color}"/>')
            text(850, top + 19, str(n), 21, 700, INK, "end")
            text(965, top + 19, f"{n/400:.2%}", 20, 400, MUTED, "end")

    svg.append(f'<path d="M35 466 H965" stroke="{RULE}"/>')
    text(35, 500, note, 17, 400, MUTED)
    return "\n".join(svg + ["</g>", "</svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the saved SVG without writing")
    args = parser.parse_args()
    image = render(counts()).encode("utf-8")
    if args.check:
        if not OUTPUT.is_file() or OUTPUT.read_bytes() != image:
            raise SystemExit("Missing or stale figure. Run python3 scripts/figure.py")
        print("Verified figures/group-a.svg")
    else:
        OUTPUT.parent.mkdir(exist_ok=True)
        OUTPUT.write_bytes(image)
        print("Generated figures/group-a.svg")


if __name__ == "__main__":
    main()
