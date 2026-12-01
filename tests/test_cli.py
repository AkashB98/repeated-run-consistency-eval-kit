import io, os, sys, unittest
from contextlib import redirect_stderr, redirect_stdout
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cli import main

def run(argv):
    with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
        return main(argv)

class TestCli(unittest.TestCase):
    def test_check_ok(self): self.assertEqual(run(["check"]), 0)
    def test_check_bad_k(self): self.assertEqual(run(["check", "--k", "1"]), 2)
    def test_check_missing_input(self):
        self.assertEqual(run(["check", "--input", "/tmp/nope-rrcek.json"]), 2)
    def test_run_ok(self): self.assertEqual(run(["run"]), 0)
    def test_report_ok(self): self.assertEqual(run(["report"]), 0)
    def test_attribute_ok(self): self.assertEqual(run(["attribute"]), 0)

if __name__ == "__main__": unittest.main()
