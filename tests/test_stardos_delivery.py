"""Check the exact Stardos v1.000 font and OFL in the delivered source tree."""

import hashlib
from pathlib import Path
import unittest

FONTS = Path(__file__).resolve().parents[1] / "fonts"


class StardosDeliveryTest(unittest.TestCase):
    def test_original_font_and_license_are_adjacent(self):
        expected = {
            "StardosStencilBold-9mzn.ttf": "77d4b32606cddd6b52ec5769812652604270e6b70173aa57600920e18cb9fd11",
            "StardosStencil-OFL.txt": "88d3abd47414e7912d0d2eb44ca89e0b1bd7c43cc2ebe58a8a75281ad75a0f60",
        }
        for name, sha256 in expected.items():
            with self.subTest(name=name):
                actual = hashlib.sha256((FONTS / name).read_bytes()).hexdigest()
                self.assertEqual(actual, sha256)


if __name__ == "__main__":
    unittest.main()
