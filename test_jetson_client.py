import unittest
from jetson_client import demo_status, detect_symptoms


class DemoTests(unittest.TestCase):
    def test_llm_failure(self):
        status = demo_status("llm_offline")
        self.assertEqual(status["source"], "simulated")
        self.assertEqual(detect_symptoms(status), ["llm_offline"])

    def test_high_ram(self):
        self.assertIn("high_ram", detect_symptoms(demo_status("high_ram")))

    def test_healthy_no_alerts(self):
        self.assertEqual(detect_symptoms(demo_status("healthy")), [])


if __name__ == "__main__":
    unittest.main()
