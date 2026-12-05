"""Validate the EPD render layout without the Waveshare driver or panel."""

from pathlib import Path
import runpy
import unittest
from unittest.mock import patch

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipIf(Image is None, "Pillow is required for the EPD render tests")
class EpdLayoutTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.epd = runpy.run_path(str(ROOT / "py" / "azazel_epd.py"))

    def render(self, state, *args, **kwargs):
        labels, icons = {}, []
        draw_text = ImageDraw.ImageDraw.text
        paste = Image.Image.paste
        width, height = self.epd["EPD_WIDTH"], self.epd["EPD_HEIGHT"]

        def capture_text(draw, xy, text, *rest, **options):
            bounds = draw.textbbox(xy, text, font=options["font"])
            left, top, right, bottom = bounds
            self.assertTrue(0 <= left < right <= width, (text, bounds))
            self.assertTrue(0 <= top < bottom <= height, (text, bounds))
            labels[text] = bounds
            return draw_text(draw, xy, text, *rest, **options)

        def capture_paste(canvas, source, box=None, mask=None):
            if canvas.size == (width, height) and canvas.mode == "1":
                left, top = box
                icons.append((left, top, left + source.width, top + source.height))
            return paste(canvas, source, box, mask)

        with patch.object(ImageDraw.ImageDraw, "text", capture_text):
            with patch.object(Image.Image, "paste", capture_paste):
                layers = self.epd[f"render_{state}"](
                    *args, icon_dir=ROOT / "icons" / "epd", **kwargs
                )
        self.assertEqual([(layer.mode, layer.size) for layer in layers], [("1", (250, 122))] * 2)
        for text, (left, top, right, bottom) in labels.items():
            for x1, y1, x2, y2 in icons:
                self.assertTrue(
                    right <= x1 or x2 <= left or bottom <= y1 or y2 <= top,
                    (text, labels[text], (x1, y1, x2, y2)),
                )
        return labels

    def test_normal_fits_long_mode_and_ssid_and_shows_descenders(self):
        ssid = "Wide-WiFi-Network-" * 3
        labels = self.render(
            "normal", ssid, signal=-44, mode_label="W" * 12,
            risk_status="CONTAINED", suspicion=100,
        )
        mode, fitted_ssid = list(labels)[:2]
        self.assertTrue(mode.startswith("W"))
        self.assertTrue(fitted_ssid.startswith("Wide-WiFi"))
        self.assertTrue(fitted_ssid.endswith("..."))
        self.assertLess(labels[mode][3], labels[fitted_ssid][1])
        self.assertIn("State: CONTAINED", labels)
        self.assertIn("Suspicion: 100", labels)

    def test_warning_heading_clears_icons(self):
        labels = self.render("warning", "Suricata alert")
        self.assertEqual(set(labels), {"WARNING", "CAUTION", "SURICATA ALERT"})

    def test_danger_single_line_and_two_line_messages(self):
        for message, expected in (
            ("REMOVE DEVICE", ["REMOVE DEVICE"]),
            ("SURICATA ALERT", ["SURICATA", "ALERT"]),
        ):
            with self.subTest(message=message):
                labels = self.render("danger", message)
                self.assertEqual(list(labels), ["DANGER", *expected])
                if len(expected) == 2:
                    self.assertLessEqual(labels[expected[0]][3], labels[expected[1]][1])

    def test_stale_rows_fit(self):
        labels = self.render("stale", "NO UPDATE")
        self.assertEqual(list(labels), ["STALE", "NO UPDATE", "CHECK WEB PORTAL"])
        self.assertLess(labels["NO UPDATE"][3], labels["CHECK WEB PORTAL"][1])
