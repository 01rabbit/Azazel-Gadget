"""Check the exact Stardos v1.000 font and OFL in the delivered source tree."""

import hashlib
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "fonts"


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


    def test_source_export_excludes_retired_fonts(self):
        retired_by_size = {
            16_684: "8e73f126b732e668173131d0da0fe337012521caba58b931ccdf863b1abb9fe6",
            2_877_828: "b7c15d9483244c3044bb442dc3730fb16c69c10233b53261977f6de3865a2c0b",
        }
        for path in ROOT.rglob("*"):
            if not path.is_file() or ".git" in path.relative_to(ROOT).parts:
                continue
            retired = retired_by_size.get(path.stat().st_size)
            if retired:
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                self.assertNotEqual(digest, retired, f"Retired font at {path.relative_to(ROOT)}")


if __name__ == "__main__":
    unittest.main()
