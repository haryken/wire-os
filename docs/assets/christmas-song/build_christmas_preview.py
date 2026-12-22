#!/usr/bin/env python3
"""Christmas song preview: code eyes | drawn FX overlay | composite.

EMO Christmas frames bake eyes and ornaments together. Extracting the old
eyes never cleared the FX column (ghost plate / squint residue). This preview
tracks eye pose from the source, draws Vector eyes, and *redraws* ornaments,
strings, bokeh, wreaths and stars. The FX layer never copies EMO pixels.
"""
from __future__ import annotations

import colorsys
import io
import json
import math
import os
import random
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw

DODGE = Path(__file__).resolve().parents[1] / "dodge-gun"
sys.path.insert(0, str(DODGE))
from build_live_hybrid import (  # noqa: E402
    CY,
    EYE_H,
    H,
    LEFT_CX,
    RIGHT_CX,
    TEAL,
    W,
    draw_posed_eyes,
    rest_pose,
)

ROOT = Path(__file__).resolve().parent
SRC_AVI = Path("/mnt/c/Users/LEGION/Downloads/EMO310_A/Functions/christmas_song/Christmas_song.avi")
OUT = ROOT / "code-eyes-preview"
RED = (230, 48, 42)
FPS_MS = 66  # 15 fps
SCALE = 3

# Hanging baubles: (frame, cx, cy, radius). Positions follow the EMO clip.
GOLD_KEYS = [
    (0, 48, 4, 0),
    (74, 50, 4, 0),
    (82, 50, 10, 6),
    (90, 51, 27, 11),
    (120, 44, 26, 11),
    (180, 43, 27, 11),
    (240, 45, 26, 11),
    (300, 54, 24, 10),
    (360, 48, 27, 11),
    (420, 44, 26, 11),
    (480, 45, 27, 11),
    (540, 54, 26, 10),
    (600, 50, 27, 11),
    (618, 50, 18, 5),
    (628, 50, 8, 0),
    (635, 48, 4, 0),
]
PINK_KEYS = [
    (0, 132, 4, 0),
    (74, 131, 4, 0),
    (82, 131, 9, 4),
    (90, 131, 20, 7),
    (120, 128, 24, 7),
    (180, 126, 24, 7),
    (240, 132, 21, 7),
    (300, 137, 24, 7),
    (360, 128, 25, 7),
    (420, 124, 22, 7),
    (480, 132, 24, 7),
    (540, 134, 24, 7),
    (600, 132, 23, 7),
    (618, 132, 16, 3),
    (628, 132, 6, 0),
    (635, 132, 4, 0),
]
BLUE_KEYS = [
    (0, 120, 4, 0),
    (76, 122, 4, 0),
    (84, 122, 10, 3),
    (90, 121, 22, 5),
    (120, 108, 21, 5),
    (150, 118, 20, 5),
    (210, 120, 20, 5),
    (240, 118, 16, 5),
    (300, 120, 20, 5),
    (360, 114, 19, 6),
    (420, 118, 18, 5),
    (480, 124, 19, 5),
    (540, 120, 19, 5),
    (600, 118, 18, 5),
    (618, 120, 12, 2),
    (628, 120, 6, 0),
    (635, 120, 4, 0),
]

GOLD = (232, 206, 92)
GOLD_RIM = (255, 232, 140)
PINK = (214, 92, 118)
PINK_RIM = (240, 150, 168)
PALE_BLUE = (150, 176, 230)
PALE_BLUE_RIM = (196, 214, 250)
STRING = (210, 200, 170)


def avi_jpegs(path: Path) -> list[bytes]:
    data = path.read_bytes()
    movi = data.find(b"movi")
    if movi < 0:
        raise SystemExit("AVI has no movi list")
    pos = movi + 4
    frames: list[bytes] = []
    while pos + 8 <= len(data):
        four = data[pos : pos + 4]
        size = struct.unpack_from("<I", data, pos + 4)[0]
        if four == b"LIST":
            break
        if four == b"00dc":
            frames.append(data[pos + 8 : pos + 8 + size])
        pos += 8 + size + (size & 1)
    if not frames:
        raise SystemExit("no AVI video frames")
    return frames


def fit_184x96(jpeg: bytes) -> Image.Image:
    src = Image.open(io.BytesIO(jpeg)).convert("RGB")
    if src.size != (320, 240):
        raise SystemExit(f"unexpected frame size {src.size}")
    scale = min(W / 320.0, H / 240.0)
    nw, nh = int(round(320 * scale)), int(round(240 * scale))
    scaled = src.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (W, H), (0, 0, 0))
    canvas.paste(scaled, ((W - nw) // 2, (H - nh) // 2))
    return canvas


def lerp_keys(keys, frame):
    if frame <= keys[0][0]:
        return keys[0][1:]
    if frame >= keys[-1][0]:
        return keys[-1][1:]
    for i in range(len(keys) - 1):
        f0, *a = keys[i]
        f1, *b = keys[i + 1]
        if f0 <= frame <= f1:
            t = 0.0 if f1 == f0 else (frame - f0) / (f1 - f0)
            return tuple(a[k] + (b[k] - a[k]) * t for k in range(3))
    return keys[-1][1:]


def _median_rgb(samples):
    if not samples:
        return None
    rs = sorted(s[0] for s in samples)
    gs = sorted(s[1] for s in samples)
    bs = sorted(s[2] for s in samples)
    m = len(samples) // 2
    return (rs[m], gs[m], bs[m])


def vivid_eye(rgb):
    """Lift JPEG-muted plate color toward a bright OLED eye."""
    if rgb is None:
        return TEAL
    r, g, b = [c / 255.0 for c in rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    s = min(1.0, s * 1.18 + 0.06)
    v = min(1.0, max(v, 0.86))
    rr, gg, bb = colorsys.hsv_to_rgb(h, s, v)
    return (int(rr * 255 + 0.5), int(gg * 255 + 0.5), int(bb * 255 + 0.5))


def sample_eye_color(emo: Image.Image, left, right):
    """Median of the inner plate, skipping baubles on the top rim."""
    px = emo.load()

    def one(pose, cx0):
        if not pose.get("visible", True):
            return None
        cy = CY + pose.get("oy", 0.0)
        eh = max(8.0, EYE_H * pose.get("squash", 1.0))
        y0 = int(round(cy - eh * 0.18))
        y1 = int(round(cy + eh * 0.28))
        x0 = int(round(cx0 + pose.get("ox", 0.0) - 10))
        x1 = int(round(cx0 + pose.get("ox", 0.0) + 10))
        samples = []
        for y in range(max(0, y0), min(H, y1 + 1)):
            for x in range(max(0, x0), min(W, x1 + 1)):
                c = px[x, y]
                if max(c) >= 70 and sum(c) >= 140:
                    samples.append(c)
        return _median_rgb(samples)

    a = one(left, LEFT_CX)
    b = one(right, RIGHT_CX)
    if a and b:
        return vivid_eye(tuple((a[i] + b[i]) // 2 for i in range(3)))
    if a:
        return vivid_eye(a)
    if b:
        return vivid_eye(b)
    return None


def pose_from_source(emo: Image.Image):
    """Pose from plate body width per row — ornaments on top stay narrow."""
    px = emo.load()

    def one(cx0):
        x0 = max(0, int(cx0 - 30))
        x1 = min(W - 1, int(cx0 + 30))
        counts = []
        for y in range(H):
            n = 0
            for x in range(x0, x1 + 1):
                c = px[x, y]
                if max(c) >= 70 and sum(c) >= 140:
                    n += 1
            counts.append(n)
        peak = max(counts) if counts else 0
        if peak < 10:
            return {**rest_pose(), "visible": False}
        need = max(8, int(peak * 0.42))
        rows = [y for y, n in enumerate(counts) if n >= need]
        if not rows:
            return {**rest_pose(), "visible": False}
        y0, y1 = rows[0], rows[-1]
        xs = []
        ys = []
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                c = px[x, y]
                if max(c) >= 70 and sum(c) >= 140:
                    xs.append(x)
                    ys.append(y)
        if not xs:
            return {**rest_pose(), "visible": False}
        cx = sum(xs) / len(xs)
        cy = (y0 + y1) / 2.0
        h = y1 - y0 + 1
        squash = max(0.18, min(1.15, h / float(EYE_H)))
        return {"ox": cx - cx0, "oy": cy - CY, "squash": squash, "visible": True}

    return one(LEFT_CX), one(RIGHT_CX)


def _put(px, x, y, c):
    if 0 <= x < W and 0 <= y < H:
        px[x, y] = c


def draw_star(draw, cx, cy, r, fill, outline=None):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(pts, fill=fill, outline=outline)


def draw_snowflake(draw, cx, cy, r, color):
    for k in range(6):
        ang = k * math.pi / 3
        x2 = cx + r * math.cos(ang)
        y2 = cy + r * math.sin(ang)
        draw.line([(cx, cy), (x2, y2)], fill=color, width=1)
        bx = cx + r * 0.55 * math.cos(ang)
        by = cy + r * 0.55 * math.sin(ang)
        for s in (-1, 1):
            a2 = ang + s * 0.7
            draw.line(
                [(bx, by), (bx + r * 0.28 * math.cos(a2), by + r * 0.28 * math.sin(a2))],
                fill=color,
                width=1,
            )


def draw_bauble(draw, cx, cy, radius, fill, rim, snow):
    if radius < 1.4:
        return
    r = radius
    # string up to the top edge
    draw.line([(cx, 0), (cx, cy - r + 1)], fill=STRING, width=1)
    # cap
    cap_w = max(2, int(r * 0.28))
    draw.rectangle([cx - cap_w, cy - r - 1, cx + cap_w, cy - r + 2], fill=rim)
    box = [cx - r, cy - r, cx + r, cy + r]
    draw.ellipse(box, fill=fill, outline=rim)
    # inner ring
    ir = r * 0.72
    draw.ellipse([cx - ir, cy - ir, cx + ir, cy + ir], outline=rim)
    draw_snowflake(draw, cx, cy + 0.4, r * 0.48, snow)
    # highlight
    hr = max(1.2, r * 0.18)
    draw.ellipse(
        [cx - r * 0.42 - hr, cy - r * 0.38 - hr, cx - r * 0.42 + hr, cy - r * 0.38 + hr],
        fill=(255, 255, 245),
    )


def draw_wreath(draw, cx, cy, radius, color, n=16):
    for i in range(n):
        ang = i * 2 * math.pi / n
        x = cx + radius * math.cos(ang)
        y = cy + radius * math.sin(ang)
        draw.ellipse([x - 1.1, y - 1.1, x + 1.1, y + 1.1], fill=color)


def draw_christmas_fx(frame: int) -> Image.Image:
    """Procedural overlay only — no EMO eye pixels."""
    im = Image.new("RGB", (W, H), (0, 0, 0))
    draw = ImageDraw.Draw(im)

    gx, gy, gr = lerp_keys(GOLD_KEYS, frame)
    px_, py, pr = lerp_keys(PINK_KEYS, frame)
    bx, by, br = lerp_keys(BLUE_KEYS, frame)
    # gentle sway
    sway = math.sin(frame * 0.17) * 1.4
    draw_bauble(draw, gx + sway, gy, gr, GOLD, GOLD_RIM, (255, 248, 210))
    draw_bauble(draw, bx - sway * 0.6, by, br, PALE_BLUE, PALE_BLUE_RIM, (230, 240, 255))
    draw_bauble(draw, px_ + sway * 0.8, py, pr, PINK, PINK_RIM, (255, 220, 228))

    # dotted wreaths seen in the clip
    if 220 <= frame <= 255:
        draw_wreath(draw, 108, 22, 9 + (frame - 220) * 0.04, (230, 90, 170), 14)
    if 345 <= frame <= 380:
        draw_wreath(draw, 126, 60, 8, (70, 210, 120), 16)
    if 455 <= frame <= 500:
        draw_wreath(draw, 108, 20, 11, (230, 80, 180), 16)

    # falling bokeh / snow while ornaments are out
    if 82 <= frame <= 622:
        rng = random.Random(7)
        colors = [
            (90, 180, 255),
            (80, 220, 160),
            (240, 120, 180),
            (250, 230, 140),
            (200, 220, 255),
            (120, 255, 220),
        ]
        for i in range(42):
            x0 = rng.random() * W
            y0 = rng.random() * H
            col = colors[i % len(colors)]
            spd = 0.35 + (i % 5) * 0.08
            y = (y0 + frame * spd) % H
            x = (x0 + math.sin((frame + i) * 0.07) * 2.0) % W
            rad = 1 if i % 4 else 1.6
            draw.ellipse([x - rad, y - rad, x + rad, y + rad], fill=col)
        # tiny white sparks
        rng2 = random.Random(19)
        for i in range(18):
            x = (rng2.random() * W + frame * 0.15) % W
            y = (rng2.random() * H * 0.7 + frame * 0.22) % (H * 0.75)
            if (frame + i * 3) % 7 < 5:
                _put(im.load(), int(x), int(y), (240, 240, 230))

    # bottom stars near the end
    if 520 <= frame <= 610:
        fade = 1.0
        if frame < 530:
            fade = (frame - 520) / 10.0
        if frame > 600:
            fade = (610 - frame) / 10.0
        stars = [
            (28, 74, 5.2, (90, 230, 110)),
            (62, 80, 3.4, (90, 180, 255)),
            (92, 78, 3.0, (120, 200, 255)),
            (128, 76, 4.0, (100, 210, 255)),
            (156, 82, 3.2, (230, 90, 170)),
        ]
        for sx, sy, sr, col in stars:
            bob = math.sin(frame * 0.2 + sx) * 1.2
            c = tuple(max(0, min(255, int(v * fade))) for v in col)
            draw_star(draw, sx, sy + bob, sr * max(0.35, fade), c)

    # big centre star at the close
    if 575 <= frame <= 618:
        t = (frame - 575) / 12.0
        if frame > 608:
            t = (618 - frame) / 10.0
        r = 9.5 * max(0.25, min(1.0, t))
        draw_star(draw, W / 2, 22, r, (70, 170, 255), outline=(180, 230, 255))
        draw_star(draw, W / 2, 22, r * 0.45, (200, 240, 255))

    return im


def composite(eyes: Image.Image, fx: Image.Image) -> Image.Image:
    out = eyes.convert("RGB")
    ep = out.load()
    fp = fx.load()
    for y in range(H):
        for x in range(W):
            c = fp[x, y]
            if c[0] or c[1] or c[2]:
                ep[x, y] = c
    return out


def triple(eyes, fx, comp):
    gap = 4
    canvas = Image.new("RGB", (W * 3 + gap * 2, H), (16, 16, 16))
    canvas.paste(eyes.convert("RGB"), (0, 0))
    canvas.paste(fx.convert("RGB"), (W + gap, 0))
    canvas.paste(comp.convert("RGB"), (2 * (W + gap), 0))
    d = ImageDraw.Draw(canvas)
    d.text((4, 2), "eyes", fill=(180, 180, 180))
    d.text((W + gap + 4, 2), "FX", fill=(180, 180, 180))
    d.text((2 * (W + gap) + 4, 2), "comp", fill=(180, 180, 180))
    return canvas


def save_gif(frame_paths, gif_path, duration=FPS_MS, scale=SCALE):
    frames = []
    for p in frame_paths:
        im = Image.open(p).convert("RGB")
        if scale != 1:
            im = im.resize((im.size[0] * scale, im.size[1] * scale), Image.Resampling.NEAREST)
        frames.append(im)
    if not frames:
        return
    frames[0].save(
        gif_path,
        save_all=True,
        append_images=frames[1:],
        duration=duration,
        loop=0,
        optimize=False,
    )


def main():
    print("reading", SRC_AVI)
    jpegs = avi_jpegs(SRC_AVI)
    print(f"frames={len(jpegs)} duration≈{len(jpegs)/15:.2f}s  FX=redrawn overlay")

    eyes_dir = OUT / "eyes"
    fx_dir = OUT / "fx"
    comp_color_dir = OUT / "composite_color"
    comp_teal_dir = OUT / "composite_teal"
    comp_red_dir = OUT / "composite_red"
    triple_color_dir = OUT / "triple_color"
    triple_teal_dir = OUT / "triple_teal"
    triple_red_dir = OUT / "triple_red"
    for d in (
        eyes_dir,
        fx_dir,
        comp_color_dir,
        comp_teal_dir,
        comp_red_dir,
        triple_color_dir,
        triple_teal_dir,
        triple_red_dir,
    ):
        d.mkdir(parents=True, exist_ok=True)
        for name in os.listdir(d):
            if name.endswith(".png"):
                (d / name).unlink()

    poses = []
    prev_l, prev_r = rest_pose(), rest_pose()
    prev_color = TEAL
    for i, jpeg in enumerate(jpegs):
        emo = fit_184x96(jpeg)
        left, right = pose_from_source(emo)
        if not left.get("visible", True):
            left = {**prev_l}
        if not right.get("visible", True):
            right = {**prev_r}
        prev_l, prev_r = left, right
        color = sample_eye_color(emo, left, right) or prev_color
        prev_color = color
        poses.append({"left": left, "right": right, "color": list(color)})

        fx = draw_christmas_fx(i)
        eyes_color = draw_posed_eyes(color, left, right)
        eyes_teal = draw_posed_eyes(TEAL, left, right)
        eyes_red = draw_posed_eyes(RED, left, right)
        comp_color = composite(eyes_color, fx)
        comp_teal = composite(eyes_teal, fx)
        comp_red = composite(eyes_red, fx)

        name = f"{i:04d}.png"
        eyes_color.convert("RGB").save(eyes_dir / name)
        fx.save(fx_dir / name)
        comp_color.save(comp_color_dir / name)
        comp_teal.save(comp_teal_dir / name)
        comp_red.save(comp_red_dir / name)
        triple(eyes_color, fx, comp_color).save(triple_color_dir / name)
        triple(eyes_teal, fx, comp_teal).save(triple_teal_dir / name)
        triple(eyes_red, fx, comp_red).save(triple_red_dir / name)
        if i % 60 == 0:
            print(f"  frame {i}/{len(jpegs)} eye={color}")

    preview = OUT / "preview"
    preview.mkdir(parents=True, exist_ok=True)
    all_triple_color = sorted(triple_color_dir.glob("*.png"))
    all_triple_teal = sorted(triple_teal_dir.glob("*.png"))
    all_triple_red = sorted(triple_red_dir.glob("*.png"))
    save_gif(all_triple_color, preview / "christmas_eyes_fx_composite_color.gif")
    save_gif(all_triple_teal, preview / "christmas_eyes_fx_composite_teal.gif")
    save_gif(all_triple_red, preview / "christmas_eyes_fx_composite_red.gif")
    save_gif(all_triple_color[::3], preview / "christmas_triple_color_stride.gif", duration=FPS_MS * 3)
    save_gif(all_triple_teal[::3], preview / "christmas_triple_teal_stride.gif", duration=FPS_MS * 3)
    save_gif(all_triple_red[::3], preview / "christmas_triple_red_stride.gif", duration=FPS_MS * 3)

    with open(OUT / "pose.json", "w", encoding="utf-8") as f:
        json.dump(poses, f)
    for idx in (0, 60, 90, 150, 240, 330, 390, 480, 540, 570, 600, len(jpegs) - 1):
        if 0 <= idx < len(jpegs):
            Image.open(triple_color_dir / f"{idx:04d}.png").resize(
                (W * 3 * 2 + 16, H * 2), Image.Resampling.NEAREST
            ).save(preview / f"still_color_{idx:04d}.png")

    print("wrote", preview)
    print("GIFs:", list(preview.glob("*.gif")))


if __name__ == "__main__":
    main()
