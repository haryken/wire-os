# Voice show: múa lân (Chinese New Year lion dance)

**Ngày:** 2026-12-20, cập nhật 2026-12-21  
**Trạng thái:** đã deploy `vic-anim` lên Vector-S8G5 ngày 2026-12-21. Mặt lân không còn bị `renderInEyeHue` tô theo màu mắt. Nhạc lân và hands-up dùng cùng gain phát `8.0` kèm limiter. PCM được chuẩn bị lúc init animation, loa mở cùng frame mặt đầu.
**Loại self-control:** B — một intent rồi xong, giống pháo hoa / xe cứu hỏa / giơ tay.  
**Quy tắc chung:** [`ACTION_SELF_CONTROL_PLAYBOOK.md`](ACTION_SELF_CONTROL_PLAYBOOK.md), [`SELF_CONTROL_INTENT_RULES.md`](SELF_CONTROL_INTENT_RULES.md), [`EMO_TO_VECTOR_PORTING_PLAYBOOK.md`](EMO_TO_VECTOR_PORTING_PLAYBOOK.md), [`voice-show-actions-firetruck-2026-08-01.md`](voice-show-actions-firetruck-2026-08-01.md).

Khi user nói **múa lân**, robot chạy một show 30 giây:

| Lớp | Nguồn | Việc trên Vector |
|-----|--------|------------------|
| Thân | Self-control **nhảy** (`intent_imperative_dance` → DanceBeat) | Ghép các clip nhảy có sẵn thành timeline 30s |
| Mặt | `Chinese_New_Year.avi` | Sprite full-face 184×96, giữ nguyên mặt lân |
| Tiếng | `Chinese_New_Year.mp3` ~30s | PCM 16 kHz mono, loa hệ thống |

Ngoại lệ mặt: clip này là **nguyên mặt con lân**, không phải mắt Vector cộng hiệu ứng. Show này phát sprite mặt lân trực tiếp. Quy tắc hybrid mắt của né đạn vẫn giữ cho các intent có mắt Vector.

---

## 1. Source đã đo

Thư mục: `/mnt/c/Users/LEGION/Downloads/EMO310_A/Functions/chinese_new_year`  
(Windows: `C:\Users\LEGION\Downloads\EMO310_A\Functions\chinese_new_year`)

| File | Kết quả đo |
|------|------------|
| `Chinese_New_Year.avi` | RIFF AVI, MJPEG, 320×240, 15 fps, **450 frame**, **30.000s**, **không có track audio** |
| `Chinese_New_Year.mp3` | ID3 + MPEG layer III, 128 kbps, 48 kHz stereo, 480829 byte. Payload audio 480768 byte ≈ **30.05s** |
| `Chinese_New_Year.mot` | 2360 byte, 118 record × 20 byte, magic `55 aa 55 aa`. Đây là timeline servo EMO, khoảng 30s |

Nội dung mặt theo frame AVI:

| Frame | Thời điểm | Hình |
|------:|-----------|------|
| 0 | 0.00s | Hai mắt cyan trên nền đen |
| 15–360 | ~1–24s | Mặt lân đủ: mày trắng, mắt xanh/cam, má vàng |
| 449 | 29.93s | Hai mắt cyan trên nền đen |

Plan dùng **đủ 450 frame** của clip 30s, gồm hai frame mắt ở đầu và cuối, vì yêu cầu là lấy nguyên clip múa lân.

`.mot` chỉ để đối chiếu thời lượng. Không gửi file này lên Vector. Thân robot lấy từ clip nhảy Vector.

---

## 2. Vì sao không gọi thẳng intent nhảy

`dance` / “nhảy múa” map `intent_imperative_dance` → behavior `DanceToTheBeat`.

Behavior đó:

- Tự vẽ `ProceduralFace` (eyebeat). Mặt lân sẽ bị mắt Vector đè.
- Chọn phrase ngẫu nhiên theo session. Độ dài không khóa 30s.
- Tín hiệu xong là lúc dance kết thúc, lệch với clip lân và bài 30s.

Show múa lân là intent riêng `intent_play_lion_dance`. Thân vẫn là **cùng bộ clip** mà lệnh nhảy đang phát: `anim_dancebeat_*` trong `anim_dancebeat_01.tar` / `anim_dancebeat_02.tar`. Nhịp lấy từ free-dance của lệnh nhảy: **120 BPM**, mỗi beat **500 ms**.

Clip nhảy dài **330 ms**. Mỗi beat phát một clip, rồi nghỉ đến beat kế. Giữ nhịp đó để thân giống lúc user bảo nhảy.

Bỏ khỏi clip nhảy khi ghép:

- `ProceduralFaceKeyFrame` — mặt do sprite lân giữ.
- `RobotAudioKeyFrame` — tiếng nhảy sẽ chồng lên bài 30s.
- `EventKeyFrame` chỉ phục vụ mắt nhảy.

Giữ `LiftHeightKeyFrame`, `HeadAngleKeyFrame`, `BodyMotionKeyFrame`, `BackpackLightsKeyFrame`. Cộng thời gian của từng clip vào mốc beat.

Không dùng clip chỉ có mắt: `anim_dancebeat_eyebeat_*`, `anim_dancebeat_eyehold_01`, `anim_dancebeat_idle_01`.

---

## 3. Timeline hoạt ảnh 30 giây

Một animation: `anim_voice_lion_dance_01`.  
`length_ms`: **30030** (910 tick × 33 ms). Audio ≈ 30048 ms. Anim giữ frame cuối đến hết bài.

### 3.1 Mặt

Engine phát sprite sequence **một ảnh mỗi tick 33 ms** (`ANIM_TIME_STEP_MS`).

Clip nguồn 15 fps, mỗi frame nguồn giữ **2 tick** (66 ms):

- 450 frame × 2 = **900** mục trong `fileList`.
- 900 × 33 ms = **29700 ms**.
- Engine `FaceAnimation` tự thêm keyframe xóa mặt sau `numFrames * 33 ms`, và không đọc Hold từ `FaceAnimationKeyFrame`. Vì vậy `fileList` thêm **10** lần frame cuối, đủ **910** tick = **30030 ms**. Frame cuối đứng đến hết anim.
- `definition.json` vẫn ghi `loop: hold` cho loader sprite.

`definition.json` được phép lặp lại cùng tên file. Loader cache theo path, nên 450 PNG chỉ nạp một lần.

`FaceAnimationKeyFrame`:

```json
{
  "Name": "FaceAnimationKeyFrame",
  "triggerTime_ms": 0,
  "animName": "face_lion_dance"
}
```

Anim này **không** có `ProceduralFaceKeyFrame`.

### 3.2 Scale OLED 184×96

Nguồn 320×240. Bản đã duyệt ngày 2026-12-21 giữ đủ mặt lân và để mặt cách mép màn ít nhất **1 px**.

User đã xem ba bản preview có viền ngoài:

- Letterbox theo chiều cao, ảnh 128×96 dán tại x=28: đủ mặt, nhưng hai bên còn 28 px đen và phía trên còn nhiều nền đen.
- Phóng theo chiều rộng 184 rồi cắt dọc: mặt sát hai bên, nhưng má vàng bị cắt phía dưới. Dịch lên thì má đủ, nhưng mày trắng bị cắt phía trên.
- Bản chốt: scale đều nguồn thành **169×127**, dán lên canvas 184×96 tại **(7, −15)**. Cùng một phép cho cả 450 frame, kể cả hai frame mắt đầu và cuối.

Vì sao đúng các số này:

- Đo phần mặt lân trên mọi frame nhảy, bỏ hạt sáng lẻ 1–3 pixel. Ở scale rộng 184, mặt lân trải từ khoảng y=17 đến y=119, cao 103 px. Màn 96 px không chứa đủ chiều cao đó nếu còn chừa 1 px trên và dưới.
- Scale rộng 170 làm mặt cao 95 px, không còn chỗ cho mép 1 px. Scale rộng **169** là mức lớn nhất mà mặt lân nằm trong vùng 182×94.
- Sau khi dán, chỗ sát nhất là mày hoặc má cách mép trên hoặc mép dưới **1 px**. Hai bên còn khoảng **9 px**, vì chiều cao là cạnh phải thu nhỏ trước.
- Nền nâu của clip vẫn có thể chạm mép. Phần bị cắt là nền, không phải mày, mắt, hay má.
- Hai frame mắt không phủ hết khung nguồn, nên quanh mắt vẫn còn nền đen. Mắt dùng cùng phép scale với mặt lân.

Xuất PNG **RGB** (`IHDR` color type 2). Palette bị loader mặt đọc thành xám rồi tô hue mắt, mặt lân mất màu xanh/cam/vàng.

`SpriteSequenceLoader` load `face_lion_dance` với hue rỗng. Sprite mắt khác vẫn dùng hue/sat của ProceduralFace. `SpriteWrapper::LoadSprite(ImageRGBA)` chỉ giữ RGB khi hue null hoặc HSID 0.

Giữ PNG RGB chưa đủ. `PlayAnimation` mặc định `renderInEyeHue=true`. `vic-anim` khi đó ép mọi sprite sang `EyeColor` lúc vẽ, nên mặt lân bị tô theo hue mắt. Robot đang để `eye_color=0` (`TIP_OVER_TEAL`), mặt thành một màu xanh. `anim_voice_lion_dance_01` phải xóa override đó và vẽ sprite bằng `RGBA`, để mặt giữ màu cam, vàng, trắng của clip. Intent full-face sau này làm cùng cách: không để cờ hue mắt đè màu gốc.

Crop làm mất mày hoặc má thì bỏ. Kéo giãn làm mặt bè. Letterbox 128×96 giữ đủ đầu lân nhưng để trống hai bên, user đã không chọn bản đó.

Intent sau này nếu clip là nguyên một mặt, không phải mắt Vector, làm cùng cách:

1. Đo hộp của hình chính trên mọi frame. Bỏ pixel lẻ không thuộc hình.
2. Chọn scale đều lớn nhất để hộp đó nằm trong 184×96 và còn ít nhất 1 px tới mọi mép.
3. Dùng cùng một phép cho mọi frame của clip.
4. Xuất GIF preview có viền ngoài để thấy tỷ lệ với màn. Chỉ ship sau khi user duyệt GIF đó.
5. Không cắt hình để mặt sát mép. Không kéo giãn.

### 3.3 Thân theo beat 120 BPM

60 beat, beat `i` bắt đầu tại `i * 500` ms. Trong mỗi beat, dán clip 330 ms, offset keyframe thêm mốc beat.

Thân chỉ dùng clip đứng tại chỗ: gật đầu, nâng đầu, và `TURN_IN_PLACE`. Clip `STRAIGHT` (scoot, pivot, fwd, back) từng đẩy robot tới mép bàn.

| Beat | Thời điểm | Clip lấy từ lệnh nhảy |
|------|-----------|------------------------|
| 0–5 | 0.0–3.0s | `anim_dancebeat_headnod_down_01` |
| 6–23 | 3.0–12.0s | xen `headnod_01` / `headlift_01` |
| 24–35 | 12.0–18.0s | xen `headliftbody_left_small_01` / `right_small_01` |
| 36–47 | 18.0–24.0s | xen `headliftbody_left_med_01` / `right_med_01` |
| 48–55 | 24.0–28.0s | xen `headliftbody_left_large_01` / `right_large_01` |
| 56–59 | 28.0–30.0s | `headnod_01` / `headlift_01`, kết thúc trước 30030 ms |

Beat 59 bắt đầu 29500 ms, clip 330 ms kết thúc 29830 ms. Phần còn lại của anim giữ tư thế cuối và frame mặt cuối.

Thứ tự này cố định để mỗi lần múa lân giống nhau. Lệnh nhảy thường vẫn random như cũ.

### 3.4 Tiếng

- Decode MP3 → **16 kHz mono s16le**. Bản đã ghi: **960000 byte**, đúng **30.000s**.
- File ship: `anki/vic-cloudless/wireos-sfx/lion_dance/lion_dance.pcm`. Trên robot, `vic-anim` đọc `/anki/data/assets/cozmo_resources/cloudless/sfx/lion_dance/lion_dance.pcm`.
- Nhạc nằm cùng vòng đời với animation, giống hát và Happy New Year. `vic-anim` phát bài khi `anim_voice_lion_dance_01` bắt đầu. Animation hết, bị cắt, hoặc bị thay thì `vic-anim` dừng bài đó.
- Cloud không tự phát PCM nữa. Cloud chỉ giữ mic đóng trong lúc show lân, rồi chờ animation xong mới gửi `xong hành động`.
- Phát bằng `/anki/bin/xiaozhi-play`, không đưa vào hàng đợi TTS. Không có loa Bluetooth thì player mở MultiMedia2. Khi `/tmp/wire-bt-route` là `1`, player gửi PCM sang loa Bluetooth và không mở loa trong.
- File PCM giữ đúng mức decode của MP3: 960000 byte, đỉnh −2.6 dBFS, RMS −14.1 dBFS.
- Trước khi phát: trả RX về `master_volume`, bật MultiMedia2. Nhân PCM với gain phát `8.0` (cùng số với hands-up / né đạn), rồi nhân tiếp đường cong volume của SFX intent. Medium có `scale=0.282`, nên makeup 8.0 đưa mức Medium cao hơn file gốc khoảng 7 dB. Limiter giữ đỉnh dưới khoảng −0.4 dBFS. Mute thì không phát trên loa trong. Khi loa Bluetooth đang kết nối, mute không chặn bài lân: clip vẫn phát sang loa đó ở mức Medium. RX vẫn theo `master_volume`, không kéo lên mức loa thoại.
- Scale PCM, trả RX, và ghi file phát được làm lúc `anim_voice_lion_dance_01` được init, song song với lúc load sprite. Frame mặt đầu chỉ stream sau khi `xiaozhi-play` đã chạy. Không để mặt lân lên trước rồi mới chuẩn bị loa.
- Lần nghe 2026-12-20 15:19 trên robot: volume Medium, log `scale=0.282 makeup=2.00`. Mức phát chỉ khoảng một nửa file, trong khi MP3 trên máy phát đủ mức, nên user nghe vẫn rất nhỏ.
- Log: `LionDance.AudioReady` khi PCM đã scale và file phát đã ghi, `LionDance.AudioStart` khi `xiaozhi-play` đã chạy, rồi `LionDance.AudioStop` khi bài dừng. `AudioStart` mới là lúc loa bắt đầu.
- Bài hát và pháo hoa dùng event Wwise trong `RobotAudioKeyFrame`. Bài lân chưa có trong bank Wwise, nên `vic-anim` phát file PCM. Hiệu quả trên robot vẫn là mặt, thân, và nhạc bắt đầu cùng lúc và dừng cùng lúc.
- Quy tắc chung cho mọi intent sau này nằm ở [`SELF_CONTROL_INTENT_RULES.md`](SELF_CONTROL_INTENT_RULES.md) mục 4.1.

Asset được tạo lại bằng `docs/assets/lion-dance/build_lion_dance.py` (cần `miniaudio` + Pillow). Preview: `docs/assets/lion-dance/lion_face_184x96.gif`.

---

## 4. Luồng self-control

Giống các action self-control khác. Không bắt keyword trong code. Model gọi tool.

```text
User: "múa lân" / "lion dance"
  → self.vector.action  action=lion_dance
  → intent_play_lion_dance
  → simple_voice_responses → ag_voice_lion_dance → anim_voice_lion_dance_01
  → mặt lân 30s + thân DanceBeat 30s
  → vic-anim chuẩn bị PCM lúc init anim lân, mở loa cùng frame mặt đầu, dừng PCM khi animation đó hết hoặc bị cắt
  → mic đóng suốt show
  → anim xong và PCM xong
  → [resume ON]  detect đúng "xong hành động" → AI nói → mic theo chế độ nghe
    [resume OFF] dừng, mic đóng đến Hey Vector / nút lưng
```

| Mục | Giá trị |
|-----|---------|
| MCP action id | `lion_dance` |
| Hint | `lion dance / múa lân / múa lân đi` |
| Cloud intent | `intent_play_lion_dance` |
| Anim group | `ag_voice_lion_dance` |
| Anim | `anim_voice_lion_dance_01` |
| `active_feature` | `BasicVoiceCommand` |
| `disable_wakeword_turn` | `true` (show có drive/pivot) |

`self_control_immediate`:

- Bật: chạy intent ngay, không phát câu mô tả. Chỉ giữ audio trong lúc `tools/call` của lượt đó còn chạy.
- Tắt: AI nói mô tả xong rồi mới gửi intent.

`dance` vẫn là nhảy thường. `lion_dance` là show riêng. Câu “nhảy” không được đổi thành múa lân. Câu “múa lân” không được gọi `intent_imperative_dance`.

Vosk overlay `wireos-intents/show-actions-en-US.json`, rồi merge vào `build/en-US/en-US.json` lúc deploy:

- `lion dance`
- `liondance`
- `múa lân`
- `mua lan`
- `múa lân đi`
- `mua lan di`

Chờ hoàn thành:

- Chỉ nhận tín hiệu xong của `intent_play_lion_dance`. Bỏ `silence` và intent khác.
- Chỉ gửi `xong hành động` khi animation lân đã xong. `vic-anim` dừng PCM cùng lúc animation đó kết thúc.
- Pending tối đa của watcher hiện tại là 10 phút, đủ cho show 30s.
- Hành động bấm từ web không gắn cờ hoàn thành giọng.

Không có công tắc `:8080` riêng ở bản đầu. Nếu thêm sau, tắt công tắc thì câu hỏi đi hội thoại AI thường.

---

## 5. File đã đụng khi làm

Thứ tự trong → ngoài. Các file dưới đây đã có trong repo.

### EXTERNALS (`anki/victor/EXTERNALS`)

| Việc | Path |
|------|------|
| 450 PNG 184×96 + `definition.json` | `animation-assets/sprites/spriteSequences/face_lion_dance/` — PNG và `definition.json` nằm ngay trong thư mục này |
| Tar sprite để ship | `animation-assets/sprites/spriteSequences/face_lion_dance.tar` — member là `definition.json` và `face_lion_dance_0000.png`, không bọc thêm `face_lion_dance/` |
| Anim JSON 30s | `animation-assets/animations/anim_voice_lion_dance_01.json` |
| Group | `animation-assets/animationGroups/VoiceActions/ag_voice_lion_dance.json` |
| Manifest | `animation-assets/anim_manifest.json` — `anim_voice_lion_dance_01`, `length_ms` 30030. File này đang gitignore; deploy thẳng hoặc `git add -f` |

`ag_voice_lion_dance.json`:

```json
{
  "Animations": [
    {
      "Name": "anim_voice_lion_dance_01",
      "Weight": 1.0,
      "CooldownTime_Sec": 0.0,
      "Mood": "Default"
    }
  ]
}
```

### victor

| Việc | Path |
|------|------|
| Intent | `resources/config/engine/behaviorComponent/user_intent_map.json` → `simple_voice_responses` |
| Bản anim engine nếu cần | `resources/config/engine/animations/anim_voice_lion_dance_01.json` |
| Phát và dừng PCM theo animation | `animProcess/src/cozmoAnim/animation/lionDanceAudio.cpp` |
| Chuẩn bị PCM lúc init anim lân, mở loa cùng frame đầu, dừng khi anim hết | `animProcess/src/cozmoAnim/animation/animationStreamer.cpp` |

Mẫu intent:

```json
{
  "cloud_intent": "intent_play_lion_dance",
  "response": {
    "anim_group": "ag_voice_lion_dance",
    "emotion_event": "RespondToShortVoiceCommand",
    "active_feature": "BasicVoiceCommand",
    "disable_wakeword_turn": true
  }
}
```

### vic-cloudless

| Việc | Path |
|------|------|
| Tool + hint | `internal/xiaozhi/mcp.go` `vectorActions` và câu mô tả tool |
| Giữ mic trong lúc show lân | `MaybePlayLionDanceSFX` chỉ đánh dấu show, không phát PCM |
| Phát và dừng PCM theo animation | `vic-anim` `lionDanceAudio.cpp` |
| Chờ animation trước `xong hành động` | watcher intent-done |
| Vosk | `wireos-intents/show-actions-en-US.json` |
| Asset | `wireos-sfx/lion_dance/lion_dance.pcm` |

Build `vic-cloud` bằng **Go 1.24.x**. Go 1.26 từng segfault trên robot.

### wired `:8080`

Bắt buộc, user đọc lệnh trên web:

- News-card tab **Tính năng mới**, ngày 2026-12-20.
- Tab **Lệnh thoại**, panel AI: “múa lân”, “múa lân đi”, “lion dance”.
- Panel Vosk: đúng phrase tiếng Anh ở trên, kèm `múa lân`.
- `index.html` + `i18n.js` vi và en.

### docs

Doc này ghi cách làm và trạng thái deploy. Checklist test chỉ tick sau khi user xác nhận robot chạy đúng.

---

## 6. Cách tạo hoạt ảnh 30s

1. Tách 450 JPEG từ AVI theo chunk `00dc`, không đoán theo chuỗi `FF D8` nếu sau này file đổi.
2. Mỗi frame: scale 320×240 thành 169×127, dán tại (7, −15) lên canvas 184×96, lưu `face_lion_dance_0000.png` … `face_lion_dance_0449.png`.
3. `definition.json`: `loop` = `hold`, `fileList` lặp mỗi tên hai lần, rồi thêm 10 frame cuối, đủ 910 mục.
4. Xuất GIF preview 15 fps từ 450 PNG đã căn khung, xem đủ đầu lân và hai đầu clip. Preview duyệt có viền ngoài nằm ngoài repo, trên Desktop lúc user xem.
5. Đọc keyframe thân từ tar DanceBeat, bỏ mặt/audio/event mắt, dán theo bảng beat mục 3.3.
6. Ghi `anim_voice_lion_dance_01.json`: thân đã ghép + một `FaceAnimationKeyFrame` tại 0.
7. Decode MP3 → PCM, kiểm độ dài ≈ 30.05s và 16 kHz mono.
8. Thêm manifest `length_ms` 30030. Thiếu dòng này thì engine báo `AnimNotFound`, robot không cử động.

Preview bắt buộc trước khi ship robot:

- GIF mặt 184×96, 15 fps, đủ 30s hoặc ít nhất các mốc 0s, 1s, 6s, 10s, 14s, 18s, 24s, 30s.
- Frame giữa và frame mày dựng cao phải còn đủ mày, mắt, má. Mặt lân cách mép màn ít nhất 1 px. Không cắt mày phía trên và không cắt má phía dưới.
- Không có mắt ProceduralFace chồng lên sprite.

---

## 7. Deploy và test

Giống Firetruck, thêm sprite và PCM.

```text
/anki/data/assets/cozmo_resources/assets/anim_manifest.json
/anki/data/assets/cozmo_resources/assets/animations/anim_voice_lion_dance_01.json
/anki/data/assets/cozmo_resources/assets/animationGroups/VoiceActions/ag_voice_lion_dance.json
/anki/data/assets/cozmo_resources/assets/sprites/spriteSequences/face_lion_dance/   (hoặc .tar nếu robot load tar)
/anki/data/assets/cozmo_resources/config/engine/behaviorComponent/user_intent_map.json
/anki/data/assets/cozmo_resources/cloudless/sfx/lion_dance/lion_dance.pcm
/anki/data/assets/cozmo_resources/cloudless/en-US/en-US.json
/anki/bin/vic-anim
/anki/bin/vic-cloud
/etc/wired/webroot
```

Restart `vic-anim` / `vic-cloud` sau khi chép asset. Đợi cloud listen rồi mới test. Không chạy full `deploy.sh` chỉ để thử một show.

Checklist:

- [ ] Nói “múa lân”: mặt lân giữ màu cam, vàng, trắng; thân nhảy; nhạc ~30s cùng lúc.
- [ ] Mặt lân lên cùng lúc với nhạc, không để mặt chạy vài giây rồi loa mới kêu. Log `LionDance.AudioReady` lúc PCM sẵn, `LionDance.AudioStart` lúc `xiaozhi-play` chạy, `LionDance.AudioStop` lúc anim dừng.
- [ ] Mặt lân hoặc hoạt cảnh bị cắt, bị thay: nhạc lân dừng cùng lúc. Nhạc hết thì hoạt cảnh cũng hết.
- [ ] Nói “nhảy” / “dance”: vẫn là nhảy thường, mắt Vector, không phát bài lân.
- [ ] Immediate bật: không có câu mô tả chen vào nhạc.
- [ ] Immediate tắt: mô tả phát hết rồi show mới chạy.
- [ ] `master_volume` thấp thì nhạc nhỏ theo; tăng volume thì nhạc to theo.
- [ ] Mic đóng suốt 30s.
- [ ] Resume bật: hết show mới gửi đúng `xong hành động`, AI nói hết câu, mic mở lại theo chế độ nghe.
- [ ] Resume tắt: hết show thì dừng, mic đóng đến Hey Vector.
- [ ] `silence` giữa show không kết thúc sớm.
- [ ] Xiaozhi và backend Direct AI cùng gọi `lion_dance`.
- [ ] `:8080` có news-card và câu lệnh ở cả panel AI lẫn Vosk.
- [ ] Hết show, mặt trả về mắt Vector bình thường.

Lỗi dễ gặp:

| Hiện tượng | Nguyên nhân | Việc làm |
|------------|-------------|----------|
| Intent khớp, robot đứng yên | Thiếu `anim_manifest.json` hoặc group | Thêm entry, restart anim |
| Có nhảy, mặt vẫn là mắt Vector | Anim còn `ProceduralFace` hoặc sprite chưa load | Bỏ procedural face, kiểm tra `face_lion_dance` |
| Mặt lân một màu, mất xanh/cam/vàng | PNG palette, loader truyền hue mắt, hoặc `renderInEyeHue` ép `EyeColor` lúc vẽ | PNG RGB, load `face_lion_dance` với hue rỗng, và `anim_voice_lion_dance_01` không override hue mắt. Rebuild `vic-anim` |
| Giữa bài có tiếng nhấc robot, mặt đổi | Clip `STRAIGHT` đẩy robot, cliff rồi pickup | Chỉ dùng clip `TURN_IN_PLACE` |
| Nhạc dừng khoảng 16–19s | Hàng đợi SFX cũ giữ 16s | Cap 35s, rebuild `vic-cloud` |
| Mặt lân chạy nhanh gấp đôi, hết ~15s | `fileList` không lặp frame | Mỗi frame nguồn phải có 2 tick |
| Mặt bị cắt mày hoặc cắt má | Phóng sát mép rồi cắt dọc | Scale đều, giữ đủ mặt lân, cách mép ít nhất 1 px |
| Nhạc mất đoạn đầu hoặc chỉ còn đuôi | Phát qua hàng đợi TTS | `vic-anim` phát cả file bằng `xiaozhi-play` |
| Nhạc lân quá nhỏ | `master_volume` đang thấp, hoặc gain phát chưa bù đường cong Medium | Xem log `LionDance.AudioStart`. Medium dùng `scale=0.282`. Gain phát hiện tại `makeup=8.0` (cùng hands-up), limiter giữ đỉnh. RX vẫn theo `master_volume` |
| Sau khi flash OTA: intent khớp, không mặt, không nhạc | Ảnh thiếu `lion_dance.pcm`, sprite bị lồng `face_lion_dance/face_lion_dance/`, hoặc thiếu `definition.json` | Xem mục **Show intent trên OTA** trong `ACTION_SELF_CONTROL_PLAYBOOK.md`. Log `Failed to define animation 'anim_voice_lion_dance_01'` và `[LionDance] animation audio did not start` |
| Nhạc không đổi theo volume | Quên scale PCM hoặc loa còn mức TTS | Trả RX về `master_volume`, nhân PCM lúc anim được init |
| Mặt lân lên rồi vài giây sau mới có nhạc | Scale PCM và `tinymix` chạy sau frame mặt đầu | Chuẩn bị PCM lúc init, chỉ stream mặt sau khi `xiaozhi-play` đã chạy |
| Nhạc vẫn chạy khi mặt lân đã đổi | Cloud phát PCM riêng, tách khỏi animation | `vic-anim` dừng PCM khi `anim_voice_lion_dance_01` hết hoặc bị cắt |
| `xong hành động` khi nhạc còn chạy | Animation và nhạc lệch vòng đời | `vic-anim` dừng nhạc cùng animation, rồi cloud mới gửi `xong hành động` |
| “Múa lân” lại đi nhảy thường | Hint tool chưa tách `lion_dance` khỏi `dance` | Tách action id và câu ví dụ trong mô tả tool |
| Ting giữa câu “xong”, mic treo, lần ting sau không mở nghe | Cloud bỏ Hotword trong lúc TTS nhưng engine đã vào listen | Bỏ Hotword thì gửi stop mic, rồi relisten sau TTS mới FakeTrigger |
| Ting/mic mở giữa bài lân, `xong` bị bỏ vì turn đang chạy | TTS abort làm `StreamedAudio=false`, fallback acapela FakeTrigger sau 4s | Không đi acapela khi `tts_mode=xiaozhi`; show đang chạy thì không mở mic; `xong` thử lại khi turn kia hết |

---

## 8. Đã làm / còn lại

Đã làm trong repo:

- 450 PNG RGB 184×96, mặt lân scale 169×127 dán tại (7, −15), cách mép ít nhất 1 px, `definition.json` 910 tick, tar sprite
- `anim_voice_lion_dance_01.json` thân DanceBeat 60 beat đứng tại chỗ, không có ProceduralFace
- PCM 960000 byte
- `intent_play_lion_dance`, MCP `lion_dance`, Vosk overlay + `build/en-US/en-US.json`
- `vic-anim` chuẩn bị PCM lúc `anim_voice_lion_dance_01` được init, mở loa cùng frame mặt đầu, và dừng PCM khi animation đó hết hoặc bị cắt. Log `LionDance.AudioReady`, `LionDance.AudioStart`, `LionDance.AudioStop`
- Cloud giữ mic trong lúc show lân. `xong hành động` chờ animation xong nếu resume đang bật
- `:8080` news-card và câu lệnh AI/Vosk
- `vic-cloud` build bằng Go 1.24.4
- `vic-anim` load `face_lion_dance` không tint hue mắt
- `anim_voice_lion_dance_01` không bị `renderInEyeHue` tô mặt theo màu mắt
- Nhạc lân nhân gain phát `8.0` (cùng hands-up), qua limiter, rồi mới theo `master_volume`

Lần test 2026-12-20 11:01 trên Vector-S8G5:

- Intent và anim chạy. PCM bắt đầu 11:01:38, `master_volume=1`.
- 11:01:50 cliff + `PickupDetected`. Engine phát `anim_rtpickup_reaction_02` rồi vòng pickup. Mặt lân bị thay, tiếng pickup chen vào bài.
- `tinyplay finished` 11:01:57, khoảng 19s sau khi phát, vì hàng đợi SFX 16s.
- PNG trên robot lúc đó là palette, loader truyền hue mắt.
- `xong hành động` lúc 11:01:57. TTS “Xong rồi đó! …”. 11:02:04 mic mở lại, `ListenStart OK`. 11:02:14 `no_speech` peak 622, mic đóng đến Hey Vector.

Đã deploy lại 2026-12-21 lên `192.168.100.45`:

- `vic-anim` md5 `0d3560f411c55b9fd0cf90dc7f4516ad`
- `vic-cloud` md5 `8d067fd6557ceb21f3bb46477b86a893`
- sprite RGB `face_lion_dance` (color type 2), 450 PNG + `definition.json`
- anim chỉ còn `TURN_IN_PLACE`
- cloud `Listening on Port: 443` lúc 11:16:09 giờ robot

Test 2026-12-20 11:03 và 11:19 trên cùng robot:

- 11:03:44 ting lúc TTS “xong” vừa phát. Cloud bỏ Hotword (`barge-in ignored`, `ignore hotword`). Engine đã vào `VC_ListeningLoop`, khoảng 5s sau getout/IDK. Relisten 11:03:48 không có `ListenStart`. Mic stream còn mở. Ting kế tiếp chỉ vào lúc 11:05:46.
- 11:19:02 `intent_play_lion_dance` tới đúng lúc turn TTS kết thúc, `streamed=false`. Fallback acapela ghi `relisten — after acapela` lúc 11:19:06, mở mic giữa bài. Nhạc lân bị nghe thành lời, listen đủ 30s, STT timeout 30s. `xong hành động` bị bỏ vì turn còn chạy.

Đã sửa và deploy `vic-cloud` md5 `90665670a175a3aa7458ff97b9a4a104` lúc 11:25:59 giờ robot: bỏ Hotword trong lúc nói thì stop mic engine; chờ tools/call vừa tới; không FakeTrigger acapela cho lượt Xiaozhi; show lân đang phát thì không mở mic; `xong hành động` thử lại khi turn kia kết thúc. Chưa có lần nói lại sau bản này.

Đã deploy 2026-12-21 lên `192.168.100.45`, lúc 13:51–13:53 giờ robot:

- `vic-anim` md5 `6166b0d207770ecdd78d8c3869f6566e`
- `vic-cloud` md5 `62cb98a61026ff7edc6e9f73378e9f8a`
- sprite `face_lion_dance_0120.png` md5 `4755fc569685f077b1fe483a35b0f253`, 450 PNG và `definition.json`
- `face_lion_dance.tar` md5 `156112a99d0ce880a9dc2b8a20aeace6`
- PCM giữ nguyên md5 `8b2cca6d571e228484056b234161eca9`
- Sau khi restart `vic-switchboard` và `vic-cloud`, cloud ghi `Listening on Port: 443` lúc 13:53:03 giờ robot

Đã deploy 2026-12-21 lên `192.168.100.45`, lúc 15:13:59 giờ robot:

- `vic-anim` md5 `5e11c58ee6139d798da7d243e2606545`
- `vic-cloud`, sprite, và PCM giữ nguyên
- Restart `vic-anim` làm `vic-engine` thoát. Đã start lại `vic-engine`, lúc 15:14:22 engine vào `Running`
- Log thử phát: `LionDance.AudioStart` `master_volume=1 scale=0.079 makeup=2.00`
- Root đã trả về `ro`

Đã deploy lại `vic-anim` lúc 15:26 giờ robot, md5 `e8bd2b87d3b97008fe8d8ff358da5a25`. Gain phát `6.0`, limiter giữ đỉnh. `vic-engine` đã vào `Running`. Volume lúc đó là Medium, `master_volume=3`. Root đã trả về `ro`.

Đã deploy lại `vic-anim` lúc 03:57:51 giờ robot, md5 `f4507d913a8a0cbe2188e33d8a345ddf`. Bản này chuẩn bị PCM lúc init animation và chỉ stream frame mặt đầu sau khi `xiaozhi-play` đã chạy. Restart `vic-anim` làm `vic-engine` thoát. Đã start lại `vic-engine`, engine ghi `engine_ready` lúc 03:57:56. Cloud vẫn listen 443. Root đã trả về `ro`.

Còn lại: nói “múa lân”, xem mặt và nhạc lên cùng lúc. Log phải có `LionDance.AudioReady` rồi `LionDance.AudioStart`. Ở Medium, nghe xem đã đủ lớn so với MP3 trên máy, mặt còn màu cam vàng trắng, cắt giữa bài thì nhạc phải dừng, rồi đợi `xong hành động` và nói tiếp. Mic phải mở lại.
