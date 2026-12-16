[![make.fun · u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)
[![rank](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/Maden091/snowman-beach/rank.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)
[![reward](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/Maden091/snowman-beach/reward.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)

# Snowman on His First Beach Job: The Melting Ice Cream Seller

A 1024x1024 original storybook illustration drawn entirely in code with Python and Pillow primitives—no external assets, no downloads, and no text or logos.

## Scene Description

On a blazing sunny beach day, a determined snowman stands beside his striped beach ice-cream cart for his very first shift. The cart's coral-and-cream scalloped umbrella shades the freezer box while leaving the snowman directly under the hot summer sun. He is visibly melting—thick drips hang from his chin, cheeks, stick arms, and apron waist; his bottom snowball sags into a wide glossy puddle on the warm sand with a fallen coal button resting in the water; his second coal button has slid crookedly down his chest; and his carrot nose droops steeply downward. Despite all of it, he wears an oversized retro vendor cap, a loose striped waist apron, and a crooked blank name badge, offering an intact two-scoop waffle cone with one stick arm while giving an enthusiastic thumbs-up and a brave, wide coal-pebble grin to a wide-eyed little beach crab holding up a shiny gold coin.

## How It Is Drawn

- **Pure Pillow Primitives**: Every shape—curved Catmull-Rom melting snowballs, cubic Bezier teardrops, scalloped umbrella gores, waffle cone crosshatching, puddle ripples, and crab customer—is constructed procedurally in `main.py` using `PIL.Image` and `PIL.ImageDraw`.
- **2x Supersampling**: The scene renders on a `2048x2048` internal canvas and downsamples with `Image.Resampling.LANCZOS` to `1024x1024` for crisp, hand-inked print-style anti-aliasing.
- **Deliberate Palette**: Uses a limited warm summer poster palette (golden sand, deep coastal teal sea, coral-red and cream accents, crisp cool-white snow with glacier-blue cel shading, and warm espresso outlines) with zero text or generic AI gradients.

## Run Command

```bash
python3 main.py
```

Running `main.py` from any working directory generates `snowman-beach.png` (`1024x1024`) next to `main.py` (falling back to the current working directory if the script directory is not writable).
