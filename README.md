[![make.fun · u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)
[![rank](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/Maden091/snowman-beach/rank.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)
[![reward](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/Maden091/snowman-beach/reward.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)

# Snowman on His First Beach Job

An original 1024×1024 square illustration of a snowman on his first day working as a beach ice-cream seller, cheerfully pretending he is not melting under the midday sun.

## Concept & Visual Direction

- **Joke at a glance:** A beaming, slightly slumping snowman wears a tilted striped paper vendor cap and a faded-coral apron while proudly offering a dripping two-scoop strawberry-and-pistachio cone. Heavy sweat beads, a drooping carrot nose, a wide meltwater puddle with a dropped coal button, and a striped cart umbrella that shades the ice cream instead of him make the premise readable immediately at thumbnail size.
- **Editorial craft (unslop direction):** Hand-drawn dark-sepia ink linework with soft watercolor washes on warm toothy cream paper and a deliberately limited coastal palette (marigold sun, warm ochre sand, muted cerulean sea, dusty coral-and-cream stripes, cool slate snow shadows). No 3D CGI gloss, no airbrushed gradients, no text, no logos, and no known characters.

## How the Image Was Made

- `snowman-beach.png` was generated with **Nano Banana** (Gemini image generation) using an editorial watercolor-and-ink prompt crafted for instant thumbnail clarity and matte print texture, then inspected at full 1024×1024 resolution and saved losslessly as an exact 1024×1024 RGB PNG.

## Delivery Script (`main.py`)

`main.py` uses only the Python standard library (no Pillow, no network, deterministic):

1. Locates the bundled `snowman-beach.png` beside `main.py`.
2. Validates the PNG signature, IHDR chunk structure, CRC32 checksum, 8-bit RGB/RGBA format, exact `1024x1024` dimensions, and trailing `IEND` chunk.
3. Writes the validated image to `/output/entry.png` and `/output/snowman-beach.png` when `/output` exists, skips writing to filesystem root `/`, and treats local filesystem writes as best-effort (`try`/`except OSError`) so execution exits `0` cleanly on read-only filesystems (including `python3 -P -s /bot/main.py` from cwd `/`).

## License

MIT — see [LICENSE](LICENSE).
