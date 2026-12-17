"""Compare each supplementary instruction with STOP in its own presentation."""
import argparse
import csv
import sys
from collections import Counter

if __package__:
    from . import replay
else:
    import replay

INPUT = replay.ROOT / "data/variants.csv"
OUTPUT = replay.OUTPUT / "variants.csv"
ARMS = {"R3.1": "OBSTACLE", "R3.2": "OBSTACLE", "R5.1": "NARROW", "R5.2": "NARROW"}


def read_pairs(primary, variants):
    # Require complete primary forms, then pair every variant by run and item.
    replay.read_answers(primary)
    primary.seek(0)
    originals = list(csv.DictReader(primary))
    stop = {(r["run"], r["item_id"]): r for r in originals if r["arm"] == "STOP"}
    primary_forms = {r["form"] for r in originals}
    reader = csv.DictReader(variants, strict=True)
    if reader.fieldnames != replay.FIELDS:
        raise ValueError("unexpected supplementary columns")
    pairs, forward, reverse = {}, {}, {}
    for row in reader:
        if None in row or not all(row.values()):
            raise ValueError("missing or extra field")
        key = row["run"], row["item_id"]
        if key in pairs or key not in stop or row["arm"] != ARMS[key[0]]:
            raise ValueError("duplicate or unexpected item, run or arm")
        ref = stop[key]
        if row["target"] != ref["target"] or row["answer"] not in replay.LABELS:
            raise ValueError("invalid target or response")
        # Require identical row positions and a one-to-one match of forms.
        a, b = ref["form"], row["form"]
        if (b in primary_forms or row["row"] != ref["row"] or
                forward.setdefault(a, b) != b or reverse.setdefault(b, a) != a):
            raise ValueError("misaligned supplementary form or position")
        pairs[key] = ref["target"], ref["answer"], row["answer"]
    if pairs.keys() != stop.keys():
        raise ValueError("missing supplementary items")
    return pairs


def summarize(pairs):
    rows = []
    for run, arm in ARMS.items():
        for group in (*replay.TARGET, "all"):
            items = replay.BANK if group == "all" else replay.ITEMS[group]
            triples = [pairs[run, item] for item in items]
            counts = Counter(b for _, _, b in triples)
            stop_correct = sum(a == k for k, a, b in triples)
            correct = sum(b == k for k, a, b in triples)
            gains = sum(a != k and b == k for k, a, b in triples)
            losses = sum(a == k and b != k for k, a, b in triples)
            rows.append(dict(run=run, arm=arm, group=group, n=len(triples),
                             stop_correct=stop_correct, correct=correct,
                             gains=gains, losses=losses, net=gains - losses,
                             true=counts["True"], false=counts["False"], unknown=counts["Unknown"]))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the saved table without writing.")
    args = parser.parse_args()
    try:
        with replay.INPUT.open(encoding="utf-8", newline="") as primary, \
                INPUT.open(encoding="utf-8", newline="") as variants:
            pairs = read_pairs(primary, variants)
        data = replay.render(summarize(pairs))
        if args.check:
            if OUTPUT.read_bytes().replace(b"\r\n", b"\n") != data:
                raise ValueError("supplementary table differs from recalculated results")
        else:
            OUTPUT.parent.mkdir(parents=True, exist_ok=True)
            OUTPUT.write_bytes(data)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"Variant comparison failed. {exc}", file=sys.stderr)
        return 1
    print(f"{'Verified' if args.check else 'Wrote'} supplementary table for {len(pairs):,} paired positions.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
