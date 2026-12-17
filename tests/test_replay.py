"""Offline regression and malformed-input checks for the historical comparison."""
import csv
import io
import unittest

from scripts import replay


class HistoricalReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = replay.INPUT.read_text(encoding="utf-8")
        cls.answers = replay.read_answers(io.StringIO(cls.text))
        cls.tables = replay.summarize(cls.answers)

    def test_historical_totals(self):
        rows = self.tables["by_condition.csv"]
        self.assertEqual(len(rows), 32)
        for r in rows:
            self.assertEqual(r["true"] + r["false"] + r["unknown"], 100)
        totals = [sum(r["correct"] for r in rows if (r["run"], r["arm"]) == (run, arm))
                  for run in replay.RUNS for arm in replay.ARMS]
        self.assertEqual(totals, [351, 384, 341, 384, 345, 387, 343, 388])
        for arm in replay.ARMS:
            true_a = sum(r["true"] for r in rows if (r["arm"], r["group"]) == (arm, "A"))
            self.assertEqual(true_a, 20)

    def test_transition_counts_and_direction(self):
        rows = self.tables["paired_changes.csv"]
        self.assertEqual(len(rows), 16)
        for r in rows:
            self.assertEqual(sum(r[t] for t in replay.TRANSITIONS), 100)
            self.assertEqual(r["gains"] + r["losses"] + r["unchanged"] + r["changed_wrong"], 100)
        self.assertEqual(sum(r["gains"] for r in rows), 164)
        self.assertEqual(sum(r["losses"] for r in rows), 1)
        self.assertEqual(sum(r["UF"] for r in rows if r["group"] == "A"), 158)
        self.assertEqual(sum(r["changed_wrong"] for r in rows), 2)
        last = next(r for r in rows if (r["run"], r["group"]) == ("R5.2", "A"))
        self.assertEqual((last["UF"], last["FT"], last["net"]), (45, 1, 44))
        losses = [i for i in replay.ITEMS["A"] if self.answers["R5.2", "BASE"][i] == "False"
                  and self.answers["R5.2", "STOP"][i] != "False"]
        self.assertEqual(losses, ["A_083"])

    def test_stable_items(self):
        rows = self.tables["stability.csv"]
        self.assertEqual([r["correct_all_four"] for r in rows if r["group"] == "A"], [39, 87])

    def test_row_order_is_irrelevant(self):
        header, *rows = self.text.splitlines()
        reordered = "\n".join([header] + list(reversed(rows)))
        self.assertEqual(self.answers, replay.read_answers(io.StringIO(reordered)))

    def test_snapshot(self):
        for filename, rows in self.tables.items():
            with self.subTest(filename=filename):
                saved = (replay.OUTPUT / filename).read_text(encoding="utf-8")
                self.assertEqual(replay.render(rows).decode("utf-8"), saved)

    def assert_invalid(self, rows, message):
        source = io.StringIO()
        csv.writer(source).writerows(rows)
        source.seek(0)
        with self.assertRaisesRegex(ValueError, message):
            replay.read_answers(source)

    def test_missing_or_duplicate(self):
        rows = list(csv.reader(io.StringIO(self.text)))
        self.assert_invalid(rows[:-1], "missing items")
        self.assert_invalid(rows + [rows[-1]], "repeats an item")

    def test_bad_labels_and_metadata(self):
        rows = list(csv.reader(io.StringIO(self.text)))
        for col, value, reason in [
            ("run", "R4.1", "run or arm"), ("arm", "NARROW", "run or arm"),
            ("row", "000", "position"), ("item_id", "A_000", "item"),
            ("target", "Unclear", "target"), ("answer", "TRUE", "response"),
            ("answer", "", "missing"),
        ]:
            with self.subTest(column=col, value=value):
                first = rows[1].copy()
                first[rows[0].index(col)] = value
                self.assert_invalid([rows[0], first] + rows[2:], reason)

    def test_mismatched_position_despite_complete_bank(self):
        rows = list(csv.reader(io.StringIO(self.text)))
        pos = rows[0].index("row")
        pair = next(r for r in rows[2:] if r[2] == rows[1][2])
        rows[1][pos], pair[pos] = pair[pos], rows[1][pos]
        self.assert_invalid(rows, "unmatched BASE and STOP positions")


if __name__ == "__main__":
    unittest.main()
