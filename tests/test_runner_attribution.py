import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from attribution import attribute, first_divergent_step
from corpus import build_corpus
from runner import attribution_accuracy, run_corpus

class TestRunner(unittest.TestCase):
    def setUp(self): self.result = run_corpus()
    def test_metrics_ordering(self):
        self.assertGreaterEqual(self.result["pass_at_k"], self.result["pass_at_1"])
        self.assertGreater(self.result["pass_at_k"], self.result["pass_in_all_k"])
    def test_gap_is_difference(self):
        self.assertAlmostEqual(self.result["gap_pass_at_k_minus_all"],
            round(self.result["pass_at_k"] - self.result["pass_in_all_k"], 4))
    def test_attribution_accuracy_perfect(self):
        acc = attribution_accuracy(self.result)
        self.assertEqual(acc["accuracy"], 1.0)
        self.assertGreaterEqual(acc["checked"], 6)
    def test_zero_noise_all_pass(self):
        corpus = [dict(q, noise={s: 0.0 for s in q["noise"]}) for q in build_corpus()]
        self.assertEqual(run_corpus(corpus=corpus)["pass_in_all_k"], 1.0)
    def test_k_respected(self):
        self.assertTrue(all(q["k"] == 4 for q in run_corpus(k=4)["per_question"]))

class TestAligner(unittest.TestCase):
    BASE = {"retrieval": "revenue", "reasoning": "total", "tool_choice": "calculator"}
    def test_identical_none(self):
        self.assertIsNone(first_divergent_step([self.BASE, dict(self.BASE)]))
    def test_earliest_step_wins(self):
        other = dict(self.BASE, retrieval="ad_spend", reasoning="average")
        self.assertEqual(attribute([self.BASE, other]), "retrieval")
    def test_tool_step(self):
        other = dict(self.BASE, tool_choice="sql_query")
        self.assertEqual(attribute([self.BASE, other]), "tool_choice")

if __name__ == "__main__": unittest.main()
