"""Verify the synthetic EPD illustrations and exclusion of retired bytes."""

import hashlib
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PREVIEWS = ROOT / "docs" / "images" / "epd-previews"
RETIRED = {
    1_489: "8d34ddd5addfd7a6f1a3dc164b74723cd9183498f4050c042e66e3568c3dc050",
    1_566: "54f4b61cf5532e7e469ade32cac4a4390463ba9546e9966d25d484ba2cfecaa5",
    1_706: "5c1ee119758b8ee8fdeffb1bd96fd8c4c385f4d22780fc08c24afa342387ea7b",
    1_911: "a0a590da127569aab65ecd78f8507490dbc000a745335113ec4a3be5a37729df",
    230_032: "6025a0a6d7493c092195a94f9afd1f5e6e620ad20fbdd72481fcde38b4a8202f",
    341_610: "541493af2186e6ac932db6a61f6dc245854dccb3d6a241bcc530ef3e63d20905",
    469_257: "c8a8ed350e613e0c3a23a06f90f2daaac5bc1022ae5c89ab04a1f748d0f6fc01",
    705_325: "814129e0e5d5326efa411b5a991abcb7b256607a918362e797c3fc6501839b71",
    3_364_688: "039a3440c116c9725a0c2d5b2f2be946142374b1a463fbebc1b32189c127ca2f",
    4_228_582: "a9d1c26822f578e7d47a2f183e488385df4d8d7d45225ab431376551988ca174",
}
SYNTHETIC = {
    "portal": "00937312b81c40806f874b52aaa39cc6b1450e3cf2f491d9df3462f6b7d696ba",
    "scapegoat": "f77f67301f37a12b679f2ef4184a7f7d422ebbb903b3875c315aa34384b92e0a",
    "shield": "a744aba8fbfb4d3778eceb7ecfc154eb51b3ace8e36f66eda504a0a8c3096c28",
    "warning": "b34dd5881fc104c55c23058cceba21a05b287bbf8820d09f89337052d30404c4",
}


class PreviewDeliveryTest(unittest.TestCase):
    def test_preview_hashes(self):
        for mode, expected in SYNTHETIC.items():
            with self.subTest(preview=mode):
                data = (PREVIEWS / f"{mode}-software-preview.png").read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), expected)

    def test_retired_bytes_are_absent(self):
        for path in ROOT.rglob("*"):
            relative = path.relative_to(ROOT)
            if ".git" in relative.parts or not path.is_file():
                continue
            expected = RETIRED.get(path.stat().st_size)
            if expected:
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                self.assertNotEqual(digest, expected, f"Retired image at {relative}")


if __name__ == "__main__":
    unittest.main()
