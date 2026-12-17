"""Check this snapshot from saved records. No network or model access."""
import csv
import hashlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, strict=True))


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def check_inputs():
    included = {r["path"]: r["sha256"] for r in rows("data/sources.csv")
                if r["scope"] == "included"}
    require(set(included) == {"data/historical.csv", "data/variants.csv", "prompts/base.txt",
                             "prompts/stop.txt", "prompts/obstacle.txt", "prompts/narrow.txt"},
            "Unexpected input manifest")
    for name, expected in included.items():
        require(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected,
                f"Changed input file {name}")


def check_documentation():
    scores = rows("results/historical/by_condition.csv")
    changes = rows("results/historical/paired_changes.csv")
    stable = rows("results/historical/stability.csv")
    data = rows("data/historical.csv")
    runs = rows("evidence/runs.csv")
    overview = (ROOT / "README.md").read_text(encoding="utf-8")
    require([r["run"] for r in runs] == sorted({r["run"] for r in data}), "Check run IDs")
    for run in runs:
        name = run["run"]
        selected = [r for r in data if r["run"] == name]
        cells = [name]
        for group in ("A", "B", "C", "D", "all"):
            counts = [sum(int(r["correct"]) for r in scores if r["run"] == name
                          and r["arm"] == arm and group in (r["group"], "all"))
                      for arm in ("BASE", "STOP")]
            cells.append(f"{counts[0]} → {counts[1]}")
        for column in ("gains", "losses"):
            cells.append(str(sum(int(r[column]) for r in changes if r["run"] == name)))
        require("| " + " | ".join(cells) + " |" in overview, f"Check README row {name}")
        for arm in ("BASE", "STOP"):
            subset = [r for r in selected if r["arm"] == arm]
            require(len(subset) == int(run["items"]) and
                    len({r["form"] for r in subset}) == int(run["forms_per_arm"]),
                    f"Check run register {name}")

    def total(column, group=None):
        return [sum(int(r[column]) for r in scores if r["arm"] == arm
                    and group in (None, r["group"])) for arm in ("BASE", "STOP")]

    def trace(item):
        return [next(r["answer"] for r in data if r["run"] == "R5.2" and
                     r["item_id"] == item and r["arm"] == arm) for arm in ("BASE", "STOP")]

    pairs = [
        total("correct"), total("correct", "A"), total("true", "A"), total("unknown", "A"),
        [next(r["correct_all_four"] for r in stable if r["group"] == "A" and r["arm"] == arm)
         for arm in ("BASE", "STOP")],
        [sum(int(r[k]) for r in changes) for k in ("losses", "gains")],
        trace("A_083"), trace("A_002"),
    ]
    claims = rows("evidence/claims.csv")
    require(len(claims) == len(pairs), "Unexpected number of evidence rows")
    for i, (claim, pair) in enumerate(zip(claims, pairs), 1):
        require(claim["id"] == f"H{i:02d}" and (ROOT / claim["source"]).is_file()
                and [claim["BASE"], claim["STOP"]] == list(map(str, pair)),
                f"Check evidence row {i}")
    study = (ROOT / "docs/study.md").read_text(encoding="utf-8")
    variants = rows("results/historical/variants.csv")
    for summary in (r for r in variants if r["group"] == "all"):
        a = next(r for r in variants if r["run"] == summary["run"] and r["group"] == "A")
        cells = [summary["run"], summary["arm"]]
        cells += [f"{r['stop_correct']} → {r['correct']}" for r in (a, summary)]
        cells.append(f"{int(summary['net']):+d}")
        require("| " + " | ".join(cells) + " |" in study, f"Check study row {summary['run']}")
    for path in [ROOT / "README.md", ROOT / "docs/study.md", ROOT / "data/README.md"]:
        for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            if not link.startswith("https://"):
                require((path.parent / link.split("#")[0]).exists(), f"Missing link {link}")


def main():
    check_inputs()
    for args in (["scripts/replay.py", "--check"], ["scripts/figure.py", "--check"],
                 ["scripts/variants.py", "--check"],
                 ["-m", "unittest", "discover", "-s", "tests"]):
        subprocess.run([sys.executable, "-B", *args], cwd=ROOT, check=True)
    check_documentation()
    print("Verified input fingerprints, README table, evidence index, run register and local links.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, StopIteration, csv.Error, subprocess.CalledProcessError) as exc:
        sys.exit(f"Offline checks failed. {exc}")
