#!/usr/bin/env python3
"""Generate 'Snowman on His First Beach Job: The Melting Ice Cream Seller' (1024x1024).

Draws a flat-inked storybook beach illustration purely with Pillow primitives
at 2x supersampling (2048x2048 -> 1024x1024 LANCZOS). No external assets,
no downloads, and zero text or logos.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Iterable, Sequence, Tuple

from PIL import Image, ImageDraw

Point = Tuple[float, float]
Color = Tuple[int, int, int] | Tuple[int, int, int, int]

# Output and supersampling dimensions
OUT_SIZE = 1024
SCALE = 2
W = OUT_SIZE * SCALE
H = OUT_SIZE * SCALE

# Deliberate limited summer-poster palette (no generic AI neon/rainbow gradients)
INK = (36, 30, 32)  # Warm deep espresso outline
INK_SOFT = (74, 58, 52)

SKY_TOP = (84, 168, 192)
SKY_UPPER = (106, 184, 204)
SKY_MID = (138, 206, 218)
SKY_LOWER = (176, 222, 226)
SKY_LOW = (214, 236, 228)
CLOUD_FILL = (252, 249, 240)
CLOUD_SHADOW = (224, 236, 236)

SUN_RAY = (248, 222, 138, 92)
SUN_HALO = (252, 228, 148, 115)
SUN_OUTER = (245, 168, 52)
SUN_INNER = (255, 214, 92)
SUN_CORE = (255, 242, 178)
HEAT_LINE = (244, 174, 72)

SEA_DEEP = (26, 114, 134)
SEA_MID = (38, 142, 158)
SEA_LIGHT = (68, 172, 182)
FOAM = (245, 252, 252)

SAND_MAIN = (244, 204, 134)
SAND_WARM = (232, 185, 110)
SAND_SHADOW = (198, 148, 82)
SAND_WET = (176, 124, 64)
SAND_PEBBLE = (212, 164, 96)

PUDDLE_BASE = (112, 200, 226)
PUDDLE_MID = (164, 226, 242)
PUDDLE_SHINE = (238, 253, 255)
PUDDLE_REFLECT_SNOW = (216, 242, 248)

SNOW_MAIN = (249, 252, 255)
SNOW_SHADOW = (202, 228, 244)
SNOW_DEEP = (158, 198, 224)
DRIP_FILL = (174, 226, 244)
DRIP_SHINE = (246, 253, 255)

CORAL = (224, 86, 68)
CORAL_DARK = (180, 60, 48)
CORAL_WET = (152, 54, 48)
CREAM = (253, 246, 232)
CREAM_SHADOW = (232, 220, 198)
CREAM_WET = (206, 212, 206)

CART_BODY = (232, 245, 238)
CART_SHADE = (196, 222, 212)
CART_METAL = (196, 212, 218)
CART_METAL_HI = (234, 244, 248)
WOOD = (184, 118, 66)
WOOD_DARK = (138, 84, 44)
TWIG = (122, 74, 44)
TWIG_LIGHT = (158, 102, 62)

CARROT = (242, 118, 34)
CARROT_SHADOW = (198, 82, 18)
COAL = (44, 42, 46)
COAL_HI = (116, 116, 124)
BLUSH = (242, 144, 134)

CONE_WAFFLE = (224, 162, 84)
CONE_DARK = (178, 118, 52)
SCOOP_PINK = (244, 148, 166)
SCOOP_PINK_SHADE = (214, 112, 134)
SCOOP_VANILLA = (255, 246, 214)
SCOOP_VANILLA_SHADE = (234, 218, 174)
CHERRY = (212, 46, 54)

CRAB_RED = (230, 74, 54)
CRAB_DARK = (184, 50, 36)
CRAB_BELLY = (248, 158, 120)
COIN_GOLD = (248, 198, 66)
COIN_DARK = (206, 146, 36)

BADGE_TEAL = (34, 136, 148)


def sx(v: float) -> float:
    return v * SCALE


def sp(pt: Point) -> Tuple[float, float]:
    return (pt[0] * SCALE, pt[1] * SCALE)


def spts(pts: Iterable[Point]) -> list[Tuple[float, float]]:
    return [(x * SCALE, y * SCALE) for x, y in pts]


def cubic_bezier(p0: Point, p1: Point, p2: Point, p3: Point, steps: int = 24) -> list[Point]:
    out: list[Point] = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = (mt**3) * p0[0] + 3 * (mt**2) * t * p1[0] + 3 * mt * (t**2) * p2[0] + (t**3) * p3[0]
        y = (mt**3) * p0[1] + 3 * (mt**2) * t * p1[1] + 3 * mt * (t**2) * p2[1] + (t**3) * p3[1]
        out.append((x, y))
    return out


def quad_bezier(p0: Point, p1: Point, p2: Point, steps: int = 18) -> list[Point]:
    out: list[Point] = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = (mt**2) * p0[0] + 2 * mt * t * p1[0] + (t**2) * p2[0]
        y = (mt**2) * p0[1] + 2 * mt * t * p1[1] + (t**2) * p2[1]
        out.append((x, y))
    return out


def smooth_closed_curve(control_pts: Sequence[Point], samples_per_seg: int = 16) -> list[Point]:
    """Generate a smooth closed Catmull-Rom spline through control points."""
    n = len(control_pts)
    result: list[Point] = []
    for i in range(n):
        p0 = control_pts[(i - 1) % n]
        p1 = control_pts[i]
        p2 = control_pts[(i + 1) % n]
        p3 = control_pts[(i + 2) % n]
        for j in range(samples_per_seg):
            t = j / samples_per_seg
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * (
                (2 * p1[0])
                + (-p0[0] + p2[0]) * t
                + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                (2 * p1[1])
                + (-p0[1] + p2[1]) * t
                + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3
            )
            result.append((x, y))
    return result


def stroke_closed(draw: ImageDraw.ImageDraw, pts: Sequence[Point], width: float = 4.5, color: Color = INK) -> None:
    scaled = spts(pts)
    if len(scaled) < 2:
        return
    closed = list(scaled) + [scaled[0]]
    w = max(1, int(round(width * SCALE)))
    draw.line(closed, fill=color, width=w, joint="curve")


def stroke_open(draw: ImageDraw.ImageDraw, pts: Sequence[Point], width: float = 4.5, color: Color = INK) -> None:
    scaled = spts(pts)
    if len(scaled) < 2:
        return
    w = max(1, int(round(width * SCALE)))
    draw.line(scaled, fill=color, width=w, joint="curve")
    r = w / 2.0
    for x, y in (scaled[0], scaled[-1]):
        draw.ellipse((x - r, y - r, x + r, y + r), fill=color)


def inked_polygon(
    draw: ImageDraw.ImageDraw,
    pts: Sequence[Point],
    fill: Color,
    outline: Color = INK,
    width: float = 4.5,
) -> None:
    scaled = spts(pts)
    draw.polygon(scaled, fill=fill)
    if width > 0:
        stroke_closed(draw, pts, width=width, color=outline)


def inked_ellipse(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    fill: Color | None,
    outline: Color = INK,
    width: float = 4.5,
) -> None:
    box = (sx(cx - rx), sx(cy - ry), sx(cx + rx), sx(cy + ry))
    w = max(1, int(round(width * SCALE))) if width > 0 else 0
    draw.ellipse(box, fill=fill, outline=outline if w else None, width=w)


def draw_teardrop(
    draw: ImageDraw.ImageDraw,
    tip_x: float,
    tip_y: float,
    length: float,
    radius: float,
    fill: Color = DRIP_FILL,
    outline: Color = INK,
    width: float = 3.2,
    angle_deg: float = 0.0,
) -> None:
    """Draw a glossy teardrop pointing upward at (tip_x, tip_y) hanging down."""
    rad = math.radians(angle_deg)
    cos_a, sin_a = math.cos(rad), math.sin(rad)

    def rot(dx: float, dy: float) -> Point:
        return (tip_x + dx * cos_a - dy * sin_a, tip_y + dx * sin_a + dy * cos_a)

    # Local coordinates: tip at (0,0), bulbous bottom around (0, length - radius)
    c_y = length - radius
    pts: list[Point] = []
    pts.extend(cubic_bezier(rot(0, 0), rot(radius * 0.25, c_y * 0.45), rot(radius, c_y - radius * 0.4), rot(radius, c_y), 14))
    for i in range(1, 17):
        ang = math.pi * (i / 16.0)
        pts.append(rot(math.cos(ang) * radius, c_y + math.sin(ang) * radius))
    pts.extend(cubic_bezier(rot(-radius, c_y), rot(-radius, c_y - radius * 0.4), rot(-radius * 0.25, c_y * 0.45), rot(0, 0), 14))

    inked_polygon(draw, pts, fill=fill, outline=outline, width=width)
    # Specular highlight
    hx, hy = rot(-radius * 0.34, c_y + radius * 0.02)
    inked_ellipse(draw, hx, hy, radius * 0.24, radius * 0.34, fill=DRIP_SHINE, width=0)


def draw_sky_and_sun(img: Image.Image, draw: ImageDraw.ImageDraw) -> None:
    # Smoothly stepped poster sky bands (calm coastal silkscreen look)
    draw.rectangle((0, 0, W, sx(88)), fill=SKY_TOP)
    draw.rectangle((0, sx(88), W, sx(162)), fill=SKY_UPPER)
    draw.rectangle((0, sx(162), W, sx(226)), fill=SKY_MID)
    draw.rectangle((0, sx(226), W, sx(282)), fill=SKY_LOWER)
    draw.rectangle((0, sx(282), W, sx(336)), fill=SKY_LOW)

    # Full-reach graphic sunbeams clipped cleanly above the ocean horizon (no blunt mid-sky cutoffs)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    sun_cx, sun_cy = 124.0, 122.0
    num_rays = 12
    for i in range(num_rays):
        a1 = math.radians(i * (360.0 / num_rays) - 7.5)
        a2 = math.radians(i * (360.0 / num_rays) + 7.5)
        r_len = 1350.0
        p1 = (sun_cx, sun_cy)
        p2 = (sun_cx + math.cos(a1) * r_len, sun_cy + math.sin(a1) * r_len)
        p3 = (sun_cx + math.cos(a2) * r_len, sun_cy + math.sin(a2) * r_len)
        odraw.polygon(spts([p1, p2, p3]), fill=SUN_RAY)
    # Soft warm sun halo ring
    odraw.ellipse(
        (sx(sun_cx - 108), sx(sun_cy - 108), sx(sun_cx + 108), sx(sun_cy + 108)),
        fill=SUN_HALO,
    )
    # Clip rays strictly to the sky region above y=330
    odraw.rectangle((0, sx(330), W, H), fill=(0, 0, 0, 0))
    img.alpha_composite(overlay)

    # Blazing summer sun
    inked_ellipse(draw, sun_cx, sun_cy, 76, 76, fill=SUN_OUTER, width=4.5)
    inked_ellipse(draw, sun_cx, sun_cy, 62, 62, fill=SUN_INNER, width=0)
    inked_ellipse(draw, sun_cx - 10, sun_cy - 10, 34, 34, fill=SUN_CORE, width=0)

    # Graphic short heat-dash rays around sun perimeter
    for i in range(12):
        ang = math.radians(i * 30.0 + 15.0)
        r0 = 88.0
        r1 = 114.0 if i % 2 == 0 else 104.0
        p0 = (sun_cx + math.cos(ang) * r0, sun_cy + math.sin(ang) * r0)
        p1 = (sun_cx + math.cos(ang) * r1, sun_cy + math.sin(ang) * r1)
        stroke_open(draw, [p0, p1], width=5.5, color=SUN_OUTER)

    # Subtle wavy heat-shimmer lines rising cleanly beside the melting snowman's cap
    for hx, hy in [(238, 246), (456, 242), (474, 214)]:
        wave = quad_bezier((hx, hy), (hx + 9, hy - 14), (hx + 1, hy - 28))
        wave2 = quad_bezier((hx + 1, hy - 28), (hx - 7, hy - 42), (hx + 3, hy - 54))
        stroke_open(draw, wave + wave2[1:], width=3.2, color=HEAT_LINE)

    # Clean unified storybook clouds (soft underside shading, zero stray lines)
    def draw_cloud(cx: float, cy: float, scale: float) -> None:
        pts = smooth_closed_curve(
            [
                (cx - 58 * scale, cy + 16 * scale),
                (cx - 66 * scale, cy + 2 * scale),
                (cx - 46 * scale, cy - 16 * scale),
                (cx - 20 * scale, cy - 34 * scale),
                (cx + 14 * scale, cy - 30 * scale),
                (cx + 40 * scale, cy - 16 * scale),
                (cx + 64 * scale, cy + 2 * scale),
                (cx + 56 * scale, cy + 18 * scale),
                (cx, cy + 20 * scale),
            ],
            14,
        )
        draw.polygon(spts(pts), fill=CLOUD_FILL)
        shade_pts = smooth_closed_curve(
            [
                (cx - 52 * scale, cy + 16 * scale),
                (cx - 32 * scale, cy + 8 * scale),
                (cx + 8 * scale, cy + 10 * scale),
                (cx + 48 * scale, cy + 6 * scale),
                (cx + 54 * scale, cy + 16 * scale),
                (cx, cy + 19 * scale),
            ],
            10,
        )
        draw.polygon(spts(shade_pts), fill=CLOUD_SHADOW)

    draw_cloud(852, 108, 1.18)
    draw_cloud(590, 134, 0.72)


def draw_ocean_and_beach(draw: ImageDraw.ImageDraw) -> None:
    # Deep coastal teal ocean
    draw.rectangle((0, sx(330), W, sx(465)), fill=SEA_DEEP)
    draw.rectangle((0, sx(372), W, sx(465)), fill=SEA_MID)
    draw.rectangle((0, sx(416), W, sx(465)), fill=SEA_LIGHT)

    # Crisp horizon line
    stroke_open(draw, [(0, 330), (1024, 330)], width=3.5, color=INK)

    # Minimal crisp wave glints
    waves = [
        (42, 356, 56),
        (172, 372, 42),
        (536, 366, 54),
        (676, 392, 48),
        (898, 366, 68),
        (78, 408, 64),
        (932, 410, 52),
    ]
    for wx, wy, wlen in waves:
        stroke_open(draw, [(wx, wy), (wx + wlen, wy)], width=3.0, color=FOAM)

    # Tiny distant sailboat in open ocean horizon between snowman and umbrella (zero overlap!)
    bx, by = 506, 326
    inked_polygon(draw, [(bx - 20, by), (bx + 20, by), (bx + 13, by + 9), (bx - 14, by + 9)], fill=CORAL, width=2.4)
    inked_polygon(draw, [(bx, by - 2), (bx, by - 34), (bx + 18, by - 5)], fill=CREAM, width=2.4)
    inked_polygon(draw, [(bx - 3, by - 3), (bx - 3, by - 26), (bx - 15, by - 6)], fill=CLOUD_SHADOW, width=2.4)

    # Warm golden beach sand with gentle curved shoreline
    shore_pts: list[Point] = [(0, 1024), (0, 464)]
    for i in range(0, 33):
        x = i * (1024.0 / 32.0)
        y = 462.0 + math.sin(i * 0.48) * 7.5 + math.cos(i * 0.22) * 4.0
        shore_pts.append((x, y))
    shore_pts.append((1024, 1024))
    draw.polygon(spts(shore_pts), fill=SAND_MAIN)

    # White surf foam ribbon along shoreline
    foam_top = shore_pts[1:-1]
    foam_poly = list(foam_top) + [(x, y - 13) for x, y in reversed(foam_top)]
    draw.polygon(spts(foam_poly), fill=FOAM)
    stroke_open(draw, foam_top, width=3.0, color=SEA_MID)

    # Warm sand contour bands for depth
    dune1: list[Point] = [(0, 1024), (0, 620)]
    for i in range(0, 21):
        x = i * (1024.0 / 20.0)
        y = 630.0 + math.sin(i * 0.35 + 1.0) * 18.0
        dune1.append((x, y))
    dune1.append((1024, 1024))
    draw.polygon(spts(dune1), fill=SAND_WARM)

    # Lighter foreground sand patch so puddle & crab pop
    dune2: list[Point] = [(0, 1024), (0, 745)]
    for i in range(0, 21):
        x = i * (1024.0 / 20.0)
        y = 755.0 + math.cos(i * 0.30) * 16.0
        dune2.append((x, y))
    dune2.append((1024, 1024))
    draw.polygon(spts(dune2), fill=SAND_MAIN)

    # Distant quiet beach umbrella on far-left shore (context without clutter)
    ux, uy = 86, 488
    stroke_open(draw, [(ux, uy), (ux + 8, uy - 58)], width=3.5, color=WOOD_DARK)
    dome = [
        (ux - 36, uy - 48),
        (ux - 22, uy - 68),
        (ux + 10, uy - 72),
        (ux + 38, uy - 60),
        (ux + 48, uy - 38),
    ]
    inked_polygon(draw, dome, fill=CORAL, width=3.0)
    inked_polygon(draw, [(ux - 10, uy - 69), (ux + 10, uy - 72), (ux + 18, uy - 44), (ux - 8, uy - 46)], fill=CREAM, width=2.5)
    # Tiny shadow under distant umbrella
    inked_ellipse(draw, ux + 4, uy + 4, 34, 8, fill=SAND_SHADOW, width=0)

    # Subtle sand speckles and pebbles
    speckles = [
        (68, 560, 4), (125, 610, 3), (48, 705, 5), (96, 785, 4),
        (168, 958, 5), (275, 976, 4), (445, 968, 5), (605, 945, 4),
        (680, 974, 5), (946, 948, 4), (968, 725, 4), (912, 540, 3),
        (518, 520, 3), (205, 515, 3),
    ]
    for px, py, pr in speckles:
        inked_ellipse(draw, px, py, pr * 1.3, pr * 0.75, fill=SAND_PEBBLE, width=0)

    # Cute little coral starfish on bottom-left sand
    stx, sty = 104, 922
    star_pts: list[Point] = []
    for i in range(10):
        ang = math.radians(i * 36.0 - 18.0)
        r = 28.0 if i % 2 == 0 else 12.0
        star_pts.append((stx + math.cos(ang) * r, sty + math.sin(ang) * r * 0.72))
    inked_ellipse(draw, stx + 3, sty + 6, 26, 14, fill=SAND_SHADOW, width=0)
    inked_polygon(draw, star_pts, fill=CORAL, width=3.2)
    inked_ellipse(draw, stx, sty, 5, 4, fill=CREAM, width=0)


def draw_melt_puddle(draw: ImageDraw.ImageDraw) -> None:
    """Draw a large, glossy, unmistakable melt puddle under the snowman."""
    # Organic puddle contour around snowman base
    ctrl = [
        (150, 818),
        (195, 766),
        (295, 750),
        (430, 756),
        (536, 786),
        (556, 838),
        (500, 892),
        (405, 910),
        (285, 924),
        (185, 902),
        (134, 864),
    ]
    puddle_pts = smooth_closed_curve(ctrl, 16)

    # Wet dark sand halo right outside the puddle
    wet_ctrl = [(x + (x - 345) * 0.08, y + (y - 835) * 0.14 + 4) for x, y in ctrl]
    wet_pts = smooth_closed_curve(wet_ctrl, 16)
    draw.polygon(spts(wet_pts), fill=SAND_WET)

    # Main cyan water puddle
    inked_polygon(draw, puddle_pts, fill=PUDDLE_BASE, outline=INK, width=4.0)

    # Lighter inner water highlight zone
    inner_ctrl = [(345 + (x - 345) * 0.80, 832 + (y - 835) * 0.76) for x, y in ctrl]
    inner_pts = smooth_closed_curve(inner_ctrl, 14)
    draw.polygon(spts(inner_pts), fill=PUDDLE_MID)

    # Subtle shimmering water-reflection ripples in the front puddle water
    inked_ellipse(draw, 344, 868, 96, 22, fill=PUDDLE_REFLECT_SNOW, width=0)
    stroke_open(draw, [(302, 868), (386, 868)], width=4.5, color=PUDDLE_MID)
    stroke_open(draw, [(320, 878), (370, 878)], width=3.8, color=PUDDLE_SHINE)

    # Crisp specular sheen ribbons on water surface
    stroke_open(draw, quad_bezier((174, 852), (226, 882), (298, 892)), width=6.0, color=PUDDLE_SHINE)
    stroke_open(draw, quad_bezier((384, 890), (452, 882), (504, 854)), width=5.5, color=PUDDLE_SHINE)
    inked_ellipse(draw, 220, 834, 18, 6, fill=PUDDLE_SHINE, width=0)
    inked_ellipse(draw, 476, 822, 16, 5, fill=PUDDLE_SHINE, width=0)

    # Secondary small drip puddle below outstretched arm/cone side (clear of cart wheel!)
    sub_ctrl = [(544, 880), (578, 874), (602, 890), (586, 910), (548, 908), (532, 894)]
    sub_wet = [(567 + (x - 567) * 1.15, 892 + (y - 892) * 1.2 + 3) for x, y in sub_ctrl]
    draw.polygon(spts(smooth_closed_curve(sub_wet, 10)), fill=SAND_WET)
    inked_polygon(draw, smooth_closed_curve(sub_ctrl, 10), fill=PUDDLE_BASE, width=3.5)
    inked_ellipse(draw, 566, 888, 13, 4.5, fill=PUDDLE_SHINE, width=0)

    # Fallen coal button sitting inside the front-left melt puddle with double ripple rings!
    bx, by = 224, 876
    inked_ellipse(draw, bx, by + 2, 34, 13, fill=None, outline=PUDDLE_SHINE, width=2.4)
    inked_ellipse(draw, bx, by + 2, 22, 8.5, fill=PUDDLE_MID, outline=PUDDLE_SHINE, width=2.4)
    inked_ellipse(draw, bx, by, 13, 10, fill=COAL, outline=INK, width=3.2)
    inked_ellipse(draw, bx - 4, by - 3, 4, 2.5, fill=COAL_HI, width=0)


def draw_ice_cream_cart(draw: ImageDraw.ImageDraw) -> None:
    """Draw the vintage beach ice-cream cart on the right with shading umbrella."""
    # Cart shifted slightly higher & right so crab customer has crisp breathing room below!
    dx, dy = 14.0, -34.0

    # Ground cast shadow beneath cart & umbrella shade zone (snow stays exposed in bright sun!)
    inked_ellipse(draw, 766 + dx, 824 + dy, 184, 34, fill=SAND_SHADOW, width=0)

    # Umbrella pole rising from cart center-back (tilted right so it shades the cart, NOT the snowman)
    pole_bot = (756 + dx, 558 + dy)
    pole_top = (776 + dx, 226 + dy * 0.5)
    stroke_open(draw, [pole_bot, pole_top], width=13.0, color=INK)
    stroke_open(draw, [pole_bot, pole_top], width=7.0, color=WOOD)

    # Striped scalloped beach umbrella canopy above the cart
    rim_pts = [
        (578 + dx, 294),
        (654 + dx, 284),
        (734 + dx, 278),
        (814 + dx, 280),
        (892 + dx, 288),
        (962 + dx, 304),
    ]
    apex = (774 + dx, 168)

    # Underside shadow dome of umbrella
    under_poly = [rim_pts[0], (668 + dx, 306), (776 + dx, 308), (882 + dx, 310), rim_pts[-1], (868 + dx, 276), (676 + dx, 272)]
    inked_polygon(draw, under_poly, fill=CORAL_DARK, width=4.0)

    # Each striped gore
    for i in range(5):
        p_left = rim_pts[i]
        p_right = rim_pts[i + 1]
        mid_l = ((apex[0] + p_left[0]) * 0.5 - (3 - i) * 12, (apex[1] + p_left[1]) * 0.5 - 24)
        mid_r = ((apex[0] + p_right[0]) * 0.5 - (2 - i) * 12, (apex[1] + p_right[1]) * 0.5 - 24)
        left_edge = quad_bezier(apex, mid_l, p_left, 14)
        right_edge = list(reversed(quad_bezier(apex, mid_r, p_right, 14)))
        scallop_mid = ((p_left[0] + p_right[0]) * 0.5, (p_left[1] + p_right[1]) * 0.5 + 14)
        bottom_edge = quad_bezier(p_left, scallop_mid, p_right, 12)
        gore_poly = left_edge + bottom_edge[1:] + right_edge[1:]
        fill = CORAL if i % 2 == 0 else CREAM
        inked_polygon(draw, gore_poly, fill=fill, width=4.2)

    # Wooden finial knob on top of umbrella
    inked_ellipse(draw, apex[0], apex[1] - 6, 12, 11, fill=WOOD, width=4.0)

    def draw_wheel(cx: float, cy: float, r: float) -> None:
        inked_ellipse(draw, cx, cy, r, r, fill=INK, width=0)
        inked_ellipse(draw, cx, cy, r - 6, r - 6, fill=CORAL, width=3.5)
        inked_ellipse(draw, cx, cy, r - 14, r - 14, fill=CREAM, width=3.5)
        for k in range(8):
            ang = math.radians(k * 45.0 + 12.0)
            p1 = (cx + math.cos(ang) * 10, cy + math.sin(ang) * 10)
            p2 = (cx + math.cos(ang) * (r - 15), cy + math.sin(ang) * (r - 15))
            stroke_open(draw, [p1, p2], width=3.8, color=WOOD_DARK)
        inked_ellipse(draw, cx, cy, 11, 11, fill=WOOD, width=3.5)

    # Push handle on left side of cart (cleanly spaced from snowman's drip!)
    stroke_open(draw, [(594 + dx, 580 + dy), (558 + dx, 568 + dy), (548 + dx, 594 + dy)], width=11.0, color=INK)
    stroke_open(draw, [(594 + dx, 580 + dy), (558 + dx, 568 + dy), (548 + dx, 594 + dy)], width=5.5, color=WOOD)
    inked_ellipse(draw, 548 + dx, 594 + dy, 9, 9, fill=CORAL, width=3.2)

    # Cart freezer cabinet body
    side_box = [(588 + dx, 558 + dy), (626 + dx, 568 + dy), (626 + dx, 766 + dy), (588 + dx, 748 + dy)]
    inked_polygon(draw, side_box, fill=CART_SHADE, width=4.5)

    front_box = [(626 + dx, 568 + dy), (924 + dx, 568 + dy), (918 + dx, 766 + dy), (626 + dx, 766 + dy)]
    inked_polygon(draw, front_box, fill=CART_BODY, width=4.5)

    # Decorative coral waist stripe across cart body
    stripe_front = [(626 + dx, 606 + dy), (922 + dx, 606 + dy), (921 + dx, 634 + dy), (626 + dx, 634 + dy)]
    inked_polygon(draw, stripe_front, fill=CORAL, width=3.5)
    stripe_side = [(588 + dx, 594 + dy), (626 + dx, 606 + dy), (626 + dx, 634 + dy), (588 + dx, 620 + dy)]
    inked_polygon(draw, stripe_side, fill=CORAL_DARK, width=3.5)

    # Lower wood trim bar
    trim_front = [(622 + dx, 746 + dy), (922 + dx, 746 + dy), (920 + dx, 770 + dy), (622 + dx, 770 + dy)]
    inked_polygon(draw, trim_front, fill=WOOD, width=4.0)

    # Stainless steel freezer lid top counter
    lid_top = [(580 + dx, 542 + dy), (916 + dx, 542 + dy), (932 + dx, 568 + dy), (620 + dx, 568 + dy)]
    inked_polygon(draw, lid_top, fill=CART_METAL_HI, width=4.5)
    lid_lip = [(620 + dx, 568 + dy), (932 + dx, 568 + dy), (932 + dx, 580 + dy), (620 + dx, 580 + dy)]
    inked_polygon(draw, lid_lip, fill=CART_METAL, width=4.0)

    # Two circular freezer tub lids + small brass service bell on top counter
    for lx in (682 + dx, 838 + dx):
        inked_ellipse(draw, lx, 554 + dy, 34, 8, fill=CART_METAL, width=3.0)
        inked_ellipse(draw, lx, 549 + dy, 10, 4, fill=INK, width=0)
    # Tiny shiny brass counter bell on right corner
    bell_x, bell_y = 898 + dx, 548 + dy
    inked_ellipse(draw, bell_x, bell_y, 14, 11, fill=COIN_GOLD, width=3.0)
    draw.rectangle((sx(bell_x - 16), sx(bell_y + 1), sx(bell_x + 16), sx(bell_y + 7)), fill=WOOD_DARK)
    stroke_open(draw, [(bell_x - 16, bell_y + 2), (bell_x + 16, bell_y + 2)], width=3.0, color=INK)
    inked_ellipse(draw, bell_x, bell_y - 12, 4, 3, fill=COIN_GOLD, width=2.2)

    # Crisp cream-and-coral ice-cream cone emblem on front panel (FIXED: fill=None for outer ring, ZERO TEXT!)
    em_cx, em_cy = 774 + dx, 690 + dy
    inked_ellipse(draw, em_cx, em_cy, 46, 46, fill=CREAM, outline=INK, width=4.0)
    inked_ellipse(draw, em_cx, em_cy, 39, 39, fill=CREAM, outline=CORAL, width=4.8)
    # Mini cone inside medallion
    inked_polygon(draw, [(em_cx - 13, em_cy - 1), (em_cx + 13, em_cy - 1), (em_cx, em_cy + 28)], fill=CONE_WAFFLE, width=2.8)
    inked_ellipse(draw, em_cx - 7, em_cy - 8, 11, 10, fill=SCOOP_PINK, width=2.5)
    inked_ellipse(draw, em_cx + 7, em_cy - 8, 11, 10, fill=SCOOP_VANILLA, width=2.5)
    inked_ellipse(draw, em_cx, em_cy - 18, 11, 10, fill=SCOOP_PINK, width=2.5)
    inked_ellipse(draw, em_cx, em_cy - 28, 4.2, 4.2, fill=CHERRY, width=2.0)

    # Front wheels (grounded cleanly above the foreground crab!)
    draw_wheel(664 + dx, 782 + dy, 50)
    draw_wheel(860 + dx, 780 + dy, 48)


def draw_snowman_vendor(draw: ImageDraw.ImageDraw) -> None:
    """Draw the melting snowman hero: plump slumped snowballs, fused ooze drips, apron, blank badge, brave grin."""
    # --- 1. BOTTOM SNOWBALL (plump, heavily slumped & oozing into the puddle!) ---
    bot_ctrl = [
        (206, 706),
        (242, 628),
        (344, 616),
        (448, 634),
        (486, 714),
        (518, 790),
        (482, 838),
        (430, 822),
        (396, 850),
        (346, 834),
        (294, 854),
        (246, 832),
        (194, 838),
        (170, 788),
    ]
    bot_pts = smooth_closed_curve(bot_ctrl, 16)
    draw.polygon(spts(bot_pts), fill=SNOW_MAIN)

    # Glacier-blue cel-shaded shadow along right/bottom curve
    bot_shade = [
        (402, 630),
        (452, 646),
        (488, 720),
        (514, 790),
        (480, 836),
        (430, 822),
        (396, 848),
        (348, 832),
        (376, 782),
        (416, 714),
    ]
    draw.polygon(spts(smooth_closed_curve(bot_shade, 12)), fill=SNOW_SHADOW)
    # Soft wet-slush rim along bottom edge meeting puddle
    stroke_open(draw, [(186, 822), (246, 834), (294, 850), (346, 834), (396, 846), (480, 832)], width=11.0, color=SNOW_DEEP)
    stroke_closed(draw, bot_pts, width=5.2, color=INK)

    # --- 2. MIDDLE SNOWBALL (plump rounded pear-belly, clearly pinched at neck!) ---
    mid_ctrl = [
        (222, 542),
        (244, 456),
        (292, 424),
        (344, 418),
        (398, 426),
        (448, 460),
        (472, 546),
        (458, 628),
        (404, 666),
        (342, 664),
        (274, 666),
        (224, 622),
    ]
    mid_pts = smooth_closed_curve(mid_ctrl, 16)
    draw.polygon(spts(mid_pts), fill=SNOW_MAIN)

    # Cel-shaded shadow on right flank of middle snowball
    mid_shade = [
        (388, 428),
        (444, 462),
        (468, 546),
        (454, 624),
        (398, 662),
        (364, 650),
        (402, 588),
        (410, 502),
    ]
    draw.polygon(spts(smooth_closed_curve(mid_shade, 12)), fill=SNOW_SHADOW)
    stroke_closed(draw, mid_pts, width=5.2, color=INK)

    # --- 3. COAL BUTTONS (one steady, one visibly SLID DOWN with a wet trail!) ---
    inked_ellipse(draw, 352, 476, 12.5, 12.5, fill=COAL, width=3.5)
    inked_ellipse(draw, 348, 472, 3.8, 3.2, fill=COAL_HI, width=0)

    # Slid-down second button with glistening melt-slide groove above it
    stroke_open(draw, quad_bezier((356, 514), (380, 540), (398, 574)), width=8.5, color=DRIP_FILL)
    stroke_open(draw, quad_bezier((356, 514), (378, 540), (394, 570)), width=3.0, color=DRIP_SHINE)
    inked_ellipse(draw, 400, 578, 12.5, 11.5, fill=COAL, width=3.5)
    inked_ellipse(draw, 396, 574, 3.8, 3.0, fill=COAL_HI, width=0)

    # --- 4. OVERSIZED FIRST-DAY VENDOR WAIST APRON (with water-soaked bottom hem!) ---
    tie_left = quad_bezier((226, 616), (178, 650), (164, 718))
    stroke_open(draw, tie_left, width=14.0, color=INK)
    stroke_open(draw, tie_left, width=7.5, color=CREAM)

    tie_right = quad_bezier((462, 614), (496, 654), (504, 706))
    stroke_open(draw, tie_right, width=14.0, color=INK)
    stroke_open(draw, tie_right, width=7.5, color=CREAM)

    apron_poly = [
        (224, 612),
        (344, 626),
        (464, 610),
        (492, 756),
        (348, 776),
        (206, 756),
    ]
    inked_polygon(draw, apron_poly, fill=CORAL, width=4.8)

    # Vertical cream candy-stripes on apron
    for x_top, x_bot in [(262, 250), (314, 312), (374, 378), (428, 440)]:
        stripe = [(x_top - 10, 620), (x_top + 10, 620), (x_bot + 13, 766), (x_bot - 13, 766)]
        draw.polygon(spts(stripe), fill=CREAM)

    # Wet darkened melt-water soak along bottom hem of apron (storytelling craft detail!)
    wet_hem_coral = [(209, 738), (275, 744), (348, 748), (426, 744), (489, 738), (492, 756), (348, 776), (206, 756)]
    draw.polygon(spts(wet_hem_coral), fill=CORAL_WET)
    for x_bot in (250, 312, 378, 440):
        wet_stripe = [(x_bot - 13, 744), (x_bot + 13, 744), (x_bot + 13, 768), (x_bot - 13, 768)]
        draw.polygon(spts(wet_stripe), fill=CREAM_WET)

    stroke_closed(draw, apron_poly, width=4.8, color=INK)

    # Oversized front apron pocket
    pocket = [(284, 672), (408, 672), (404, 738), (288, 738)]
    inked_polygon(draw, pocket, fill=CORAL_DARK, width=4.2)
    inked_polygon(draw, [(284, 672), (408, 672), (408, 688), (284, 688)], fill=CREAM, width=3.5)

    # Apron waistband
    band = [(220, 598), (344, 612), (468, 596), (466, 624), (344, 638), (222, 624)]
    inked_polygon(draw, band, fill=CREAM, width=4.5)

    # Fused snow-melt drips oozing over the top edge of the apron waistband!
    draw_teardrop(draw, 266, 608, 48, 11.5, fill=SNOW_MAIN, width=3.5)
    draw_teardrop(draw, 424, 604, 58, 13.0, fill=SNOW_SHADOW, width=3.5)
    draw_teardrop(draw, 336, 624, 34, 8.5, fill=DRIP_FILL, width=3.0)

    # --- 5. OVERSIZED BLANK NAME-BADGE (first-day energy, ZERO TEXT!) ---
    badge_cx, badge_cy = 278.0, 528.0
    ang = math.radians(-12.0)
    ca, sa = math.cos(ang), math.sin(ang)

    def bpt(dx: float, dy: float) -> Point:
        return (badge_cx + dx * ca - dy * sa, badge_cy + dx * sa + dy * ca)

    bw, bh = 38.0, 26.0
    badge_sh = [bpt(-bw + 3, -bh + 4), bpt(bw + 3, -bh + 4), bpt(bw + 3, bh + 4), bpt(-bw + 3, bh + 4)]
    draw.polygon(spts(badge_sh), fill=SNOW_DEEP)
    badge_rect = [bpt(-bw, -bh), bpt(bw, -bh), bpt(bw, bh), bpt(-bw, bh)]
    inked_polygon(draw, badge_rect, fill=CREAM, width=3.8)
    badge_head = [bpt(-bw, -bh), bpt(bw, -bh), bpt(bw, -bh + 15), bpt(-bw, -bh + 15)]
    inked_polygon(draw, badge_head, fill=BADGE_TEAL, width=3.4)
    px, py = bpt(0, -bh + 7.5)
    inked_ellipse(draw, px, py, 3.2, 3.2, fill=CREAM, width=0)
    # Glossy drop sliding off bottom corner of name badge
    dx_b, dy_b = bpt(bw - 10, bh - 2)
    draw_teardrop(draw, dx_b, dy_b, 26, 6.5, fill=DRIP_FILL, width=2.8)

    # --- 6. LEFT STICK ARM (Clear, charismatic cartoon THUMBS-UP!) ---
    arm_l = [(238, 498), (176, 474), (144, 424)]
    stroke_open(draw, arm_l, width=18.0, color=INK)
    stroke_open(draw, arm_l, width=10.5, color=TWIG)
    stroke_open(draw, [(234, 493), (178, 470), (148, 424)], width=3.0, color=TWIG_LIGHT)

    # Sculpted wooden fist + clear curved thumb silhouette
    # Palm base
    inked_ellipse(draw, 142, 424, 17, 20, fill=TWIG, width=4.2)
    # Upright curved thumb angled slightly up-left for instant thumbs-up silhouette!
    thumb_pts = smooth_closed_curve(
        [
            (132, 412),
            (126, 378),
            (134, 360),
            (148, 362),
            (152, 384),
            (150, 412),
        ],
        10,
    )
    inked_polygon(draw, thumb_pts, fill=TWIG, width=4.2)
    stroke_open(draw, [(136, 396), (138, 372)], width=2.8, color=TWIG_LIGHT)
    # Three neatly curled fingers on the viewer-right side of the fist
    for ky, rx in [(408, 12.5), (422, 13.0), (435, 11.5)]:
        inked_ellipse(draw, 154, ky, rx, 7.0, fill=TWIG_LIGHT, width=3.6)

    # Melt drips hanging off elbow & fist
    draw_teardrop(draw, 178, 484, 46, 10.5, fill=DRIP_FILL, width=3.2)
    draw_teardrop(draw, 130, 446, 30, 7.5, fill=DRIP_FILL, width=2.8)

    # --- 7. RIGHT STICK ARM HOLDING OUT ICE-CREAM CONE ---
    arm_r = [(452, 498), (512, 494), (566, 458)]
    stroke_open(draw, arm_r, width=18.0, color=INK)
    stroke_open(draw, arm_r, width=10.5, color=TWIG)
    stroke_open(draw, [(552, 464), (578, 470)], width=11.0, color=INK)
    stroke_open(draw, [(552, 464), (578, 470)], width=5.5, color=TWIG)
    stroke_open(draw, [(554, 460), (574, 446)], width=11.0, color=INK)
    stroke_open(draw, [(554, 460), (574, 446)], width=5.5, color=TWIG)
    # Melt drop dripping cleanly from stick wrist (clear of cart handle!)
    draw_teardrop(draw, 504, 504, 44, 10.0, fill=DRIP_FILL, width=3.2)
    draw_teardrop(draw, 506, 588, 22, 6.0, fill=DRIP_FILL, width=2.6)

    # Crisp, proud two-scoop waffle cone held out to the customer!
    draw_ice_cream_cone(draw, 586, 452)

    # --- 8. MELTING HEAD (Rounder, adorable slumped snowball with fused melting chin lobes!) ---
    head_ctrl = [
        (248, 326),
        (258, 260),
        (300, 232),
        (344, 226),
        (392, 234),
        (432, 264),
        (442, 330),
        (424, 396),
        (398, 418),
        (376, 446),  # fused right-chin snow drip lobe
        (362, 418),
        (338, 422),
        (308, 444),  # fused left-chin snow drip lobe
        (292, 414),
        (260, 388),
    ]
    head_pts = smooth_closed_curve(head_ctrl, 14)
    draw.polygon(spts(head_pts), fill=SNOW_MAIN)

    # Cool glacier-blue cel shadow along right cheek & melting jaw
    head_shade = [
        (386, 238),
        (430, 268),
        (440, 332),
        (422, 396),
        (398, 416),
        (376, 442),
        (364, 414),
        (394, 368),
        (402, 294),
    ]
    draw.polygon(spts(smooth_closed_curve(head_shade, 12)), fill=SNOW_SHADOW)
    stroke_closed(draw, head_pts, width=5.2, color=INK)

    # Extra glossy melt water drops falling from fused chin lobes & cap brim!
    draw_teardrop(draw, 308, 446, 28, 7.2, fill=DRIP_FILL, width=3.0)
    draw_teardrop(draw, 376, 448, 32, 8.0, fill=DRIP_FILL, width=3.0)
    draw_teardrop(draw, 266, 280, 24, 6.5, fill=DRIP_FILL, width=2.8, angle_deg=14)
    draw_teardrop(draw, 426, 296, 26, 7.0, fill=DRIP_FILL, width=2.8, angle_deg=-12)
    draw_teardrop(draw, 416, 408, 36, 8.8, fill=DRIP_FILL, width=3.0)

    # --- 9. FACE: Earnest eyes, rosy cheeks, wide BRAVE GRIN, cleanly-spaced DROOPING CARROT ---
    # Rosy overheated cheeks
    inked_ellipse(draw, 284, 356, 19, 11.5, fill=BLUSH, width=0)
    inked_ellipse(draw, 404, 354, 19, 11.5, fill=BLUSH, width=0)

    # Glossy expressive coal eyes with lively catchlights
    for ex, ey in [(310, 310), (376, 308)]:
        inked_ellipse(draw, ex, ey, 14.0, 15.5, fill=COAL, width=3.2)
        inked_ellipse(draw, ex - 4.2, ey - 5.2, 4.8, 4.8, fill=SNOW_MAIN, width=0)
        inked_ellipse(draw, ex + 4.2, ey + 4.2, 2.3, 2.3, fill=COAL_HI, width=0)

    # Earnest "smiling through the melt" tilted-up inner eyebrows
    stroke_open(draw, quad_bezier((288, 288), (304, 282), (324, 276)), width=5.0, color=INK)
    stroke_open(draw, quad_bezier((364, 275), (384, 280), (400, 288)), width=5.0, color=INK)

    # Brave, wide, slightly strained arched coal-pebble grin (kept cleanly below the drooping carrot!)
    smile_dots = [
        (294, 372, 6.8),
        (310, 386, 7.8),
        (328, 394, 8.2),
        (348, 396, 8.2),
        (368, 392, 7.8),
        (385, 383, 7.4),
        (398, 370, 6.8),
    ]
    stroke_open(draw, quad_bezier((283, 365), (288, 376), (297, 380)), width=3.0, color=INK_SOFT)
    stroke_open(draw, quad_bezier((409, 363), (404, 374), (395, 378)), width=3.0, color=INK_SOFT)
    for sx_d, sy_d, sr in smile_dots:
        inked_ellipse(draw, sx_d, sy_d, sr, sr * 0.9, fill=COAL, width=2.4)
        inked_ellipse(draw, sx_d - 2, sy_d - 2, 2.2, 1.8, fill=COAL_HI, width=0)

    # DROOPING CARROT NOSE (bent sharply downward past the right cheek, clear of the grin!)
    nose_top = cubic_bezier((342, 322), (384, 314), (422, 326), (434, 372), 18)
    nose_bot = cubic_bezier((434, 372), (408, 354), (382, 344), (338, 346), 18)
    nose_poly = nose_top + nose_bot[1:]
    inked_polygon(draw, nose_poly, fill=CARROT, width=4.2)
    nose_sh = [(342, 340), (380, 340), (428, 368), (404, 354), (374, 346), (340, 346)]
    draw.polygon(spts(nose_sh), fill=CARROT_SHADOW)
    stroke_closed(draw, nose_poly, width=4.2, color=INK)
    stroke_open(draw, [(362, 322), (359, 336)], width=2.6, color=INK)
    stroke_open(draw, [(384, 324), (379, 337)], width=2.6, color=INK)
    stroke_open(draw, [(406, 334), (400, 345)], width=2.4, color=INK)
    # Glossy drop hanging right off the drooping carrot tip!
    draw_teardrop(draw, 434, 374, 24, 6.2, fill=DRIP_FILL, width=2.6)

    # --- 10. OVERSIZED RETRO VENDOR PAPER CAP (tilted cheerfully on melting head) ---
    cap_cx, cap_cy = 342.0, 232.0
    c_ang = math.radians(-8.0)
    cc, cs = math.cos(c_ang), math.sin(c_ang)

    def cpt(dx: float, dy: float) -> Point:
        return (cap_cx + dx * cc - dy * cs, cap_cy + dx * cs + dy * cc)

    cap_crown = [
        cpt(-84, 14),
        cpt(-76, -48),
        cpt(-28, -60),
        cpt(0, -48),
        cpt(32, -60),
        cpt(78, -46),
        cpt(86, 14),
    ]
    inked_polygon(draw, cap_crown, fill=CREAM, width=4.6)
    cap_fold = [cpt(0, -48), cpt(32, -60), cpt(78, -46), cpt(86, 14), cpt(16, 12)]
    draw.polygon(spts(cap_fold), fill=CREAM_SHADOW)
    stroke_closed(draw, cap_crown, width=4.6, color=INK)

    cap_band = [
        cpt(-88, 2),
        cpt(90, 2),
        cpt(88, 26),
        cpt(0, 32),
        cpt(-86, 26),
    ]
    inked_polygon(draw, cap_band, fill=CORAL, width=4.6)
    stroke_open(draw, [cpt(-80, 14), cpt(0, 19), cpt(82, 14)], width=3.2, color=CREAM)
    # Tiny melt drop peeking right out from under the cap brim!
    mx, my = cpt(-56, 28)
    draw_teardrop(draw, mx, my, 20, 5.2, fill=DRIP_FILL, width=2.5)


def draw_ice_cream_cone(draw: ImageDraw.ImageDraw, cx: float, cy: float) -> None:
    """Draw a cheerful, intact two-scoop waffle cone held out by the snowman."""
    # Waffle cone triangle tilted slightly right
    cone_pts = [(cx - 24, cy - 10), (cx + 26, cy - 4), (cx - 4, cy + 68)]
    inked_polygon(draw, cone_pts, fill=CONE_WAFFLE, width=4.2)

    # Crisp waffle crosshatch lines
    for t in (0.28, 0.56, 0.80):
        lx = (cx - 24) * (1 - t) + (cx - 4) * t
        ly = (cy - 10) * (1 - t) + (cy + 68) * t
        rx = (cx + 26) * (1 - t) + (cx - 4) * t
        ry = (cy - 4) * (1 - t) + (cy + 68) * t
        stroke_open(draw, [(lx + 3, ly), (rx - 3, ry - 6)], width=2.2, color=CONE_DARK)
    stroke_open(draw, [(cx - 8, cy - 6), (cx + 8, cy + 32)], width=2.2, color=CONE_DARK)
    stroke_open(draw, [(cx + 8, cy - 4), (cx - 12, cy + 38)], width=2.2, color=CONE_DARK)
    stroke_closed(draw, cone_pts, width=4.2, color=INK)

    # Bottom scoop: creamy vanilla
    inked_ellipse(draw, cx + 2, cy - 22, 29, 25, fill=SCOOP_VANILLA, width=4.2)
    # Scalloped scoop ruffle at cone rim
    for dx in (-18, -5, 9, 21):
        inked_ellipse(draw, cx + dx, cy - 6, 9, 7, fill=SCOOP_VANILLA, width=3.2)

    # Top scoop: strawberry pink
    inked_ellipse(draw, cx + 4, cy - 52, 25, 23, fill=SCOOP_PINK, width=4.2)
    inked_ellipse(draw, cx - 5, cy - 60, 8, 5, fill=CREAM, width=0)

    # Bright red cherry + stem on top
    stroke_open(draw, quad_bezier((cx + 5, cy - 78), (cx + 12, cy - 94), (cx + 22, cy - 95)), width=3.2, color=INK)
    inked_ellipse(draw, cx + 5, cy - 77, 9, 8.5, fill=CHERRY, width=3.2)
    inked_ellipse(draw, cx + 2, cy - 80, 3, 2.5, fill=CREAM, width=0)


def draw_crab_customer(draw: ImageDraw.ImageDraw) -> None:
    """Draw a charming little red beach crab customer holding up a shiny coin, clear of cart wheels!"""
    cx, cy = 786.0, 916.0

    # Cast shadow on sand
    inked_ellipse(draw, cx, cy + 28, 72, 18, fill=SAND_SHADOW, width=0)

    # Three little crab legs on each side
    left_legs = [
        [(cx - 38, cy + 6), (cx - 64, cy + 12), (cx - 76, cy + 28)],
        [(cx - 34, cy + 14), (cx - 56, cy + 22), (cx - 64, cy + 36)],
        [(cx - 26, cy + 20), (cx - 42, cy + 30), (cx - 46, cy + 42)],
    ]
    right_legs = [
        [(cx + 38, cy + 6), (cx + 64, cy + 12), (cx + 76, cy + 28)],
        [(cx + 34, cy + 14), (cx + 56, cy + 22), (cx + 64, cy + 36)],
        [(cx + 26, cy + 20), (cx + 42, cy + 30), (cx + 46, cy + 42)],
    ]
    for leg in left_legs + right_legs:
        stroke_open(draw, leg, width=10.5, color=INK)
        stroke_open(draw, leg, width=4.8, color=CRAB_RED)

    # Raised left arm holding up a shiny gold coin toward the snowman!
    stroke_open(draw, [(cx - 32, cy - 6), (cx - 58, cy - 28), (cx - 56, cy - 54)], width=11.0, color=INK)
    stroke_open(draw, [(cx - 32, cy - 6), (cx - 58, cy - 28), (cx - 56, cy - 54)], width=5.5, color=CRAB_RED)

    # Shiny gold coin held in left claw (no text, just a clean star/glint)
    coin_x, coin_y = cx - 58, cy - 72
    inked_ellipse(draw, coin_x, coin_y, 16, 16, fill=COIN_GOLD, width=3.8)
    inked_ellipse(draw, coin_x, coin_y, 10, 10, fill=COIN_GOLD, outline=COIN_DARK, width=2.2)
    inked_ellipse(draw, coin_x - 4, coin_y - 5, 4, 3, fill=SUN_CORE, width=0)

    # Left claw gripping coin
    inked_ellipse(draw, cx - 44, cy - 64, 13, 10, fill=CRAB_RED, width=3.5)
    inked_ellipse(draw, cx - 72, cy - 62, 11, 9, fill=CRAB_RED, width=3.5)

    # Right claw waving excitedly
    stroke_open(draw, [(cx + 34, cy - 6), (cx + 60, cy - 24), (cx + 66, cy - 42)], width=11.0, color=INK)
    stroke_open(draw, [(cx + 34, cy - 6), (cx + 60, cy - 24), (cx + 66, cy - 42)], width=5.5, color=CRAB_RED)
    claw_r = [(cx + 58, cy - 40), (cx + 50, cy - 62), (cx + 64, cy - 54), (cx + 76, cy - 66), (cx + 78, cy - 42)]
    inked_polygon(draw, claw_r, fill=CRAB_RED, width=3.8)

    # Eye stalks gazing eagerly UP-LEFT toward the melting snowman & cone
    for ex_off, ey_off in [(-18, -36), (14, -38)]:
        stroke_open(draw, [(cx + ex_off * 0.7, cy - 16), (cx + ex_off, cy + ey_off)], width=9.0, color=INK)
        stroke_open(draw, [(cx + ex_off * 0.7, cy - 16), (cx + ex_off, cy + ey_off)], width=4.2, color=CRAB_RED)

    # Main chunky crab shell body
    inked_ellipse(draw, cx, cy, 46, 30, fill=CRAB_RED, width=4.5)
    # Warm coral belly highlight
    inked_ellipse(draw, cx, cy + 12, 30, 13, fill=CRAB_BELLY, width=0)
    # Shell highlight glint
    inked_ellipse(draw, cx - 16, cy - 12, 12, 6, fill=CRAB_BELLY, width=0)

    # Big cute cartoon eyes on stalks looking left-up at the snowman
    for ex, ey in [(cx - 18, cy - 40), (cx + 14, cy - 42)]:
        inked_ellipse(draw, ex, ey, 12.5, 13.5, fill=CREAM, width=3.8)
        inked_ellipse(draw, ex - 3.5, ey - 2.5, 6.0, 6.5, fill=INK, width=0)
        inked_ellipse(draw, ex - 5.5, ey - 5.0, 2.5, 2.5, fill=SNOW_MAIN, width=0)

    # Tiny amazed/eager 'o' / smile mouth on crab
    stroke_open(draw, quad_bezier((cx - 12, cy + 4), (cx - 2, cy + 12), (cx + 8, cy + 4)), width=3.4, color=INK)


def render_image() -> Image.Image:
    img = Image.new("RGBA", (W, H), SKY_TOP + (255,))
    draw = ImageDraw.Draw(img)

    draw_sky_and_sun(img, draw)
    draw_ocean_and_beach(draw)
    draw_melt_puddle(draw)
    draw_ice_cream_cart(draw)
    draw_snowman_vendor(draw)
    draw_crab_customer(draw)

    final_img = img.convert("RGB").resize((OUT_SIZE, OUT_SIZE), Image.Resampling.LANCZOS)
    return final_img


def save_output(img: Image.Image) -> Path:
    filename = "snowman-beach.png"
    script_target = Path(__file__).resolve().parent / filename
    try:
        img.save(script_target, format="PNG", optimize=True)
        return script_target
    except OSError:
        cwd_target = Path.cwd() / filename
        img.save(cwd_target, format="PNG", optimize=True)
        return cwd_target


def main() -> int:
    img = render_image()
    out_path = save_output(img)
    print(f"Saved {out_path} ({img.size[0]}x{img.size[1]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
