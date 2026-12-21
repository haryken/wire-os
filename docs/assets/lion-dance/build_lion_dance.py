#!/usr/bin/env python3
"""Build the 30s lion-dance face sprites, body animation, preview GIF, and PCM."""

from __future__ import annotations

import io
import json
import struct
import tarfile
from pathlib import Path

from PIL import Image
import miniaudio

ROOT = Path("/home/linh/Projects/wire-os")
SRC = Path("/mnt/c/Users/LEGION/Downloads/EMO310_A/Functions/chinese_new_year")
SPRITE_DIR = ROOT / "anki/victor/EXTERNALS/animation-assets/sprites/spriteSequences/face_lion_dance"
ANIM_EXTERNALS = ROOT / "anki/victor/EXTERNALS/animation-assets/animations/anim_voice_lion_dance_01.json"
ANIM_ENGINE = ROOT / "anki/victor/resources/config/engine/animations/anim_voice_lion_dance_01.json"
PCM_PATH = ROOT / "anki/vic-cloudless/wireos-sfx/lion_dance/lion_dance.pcm"
PREVIEW_DIR = ROOT / "docs/assets/lion-dance"
DANCE_TARS = [
    ROOT / "anki/victor/EXTERNALS/animation-assets/animations/anim_dancebeat_01.tar",
    ROOT / "anki/victor/EXTERNALS/animation-assets/animations/anim_dancebeat_02.tar",
]

KEEP = {
    "LiftHeightKeyFrame",
    "HeadAngleKeyFrame",
    "BodyMotionKeyFrame",
    "BackpackLightsKeyFrame",
}

# 60 beats at 120 BPM. In-place DanceBeat only: head, lift, and turn-in-place.
# Straight scoot/pivot drove the robot into a cliff on 2026-12-20, which
# interrupted the lion face and played the pickup reaction over the music.
BEATS = (
    ["anim_dancebeat_headnod_down_01"] * 6
    + ["anim_dancebeat_headnod_01", "anim_dancebeat_headlift_01"] * 9
    + ["anim_dancebeat_headliftbody_left_small_01", "anim_dancebeat_headliftbody_right_small_01"] * 6
    + ["anim_dancebeat_headliftbody_left_med_01", "anim_dancebeat_headliftbody_right_med_01"] * 6
    + ["anim_dancebeat_headliftbody_left_large_01", "anim_dancebeat_headliftbody_right_large_01"] * 4
    + ["anim_dancebeat_headnod_01", "anim_dancebeat_headlift_01"] * 2
)


def avi_frames(path: Path) -> list[bytes]:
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
    if len(frames) != 450:
        raise SystemExit(f"expected 450 AVI frames, got {len(frames)}")
    return frames


# Approved 2026-12-21 fit for Chinese_New_Year.avi on the 184x96 OLED.
# Uniform scale, same transform on every frame, including the opening and
# closing eye frames. The lion body stays fully inside the screen, with the
# closest brow and cheek pixels 1 px from the top and bottom edges.
# Width 170 made that subject 95 px tall, which cannot keep a 1 px margin
# inside 96 px. Width 169 is the largest scale that fits.
FACE_W = 169
FACE_H = 127
PASTE_X = 7
PASTE_Y = -15


def fit_face(jpeg: bytes) -> Image.Image:
    src = Image.open(io.BytesIO(jpeg)).convert("RGB")
    if src.size != (320, 240):
        raise SystemExit(f"unexpected frame size {src.size}")
    scaled = src.resize((FACE_W, FACE_H), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (184, 96), (0, 0, 0))
    # Negative Y crops the empty top of the scaled frame so the brows sit
    # 1 px below the screen edge. Pillow clips the part that falls outside.
    canvas.paste(scaled, (PASTE_X, PASTE_Y))
    # RGB PNG, not palette. The face loader keeps color only when the sprite is
    # drawn as RGBA; a palette frame that gets hue-tinted loses the lion colors.
    return canvas


def load_dance_clips() -> dict[str, list[dict]]:
    clips: dict[str, list[dict]] = {}
    for tar_path in DANCE_TARS:
        with tarfile.open(tar_path) as tar:
            for member in tar.getmembers():
                if not member.name.endswith(".json"):
                    continue
                doc = json.loads(tar.extractfile(member).read())
                key = next(iter(doc))
                clips[key] = doc[key]
    missing = [name for name in BEATS if name not in clips]
    if missing:
        raise SystemExit(f"missing dance clips: {missing}")
    if len(BEATS) != 60:
        raise SystemExit(f"expected 60 beats, got {len(BEATS)}")
    return clips


def build_anim(clips: dict[str, list[dict]]) -> dict:
    frames: list[dict] = [
        {
            "Name": "FaceAnimationKeyFrame",
            "triggerTime_ms": 0,
            "animName": "face_lion_dance",
        }
    ]
    for beat, name in enumerate(BEATS):
        offset = beat * 500
        for key in clips[name]:
            if key.get("Name") not in KEEP:
                continue
            item = dict(key)
            item["triggerTime_ms"] = int(item.get("triggerTime_ms", 0)) + offset
            frames.append(item)
    frames.sort(key=lambda item: (item.get("triggerTime_ms", 0), item.get("Name", "")))
    return {"anim_voice_lion_dance_01": frames}


def write_sprites(frames: list[bytes]) -> list[Image.Image]:
    SPRITE_DIR.mkdir(parents=True, exist_ok=True)
    images: list[Image.Image] = []
    names: list[str] = []
    for index, jpeg in enumerate(frames):
        image = fit_face(jpeg)
        name = f"face_lion_dance_{index:04d}.png"
        image.save(SPRITE_DIR / name, optimize=True)
        images.append(image)
        names.append(name)
    # 15 fps source held for 2 engine ticks (33 ms). Pad the last frame so the
    # FaceAnimation clear keyframe lands at 30030 ms instead of 29700 ms.
    file_list: list[str] = []
    for name in names:
        file_list.extend([name, name])
    file_list.extend([names[-1]] * 10)
    if len(file_list) != 910:
        raise SystemExit(f"expected 910 sprite ticks, got {len(file_list)}")
    spec = {
        "loop": "hold",
        "sequence": [{"segmentType": "straightThrough", "fileList": file_list}],
    }
    (SPRITE_DIR / "definition.json").write_text(json.dumps(spec, indent=2) + "\n")
    tar_path = SPRITE_DIR.with_suffix(".tar")
    with tarfile.open(tar_path, "w") as tar:
        for path in sorted(SPRITE_DIR.iterdir()):
            tar.add(path, arcname=f"face_lion_dance/{path.name}")
    return images


def write_preview(images: list[Image.Image]) -> None:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    gif = PREVIEW_DIR / "lion_face_184x96.gif"
    images[0].save(
        gif,
        save_all=True,
        append_images=images[1:],
        duration=67,
        loop=0,
        optimize=False,
    )
    for index in (0, 15, 90, 150, 210, 270, 360, 449):
        images[index].convert("RGB").save(PREVIEW_DIR / f"preview_{index:04d}.png")


def write_pcm() -> None:
    decoded = miniaudio.decode_file(
        str(SRC / "Chinese_New_Year.mp3"),
        output_format=miniaudio.SampleFormat.SIGNED16,
        nchannels=1,
        sample_rate=16000,
    )
    samples = decoded.samples
    raw = samples.tobytes() if hasattr(samples, "tobytes") else bytes(samples)
    if decoded.nchannels != 1 or decoded.sample_rate != 16000 or decoded.sample_width != 2:
        raise SystemExit("PCM decode format mismatch")
    seconds = (len(raw) / 2) / 16000
    if not 29.5 <= seconds <= 30.6:
        raise SystemExit(f"unexpected PCM duration {seconds:.3f}s")
    PCM_PATH.parent.mkdir(parents=True, exist_ok=True)
    PCM_PATH.write_bytes(raw)
    print(f"pcm {PCM_PATH} bytes={len(raw)} seconds={seconds:.3f}")


def main() -> None:
    frames = avi_frames(SRC / "Chinese_New_Year.avi")
    images = write_sprites(frames)
    write_preview(images)
    clips = load_dance_clips()
    anim = build_anim(clips)
    text = json.dumps(anim, indent=2) + "\n"
    ANIM_EXTERNALS.write_text(text)
    ANIM_ENGINE.write_text(text)
    write_pcm()
    body = anim["anim_voice_lion_dance_01"]
    kinds = sorted({frame["Name"] for frame in body})
    end = max(frame.get("triggerTime_ms", 0) + frame.get("durationTime_ms", 0) for frame in body)
    print(f"sprites {len(images)} anim_frames {len(body)} body_end_ms {end} kinds {kinds}")


if __name__ == "__main__":
    main()
