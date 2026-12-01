import os, socket, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class TestNoNetwork(unittest.TestCase):
    def test_report_builds_with_sockets_blocked(self):
        orig = socket.socket
        def blocked(*a, **k): raise AssertionError("network use attempted")
        socket.socket = blocked
        try:
            from report import build_report
            self.assertTrue(build_report()["claims"]["all_headline_claims_hold"])
        finally:
            socket.socket = orig
    def test_no_third_party_imports_in_sources(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        allowed = {"argparse", "contextlib", "io", "json", "os", "random", "sys",
                   "__future__", "attribution", "cli", "context", "corpus",
                   "demo", "policy", "report", "runner"}
        for name in os.listdir(root):
            if name.endswith(".py"):
                with open(os.path.join(root, name)) as fh:
                    for line in fh:
                        line = line.strip()
                        if line.startswith(("import ", "from ")):
                            mod = line.split()[1].split(".")[0]
                            self.assertIn(mod, allowed, f"{name}: {mod}")

if __name__ == "__main__": unittest.main()
