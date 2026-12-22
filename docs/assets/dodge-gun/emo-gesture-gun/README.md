# EMO Hands UP / Bang assets (from LivingAI CDN + gist)

Source inventory: https://gist.github.com/0xD34D/1eaf3f6825729bfc4349707944e16615  
CDN base: `https://res-*.living.ai/debug_service/sdcard/{avi,mp3,mot}/`

## Animation mắt (AVI names)

| ID | File | Ý |
|----|------|---|
| 515 | `gesture_gun.avi` | Hiệu ứng bắn chính |
| 516 | `gesture_gun_dodge1.avi` | Né kiểu 1 |
| 517 | `gesture_gun_dodge2.avi` | Né kiểu 2 |
| 518 | `gesture_gun_don't_move_loop.avi` | Đứng im chờ bắn (loop) |
| 519 | `gesture_gun_don't_move_start.avi` | Bắt đầu giơ tay |
| 520 | `gesture_gun_end.avi` | Kết thúc |
| 521 | `gesture_gun_stay1.avi` | Đứng im 1 |
| 522 | `gesture_gun_stay2.avi` | Đứng im 2 |

## Audio (MP3 names)

| File |
|------|
| `gesture_gun_000.mp3` |
| `gesture_gun_dodge1_000.mp3` |
| `gesture_gun_dodge2_000.mp3` |
| `gesture_gun_don't_move_start_000.mp3` |
| `gesture_gun_end_000.mp3` |
| `gesture_gun_stay1_000.mp3` |
| `gesture_gun_stay2_000.mp3` |

## Motion (MOT)

`gesture_gun.mot`, `gesture_gun_dodge1.mot`, `gesture_gun_dodge2.mot`, `gesture_gun_end.mot`, `gesture_gun_stay.mot`

## Decrypt (đã có)

```text
out[i] = (in[i] - (213 ^ (i & 170))) & 0xFF
```

→ bản giải mã + PNG 184×96 nằm ở `../emo-gun-decoded/`  
→ dump CDN đầy đủ: `C:\Users\LEGION\Downloads\living-ai-cdn\`
