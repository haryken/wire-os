# Voice show: Merry Christmas / nhạc Christmas

**Ngày:** 2026-12-22  
**Trạng thái:** đã deploy lên Vector-S8G5 `192.168.100.45` ngày 2026-12-21 15:43 giờ robot. `vic-anim` md5 `286004d6dfa5b257edfbbbab959bf6a7`, `vic-cloud` md5 `c32bffcf7293c660c2a1a4898c0337e0`.  
**Loại self-control:** B — một intent rồi xong.  
**Quy tắc chung:** [`ACTION_SELF_CONTROL_PLAYBOOK.md`](ACTION_SELF_CONTROL_PLAYBOOK.md), [`SELF_CONTROL_INTENT_RULES.md`](SELF_CONTROL_INTENT_RULES.md), [`EMO_TO_VECTOR_PORTING_PLAYBOOK.md`](EMO_TO_VECTOR_PORTING_PLAYBOOK.md).  
**Preview đã duyệt:** GIF 3 cột `docs/assets/christmas-song/code-eyes-preview/preview/christmas_triple_color_stride.gif`.  
**Bảng 636 frame:** [`assets/christmas-song/frame-table.md`](assets/christmas-song/frame-table.md).

Khi user nói **merry christmas** / **nhạc merry christmas**, robot chạy một show ≈ **42.4 giây**:

| Lớp | Nguồn | Việc trên Vector |
|-----|--------|------------------|
| Thân | DanceBeat tại chỗ, 85 beat × 500 ms | `anim_voice_merry_christmas_01`, không mặt, không audio keyframe |
| Mắt | Pose + màu lấy từ clip EMO | ProceduralFace live, overlay pose + RGB từng frame |
| FX | Vẽ lại, không tách pixel EMO | PNG 184×96 nền đen, pixel đen = trong suốt |
| Tiếng | `Christmas_song_000.mp3` 42.400 s | PCM 16 kHz mono, `vic-anim` phát cùng animation |

Không đụng `happy_holidays` / `intent_seasonal_happyholidays` (lời chúc lễ ngắn). Không play nguyên AVI.

---

## 1. Tên intent

| Mục | Giá trị |
|-----|---------|
| MCP action | `merry_christmas` |
| Cloud intent | `intent_play_merry_christmas` |
| Anim group | `ag_voice_merry_christmas` |
| Animation | `anim_voice_merry_christmas_01` (`length_ms` 42400) |
| Round flag | `/run/vic-cloud/christmas-round` |
| Audio flag | `/run/vic-anim/christmas-audio` |
| Overlay | `/run/vic-cloud/face-fx-overlay` + `/run/vic-cloud/face-fx-pose` |

Phrases AI / Vosk (tách khỏi happy holidays):

- `merry christmas` · `merry christmas song` · `christmas song` · `play christmas song`
- `nhạc merry christmas` · `hát merry christmas` · `bài hát giáng sinh`

---

## 2. Luồng intent

```text
User nói merry christmas / nhạc merry christmas
  → model gọi self.vector.action action=merry_christmas
    (Vosk khớp intent_play_merry_christmas)
  → cloud restore RX hệ thống, đóng mic
  → MaybePlayChristmasSFX: ghi christmas-round, preload 636 FX
  → engine chạy ag_voice_merry_christmas
  → vic-anim init anim_voice_merry_christmas_01:
       PrepareChristmasAudio (đọc PCM, makeup 8.0, restore loa)
  → frame thân đầu: StartChristmasAudio, loa mở, ghi christmas-audio
  → cloud thấy christmas-audio → phát 636 frame FX @ 15 fps
       mỗi frame: pose 11 số (ox oy squash vis ×2 + r g b) rồi DisplayFace RGB565
  → vic-anim: ProceduralFace + pose + đổi hue/sat theo RGB, rồi dán FX khác 0
  → anim hết hoặc bị cắt: StopChristmasAudio, xóa christmas-audio
  → cloud hạ overlay + christmas-round, trả hue/sat cũ
  → intent-done → [resume ON] "xong hành động"
```

Immediate on/off, mic, `master_volume`, và `xong hành động` giống múa lân / pháo hoa.

Cloud **không** phát bài Christmas trên ALSA. `vic-anim` chuẩn bị PCM lúc init animation, mở loa cùng frame đầu, dừng khi animation hết hoặc bị abort.

Gain phát: `makeup=8.0` + limiter, rồi × `master_volume`. Log `Christmas.AudioReady` / `Christmas.AudioStart`.

Khi `/tmp/wire-bt-route` là `1`, `xiaozhi-play` gửi bài sang loa Bluetooth. `master_volume=0` vẫn tắt loa trong, nhưng không chặn bài Christmas trên loa Bluetooth; lúc đó clip dùng mức Medium.

---

## 3. Source đã đo

Thư mục: `/mnt/c/Users/LEGION/Downloads/EMO310_A/Functions/christmas_song`

| File | Kết quả |
|------|---------|
| `Christmas_song.avi` | MJPEG 320×240, 15 fps, **636 frame**, **42.4 s**, không có audio trong AVI |
| `Christmas_song_000.mp3` | decode → PCM 16 kHz mono s16le, **1 356 800 byte = 42.400 s** |
| `Christmas_song.mot` | timeline servo EMO, chỉ đối chiếu thời lượng. Không gửi lên Vector |

OLED Vector **184×96**. Frame nguồn được letterbox về đúng kích thước đó trước khi track pose.

---

## 4. Cách tạo hoạt ảnh — từng lớp, từng khung hình

Mỗi frame `i` (0…635) được làm **độc lập**, cùng một quy trình. `t = i / 15` giây. Script preview: `docs/assets/christmas-song/build_christmas_preview.py`. Pack robot: `docs/assets/christmas-song/build_christmas_show.py`.

### 4.1 Việc làm trên từng frame `i`

1. **Đọc JPEG** frame `i` từ AVI (`00dc` trong `movi`).  
2. **Letterbox** 320×240 → 184×96, cùng một phép cho mọi frame. Ảnh này chỉ dùng để đo, không đưa lên mặt robot.  
3. **Pose mắt.** Với mỗi nửa màn (tâm trái `LEFT_CX`, phải `RIGHT_CX`):
   - đếm pixel sáng từng hàng trong cửa sổ ±30 px;
   - lấy các hàng đủ rộng (bỏ quả châu trên mép trên vì hàng đó hẹp);
   - `ox = tâm_x − tâm_mắt_gốc`, `oy = tâm_y − CY`, `squash = chiều_cao_plate / EYE_H` (kẹp 0.18…1.15);
   - không đủ pixel sáng → `visible=false`, giữ pose frame trước.  
4. **Màu mắt.** Median RGB vùng **trong** plate (bỏ vành trên, tránh quả châu), lấy trung bình hai mắt, rồi `vivid_eye` (tăng sat, giữ sáng). Frame không lấy được màu thì giữ màu frame trước.  
5. **Vẽ mắt preview** bằng `draw_posed_eyes(color, left, right)` — squircle + glow, squash theo pose. Cỡ mắt preview phải bằng mắt gốc idle, khoảng 65 px. Trên robot bước này là ProceduralFace live, không phải PNG mắt.  
6. **Vẽ FX** trên canvas đen 184×96, **không copy pixel EMO**:
   - nội suy 3 quả châu từ `GOLD_KEYS` / `PINK_KEYS` / `BLUE_KEYS`;
   - mỗi quả: dây từ mép trên, nắp, vòng trong, snowflake, highlight;
   - lắc nhẹ `sin(frame × 0.17)`;
   - vòng hạt khi frame nằm trong các khoảng bên dưới;
   - bokeh + spark từ frame 82 đến 622, seed cố định để frame `i` luôn ra cùng hình;
   - sao đáy 520…610, sao xanh giữa 575…618, fade hai đầu.  
7. **Ghép preview:** mắt, rồi pixel FX khác đen đè lên. GIF 3 cột mắt | FX | ghép.  
8. **Ghi pack:** `fx/NNNN.png`, một dòng pose trong `pose.json` (`left`, `right`, `color[r,g,b]`).

Cột FX lúc nheo (frame 4…67) **trống**. Không còn bóng mắt EMO.

### 4.2 Runtime trên robot, cùng chỉ số frame

Với frame `i` lúc show:

1. Cloud ghi `/run/vic-cloud/face-fx-pose`:  
   `oxL oyL squashL visL oxR oyR squashR visR r g b`  
   Hands-up vẫn ghi 8 số; Christmas ghi thêm `r g b`.  
2. Cloud gửi PNG FX `i` bằng `DisplayFaceImageRGB`. Vì overlay/round đang bật, `vic-anim` **không** thay cả mặt — chỉ lưu lớp FX.  
3. Mỗi tick mặt, `ApplyFaceFxOverlay`:
   - `ProceduralFace::Reset` để giữ độ sáng, độ bão hòa và scale của mặt trung tính;
   - đọc pose; nếu đủ 11 số thì lưu hue/sat cũ rồi `SetHue`/`SetSaturation` từ RGB;
   - pose 11 số: đặt `EyeCenterX/Y` bằng `ox`/`oy`, giữ scale mắt gốc (`EyeScaleX` ≈ 1.52, `EyeScaleY` ≈ 1.15), nhân chiều cao với squash. Mắt lúc mở khoảng 65 px, bằng mắt idle. Khe dưới 10 px thì đẩy hai mắt ra. `vis=0` thì scale 0;
   - vẽ mắt live;
   - dán pixel FX khác 0.

GIF preview đã duyệt trước đó vẽ mắt danh nghĩa 43×57. Cỡ đó nhỏ hơn mắt gốc. Bản robot đã chốt ngày 2026-12-22 dùng scale mặt trung tính. `vic-anim` md5 `49e387069aee76b768bda309e61b11af`.  
4. Hết overlay: trả hue/sat đã lưu, vẽ lại mắt thường.

Đồng hồ overlay: `clipStart + (i+1)/15` giây, cùng 15 fps với clip nguồn. Frame 0 chờ cờ `/run/vic-anim/christmas-audio` để mắt/FX đi cùng loa.

### 4.3 Quả châu theo keyframe (nội suy tuyến tính)

Mỗi key là `(frame, cx, cy, radius)`. Radius `< 1.4` thì không vẽ quả đó.

| Quả | Hiện rõ | Treo giữa bài | Kéo lên |
|-----|---------|---------------|---------|
| Vàng (trái) | 82–90 | ~120–600, cx≈43–54, cy≈24–27, r≈10–11 | 618–628 |
| Xanh nhạt (phải trong) | 84–90 | ~120–600, cx≈108–124, r≈5–6 | 618–628 |
| Hồng (phải ngoài) | 82–90 | ~120–600, cx≈124–137, r≈7 | 618–628 |

Frame 0–74: radius 0, FX trống (trừ khi đo pixel thấy 0).  
Frame 75–81: bắt đầu hạ, radius còn nhỏ.

### 4.4 Lịch FX cố định theo frame

| Frame | t (s) | FX trên canvas đen |
|------:|------:|---------------------|
| 0–74 | 0.00–4.93 | Trống |
| 75–81 | 5.00–5.40 | Quả châu bắt đầu hiện |
| 82–219 | 5.47–14.60 | 3 quả + bokeh/spark |
| 220–255 | 14.67–17.00 | Thêm vòng hạt hồng quanh (108, 22) |
| 256–344 | 17.07–22.93 | 3 quả + bokeh |
| 345–380 | 23.00–25.33 | Thêm vòng hạt xanh quanh (126, 60) |
| 381–454 | 25.40–30.27 | 3 quả + bokeh |
| 455–500 | 30.33–33.33 | Thêm vòng hạt hồng quanh (108, 20) |
| 501–519 | 33.40–34.60 | 3 quả + bokeh |
| 520–574 | 34.67–38.27 | Thêm 5 sao đáy, fade in 520–530 |
| 575–610 | 38.33–40.67 | Sao đáy + sao xanh giữa màn (y=22), sao giữa lớn dần rồi giữ |
| 611–618 | 40.73–41.20 | Sao giữa fade out; quả châu bắt đầu kéo lên từ 618 |
| 619–634 | 41.27–42.27 | Quả châu lên / FX tắt dần |
| 635 | 42.33 | FX trống, mắt cyan nghỉ |

### 4.5 Mắt theo từng đoạn (đo từ pose đã duyệt)

Squash `< 0.35` = nheo mạnh. Màu là RGB preview, robot đổi hue/sat ProceduralFace theo đúng RGB đó.

| Frame | t (s) | Mắt | Màu gần đúng |
|------:|------:|-----|----------------|
| 0 | 0.00 | mở vừa, squash 0.77 | cyan `(0,251,254)` |
| 2–3 | 0.13–0.20 | bắt đầu nheo | cyan |
| 4–67 | 0.27–4.47 | nheo mạnh, squash ≈ 0.18; FX vẫn trống | cyan |
| 75 | 5.00 | đang mở lại, hai mắt squash lệch | teal `(14,233,214)` |
| 90 | 6.00 | mở vừa | teal, quả châu đã treo |
| 120 | 8.00 | mở to, squash ≈ 1.09 | cyan |
| 150 | 10.00 | mở vừa | cyan |
| 240 | 16.00 | mở vừa | vàng `(232,242,58)` + vòng hạt hồng |
| 300 | 20.00 | nheo | vàng-olive |
| 330 | 22.00 | nheo vừa | xanh lá |
| 390 | 26.00 | nheo vừa | cam `(243,149,58)` |
| 480 | 32.00 | mở vừa | xanh lá |
| 520 | 34.67 | nheo vừa | xanh; sao đáy bắt đầu |
| 570–600 | 38.00–40.00 | nheo vừa | hồng/đào; sao đáy + sao giữa |
| 618 | 41.20 | mở lại | xanh dương `(27,143,243)` |
| 635 | 42.33 | mở vừa | cyan nghỉ, FX trống |

Đoạn cuối **không** giữ một màu: từ khoảng frame 330 mắt đổi liên tục (xanh / dương / cam / vàng / hồng), khớp GIF `christmas_triple_color_stride.gif`.

### 4.6 Bảng đủ 636 frame

Số đo từng frame (squash, ox, RGB, số pixel FX, mô tả ngắn) nằm ở [`assets/christmas-song/frame-table.md`](assets/christmas-song/frame-table.md). Sinh lại bằng:

```bash
python3 docs/assets/christmas-song/write_frame_table.py
```

Ảnh tĩnh đối chiếu: `code-eyes-preview/preview/still_color_XXXX.png` với `XXXX` = `0000`, `0060`, `0090`, `0150`, `0240`, `0330`, `0390`, `0480`, `0540`, `0570`, `0600`, `0635`.

### 4.7 Thân robot

`build_christmas_show.py` ghép 85 clip DanceBeat tại chỗ (head / lift / turn nhỏ). Mỗi beat 500 ms. Bỏ `ProceduralFaceKeyFrame`, `RobotAudioKeyFrame`, sprite mặt. Nếu thân kết thúc trước 42400 ms thì thêm một `HeadAngleKeyFrame` giữ đến hết bài.

Không dùng clip chạy thẳng — bài học múa lân 2026-12-20.

---

## 5. File đã thêm / sửa

### Asset

| Path | Việc |
|------|------|
| `anki/vic-cloudless/wireos-sfx/christmas/live_fx/0000.png`…`0635.png` | FX 184×96 |
| `anki/vic-cloudless/wireos-sfx/christmas/pose.json` | 636 pose + màu |
| `anki/vic-cloudless/wireos-sfx/christmas/christmas.pcm` | 42.400 s |
| `anim_voice_merry_christmas_01.json` | EXTERNALS + `resources/config/engine/animations` + `resources/externals` |
| `ag_voice_merry_christmas.json` | hai cây animationGroups |
| `anim_manifest.json` | `length_ms` 42400 |

### Runtime

| Path | Việc |
|------|------|
| `christmasAudio.cpp/.h` | PCM theo vòng đời `anim_voice_merry_christmas_01` |
| `animationStreamer.cpp` | prepare/start/stop Christmas; overlay 8 hoặc 11 số; RGB → hue/sat |
| `generated/cmake/victor_anim.srcs.lst` + `.headers.lst` | thêm file audio mới |
| mic / backpack wake | bỏ qua wake khi `christmas-round` |
| `christmas_sfx.go` `christmas_face.go` | arm round, chờ audio, phát overlay |
| MCP / Vosk / `user_intent_map.json` | `merry_christmas` |
| `:8080` news + Lệnh thoại | `index.html` + `i18n.js` vi/en |

Sinh lại pack:

```bash
python3 docs/assets/christmas-song/build_christmas_show.py
```

---

## 6. Build local (chưa deploy)

```bash
# vic-anim: file .cpp mới cần cmake đọc lại srcs.lst
cd anki/victor/_build/vicos/Release
cmake .
ninja vic-anim

# vic-cloud: Go 1.24.4
export PATH="$HOME/.anki/go/dist/1.24.4/go/bin:$PATH"
cd anki/vic-cloudless && make vic-cloud
strings build/vic-cloud | grep -m1 go1.24.4
```

Đã deploy scp lên `192.168.100.45` (không full `deploy.sh`):

- `vic-anim` md5 `286004d6dfa5b257edfbbbab959bf6a7`
- `vic-cloud` md5 `c32bffcf7293c660c2a1a4898c0337e0` (`go1.24.4`)
- pack 636 FX + `pose.json` + `christmas.pcm` tại `cloudless/sfx/christmas/` và `wireos-sfx/christmas/`
- anim / group / manifest (`length_ms` 42400; lion trên robot giữ 30030)
- `user_intent_map.json`, Vosk `en-US.json` thêm `intent_play_merry_christmas`
- `:8080` `index.html` + `i18n.js`

Sau restart: `engine_ready` 15:43:16, cloud listen 443 lúc 15:43:17, root trả `ro`.

Lần gọi đầu 15:42:43: MCP khớp `intent_play_merry_christmas`, engine phát `anim_voice_merry_christmas_01`, `Christmas.AudioReady` / `AudioStart` với `master_volume=1`. Khoảng 2 giây sau robot báo fault 917, stack restart. Log cloud chưa có dòng `[Christmas] preloaded` trong lần đó. Chưa xác nhận show chạy hết 42s.

---

## 7. Việc cần xem khi chạy robot

- Immediate on/off; resume on/off.  
- `master_volume` thấp thì nhạc nhỏ theo.  
- Mắt đỏ đang cài: trong show mắt theo clip, hết show trả hue cũ.  
- Cột FX / overlay không được hiện mắt EMO. Frame 0–74 chỉ mắt nheo.  
- Nhạc, thân, overlay bắt đầu cùng lúc và dừng cùng lúc. Cắt anim thì nhạc dừng.  
- “happy holidays” vẫn là intent cũ.  
- Không có số đo latency live trong lượt này.
- Sau khi flash OTA, robot phải còn `cloudless/sfx/christmas/christmas.pcm`, `pose.json`, và `live_fx/`. Bản `3.0.1.700d` thiếu các file này vì recipe chưa cài `wireos-sfx`. Log lúc đó: `Christmas.AudioMissing: christmas.pcm not found`. Cách kiểm tra: [`ACTION_SELF_CONTROL_PLAYBOOK.md`](ACTION_SELF_CONTROL_PLAYBOOK.md) mục **Show intent trên OTA**.
- Ngày 2026-12-27, sau khi robot đã có PCM và FX, show bắt đầu rồi engine chết. Cloud gửi frame FX trong lúc `vic-anim` chờ loa, socket engine đầy, log `Sent -1/1209 bytes to robot (11 Resource temporarily unavailable)`. Đã sửa bằng cách drain socket trong lúc chờ loa, và engine gửi lại khi socket tạm đầy. Lần gọi lại trên `.45`: `Christmas.AudioStart` 15:23:13, `Christmas.AudioStop` 15:23:54, `vic-engine` vẫn `active`. Intent mới dùng cùng đường FX phải giữ hai chỗ sửa đó. Quy tắc: [`SELF_CONTROL_INTENT_RULES.md`](SELF_CONTROL_INTENT_RULES.md) mục 4.1.
