#!/usr/bin/env python3
"""Host test: robot live-FX pack -> overlay GIF.

This does not run ProceduralFace on the robot. It replays the same contract
vic-cloud and vic-anim use:

- load live_fx PNG + pose JSON
- write the 8-number pose line
- parse that line the way vic-anim does
- draw Vector eyes from the parsed pose
- convert FX to RGB565
- treat RGB565 0 as transparent and paint every other FX pixel on top

Then it writes 3-column GIFs so a person can see eyes | FX | composite.

Run:
    python3 docs/assets/dodge-gun/test_live_fx_overlay_gif.py
"""
from __future__ import annotations

import json
import os
import sys
import unittest

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)

from build_live_hybrid import (  # noqa: E402
    CY,
    LEFT_CX,
    RIGHT_CX,
    TEAL,
    draw_posed_eyes,
)

PACK = os.path.join(REPO, "anki", "vic-cloudless", "wireos-sfx", "hands_up", "live_fx")
APPROVED = {
    "miss": os.path.join(HERE, "code-eyes-preview", "miss_fx"),
    "hit": os.path.join(HERE, "code-eyes-preview", "hit_fx"),
}
OUT = os.path.join(HERE, "live-fx-overlay-test")
RED = (230, 48, 42)
W, H = 184, 96
FPS_MS = 66
EXPECT = {"miss": 90, "hit": 130}
HIT_SHATTER = 60


def rgb565(r, g, b):
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)


def rgb565_to_rgb(value):
    return ((value >> 8) & 0xF8, (value >> 3) & 0xFC, (value << 3) & 0xF8)


def pose_line(eyes):
    def vis(side):
        return 1 if side.get("visible", True) else 0

    left, right = eyes["left"], eyes["right"]
    return (
        f"{left['ox']:.3f} {left['oy']:.3f} {left['squash']:.3f} {vis(left)} "
        f"{right['ox']:.3f} {right['oy']:.3f} {right['squash']:.3f} {vis(right)}\n"
    )


def parse_pose_line(line):
    parts = line.split()
    if len(parts) != 8:
        raise ValueError(f"pose line needs 8 fields, got {line!r}")
    nums = [float(parts[i]) for i in (0, 1, 2, 4, 5, 6)]
    left_vis = int(parts[3])
    right_vis = int(parts[7])

    def side(ox, oy, squash, vis):
        if squash < 0.15:
            squash = 0.15
        return {
            "ox": ox,
            "oy": oy,
            "squash": squash,
            "visible": vis != 0,
        }

    return {
        "left": side(nums[0], nums[1], nums[2], left_vis),
        "right": side(nums[3], nums[4], nums[5], right_vis),
    }


def load_clip(kind):
    frame_dir = os.path.join(PACK, kind)
    names = sorted(n for n in os.listdir(frame_dir) if n.endswith(".png"))
    with open(os.path.join(PACK, f"{kind}_pose.json"), encoding="utf-8") as fh:
        pose = json.load(fh)
    frames = []
    for name in names:
        im = Image.open(os.path.join(frame_dir, name)).convert("RGB")
        frames.append(im)
    return names, frames, pose["frames"]


def fx_rgb565_image(im):
    out = Image.new("RGB", (W, H))
    src = im.load()
    dst = out.load()
    nonzero = 0
    for y in range(H):
        for x in range(W):
            value = rgb565(*src[x, y])
            if value:
                nonzero += 1
                dst[x, y] = rgb565_to_rgb(value)
            else:
                dst[x, y] = (0, 0, 0)
    return out, nonzero


def composite(eyes, fx565):
    out = eyes.convert("RGB").copy()
    ep = out.load()
    fp = fx565.load()
    for y in range(H):
        for x in range(W):
            if fp[x, y] != (0, 0, 0):
                ep[x, y] = fp[x, y]
    return out


def upscale(im, scale):
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)


def save_gif(frames, path):
    frames[0].save(
        path,
        save_all=True,
        append_images=frames[1:],
        duration=FPS_MS,
        loop=0,
    )


def side_by_side(eyes, fx, comp, scale=2):
    gap = 4
    e, f, c = upscale(eyes, scale), upscale(fx, scale), upscale(comp, scale)
    sheet = Image.new("RGB", (e.width * 3 + gap * 2, e.height), (12, 12, 12))
    sheet.paste(e, (0, 0))
    sheet.paste(f, (e.width + gap, 0))
    sheet.paste(c, (e.width * 2 + gap * 2, 0))
    return sheet


def eye_sample(im, cx, cy):
    return im.getpixel((int(round(cx)), int(round(cy))))


class LiveFxOverlayGifTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.makedirs(os.path.join(OUT, "preview"), exist_ok=True)
        cls.rendered = {}
        for kind in ("miss", "hit"):
            cls.rendered[kind] = render_kind(kind)

    def test_pack_matches_approved_fx_and_pose_count(self):
        for kind, expect in EXPECT.items():
            names, frames, poses = load_clip(kind)
            self.assertEqual(len(names), expect, kind)
            self.assertEqual(len(poses), expect, kind)
            self.assertEqual(names[0], "000.png")
            approved = APPROVED[kind]
            for name, frame in zip(names, frames):
                self.assertEqual(frame.size, (W, H), name)
                other = Image.open(os.path.join(approved, name)).convert("RGB")
                self.assertEqual(frame.tobytes(), other.tobytes(), f"{kind}/{name}")

    def test_pose_line_roundtrip_matches_robot_parser(self):
        _, _, poses = load_clip("hit")
        parsed = parse_pose_line(pose_line(poses[HIT_SHATTER]["eyes"]))
        self.assertFalse(parsed["right"]["visible"])
        self.assertTrue(parsed["left"]["visible"])
        self.assertLess(parsed["left"]["squash"], 0.85)

    def test_overlay_keeps_eye_color_and_hides_smashed_eye(self):
        miss = self.rendered["miss"]
        hit = self.rendered["hit"]

        # Miss dodge: eyes move, composite keeps the chosen eye color where FX is clear.
        eyes = miss["eyes_red"][30]
        comp = miss["comp_red"][30]
        fx = miss["fx"][30]
        moved = parse_pose_line(pose_line(load_clip("miss")[2][30]["eyes"]))
        self.assertNotEqual((moved["right"]["ox"], moved["right"]["oy"]), (0.0, 0.0))
        self.assert_eye_color_survives(eyes, fx, comp, RED)

        # Hit fly keeps both eyes. Shatter hides the right eye.
        fly = parse_pose_line(pose_line(load_clip("hit")[2][0]["eyes"]))
        self.assertTrue(fly["left"]["visible"] and fly["right"]["visible"])
        smash = hit["eyes_teal"][HIT_SHATTER]
        self.assertEqual(eye_sample(smash, RIGHT_CX, CY), (0, 0, 0))
        left = eye_sample(smash, LEFT_CX + 6, CY + 18)
        self.assertGreater(left[1] + left[2], left[0] + 40)

        red = hit["comp_red"][HIT_SHATTER]
        self.assert_eye_color_survives(hit["eyes_red"][HIT_SHATTER], hit["fx"][HIT_SHATTER], red, RED)

    def test_gifs_written_for_review(self):
        for kind, expect in EXPECT.items():
            gif = os.path.join(OUT, "preview", f"{kind}_eyes_fx_composite.gif")
            red = os.path.join(OUT, "preview", f"{kind}_composite_red.gif")
            self.assertTrue(os.path.isfile(gif), gif)
            self.assertTrue(os.path.isfile(red), red)
            # Pillow may drop a GIF frame that is identical to the previous one.
            # The pack itself still has `expect` source frames.
            self.assertEqual(len(self.rendered[kind]["comp_teal"]), expect)
            with Image.open(gif) as im:
                self.assertEqual(im.size, (1112, 192))
                self.assertGreaterEqual(getattr(im, "n_frames", 1), expect - 5)
            with Image.open(red) as im:
                self.assertEqual(im.size, (W * 3, H * 3))
                self.assertGreaterEqual(getattr(im, "n_frames", 1), expect - 5)

    def assert_eye_color_survives(self, eyes, fx, comp, color):
        checked = 0
        ep, fp, cp = eyes.load(), fx.load(), comp.load()
        for y in range(H):
            for x in range(W):
                if fp[x, y] != (0, 0, 0):
                    self.assertEqual(cp[x, y], fp[x, y])
                    continue
                if ep[x, y] == (0, 0, 0):
                    continue
                # Eye body, not a dim edge pixel.
                if ep[x, y][0] + ep[x, y][1] + ep[x, y][2] < 80:
                    continue
                self.assertEqual(cp[x, y], ep[x, y])
                if color == RED:
                    r, g, b = cp[x, y]
                    self.assertGreater(r, g + 40)
                    self.assertGreater(r, b + 40)
                checked += 1
        self.assertGreater(checked, 200)


def render_kind(kind):
    names, frames, poses = load_clip(kind)
    eyes_teal, eyes_red, fx_frames = [], [], []
    comp_teal, comp_red, sheets = [], [], []
    frame_dir = os.path.join(OUT, kind)
    os.makedirs(frame_dir, exist_ok=True)

    for i, (name, fx_im, pose) in enumerate(zip(names, frames, poses)):
        parsed = parse_pose_line(pose_line(pose["eyes"]))
        eyes_t = draw_posed_eyes(TEAL, parsed["left"], parsed["right"]).convert("RGB")
        eyes_r = draw_posed_eyes(RED, parsed["left"], parsed["right"]).convert("RGB")
        fx565, _ = fx_rgb565_image(fx_im)
        comp_t = composite(eyes_t, fx565)
        comp_r = composite(eyes_r, fx565)
        eyes_teal.append(eyes_t)
        eyes_red.append(eyes_r)
        fx_frames.append(fx565)
        comp_teal.append(comp_t)
        comp_red.append(comp_r)
        sheets.append(side_by_side(eyes_t, fx565, comp_t))
        if i in (0, 30, 32, 60, len(names) - 1):
            sheets[-1].save(os.path.join(frame_dir, f"{kind}_{i:03d}_sheet.png"))
            comp_r.save(os.path.join(frame_dir, f"{kind}_{i:03d}_red.png"))

    preview = os.path.join(OUT, "preview")
    save_gif(sheets, os.path.join(preview, f"{kind}_eyes_fx_composite.gif"))
    save_gif([upscale(im, 3) for im in comp_red], os.path.join(preview, f"{kind}_composite_red.gif"))
    save_gif([upscale(im, 3) for im in comp_teal], os.path.join(preview, f"{kind}_composite_teal.gif"))
    return {
        "eyes_teal": eyes_teal,
        "eyes_red": eyes_red,
        "fx": fx_frames,
        "comp_teal": comp_teal,
        "comp_red": comp_red,
    }


def main():
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(LiveFxOverlayGifTest)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    print()
    print("GIF để xem:")
    for kind in ("miss", "hit"):
        print(" ", os.path.join(OUT, "preview", f"{kind}_eyes_fx_composite.gif"))
        print(" ", os.path.join(OUT, "preview", f"{kind}_composite_red.gif"))
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
