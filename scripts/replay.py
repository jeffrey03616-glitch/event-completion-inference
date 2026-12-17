"""Reconstruct the paired historical tables from saved labels, offline.

A run is one presentation of the same 400 items. Each arm uses four
separate 100-row forms. The comparison unit is (run, item_id).
"""
import argparse
import csv
import io
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data/historical.csv"
OUTPUT = ROOT / "results/historical"
FIELDS = ["run", "arm", "form", "row", "item_id", "target", "answer"]
RUNS = ("R3.1", "R3.2", "R5.1", "R5.2")
ARMS = ("BASE", "STOP")
TARGET = {"A": "False", "B": "True", "C": "Unknown", "D": "True"}
LABELS = ("True", "False", "Unknown")
ITEMS = {g: [f"{g}_{n:03d}" for n in range(1, 101)] for g in TARGET}
BANK = {item for items in ITEMS.values() for item in items}
POSITIONS = {f"{n:03d}" for n in range(1, 101)}
TRANSITIONS = tuple(a[0] + b[0] for a, b in product(LABELS, repeat=2))


def read_answers(source):
    """Validate observations and the matching of forms before any scoring."""
    reader = csv.DictReader(source, strict=True)
    if reader.fieldnames != FIELDS:
        raise ValueError(f"expected columns {','.join(FIELDS)}")

    answers = defaultdict(dict)
    forms = defaultdict(dict)
    owners = {}
    for record in reader:
        if None in record or any(not value for value in record.values()):
            raise ValueError(f"line {reader.line_num} has missing or extra fields")
        run, arm, form, row, item, target, answer = (record[k] for k in FIELDS)
        label = f"line {reader.line_num}"
        if run not in RUNS or arm not in ARMS:
            raise ValueError(f"{label} has an unknown run or arm")
        if item not in BANK or target != TARGET[item[0]]:
            raise ValueError(f"{label} has an invalid item or published target")
        if answer not in LABELS:
            raise ValueError(f"{label} has an invalid response")
        if item in answers[run, arm]:
            raise ValueError(f"{label} repeats an item in the same run and arm")
        if owners.setdefault(form, (run, arm)) != (run, arm):
            raise ValueError(f"{label} reuses a form across runs or arms")
        if row not in POSITIONS or row in forms[form]:
            raise ValueError(f"{label} has an invalid or duplicate position")
        answers[run, arm][item] = answer
        forms[form][row] = item

    for run, arm in product(RUNS, ARMS):
        if answers[run, arm].keys() != BANK:
            raise ValueError(f"{run} {arm} is missing items from the original 400")

    # Compare complete ordered lists, since form names differ between arms.
    layouts = defaultdict(set)
    for form, slots in forms.items():
        if slots.keys() != POSITIONS or Counter(x[0] for x in slots.values()) != dict.fromkeys(TARGET, 25):
            raise ValueError(f"{form} must have 100 rows with 25 per condition")
        layouts[owners[form]].add(tuple(slots[p] for p in sorted(slots)))
    for run in RUNS:
        if layouts[run, "BASE"] != layouts[run, "STOP"]:
            raise ValueError(f"{run} has unmatched BASE and STOP positions")
    for i in ("1", "2"):
        if layouts["R3." + i, "BASE"] != layouts["R5." + i, "BASE"]:
            raise ValueError(f"arrangement {i} differs across rounds")
    return answers


def summarize(answers):
    """Count matches, paired changes and item-level agreement over all runs."""
    scores, changes, stability = [], [], []
    for run, arm, group in product(RUNS, ARMS, TARGET):
        counts = Counter(answers[run, arm][item] for item in ITEMS[group])
        scores.append(dict(run=run, arm=arm, group=group, n=len(ITEMS[group]),
                           correct=counts[TARGET[group]], true=counts["True"],
                           false=counts["False"], unknown=counts["Unknown"]))

    for run, group in product(RUNS, TARGET):
        base, stop = answers[run, "BASE"], answers[run, "STOP"]
        key = TARGET[group]
        pairs = [(base[i], stop[i]) for i in ITEMS[group]]
        counts = Counter(a[0] + b[0] for a, b in pairs)
        gains = sum(a != key and b == key for a, b in pairs)
        losses = sum(a == key and b != key for a, b in pairs)
        unchanged = sum(a == b for a, b in pairs)
        changed_wrong = sum(a != b and key not in (a, b) for a, b in pairs)
        changes.append(dict(run=run, group=group, n=len(pairs), gains=gains,
                            losses=losses, net=gains - losses, unchanged=unchanged,
                            changed_wrong=changed_wrong,
                            **{code: counts[code] for code in TRANSITIONS}))

    for arm, group in product(ARMS, TARGET):
        key = TARGET[group]
        labels = [{answers[run, arm][item] for run in RUNS} for item in ITEMS[group]]
        stability.append(dict(arm=arm, group=group, n_items=len(labels),
                              correct_all_four=sum(s == {key} for s in labels),
                              correct_any=sum(key in s for s in labels),
                              consistent_label=sum(len(s) == 1 for s in labels)))
    return {"by_condition.csv": scores, "paired_changes.csv": changes, "stability.csv": stability}


def render(records):
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=list(records[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return buf.getvalue().encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="Compare all three tables with the saved files without writing.")
    args = parser.parse_args()
    try:
        with INPUT.open(encoding="utf-8", newline="") as source:
            answers = read_answers(source)
        tables = summarize(answers)
        if not args.check:
            OUTPUT.mkdir(parents=True, exist_ok=True)
        for name, records in tables.items():
            path = OUTPUT / name
            expected = render(records)
            if args.check:
                if path.read_bytes().replace(b"\r\n", b"\n") != expected:
                    raise ValueError(f"{name} differs from the recomputed table")
            else:
                path.write_bytes(expected)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"Replay failed. {exc}", file=sys.stderr)
        return 1

    switched = {i for i in ITEMS["A"] for r in RUNS
                if answers[r, "BASE"][i] == "Unknown" and answers[r, "STOP"][i] == "False"}
    net = sum(x["net"] for x in tables["paired_changes.csv"])
    total = sum(x["n"] for x in tables["by_condition.csv"])
    print(f"{'Verified' if args.check else 'Wrote'} three tables from {total:,} answers "
          f"on {len(BANK)} items. Net matches {net:+d}. "
          f"Group A Unknown to False on {len(switched)} distinct items.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
