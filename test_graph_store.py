"""Integration tests create a temporary real Relate database (not mocks)."""
import tempfile
import unittest
from pathlib import Path

try:
    import relate
except ImportError:
    relate = None

from graph_store import ensure_graph, diagnose, graph_counts, graph_edges


@unittest.skipUnless(relate is not None, "Install relate-db for integration test")
class RelateIntegrationTests(unittest.TestCase):
    def test_seed_idempotence_and_multihop(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.rl"
            ensure_graph(path)
            counts = graph_counts(path)
            self.assertGreater(counts["nodes"], 8)
            self.assertGreater(counts["relationships"], 8)
            ensure_graph(path)
            self.assertEqual(counts, graph_counts(path))
            report = diagnose("llm_offline", path)
            self.assertTrue(report["found"])
            self.assertIn("LLM Gateway", report["affected"])
            self.assertTrue(any(d["dependency"] == "llama.cpp" for d in report["dependencies"]))
            self.assertTrue(any(m["model"] == "Qwen2.5-1.5B-Instruct" for m in report["models"]))
            self.assertTrue(graph_edges(path))


if __name__ == "__main__":
    unittest.main()
