#!/usr/bin/env python3
"""Generate a 1024x1024 seaside poster illustration of a melting snowman
on his first day working as a beach ice-cream vendor.

Pure Python standard library only (no Pillow, no numpy, no external assets).
Renders at 2x supersampling (2048x2048) and box-downsamples to 1024x1024.
"""

import math
import os
import struct
import zlib

# Output dimensions (rendered at SCALE * OUT_SIZE, then box-downsampled)
OUT_SIZE = 1024
SCALE = 2

# Disciplined mid-century seaside poster palette
NAVY = (20, 36, 61)
CREAM_SKY = (252, 243, 222)
SKY_GLOW = (249, 234, 200)
CLOUD_WHITE = (255, 250, 240)
SUN_YELLOW = (251, 198, 56)
SUN_CORE = (255, 222, 108)
SUN_WARM = (242, 158, 42)
SEA_TURQ = (44, 174, 178)
SEA_DEEP = (27, 134, 146)
SEA_FOAM = (248, 250, 246)
SAND_LIGHT = (244, 212, 152)
SAND_WARM = (234, 196, 130)
SAND_SHADOW = (210, 168, 106)
SNOW_WHITE = (249, 252, 255)
SNOW_MID = (224, 239, 249)
SNOW_SHADE = (190, 220, 238)
PUDDLE_LIGHT = (138, 212, 232)
PUDDLE_DEEP = (82, 172, 202)
CORAL = (237, 94, 82)
CORAL_DARK = (194, 62, 58)
CORAL_LIGHT = (248, 138, 124)
CARROT = (240, 122, 36)
CARROT_SHADE = (196, 84, 22)
TWIG_BROWN = (118, 72, 44)
TWIG_LIGHT = (146, 94, 58)
WAFFLE = (224, 168, 92)
WAFFLE_DARK = (176, 118, 52)
MINT = (128, 212, 174)
MINT_DARK = (86, 174, 138)
CREAM_CART = (250, 242, 224)
CART_SHADE = (228, 214, 190)
METAL = (188, 202, 214)


class Canvas:
    """Fast scanline-based RGB pixel buffer operating in logical 1024-space
    backed by an internal supersampled (2048x2048) bytearray raster."""

    def __init__(self, logical_w, logical_h, scale=2, bg=CREAM_SKY):
        self.logical_w = logical_w
        self.logical_h = logical_h
        self.scale = scale
        self.width = logical_w * scale
        self.height = logical_h * scale
        self._tiles = {}
        bg_row = self._tile(bg)
        self.rows = [bytearray(bg_row) for _ in range(self.height)]

    def _tile(self, color):
        tile = self._tiles.get(color)
        if tile is None:
            tile = bytes(color) * self.width
            self._tiles[color] = tile
        return tile

    def _fill_span_px(self, y, x0, x1, tile):
        if y < 0 or y >= self.height:
            return
        if x0 < 0:
            x0 = 0
        if x1 > self.width:
            x1 = self.width
        if x1 <= x0:
            return
        n = (x1 - x0) * 3
        self.rows[y][x0 * 3 : x1 * 3] = tile[:n]

    def fill_rect(self, x0, y0, x1, y1, color):
        s = self.scale
        ix0 = max(0, int(round(min(x0, x1) * s)))
        ix1 = min(self.width, int(round(max(x0, x1) * s)))
        iy0 = max(0, int(round(min(y0, y1) * s)))
        iy1 = min(self.height, int(round(max(y0, y1) * s)))
        if ix1 <= ix0 or iy1 <= iy0:
            return
        tile = self._tile(color)
        seg = tile[: (ix1 - ix0) * 3]
        a, b = ix0 * 3, ix1 * 3
        rows = self.rows
        for y in range(iy0, iy1):
            rows[y][a:b] = seg

    def fill_circle(self, cx, cy, r, color):
        if r <= 0:
            return
        s = self.scale
        px = cx * s
        py = cy * s
        pr = r * s
        pr2 = pr * pr
        iy0 = max(0, int(math.floor(py - pr)))
        iy1 = min(self.height - 1, int(math.ceil(py + pr)))
        tile = self._tile(color)
        w = self.width
        rows = self.rows
        for y in range(iy0, iy1 + 1):
            dy = (y + 0.5) - py
            rem = pr2 - dy * dy
            if rem <= 0.0:
                continue
            dx = math.sqrt(rem)
            ix0 = max(0, int(math.floor(px - dx + 0.5)))
            ix1 = min(w, int(math.ceil(px + dx - 0.5)))
            if ix1 > ix0:
                rows[y][ix0 * 3 : ix1 * 3] = tile[: (ix1 - ix0) * 3]

    def fill_ellipse(self, cx, cy, rx, ry, color):
        if rx <= 0 or ry <= 0:
            return
        s = self.scale
        px = cx * s
        py = cy * s
        prx = rx * s
        pry = ry * s
        inv_ry2 = 1.0 / (pry * pry)
        iy0 = max(0, int(math.floor(py - pry)))
        iy1 = min(self.height - 1, int(math.ceil(py + pry)))
        tile = self._tile(color)
        w = self.width
        rows = self.rows
        for y in range(iy0, iy1 + 1):
            dy = (y + 0.5) - py
            t = 1.0 - dy * dy * inv_ry2
            if t <= 0.0:
                continue
            dx = prx * math.sqrt(t)
            ix0 = max(0, int(math.floor(px - dx + 0.5)))
            ix1 = min(w, int(math.ceil(px + dx - 0.5)))
            if ix1 > ix0:
                rows[y][ix0 * 3 : ix1 * 3] = tile[: (ix1 - ix0) * 3]

    def _poly_edges_px(self, pts):
        s = self.scale
        n = len(pts)
        edges = []
        min_y = self.height
        max_y = -1
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            x0 *= s
            y0 *= s
            x1 *= s
            y1 *= s
            if y0 == y1:
                continue
            if y0 < y1:
                ylo, yhi, xlo = y0, y1, x0
                inv_m = (x1 - x0) / (y1 - y0)
            else:
                ylo, yhi, xlo = y1, y0, x1
                inv_m = (x0 - x1) / (y0 - y1)
            edges.append((ylo, yhi, xlo, inv_m))
            if ylo < min_y:
                min_y = ylo
            if yhi > max_y:
                max_y = yhi
        return edges, min_y, max_y

    def fill_polygon(self, pts, color):
        if len(pts) < 3:
            return
        edges, min_y, max_y = self._poly_edges_px(pts)
        if not edges:
            return
        iy0 = max(0, int(math.floor(min_y)))
        iy1 = min(self.height - 1, int(math.ceil(max_y)))
        if iy1 < iy0:
            return
        tile = self._tile(color)
        w = self.width
        rows = self.rows
        for y in range(iy0, iy1 + 1):
            yf = y + 0.5
            xs = []
            for ylo, yhi, xlo, inv_m in edges:
                if ylo <= yf < yhi:
                    xs.append(xlo + (yf - ylo) * inv_m)
            if len(xs) < 2:
                continue
            xs.sort()
            row = rows[y]
            for i in range(0, len(xs) - 1, 2):
                ix0 = max(0, int(math.floor(xs[i] + 0.5)))
                ix1 = min(w, int(math.ceil(xs[i + 1] - 0.5)))
                if ix1 > ix0:
                    row[ix0 * 3 : ix1 * 3] = tile[: (ix1 - ix0) * 3]

    def fill_capsule(self, x0, y0, x1, y1, r, color):
        if r <= 0:
            return
        dx = x1 - x0
        dy = y1 - y0
        dist = math.hypot(dx, dy)
        if dist < 1e-6:
            self.fill_circle(x0, y0, r, color)
            return
        nx = -dy * (r / dist)
        ny = dx * (r / dist)
        quad = [
            (x0 + nx, y0 + ny),
            (x1 + nx, y1 + ny),
            (x1 - nx, y1 - ny),
            (x0 - nx, y0 - ny),
        ]
        self.fill_polygon(quad, color)
        self.fill_circle(x0, y0, r, color)
        self.fill_circle(x1, y1, r, color)

    def stroke_polyline(self, pts, width, color, closed=False):
        n = len(pts)
        if n < 2:
            return
        r = width * 0.5
        end = n if closed else n - 1
        for i in range(end):
            p0 = pts[i]
            p1 = pts[(i + 1) % n]
            self.fill_capsule(p0[0], p0[1], p1[0], p1[1], r, color)

    def fill_and_stroke_poly(self, pts, fill_color, stroke_color=NAVY, stroke_width=6.0):
        self.fill_polygon(pts, fill_color)
        if stroke_width > 0:
            self.stroke_polyline(pts, stroke_width, stroke_color, closed=True)

    def fill_and_stroke_circle(self, cx, cy, r, fill_color, stroke_color=NAVY, stroke_width=6.0):
        if stroke_width > 0:
            self.fill_circle(cx, cy, r + stroke_width * 0.5, stroke_color)
        self.fill_circle(cx, cy, max(0.0, r - stroke_width * 0.5), fill_color)

    def fill_and_stroke_ellipse(self, cx, cy, rx, ry, fill_color, stroke_color=NAVY, stroke_width=6.0):
        pts = ellipse_pts(cx, cy, rx, ry, 0.0, 56)
        self.fill_and_stroke_poly(pts, fill_color, stroke_color, stroke_width)

    def halftone_in_poly(self, pts, color, spacing=12.0, dot_r=2.3, stagger=True):
        """Render retro screenprint halftone dots strictly clipped inside a polygon."""
        if len(pts) < 3:
            return
        edges, min_y_px, max_y_px = self._poly_edges_px(pts)
        if not edges:
            return
        s = self.scale
        min_y = max(0.0, min_y_px / s)
        max_y = min(float(self.logical_h), max_y_px / s)
        y_start = math.floor(min_y / spacing) * spacing
        row_idx = int(round(y_start / spacing))
        y = y_start
        while y <= max_y:
            yf = y * s + 0.5
            xs = []
            for ylo, yhi, xlo, inv_m in edges:
                if ylo <= yf < yhi:
                    xs.append((xlo + (yf - ylo) * inv_m) / s)
            if len(xs) >= 2:
                xs.sort()
                x_off = (spacing * 0.5) if (stagger and (row_idx & 1)) else 0.0
                for i in range(0, len(xs) - 1, 2):
                    xa = xs[i] + dot_r + 0.8
                    xb = xs[i + 1] - dot_r - 0.8
                    if xb <= xa:
                        continue
                    k = math.ceil((xa - x_off) / spacing)
                    gx = x_off + k * spacing
                    while gx <= xb:
                        self.fill_circle(gx, y, dot_r, color)
                        gx += spacing
            y += spacing
            row_idx += 1


# --- Geometry helpers ---

def quad_bezier(p0, p1, p2, steps=16):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def cubic_bezier(p0, p1, p2, p3, steps=20):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        mt2 = mt * mt
        t2 = t * t
        x = mt2 * mt * p0[0] + 3 * mt2 * t * p1[0] + 3 * mt * t2 * p2[0] + t2 * t * p3[0]
        y = mt2 * mt * p0[1] + 3 * mt2 * t * p1[1] + 3 * mt * t2 * p2[1] + t2 * t * p3[1]
        pts.append((x, y))
    return pts


def catmull_rom_closed(ctrl, steps=10):
    """Smooth closed spline passing through control points."""
    n = len(ctrl)
    pts = []
    for i in range(n):
        p0 = ctrl[(i - 1) % n]
        p1 = ctrl[i]
        p2 = ctrl[(i + 1) % n]
        p3 = ctrl[(i + 2) % n]
        for j in range(steps):
            t = j / steps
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
            pts.append((x, y))
    return pts


def ellipse_pts(cx, cy, rx, ry, angle_deg=0.0, steps=48):
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for i in range(steps):
        th = (2.0 * math.pi * i) / steps
        lx = rx * math.cos(th)
        ly = ry * math.sin(th)
        pts.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca))
    return pts


def arc_pts(cx, cy, rx, ry, deg0, deg1, steps=24):
    pts = []
    for i in range(steps + 1):
        a = math.radians(deg0 + (deg1 - deg0) * (i / steps))
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return pts


def rounded_rect_pts(x0, y0, x1, y1, r, steps=8):
    r = min(r, abs(x1 - x0) * 0.5, abs(y1 - y0) * 0.5)
    pts = []
    pts.extend(arc_pts(x1 - r, y0 + r, r, r, -90, 0, steps))
    pts.extend(arc_pts(x1 - r, y1 - r, r, r, 0, 90, steps))
    pts.extend(arc_pts(x0 + r, y1 - r, r, r, 90, 180, steps))
    pts.extend(arc_pts(x0 + r, y0 + r, r, r, 180, 270, steps))
    return pts


def teardrop_pts(tip_x, tip_y, length, width, angle_deg=0.0):
    """Organic hanging melt droplet pointing from tip_x,tip_y downward (angle_deg rotates)."""
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)

    def xform(lx, ly):
        return (tip_x + lx * ca - ly * sa, tip_y + lx * sa + ly * ca)

    local = [
        (0.0, 0.0),
        (width * 0.25, length * 0.38),
        (width * 0.52, length * 0.72),
        (width * 0.34, length * 0.96),
        (0.0, length),
        (-width * 0.34, length * 0.96),
        (-width * 0.52, length * 0.72),
        (-width * 0.25, length * 0.38),
    ]
    pts = catmull_rom_closed(local, steps=6)
    return [xform(x, y) for x, y in pts]


# --- Scene Layer Drawing ---

def draw_background(c):
    # Warm sunlit cream sky with subtle horizontal poster band
    c.fill_rect(0, 0, 1024, 412, CREAM_SKY)
    c.fill_rect(0, 315, 1024, 412, SKY_GLOW)

    # Soft halftone warmth radiating subtly around upper right sky
    sun_halo = ellipse_pts(846, 146, 210, 185, 0, 48)
    c.halftone_in_poly(sun_halo, SKY_GLOW, spacing=18.0, dot_r=3.2)

    # Two minimal, quiet cream clouds far-left & mid-left (never competing with sun)
    cloud1 = catmull_rom_closed([
        (26, 148), (50, 114), (90, 108), (122, 92), (168, 100),
        (198, 122), (212, 148), (162, 156), (82, 156),
    ], steps=8)
    c.fill_polygon(cloud1, CLOUD_WHITE)
    c.stroke_polyline(cloud1, 4.0, NAVY, closed=True)

    cloud2 = catmull_rom_closed([
        (456, 114), (482, 90), (528, 88), (558, 102),
        (578, 120), (525, 126), (470, 124),
    ], steps=7)
    c.fill_polygon(cloud2, CLOUD_WHITE)
    c.stroke_polyline(cloud2, 3.6, NAVY, closed=True)

    # Big blazing yellow sun (top-right) with clean clearance from border & umbrella
    sx, sy, sr = 846, 146, 76
    for i in range(12):
        ang = math.radians(i * 30 + 15)
        inner = sr + 14
        outer = sr + (40 if i % 2 == 0 else 26)
        x0 = sx + math.cos(ang) * inner
        y0 = sy + math.sin(ang) * inner
        x1 = sx + math.cos(ang) * outer
        y1 = sy + math.sin(ang) * outer
        c.fill_capsule(x0, y0, x1, y1, 8.8, NAVY)
        c.fill_capsule(x0, y0, x1, y1, 4.8, SUN_YELLOW if i % 2 == 0 else SUN_WARM)

    c.fill_and_stroke_circle(sx, sy, sr, SUN_YELLOW, NAVY, 6.5)
    c.fill_circle(sx - 9, sy - 9, sr * 0.62, SUN_CORE)

    # Turquoise sea band across middle
    c.fill_rect(0, 408, 1024, 595, SEA_TURQ)
    # Deeper ocean ribbon near horizon with halftone transition
    c.fill_rect(0, 408, 1024, 466, SEA_DEEP)
    sea_band_poly = [(0, 462), (1024, 462), (1024, 504), (0, 504)]
    c.halftone_in_poly(sea_band_poly, SEA_DEEP, spacing=13.0, dot_r=2.5)
    # Crisp navy horizon line
    c.fill_rect(0, 405, 1024, 412, NAVY)

    # Stylized wave scallops in mid-sea
    for row_y, phase, amp in [(492, 20, 9), (534, 65, 11)]:
        for wx in range(-40 + phase, 1060, 125):
            pts = quad_bezier((wx, row_y), (wx + 38, row_y - amp), (wx + 76, row_y), 12)
            c.stroke_polyline(pts, 4.5, SEA_FOAM, closed=False)

    # Warm sand bottom third with gentle curved shoreline
    shore_top = [
        (0, 588), (130, 578), (285, 590), (450, 576),
        (615, 588), (780, 574), (920, 586), (1024, 578),
    ]
    # Wet-sand shadow border along shore
    wet_poly = shore_top + [(1024, 622), (0, 622)]
    c.fill_polygon(wet_poly, SAND_WARM)

    # White scalloped shore foam hugging the waterline
    foam_pts = [(0, 560)]
    x = 0
    step = 64
    while x < 1024:
        mid_y = 582 + 7 * math.sin(x * 0.014)
        foam_pts.extend(quad_bezier((x, mid_y - 6), (x + step * 0.5, mid_y + 15), (x + step, mid_y - 6), 8))
        x += step
    foam_pts.extend([(1024, 560)])
    # Draw sand first, then shore foam scalloped on top!
    sand_poly = [(0, 584)]
    for x_s in range(0, 1025, 64):
        sand_poly.append((x_s, 582 + 7 * math.sin(x_s * 0.014)))
    sand_poly.extend([(1024, 1024), (0, 1024)])
    c.fill_polygon(sand_poly, SAND_LIGHT)

    # Gentle warm dune contour in lower sand
    dune_poly = [
        (0, 895), (220, 875), (480, 905), (760, 882), (1024, 900),
        (1024, 1024), (0, 1024),
    ]
    c.fill_polygon(dune_poly, SAND_WARM)
    c.halftone_in_poly(
        [(0, 875), (1024, 875), (1024, 935), (0, 935)],
        SAND_SHADOW,
        spacing=18.0,
        dot_r=2.1,
    )

    # Shoreline white foam scallops with crisp navy under-stroke
    foam_strip = []
    x = -10
    while x <= 1040:
        wy = 576 + 6 * math.sin(x * 0.013)
        foam_strip.extend(quad_bezier((x, wy), (x + 34, wy + 17), (x + 68, wy), 8))
        x += 68
    foam_poly = [(0, 565)] + foam_strip + [(1024, 565)]
    c.fill_polygon(foam_poly, SEA_FOAM)
    c.stroke_polyline(foam_strip, 4.5, NAVY, closed=False)

    # Small beach details: starfish bottom-left, tiny scallop shell bottom-right, sand pebbles
    draw_starfish(c, 104, 946, 32, -16)
    draw_shell(c, 916, 944, 24, 14)
    for px, py, pr in [
        (178, 976, 4.5), (212, 954, 3.5), (465, 962, 4.0),
        (692, 956, 4.5), (842, 970, 3.8), (76, 868, 3.5),
    ]:
        c.fill_circle(px, py, pr, SAND_SHADOW)


def draw_starfish(c, cx, cy, r, rot_deg):
    pts = []
    for i in range(10):
        ang = math.radians(rot_deg + i * 36 - 90)
        rad = r if i % 2 == 0 else r * 0.44
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    smooth = catmull_rom_closed(pts, steps=5)
    c.fill_and_stroke_poly(smooth, CORAL_LIGHT, NAVY, 4.5)
    c.fill_circle(cx, cy, 3.2, CREAM_SKY)


def draw_shell(c, cx, cy, r, rot_deg):
    ang = math.radians(rot_deg)
    ca, sa = math.cos(ang), math.sin(ang)

    def xf(lx, ly):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    local = [(0, r * 0.55)]
    for i in range(7):
        t = -1.0 + 2.0 * (i / 6.0)
        th = t * 1.15 - math.pi * 0.5
        bump = 1.0 + (0.08 if i % 2 == 0 else -0.05)
        local.append((math.cos(th) * r * bump, math.sin(th) * r * bump))
    pts = [xf(x, y) for x, y in local]
    c.fill_and_stroke_poly(pts, CREAM_CART, NAVY, 4.0)
    for frac in (-0.45, 0.0, 0.45):
        p0 = xf(0, r * 0.45)
        p1 = xf(frac * r * 0.85, -r * 0.55)
        c.fill_capsule(p0[0], p0[1], p1[0], p1[1], 1.5, NAVY)


def draw_ice_cream_cart(c):
    """Draw the vintage beach ice-cream pushcart on the right side."""
    # Grounded shadow on sand beneath cart & wheels
    c.fill_ellipse(748, 822, 185, 28, SAND_SHADOW)

    # Umbrella pole running from cart into canopy (slightly jaunty tilt)
    pole_bot = (754, 575)
    pole_top = (764, 290)
    c.fill_capsule(pole_bot[0], pole_bot[1], pole_top[0], pole_top[1], 9.5, NAVY)
    c.fill_capsule(pole_bot[0], pole_bot[1], pole_top[0], pole_top[1], 5.0, CREAM_CART)

    # Big coral-and-cream striped scalloped beach umbrella (behind & above cart)
    draw_umbrella(c, cx=760, top_y=294, base_y=414, half_w=196)

    # Push handle extending off right side of cart
    handle_pts = [
        (896, 588), (944, 572), (964, 548),
    ]
    c.stroke_polyline(handle_pts, 16.0, NAVY, closed=False)
    c.stroke_polyline(handle_pts, 8.5, METAL, closed=False)
    c.fill_and_stroke_circle(964, 548, 12.0, CORAL, NAVY, 5.0)

    # Open lid / sneeze guard hinged at back-left of cart top
    lid_pts = [(610, 558), (596, 496), (694, 486), (704, 552)]
    c.fill_and_stroke_poly(lid_pts, METAL, NAVY, 5.5)
    c.fill_polygon([(618, 548), (606, 504), (684, 496), (692, 546)], SNOW_MID)

    # Three colorful ice-cream scoop tubs visible on top of cart!
    tubs = [
        (652, 552, CORAL, CORAL_DARK, CORAL_LIGHT),     # Strawberry
        (744, 552, MINT, MINT_DARK, SEA_FOAM),          # Pistachio mint
        (836, 552, SUN_YELLOW, SUN_WARM, SUN_CORE),     # Lemon / Vanilla
    ]
    for tx, ty, col, dark, hi in tubs:
        # Mound of ice cream peeking above rim
        mound = catmull_rom_closed([
            (tx - 38, ty), (tx - 34, ty - 28), (tx - 14, ty - 42),
            (tx + 12, ty - 44), (tx + 34, ty - 26), (tx + 38, ty),
        ], steps=6)
        c.fill_and_stroke_poly(mound, col, NAVY, 5.5)
        # Inner scoop swirl highlight
        c.fill_ellipse(tx - 10, ty - 24, 12, 7, hi)
        # Silver tub rim lip
        rim = rounded_rect_pts(tx - 42, ty - 6, tx + 42, ty + 10, 4, 5)
        c.fill_and_stroke_poly(rim, METAL, NAVY, 4.5)

    # Little scoop handle poking out of the middle tub
    c.fill_capsule(756, 514, 782, 476, 6.5, NAVY)
    c.fill_capsule(756, 514, 782, 476, 3.2, METAL)

    # Main vintage cart box
    bx0, by0, bx1, by1 = 594, 556, 902, 756
    cart_body = rounded_rect_pts(bx0, by0, bx1, by1, 18, 8)
    c.fill_polygon(cart_body, CREAM_CART)

    # Top coral awning-trim stripe and bottom turquoise stripe (clipped inside cart)
    c.fill_rect(bx0 + 3, by0 + 3, bx1 - 3, by0 + 38, CORAL)
    c.fill_rect(bx0 + 3, by1 - 34, bx1 - 3, by1 - 3, SEA_TURQ)
    # Right-side cart shadow with halftone texture
    shade_poly = [(bx1 - 58, by0 + 38), (bx1 - 3, by0 + 38), (bx1 - 3, by1 - 34), (bx1 - 58, by1 - 34)]
    c.fill_polygon(shade_poly, CART_SHADE)
    c.halftone_in_poly(shade_poly, SAND_SHADOW, spacing=11.0, dot_r=2.0)

    # Horizontal divider lines & outer bold cart outline
    c.fill_rect(bx0, by0 + 36, bx1, by0 + 42, NAVY)
    c.fill_rect(bx0, by1 - 37, bx1, by1 - 31, NAVY)
    c.stroke_polyline(cart_body, 6.5, NAVY, closed=True)

    # Cart countertop overhang lip
    counter = rounded_rect_pts(bx0 - 12, by0 - 10, bx1 + 12, by0 + 12, 8, 6)
    c.fill_and_stroke_poly(counter, CREAM_CART, NAVY, 5.5)

    # Big iconic ice-cream cone emblem painted on the front of the cart (NO TEXT!)
    draw_cart_cone_emblem(c, cx=746, cy=662)

    # Two spoked pushcart wheels
    draw_wheel(c, 650, 770, 54)
    draw_wheel(c, 848, 770, 54)


def draw_umbrella(c, cx, top_y, base_y, half_w):
    """Draw a striped coral-and-cream scalloped beach umbrella."""
    # Umbrella finial ball on top
    c.fill_and_stroke_circle(cx, top_y - 12, 12, SUN_YELLOW, NAVY, 5.0)

    # 5 arched stripes spanning from -half_w to +half_w
    fracs = [-1.0, -0.60, -0.20, 0.20, 0.60, 1.0]
    colors = [CORAL, CREAM_CART, CORAL, CREAM_CART, CORAL]

    # Under-canopy dark shadow arch strictly tucked inside the outer rim
    under_pts = [(cx - half_w + 14, base_y + 2)]
    for i in range(25):
        f = -1.0 + 2.0 * (i / 24.0)
        under_pts.append((cx + f * (half_w - 14), base_y + 18 - 14 * (f * f)))
    under_pts.append((cx + half_w - 14, base_y - 16))
    under_pts.append((cx - half_w + 14, base_y - 16))
    c.fill_and_stroke_poly(under_pts, CORAL_DARK, NAVY, 5.5)

    # Draw each alternating panel from top apex to scalloped bottom edge
    for idx in range(5):
        f0, f1 = fracs[idx], fracs[idx + 1]
        x0 = cx + f0 * half_w
        x1 = cx + f1 * half_w
        xm = 0.5 * (x0 + x1)
        hem0 = base_y - 6 * (1.0 - f0 * f0)
        hem1 = base_y - 6 * (1.0 - f1 * f1)
        hem_mid = max(hem0, hem1) + 17

        left_edge = quad_bezier(
            (cx, top_y),
            (cx + f0 * half_w * 0.76, top_y + (hem0 - top_y) * 0.34),
            (x0, hem0),
            14,
        )
        bottom_scallop = quad_bezier((x0, hem0), (xm, hem_mid), (x1, hem1), 10)
        right_edge = quad_bezier(
            (x1, hem1),
            (cx + f1 * half_w * 0.76, top_y + (hem1 - top_y) * 0.34),
            (cx, top_y),
            14,
        )

        panel = left_edge + bottom_scallop[1:] + right_edge[1:-1]
        c.fill_polygon(panel, colors[idx])
        if idx == 4:
            # Subtle halftone shadow on rightmost panel
            c.halftone_in_poly(panel, CORAL_DARK, spacing=11.0, dot_r=2.1)
        c.stroke_polyline(panel, 5.5, NAVY, closed=True)

    # Little center cap where ribs meet
    c.fill_circle(cx, top_y + 3, 8, NAVY)


def draw_cart_cone_emblem(c, cx, cy):
    """Bold painted double-scoop cone illustration on cart front (zero text)."""
    # Waffle cone triangle
    cone = [(cx - 28, cy - 6), (cx + 28, cy - 6), (cx, cy + 54)]
    c.fill_polygon(cone, WAFFLE)
    # Waffle diagonal cross-hatch kept strictly inside the triangle walls
    c.fill_capsule(cx - 18, cy - 3, cx + 10, cy + 28, 1.7, WAFFLE_DARK)
    c.fill_capsule(cx - 6, cy - 3, cx + 16, cy + 20, 1.7, WAFFLE_DARK)
    c.fill_capsule(cx + 18, cy - 3, cx - 10, cy + 28, 1.7, WAFFLE_DARK)
    c.fill_capsule(cx + 6, cy - 3, cx - 16, cy + 20, 1.7, WAFFLE_DARK)
    c.fill_capsule(cx - 12, cy + 22, cx + 6, cy + 40, 1.7, WAFFLE_DARK)
    c.fill_capsule(cx + 12, cy + 22, cx - 6, cy + 40, 1.7, WAFFLE_DARK)
    c.stroke_polyline(cone, 5.0, NAVY, closed=True)

    # Bottom mint scoop & top coral scoop
    c.fill_and_stroke_circle(cx - 10, cy - 18, 22, MINT, NAVY, 5.0)
    c.fill_and_stroke_circle(cx + 12, cy - 22, 22, CORAL, NAVY, 5.0)
    c.fill_circle(cx + 6, cy - 30, 5.5, CORAL_LIGHT)
    # Cherry on top!
    c.fill_and_stroke_circle(cx + 4, cy - 47, 8.5, CORAL_DARK, NAVY, 4.0)


def draw_wheel(c, cx, cy, r):
    c.fill_and_stroke_circle(cx, cy, r, NAVY, NAVY, 0)
    c.fill_circle(cx, cy, r - 12, CREAM_CART)
    c.fill_circle(cx, cy, r - 18, NAVY)
    c.fill_circle(cx, cy, r - 22, CREAM_CART)
    # 6 crisp spokes
    for i in range(6):
        ang = math.radians(i * 60 + 15)
        x1 = cx + math.cos(ang) * (r - 20)
        y1 = cy + math.sin(ang) * (r - 20)
        c.fill_capsule(cx, cy, x1, y1, 2.8, NAVY)
    c.fill_and_stroke_circle(cx, cy, 13, CORAL, NAVY, 4.5)
    c.fill_circle(cx, cy, 4.5, CREAM_CART)


def draw_ooze_drip(c, cx, cy, length, width, fill_col=SNOW_WHITE, stroke_w=5.5):
    """Draw a softly flared organic melt tongue flowing seamlessly off a snow edge."""
    hw_top = width * 0.62
    hw_mid = width * 0.34
    hw_bot = width * 0.44
    # Smooth curved left wall -> rounded bottom tip -> right wall
    left_wall = cubic_bezier(
        (cx - hw_top, cy - 2),
        (cx - hw_mid * 0.85, cy + length * 0.32),
        (cx - hw_bot, cy + length * 0.72),
        (cx, cy + length),
        12,
    )
    right_wall = cubic_bezier(
        (cx, cy + length),
        (cx + hw_bot, cy + length * 0.72),
        (cx + hw_mid * 0.85, cy + length * 0.32),
        (cx + hw_top, cy - 2),
        12,
    )
    # Build closed fill polygon (extended slightly upward into parent snow)
    fill_poly = [(cx - hw_top, cy - 10)] + left_wall + right_wall[1:] + [(cx + hw_top, cy - 10)]
    c.fill_polygon(fill_poly, fill_col)
    # Stroke ONLY the outer drip curve (open polyline!) so the top merges seamlessly!
    outer_curve = left_wall + right_wall[1:]
    c.stroke_polyline(outer_curve, stroke_w, NAVY, closed=False)
    # Cover tiny endcap nubs at top with parent snow color for a true seamless blend
    c.fill_ellipse(cx, cy - 7, hw_top * 0.82, 6.5, fill_col)


def draw_snowman_hero(c):
    """Draw the huge melting snowman ice-cream vendor center-left."""
    # 1. Sand shadow under melt puddle
    c.fill_ellipse(320, 868, 212, 58, SAND_SHADOW)

    # 2. Big glossy melt PUDDLE spreading wide at his base
    puddle_ctrl = [
        (104, 838), (148, 798), (228, 782), (326, 778),
        (424, 786), (496, 812), (518, 846), (484, 888),
        (404, 906), (312, 914), (210, 904), (136, 880),
    ]
    puddle_pts = catmull_rom_closed(puddle_ctrl, steps=10)
    c.fill_and_stroke_poly(puddle_pts, PUDDLE_LIGHT, NAVY, 6.5)

    # Inner deeper water shadow under the melting snow base
    puddle_inner = catmull_rom_closed([
        (168, 836), (232, 804), (324, 800), (420, 812),
        (462, 846), (412, 878), (308, 884), (202, 872),
    ], steps=8)
    c.fill_polygon(puddle_inner, PUDDLE_DEEP)

    # Glossy white puddle specular reflections
    gloss1 = quad_bezier((144, 846), (172, 868), (218, 876), 12)
    c.stroke_polyline(gloss1, 6.5, SNOW_WHITE, closed=False)
    gloss2 = quad_bezier((408, 878), (460, 868), (484, 846), 12)
    c.stroke_polyline(gloss2, 6.0, SNOW_WHITE, closed=False)
    c.fill_ellipse(174, 822, 16, 6, SNOW_WHITE)

    # Splash droplets popping outward around the melt puddle
    for dx, dy, r in [(92, 804, 8.5), (118, 780, 5.5), (144, 770, 4.5)]:
        c.fill_and_stroke_circle(dx, dy, r, PUDDLE_LIGHT, NAVY, 4.0)
        c.fill_circle(dx - 2, dy - 2, r * 0.32, SNOW_WHITE)

    # 3. Left twig arm (waving bravely!) — drawn behind middle body edge
    draw_left_waving_arm(c)

    # 4. Bottom sagging snow blob (heavily slumping rightward into the puddle!)
    base_ctrl = [
        (182, 796), (178, 728), (208, 658), (288, 626),
        (384, 636), (446, 694), (468, 772), (486, 818),
        (444, 846), (392, 834), (344, 856), (286, 838),
        (234, 852), (192, 828),
    ]
    base_pts = catmull_rom_closed(base_ctrl, steps=10)
    c.fill_polygon(base_pts, SNOW_WHITE)

    # Ice-blue shading + halftone dots on left/bottom shaded side of base tier
    base_shade = catmull_rom_closed([
        (182, 796), (178, 728), (208, 658), (258, 646),
        (240, 728), (268, 792), (350, 816), (440, 818),
        (444, 846), (344, 856), (234, 852), (192, 828),
    ], steps=8)
    c.fill_polygon(base_shade, SNOW_SHADE)
    c.halftone_in_poly(base_shade, PUDDLE_LIGHT, spacing=13.0, dot_r=2.1)
    c.stroke_polyline(base_pts, 7.0, NAVY, closed=True)

    # Seamless melting snow ooze tongues flowing into the puddle
    draw_ooze_drip(c, 236, 842, 34, 26, SNOW_SHADE, 5.5)
    draw_ooze_drip(c, 344, 846, 38, 28, SNOW_WHITE, 5.5)
    draw_ooze_drip(c, 438, 836, 32, 24, SNOW_WHITE, 5.5)

    # 5. Middle sagging snow blob (visibly leaning & bulging right!)
    mid_ctrl = [
        (202, 578), (204, 496), (244, 442), (316, 434),
        (388, 456), (424, 514), (434, 584), (412, 646),
        (340, 666), (254, 658), (212, 626),
    ]
    mid_pts = catmull_rom_closed(mid_ctrl, steps=10)
    c.fill_polygon(mid_pts, SNOW_WHITE)

    mid_shade = catmull_rom_closed([
        (202, 578), (204, 496), (244, 442), (268, 454),
        (250, 534), (274, 616), (362, 638), (402, 638),
        (340, 666), (254, 658), (212, 626),
    ], steps=8)
    c.fill_polygon(mid_shade, SNOW_SHADE)
    c.halftone_in_poly(mid_shade, PUDDLE_LIGHT, spacing=13.0, dot_r=2.0)
    c.stroke_polyline(mid_pts, 7.0, NAVY, closed=True)

    # One bold melt drip oozing off his sagging right shoulder edge above the apron
    draw_ooze_drip(c, 414, 578, 34, 22, SNOW_WHITE, 5.2)

    # Three dark coal buttons — slightly askew/sliding downward from melting!
    for bx, by, br in [(308, 490, 11.5), (318, 534, 11.5), (332, 578, 10.5)]:
        c.fill_circle(bx, by, br, NAVY)
        c.fill_circle(bx - 3, by - 3, 3.0, SNOW_MID)

    # 6. Vendor apron tied around his sagging waist!
    draw_vendor_apron(c)

    # 7. Right twig arm holding a dripping double-scoop ice-cream cone toward the crab!
    draw_right_cone_arm(c)

    # 8. Head (rounder, slightly squished & tilting right from the heat!)
    head_ctrl = [
        (216, 356), (222, 296), (266, 260), (332, 260),
        (384, 292), (402, 348), (390, 410), (350, 444),
        (284, 446), (232, 414),
    ]
    head_pts = catmull_rom_closed(head_ctrl, steps=10)
    c.fill_polygon(head_pts, SNOW_WHITE)

    head_shade = catmull_rom_closed([
        (216, 356), (222, 296), (260, 266), (264, 308),
        (262, 376), (308, 422), (368, 424), (350, 444),
        (284, 446), (232, 414),
    ], steps=8)
    c.fill_polygon(head_shade, SNOW_SHADE)
    c.stroke_polyline(head_pts, 7.0, NAVY, closed=True)

    # Seamless melting snow drip oozing off his chin
    draw_ooze_drip(c, 256, 428, 34, 22, SNOW_SHADE, 5.2)

    # Nervous sweat / melt droplets popping off his brow
    for sx, sy, ang in [(200, 304, 52), (192, 342, 72), (414, 302, -45)]:
        sweat = teardrop_pts(sx, sy, 26, 14, ang)
        c.fill_and_stroke_poly(sweat, PUDDLE_LIGHT, NAVY, 4.2)

    # 9. Vendor paper cap (classic folded soda-jerk cap, jaunty tilt!)
    draw_vendor_cap(c)

    # 10. Face: nervous sideways coal eyes, worried brows, rosy cheek, brave forced smile,
    #     and the signature DROOPING bent orange carrot nose!
    draw_snowman_face(c)

    # 11. Wavy heat shimmer lines rising off his head!
    draw_heat_lines(c)


def draw_vendor_apron(c):
    """Coral-and-cream striped vendor apron with pocket and side waist ties."""
    # Waist strap curving around sagging middle
    strap = catmull_rom_closed([
        (208, 594), (264, 610), (348, 614), (420, 598),
        (422, 616), (348, 632), (262, 628), (206, 612),
    ], steps=6)
    c.fill_and_stroke_poly(strap, CORAL, NAVY, 5.5)

    # Dangling ribbon tie on left side
    tie1 = quad_bezier((208, 606), (180, 632), (174, 668), 10)
    tie2 = quad_bezier((208, 610), (194, 646), (200, 678), 10)
    c.stroke_polyline(tie1, 10.5, NAVY, closed=False)
    c.stroke_polyline(tie1, 5.0, CORAL, closed=False)
    c.stroke_polyline(tie2, 10.5, NAVY, closed=False)
    c.stroke_polyline(tie2, 5.0, CORAL, closed=False)

    # Apron front cloth drooping over his belly
    apron_pts = [
        (246, 618), (394, 620), (408, 730), (324, 744), (234, 724),
    ]
    c.fill_polygon(apron_pts, CREAM_CART)
    # Vertical coral vendor stripes
    for sx in (260, 296, 332, 368):
        stripe = [(sx, 619), (sx + 18, 619), (sx + 20, 734), (sx - 2, 734)]
        c.fill_polygon(stripe, CORAL)
    # Re-outline apron cleanly
    c.stroke_polyline(apron_pts, 6.0, NAVY, closed=True)

    # Front pocket on apron
    pocket = rounded_rect_pts(284, 662, 358, 712, 10, 6)
    c.fill_and_stroke_poly(pocket, CREAM_CART, NAVY, 5.0)
    c.fill_rect(288, 665, 354, 676, CORAL)
    c.fill_rect(286, 674, 356, 678, NAVY)


def draw_vendor_cap(c):
    """Crisp folded white soda-jerk paper cap tilted jauntily on his head."""
    # Cap crown tilted playfully slightly right
    crown = [
        (234, 270), (248, 200), (318, 192), (386, 214), (374, 282),
    ]
    c.fill_polygon(crown, CREAM_CART)
    # Fold crease line inside paper cap
    c.fill_polygon([(248, 200), (318, 192), (326, 218), (252, 224)], SNOW_MID)
    c.stroke_polyline(crown, 6.0, NAVY, closed=True)

    # Folded brim band with coral vendor stripe
    brim = catmull_rom_closed([
        (226, 268), (306, 254), (382, 280),
        (378, 302), (304, 278), (230, 292),
    ], steps=6)
    c.fill_and_stroke_poly(brim, CREAM_CART, NAVY, 5.5)

    # Coral trim stripe along the brim
    trim = quad_bezier((240, 278), (306, 264), (368, 288), 12)
    c.stroke_polyline(trim, 8.0, CORAL, closed=False)


def draw_snowman_face(c):
    """Expressive comic face: sideways nervous eyes, brave forced grin, drooping carrot."""
    # Rosy coral cheeks
    c.fill_ellipse(256, 378, 20, 12, CORAL_LIGHT)
    c.fill_ellipse(358, 384, 17, 10, CORAL_LIGHT)

    # Coal eyes looking nervously sideways (rightward toward blazing sun!)
    for ex, ey in [(274, 330), (338, 326)]:
        c.fill_and_stroke_ellipse(ex, ey, 16, 18, SNOW_WHITE, NAVY, 4.5)
        c.fill_circle(ex + 6, ey - 2, 8.5, NAVY)
        c.fill_circle(ex + 3, ey - 6, 3.0, SNOW_WHITE)

    # Worried arched eyebrows
    brow_l = quad_bezier((252, 304), (270, 292), (288, 302), 10)
    brow_r = quad_bezier((324, 298), (342, 286), (360, 298), 10)
    c.stroke_polyline(brow_l, 5.5, NAVY, closed=False)
    c.stroke_polyline(brow_r, 5.5, NAVY, closed=False)

    # Brave forced smile — wide pebble-coal grin clearly legible below the nose!
    smile_curve = quad_bezier((260, 398), (310, 428), (356, 396), 16)
    c.stroke_polyline(smile_curve, 5.5, NAVY, closed=False)
    for sx, sy in [(262, 398), (282, 411), (308, 417), (332, 412), (352, 398)]:
        c.fill_circle(sx, sy, 6.0, NAVY)

    # DROOPING bent orange carrot nose (curves sharply downward, clear of mouth center!)
    upper = cubic_bezier((308, 344), (356, 340), (398, 366), (404, 412), 16)
    lower = cubic_bezier((404, 412), (382, 384), (348, 372), (308, 370), 16)
    carrot_poly = upper + lower[1:]
    c.fill_polygon(carrot_poly, CARROT)

    # Shaded underside of drooping carrot
    shade_lower = cubic_bezier((404, 412), (384, 388), (352, 374), (310, 368), 12)
    shade_mid = cubic_bezier((310, 360), (352, 362), (386, 380), (404, 412), 12)
    c.fill_polygon(shade_lower + shade_mid, CARROT_SHADE)
    c.stroke_polyline(carrot_poly, 5.8, NAVY, closed=True)

    # Little carrot crease marks
    for p0, p1 in [((328, 348), (324, 364)), ((354, 354), (348, 369)), ((378, 368), (370, 382))]:
        c.fill_capsule(p0[0], p0[1], p1[0], p1[1], 1.8, NAVY)

    # Tiny shiny melt drop hanging right off the drooping carrot tip!
    tip_drop = teardrop_pts(406, 416, 26, 13, 0)
    c.fill_and_stroke_poly(tip_drop, PUDDLE_LIGHT, NAVY, 4.0)


def draw_left_waving_arm(c):
    """Left twig arm waving bravely upward with forked fingers and a melt drip."""
    arm = [(222, 514), (168, 480), (136, 412)]
    c.stroke_polyline(arm, 22.0, NAVY, closed=False)
    c.stroke_polyline(arm, 11.0, TWIG_BROWN, closed=False)

    # Three forked waving twig fingers
    fingers = [
        ((136, 412), (104, 388)),
        ((136, 412), (130, 368)),
        ((136, 412), (162, 382)),
    ]
    for p0, p1 in fingers:
        c.fill_capsule(p0[0], p0[1], p1[0], p1[1], 8.0, NAVY)
        c.fill_capsule(p0[0], p0[1], p1[0], p1[1], 3.8, TWIG_BROWN)

    # Small cheerful wave motion arcs with clean spacing around the waving hand
    for rad in (28, 44):
        arc = arc_pts(112, 382, rad, rad, 185, 248, 10)
        c.stroke_polyline(arc, 4.2, NAVY, closed=False)

    # Melt drip hanging right off the elbow!
    elbow_drip = teardrop_pts(168, 488, 34, 15, 0)
    c.fill_and_stroke_poly(elbow_drip, PUDDLE_LIGHT, NAVY, 4.2)


def draw_right_cone_arm(c):
    """Right twig arm holding a big colorful ice-cream cone toward the crab."""
    arm = [(404, 526), (454, 546), (498, 524)]
    c.stroke_polyline(arm, 22.0, NAVY, closed=False)
    c.stroke_polyline(arm, 11.0, TWIG_BROWN, closed=False)

    # Ice-cream cone held upright at hand (clean separation from cart!)
    cx, cy = 508, 514
    cone = [(cx - 26, cy - 22), (cx + 26, cy - 22), (cx + 2, cy + 56)]
    c.fill_polygon(cone, WAFFLE)
    # Waffle texture lines kept strictly inside cone walls
    c.fill_capsule(cx - 16, cy - 18, cx + 10, cy + 16, 1.8, WAFFLE_DARK)
    c.fill_capsule(cx - 4, cy - 18, cx + 14, cy + 6, 1.8, WAFFLE_DARK)
    c.fill_capsule(cx + 16, cy - 18, cx - 10, cy + 16, 1.8, WAFFLE_DARK)
    c.fill_capsule(cx + 4, cy - 18, cx - 14, cy + 6, 1.8, WAFFLE_DARK)
    c.stroke_polyline(cone, 5.5, NAVY, closed=True)

    # Double ice-cream scoops (mint + coral + cream top, starting to melt!)
    c.fill_and_stroke_circle(cx - 10, cy - 38, 24, MINT, NAVY, 5.5)
    c.fill_and_stroke_circle(cx + 12, cy - 40, 24, CORAL, NAVY, 5.5)
    c.fill_and_stroke_circle(cx, cy - 66, 22, CREAM_CART, NAVY, 5.5)
    # Cute pink drip running off the ice cream cone too!
    cone_drip = teardrop_pts(cx + 30, cy - 24, 28, 13, 0)
    c.fill_and_stroke_poly(cone_drip, CORAL, NAVY, 4.0)

    # Twig fingers gripping the cone cleanly on top
    for fy in (510, 524):
        c.fill_capsule(486, fy, 512, fy + 2, 7.2, NAVY)
        c.fill_capsule(486, fy, 512, fy + 2, 3.4, TWIG_BROWN)


def draw_heat_lines(c):
    """Wavy heat shimmer lines rising off the snowman's head."""
    specs = [
        (246, 180, 70, 10),
        (308, 166, 82, 12),
        (370, 184, 68, 10),
    ]
    for bx, by, h, amp in specs:
        pts = []
        steps = 22
        for i in range(steps + 1):
            t = i / steps
            x = bx + math.sin(t * math.pi * 2.5) * amp
            y = by - t * h
            pts.append((x, y))
        c.stroke_polyline(pts, 9.5, NAVY, closed=False)
        c.stroke_polyline(pts, 4.5, CORAL if bx == 308 else SUN_WARM, closed=False)


def draw_crab_customer(c):
    """Cute foreground red crab wearing tiny sunglasses, reaching a claw up for ice cream!"""
    cx, cy = 574, 876

    # Ground shadow on warm sand
    c.fill_ellipse(cx, cy + 44, 72, 18, SAND_SHADOW)

    # 3 little legs on each side
    for side in (-1, 1):
        for ox, oy, ex, ey in [
            (36, 12, 72, 26),
            (32, 22, 66, 42),
            (24, 30, 52, 52),
        ]:
            pts = [(cx + side * ox, cy + oy), (cx + side * (ox + 18), cy + oy + 2), (cx + side * ex, cy + ey)]
            c.stroke_polyline(pts, 12.0, NAVY, closed=False)
            c.stroke_polyline(pts, 5.5, CORAL_DARK, closed=False)

    # Left claw reaching HIGH UP eagerly toward the snowman's ice-cream cone!
    arm_hi = [(cx - 34, cy - 14), (cx - 56, cy - 62), (cx - 60, cy - 112)]
    c.stroke_polyline(arm_hi, 15.0, NAVY, closed=False)
    c.stroke_polyline(arm_hi, 7.5, CORAL, closed=False)
    draw_claw(c, cx - 62, cy - 130, scale=1.12, angle_deg=-12)

    # Right claw raised happily to the side
    arm_r = [(cx + 42, cy - 8), (cx + 68, cy - 32), (cx + 78, cy - 58)]
    c.stroke_polyline(arm_r, 14.0, NAVY, closed=False)
    c.stroke_polyline(arm_r, 7.0, CORAL, closed=False)
    draw_claw(c, cx + 82, cy - 72, scale=0.88, angle_deg=26)

    # Crab shell body
    body = catmull_rom_closed([
        (cx - 56, cy + 4), (cx - 48, cy - 28), (cx, cy - 40),
        (cx + 48, cy - 28), (cx + 56, cy + 4), (cx + 42, cy + 32),
        (cx, cy + 38), (cx - 42, cy + 32),
    ], steps=8)
    c.fill_polygon(body, CORAL)
    # Lower body shade
    belly = catmull_rom_closed([
        (cx - 50, cy + 12), (cx - 20, cy + 20), (cx + 22, cy + 20),
        (cx + 50, cy + 12), (cx + 42, cy + 32), (cx, cy + 38), (cx - 42, cy + 32),
    ], steps=6)
    c.fill_polygon(belly, CORAL_DARK)
    c.stroke_polyline(body, 6.0, NAVY, closed=True)

    # Cute shell highlight
    c.fill_ellipse(cx - 18, cy - 22, 13, 6, CORAL_LIGHT)

    # Two eye stalks
    for ex in (cx - 18, cx + 18):
        c.fill_capsule(ex, cy - 34, ex, cy - 54, 7.0, NAVY)
        c.fill_capsule(ex, cy - 34, ex, cy - 54, 3.2, CORAL)

    # Tiny cool dark-navy sunglasses across the crab's eye stalks!
    lens_l = rounded_rect_pts(cx - 34, cy - 64, cx - 3, cy - 44, 6, 5)
    lens_r = rounded_rect_pts(cx + 3, cy - 64, cx + 34, cy - 44, 6, 5)
    c.fill_capsule(cx - 4, cy - 56, cx + 4, cy - 56, 3.5, NAVY)
    c.fill_and_stroke_poly(lens_l, NAVY, NAVY, 3.0)
    c.fill_and_stroke_poly(lens_r, NAVY, NAVY, 3.0)
    # Crisp white specular lens glints
    c.fill_capsule(cx - 26, cy - 58, cx - 18, cy - 50, 2.2, SNOW_WHITE)
    c.fill_capsule(cx + 11, cy - 58, cx + 19, cy - 50, 2.2, SNOW_WHITE)

    # Happy little crab smile!
    smile = quad_bezier((cx - 16, cy + 4), (cx, cy + 18), (cx + 16, cy + 4), 10)
    c.stroke_polyline(smile, 4.8, NAVY, closed=False)


def draw_claw(c, cx, cy, scale=1.0, angle_deg=0.0):
    """Draw a rounded open crab pincer claw."""
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)

    def xf(lx, ly):
        lx *= scale
        ly *= scale
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    # Open pincer silhouette with V-notch on top
    local = [
        (0, 18), (-18, 12), (-24, -6), (-14, -24), (-4, -22),
        (-8, -4), (0, 2), (8, -4), (4, -22), (14, -24),
        (24, -6), (18, 12),
    ]
    pts = [xf(x, y) for x, y in local]
    smooth = catmull_rom_closed(pts, steps=4)
    c.fill_and_stroke_poly(smooth, CORAL, NAVY, 5.0)


def draw_poster_border(c):
    """Subtle clean cream-and-navy poster frame edge."""
    # Crisp inner hairline frame gives a finished printmaker poster feel
    m = 18
    c.fill_rect(0, 0, 1024, m, CREAM_SKY)
    c.fill_rect(0, 1024 - m, 1024, 1024, CREAM_SKY)
    c.fill_rect(0, 0, m, 1024, CREAM_SKY)
    c.fill_rect(1024 - m, 0, 1024, 1024, CREAM_SKY)
    frame = [(m, m), (1024 - m, m), (1024 - m, 1024 - m), (m, 1024 - m)]
    c.stroke_polyline(frame, 6.0, NAVY, closed=True)


# --- Pure-stdlib PNG Encoder with 2x2 Box Downsample ---

def _png_chunk(chunk_type, data):
    return (
        struct.pack(">I", len(data))
        + chunk_type
        + data
        + struct.pack(">I", zlib.crc32(chunk_type + data) & 0xFFFFFFFF)
    )


def encode_downsampled_png(canvas):
    """2x2 box-downsample canvas to OUT_SIZE x OUT_SIZE and encode as RGB PNG."""
    out_w = canvas.width // 2
    out_h = canvas.height // 2
    rows = canvas.rows
    scanlines = []

    for oy in range(out_h):
        ra = rows[oy * 2]
        rb = rows[oy * 2 + 1]
        out = bytearray(1 + out_w * 3)
        out[0] = 0  # PNG filter type 0 (None)
        out[1::3] = bytes(
            (p + q + r + s + 2) >> 2
            for p, q, r, s in zip(ra[0::6], ra[3::6], rb[0::6], rb[3::6])
        )
        out[2::3] = bytes(
            (p + q + r + s + 2) >> 2
            for p, q, r, s in zip(ra[1::6], ra[4::6], rb[1::6], rb[4::6])
        )
        out[3::3] = bytes(
            (p + q + r + s + 2) >> 2
            for p, q, r, s in zip(ra[2::6], ra[5::6], rb[2::6], rb[5::6])
        )
        scanlines.append(bytes(out))

    raw = b"".join(scanlines)
    compressed = zlib.compress(raw, level=6)
    ihdr = struct.pack(">IIBBBBB", out_w, out_h, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", compressed)
        + _png_chunk(b"IEND", b"")
    )


def render_image():
    canvas = Canvas(OUT_SIZE, OUT_SIZE, scale=SCALE, bg=CREAM_SKY)
    draw_background(canvas)
    draw_ice_cream_cart(canvas)
    draw_snowman_hero(canvas)
    draw_crab_customer(canvas)
    draw_poster_border(canvas)
    return encode_downsampled_png(canvas)


def write_outputs(png_bytes):
    """Write PNG to /output if present, and also try script dir and cwd safely."""
    candidates = []
    if os.path.isdir("/output"):
        candidates.append("/output/snowman-beach.png")
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        candidates.append(os.path.join(script_dir, "snowman-beach.png"))
    except Exception:
        pass
    try:
        candidates.append(os.path.join(os.getcwd(), "snowman-beach.png"))
    except Exception:
        pass

    seen = set()
    written = []
    for path in candidates:
        norm = os.path.normpath(path)
        if norm in seen:
            continue
        seen.add(norm)
        try:
            with open(norm, "wb") as f:
                f.write(png_bytes)
            written.append(norm)
        except OSError:
            continue
    return written


def validate_png(png_bytes):
    """Sanity-check the generated PNG header before writing to disk."""
    if len(png_bytes) < 33 or png_bytes[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Invalid PNG signature")
    w, h, bit_depth, color_type = struct.unpack(">IIBB", png_bytes[16:26])
    if (w, h, bit_depth, color_type) != (OUT_SIZE, OUT_SIZE, 8, 2):
        raise ValueError(f"Unexpected PNG IHDR: {w}x{h} bd={bit_depth} ct={color_type}")


def main():
    png_bytes = render_image()
    validate_png(png_bytes)
    written = write_outputs(png_bytes)
    if written:
        print("Wrote snowman-beach.png to: " + ", ".join(written))
    else:
        print("Rendered snowman-beach.png (no writable output directory found)")


if __name__ == "__main__":
    main()
