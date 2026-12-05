# SPDX-License-Identifier: MIT
"""Create software-rendered Gadget documentation samples from synthetic inputs."""

import argparse
from pathlib import Path
import runpy

from PIL import Image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    epd = runpy.run_path(str(args.checkout / "py" / "azazel_epd.py"))
    icon_dir = args.checkout / "icons" / "epd"
    args.output.mkdir(parents=True, exist_ok=True)
    for state, label in (
        ("portal", "PORTAL"),
        ("shield", "SHIELD"),
        ("scapegoat", "SCAPEGOAT"),
        ("warning", "SYNTHETIC ALERT"),
    ):
        if state == "warning":
            black, red = epd["render_warning"](label, icon_dir)
        else:
            black, red = epd["render_normal"](
                "Example Wi-Fi", icon_dir, signal=-62, risk_status="SAFE",
                suspicion=0, mode_label=label,
            )
        composite = Image.new("RGB", black.size)
        composite.putdata([
            (0, 0, 0) if b == 0 else (255, 0, 0) if r == 0 else (255, 255, 255)
            for b, r in zip(black.get_flattened_data(), red.get_flattened_data(), strict=True)
        ])
        composite.save(args.output / f"{state}-software-preview.png")


if __name__ == "__main__":
    main()
