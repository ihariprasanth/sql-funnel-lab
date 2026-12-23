from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from funnel import analyze_funnel, two_proportion_z_test


class TestFunnelLab(unittest.TestCase):
    def test_z_test_detects_clear_lift(self) -> None:
        res = two_proportion_z_test(100, 1000, 160, 1000)
        self.assertTrue(res["significant_0_05"])
        self.assertGreater(res["lift_pct"], 50.0)

    def test_funnel_monotonic(self) -> None:
        out = analyze_funnel(seed=42, users_per_arm=500)
        for arm in out["arms"].values():
            self.assertGreaterEqual(arm["visits"], arm["signups"])
            self.assertGreaterEqual(arm["signups"], arm["activations"])
            self.assertGreaterEqual(arm["activations"], arm["purchases"])


if __name__ == "__main__":
    unittest.main()
