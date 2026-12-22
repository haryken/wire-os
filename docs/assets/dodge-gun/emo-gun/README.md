# EMO Hands-UP Bang — usable assets (decoded)

Living.AI gesture_gun pack, decrypted. Ready for dodge-gun reference / Vector face sprites.

## Layout

| Path | Use |
|------|-----|
| `avi/` | Eye animations (RIFF AVI, 15 fps) |
| `mp3/` | Matching SFX |
| `wav/` | PCM16 from those MP3s |
| `mot/` | EMO body motion (do **not** send to Vector) |
| `sprites/184x96/<name>/` | PNG sequences for Vector OLED |
| `preview/*.gif` | Quick preview loops |

## Clips — hit vs miss

| Role | Anim | Audio |
|------|------|-------|
| **Hit / bang** (trúng) | `gesture_gun` (75f) | `mp3/gesture_gun_000.mp3` |
| **Miss / dodge** (hụt/né) | `gesture_gun_dodge1` (90f) | `mp3/gesture_gun_dodge1_000.mp3` |
| **Miss / dodge** alt | `gesture_gun_dodge2` (90f) | `mp3/gesture_gun_dodge2_000.mp3` |
| Hands up start | `gesture_gun_don't_move_start` (15f) | `…_don't_move_start_000.mp3` |
| Hands up loop | `gesture_gun_don't_move_loop` (145f) | — (no mp3) |
| Stay | `gesture_gun_stay1/2` (75f) | `…_stay1/2_000.mp3` |
| End | `gesture_gun_end` (90f) | `…_end_000.mp3` |

EMO không có file tên `*_miss` cho Hands-UP Bang — **hụt = dodge1/dodge2**.

Play PNG frame `k` at `k/15` seconds.

Source: Living.AI CDN + `EMO_Gun_Decoded` decrypt. For WireOS / personal prototyping only.

**Port sang Vector:** giữ audio; mắt vẽ bằng code + FX overlay 184×96; thân → anim Vector; nhớ UI `:8080` — xem [`docs/EMO_TO_VECTOR_PORTING_PLAYBOOK.md`](../../../EMO_TO_VECTOR_PORTING_PLAYBOOK.md). Tách FX sạch viền mắt cũ, xuất GIF 3 cột, và overlay trên robot: [`docs/EYE_FX_SPLIT_PREVIEW.md`](../../../EYE_FX_SPLIT_PREVIEW.md) mục 10. Preview: [`../code-eyes-preview/preview/`](../code-eyes-preview/preview/).
