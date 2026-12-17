"""Find both source positions for one item in each historical presentation."""
import argparse
import csv
from replay import BANK, INPUT, RUNS, TARGET
import variants


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("item", type=str.upper, help="Benchmark ID such as A_083")
    item = parser.parse_args().item
    if item not in BANK:
        parser.error("Use a group letter A to D and an item number from 001 to 100, e.g. A_083.")
    with INPUT.open(encoding="utf-8", newline="") as source, variants.INPUT.open(
            encoding="utf-8", newline="") as other:
        variants.read_pairs(source, other)
        records = {}
        for handle in (source, other):
            handle.seek(0)
            for r in csv.DictReader(handle):
                if r["item_id"] == item:
                    records[r["run"], r["arm"]] = r["answer"], f"{r['form']}/{r['row']}"
    key = TARGET[item[0]]
    print(f"{item}  |  published target {key}  |  source positions as form/row")
    print(f"{'Run':7}{'BASE':10}{'Source':11}{'STOP':10}{'Source':11}{'Change':14}"
          f"{'Variant':11}{'Answer':10}Source")
    for run in RUNS:
        base, b_pos = records[run, "BASE"]
        stop, s_pos = records[run, "STOP"]
        variant = variants.ARMS[run]
        extra, v_pos = records[run, variant]
        if base == stop:
            change = "same"
        elif key == stop:
            change = "gain"
        elif key == base:
            change = "loss"
        else:
            change = "both missed"
        print(f"{run:7}{base:10}{b_pos:11}{stop:10}{s_pos:11}{change:14}"
              f"{variant:11}{extra:10}{v_pos}")
    print("Change compares BASE to STOP. The last three columns show the separate variant.")


if __name__ == "__main__":
    main()
