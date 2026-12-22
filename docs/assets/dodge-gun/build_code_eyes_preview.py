#!/usr/bin/env python3
"""Preview: Vector eyes drawn by code + EMO FX extracted as a separate layer.

Outputs eyes-only, FX-only, and composite GIFs so the overlay can be reviewed
before robot firmware. Eye pose (offset/squash) is taken from EMO frames and
applied to ProceduralFace-style eyes. FX never carries baked EMO eye fill.
"""
from __future__ import annotations

import json
import os
from collections import deque

from PIL import Image

from build_live_hybrid import (
    CY,
    EYE_H,
    EYE_W,
    H,
    LEFT_CX,
    RAD,
    RIGHT_CX,
    SRC,
    TEAL,
    W,
    centroid,
    draw_posed_eyes,
    eye_blobs,
    follow_offsets,
    is_black,
    is_cyan,
    is_eye_fringe,
    is_gun,
    is_vortex,
    is_white,
    load,
    rest_pose,
    save_gif,
    tint_cyan,
)

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "code-eyes-preview")
RED = (230, 48, 42)
FPS_MS = 66
# gesture_gun 000-004 still replay the close-up gun. Impact vortex starts at 005.
HIT_SHATTER_START = 5
# dodge1 bullet flies right and reaches the Vector right eye around frame 059.
HIT_FLY = 60
# Original EMO hit smashes the LEFT eye. Mirror so the dent matches the
# rightward dodge1 bullet used by this preview.
HIT_MIRROR_SHATTER = True


def clear_png_dir(path):
    os.makedirs(path, exist_ok=True)
    for name in os.listdir(path):
        if name.endswith(".png"):
            os.remove(os.path.join(path, name))


def pose_side(pose, cx0):
    squash = pose.get("squash", 1.0)
    return {
        "cx": round(cx0 + pose.get("ox", 0.0), 2),
        "cy": round(CY + pose.get("oy", 0.0), 2),
        "ox": round(pose.get("ox", 0.0), 2),
        "oy": round(pose.get("oy", 0.0), 2),
        "w": EYE_W,
        "h": round(EYE_H * squash, 2),
        "r": RAD,
        "squash": round(squash, 3),
        "visible": bool(pose.get("visible", True)),
    }


def pose_dict(left, right):
    return {
        "left": pose_side(left, LEFT_CX),
        "right": pose_side(right, RIGHT_CX),
    }


def cyan_mask(im):
    px = im.load()
    return [[is_cyan(px[x, y]) for x in range(W)] for y in range(H)]


def erode(mask, rad):
    out = [[False] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if not mask[y][x]:
                continue
            ok = True
            for dy in range(-rad, rad + 1):
                for dx in range(-rad, rad + 1):
                    xx, yy = x + dx, y + dy
                    if not (0 <= xx < W and 0 <= yy < H and mask[yy][xx]):
                        ok = False
                        break
                if not ok:
                    break
            out[y][x] = ok
    return out


def dilate(mask, rad):
    out = [[False] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if not mask[y][x]:
                continue
            for dy in range(-rad, rad + 1):
                for dx in range(-rad, rad + 1):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < W and 0 <= yy < H:
                        out[yy][xx] = True
    return out


def mask_components(mask):
    seen = [[False] * W for _ in range(H)]
    comps = []
    for y in range(H):
        for x in range(W):
            if seen[y][x] or not mask[y][x]:
                continue
            q = deque([(x, y)])
            seen[y][x] = True
            cells = []
            while q:
                cx, cy = q.popleft()
                cells.append((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < W and 0 <= ny < H and not seen[ny][nx] and mask[ny][nx]:
                        seen[ny][nx] = True
                        q.append((nx, ny))
            comps.append(cells)
    return comps


def blob_info(cells):
    xs = [p[0] for p in cells]
    ys = [p[1] for p in cells]
    w = max(xs) - min(xs) + 1
    h = max(ys) - min(ys) + 1
    return {
        "n": len(cells),
        "w": w,
        "h": h,
        "fill": len(cells) / float(max(1, w * h)),
        "cx": sum(xs) / float(len(cells)),
        "cy": sum(ys) / float(len(cells)),
        "x0": min(xs),
        "y0": min(ys),
        "x1": max(xs),
        "y1": max(ys),
        "cells": cells,
    }


def looks_like_eye_core(info):
    if info["n"] < 80 or info["fill"] < 0.66:
        return False
    # Full eye or surviving squint bar. Thin cracks fail the fill/size test.
    if info["h"] >= 18 and info["w"] >= 10:
        return True
    return info["w"] >= 28 and info["h"] >= 8


def eye_cores(emo):
    """Thick EMO eye / squint cores. Erosion breaks thin shatter cracks."""
    out = []
    for rad in (2, 1):
        core = erode(cyan_mask(emo), rad)
        found = []
        for cells in mask_components(core):
            info = blob_info(cells)
            if looks_like_eye_core(info):
                found.append(info)
        if found:
            out = found
            break
    out.sort(key=lambda item: item["n"], reverse=True)
    return out


def longest_run(xs):
    if not xs:
        return []
    xs = sorted(xs)
    best = [xs[0]]
    cur = [xs[0]]
    for x in xs[1:]:
        if x == cur[-1] + 1:
            cur.append(x)
        else:
            if len(cur) > len(best):
                best = cur
            cur = [x]
    if len(cur) > len(best):
        best = cur
    return best


def find_filled_bar(emo, left_side):
    """Find a filled EMO eye / squint bar, ignoring thin vertical beams."""
    px = emo.load()
    x0, x1 = (0, W // 2) if left_side else (W // 2, W)
    row_runs = []
    for y in range(H):
        xs = [
            x
            for x in range(x0, x1)
            if is_cyan(px[x, y]) or is_eye_fringe(px[x, y])
        ]
        run = longest_run(xs)
        # Wide enough to be an eye/squint. Thin beams stay out.
        # Shatter cracks can split a squint, so allow a 2px row gap below.
        if len(run) >= 22:
            row_runs.append((y, run))
    if len(row_runs) < 5:
        return None
    # Keep the densest contiguous horizontal band.
    best = None
    start = 0
    while start < len(row_runs):
        end = start
        while end + 1 < len(row_runs) and row_runs[end + 1][0] <= row_runs[end][0] + 2:
            end += 1
        band = row_runs[start : end + 1]
        score = sum(len(run) for _, run in band)
        if best is None or score > best[0]:
            best = (score, band)
        start = end + 1
    band = squint_core(best[1])
    cells = [(x, y) for y, run in band for x in run]
    if len(cells) < 120:
        return None
    info = blob_info(cells)
    if info["w"] < 24:
        return None
    return info


def solid_gun_mask(im):
    """Keep the barrel / bullet body. Drop thin smoke streaks stamped on eyes."""
    px = im.load()
    mask = [[is_gun(px[x, y]) for x in range(W)] for y in range(H)]
    opened = dilate(erode(mask, 1), 1)
    keep = [[False] * W for _ in range(H)]
    for cells in mask_components(opened):
        if len(cells) < 40:
            continue
        for x, y in cells:
            keep[y][x] = True
    return dilate(keep, 1)


def is_shatter_frame(emo):
    cores = eye_cores(emo)
    left = any(c["cx"] < W / 2 and c["h"] >= 16 for c in cores)
    right = any(c["cx"] >= W / 2 and c["h"] >= 16 for c in cores)
    medium = [c for c in mask_components(cyan_mask(emo)) if len(c) >= 8]
    return ((not left or not right) and len(medium) >= 4) or len(medium) >= 8


def eye_fill_mask(emo):
    """Drop EMO eye fill + fringe/rim. Keep cracks, shards, gun, bullet, rings."""
    cores = eye_cores(emo)
    bars = [b for b in (find_filled_bar(emo, True), find_filled_bar(emo, False)) if b]
    mask = [[False] * W for _ in range(H)]
    for info in cores + bars:
        for x, y in info["cells"]:
            mask[y][x] = True
    # Grow back to the full eye body, including the bright EMO rim.
    mask = dilate(mask, 5)
    px = emo.load()
    near = dilate(mask, 2)
    for y in range(H):
        for x in range(W):
            if not near[y][x]:
                continue
            c = px[x, y]
            if is_gun(c) or is_white(c):
                continue
            if is_cyan(c) or is_eye_fringe(c):
                mask[y][x] = True
    return mask, cores + bars


def is_eye_tint(c):
    """Bright cyan-white EMO eye highlight. These also pass is_white, so they leak into FX."""
    r, g, b = c
    return g >= 130 and b >= 120 and g >= r + 16 and b >= r + 6 and abs(g - b) <= 48


def warm_orange(c):
    r, g, b = c
    return (not is_black(c)) and r >= 70 and r >= g + 6 and r >= b + 18


def bullet_highlight(c):
    r, g, b = c
    return (
        r >= 170
        and g >= 150
        and b >= 120
        and r + 8 >= g
        and r >= b + 8
        and not is_eye_tint(c)
    )


def trail_pixel(c):
    """Pale green muzzle trail. Gray eye-rim highlights have r >= g and stay out."""
    r, g, b = c
    if is_black(c) or is_eye_tint(c) or is_cyan(c) or is_eye_fringe(c):
        return False
    return g >= r + 6 and b >= 125 and max(c) >= 140 and r >= 110 and (g - b) <= 55


def trail_bridge_pixel(c):
    """Olive neck between the pale trail and the bullet. Eye cyan stays out."""
    if is_black(c) or max(c) < 64:
        return False
    if is_eye_tint(c) or is_cyan(c) or is_eye_fringe(c):
        return False
    r, g, b = c
    return (
        trail_pixel(c)
        or is_gun(c)
        or warm_orange(c)
        or bullet_highlight(c)
        or (is_white(c) and g + 2 >= r)
    )


def intact_candidate(c):
    if is_black(c) or max(c) < 28 or is_eye_tint(c) or is_cyan(c) or is_eye_fringe(c):
        return False
    return is_gun(c) or is_white(c) or warm_orange(c) or bullet_highlight(c)


def emo_eye_mask(emo, rad):
    px = emo.load()
    mask = [[False] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            c = px[x, y]
            if is_cyan(c) or is_eye_fringe(c) or is_eye_tint(c):
                mask[y][x] = True
    return dilate(mask, rad) if rad else mask


def squint_core(band):
    """Drop beam / debris rows so a surviving squint keeps its real height."""
    strong = [(y, run) for y, run in band if len(run) >= 28]
    if len(strong) < 4:
        return band
    best = None
    start = 0
    while start < len(strong):
        end = start
        while end + 1 < len(strong) and strong[end + 1][0] <= strong[end][0] + 2:
            end += 1
        stretch = strong[start : end + 1]
        score = sum(len(run) for _, run in stretch)
        if best is None or score > best[0]:
            best = (score, stretch)
        start = end + 1
    return best[1]


def extract_intact_fx(emo):
    """Gun barrel, bullet, and muzzle trail. Drop EMO eyes, their shadow, and the bright rim.

    EMO eye highlights are cyan-white and pass is_white. The dark rim is gray-olive and
    passes is_gun. Keeping every gun/white blob therefore stamps the old eye back onto
    the FX layer after the bullet separates.
    """
    px = emo.load()
    warm = [[warm_orange(px[x, y]) for x in range(W)] for y in range(H)]
    core = erode(warm, 1)
    body = [[False] * W for _ in range(H)]
    bodies = []
    for cells in mask_components(core):
        if len(cells) < 10:
            continue
        info = blob_info(cells)
        # Thin warm streaks are muzzle smoke, not the barrel or bullet body.
        if info["fill"] < 0.28 and min(info["w"], info["h"]) <= 6:
            continue
        bodies.append(info)
        for x, y in cells:
            body[y][x] = True
    halo = dilate(body, 3)
    near = emo_eye_mask(emo, 3)
    near_wide = emo_eye_mask(emo, 5)
    keep = [[False] * W for _ in range(H)]
    trail_keep = [[False] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            c = px[x, y]
            if warm[y][x] and halo[y][x]:
                keep[y][x] = True
                continue
            if not intact_candidate(c):
                continue
            if halo[y][x]:
                # Beside an EMO eye, keep only the bullet/barrel highlight.
                if near[y][x] and not (
                    warm_orange(c)
                    or bullet_highlight(c)
                    or (is_white(c) and max(c) >= 190 and c[0] + 8 >= c[1])
                ):
                    continue
                keep[y][x] = True
                continue
            if not near[y][x]:
                keep[y][x] = True

    bullets = [b for b in bodies if b["n"] < 500]
    if bullets:
        bullet = max(bullets, key=lambda b: b["n"])
        y0 = max(0, bullet["y0"] - 4)
        y1 = min(H - 1, bullet["y1"] + 4)
        trail = [[False] * W for _ in range(H)]
        for y in range(y0, y1 + 1):
            for x in range(max(0, bullet["x0"] - 36), min(W, bullet["x0"] + 2)):
                if trail_pixel(px[x, y]):
                    trail[y][x] = True
        reach = dilate(halo, 8)
        for cells in mask_components(trail):
            info = blob_info(cells)
            if info["n"] < 12 or info["w"] < 8:
                continue
            # Eye-rim arcs are tall. The muzzle trail is a flat band.
            if info["h"] >= info["w"] + 4 and info["h"] >= 14:
                continue
            close = (
                info["x1"] >= bullet["x0"] - 16
                and info["y1"] >= bullet["y0"] - 4
                and info["y0"] <= bullet["y1"] + 4
            )
            if not close and not any(reach[y][x] for x, y in cells):
                continue
            for x, y in cells:
                keep[y][x] = True
                trail_keep[y][x] = True
            bx0 = max(0, info["x1"])
            bx1 = min(W - 1, bullet["x0"] + 2)
            by0 = max(0, min(info["y0"], bullet["y0"]) - 1)
            by1 = min(H - 1, max(info["y1"], bullet["y1"]) + 1)
            for y in range(by0, by1 + 1):
                for x in range(bx0, bx1 + 1):
                    if trail_bridge_pixel(px[x, y]):
                        keep[y][x] = True
                        trail_keep[y][x] = True

    out = Image.new("RGB", (W, H), (0, 0, 0))
    op = out.load()
    for cells in mask_components(keep):
        info = blob_info(cells)
        warm_n = sum(1 for x, y in cells if warm_orange(px[x, y]))
        trail_n = sum(1 for x, y in cells if trail_keep[y][x])
        touches_eye = any(near_wide[y][x] for x, y in cells)
        # A detached trail may overlap the eye it just left. Keep it by trail pixels,
        # not by the old "small blob" rule that also kept eye-rim pieces.
        if warm_n >= 8 or trail_n >= 12 or ((not touches_eye) and info["n"] >= 16):
            for x, y in cells:
                op[x, y] = px[x, y]
    return out


def surviving_eye_mask(emo, mirrored):
    """Mask of the EMO eye that must be replaced by a live Vector squint."""
    survive_left = mirrored
    bar = find_filled_bar(emo, survive_left)
    mask = [[False] * W for _ in range(H)]
    if bar:
        for x, y in bar["cells"]:
            mask[y][x] = True
    else:
        for core in eye_cores(emo):
            on_left = core["cx"] < W / 2
            if on_left == survive_left:
                for x, y in core["cells"]:
                    mask[y][x] = True
    # Cover the dark EMO rim / shadow around that eye.
    return dilate(mask, 8)


def extract_fx(emo, shatter=False, mirrored=False):
    """Keep gun / bullet / rings / cracks. Drop every EMO eye, including squint."""
    if not shatter:
        return extract_intact_fx(emo), False, []
    fill_mask, cores = eye_fill_mask(emo)
    survive = surviving_eye_mask(emo, mirrored)
    out = Image.new("RGB", (W, H), (0, 0, 0))
    px = emo.load()
    op = out.load()
    for y in range(H):
        for x in range(W):
            c = px[x, y]
            if is_black(c) or max(c) < 28:
                continue
            # Surviving EMO eye, rim, and shadow stay out. Vector draws the squint.
            if survive[y][x] and not (is_gun(c) or is_white(c)):
                continue
            if is_gun(c) or is_white(c):
                op[x, y] = c
                continue
            if fill_mask[y][x] and (is_cyan(c) or is_eye_fringe(c) or is_vortex(c)):
                continue
            if is_vortex(c):
                op[x, y] = c
                continue
            if is_cyan(c) or is_eye_fringe(c):
                # Shatter debris stays. Eye fill already removed above.
                if not fill_mask[y][x]:
                    op[x, y] = c
                continue
            op[x, y] = c
    return out, True, cores


def bright_on_eye(c):
    if is_gun(c) or is_white(c):
        return True
    if is_vortex(c) and max(c) >= 90:
        return True
    if (is_cyan(c) or is_eye_fringe(c)) and max(c) >= 140:
        return True
    return False


def gun_density(fx, x, y, rad=4):
    n = 0
    for yy in range(max(0, y - rad), min(H, y + rad + 1)):
        for xx in range(max(0, x - rad), min(W, x + rad + 1)):
            if is_gun(fx[xx, yy]):
                n += 1
    return n


def overlay_fx_on_eyes(eyes_rgb, fx_rgb, color):
    face = eyes_rgb.convert("RGBA")
    fp = face.load()
    fx = fx_rgb.load()
    ep = eyes_rgb.load()
    gun_body = solid_gun_mask(fx_rgb)
    for y in range(H):
        for x in range(W):
            c = fx[x, y]
            if is_black(c):
                continue
            on_eye = ep[x, y] != (0, 0, 0)
            # Thin EMO smoke / rim trails sit on the live eye. Keep only barrel body.
            if on_eye and is_gun(c) and (not gun_body[y][x] or gun_density(fx, x, y) < 20):
                continue
            if on_eye and not bright_on_eye(c):
                # Keep the live Vector eye. Dim EMO smoke / leftover rim stays off.
                continue
            if is_gun(c) or is_white(c) or (is_vortex(c) and max(c) >= 90):
                fp[x, y] = c + (255,)
                continue
            if is_cyan(c) or is_eye_fringe(c):
                fp[x, y] = tint_cyan(c, color) + (255,)
                continue
            fp[x, y] = c + (255,)
    return face.convert("RGB")


def follow_pose(emo, rest_l, rest_r):
    loff, roff, squash, _, _ = follow_offsets(emo, rest_l, rest_r)
    left = {"ox": loff[0], "oy": loff[1], "squash": squash, "visible": True}
    right = {"ox": roff[0], "oy": roff[1], "squash": squash, "visible": True}
    return left, right


def surviving_eye_height(emo, core, fill_mask):
    px = emo.load()
    ys = []
    for y in range(max(0, core["y0"] - 6), min(H, core["y1"] + 7)):
        for x in range(max(0, core["x0"] - 6), min(W, core["x1"] + 7)):
            if fill_mask[y][x] and (is_cyan(px[x, y]) or is_eye_fringe(px[x, y])):
                ys.append(y)
    if not ys:
        return core["h"]
    return max(ys) - min(ys) + 1


def clamp_eye_oy(oy, squash):
    eh = max(18, int(round(EYE_H * squash)))
    cy = CY + oy
    half = eh / 2.0
    if cy - half < 1:
        cy = 1 + half
    if cy + half > H - 2:
        cy = H - 2 - half
    return cy - CY


def smash_pose(emo, rest_l, rest_r, rest_h, mirrored, prev_survive=None):
    """Hide the smashed Vector eye. Surviving eye follows EMO squint pose."""
    fill_mask, cores = eye_fill_mask(emo)
    # After optional mirror, smash is on the right and the squint is on the left.
    survive_left = mirrored
    survive = find_filled_bar(emo, survive_left)
    if survive is None:
        for core in cores:
            on_left = core["cx"] < W / 2
            if on_left == survive_left and core["fill"] >= 0.66:
                if survive is None or core["n"] > survive["n"]:
                    survive = core
    smashed_has_eye = False
    for core in cores:
        on_left = core["cx"] < W / 2
        if on_left != survive_left and core["h"] >= 28 and core["fill"] >= 0.66:
            smashed_has_eye = True

    if survive_left:
        left_rest = (W - 1 - rest_r[0], rest_r[1], rest_r[2]) if rest_r else rest_l
        if survive:
            # Bar height tracks the squint. Dilated fill grows when a beam crosses it.
            height = survive["h"] if survive.get("h") else surviving_eye_height(emo, survive, fill_mask)
            squash = max(0.28, min(1.0, height / float(rest_h or 46)))
            ox = survive["cx"] - (left_rest[0] if left_rest else survive["cx"])
            oy = clamp_eye_oy(
                survive["cy"] - (left_rest[1] if left_rest else survive["cy"]),
                squash,
            )
            left = {"ox": ox, "oy": oy, "squash": squash, "visible": True}
        elif prev_survive:
            left = dict(prev_survive)
        else:
            left = rest_pose()
        right = {
            "ox": 0.0,
            "oy": 0.0,
            "squash": 1.0,
            "visible": smashed_has_eye,
        }
        return left, right, left

    if survive:
        height = survive["h"] if survive.get("h") else surviving_eye_height(emo, survive, fill_mask)
        squash = max(0.28, min(1.0, height / float(rest_h or 46)))
        ox = survive["cx"] - (rest_r[0] if rest_r else survive["cx"])
        oy = clamp_eye_oy(
            survive["cy"] - (rest_r[1] if rest_r else survive["cy"]),
            squash,
        )
        right = {"ox": ox, "oy": oy, "squash": squash, "visible": True}
    elif prev_survive:
        right = dict(prev_survive)
    else:
        right = rest_pose()
    left = {
        "ox": 0.0,
        "oy": 0.0,
        "squash": 1.0,
        "visible": smashed_has_eye,
    }
    return left, right, right


def upscale(im, scale=3):
    return im.resize((W * scale, H * scale), Image.Resampling.NEAREST)


def save_gif_scaled(frame_dir, gif_path, duration=FPS_MS, scale=3):
    names = sorted(n for n in os.listdir(frame_dir) if n.endswith(".png"))
    frames = [upscale(Image.open(os.path.join(frame_dir, n)).convert("RGB"), scale) for n in names]
    frames[0].save(
        gif_path,
        save_all=True,
        append_images=frames[1:],
        duration=duration,
        loop=0,
    )


def side_by_side(eyes_dir, fx_dir, comp_dir, gif_path, scale=2):
    names = sorted(n for n in os.listdir(comp_dir) if n.endswith(".png"))
    frames = []
    gap = 4
    for n in names:
        e = upscale(Image.open(os.path.join(eyes_dir, n)).convert("RGB"), scale)
        f = upscale(Image.open(os.path.join(fx_dir, n)).convert("RGB"), scale)
        c = upscale(Image.open(os.path.join(comp_dir, n)).convert("RGB"), scale)
        sheet = Image.new("RGB", (e.width * 3 + gap * 2, e.height), (12, 12, 12))
        sheet.paste(e, (0, 0))
        sheet.paste(f, (e.width + gap, 0))
        sheet.paste(c, (e.width * 2 + gap * 2, 0))
        frames.append(sheet)
    frames[0].save(
        gif_path,
        save_all=True,
        append_images=frames[1:],
        duration=FPS_MS,
        loop=0,
    )


def render_clip(kind, color_name, color, rest_l, rest_r, rest_h):
    eyes_dir = os.path.join(OUT, f"{kind}_eyes_{color_name}")
    fx_dir = os.path.join(OUT, f"{kind}_fx")
    comp_dir = os.path.join(OUT, f"{kind}_composite_{color_name}")
    clear_png_dir(eyes_dir)
    clear_png_dir(fx_dir)
    clear_png_dir(comp_dir)
    poses = []
    prev_survive = None

    frames = []
    if kind == "miss":
        for i in range(90):
            frames.append(("dodge", i, os.path.join(SRC, f"gesture_gun_dodge1/{i:03d}.png"), False))
    else:
        # Keep flying until the bullet reaches the right eye, then smash that side.
        for i in range(HIT_FLY):
            frames.append(("fly", i, os.path.join(SRC, f"gesture_gun_dodge1/{i:03d}.png"), False))
        for i in range(HIT_SHATTER_START, 75):
            frames.append(("hit", i, os.path.join(SRC, f"gesture_gun/{i:03d}.png"), HIT_MIRROR_SHATTER))

    for idx, (phase, src_i, path, mirrored) in enumerate(frames):
        emo = load(path)
        if mirrored:
            emo = emo.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if phase == "dodge":
            left, right = follow_pose(emo, rest_l, rest_r)
        elif phase == "fly":
            # Hit does not dodge away. Eyes stay so the inbound bullet can land.
            left, right = rest_pose(), rest_pose()
        else:
            left, right, prev_survive = smash_pose(
                emo, rest_l, rest_r, rest_h, mirrored, prev_survive
            )
        eyes = draw_posed_eyes(color, left, right).convert("RGB")
        fx, shatter, _ = extract_fx(emo, shatter=(phase == "hit"), mirrored=mirrored)
        comp = overlay_fx_on_eyes(eyes, fx, color)
        eyes.save(os.path.join(eyes_dir, f"{idx:03d}.png"))
        fx.save(os.path.join(fx_dir, f"{idx:03d}.png"))
        comp.save(os.path.join(comp_dir, f"{idx:03d}.png"))
        poses.append(
            {
                "frame": idx,
                "phase": phase,
                "src": os.path.basename(os.path.dirname(path)) + "/" + os.path.basename(path),
                "mirrored": mirrored,
                "shatter": shatter,
                "eyes": pose_dict(left, right),
            }
        )
    return eyes_dir, fx_dir, comp_dir, poses


def rest_eye_height(rest_cells):
    if not rest_cells:
        return 46
    ys = [p[1] for p in rest_cells]
    return max(ys) - min(ys) + 1


def main():
    rest = load(os.path.join(SRC, "gesture_gun_dodge1/010.png"))
    rl, rr, _, _ = eye_blobs(rest)
    rest_l, rest_r = centroid(rl), centroid(rr)
    rest_h = rest_eye_height(rr or rl)
    os.makedirs(os.path.join(OUT, "preview"), exist_ok=True)

    jobs = []
    for kind in ("miss", "hit"):
        for color_name, color in (("teal", TEAL), ("red", RED)):
            eyes_dir, fx_dir, comp_dir, poses = render_clip(
                kind, color_name, color, rest_l, rest_r, rest_h
            )
            jobs.append((kind, color_name, eyes_dir, fx_dir, comp_dir, poses))

    prev = os.path.join(OUT, "preview")
    written = set()
    for kind, color_name, eyes_dir, fx_dir, comp_dir, poses in jobs:
        save_gif_scaled(eyes_dir, os.path.join(prev, f"{kind}_eyes_{color_name}.gif"))
        save_gif_scaled(comp_dir, os.path.join(prev, f"{kind}_composite_{color_name}.gif"))
        fx_key = f"{kind}_fx"
        if fx_key not in written:
            save_gif_scaled(fx_dir, os.path.join(prev, f"{kind}_fx.gif"))
            written.add(fx_key)
        if color_name == "teal":
            side_by_side(
                eyes_dir,
                fx_dir,
                comp_dir,
                os.path.join(prev, f"{kind}_eyes_fx_composite.gif"),
            )
        with open(os.path.join(OUT, f"{kind}_eye_pose_{color_name}.json"), "w") as f:
            json.dump(
                {
                    "oled": [W, H],
                    "eye_nominal": {"w": EYE_W, "h": EYE_H, "r": RAD, "cy": CY},
                    "note": "Eyes drawn by code from this pose. FX is a separate overlay.",
                    "frames": poses,
                },
                f,
                indent=2,
            )

    # Native-size GIFs too, for OLED-accurate check.
    for kind, color_name, eyes_dir, fx_dir, comp_dir, _ in jobs:
        save_gif(comp_dir, os.path.join(prev, f"{kind}_composite_{color_name}_1x.gif"))

    export_robot_pack()
    print("wrote", OUT)


def export_robot_pack():
    """FX-only frames + eye pose. Robot draws ProceduralFace live and overlays these."""
    import shutil

    pack = os.path.join(OUT, "robot_pack")
    if os.path.isdir(pack):
        shutil.rmtree(pack)
    os.makedirs(pack)
    for kind, fx_name, pose_name in (
        ("miss", "miss_fx", "miss_eye_pose_teal.json"),
        ("hit", "hit_fx", "hit_eye_pose_teal.json"),
    ):
        dst = os.path.join(pack, kind)
        os.makedirs(dst)
        src = os.path.join(OUT, fx_name)
        for name in sorted(n for n in os.listdir(src) if n.endswith(".png")):
            shutil.copy2(os.path.join(src, name), os.path.join(dst, name))
        shutil.copy2(os.path.join(OUT, pose_name), os.path.join(pack, f"{kind}_pose.json"))

    # Robot source pack used by vic-cloud. Copy this tree onto the robot.
    repo = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
    live = os.path.join(repo, "anki", "vic-cloudless", "wireos-sfx", "hands_up", "live_fx")
    if os.path.isdir(live):
        shutil.rmtree(live)
    shutil.copytree(pack, live)


if __name__ == "__main__":
    main()
