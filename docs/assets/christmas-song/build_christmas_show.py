#!/usr/bin/env python3
"""Export the approved Christmas hybrid pack, PCM, and ~42s body animation."""

from __future__ import annotations

import json
import shutil
import tarfile
from pathlib import Path

import miniaudio
from PIL import Image

ROOT = Path("/home/linh/Projects/wire-os")
SRC = Path("/mnt/c/Users/LEGION/Downloads/EMO310_A/Functions/christmas_song")
PREVIEW = ROOT / "docs/assets/christmas-song/code-eyes-preview"
PACK = ROOT / "anki/vic-cloudless/wireos-sfx/christmas"
PCM_PATH = PACK / "christmas.pcm"
POSE_PATH = PACK / "pose.json"
FX_DST = PACK / "live_fx"
ANIM_NAME = "anim_voice_merry_christmas_01"
ANIM_PATHS = [
    ROOT / "anki/victor/EXTERNALS/animation-assets/animations" / f"{ANIM_NAME}.json",
    ROOT / "anki/victor/resources/config/engine/animations" / f"{ANIM_NAME}.json",
    ROOT / "anki/victor/resources/externals/animation-assets/animations" / f"{ANIM_NAME}.json",
]
GROUP_PATHS = [
    ROOT / "anki/victor/EXTERNALS/animation-assets/animationGroups/VoiceActions/ag_voice_merry_christmas.json",
    ROOT / "anki/victor/resources/externals/animation-assets/animationGroups/VoiceActions/ag_voice_merry_christmas.json",
]
MANIFESTS = [
    ROOT / "anki/victor/EXTERNALS/animation-assets/anim_manifest.json",
    ROOT / "anki/victor/resources/externals/animation-assets/anim_manifest.json",
]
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

# 85 beats at 120 BPM = 42.5s, covering the 636-frame / ~42.4s clip.
# In-place DanceBeat only — same lesson as lion dance (no straight scoot).
BEATS = (
    ["anim_dancebeat_headnod_down_01"] * 6
    + ["anim_dancebeat_headnod_01", "anim_dancebeat_headlift_01"] * 10
    + ["anim_dancebeat_headliftbody_left_small_01", "anim_dancebeat_headliftbody_right_small_01"] * 8
    + ["anim_dancebeat_headliftbody_left_med_01", "anim_dancebeat_headliftbody_right_med_01"] * 8
    + ["anim_dancebeat_headliftbody_left_large_01", "anim_dancebeat_headliftbody_right_large_01"] * 6
    + ["anim_dancebeat_headnod_01", "anim_dancebeat_headlift_01"] * 6
    + ["anim_dancebeat_headnod_down_01"] * 3
)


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
    if len(BEATS) != 85:
        raise SystemExit(f"expected 85 beats, got {len(BEATS)}")
    return clips


def build_anim(clips: dict[str, list[dict]], hold_ms: int) -> dict:
    frames: list[dict] = []
    for beat, name in enumerate(BEATS):
        offset = beat * 500
        for key in clips[name]:
            if key.get("Name") not in KEEP:
                continue
            item = dict(key)
            item["triggerTime_ms"] = int(item.get("triggerTime_ms", 0)) + offset
            frames.append(item)
    end = 0
    for item in frames:
        end = max(end, int(item.get("triggerTime_ms", 0)) + int(item.get("durationTime_ms", 0)))
    if end < hold_ms:
        frames.append(
            {
                "Name": "HeadAngleKeyFrame",
                "triggerTime_ms": end,
                "durationTime_ms": hold_ms - end,
                "angle_deg": 0,
                "angleVariability_deg": 0,
            }
        )
    frames.sort(key=lambda item: (item.get("triggerTime_ms", 0), item.get("Name", "")))
    return {ANIM_NAME: frames}


def write_pack() -> int:
    src_fx = PREVIEW / "fx"
    pose_src = PREVIEW / "pose.json"
    if not src_fx.is_dir() or not pose_src.is_file():
        raise SystemExit("approved preview pack missing")
    FX_DST.mkdir(parents=True, exist_ok=True)
    names = sorted(p.name for p in src_fx.glob("*.png"))
    if len(names) != 636:
        raise SystemExit(f"expected 636 FX frames, got {len(names)}")
    for name in names:
        im = Image.open(src_fx / name)
        if im.size != (184, 96):
            raise SystemExit(f"{name} size {im.size}, expected 184x96")
        shutil.copy2(src_fx / name, FX_DST / name)
    poses = json.loads(pose_src.read_text(encoding="utf-8"))
    if len(poses) != 636:
        raise SystemExit(f"expected 636 poses, got {len(poses)}")
    compact = []
    for fr in poses:
        color = fr.get("color") or [0, 251, 254]
        compact.append(
            {
                "left": {
                    "ox": round(float(fr["left"]["ox"]), 3),
                    "oy": round(float(fr["left"]["oy"]), 3),
                    "squash": round(float(fr["left"]["squash"]), 3),
                    "visible": bool(fr["left"].get("visible", True)),
                },
                "right": {
                    "ox": round(float(fr["right"]["ox"]), 3),
                    "oy": round(float(fr["right"]["oy"]), 3),
                    "squash": round(float(fr["right"]["squash"]), 3),
                    "visible": bool(fr["right"].get("visible", True)),
                },
                "color": [int(color[0]), int(color[1]), int(color[2])],
            }
        )
    POSE_PATH.write_text(json.dumps(compact, separators=(",", ":")) + "\n", encoding="utf-8")
    return len(names)


def write_pcm() -> float:
    decoded = miniaudio.decode_file(
        str(SRC / "Christmas_song_000.mp3"),
        output_format=miniaudio.SampleFormat.SIGNED16,
        nchannels=1,
        sample_rate=16000,
    )
    samples = decoded.samples
    raw = samples.tobytes() if hasattr(samples, "tobytes") else bytes(samples)
    if decoded.nchannels != 1 or decoded.sample_rate != 16000 or decoded.sample_width != 2:
        raise SystemExit("PCM decode format mismatch")
    seconds = (len(raw) / 2) / 16000
    if not 41.5 <= seconds <= 43.5:
        raise SystemExit(f"unexpected PCM duration {seconds:.3f}s")
    PACK.mkdir(parents=True, exist_ok=True)
    PCM_PATH.write_bytes(raw)
    print(f"pcm {PCM_PATH} bytes={len(raw)} seconds={seconds:.3f}")
    return seconds


def upsert_manifest(path: Path, length_ms: int) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    for item in data:
        if item.get("name") == ANIM_NAME:
            item["length_ms"] = length_ms
            break
    else:
        data.append({"name": ANIM_NAME, "length_ms": length_ms})
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    n = write_pack()
    seconds = write_pcm()
    hold_ms = max(42400, int(round(seconds * 1000)))
    clips = load_dance_clips()
    anim = build_anim(clips, hold_ms)
    text = json.dumps(anim, indent=2) + "\n"
    for path in ANIM_PATHS:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    group = {
        "Animations": [
            {
                "Name": ANIM_NAME,
                "Weight": 1.0,
                "CooldownTime_Sec": 0.0,
                "Mood": "Default",
            }
        ]
    }
    group_text = json.dumps(group, indent=2) + "\n"
    for path in GROUP_PATHS:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(group_text, encoding="utf-8")
    body = anim[ANIM_NAME]
    length_ms = max(
        hold_ms,
        max(int(f.get("triggerTime_ms", 0)) + int(f.get("durationTime_ms", 0)) for f in body),
    )
    for path in MANIFESTS:
        upsert_manifest(path, length_ms)
    kinds = sorted({frame["Name"] for frame in body})
    print(f"fx {n} anim_frames {len(body)} length_ms {length_ms} kinds {kinds}")


if __name__ == "__main__":
    main()
