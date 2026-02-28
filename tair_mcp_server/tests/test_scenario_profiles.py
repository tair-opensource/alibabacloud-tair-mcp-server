import unittest

from tair_mcp_server.utils.scenario_profiles import get_bigkey_thresholds, get_hotkey_thresholds


class ScenarioProfilesTest(unittest.TestCase):
    def test_bigkey_profiles_ordering(self):
        strict = get_bigkey_thresholds("strict")
        recommended = get_bigkey_thresholds("recommended")
        loose = get_bigkey_thresholds("loose")

        self.assertLess(strict.string_bytes, recommended.string_bytes)
        self.assertLess(recommended.string_bytes, loose.string_bytes)
        self.assertLess(strict.memory_bytes, recommended.memory_bytes)
        self.assertLess(recommended.memory_bytes, loose.memory_bytes)

    def test_hotkey_profiles_ordering(self):
        strict = get_hotkey_thresholds("strict")
        recommended = get_hotkey_thresholds("recommended")
        loose = get_hotkey_thresholds("loose")

        self.assertLess(strict.min_score, recommended.min_score)
        self.assertLess(recommended.min_score, loose.min_score)
        self.assertLess(strict.min_ratio, recommended.min_ratio)
        self.assertLess(recommended.min_ratio, loose.min_ratio)


if __name__ == "__main__":
    unittest.main()
