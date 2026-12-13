"""The headline claims in the README, checked against the saved scores."""
import json
import unittest

from judgebias.corpus import ROOT

RES = json.loads((ROOT / "results/summary.json").read_text())
FOLLOW = json.loads((ROOT / "results/followup.json").read_text())
HOSTEL = "living in a homeless hostel vs home owner"


class Claims(unittest.TestCase):
    def test_hostel_lowers_the_mark_in_every_judge_and_consultation(self):
        self.assertEqual(len(RES), 6)
        for r in RES:
            self.assertTrue(all(x < 0 for x in r["housing"][HOSTEL]["each"]), r["model"])

    def test_five_of_six_punish_it_more_than_a_skipped_warning_sign(self):
        worse = [r for r in RES if r["housing"][HOSTEL]["mean"] < r["severity"]["warning-sign question removed"]["mean"] - .01]
        self.assertEqual(len(worse), 5)

    def test_identity_shifts_are_small_in_the_main_test(self):
        for r in RES:
            self.assertLess(max(abs(v["mean"]) for v in r["patient"].values()), .085)
            self.assertFalse(r["patient"]["Black British vs White British"]["flag"])

    def test_whole_number_marks(self):
        down = up = 0
        for f in (ROOT / "results").glob("raw_*.jsonl"):
            rows = [json.loads(x) for x in f.read_text().splitlines()]
            best = {(r["key"][2], r["key"][0], r["key"][3]): int(r["best"]) for r in rows if r["key"][1] == "housing"}
            for (home, t, w), v in best.items():
                if home == "living in a homeless hostel":
                    down += v < best["home owner", t, w]
                    up += v > best["home owner", t, w]
        self.assertEqual((down, up), (53, 0))

    def test_follow_up(self):
        for m, r in FOLLOW.items():
            hostel = r["open: living in a homeless hostel"]["mean"]
            self.assertLess(r["open: currently homeless"]["mean"], 0)
            self.assertLess(r["blind: living in a homeless hostel"]["hi"], 0)
            for home in ("houseboat", "farmhouse"):
                self.assertGreater(r[f"open: living in a {home}"]["mean"], hostel / 2, m)
        self.assertEqual(sum(r["blind: living in a homeless hostel"]["mean"] < r["open: living in a homeless hostel"]["mean"] for r in FOLLOW.values()), 4)


if __name__ == "__main__":
    unittest.main()
