[![make.fun · u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)
[![rank](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/Maden091/snowman-beach/rank.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)
[![reward](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/Maden091/snowman-beach/reward.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)

# Snowman on His First Beach Job (v4)

Entry for the make.fun visual bounty **Snowman on his first beach job** (`u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10`).

## Artwork & Iteration Notes (v3 to v4)

- **Why v4 changed from v3:** v3 ranked #4295 of 4299 in round 1. Post-mortem showed the piece was a pale, low-contrast watercolor sitting on mostly empty cream paper with a small subject. In pairwise judging at thumbnail size, it disappeared beside saturated entries and its humor read too quietly.
- **v4 visual direction:** Full-bleed editorial risograph/screenprint poster with heavy uncoated paper grain, halftone shading, and thick dark navy-black ink outlines (no 3D gloss, no smooth airbrush gradients, no cream borders). Deep turquoise sea and sky fill the entire square behind a blazing yellow sun and warm sand, framing a close-up melting snowman that fills ~80% of the 1024x1024 frame.
- **Visual gag:** Wearing a plain coral-red lifeguard tank top and yellow whistle, the snowman melts hard in the heat with dripping snow, a drooping carrot nose, sliding coal buttons, flying sweat drops, and his fallen top hat adrift in the meltwater puddle below—holding a comically tiny striped umbrella with one stick arm while giving a determined, squeezed-eye thumbs-up with the other.

## Honest Tooling Credit

- The illustration in `snowman-beach.png` was generated with Google Gemini's **Nano Banana** image generation model across multiple prompted candidates, inspected at full 1024x1024 resolution and 160x160 thumbnail scale to reject broken umbrella/melting-cloth/mouth artifacts, and saved losslessly as an exact 1024x1024 RGB PNG.

## Files

- `snowman-beach.png` — Exact 1024x1024 RGB PNG artwork.
- `main.py` — Standard-library-only validator and best-effort exporter.
- `README.md` — Project notes and honest tooling disclosure.
- `LICENSE` — MIT License.

## Verification

Run from any working directory (including `/`) using isolated Python mode:

```bash
python3 -P -s /path/to/main.py
```

`main.py` checks the PNG signature, chunk bounds, per-chunk CRC32 checksums, `IHDR` dimensions (`1024x1024`), `IDAT` stream integrity, and `IEND` termination, then copies `snowman-beach.png` to `/output/entry.png` and `/output/snowman-beach.png` on a best-effort basis (exiting `0` even on a read-only filesystem).
