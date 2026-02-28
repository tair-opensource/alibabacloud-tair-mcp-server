import unittest

from tair_mcp_server.utils.safety_policy import SafetyError, clamp_int, require_safe_prefix


class SafetyPolicyTest(unittest.TestCase):
    def test_require_safe_prefix_rejects_global(self):
        with self.assertRaises(SafetyError):
            require_safe_prefix("*")

        with self.assertRaises(SafetyError):
            require_safe_prefix("")

    def test_clamp_int_records_limits(self):
        limits = []
        self.assertEqual(clamp_int(name="duration", value=100, max_value=60, limits_applied=limits), 60)
        self.assertEqual(len(limits), 1)
        self.assertEqual(limits[0]["field"], "duration")


if __name__ == "__main__":
    unittest.main()
