import unittest

from application.dtos.monitor_result import MonitorResult


class TestMonitorResult(unittest.TestCase):
    def test_to_dict(self):
        result = MonitorResult(read=3, relevant=2, new=1, by_category={"transfer": 1})

        self.assertEqual(
            result.to_dict(),
            {"read": 3, "relevant": 2, "new": 1, "by_category": {"transfer": 1}},
        )


if __name__ == "__main__":
    unittest.main()
