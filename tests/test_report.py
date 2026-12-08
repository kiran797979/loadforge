import unittest

from report import render, summarize


class ReportTests(unittest.TestCase):
    def test_summary_and_escaped_html(self):
        data = {"metrics": {"http_reqs": {"values": {"count": 20}},
                            "http_req_duration": {"values": {"p(95)": 12.3456}},
                            "http_req_failed": {"values": {"rate": 0.0}},
                            "checks": {"values": {"rate": 1.0}}}}
        result = summarize(data)
        self.assertEqual(result["requests"], 20)
        self.assertEqual(result["p95_ms"], 12.346)
        self.assertIn("&lt;script&gt;", render(result, "<script>"))


if __name__ == "__main__":
    unittest.main()
