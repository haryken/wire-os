#!/usr/bin/env python3
"""Write the per-frame Christmas animation table from the approved preview pack."""

from __future__ import annotations

import colorsys
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
PREVIEW = ROOT / "code-eyes-preview"
OUT = ROOT / "frame-table.md"


def color_name(rgb):
    r, g, b = [c / 255.0 for c in rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    if s < 0.18:
        return "nhạt"
    deg = h * 360.0
    if deg < 18 or deg >= 345:
        return "đỏ/hồng"
    if deg < 45:
        return "cam"
    if deg < 70:
        return "vàng"
    if deg < 160:
        return "xanh lá"
    if deg < 200:
        return "cyan/teal"
    if deg < 255:
        return "xanh dương"
    if deg < 310:
        return "tím"
    return "hồng"


def fx_note(frame: int, fx_px: int) -> str:
    bits = []
    if fx_px == 0:
        bits.append("FX trống")
        return "; ".join(bits)
    if 75 <= frame <= 90:
        bits.append("quả châu hạ xuống")
    elif 91 <= frame <= 617:
        bits.append("3 quả châu treo + bokeh")
    elif 618 <= frame <= 634:
        bits.append("quả châu kéo lên / FX tắt dần")
    if 220 <= frame <= 255:
        bits.append("vòng hạt hồng")
    if 345 <= frame <= 380:
        bits.append("vòng hạt xanh")
    if 455 <= frame <= 500:
        bits.append("vòng hạt hồng")
    if 520 <= frame <= 610:
        bits.append("sao đáy")
    if 575 <= frame <= 618:
        bits.append("sao xanh giữa")
    if frame <= 74 or frame >= 635:
        if "FX trống" not in bits:
            bits.append("gần như chỉ mắt")
    return "; ".join(bits) if bits else f"FX {fx_px}px"


def eye_note(left, right) -> str:
    sq = (float(left["squash"]) + float(right["squash"])) / 2.0
    if sq <= 0.35:
        pose = "nheo mạnh"
    elif sq <= 0.62:
        pose = "nheo"
    elif sq >= 0.95:
        pose = "mở"
    else:
        pose = "mở vừa"
    ox = (float(left["ox"]) + float(right["ox"])) / 2.0
    if ox > 4:
        pose += ", lệch phải"
    elif ox < -4:
        pose += ", lệch trái"
    return pose


def main() -> None:
    poses = json.loads((PREVIEW / "pose.json").read_text(encoding="utf-8"))
    lines = [
        "# Christmas — bảng từng khung hình (636 frame @ 15 fps)",
        "",
        "Mỗi hàng là một frame nguồn. Thời điểm `t = frame / 15`.",
        "Cột mắt lấy pose + màu từ `code-eyes-preview/pose.json`.",
        "Cột FX đếm pixel khác đen trên `code-eyes-preview/fx/NNNN.png`.",
        "Trên robot, cùng pose/màu/FX này được phát lại: ProceduralFace live + overlay.",
        "",
        "| Frame | t (s) | Mắt | Squash L/R | ox L/R | Màu RGB | FX px | Việc trên frame này |",
        "|------:|------:|-----|-----------:|-------:|---------|------:|---------------------|",
    ]
    for i, fr in enumerate(poses):
        fx = Image.open(PREVIEW / "fx" / f"{i:04d}.png").convert("RGB")
        px = fx.load()
        fx_px = 0
        for y in range(fx.size[1]):
            for x in range(fx.size[0]):
                if px[x, y] != (0, 0, 0):
                    fx_px += 1
        color = fr.get("color") or [0, 251, 254]
        left, right = fr["left"], fr["right"]
        note = f"{eye_note(left, right)}; {color_name(color)}; {fx_note(i, fx_px)}"
        lines.append(
            "| {i} | {t:.2f} | {eye} | {sql:.2f}/{sqr:.2f} | {oxl:.1f}/{oxr:.1f} | "
            "{r},{g},{b} | {fx} | {note} |".format(
                i=i,
                t=i / 15.0,
                eye=eye_note(left, right),
                sql=float(left["squash"]),
                sqr=float(right["squash"]),
                oxl=float(left["ox"]),
                oxr=float(right["ox"]),
                r=int(color[0]),
                g=int(color[1]),
                b=int(color[2]),
                fx=fx_px,
                note=note,
            )
        )
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT} rows={len(poses)}")


if __name__ == "__main__":
    main()
