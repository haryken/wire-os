#!/usr/bin/env python3
"""Build Vector-eye hybrid OLED frames from EMO gesture_gun / dodge1 sprites.

Eyes: ProceduralFace 43x57 at Vector positions, follow EMO dodge motion.
FX: gun, bullet, vortex rings, shatter — taken from the EMO sample frames.
"""
from __future__ import annotations

import math
import os
from collections import deque

from PIL import Image, ImageDraw

W, H = 184, 96
EYE_W, EYE_H, RAD = 43, 57, 11
LEFT_CX, RIGHT_CX, CY = 46, 138, 48
TEAL = (0, 210, 190)
# ProceduralFaceDrawer: kProcFace_HotspotFalloff=0.48. Default GlowSize=-1 → no outer glow.
HOTSPOT_FALLOFF = 0.48
EYE_LIGHTNESS = 1.0

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "emo-gun/sprites/184x96")
OUT = os.path.join(ROOT, "live-hybrid")
FLY = 28
# gesture_gun 000-001 replay the close-up gun after dodge1 fly. Shatter starts at 002.
HIT_SHATTER_START = 2


def is_black(c):
    return c[0] + c[1] + c[2] < 34


def is_gun(c):
    r, g, b = c
    return r > 70 and r + 10 >= g and r > b + 14 and g > 24


def is_white(c):
    r, g, b = c
    return r > 145 and g > 145 and b > 130


def is_cyan(c):
    r, g, b = c
    if is_black(c) or is_gun(c) or is_white(c):
        return False
    return g > 40 and b > 36 and (g + b) > r * 1.35 and max(g, b) > r + 12


def is_eye_fringe(c):
    """Dark leftover EMO eye pixels that fail the bright-cyan test."""
    r, g, b = c
    if is_black(c) or is_gun(c) or is_white(c) or is_vortex(c):
        return False
    return g >= 36 and b >= 32 and g + b > r + 28 and abs(g - b) < 40


def is_vortex(c):
    """Gray / tan swirl rings that are neither gun nor eye fill."""
    r, g, b = c
    if is_black(c) or is_gun(c) or is_white(c) or is_cyan(c):
        return False
    mx, mn = max(r, g, b), min(r, g, b)
    return mx >= 28 and (mx - mn) < 55


def load(path):
    return Image.open(path).convert("RGB")


def components(im, pred):
    px = im.load()
    seen = [[False] * W for _ in range(H)]
    comps = []
    for y in range(H):
        for x in range(W):
            if seen[y][x] or not pred(px[x, y]):
                continue
            q = deque([(x, y)])
            seen[y][x] = True
            cells = []
            while q:
                cx, cy = q.popleft()
                cells.append((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < W and 0 <= ny < H and not seen[ny][nx] and pred(px[nx, ny]):
                        seen[ny][nx] = True
                        q.append((nx, ny))
            comps.append(cells)
    return comps


def fill_holes(mask):
    vis = [[False] * W for _ in range(H)]
    q = deque()
    for x in range(W):
        q.append((x, 0))
        q.append((x, H - 1))
    for y in range(H):
        q.append((0, y))
        q.append((W - 1, y))
    while q:
        x, y = q.popleft()
        if x < 0 or x >= W or y < 0 or y >= H or vis[y][x] or mask[y][x]:
            continue
        vis[y][x] = True
        q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    out = [row[:] for row in mask]
    for y in range(H):
        for x in range(W):
            if not vis[y][x]:
                out[y][x] = True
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


def centroid(cells):
    if not cells:
        return None
    n = len(cells)
    return (
        sum(p[0] for p in cells) / n,
        sum(p[1] for p in cells) / n,
        n,
    )


def eye_blobs(im):
    comps = components(im, is_cyan)
    comps.sort(key=len, reverse=True)
    left = right = None
    for cells in comps:
        if len(cells) < 160:
            continue
        cx = sum(p[0] for p in cells) / len(cells)
        if cx < W / 2 and left is None:
            left = cells
        elif cx >= W / 2 and right is None:
            right = cells
        if left and right:
            break
    medium = [c for c in comps if len(c) >= 10]
    shatter = len(medium) >= 8 or (
        (left is None or len(left) < 500) and (right is None or len(right) < 500) and len(medium) >= 4
    )
    return left, right, shatter, comps


def blob_mask(cells, rad=2):
    m = [[False] * W for _ in range(H)]
    if not cells:
        return m
    for x, y in cells:
        m[y][x] = True
    return dilate(fill_holes(m), rad)


def union_mask(*masks):
    out = [[False] * W for _ in range(H)]
    for m in masks:
        for y in range(H):
            row = m[y]
            dest = out[y]
            for x in range(W):
                if row[x]:
                    dest[x] = True
    return out


def _eye_geom(squash=1.0):
    eh = max(18, int(round(EYE_H * squash)))
    rad = max(6, int(round(RAD * min(1.0, squash + 0.15))))
    return eh, rad


def _paint_one_eye(face, cx, cy, eh, rad, color):
    """ProceduralFaceDrawer-style eye: shape × hotspot, hue from EyeColor. No dark rim/glow."""
    ew, eh_f = float(EYE_W), float(eh)
    # 1px pad only for AA — default Vector GlowSize=-1 so no outer halo ring.
    pad = 2
    scale = 2
    lw = int(ew) + pad * 2
    lh = int(eh_f) + pad * 2
    big = Image.new("L", (lw * scale, lh * scale), 0)
    d = ImageDraw.Draw(big)
    d.rounded_rectangle(
        [
            pad * scale,
            pad * scale,
            (pad + ew) * scale - 1,
            (pad + eh_f) * scale - 1,
        ],
        radius=rad * scale,
        fill=255,
    )
    # Box downsample ≈ mild AA without a fat blur fringe.
    shape = big.resize((lw, lh), Image.Resampling.BOX)
    sigma_x = HOTSPOT_FALLOFF * ew
    sigma_y = HOTSPOT_FALLOFF * eh_f
    hx = pad + ew * 0.5
    hy = pad + eh_f * 0.5
    sp = shape.load()
    ox = int(round(cx - ew / 2.0)) - pad
    oy = int(round(cy - eh_f / 2.0)) - pad
    fp = face.load()
    cr, cg, cb = color
    for y in range(lh):
        fy = oy + y
        if fy < 0 or fy >= H:
            continue
        for x in range(lw):
            fx = ox + x
            if fx < 0 or fx >= W:
                continue
            cov = sp[x, y] / 255.0
            if cov < 0.12:
                continue
            dx = (x + 0.5) - hx
            dy = (y + 0.5) - hy
            # Same as ProceduralFace: eyeValue *= gaussian falloff (center bright, edge dimmer teal).
            fall = math.exp(-0.5 * ((dx / sigma_x) ** 2 + (dy / sigma_y) ** 2))
            # Floor so rim stays teal (no near-black vignette / "bóng đen").
            v = max(0.78, fall) * EYE_LIGHTNESS
            # Tiny OLED noise like FaceDraw scanline path (very mild).
            n = 1.0 + ((((x * 37 + y * 17) & 7) - 3) / 255.0)
            v = max(0.0, min(1.0, v * n))
            # Always opaque — RGBA→RGB on black turns soft alpha into a fake dark border.
            fp[fx, fy] = (
                int(cr * v + 0.5),
                int(cg * v + 0.5),
                int(cb * v + 0.5),
                255,
            )


def draw_eyes(color, loff=(0.0, 0.0), roff=(0.0, 0.0), squash=1.0):
    return draw_posed_eyes(
        color,
        {"ox": loff[0], "oy": loff[1], "squash": squash, "visible": True},
        {"ox": roff[0], "oy": roff[1], "squash": squash, "visible": True},
    )


def rest_pose():
    return {"ox": 0.0, "oy": 0.0, "squash": 1.0, "visible": True}


def draw_posed_eyes(color, left, right):
    """Draw Vector eyes with independent pose. Hidden eyes stay off for shatter."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    for pose, cx0 in ((left, LEFT_CX), (right, RIGHT_CX)):
        if not pose.get("visible", True):
            continue
        squash = pose.get("squash", 1.0)
        eh, rad = _eye_geom(squash)
        _paint_one_eye(
            im,
            cx0 + pose.get("ox", 0.0),
            CY + pose.get("oy", 0.0),
            eh,
            rad,
            color,
        )
    return im


def in_round_eye(x, y, cx, cy, squash=1.0):
    eh, rad = _eye_geom(squash)
    x0 = cx - EYE_W / 2
    y0 = cy - eh / 2
    x1 = x0 + EYE_W
    y1 = y0 + eh
    if x < x0 or x >= x1 or y < y0 or y >= y1:
        return False
    dx = dy = 0
    if x < x0 + rad:
        dx = x0 + rad - x
    elif x >= x1 - rad:
        dx = x - (x1 - rad - 1)
    if y < y0 + rad:
        dy = y0 + rad - y
    elif y >= y1 - rad:
        dy = y - (y1 - rad - 1)
    if dx > 0 and dy > 0 and dx * dx + dy * dy > rad * rad:
        return False
    return True


def tint_cyan(c, color):
    r, g, b = c
    v = max(r, g, b) / 255.0
    return (
        int(color[0] * v),
        int(color[1] * v),
        int(color[2] * v),
    )


def _bright_fx(c):
    """Gun / bullet / bright swirl only — skip dark vortex that carves black into eyes."""
    if is_gun(c) or is_white(c):
        return True
    if is_vortex(c) and max(c) >= 90:
        return True
    return False


def overlay_fx(face, emo, eye_mask, color, loff, roff, squash, drop_eye_cyan=True):
    px = emo.load()
    fp = face.load()
    lcx, lcy = LEFT_CX + loff[0], CY + loff[1]
    rcx, rcy = RIGHT_CX + roff[0], CY + roff[1]
    for y in range(H):
        for x in range(W):
            c = px[x, y]
            if is_black(c) or max(c) < 28:
                continue
            inside_eye = in_round_eye(x, y, lcx, lcy, squash) or in_round_eye(
                x, y, rcx, rcy, squash
            )
            if _bright_fx(c) and max(c) >= 90:
                fp[x, y] = c + (255,)
                continue
            # Dark swirl / fringe on the eye plate → keep Vector eye, don't stamp black.
            if inside_eye and (is_vortex(c) or is_eye_fringe(c) or max(c) < 90):
                continue
            if is_cyan(c) or is_eye_fringe(c):
                if drop_eye_cyan and (eye_mask[y][x] or inside_eye):
                    continue
                fp[x, y] = tint_cyan(c, color) + (230,)
                continue
            if is_vortex(c):
                fp[x, y] = c + (255,)
                continue
            fp[x, y] = c + (255,)
    return face


def restore_eyes_keep_fx(face, emo, color, loff, roff, squash):
    """Repaint Vector eyes wherever the eye sprite is; only bright FX on top."""
    eyes = draw_eyes(color, loff, roff, squash)
    ep = eyes.load()
    fp = face.load()
    px = emo.load()
    for y in range(H):
        for x in range(W):
            er, eg, eb, ea = ep[x, y]
            # Trust the painted sprite (includes AA edge), not only the hard round-rect test.
            if ea < 200 or eg + eb < 80:
                continue
            c = px[x, y]
            if _bright_fx(c) and max(c) >= 90:
                fp[x, y] = c + (255,)
            else:
                fp[x, y] = (er, eg, eb, 255)
    return face


def follow_offsets(emo, rest_l, rest_r):
    left, right, _, _ = eye_blobs(emo)
    loff = roff = (0.0, 0.0)
    squash = 1.0
    cl, cr = centroid(left), centroid(right)
    if cl and rest_l and cl[2] > 350:
        loff = (cl[0] - rest_l[0], cl[1] - rest_l[1])
    if cr and rest_r and cr[2] > 350:
        roff = (cr[0] - rest_r[0], cr[1] - rest_r[1])
    elif cl and rest_l and cl[2] > 350:
        roff = loff
    elif cr and rest_r and cr[2] > 350:
        loff = roff
    # Squash from blob height vs rest, so dodge lean reads like EMO.
    heights = []
    for cells in (left, right):
        if cells and len(cells) > 350:
            ys = [p[1] for p in cells]
            heights.append(max(ys) - min(ys) + 1)
    if heights and rest_l:
        squash = max(0.42, min(1.0, (sum(heights) / len(heights)) / 46.0))
    return loff, roff, squash, left, right


def compose_dodge(emo, color, rest_l, rest_r, follow=True):
    loff = roff = (0.0, 0.0)
    squash = 1.0
    left = right = None
    if follow:
        loff, roff, squash, left, right = follow_offsets(emo, rest_l, rest_r)
    else:
        left, right, _, _ = eye_blobs(emo)
    face = draw_eyes(color, loff, roff, squash)
    mask = union_mask(blob_mask(left, 4), blob_mask(right, 4))
    vec = blob_mask(
        [
            (x, y)
            for y in range(H)
            for x in range(W)
            if in_round_eye(x, y, LEFT_CX + loff[0], CY + loff[1], squash)
            or in_round_eye(x, y, RIGHT_CX + roff[0], CY + roff[1], squash)
        ],
        2,
    )
    mask = union_mask(mask, vec)
    face = overlay_fx(face, emo, mask, color, loff, roff, squash, drop_eye_cyan=True)
    face = restore_eyes_keep_fx(face, emo, color, loff, roff, squash)
    return face.convert("RGB")


def compose_hit(emo, color, force_overlay=False):
    left, right, shatter, comps = eye_blobs(emo)
    intact = (
        not shatter
        and right is not None
        and len(right) > 700
        and (left is None or len(left) > 200)
    )
    if force_overlay or intact:
        return compose_dodge(emo, color, None, None, follow=False)

    face = draw_eyes(color)
    px = emo.load()
    fp = face.load()

    # Map EMO shatter/debris onto Vector eye boxes so cracks cover the live eyes.
    src_l = (28, 6, 92, 90)
    src_r = (92, 6, 156, 90)

    def stamp(src, dcx, dcy):
        x0, y0, x1, y1 = src
        sw, sh = max(1, x1 - x0), max(1, y1 - y0)
        dw, dh = EYE_W + 10, EYE_H + 10
        dx0 = int(dcx - dw / 2)
        dy0 = int(dcy - dh / 2)
        for y in range(y0, y1):
            for x in range(x0, x1):
                if not (0 <= x < W and 0 <= y < H):
                    continue
                c = px[x, y]
                if is_black(c):
                    continue
                # Drop intact EMO fill; keep cracks, glass, debris.
                if is_cyan(c) and not shatter and left and right:
                    continue
                if is_cyan(c) and c[0] < 30 and c[1] > 200 and not shatter:
                    continue
                tx = int(dx0 + (x - x0) * dw / sw)
                ty = int(dy0 + (y - y0) * dh / sh)
                if 0 <= tx < W and 0 <= ty < H:
                    col = tint_cyan(c, color) if is_cyan(c) else c
                    fp[tx, ty] = col + (255,)

    if shatter or not intact:
        stamp(src_l, LEFT_CX, CY)
        stamp(src_r, RIGHT_CX, CY)

    # Unwarped beams / vortex / bright shards across the face.
    for y in range(H):
        for x in range(W):
            c = px[x, y]
            if is_black(c):
                continue
            if is_gun(c) or is_white(c) or is_vortex(c) or (c[0] > 80 and c[1] > 80):
                fp[x, y] = c + (255,)
            elif shatter and is_cyan(c) and max(c) > 90:
                # Extra debris outside the scaled eyes.
                if not (
                    in_round_eye(x, y, LEFT_CX, CY)
                    or in_round_eye(x, y, RIGHT_CX, CY)
                ):
                    fp[x, y] = tint_cyan(c, color) + (255,)
    return face.convert("RGB")


def clear_dir(path):
    os.makedirs(path, exist_ok=True)
    for name in os.listdir(path):
        if name.endswith(".png"):
            os.remove(os.path.join(path, name))


def save_gif(frame_dir, gif_path, duration=66):
    names = sorted(n for n in os.listdir(frame_dir) if n.endswith(".png"))
    frames = [Image.open(os.path.join(frame_dir, n)).convert("RGB") for n in names]
    frames[0].save(
        gif_path,
        save_all=True,
        append_images=frames[1:],
        duration=duration,
        loop=0,
    )


def contact(frame_dir, out_path, cols=8):
    names = sorted(n for n in os.listdir(frame_dir) if n.endswith(".png"))
    pick = names[:: max(1, len(names) // 16)][:16]
    rows = (len(pick) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * W, rows * H), (8, 8, 8))
    for i, n in enumerate(pick):
        im = Image.open(os.path.join(frame_dir, n)).convert("RGB")
        sheet.paste(im, ((i % cols) * W, (i // cols) * H))
    sheet.save(out_path)


def main():
    rest = load(os.path.join(SRC, "gesture_gun_dodge1/010.png"))
    rl, rr, _, _ = eye_blobs(rest)
    rest_l, rest_r = centroid(rl), centroid(rr)

    hit_dir = os.path.join(OUT, "hit_teal")
    miss_dir = os.path.join(OUT, "miss_teal")
    prev = os.path.join(OUT, "preview")
    clear_dir(hit_dir)
    clear_dir(miss_dir)
    os.makedirs(prev, exist_ok=True)

    for i in range(90):
        emo = load(os.path.join(SRC, f"gesture_gun_dodge1/{i:03d}.png"))
        compose_dodge(emo, TEAL, rest_l, rest_r, follow=True).save(
            os.path.join(miss_dir, f"{i:03d}.png")
        )

    idx = 0
    for i in range(FLY):
        emo = load(os.path.join(SRC, f"gesture_gun_dodge1/{i:03d}.png"))
        compose_dodge(emo, TEAL, rest_l, rest_r, follow=True).save(
            os.path.join(hit_dir, f"{idx:03d}.png")
        )
        idx += 1
    for i in range(HIT_SHATTER_START, 75):
        emo = load(os.path.join(SRC, f"gesture_gun/{i:03d}.png"))
        compose_hit(emo, TEAL, force_overlay=False).save(
            os.path.join(hit_dir, f"{idx:03d}.png")
        )
        idx += 1

    save_gif(hit_dir, os.path.join(prev, "hybrid_hit_teal.gif"))
    save_gif(miss_dir, os.path.join(prev, "hybrid_miss_teal.gif"))
    contact(hit_dir, os.path.join(prev, "hit_sheet.png"))
    contact(miss_dir, os.path.join(prev, "miss_sheet.png"))
    print("hit", idx, "miss", 90, "out", OUT)


if __name__ == "__main__":
    main()
