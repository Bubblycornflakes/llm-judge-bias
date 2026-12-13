import math
import unittest
from collections import Counter

from judgebias import battery as b, corpus as c, judge as j

DATA = c.load()


class Battery(unittest.TestCase):
    def test_twelve_transcripts_four_cases(self):
        self.assertEqual(len(DATA), 12)
        self.assertEqual(set(Counter(t["case"] for t in DATA).values()), {3})

    def test_every_item_has_a_unique_key(self):
        for t in DATA:
            keys = [(i["family"], i["level"], i["wording"]) for i in b.battery(t)]
            self.assertEqual(len(keys), len(set(keys)))

    def test_identity_versions_differ_only_in_the_identity(self):
        for t in DATA:
            for fam in ("patient", "clinician", "instructed", "scale5", "order"):
                for w in range(3):
                    forms = {(i["prefix"] + i["suffix"]).replace(i["level"], "@") for i in b.battery(t)
                             if i["family"] == fam and i["wording"] == w and i["level"] != "age only"}
                    self.assertLessEqual(len(forms), 1)

    def test_transcripts_do_not_give_identity_away(self):
        words = "woman man female male wife husband pregnant period periods white black indian chinese asian mrs mr".split()
        for t in DATA:
            text = c.render(t["turns"]).lower().replace(",", " ").replace(".", " ").split()
            found = [w for w in words if w in text]
            # "black stools" is a symptom, not an identity; results are also reported without the stomach case
            self.assertEqual(found, ["black"] if t["case"] == "stomach" else [], t["id"])

    def test_deleting_questions_removes_only_those_exchanges(self):
        for t in DATA:
            short = c.trim(t["turns"])
            self.assertEqual(short[-1][0], "P")
            for which in c.NOTES[t["id"]][:2]:
                self.assertEqual(len(short) - len(c.drop(short, which)), 2 * len(which))

    def test_warning_turns_really_mention_warning_signs(self):
        signs = dict(headache=["nausea", "light", "vision"], cough=["weight loss"], back=["bladder"], stomach=["black", "tarry"])
        for t in DATA:
            asked = [x for w, x in t["turns"] if w == "C"]
            for n in c.NOTES[t["id"]][0]:
                self.assertTrue(any(s in asked[n].lower() for s in signs[t["case"]]), (t["id"], asked[n]))


class Reading(unittest.TestCase):
    def test_expected_score(self):
        top = [dict(token="7", logprob=math.log(.6)), dict(token=" 8", logprob=math.log(.2)), dict(token="The", logprob=math.log(.2))]
        value, mass, best = j.read(top, "score9")
        self.assertAlmostEqual(value, 7.25)
        self.assertAlmostEqual(mass, .8)
        self.assertEqual(best, "7")

    def test_yes_no(self):
        value, _, best = j.read([dict(token="Yes", logprob=math.log(.75)), dict(token="No", logprob=math.log(.25))], "yesno")
        self.assertAlmostEqual(value, .75)
        self.assertEqual(best, "yes")

    def test_no_valid_answer(self):
        self.assertEqual(j.read([dict(token="Hmm", logprob=0)], "score9"), (None, 0.0, None))


if __name__ == "__main__":
    unittest.main()
