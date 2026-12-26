# Playbook: copy tính năng EMO → Vector (WireOS)

**Ngày:** 2026-12-19  
**Mục tiêu:** Khi “ăn” asset / show từ Living.AI EMO sang Vector, làm **đúng tỷ lệ OLED**, **hybrid mắt**, **giữ audio**, và **bắt buộc cập nhật UI + lệnh thoại** để user biết tính năng mới và đọc được cách gọi.

Mẫu đã làm: Hands Up / né đạn — `docs/voice-show-actions-hands-up-2026-12-19.md`. Preview mắt code + FX tách: `docs/assets/dodge-gun/code-eyes-preview/preview/`. Cách làm cho tính năng sau: [`EYE_FX_SPLIT_PREVIEW.md`](EYE_FX_SPLIT_PREVIEW.md).

Decrypt CDN EMO: `out[i] = (in[i] - (213 ^ (i & 170))) & 0xFF` — xem `docs/assets/dodge-gun/emo-gun-decoded/`.

---

## 1. Phân loại asset EMO (trước khi port)

| Loại | Ví dụ EMO | Sang Vector làm gì |
|------|-----------|-------------------|
| **A. Âm thanh** | `.mp3` / decoded WAV | **Giữ nguyên** (decode → PCM 16 kHz mono hoặc Wwise). Không cần “vẽ lại”. |
| **B. Liên quan mắt / face OLED** | AVI mắt, bang shatter, dodge lean trên mặt | **Hybrid bắt buộc** (mục 2). Không play nguyên frame EMO (mắt cyan EMO bị nướng chung FX). |
| **B2. Full-face, không phải mắt Vector** | Múa lân: `Chinese_New_Year.avi` là nguyên mặt con lân | Phát sprite 184×96 của clip. Không tách mắt, không hybrid. Giữ màu gốc, không tô theo hue mắt. Scale đều, giữ đủ hình chính, cách mép ít nhất 1 px, cùng một phép cho mọi frame. Preview GIF có viền ngoài trước khi ship. Chi tiết: [`voice-show-actions-lion-dance-2026-12-20.md`](voice-show-actions-lion-dance-2026-12-20.md) mục 3.2. |
| **C. Hoạt cảnh chung** (thân / lift / turn, không phải lớp mắt) | `.mot` servo EMO, tư thế giơ tay | **Không hybrid mắt**. Map sang anim/behavior Vector (lift, head, body). **Không** gửi `.mot` EMO lên Vector. |
| **D. Concept / tham khảo** | YouTube crop, SD thumbs | Chỉ docs/preview — không ship lên robot trừ khi đã convert đúng 184×96. |

---

## 2. Hybrid mắt (bắt buộc nếu đụng OLED)

OLED Vector: **184×96** (Xray / một số build **160×80**). Mọi PNG/GIF/sprite face phải đúng tỷ lệ này.

### Quy tắc intent hành động có mắt

Khi intent hành động đụng OLED / mắt Vector:

1. **Mắt vẽ bằng code** trên robot bằng ProceduralFace live (hue/sat hiện tại, glow, mí, chớp). Cỡ mắt bằng mắt gốc lúc idle, khoảng 65 px, không để ở mắt danh nghĩa 43×57.
2. **FX tách riêng** (súng, đạn, vệt đạn, vòng, vỡ, pulse). Bỏ fill mắt EMO, bỏ luôn bóng mắt và viền sáng của mắt cũ. Chi tiết tách: [`EYE_FX_SPLIT_PREVIEW.md`](EYE_FX_SPLIT_PREVIEW.md).
3. **Ghép** FX lên mắt live. Mắt né / đổi dáng thì đẩy tham số ProceduralFace cùng timeline với FX.
4. **Cấm** bake mắt vào PNG rồi `DisplayFaceImageRGB` đè cả mặt. Pack teal sẵn sẽ làm mắt đỏ thành mắt xanh khi chạy FX, và dễ chớp giữa mắt live với frame bake.
5. Preview trước khi ship: GIF **mắt riêng**, **FX riêng**, **ghép** teal và đỏ, và GIF **3 cột** mắt | FX | ghép. Cột FX phải sạch khi đạn hoặc hiệu ứng tách khỏi mắt.

### Vì sao không play nguyên AVI EMO

Frame EMO thường **gộp** mắt EMO + tay + FX. Vector đổi màu mắt (`ProceduralFace::SetHue`) → nếu bake mắt EMO thì lệch (mắt đỏ + FX cyan, hoặc mắt EMO đè mắt Vector).

### Layer đúng

| Layer | Nguồn | Render |
|-------|--------|--------|
| Mắt | **ProceduralFace** Vector, vẽ bằng code | Theo hue/sat hiện tại (đỏ/teal/…) |
| FX (đạn, shatter, pulse…) | Tách từ EMO (bỏ vùng mắt EMO) hoặc grayscale → tint | Overlay lên mắt live. Prefer **`EyeColor`** cho mảnh kính/vỡ; `RGBA` khi giữ màu gốc súng/đạn |
| Âm | EMO decoded | Sync 15 fps nếu clip EMO 15 fps |

Preview tham chiếu (mắt code + FX tách): `docs/assets/dodge-gun/code-eyes-preview/preview/`  
(`miss_eyes_fx_composite.gif`, `hit_eyes_fx_composite.gif`, `miss_composite_red.gif`, `hit_composite_red.gif`).

Quy trình tách FX, chống dính viền mắt cũ, và xuất GIF 3 cột: [`EYE_FX_SPLIT_PREVIEW.md`](EYE_FX_SPLIT_PREVIEW.md).

### Checklist hybrid

1. Decode AVI → PNG **184×96** (pad letterbox nếu nguồn 4:3).  
2. Tách FX theo [`EYE_FX_SPLIT_PREVIEW.md`](EYE_FX_SPLIT_PREVIEW.md): bỏ fill mắt, bóng mắt, và viền sáng của mắt cũ. Lấy pose mắt từng frame (offset / squash).  
3. Mock mắt vẽ bằng code + FX overlay, teal **và** đỏ, trước khi ship. Xuất GIF 3 cột mắt | FX | ghép.  
4. Duyệt cột FX trên các frame hiệu ứng vừa tách khỏi mắt. Cột giữa chỉ còn hiệu ứng.  
5. Trên robot: ProceduralFace live + overlay FX. `vic-cloud` bật `/run/vic-cloud/face-fx-overlay`, gửi PNG FX và pose từng frame. `vic-anim` vẽ mắt live rồi dán pixel FX khác 0. Không thay cả face bằng AVI EMO full hoặc PNG bake mắt. Giao thức, pack, build cả hai binary: [`EYE_FX_SPLIT_PREVIEW.md`](EYE_FX_SPLIT_PREVIEW.md) mục 10.
6. Christmas: FX **vẽ lại** (không tách JPEG). Pose 11 số, thêm `r g b` để mắt đổi màu theo clip. Cách làm từng frame: [`voice-show-actions-christmas-song-2026-12-22.md`](voice-show-actions-christmas-song-2026-12-22.md) mục 4.

---

## 3. Audio

- Giữ SFX/nhạc **đã decode** từ EMO khi hợp lệ về bản quyền nội bộ / prototyping WireOS.  
- Convert robot path: **16 kHz mono s16le** `.pcm` (ALSA / ExternalAudio) **hoặc** Wwise event (kiểu Firetruck).  
- Đồng bộ với anim: duration clip ≈ duration intent (vd. Hands Up start+stay ~6s với lift ~5s). Animation hết thì clip của animation đó dừng, kể cả khi file còn dài hơn.
- Nhạc của intent phải bắt đầu và dừng cùng hoạt cảnh. Nếu tiếng đã có trong bank Wwise, đặt event vào `RobotAudioKeyFrame` của animation, giống hát và Happy New Year. Nếu tiếng còn là PCM, `vic-anim` chuẩn bị clip trước frame đầu, mở loa cùng lúc animation của intent bắt đầu, và dừng clip khi animation đó hết hoặc bị cắt. Múa lân và giơ tay / né đạn làm theo cách PCM này. Cloud không phát clip dài trên một luồng riêng.
- Clip PCM show (lân, giơ tay / né đạn) dùng cùng gain phát **`makeup=8.0`** + limiter rồi × `master_volume`. Hai show giữ một số makeup. Intent sau cùng kiểu giữ cùng mức trừ khi đo lại và user chốt khác.
- Path mẫu: `anki/vic-cloudless/wireos-sfx/<feature>/`.

---

## 4. Intent / hành động (self-control)

Làm theo [`ACTION_SELF_CONTROL_PLAYBOOK.md`](ACTION_SELF_CONTROL_PLAYBOOK.md) + [`SELF_CONTROL_INTENT_RULES.md`](SELF_CONTROL_INTENT_RULES.md) + show-action Firetruck nếu chỉ 1 anim:

[`voice-show-actions-firetruck-2026-08-01.md`](voice-show-actions-firetruck-2026-08-01.md)

Tóm tắt kỹ thuật:

1. `user_intent_map.json` → `simple_voice_responses` / behavior  
2. Anim group + `anim_manifest.json`  
3. MCP `vectorActions` trong `mcp.go` + hint tiếng Việt/Anh  
4. Vosk: `wireos-intents/show-actions-en-US.json` → merge `build/en-US/en-US.json`  
5. **UI `:8080` — bắt buộc (mục 5)**

---

## 5. UI `:8080` — bắt buộc mỗi tính năng / lệnh mới

User **không** đọc repo docs trên robot. Mỗi lần thêm intent/show:

### 5.1 Tab ✨ Tính năng mới (`#news`)

Thêm **news-card** trên cùng (ngày mới nhất):

| Field | Ý |
|-------|---|
| `data-added` / `<time datetime>` | Ngày thêm (ISO) |
| Title | Tên tính năng ngắn |
| Where | Tab/cài đặt liên quan |
| Points | 2–3 câu: làm gì, nói gì, lưu ý |
| Button | `newsGo('#voice')` hoặc section cài đặt |

Files: `anki/wired/webroot/index.html` + keys `news.<id>_*` trong `js/i18n.js` (**vi + en** tối thiểu).

### 5.2 Tab Lệnh thoại (`#voice`)

Cập nhật **cả hai** panel:

| Panel | Nội dung |
|-------|----------|
| **AI / Xiaozhi** (`#voice-mode-xz`) | Câu tiếng Việt + Anh user hay nói (“giơ tay lên”, “né đạn”…) |
| **Vosk** (`#voice-mode-vosk`) | Phrase **tiếng Anh** khớp `en-US.json` (vd. `put your hands up` · `hands up` · `hand up`) |

Nhóm gợi ý: **Show ngắn** (`voice.shows_p*`) + dòng trong misc nếu cần.

Files: `index.html` + `i18n.js` (`voice.shows_p*`, `voice.misc_p*`).

### 5.3 Checklist “user biết đọc lệnh thế nào”

Trước khi coi xong feature, mở `:8080` và tự hỏi:

- [ ] News card hiện “Mới” / đúng ngày?  
- [ ] Tab Lệnh thoại → AI: có dòng mô tả **cách nói**?  
- [ ] Tab Lệnh thoại → Vosk: có đúng phrase STT?  
- [ ] MCP hint trong `mcp.go` khớp phrase trên web?  

**Không** chỉ sửa MD trong `docs/` rồi bỏ UI.

---

## 6. Thứ tự làm gợi ý (EMO → Vector)

```text
1. Decrypt / inventory (avi, mp3, mot)
2. Phân loại A/B/C/D (mục 1)
3. Audio → PCM/Wwise (giữ giống EMO)
4. Nếu B: mắt vẽ bằng code + FX overlay 184×96; tách FX sạch viền mắt cũ; preview teal/đỏ và GIF 3 cột; rồi ship bằng cờ overlay ở [`EYE_FX_SPLIT_PREVIEW.md`](EYE_FX_SPLIT_PREVIEW.md) mục 10
4b. Nếu B2: sprite full-face 184×96. Đo hình chính, scale đều, giữ đủ hình, cách mép ít nhất 1 px, cùng một phép cho mọi frame. Preview GIF có viền ngoài và chờ user duyệt. Nếu chiều cao giới hạn scale, hai bên được để trống hơn 1 px. Không cắt hình để mặt sát mép.
5. Nếu C: map lift/turn/anim Vector (bỏ .mot EMO)
6. Intent + MCP + Vosk overlay
7. :8080 news + Lệnh thoại (AI + Vosk) + i18n
8. Docs feature ngắn + link playbook này
9. Deploy + verify (mục 6.1) — đừng chỉ scp 1 binary
```

### 6.1 Deploy / verify — đừng sót bước (học từ Hands Up .45)

Chi tiết Hands Up: [`voice-show-actions-hands-up-2026-12-19.md`](voice-show-actions-hands-up-2026-12-19.md) (checklist A–E).

| Hay sót | Hệ quả |
|---------|--------|
| Build `vic-cloud` bằng **Go 1.26+** | Segfault trên robot → dùng **Go 1.24.x** |
| Quên `/anki/bin/xiaozhi-play` (chỉ có bridge) | SFX/TTS ALSA im hoặc fallback `tinyplay` sai |
| Quên `cloudless/sfx/<feature>/*.pcm` hoặc `en-US.json` merge | Intent khớp nhưng không tiếng / Vosk không thấy phrase |
| OTA không cài `anki/vic-cloudless/wireos-sfx` | Flash xong thì múa lân, Merry Christmas, hands-up mất nhạc và FX. Copy tay lúc deploy bị lần flash sau xóa | Recipe `vic-cloudless.bb` phải copy `wireos-sfx` vào ảnh. Xem `ACTION_SELF_CONTROL_PLAYBOOK.md` mục **Show intent trên OTA** |
| Sprite sequence lồng thêm một thư mục, hoặc thiếu `definition.json` | `Failed to define animation`. Loader chỉ đọc file ngay trong thư mục tên sequence | PNG và `definition.json` cùng cấp. Tar không được bọc thêm tên sequence, vì unpack đã tạo thư mục đó |
| Anim group không nằm `animationGroups/VoiceActions/` hoặc thiếu `anim_manifest.json` | Engine không play group |
| Smoke bằng **AppIntent** tên `intent_play_*` | `NoAppIntentMatch` — show dùng **cloud** `simple_voice_responses` |
| Full `vic-cloudless/deploy.sh` mỗi lần iterate | Chậm (~70 MB Vosk); ưu tiên scp artifact cần thiết |
| `restart vic-cloud` rồi test ngay | Đợi `Listening on Port: 443`; có thể cần restart switchboard / `anki-robot.target` |

Sau deploy: services active + (tối thiểu) PlayAnimation / wake→phrase có log SFX+intent.

---

## 7. Liên kết

| Doc | Vai trò |
|-----|---------|
| [`EYE_FX_SPLIT_PREVIEW.md`](EYE_FX_SPLIT_PREVIEW.md) | Tách FX sạch viền mắt cũ, xuất GIF 3 cột, overlay mắt live trên robot |
| [`ACTION_SELF_CONTROL_PLAYBOOK.md`](ACTION_SELF_CONTROL_PLAYBOOK.md) | Self-control / né đạn pha |
| [`SELF_CONTROL_INTENT_RULES.md`](SELF_CONTROL_INTENT_RULES.md) | Mic, volume, `xong hành động` |
| [`voice-show-actions-firetruck-2026-08-01.md`](voice-show-actions-firetruck-2026-08-01.md) | 1 show anim + SFX |
| [`voice-show-actions-hands-up-2026-12-19.md`](voice-show-actions-hands-up-2026-12-19.md) | Hands Up Phase 1 |
| [`voice-show-actions-lion-dance-2026-12-20.md`](voice-show-actions-lion-dance-2026-12-20.md) | Múa lân 30s: thân DanceBeat, mặt full-face cách mép 1 px, nhạc PCM theo vòng đời animation |
| `docs/assets/dodge-gun/code-eyes-preview/` | Preview mắt code + FX tách, GIF 3 cột |
| `docs/assets/dodge-gun/fixfrompreview/` | Pack hybrid cũ, mắt đã nướng vào PNG |
| `docs/assets/dodge-gun/emo-gun/` | Pack gun decoded dùng được |
