import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["JEV_STATE_DIR"] = str(Path(__file__).resolve().parent / ".state")

import unittest

import server


class LimitTests(unittest.TestCase):
    def test_choice_accepts_255_options(self):
        criteria = {f"o{i}": f"option {i}" for i in range(255)}
        question = server._choice("Which option fits?", criteria)
        self.assertEqual(len(question["criteria"]), 255)

    def test_choice_rejects_256_options(self):
        criteria = {f"o{i}": f"option {i}" for i in range(256)}
        with self.assertRaises(ValueError) as raised:
            server._choice("Which option fits?", criteria)
        self.assertIn("255", str(raised.exception))

    def test_pick_skill_accepts_254_named_skills_plus_none(self):
        skills = [{"name": f"skill_{i}", "description": f"desc {i}"} for i in range(254)]
        question = server._builtin("pick_skill", {"skills": skills})["skill"]
        self.assertEqual(len(question["criteria"]), 255)
        self.assertIn("none", question["criteria"])

    def test_pick_skill_rejects_255_named_skills_plus_none(self):
        skills = [{"name": f"skill_{i}", "description": f"desc {i}"} for i in range(255)]
        with self.assertRaises(ValueError) as raised:
            server._builtin("pick_skill", {"skills": skills})
        self.assertIn("255", str(raised.exception))

    def test_classify_accepts_254_labels_plus_other(self):
        labels = [f"lab_{i}" for i in range(254)]
        question = server._builtin("classify", {"labels": labels, "allow_other": True})["label"]
        self.assertEqual(len(question["criteria"]), 255)
        self.assertIn("other", question["criteria"])

    def test_classify_rejects_255_labels_plus_other(self):
        labels = [f"lab_{i}" for i in range(255)]
        with self.assertRaises(ValueError):
            server._builtin("classify", {"labels": labels, "allow_other": True})

    def test_extract_span_rejects_255_candidates_plus_none(self):
        candidates = [f"c{i}" for i in range(255)]
        with self.assertRaises(ValueError):
            server._builtin("extract_span", {"candidates": candidates})

    def test_score_accepts_10_levels(self):
        levels = [f"level {i}" for i in range(10)]
        question = server._score("How strong is this?", levels)
        self.assertEqual(question["criteria"], levels)

    def test_score_rejects_11_levels_instead_of_truncating(self):
        levels = [f"level {i}" for i in range(11)]
        with self.assertRaises(ValueError) as raised:
            server._builtin("score_rubric", {"instructions": "How good?", "levels": levels})
        self.assertIn("10", str(raised.exception))

    def test_custom_choice_over_limit_is_rejected_before_the_api(self):
        questions = {
            "pick": {
                "type": "choice",
                "instructions": "Which option fits?",
                "criteria": {f"o{i}": f"option {i}" for i in range(256)},
            }
        }
        with self.assertRaises(ValueError):
            server._check_questions(questions)

    def test_custom_score_over_limit_is_rejected_before_the_api(self):
        questions = {
            "score": {
                "type": "score",
                "instructions": "How good?",
                "criteria": [f"level {i}" for i in range(11)],
            }
        }
        with self.assertRaises(ValueError):
            server._check_questions(questions)

    def test_jev_run_raises_on_over_limit_instead_of_skipping(self):
        options = {
            "skills": [{"name": f"skill_{i}", "description": f"desc {i}"} for i in range(255)]
        }
        with self.assertRaises(ValueError):
            server.jev_run("pick_skill", "load a skill for this turn", __import__("json").dumps(options))

    def test_router_off_still_skips_without_calling_the_api(self):
        payload = server.jev_router("Rename the variable addr to vault_addr in server.py")
        self.assertIn("router_off", payload)
        self.assertIn('"skipped": true', payload)


if __name__ == "__main__":
    unittest.main()
