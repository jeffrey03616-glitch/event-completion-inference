"""Keep the within-round sensitivity checks distinct from the main comparison."""
import io
import unittest

from scripts import replay, variants


class VariantTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.primary = replay.INPUT.read_text(encoding="utf-8")
        cls.other = variants.INPUT.read_text(encoding="utf-8")
        cls.rows = variants.summarize(cls.parse(cls.other))

    @classmethod
    def parse(cls, text):
        return variants.read_pairs(io.StringIO(cls.primary), io.StringIO(text))

    def test_gains_and_losses(self):
        totals = [(r["stop_correct"], r["correct"], r["gains"], r["losses"])
                  for r in self.rows if r["group"] == "all"]
        self.assertEqual(totals, [(384, 388, 5, 1), (384, 388, 5, 1),
                                  (387, 334, 0, 53), (388, 335, 1, 54)])
        for row in self.rows:
            self.assertEqual(row["net"], row["correct"] - row["stop_correct"])
            self.assertEqual(row["n"], row["true"] + row["false"] + row["unknown"])

    def test_interrupted_goals(self):
        a = [(r["true"], r["false"], r["unknown"]) for r in self.rows if r["group"] == "A"]
        self.assertEqual(a, [(5, 95, 0), (5, 95, 0), (5, 42, 53), (5, 41, 54)])

    def test_reject_wrong_round(self):
        with self.assertRaises(ValueError):
            self.parse(self.other.replace(",OBSTACLE,", ",NARROW,", 1))

    def test_reject_displaced_row(self):
        with self.assertRaises(ValueError):
            self.parse(self.other.replace(",001,", ",002,", 1))
