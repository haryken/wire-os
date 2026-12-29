# Voice show-actions — Hands Up (dodge-gun Phase 1)

**Ngày:** 2026-12-19, cập nhật audio 2026-12-21  
**Trạng thái:** đã deploy lên Vector-S8G5 ngày 2026-12-22. `vic-anim` md5 `2a5b2a8ebf7744a88abbdf2881a5cdce`, `vic-cloud` md5 `846274867274fa14032e96360e892dd6` (~14:58 robot): chặn bang giả từ ready SFX (mute 700ms + gate loa/~400ms quiet; backup RMS ≥5200). Trước đó (14:35) preselect + stage dodge trong READY. Makeup `8.0`. Chi tiết: mục **Âm thanh**.

**Mẫu:** giống Firetruck (`docs/voice-show-actions-firetruck-2026-08-01.md`)  
**Quy tắc port EMO (audio / hybrid mắt / UI):** [`EMO_TO_VECTOR_PORTING_PLAYBOOK.md`](EMO_TO_VECTOR_PORTING_PLAYBOOK.md)  
**Cloud intent:** `intent_play_hands_up`  
**MCP action ids:** `hands_up`, `dodge_gun` (alias)

Phase 1 = lift + turn + EMO start/stay.  
Phase 2 (2026-12-19) = **await bang** + RNG 50/50 + OLED mắt live + FX overlay + bang/dodge SFX.

**Mắt:** intent này đụng OLED nên mắt do ProceduralFace live vẽ, đúng hue/sat đang cài. FX súng/đạn/vỡ là lớp riêng, pixel đen trong suốt, ghép lên mắt đó. Lớp FX không mang bóng mắt EMO hay viền sáng của mắt cũ. Preview 3 cột mắt | FX | ghép: `docs/assets/dodge-gun/code-eyes-preview/preview/miss_eyes_fx_composite.gif` và `hit_eyes_fx_composite.gif`. Cách tách, cách overlay trên robot, và cách deploy: [`EYE_FX_SPLIT_PREVIEW.md`](EYE_FX_SPLIT_PREVIEW.md) mục 10.

## Luồng

```
Vosk / Xiaozhi “giơ tay lên” → hands_up
        ↓
intent_play_hands_up
        ↓
READY anim (~5s) + start/stay do vic-anim mở cùng frame đầu → IntentDone
        ↓
Phase 2: mic Xiaozhi vẫn đóng. vic-anim nghe spike RMS thụ động và ghi cờ bang.
        Cloud chỉ đọc cờ đó; không gọi tinymix Restore trước vòng chờ.
        Trong lúc chờ, cloud đã preload FX và chuẩn bị dodge.pcm.
        Bang xong → start loa dodge + FX ngay. Timeout 5s vẫn “bắn”.
        đèn WorkingOnIt nháy từ lúc intent tới khi hết bang + FX + hạ tay
        ↓
RNG 50/50
  HIT  → dodge.pcm cùng frame FX đầu, frame 60 bang.pcm cùng frame vỡ + mắt ProceduralFace live
  MISS → dodge.pcm cùng frame FX đầu + mắt ProceduralFace live né + “Haha, you miss!”
        ↓
detect “xong hành động” (nếu self_control_resume)
```

## Ngưỡng “tiếng súng” (bang)

Đơn vị = **RMS s16** (cùng scale với log VAD `peak=` trên robot).

| Mức | RMS (ước lượng từ .45) |
|-----|-------------------------|
| Phòng yên | ~200–400 |
| Nói chuyện | ~1500–4000 |
| **Bang / vỗ / “bằng” gần mic** | spike ngắn **≥ 2400** trên PCM đã xử lý của `vic-anim` |

`vic-anim` đo RMS từng chunk 10ms khi còn `/run/vic-cloud/dodge-gun-await-bang`. Ngưỡng cố định **2400**, **1 chunk** là đủ. Hai chunk từng bỏ lỡ một tiếng “bằng” ngắn: lần 16:27 max trong lúc chờ là 2782 nhưng file bang không được ghi, cloud hết 5s rồi mới chạy hiệu ứng. Không dùng `floor×6`. Trên .45 ngày 2026-12-19, clip bang làm mic đã xử lý lên khoảng 3700–4100, nhưng `floor×6` leo tới **6057**, nên spike không được tính và lần chờ nào cũng hết 10s với `peak=0`.

**Bug 2026-12-22:** ready SFX (makeup 8) bleed vào mic ≥ 2400 ngay sau READY → cloud tưởng đã “bằng” và chạy FX/SFX lần nữa dù user chưa nói. Fix: `vic-anim` **không** ghi bang khi loa đang phát + ~400ms sau khi loa tắt; `vic-cloud` mute **700ms** / khi còn hands-up PCM, và backup RMS chỉ chấp nhận ≥ **5200** (không còn dùng 2400 cho backup). Hết 5s → vẫn RNG như đã bắn. Log `animMax=` từ `/run/vic-cloud/dodge-gun-rms` (`gated=` / `quiet=`). Bang thật: `PRINT_NAMED_WARNING` `MicDataProcessor.DodgeGunBang`.

Đèn lưng: `WorkingOnIt` là hiệu ứng nháy của intent. Engine tắt nó khi anim READY xong, trong khi vòng né đạn còn chờ bang, chạy FX, rồi hạ tay. `vic-anim` giữ `WorkingOnIt` khi còn `/run/vic-cloud/hands-up-round`, và tắt khi cờ đó mất lúc `hands_up_complete`.

Nói thường thường **không** đủ; cần **vỗ tay / đập bàn / “bằng!” to** gần robot.

## Deploy checklist (đủ bước — đừng hot-patch sót)

Ưu tiên **scp từng artifact** khi iterate feature. Full `vic-cloudless/deploy.sh` chậm (~70 MB `en-US`/Vosk) và hay kéo theo restart stack.

### A. Build `vic-cloud` đúng toolchain

| Bắt buộc | Chi tiết |
|----------|----------|
| Go **1.24.x** (vd. `~/.anki/go/dist/1.24.4`) | Go **1.26** → binary ARM **segfault** lúc start trên robot (**VERIFIED** .45 2026-12-18). `make vic-cloud` dùng `go` trên `PATH`; máy này mặc định Go 1.26 nên phải `export PATH="$HOME/.anki/go/dist/1.24.4/go/bin:$PATH"` rồi kiểm tra `strings build/vic-cloud \| grep -m1 go1.24.4` (**VERIFIED** 2026-12-20) |
| Tags / rpath | `-tags nolibopusfile,vicos` + `-r /anki/lib` như Makefile |
| Cùng lúc | `build/libvosk.so` (+ opus libs nếu có) → `/anki/lib/` |

### B. Cloudless artifacts trên robot

```text
/anki/bin/vic-cloud
/anki/bin/xiaozhi-play              # ELF ARM từ extra/xiaozhi-play — BẮT BUỘC
/anki/bin/xiaozhi-play-bridge.sh
/anki/lib/libvosk.so (+ deps)
/anki/data/assets/cozmo_resources/cloudless/sfx/hands_up/*.pcm
/anki/data/assets/cozmo_resources/cloudless/sfx/hands_up/live_fx/miss/*.png
/anki/data/assets/cozmo_resources/cloudless/sfx/hands_up/live_fx/hit/*.png
/anki/data/assets/cozmo_resources/cloudless/sfx/hands_up/live_fx/miss_pose.json
/anki/data/assets/cozmo_resources/cloudless/sfx/hands_up/live_fx/hit_pose.json
/anki/bin/vic-anim   # bản có overlay; thiếu bản này thì FX-only sẽ đè mất mắt. Build fail thì file local vẫn là bản cũ — xem `EYE_FX_SPLIT_PREVIEW.md` mục 10.8.1
/anki/data/assets/cozmo_resources/cloudless/en-US/en-US.json   # có intent_play_hands_up
```

**Gap đã gặp:** `deploy.sh` trước đây chỉ đẩy **bridge**, không đẩy `xiaozhi-play`. Robot thiếu binary → ALSA fallback `tinyplay` (không hỗ trợ `-n`) → SFX Hands Up / TTS dễ im. Đã vá `deploy.sh` (2026-12-19).  
**Không** `ln -s tinyplay /anki/bin/xiaozhi-play`.

### C. Victor anim / intent

```text
…/assets/animations/anim_voice_hands_up_01.json
…/assets/animationGroups/VoiceActions/ag_voice_hands_up.json   # nằm trong VoiceActions/
…/assets/anim_manifest.json     # name=anim_voice_hands_up_01 (không phải animationManifest.json)
…/config/engine/behaviorComponent/user_intent_map.json
    # simple_voice_responses ← cloud_intent intent_play_hands_up
…/config/engine/animations/anim_voice_hands_up_01.json   # nếu tree robot dùng bản config/
```

### D. Wired UI

```text
/etc/wired/webroot/index.html + js/i18n.js
  → news.handsup_* + voice lists (AI + Vosk)
```

### E. Restart / verify (sau hot-deploy)

1. `systemctl is-active vic-cloud vic-engine vic-anim anki-robot.target`  
2. Nếu chỉ `restart vic-cloud`: đợi log `Listening on Port: 443` (có thể cần `restart vic-switchboard` trước nếu socket EPERM).  
3. Engine có thể inactive sau restart anim → `systemctl start anki-robot.target`.  
4. Smoke (không cần mic):
   - `list_animations` có `anim_voice_hands_up_01`
   - gRPC `PlayAnimation` → `BEHAVIOR_COMPLETE_STATE` (~5s lift+turn)
   - hoặc wake + nói **put your hands up** / **giơ tay lên** → log `[HandsUp]` + intent
5. **AppIntent** `intent_play_hands_up` → **không match** (chỉ có `cloud_intent` / simple_voice). Đừng dùng SDK AppIntent để smoke path voice.

## Vosk phrases

- put your hands up
- put your hand up
- hands up
- hand up
- hands up bang
- (AI also): giơ tay lên, né đạn

## SFX files (16 kHz mono s16le)

| File | Source EMO |
|------|------------|
| `hands_up_start.pcm` | `gesture_gun_don't_move_start_000.wav` |
| `hands_up_stay.pcm` | `gesture_gun_stay1_000.wav` |
| `hands_up_bang.pcm` | `gesture_gun_000.wav` (Phase 2) |
| `hands_up_dodge.pcm` | `gesture_gun_dodge1_000.wav` (Phase 2) |

`vic-anim` đọc PCM từ `cloudless/sfx/hands_up` (ưu tiên), rồi `wireos-sfx/hands_up`. Cloud không phát các file này trên ALSA. Flash OTA cũng phải mang pack này theo: bản `3.0.1.700d` không cài `wireos-sfx`, nên show mất tiếng sau khi cài ảnh. Kiểm tra file trên robot theo mục **Show intent trên OTA** trong [`ACTION_SELF_CONTROL_PLAYBOOK.md`](ACTION_SELF_CONTROL_PLAYBOOK.md).

## Âm thanh — cơ chế và độ lớn

Code: `anki/victor/animProcess/src/cozmoAnim/animation/handsUpAudio.cpp` + cloud `hands_up_sfx.go` / `dodge_gun.go`.

### Ai phát tiếng

| Clip | Ai chuẩn bị / phát | Khớp với |
|------|--------------------|----------|
| `hands_up_start` + `hands_up_stay` | `vic-anim` lúc init / start `anim_voice_hands_up_01` | Frame đầu animation giơ tay |
| `hands_up_dodge` | `vic-anim` theo request từ cloud; cloud chỉ ghi `/run/vic-cloud/hands-up-audio-req` | Frame FX đầu |
| `hands_up_bang` | cùng đường request | Frame vỡ (hit, frame 60) |

Cloud **không** `StreamStart` / ALSA phát các clip trên. Cloud chỉ đánh dấu round, đọc cờ bang từ anim, RNG hit/miss, gửi FX OLED, và xin `vic-anim` prepare/start/stop clip.

### Đồng bộ hình–tiếng (giống múa lân)

- Scale PCM, trả RX, ghi file phát lúc **prepare**, trước frame đầu.
- Frame / animation chỉ chạy sau khi `xiaozhi-play` đã chạy (`HandsUp.AudioStart`).
- Animation hoặc FX hết / bị cắt → `HandsUp.AudioStop`, clip dừng.
- Clip ready ghép dài 6s, animation dài 5s → phần cuối stay cắt cùng animation.

### Bang → FX phải nhanh

Lần đo 14:24: anim ghi bang `14:24:30.181`, FX + loa dodge `14:24:31.932` → trễ **~1.75s**. Không phải RNG. Cloud còn chờ `prepare` dodge (scale + tinymix) mới xong sau READY.

Cách làm lại:

- Lúc intent start: **chọn sẵn** hit/miss (`preselected hit=`), preload FX, sau ~1.2s **chuẩn bị** `hands_up_dodge.pcm` lên `hands_up_next.pcm` trong lúc READY còn phát.
- `StopHandsUpReadyAudio` **giữ** file dodge đã stage, không xóa cùng clip ready.
- Bang xong: dùng hit/miss đã chọn, `kick` loa dodge **không chờ**, gửi FX ngay. Log `FX start kind=… after …ms`.
- `vic-anim` nghe mic, ghi `/run/vic-cloud/dodge-gun-bang` khi RMS ≥ 2400. Cloud chỉ đọc cờ; không Restore tinymix trước vòng chờ.

### Độ lớn — cùng mức múa lân

Tiếng giơ tay / né đạn và tiếng múa lân dùng **cùng** gain phát, chỉnh một lần cho cả hai.

- Nhân gain phát **`makeup=8.0`** (đã nâng từ 6.0), rồi qua limiter (ceiling 0.95×32767, release 0.08), rồi vẫn nhân đường cong `master_volume` (Low −19 dB … High 1.0). Mute thì không phát trên loa trong. Khi `/tmp/wire-bt-route` là `1`, tiếng giơ tay, né và bắn vẫn phát sang loa Bluetooth ở mức Medium.
- Log: `HandsUp.AudioReady` / `LionDance.AudioStart` với `master_volume=… scale=… makeup=8.00`.
- Medium `scale=0.282` × makeup 8.0 ≈ mức Medium cao hơn file gốc khoảng 7 dB. `kHandsUpMakeupGain` và `kLionMakeupGain` phải giữ bằng nhau.
- Không dùng `tts_gain_pct` / mức loa thoại.

## Vì sao lần deploy .45 “lâu”

Không phải copy file chậm — lần đầu **thiếu / sai vài bước** rồi sửa vòng quanh:

1. Build Go 1.26 → crash → rebuild 1.24.4  
2. Thiếu / lệch libs → thêm `libvosk`  
3. Restart dịch vụ lệch thứ tự (engine down, gateway :443 chậm)  
4. Thiếu `xiaozhi-play` thật  
5. Smoke nhầm AppIntent thay vì cloud intent / PlayAnimation  
6. Voice remote không verify được (loa PC không vào mic)

→ Lần sau: làm đủ checklist A–E ở trên, tránh full `deploy.sh` nếu chỉ thêm 1 show.

## Phase 2 assets trên robot

```text
cloudless/sfx/hands_up/hands_up_{bang,dodge}.pcm
cloudless/sfx/hands_up/live_fx/miss/000.png … 089.png
cloudless/sfx/hands_up/live_fx/hit/000.png … 129.png
cloudless/sfx/hands_up/live_fx/miss_pose.json
cloudless/sfx/hands_up/live_fx/hit_pose.json
```

Nguồn pack: `anki/vic-cloudless/wireos-sfx/hands_up/live_fx/`. PNG trong đó là lớp FX đã tách, nền đen, không có mắt. Pose đi cùng số frame.

`hands_up_face.go` tạo `/run/vic-cloud/face-fx-overlay`, ghi pose từng frame, và gửi RGB565 của FX. `vic-anim` vẽ ProceduralFace live rồi dán pixel FX khác 0 lên trên. Hết clip thì xóa cờ và vẽ lại mắt live.

Pack `hybrid/hit_teal` và `hybrid/miss_teal` là đường cũ: mắt đã nướng vào PNG, `DisplayFaceImageRGB` thay cả mặt. Đường phát hiện tại không đọc pack đó. `deploy.sh` xóa `cloudless` và không tự chép `live_fx`, nên phải rsync pack sau khi deploy cloudless. Lệnh copy, log cần thấy, và checklist mắt đỏ: [`EYE_FX_SPLIT_PREVIEW.md`](EYE_FX_SPLIT_PREVIEW.md) mục 10.8–10.10.

Code: `internal/xiaozhi/dodge_gun.go`, `hands_up_face.go`, hooks `cloud/dodge_gun_hooks.go`, overlay trong `anki/victor/animProcess/src/cozmoAnim/animation/animationStreamer.cpp`.

## Phase 3+

Polish: mắt đỏ theo hue, công tắc :8080, giữ lift trong lúc await — xem `ACTION_SELF_CONTROL_PLAYBOOK.md`.

## Lỗi âm thanh và câu nói trên .45 (2026-12-19)

File PCM không bị đổi chỗ. Đối chiếu với nguồn EMO:

| File trên robot | Nguồn đúng | Không phải |
|-----------------|------------|------------|
| `hands_up_dodge.pcm` | `gesture_gun_dodge1` — đạn bay / hụt | tiếng vỡ kính |
| `hands_up_bang.pcm` | `gesture_gun_000` — vỡ kính, chỉ phát khi trúng ở frame 60 | tiếng hụt |

Log miss ngày 2026-12-19 vẫn ghi `playing hands_up_dodge.pcm (192000 bytes)` và `FX miss`. Tai nghe thành tiếng vỡ vì clip bị cắt, không phải vì gắn nhầm file.

### 1. Clip dài hơn 1.5s chỉ còn đoạn đuôi

`playOneShotPCM16k` đẩy cả clip vào ALSA smooth. Hàng đợi thoại bị chặn ở `alsaSmoothMaxSoftBytes` = 48000 byte (~1.5s). Khi vượt, pump **bỏ phần đầu** và giữ đuôi.

Bằng chứng miss 16:08:23–16:08:26 PST:

- clip 6.0s, 192000 byte
- `player started ... queue≤1500ms`
- `smooth prefill start 48640B (1520ms)`
- `tinyplay finished` sau khoảng 2s

Đuôi `hands_up_dodge.pcm` còn một đỉnh ngắn, không còn tiếng đạn bay. Đuôi `hands_up_bang.pcm` cũng mất cú vỡ ở khoảng 0.4s. Cùng lỗi với `hands_up_start` + `hands_up_stay` (6.0s).

Cách làm lại: clip intent dùng hàng đợi đủ dài cho cả file, không dùng trần 1.5s của TTS. Không đổ cả câu thoại đã giữ vào một lần; TTS vẫn phải đưa gần realtime.

### 2. Lượt thoại kết thúc thì cắt luôn SFX vừa mở

Immediate mode hủy loa khi tool khớp, rồi `MaybePlayHandsUpSFX` mở player mới. Lượt xác nhận bị tắt tiếng vẫn chạy `endStreamFlush` → `StreamEnd`. `StreamEnd` đóng **player đang mở**, không kiểm tra player đó có thuộc lượt thoại hay không.

Log 16:08:13–16:08:15:

- `[HandsUp] playing EMO SFX (192000 bytes, ~6.0s)`
- `player started`
- `smooth prefill start 16000B (500ms)` — stream bị đóng sớm
- `tinyplay finished`
- `[HandsUp] play SFX: alsa not started`

Cách làm lại: mỗi lần mở ALSA tăng số thế hệ. Lượt thoại chỉ `StreamEnd` đúng thế hệ của nó. SFX đã chiếm loa thì lượt cũ bỏ qua.

Sau lần test 16:19, clip hụt đã phát đủ `hands_up_dodge.pcm` khoảng 6s. Hash trên robot khớp file nguồn. Tiếng vẫn lệch hoạt cảnh: FX bắt đầu 16:19:43, loa mở 16:19:44, prefill TTS 960ms làm tiếng ra muộn hơn nữa, và frame gửi chậm thì hoạt cảnh dài hơn clip. Frame FX đầu là PNG nền đen; nếu `vic-anim` nhận frame đó trước cờ overlay thì nó `SetFaceImage` cả mặt, mắt biến mất, rồi overlay mới trả mắt lại.

### 3. SFX đi nhầm mức thoại

Cùng log còn `chat RX want=84 got=84 tts_gain=10%` trong lúc phát SFX. `StreamAppend` nhân `tts_gain_pct` cho mọi PCM, và `alsaStart` mở mức loa thoại. Âm intent phải theo `master_volume`, không theo gain thoại. Clip intent mở loa hệ thống và không nhân gain thoại. Pump không được ghim lại mức thoại trong lúc clip đó đang phát.

### 4. Immediate vẫn lọt vài chữ xác nhận

Xiaozhi gửi TTS **trước** `tools/call`. Code chỉ tắt tiếng khi tool đã khớp. Log 16:08:05–16:08:12: robot nói `Được rồi, để mình giơ tay lên cho!`, rồi mới `intent_play_hands_up`, rồi mới cắt.

Cách làm lại lúc đó đã giữ mọi lượt nói khi `self_control_immediate` bật, rồi mới phát nếu không có tool. Log 16:34 cho thấy câu `Alo alo xin chào` đã nhận đủ audio lúc 16:34:44, loa chỉ mở sau `playing held reply`. Câu dài hơn chờ hết TTS, nên trễ 7–15 giây.

Cách làm lại tiếp: chỉ giữ audio khi `tools/call` đang chạy. Không có tool, hoặc tool chỉ lấy thông tin và đã trả về, thì phát ngay như hội thoại thường. Tool trả intent hành động thì bỏ phần giữ và cắt loa. Lượt detect `xong hành động` không giữ, vì câu đó phải được nói. Nếu Xiaozhi gửi TTS trước khi `tools/call` bắt đầu, đoạn đầu có thể phát rồi bị cắt khi hành động khớp.

### 5. `xong hành động` bị `self.vector.stop` cắt ngang rồi mở mic

Log 16:08:33–16:08:42:

- detect `xong hành động`
- AI đang nói `Được rồi, mình sẽ dừng hành động lại đây!`
- model gọi `self.vector.stop` → `intent_imperative_quiet`
- `immediate self-control has no stream yet`
- loa đã bị `AlsaCancel` **trước** khi biết là không có stream
- `pcmBytes=88320` nhưng player đã tắt, `WaitPlaybackIdle` thấy loa rảnh, mic mở lại khi câu chưa hết

Cách làm lại: không có stream giao intent thì không hủy loa và không tắt tiếng. Câu kết thúc phải phát hết rồi mic mới mở. Lượt detect xong thì xóa tool đang chờ, không chạy `stop` sau câu đó.

Các lần sau model không gọi `stop` thì câu kết thúc đã phát hết (16:09, 16:10). Lỗi phụ thuộc model, nên vẫn phải chặn ở phía robot.

Intent nhiều pha sau này: SFX của pha sau không dùng đường phát TTS, lượt `xong hành động` không được để tool `stop` cắt câu, và immediate không được phát chữ nào trước khi tool khớp.
