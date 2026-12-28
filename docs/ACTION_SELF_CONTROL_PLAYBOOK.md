# Playbook: thêm self-control gắn hành động (intent)

Tài liệu này là **quy trình làm** khi thêm một self-control kiểu “kêu robot làm gì đó” (animation / SFX / giọng engine). Quy tắc chi tiết về mic, âm lượng, `xong hành động` nằm ở [`SELF_CONTROL_INTENT_RULES.md`](SELF_CONTROL_INTENT_RULES.md). Đọc cả hai trước khi code.

**Copy từ EMO (audio giữ / mắt hybrid / UI lệnh):** [`EMO_TO_VECTOR_PORTING_PLAYBOOK.md`](EMO_TO_VECTOR_PORTING_PLAYBOOK.md).

Mẫu tham chiếu sẵn có: **pháo hoa** (`self.vector.fireworks` → `intent_seasonal_happynewyear`); **giơ tay** (`hands_up` → `intent_play_hands_up`); **múa lân** (`lion_dance` → `intent_play_lion_dance`, [`voice-show-actions-lion-dance-2026-12-20.md`](voice-show-actions-lion-dance-2026-12-20.md)); **Merry Christmas** (`merry_christmas` → `intent_play_merry_christmas`, [`voice-show-actions-christmas-song-2026-12-22.md`](voice-show-actions-christmas-song-2026-12-22.md)).

---

## 0. Phân loại trước khi làm

| Loại | Ví dụ | Luồng |
|------|--------|--------|
| A. Chỉ lấy thông tin | pin, trạng thái bàn cờ | Tool trả data → **AI đọc** (giọng thoại). Không intent. |
| B. Một intent rồi xong | pháo hoa, xe cứu hỏa, ngủ | Tool → intent engine → chờ xong → `xong hành động` (nếu bật). |
| C. Nhiều pha + chờ cảm biến | **né đạn / giơ tay** (doc riêng bên dưới) | Tool → intent pha 1 → **mini-mode chờ sự kiện** → intent pha 2 → kết thúc như B. |

Nếu chỉ là A: không áp dụng mục âm lượng hệ thống / detect. Nếu B hoặc C: bắt buộc theo `SELF_CONTROL_INTENT_RULES.md`.

---

## 1. Checklist bắt buộc (mọi loại B/C)

1. **Tool trong `ToolDefs`** — Xiaozhi MCP và OpenAI/Gemini cùng một danh sách. Không bắt keyword từ câu nói.
2. **Intent thật** — trả `intent_*` + tham số đúng tên cloud trong `user_intent_map.json` (chỉ gửi tên cloud, đúng kiểu).
3. **`self_control_immediate`** — làm ngay: tắt câu mô tả, kết thúc lượt sớm sau tool/result; nói-xong-mới-làm: phát hết mô tả rồi mới intent.
4. **Âm thanh hệ thống** — trước/ trong lúc intent: `alsaRestoreSystemRX()` / không kéo mức TTS. Kiểm với `master_volume` thấp.
5. **Mic đóng lúc intent chạy** — không tự mở giữa animation.
6. **Animation và âm thanh cùng nhau** — mặt, thân, và nhạc/SFX của intent bắt đầu cùng lúc và kết thúc cùng lúc. Hoạt cảnh bị cắt hoặc bị thay thì âm thanh của intent đó dừng ngay. Không để nhạc chạy tiếp sau khi mặt đã đổi. Áp dụng cho mọi intent mới. Hát và Happy New Year làm việc này bằng audio keyframe trong animation. Múa lân và giơ tay / né đạn làm cùng vòng đời đó trong `vic-anim`: chuẩn bị PCM trước frame đầu, mở loa cùng frame đó, dừng PCM khi hoạt cảnh đó hết hoặc bị cắt. Cloud không phát clip dài tách khỏi animation.
7. **Anim vẫn đọc socket khi chờ loa** — nếu intent mới giữ frame đầu đến khi loa chạy, rồi cloud gửi FX bằng `DisplayFaceImageRGB`, vòng chờ đó phải gọi `AnimProcessMessages::DrainEngineMessages()`. Mỗi frame mặt là khoảng 30 gói 1209 byte. Anim đứng chờ mà không đọc thì socket đầy, engine ghi `RobotConnectionManager.SendData.Error` với errno 11, rồi stack restart. Engine cũng phải gửi lại khi socket tạm đầy. Sau khi gắn show mới, gọi show đến hết clip và xem `vic-engine` còn sống. Chi tiết: [`SELF_CONTROL_INTENT_RULES.md`](SELF_CONTROL_INTENT_RULES.md) mục 4.1.
8. **Mặt full-face** — nếu clip là nguyên một mặt, không phải mắt Vector: scale đều, giữ đủ hình, cách mép 184×96 ít nhất 1 px, cùng một phép cho mọi frame. Preview GIF có viền ngoài và chờ user duyệt trước khi ship.
9. **Chờ đúng tín hiệu hoàn thành** của hành động đó; bỏ qua `silence` và tín hiệu lệch.
10. **Sau self-control** — nếu bật: đúng chữ `xong hành động` (không nối tên hành động). Nếu tắt: mic đóng đến wake.
11. **Công tắc `:8080` (nếu có)** — tắt = hội thoại AI thường, không chạy intent.
12. **Không gắn cờ hoàn thành giọng** cho hành động bấm từ web.
13. **UI `:8080` bắt buộc** khi có intent/lệnh mới:
    - Tab **✨ Tính năng mới** — news-card (user biết có gì mới).
    - Tab **Lệnh thoại** — cả panel AI **và** Vosk: ghi rõ **đọc/nói thế nào** (phrase thật).
    - `index.html` + `i18n.js` (vi+en). Không chỉ sửa MD repo.

---

## 2. Các lớp cần đụng (thứ tự gợi ý)

```
vic-cloudless  →  ToolDefs + MCP handler + (nếu C) state machine chờ sự kiện
wired          →  news-card + Lệnh thoại (AI + Vosk phrases) + i18n  ← bắt buộc
victor engine  →  intent map, behavior/animation trigger, tín hiệu “xong”
victor anim    →  clip mặt / SFX / motor (nếu clip mới; mắt EMO → hybrid 184×96)
docs           →  SELF_CONTROL_INTENT_RULES (ngoại lệ) + doc tính năng + EMO port playbook
```

Commit/push: submodule trong → ngoài theo `GIT_SUBMODULE_WORKFLOW.md`.

---

## 3. Luồng chính chuẩn (loại B — một intent)

```text
User nói muốn hành động
    → model gọi tool (không keyword cứng)
    → [immediate OFF] AI mô tả hết rồi gửi intent
      [immediate ON]  gửi intent ngay, không phát mô tả; kết thúc lượt sớm sau tool
    → alsa = mức hệ thống; mic đóng
    → engine chạy intent (anim + SFX)
    → tín hiệu hoàn thành đúng hành động
    → [resume ON]  detect "xong hành động" → AI nói → mic theo chế độ nghe
      [resume OFF] dừng, mic đóng đến Hey Vector / nút lưng
```

---

## 4. Luồng chính mở rộng (loại C — nhiều pha)

Dùng khi sau pha 1 còn phải **chờ người chơi / cảm biến** rồi mới chạy pha 2 (ví dụ né đạn).

```text
Pha 0 — Gọi tool (giống B)
Pha 1 — Intent “chuẩn bị” (giơ tay + né nhẹ)
        mic đóng, SFX theo master_volume, chờ xong pha 1
Pha 2 — Mini-mode chờ sự kiện (vd. tiếng lớn = “bắn”)
        không phải hội thoại AI đầy đủ; chỉ lắng ngưỡng / tín hiệu đã định
        timeout 10s → vẫn “bắn” (RNG 50/50 + FX đạn), rồi hit/miss; vẫn tôn trọng resume
Pha 3 — Intent kết quả (trúng / hụt)
        lại mic đóng + âm lượng hệ thống
Pha 4 — Kết thúc như mục 3 (xong hành động / đóng mic)
```

**Nguyên tắc loại C:**

- Toàn bộ chuỗi vẫn là **một self-control** gắn cờ chờ từ lúc tool được gọi bằng giọng.
- Mini-mode pha 2 **không** được mở TTS AI chồng lên; không được để RX kẹt mức thoại.
- Timeout / hủy phải dọn state, không để robot kẹt giơ tay mãi.
- RNG / luật chơi nằm ở cloud (hoặc engine một chỗ); không để model “tự quyết” trúng/hụt bằng lời.

---

## 5. Kiểm thử tối thiểu trước khi coi xong

Copy từ mục 8 của `SELF_CONTROL_INTENT_RULES.md`, cộng thêm với loại C:

- [ ] Immediate on/off
- [ ] Resume on/off → đúng `xong hành động` hoặc mic đóng
- [ ] `master_volume` thấp: SFX pha 1 và pha 3 đều nhỏ theo
- [ ] Không có giọng AI chen lúc intent
- [ ] Timeout 10s pha 2: vẫn RNG 50/50 + FX đạn bay, rồi hit/miss bình thường; không kẹt state
- [ ] Xiaozhi và backend Direct AI cùng tool / cùng kết thúc

---

# Tính năng mẫu loại C: Giơ tay né đạn (Dodge Gun)

## Mục tiêu UX

1. User kêu kiểu “giơ tay lên / đừng bắn / né đi”.
2. Robot **nâng tay (lift)** + **quay trái/phải nhẹ** (né).
3. User tạo **tiếng lớn** (giả tiếng súng).
4. **50/50** trúng / hụt:
   - **Trúng:** tức giận kiểu thua blackjack + hiệu ứng **vỡ màn hình**.
   - **Hụt:** “haha you miss” (engine/TTS hệ thống hoặc clip cố định) + hiệu ứng **đạn bay hụt**.
5. Toàn bộ SFX/anim theo **âm lượng hệ thống** và **Sau self-control** như docs.

## Tên đề xuất

| Mục | Đề xuất |
|-----|---------|
| Tool | `self.vector.dodge_gun` |
| Action id | `dodge_gun` |
| Intent pha 1 | `intent_dodge_gun_ready` (hoặc map sang behavior có sẵn lift+turn nếu chưa làm clip mới) |
| Intent pha 3a | `intent_dodge_gun_hit` |
| Intent pha 3b | `intent_dodge_gun_miss` |
| Công tắc :8080 | tùy chọn `Enable dodge gun` (giống các self-control khác) |

## Luồng chính (chi tiết)

```text
[1] User: “giơ tay lên / né đạn đi”
[2] Model → tool self.vector.dodge_gun
[3] Cloud gắn cờ self-control (giọng), restore RX hệ thống
[4] Engine: READY
      - Lift lên
      - Turn L/R nhẹ lặp hoặc ngắn (dodge idle)
      - Mic đóng trong anim sẵn sàng; sau READY xong vào pha chờ
[5] Cloud vào DodgeGunAwaitBang (timeout T = 10s)
      - Lắng ngưỡng âm thanh lớn (RMS / VAD spike), không STT hội thoại
      - Có thể giữ tư thế lift bằng behavior hold
[6] Kết thúc chờ khi: (a) phát hiện tiếng lớn, hoặc (b) hết 10s
      - Timeout cũng coi như “đã bắn” — không hủy, không miss cố định
      - Luôn có hiệu ứng viên đạn động bay qua mắt (cả hit lẫn miss)
[7] RNG 50/50 trong cloud (seed theo thời gian) — áp dụng cho cả bang thật và timeout
      HIT  → intent_dodge_gun_hit
            viên đạn bay qua + trúng: anim tức (reuse blackjack lose) + vỡ màn hình
      MISS → intent_dodge_gun_miss
            viên đạn bay qua (hụt) + câu “haha you miss” (engine TTS hoặc clip)
[8] Chờ tín hiệu hoàn thành đúng intent hit/miss
[9] Resume ON  → detect "xong hành động"
    Resume OFF → mic đóng đến wake
```

## Kiến trúc kỹ thuật (đề xuất)

### A. Cloud (`vic-cloudless`)

- Đăng ký tool trong `ToolDefs` + hint tiếng Việt/Anh trong system prompt.
- Handler: không trả “xong” ngay sau pha 1; chuyển state machine `DodgeGun`.
- **Phát hiện tiếng lớn:** tái sử dụng đường mic đã có (ví dụ mức RMS từ anim/stream, hoặc VAD spike trong cloud). Ngưỡng cấu hình được (tránh ồn quạt).
- RNG 50/50 server-side; log `hit|miss` để debug.
- Kết thúc: cùng helper immediate / resume như fireworks/weather.

### B. Engine (`victor`)

- Thêm entry `user_intent_map.json` cho ready / hit / miss.
- Behavior:
  - Ready: lift high + small body turns (có thể ghép anim dancebeat headliftbody left/right nhỏ hoặc behavior mới).
  - Hit: trigger gần **blackjack lose** + face effect shatter (anim/overlay mới hoặc reuse nếu đã có cracked face).
  - Miss: short dodge success / whoosh bullet SFX + speakable hoặc `SayText` engine ở mức hệ thống.
- Ghi completion signal đúng tag để cloud không nhầm với `silence`.

### C. Anim / assets

- Ưu tiên **reuse** clip: lift, turn nhỏ, frustrated/blackjack lose, SFX whoosh.
- Mới (nếu thiếu): face shatter (vài frame), bullet miss streak trên mắt, SFX gun-adjacent whoosh (không cần tiếng súng bản quyền).

### D. Biểu cảm mắt / FX trên OLED (chỉ mắt)

OLED Vector **chỉ hiện mắt** (thường ~184×96), không có miệng/khung mặt như mockup concept cũ.

**Bắt buộc khi intent hành động có mắt:** mắt vẽ bằng code (ProceduralFace live), đúng cỡ mắt gốc idle khoảng 65 px. FX là lớp riêng, ghép lên mắt. Lớp FX không mang bóng mắt cũ hay viền sáng của mắt cũ. Không bake màu mắt vào PNG rồi đè cả mặt. Cách tách, cách xuất GIF, và đường overlay trên robot: [`EYE_FX_SPLIT_PREVIEW.md`](EYE_FX_SPLIT_PREVIEW.md) mục 10.

Hai nguồn hình:

1. **ProceduralFace (đa số lúc chơi)** — mắt vẽ bằng code (hình đa giác + mí), **không** phải file PNG từng cảm xúc. Muốn “mắt tức / cười / né” thì chỉnh tham số procedural cùng timeline FX.
2. **Sprite / overlay FX** — súng, đạn, vòng, vỡ, weather, binary… PNG 184×96 chỉ chứa FX. Sprite sequence full-face kiểu pháo hoa chỉ dùng khi show thay cả mặt, không giữ mắt live.

Khi clip là nguyên một mặt, giống múa lân: đo hình chính trên mọi frame, scale đều cho hình đó nằm trọn trong 184×96, và để hình cách mọi mép ít nhất 1 px. Cùng một phép cho mọi frame. Preview GIF có viền ngoài, rồi mới ship sau khi user duyệt. Không cắt hình để mặt sát mép. Không kéo giãn. Chi tiết số đo của múa lân: [`voice-show-actions-lion-dance-2026-12-20.md`](voice-show-actions-lion-dance-2026-12-20.md) mục 3.2.

FX né đạn (mắt code + overlay):

| Pha | Mắt | Viên đạn |
|-----|-----|----------|
| READY | ProceduralFace live, đúng màu đang cài | Chưa có |
| BANG | Giữ / bắt đầu né theo pose clip | Overlay súng + đạn, không bật mic |
| MISS | ProceduralFace né theo pose từng frame | Đạn bay lệch trên lớp FX |
| HIT | Mắt live đoạn bay vào, rồi overlay nứt | Đạn giữa → vỡ kính trên mắt live |

Preview: `docs/assets/dodge-gun/code-eyes-preview/preview/`  
GIF duyệt chính là bản 3 cột `miss_eyes_fx_composite.gif` và `hit_eyes_fx_composite.gif`: trái là mắt, giữa là FX, phải là ghép. Kèm `miss_eyes_*.gif`, `miss_fx.gif`, `miss_composite_*.gif`, bản hit tương tự.  
Khi đạn tách khỏi mắt, cột giữa chỉ còn viên đạn. Còn bóng mắt hay viền sáng thì lớp FX chưa tách xong.

### D. Wired `:8080` (optional phase)

- Công tắc bật/tắt + help chip “Cách dùng”.
- Không gắn cờ self-control giọng khi bấm thử từ web (theo rules).

## Phá vỡ / rủi ro

| Rủi ro | Cách xử lý |
|--------|------------|
| Tiếng lớn nhầm (nói to, nhạc) | Ngưỡng RMS + cooldown sau READY; chỉ nhận spike ngắn |
| Kẹt giơ tay | Timeout 10s vẫn RNG 50/50 + FX đạn bay (không hủy im lặng) |
| AI nói chồng SFX | Immediate + cấm TTS trong AwaitBang / Hit / Miss |
| Volume nhảy to | `alsaRestoreSystemRX` trước mọi intent pha 1 và 3 |
| Hit/miss do model bịa | RNG chỉ trong cloud; model không được “tự kết luận” |

## Kế hoạch triển khai (phases)

### Phase 0 — Docs & skeleton (ngắn)

- [x] Playbook này + luồng chính
- [ ] Chốt tên tool / intent / timeout / hành vi timeout

### Phase 1 — Ready only (MVP cảm giác) ✅ 2026-12-19

- Tool / Vosk → `intent_play_hands_up` → `ag_voice_hands_up` (lift + turn nhẹ ~5s)
- SFX EMO: `wireos-sfx/hands_up/*.pcm`. `vic-anim` phát PCM (không qua cloud ALSA), chuẩn bị trước frame đầu, mở loa cùng frame, dừng khi hoạt cảnh hết. Gain phát `makeup=8.0` + limiter như múa lân, rồi theo `master_volume`.
- Phrases: `put your hands up` / `hands up` / `hand up` (+ VI trên AI)
- `:8080` news + tab Lệnh thoại đã cập nhật
- Chưa có bang / RNG hit-miss

### Phase 2 — Await bang + 50/50 ✅ 2026-12-19

- AwaitBang sau READY (`IntentDone` / fallback); mic **không** AI STT. `vic-anim` ghi cờ bang; cloud đọc cờ ngay (không Restore tinymix trước vòng chờ), đã preload FX + prepare dodge trong lúc chờ.
- Ngưỡng bang: RMS **≥ 2400** trên mic đã xử lý của `vic-anim`; timeout 5s vẫn RNG. Đèn `WorkingOnIt` nháy đến `hands_up_complete`.
- HIT: `hands_up_dodge.pcm` cùng frame FX đầu, rồi `hands_up_bang.pcm` cùng frame 60 lúc vỡ + mắt ProceduralFace live + overlay FX hit.
- MISS: chỉ `hands_up_dodge.pcm` cùng frame FX đầu + mắt ProceduralFace live né + overlay FX miss + SayText “Haha, you miss!”
- Độ lớn SFX: cùng `makeup=8.0` như múa lân. Chi tiết: `voice-show-actions-hands-up-2026-12-19.md` mục Âm thanh.

### Phase 3 — Polish FX

- Overlay mắt live đã lấy hue/sat đang cài, nên mắt đỏ ở lại đỏ. Còn lại: giữ lift lúc await, công tắc :8080, checklist test trên robot. Runtime overlay: [`EYE_FX_SPLIT_PREVIEW.md`](EYE_FX_SPLIT_PREVIEW.md) mục 10.

## Bẫy đã gặp — intent sau đừng lặp

Chi tiết log nằm ở `voice-show-actions-hands-up-2026-12-19.md`.

1. **Đừng phát clip intent bằng hàng đợi TTS 1.5s.** Clip dài hơn thế bị bỏ đầu, chỉ còn đuôi. Tai sẽ nghe thành một tiếng khác. File đúng vẫn có thể nghe sai.
2. **Đừng để lượt thoại vừa tắt gọi `StreamEnd` vô điều kiện.** SFX của intent có thể đã mở player mới. Lượt cũ phải chỉ đóng đúng thế hệ loa của nó.
3. **SFX intent không đi `tts_gain_pct` và không mở mức loa thoại.** Mở loa theo `master_volume`.
4. **Immediate không được phát TTS trước `tools/call`.** Xiaozhi hay nói vài chữ rồi mới gửi tool. Giữ audio đến khi biết lượt đó có phải hành động không.
5. **Lượt `xong hành động` không có stream giao intent.** Tool `self.vector.stop` trong lượt đó không được `AlsaCancel`. Cắt loa làm mic mở lại khi câu chưa hết.
6. **Flash OTA phải mang theo asset show.** Bản `3.0.1.700d` cài xong thì múa lân và Merry Christmas không có nhạc, không có hình. Copy tay lúc deploy không sống sót qua lần flash. Chi tiết: mục **Show intent trên OTA** bên dưới.

## Show intent trên OTA

Sự cố 2026-12-25, robot `3.0.1.700d`: gọi múa lân hoặc Merry Christmas thì intent khớp, nhưng không có nhạc, không có mặt show.

Nguyên nhân đã đo trên robot và trên ảnh 700:

- `poky/victor/meta-anki/recipes/anki-robot/vic-cloudless.bb` chỉ cài `vic-*`, `lib*`, và `en-US`. Thư mục `anki/vic-cloudless/wireos-sfx/` không vào ảnh. Robot thiếu `christmas.pcm`, `lion_dance.pcm`, FX Noel, và pack hands-up. Log: `Christmas.AudioMissing`, `[LionDance] animation audio did not start`.
- Sprite múa lân bị lồng thêm một cấp: `spriteSequences/face_lion_dance/face_lion_dance/*.png`. Loader chỉ đọc file nằm ngay trong thư mục tên sequence. Tar lúc đó có prefix `face_lion_dance/`, còn `dependencies.py` lại unpack tar vào thư mục cùng tên, nên thành hai cấp.
- `resources/BUILD.in` chỉ lấy `sprites/**/*.png`. `definition.json` của múa lân không vào ảnh. Sequence này lặp frame trong `fileList`, nên thiếu file đó thì loader không dựng đúng timeline.

Đã sửa để lần build sau mang asset theo:

- Recipe `vic-cloudless.bb` copy `wireos-sfx` vào `cloudless/sfx` và `cloudless/wireos-sfx`.
- PNG và `definition.json` của lân nằm ngay trong `face_lion_dance/`. Tar chỉ chứa các file đó, không bọc thêm thư mục `face_lion_dance/`.
- `BUILD.in` lấy thêm `sprites/**/*.json`.

Sau khi flash một OTA mới, kiểm tra trên robot trước khi kết luận show hỏng:

```text
/anki/data/assets/cozmo_resources/cloudless/sfx/christmas/christmas.pcm
/anki/data/assets/cozmo_resources/cloudless/sfx/lion_dance/lion_dance.pcm
/anki/data/assets/cozmo_resources/cloudless/sfx/hands_up/hands_up_start.pcm
/anki/data/assets/cozmo_resources/assets/sprites/spriteSequences/face_lion_dance/definition.json
/anki/data/assets/cozmo_resources/assets/sprites/spriteSequences/face_lion_dance/face_lion_dance_0000.png
```

`definition.json` và PNG phải nằm cùng cấp. Nếu còn thư mục con `face_lion_dance/face_lion_dance/`, anim ghi `Adding FaceAnimationKeyFrame frame 0 failed` rồi `Failed to define animation 'anim_voice_lion_dance_01'`.

Chỉ tăng số version trên ảnh cũ thì show vẫn thiếu. Build OTA phải chạy lại victor assets và recipe `vic-cloudless`.

## Đã chốt

1. **Timeout 10s:** vẫn tự “bắn” — RNG **50/50 trúng/hụt** giống khi có tiếng lớn; luôn có **hiệu ứng viên đạn động bay qua** (hit và miss đều có; miss = bay hụt, hit = bay rồi trúng + vỡ màn).
2. **Câu miss:** đề xuất giữ **engine SayText / clip trong intent miss** (“Haha, you miss!”), không AI giữa pha — chưa phản đối thì làm vậy.
3. **Công tắc :8080:** Phase 3.

---

## Liên kết

- Quy tắc mic / volume / resume: [`SELF_CONTROL_INTENT_RULES.md`](SELF_CONTROL_INTENT_RULES.md)
- Port EMO → Vector (hybrid mắt, audio, UI): [`EMO_TO_VECTOR_PORTING_PLAYBOOK.md`](EMO_TO_VECTOR_PORTING_PLAYBOOK.md)
- Hands Up Phase 1: [`voice-show-actions-hands-up-2026-12-19.md`](voice-show-actions-hands-up-2026-12-19.md)
- Múa lân 30s: [`voice-show-actions-lion-dance-2026-12-20.md`](voice-show-actions-lion-dance-2026-12-20.md). Mặt cách mép 1 px và giữ màu gốc, không tô theo hue mắt. Nhạc do `vic-anim` phát và dừng cùng `anim_voice_lion_dance_01`, gain phát `makeup=8.0` (cùng hands-up) rồi theo `master_volume`.
- Merry Christmas ~42s: [`voice-show-actions-christmas-song-2026-12-22.md`](voice-show-actions-christmas-song-2026-12-22.md). Hybrid như né đạn: ProceduralFace + FX vẽ lại. Overlay gửi thêm RGB để mắt đổi màu theo clip. Bảng từng frame: [`assets/christmas-song/frame-table.md`](assets/christmas-song/frame-table.md).
- Git submodule: [`GIT_SUBMODULE_WORKFLOW.md`](GIT_SUBMODULE_WORKFLOW.md)
