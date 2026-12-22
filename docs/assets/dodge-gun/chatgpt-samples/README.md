# ChatGPT EMO Bang samples (Vector OLED)

Extracted from `C:\Users\LEGION\Downloads\chatgpt\`:

| Pack | 184×96 frames | GIF |
|------|---------------|-----|
| `EMO_Bang_Vector` | 123 | `EMO_Bang_184x96.gif` |
| `EMO_Hit_Miss/hit` | 123 | (same bang sequence in zip) |
| `EMO_Hit_Miss/miss` | 165 | `EMO_Miss_184x96.gif` |

Also includes `160x80` variants.

## Dùng cho WireOS / Vector

**Nên dùng thẳng PNG sequence** làm FaceAnimation sprite (giống fireworks), không cần vẽ lại ProceduralFace.

Path frames:
- Bang: `EMO_Bang_Vector/184x96/000.png` …
- Miss: `EMO_Hit_Miss/miss/184x96/000.png` …
- Hit: `EMO_Hit_Miss/hit/184x96/000.png` …

Timing: `frames.csv` (~33ms/frame).
