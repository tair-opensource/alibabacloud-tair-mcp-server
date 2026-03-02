import unittest

from tair_mcp_server.tools.bigkey import _is_bigkey
from tair_mcp_server.utils.scenario_profiles import get_bigkey_thresholds


class BigKeyLogicTest(unittest.TestCase):
    def test_bigkey_by_metric(self):
        thresholds = get_bigkey_thresholds("recommended")
        self.assertTrue(
            _is_bigkey(
                thresholds,
                key_type="string",
                metric_name="string_bytes",
                metric_value=thresholds.string_bytes,
                memory_bytes=None,
            )
        )

    def test_bigkey_by_memory(self):
        thresholds = get_bigkey_thresholds("recommended")
        self.assertTrue(
            _is_bigkey(
                thresholds,
                key_type="hash",
                metric_name="hash_fields",
                metric_value=1,
                memory_bytes=thresholds.memory_bytes,
            )
        )


if __name__ == "__main__":
    unittest.main()
