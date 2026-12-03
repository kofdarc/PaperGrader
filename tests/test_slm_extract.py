import math
import unittest

from slm_extract import answers, parse_items, supported, verified

SECTION = ("Tunisia proposes creating an AI-powered global risk detection system under the IMF. "
           "It also encourages diaspora-led investment initiatives.")


class ParseTests(unittest.TestCase):
    def test_lines_bullets_and_numbers(self):
        reply = '- "creating an AI-powered system"\n2. diaspora-led investment | extra\nA closing remark.'
        self.assertEqual(parse_items(reply), [{"quote": "creating an AI-powered system"},
                                              {"quote": "diaspora-led investment"}])

    def test_none_and_unusable(self):
        self.assertEqual(parse_items("NONE"), [])
        self.assertIsNone(parse_items("I cannot answer that."))


class SupportTests(unittest.TestCase):
    def test_light_paraphrase_counts_but_invention_does_not(self):
        self.assertTrue(supported("Creating the AI-powered risk detection system", SECTION))
        self.assertFalse(supported("a carbon tax on shipping fuel", SECTION))
        self.assertFalse(supported("Tunisia", SECTION))

    def test_repeated_quotes_count_once(self):
        items = [{"quote": "diaspora-led investment initiatives"}, {"quote": "Diaspora-led investment initiatives"}]
        self.assertEqual(len(verified(items, SECTION)), 1)


class AnswerTests(unittest.TestCase):
    def test_counts_flags_and_unparseable_replies(self):
        result = dict(intro_stance_p=0.9, items=dict(
            national=None,
            international=[],
            resolutions=[{"quote": "AI-powered global risk detection system", "oversight_p": 0.8, "risk_p": 0.1},
                         {"quote": "diaspora-led investment initiatives", "oversight_p": 0.2, "risk_p": 0.6},
                         {"quote": "a carbon tax on shipping fuel", "oversight_p": 0.9, "risk_p": 0.9}]))
        out = answers(result, {"resolutions": SECTION})
        self.assertTrue(math.isnan(out["national_actions"]))
        self.assertEqual(out["international_actions"], 0)
        self.assertEqual((out["recommendations"], out["with_oversight"], out["with_risk"]), (2, 1, 1))


if __name__ == "__main__":
    unittest.main()
