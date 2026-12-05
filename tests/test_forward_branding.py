"""Check the original forward wordmark, adjacent notice and retired bytes."""

import hashlib
from pathlib import Path
import unittest
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
BRANDING = ROOT / "docs" / "branding"
RETIRED = {
    963_163: "e105b44f3cc4ecfd5ae315c3a29128fda5e5236ba32c4dca81ac1b9d191b8db6",
    1_089_801: "6387acc356a344c5b3f39bfd7b81f549c3f7aa450b5e91c1b7d9f2ae24543999",
    1_101_912: "4e5b62e51bb5a25810f895b777edb18e911e6b97e03d0b4fb72579ddaf2256b3",
}


class ForwardBrandingTest(unittest.TestCase):
    def test_wordmark_has_product_identity_and_the_redistributed_notice(self):
        svg = ElementTree.parse(BRANDING / "azazel-gadget-wordmark.svg")
        title = svg.find("{http://www.w3.org/2000/svg}title")
        self.assertEqual(title.text, "AZ-02 Azazel-Gadget — Personal Tactical Defense Gateway")
        self.assertEqual((BRANDING / "MIT.txt").read_bytes(), (ROOT / "LICENSE").read_bytes())

    def test_retired_branding_bytes_are_absent(self):
        for path in ROOT.rglob("*"):
            relative = path.relative_to(ROOT)
            if ".git" in relative.parts or not path.is_file():
                continue
            expected = RETIRED.get(path.stat().st_size)
            if expected:
                self.assertNotEqual(
                    hashlib.sha256(path.read_bytes()).hexdigest(), expected, f"Retired branding at {relative}"
                )


if __name__ == "__main__":
    unittest.main()
