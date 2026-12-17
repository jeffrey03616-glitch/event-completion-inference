"""Optionally verify the historical export against three private source files."""
import argparse
import csv
import hashlib
import io
import json
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = (
    ("R3.", "Peer_Research_Archive.zip", "peer_research/gpt/transfer/",
     "key.csv", "forms/", "forms/"),
    ("R5.", "Event_Inference_Round_5.zip", "Event_Inference_Round_5/",
     "full/key.csv", "dispatch/", "replies/"),
)


class VerificationError(Exception):
    """Only report generic diagnostics. Source text and local paths stay private."""


def verified(path, name, digests):
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != digests[name]:
        raise VerificationError("SHA-256 mismatch.")
    return content


def verify(directory):
    with (ROOT / "data/sources.csv").open(encoding="utf-8", newline="") as handle:
        digests = {r["path"]: r["sha256"] for r in csv.DictReader(handle)}

    bank_path = directory / "ma.json"
    if not bank_path.is_file():
        bank_path = directory / "White_Replication/data/ma.json"
    bank = {r["id"]: r for r in json.loads(verified(bank_path, "ma.json", digests))}
    if len(bank) != 400:
        raise VerificationError("Unexpected source bank size.")

    prompts = {}
    for arm in ("BASE", "STOP", "OBSTACLE", "NARROW"):
        name = f"prompts/{arm.lower()}.txt"
        prompts[arm] = verified(ROOT / name, name, digests).decode().strip()
    expected = Counter()
    fields = ("run", "arm", "form", "row", "item_id", "target", "answer")
    for name, size, arms in (("data/historical.csv", 3200, ("BASE", "STOP")),
                             ("data/variants.csv", 1600, ("OBSTACLE", "NARROW"))):
        export = verified(ROOT / name, name, digests).decode()
        rows = list(csv.DictReader(io.StringIO(export)))
        if len(rows) != size or any(r["arm"] not in arms for r in rows):
            raise VerificationError("Unexpected arm or row count in export.")
        expected.update(tuple(row[c] for c in fields) for row in rows)
    observed = Counter()
    form_count = 0
    for prefix, name, base, key, tasks, replies in SOURCES:
        contents = verified(directory / name, name, digests)
        with zipfile.ZipFile(io.BytesIO(contents)) as archive:
            forms = defaultdict(list)
            for entry in csv.DictReader(io.StringIO(archive.read(base + key).decode())):
                arm = entry["arm"].upper()
                if arm in prompts:
                    forms[prefix + entry["allocation"], arm, entry["form"]].append(entry)
            for (run, arm, form), entries in forms.items():
                task = archive.read(base + tasks + form + ".txt").decode()
                header, marker, body = task.partition("ID | Premise | Hypothesis\n")
                if not marker or header.strip() != prompts[arm]:
                    raise VerificationError("Instruction mismatch.")
                inputs = body.splitlines()
                outputs = list(csv.reader(io.StringIO(archive.read(base + replies + form + ".out").decode())))
                if not len(entries) == len(inputs) == len(outputs) == 100:
                    raise VerificationError("Unexpected form length.")
                form_count += 1
                for i, entry in enumerate(sorted(entries, key=lambda x: x["row"])):
                    row = f"{i + 1:03d}"
                    item = entry.get("id", entry.get("item"))
                    source = bank[item]
                    if entry["row"] != row or entry["target"] != source["label"]:
                        raise VerificationError("Row or target mismatch.")
                    if inputs[i] != " | ".join([row, source["premise"], source["hypothesis"]]):
                        raise VerificationError("Source item mismatch.")
                    if len(outputs[i]) != 2 or outputs[i][0] != row:
                        raise VerificationError("Misaligned response.")
                    observed[run, arm, form, row, item, source["label"], outputs[i][1]] += 1
    if form_count != 48 or len(observed) != 4800 or observed != expected:
        raise VerificationError("Historical export differs from source records.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, metavar="DIRECTORY")
    args = parser.parse_args()
    try:
        verify(args.directory)
    except VerificationError as exc:
        print(f"Verification failed. {exc}", file=sys.stderr)
        return 1
    except (OSError, UnicodeError, ValueError, KeyError, TypeError, csv.Error, zipfile.BadZipFile):
        print("Verification failed. Check source availability and format.", file=sys.stderr)
        return 1
    print("Verified three sources, four prompts and 4,800 responses across 48 forms.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
