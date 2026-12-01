import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from context import expected_answer
from corpus import build_corpus
from policy import run_once

class TestCorpus(unittest.TestCase):
    def setUp(self): self.corpus = build_corpus()
    def test_size_and_planting(self):
        self.assertEqual(len(self.corpus), 12)
        for s in ("retrieval", "reasoning", "tool_choice"):
            self.assertEqual(sum(1 for q in self.corpus if q["planted_stage"] == s), 3)
        self.assertEqual(sum(1 for q in self.corpus if q["planted_stage"] is None), 3)
    def test_expected_answers_hand_checkable(self):
        self.assertEqual(expected_answer("revenue", "total"), 525000)
        self.assertEqual(expected_answer("orders", "total"), 10250)
        self.assertEqual(expected_answer("revenue", "lookup"), 142000)
    def test_knobs_only_on_planted_stage(self):
        for q in self.corpus:
            for stage, knob in q["noise"].items():
                self.assertEqual(knob > 0, stage == q["planted_stage"])
    def test_stable_always_passes(self):
        for q in self.corpus:
            if q["planted_stage"] is None:
                for i in range(8):
                    self.assertTrue(run_once(q, i)["passed"])
    def test_deterministic(self):
        q = self.corpus[5]
        self.assertEqual(run_once(q, 3), run_once(q, 3))
    def test_trace_has_all_stages(self):
        t = run_once(self.corpus[0], 0)
        for key in ("retrieval", "reasoning", "tool_choice", "answer", "passed"):
            self.assertIn(key, t)

if __name__ == "__main__": unittest.main()
