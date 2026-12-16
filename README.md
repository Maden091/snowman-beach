[![make.fun · u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)
[![rank](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/Maden091/snowman-beach/rank.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)
[![reward](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/Maden091/snowman-beach/reward.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)

# Snowman Beach v6

Entry for the make.fun visual bounty `u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10`.

![Snowman on his first beach job](snowman-beach.png)

## Visual Concept

A single-beat close-up editorial risograph poster built for instant 1-second readability at thumbnail size:

- **Subject:** The snowman's face fills ~70% of the full-bleed `1024x1024` frame, realizing too late that his first job is at the beach.
- **Comedy beat:** Wide eyes glancing sideways at a glaring oversized sun crowding the upper-right corner, a stiff "first day" coal-pebble smile while his sun-facing cheek melts in thick candle-wax drips, a drooping carrot nose, a crooked plain coral lifeguard cap, a small yellow duck floatie ring around his neck, and a trembling wooden twig hand giving a shaky thumbs-up.
- **Style & palette:** Textured risograph halftone and bold deep-navy ink contours with a vivid limited palette (turquoise, warm cream, coral, navy, and sun yellow), minimal beach color blocks, zero text, and no glossy 3D shading.

## Authorship & Tools

- **Artwork (`snowman-beach.png`):** Generated with Gemini Nano Banana image generation across multiple candidate variations, inspected at both full `1024x1024` resolution and small thumbnail scales (`180px`, `120px`, `80px`) to reject AI artifacts, and exported losslessly to `1024x1024` RGB PNG.
- **Entrypoint (`main.py`):** Pure Python standard library script with no third-party dependencies.

## Verification

Run safely from any working directory (including `/` and read-only filesystems):

```bash
cd / && python3 -P -s /path/to/snowman-beach-06/main.py
```

`main.py` validates the raw PNG signature, `1024x1024` `IHDR` header, per-chunk CRC-32 checksums, `IDAT` presence, and clean `IEND` termination of `snowman-beach.png`, then performs a best-effort export to `/output/snowman-beach.png` wrapped in `try/except OSError`.

## License

MIT — see [LICENSE](LICENSE).
