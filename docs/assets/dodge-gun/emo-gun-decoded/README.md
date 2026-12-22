# EMO Gun — decoded Living.AI assets

ChatGPT/`EMO_Gun_Decoded.zip` cracked the Living.AI blob cipher.

## Decrypt

```text
out[i] = (in[i] - (213 ^ (i & 170))) & 0xFF
```

Applies to encrypted `.avi` / `.mp3` from CDN or SD. `.mot` is plaintext.

Helpers:

- `living_ai_decrypt.py` — single file
- `download_living_ai_cdn.py` — full gist inventory → download + decrypt

Inventory gist: https://gist.github.com/0xD34D/1eaf3f6825729bfc4349707944e16615  
CDN: `https://res-us-east-1.living.ai/debug_service/sdcard/{avi,mp3,mot}/`

## This folder (gun pack)

| Path | Contents |
|------|----------|
| `decoded/*.avi` | Real RIFF AVI eye animations |
| `wav/*.wav` | PCM from decrypted MP3 |
| `motion/*.mot` | Motion packets |
| `184x96/<anim>/` | PNG frames for Vector OLED |
| `160x80/<anim>/` | Xray-sized frames |
| `*.gif` | Preview loops |

Anims: `gesture_gun`, `gesture_gun_dodge1/2`, `gesture_gun_don't_move_*`, `gesture_gun_end`, `gesture_gun_stay1/2` @ 15 fps.

## Full CDN dump (~1.6 GB)

Stored outside git:

`C:\Users\LEGION\Downloads\living-ai-cdn\`

| Path | Contents |
|------|----------|
| `decoded/{avi,mp3,mot,json}/` | Full gist inventory (893 avi / 554 mp3 / 359 mot / 1 json) |
| `encrypted/` | Raw CDN blobs before decrypt |
| `ota_2.6.0/` | Extra OTA 2.6.0 paths (`/avi_y4564/`, `/mp3_m3456/`) |
| `INDEX.txt` | File size listing |
| `download.log` | Download run log |

Re-run:

```bash
python3 download_living_ai_cdn.py --out /mnt/c/Users/LEGION/Downloads/living-ai-cdn
```

Do **not** send EMO `.mot` packets to Vector.
