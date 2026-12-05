# Gadget e-paper software previews

These images are software renderings of synthetic input. They show an example
Wi-Fi name, a fixed signal value and an invented alert, using the current
forward [renderer candidate](https://github.com/01rabbit/Azazel-Gadget/tree/12e6e248a2eace8c4efd3ad8292669673a230845).
The candidate uses [original reproducible glyphs](https://github.com/01rabbit/Azazel-Gadget/pull/29)
and the [Stardos font and OFL pair](https://github.com/01rabbit/Azazel-Gadget/blob/12e6e248a2eace8c4efd3ad8292669673a230845/fonts/StardosStencil-OFL.txt).
The images show the software output. Physical e-paper readback remains separate.

To regenerate, check out that exact renderer revision. From the documentation
checkout run the following with CPython 3.12.14 and Pillow 13.0.0 installed:

```sh
python3 -B tools/render_epd_previews.py /path/to/renderer-checkout docs/images/epd-previews
```

The fixtures and compositing source are committed in the generator. The
[MIT license](MIT.txt) accompanies these documentation assets. The
[delivery test](../../../tests/test_preview_delivery.py) records the exact
PNG digests and rejects the earlier image bytes under any exported path.
The old e-paper composites, hardware photos and interface screenshots remain
in the [historical repository record](https://github.com/01rabbit/Azazel-Gadget/tree/93fcde377f4ffb0965d01481318c90f35f7aaa26).
