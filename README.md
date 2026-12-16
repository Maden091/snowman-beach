[![make.fun · u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)
[![rank](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/Maden091/snowman-beach/rank.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)
[![reward](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/Maden091/snowman-beach/reward.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)

# Melting Snowman Beach Ice-Cream Vendor

A 1024x1024 mid-century seaside poster illustration of a melting snowman on his first day working as a beach ice-cream vendor. Under a bright summer sun with rising heat shimmer, the snowman wears a paper vendor cap and striped apron while sweating into a blue melt puddle beneath his drooping carrot nose, waving with one twig arm and holding out a triple-scoop waffle cone with the other beside his striped-umbrella ice-cream cart as a sunglasses-wearing crab reaches up eagerly from the sand.

## Requirements

- Python 3 (standard library only: `math`, `os`, `struct`, `zlib`)
- No third-party packages, no Pillow, and no external assets (includes a custom 2x supersampled rasterizer and PNG encoder)

## Usage

Run the generator from this directory or via its full path:

```bash
python3 main.py
```

## Output

- If `/output` exists and is writable, the script writes `/output/snowman-beach.png`.
- It also writes `snowman-beach.png` into the script directory (and the current working directory if writable), serving as a fallback when `/output` is not present.
- `snowman-beach.png` is the included 1024x1024 rendered result generated directly by `main.py`.

## License

MIT — see [LICENSE](LICENSE).
