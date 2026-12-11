# Kế hoạch tối ưu độ trễ Gemini Live trên WireOS (tách riêng khỏi Xiaozhi)

Mục tiêu: giảm độ trễ từ lúc người dùng dứt câu đến lúc Vector phát âm thanh cho **Gemini Live** (và chuẩn bị sẵn đường phát riêng cho các Direct AI khác), **tuyệt đối không đụng vào luồng Xiaozhi** (`turn.go` và đường gọi mặc định của `playback.go`).

---

## Nguyên tắc tách kiến trúc

- **Không nhân đôi `alsa_player.go`** vì Vector chỉ có 1 thiết bị ALSA (`hw:0,1` / MultiMedia2), 1 FIFO `/run/vic-cloud/xiaozhi_alsa.fifo` và 1 hàm `AlsaCancel()` dùng chung cho barge-in / chạm đầu / camera.
- **Giữ `alsa_player.go` làm driver phần cứng duy nhất**, chỉ thêm 1 hàm nội bộ `alsaStartWithPrefill(prefillBytes int, prefillWait time.Duration)`. Hàm `alsaStart()` cũ giữ nguyên mặc định (`30720 B`, `3 s`) cho Xiaozhi.
- **Tạo file riêng `oai_playback.go`** trong `anki/vic-cloudless/internal/xiaozhi/` để quản lý toàn bộ đường phát audio và tham số prefill cho Direct AI (Gemini / OpenAI / Grok / Qwen), tách hẳn khỏi luồng Xiaozhi.

---

## Phạm vi thay đổi

| # | Thay đổi | File | Ảnh hưởng Xiaozhi? |
|---|---|---|---|
| 1 | Model mặc định `gemini-4-live` | `oai_config.go`, `wired/webroot/index.html` | Không |
| 2 | `glEndOfSpeech` = 550 ms | `oai_gemini_live.go` | Không |
| 3 | `glPreRollBytes` ~0,8 s | `oai_gemini_live.go` | Không |
| 4 | Thêm `alsaStartWithPrefill` (chỉ mở tham số, giữ nguyên mặc định) | `alsa_player.go` | Không |
| 5 | Tách file phát audio riêng cho Direct AI (`oai_playback.go`) | `oai_playback.go` (mới), `oai_session.go`, `oai_gemini_live.go` | Không |

---

## 1. Model `gemini-4-live`

- `anki/vic-cloudless/internal/xiaozhi/oai_config.go` (khoảng dòng 94):
  - Đổi mặc định `GeminiLiveModel` thành `"gemini-4-live"`.
- `anki/wired/webroot/index.html` (khoảng dòng 1388–1396):
  - Thêm `<option value="gemini-4-live">gemini-4-live (nhanh nhất)</option>` lên đầu `<select id="glModel">`.
  - Cập nhật `gl.model_help`.
- `anki/vic-cloudless/internal/xiaozhi/oai_gemini_live.go`:
  - Kiểm tra `glThinkingOff(...)`: không gửi `thinkingConfig` cho `gemini-4-live` (chỉ gửi cho dòng 2.5).

---

## 2. `glEndOfSpeech` riêng cho Gemini Live

- `anki/vic-cloudless/internal/xiaozhi/oai_gemini_live.go`:
  - Thêm hằng số riêng:
    ```go
    glEndOfSpeech = 550 * time.Millisecond // 500–600 ms; không nên < 450 ms kẻo cắt ngang khi lấy hơi
    ```
  - Dòng ~462: đổi `oaiCapture(ctx, up, audio, plEndOfSpeech)` thành:
    ```go
    oaiCapture(ctx, up, audio, glEndOfSpeech)
    ```
- Không sửa `plEndOfSpeech` (800 ms) trong `oai_pipeline.go`.

---

## 3. Preroll mic riêng cho Gemini Live

- `anki/vic-cloudless/internal/xiaozhi/oai_gemini_live.go` (dòng ~35):
  ```go
  glPreRollBytes = 16000 * 2 * 8 / 10 // ~0.8 s (25,600 bytes)
  ```

---

## 4. Mở tham số prefill trong `alsa_player.go` (không đổi hành vi cũ)

- `anki/vic-cloudless/internal/xiaozhi/alsa_player.go`:
  - Giữ nguyên hằng số mặc định:
    ```go
    alsaSmoothPrefillBytes = 30720 // ~960 ms — Xiaozhi giữ nguyên
    alsaSmoothPrefillWait  = 3 * time.Second
    ```
  - Tách `alsaStart()` thành:
    ```go
    func alsaStart() error {
        return alsaStartWithPrefill(alsaSmoothPrefillBytes, alsaSmoothPrefillWait)
    }

    func alsaStartWithPrefill(prefillBytes int, prefillWait time.Duration) error {
        if prefillBytes <= 0 {
            prefillBytes = alsaSmoothPrefillBytes
        }
        if prefillWait <= 0 {
            prefillWait = alsaSmoothPrefillWait
        }
        ...
    }
    ```
  - Truyền `prefillBytes` và `prefillWait` vào `alsaPump(...)` thay vì đọc trực tiếp 2 hằng số toàn cục trong vòng `ready := len(soft) >= prefillBytes || ...` và dòng log ở dòng ~405, ~507.
  - **Không sửa `turn.go` và không sửa `ArmStreamWithSilencePrime()` của Xiaozhi.**

---

## 5. Tạo file riêng `oai_playback.go` cho Direct AI

- Tạo mới `anki/vic-cloudless/internal/xiaozhi/oai_playback.go`:
  - Khai báo profile prefill riêng cho Direct AI (dễ chỉnh sau này mà không đụng Xiaozhi):
    ```go
    const (
        oaiGeminiPrefillBytes = 8192 // ~256 ms (4 ALSA periods); có thể thử 6144 (~192 ms)
        oaiGeminiPrefillWait  = 800 * time.Millisecond
    )
    ```
  - Viết hàm `oaiArmStream(prefillBytes int, prefillWait time.Duration) (int, error)`:
    - Khi `UseAlsaPlayback()` bật: gọi `alsaStartWithPrefill(prefillBytes, prefillWait)` (giống logic arm ALSA trong `ArmStreamWithSilencePrime`, có reset flags + giữ silence prime khi `!alsaSmoothMode.Load()`).
    - Khi tắt ALSA: fallback về `ArmStreamWithSilencePrime()`.
  - (Tùy chọn) Di chuyển struct `oaiSpeaker` từ `oai_session.go` sang `oai_playback.go` để toàn bộ logic loa của Direct AI nằm gọn trong 1 file.
- `anki/vic-cloudless/internal/xiaozhi/oai_session.go`:
  - Thêm `prefillBytes int` và `prefillWait time.Duration` vào `oaiSpeaker`; trong `write(...)` gọi `oaiArmStream(s.prefillBytes, s.prefillWait)`.
- `anki/vic-cloudless/internal/xiaozhi/oai_gemini_live.go`:
  - Trong `runGeminiLiveTurn`, gán:
    ```go
    st.speaker.prefillBytes = oaiGeminiPrefillBytes
    st.speaker.prefillWait = oaiGeminiPrefillWait
    ```
  - OpenAI / Grok / Qwen / Pipeline để giá trị `0` (dùng mặc định 30720 B cho đến khi muốn tinh chỉnh riêng trong `oai_playback.go`).

---

## 6. Cập nhật nhãn UI chọn model (ghi chú nhanh nhất / rẻ nhất)

Trong `anki/wired/webroot/index.html`, gắn nhãn trực tiếp vào từng `<option>` (giữ nguyên `value`, chỉ đổi text hiển thị) để người dùng nhìn là biết ngay model nào nhanh nhất / rẻ nhất:

- **Gemini Live (`#glModel`, dòng ~1388):**
  - `gemini-4-live` → `gemini-4-live — nhanh nhất`
  - `gemini-3.8-live` → `gemini-3.8-live — nhanh, ổn định`
  - `gemini-2.5-flash-native-audio-latest` → `gemini-2.5-flash-native-audio-latest — rẻ nhất / miễn phí (chậm hơn)`
- **OpenAI Realtime (`#oaiRtModel`, dòng ~1482):**
  - `gpt-realtime-mini` → `gpt-realtime-mini — nhanh nhất, rẻ nhất`
  - `gpt-realtime` → `gpt-realtime — chất lượng cao hơn (đắt hơn)`
- **Qwen Live (`#qwModel`, dòng ~1444):**
  - `qwen-audio-3.1-realtime-flash` → `qwen-audio-3.1-realtime-flash — nhanh nhất, rẻ nhất`
  - `qwen-audio-3.1-realtime-plus` → `qwen-audio-3.1-realtime-plus — chất lượng cao hơn (đắt hơn)`
  - `qwen-audio-3.0-realtime-flash` → `qwen-audio-3.0-realtime-flash — bản cũ (rẻ, nhanh)`
- **Grok Voice (`#gkModel`, dòng ~1414):**
  - `grok-voice-latest` → `grok-voice-latest — mặc định (realtime, ~0.08 USD/phút)`
- **Pipeline — STT (dòng ~1520):**
  - `whisper-large-v3-turbo` (Groq) → `whisper-large-v3-turbo — nhanh nhất, rẻ nhất / miễn phí`
  - `gpt-4o-mini-transcribe` → `gpt-4o-mini-transcribe — nhanh, rẻ`
- **Pipeline — LLM (dòng ~1555):**
  - `gemini-3.5-flash-lite` → `gemini-3.5-flash-lite — nhanh nhất, rẻ nhất / miễn phí`
  - `gpt-4o-mini` → `gpt-4o-mini — nhanh, rẻ`
- **Pipeline — TTS (dòng ~1619, ~1633):**
  - `gemini-3.8-flash-tts` → `gemini-3.8-flash-tts — nhanh nhất`
  - `gemini-2.5-flash-preview-tts` → `gemini-2.5-flash-preview-tts — rẻ / miễn phí`
  - `gpt-4o-mini-tts` → `gpt-4o-mini-tts — nhanh, rẻ`
  - `gpt-4o-tts` → `gpt-4o-tts — chất lượng cao hơn`

*Lưu ý:* Nếu web có nút "Tải danh sách" (`oaiLoadModels` trong `wired/webroot/js/openai.js`) ghi đè `<option>`, cần giữ hoặc gắn lại nhãn tương ứng cho các model quen thuộc sau khi tải danh sách từ API.

---

## 7. (Tùy chọn) Pre-warm WebSocket Gemini

`glEnsure` đã tái sử dụng socket giữa các lượt. Nếu muốn lượt đầu tiên sau khi boot hoặc đổi cấu hình cũng tức thì, gọi `glEnsure` ngầm khi lưu cấu hình Gemini Live. Không liên quan Xiaozhi.

---

## 8. Kiểm tra

1. Chạy unit test:
   ```bash
   go test ./internal/xiaozhi/...
   ```
2. **Hồi quy Xiaozhi (bắt buộc):**
   - Chạy một lượt TTS Xiaozhi thường.
   - Kiểm tra log `journalctl -u vic-cloud -f`: vẫn phải thấy `[Xiaozhi][ALSA] smooth prefill start 30720B (960ms)` và âm thanh mượt, không rè.
3. **Kiểm tra Gemini Live:**
   - Chọn `gemini-4-live` trên web UI.
   - Kiểm tra log:
     - `[Gemini][Live] session ready model=gemini-4-live ...`
     - `[Xiaozhi][ALSA] smooth prefill start 8192B (256ms)` (hoặc `6144B`)
     - `[Gemini][Live] playing +<X>ms` — mục tiêu `< 300ms` sau `activityEnd`.
   - Nghe thử câu dài và câu ngắn ("Ừ", "Có") xem có bị rè hoặc cắt đầu câu không.
4. **Kiểm tra barge-in / chạm đầu / camera:**
   - Xác nhận `AlsaCancel()` vẫn cắt tiếng ngay lập tức cho cả Xiaozhi và Gemini Live.

---

## 9. Kết quả thực tế: đã sửa gì so với code cũ

Phần này ghi lại những gì đã thực sự đổi trong code (ngày 2026-12-11), khác hoặc bổ sung so với kế hoạch ở trên.

### 9.1. So sánh code cũ và code hiện tại

| Hạng mục | Code cũ (trước plan) | Code hiện tại | File |
|---|---|---|---|
| Model Gemini Live mặc định | `gemini-3.8-live` | `gemini-4-live` | `oai_config.go`, `openai.js` |
| Chốt hết câu (local end-of-speech) | `plEndOfSpeech` = 800 ms | `glEndOfSpeech` = 550 ms | `oai_gemini_live.go` |
| Pre-roll mic trước khi VAD bật | 1,5 s (`16000*2*3/2`) | 0,8 s (`16000*2*8/10`) | `oai_gemini_live.go` |
| Đường mở loa cho Gemini | `ArmStreamWithSilencePrime()` (prime 0 ở chế độ smooth) | `oaiArmStream(prefill, wait)` → `alsaStartWithOpts(...)` | `oai_playback.go` (mới), `oai_session.go` |
| Prefill trước khi phát | 30720 B / 3 s (mặc định Xiaozhi) | 30720 B / 3 s (giữ như cũ, tách thành hằng số riêng `oaiGeminiPrefill*`) | `oai_playback.go` |
| Hàng đợi `soft` tối đa | 48000 B (~1,5 s) | **2 MB cho riêng Direct AI** (Xiaozhi vẫn 48000 B) | `alsa_player.go`, `oai_playback.go` |
| Đệm im lặng đầu lượt | 0 B (smooth) | 0 B (đã thử 256 ms rồi bỏ, xem 9.2) | `oai_playback.go` |
| Nhãn model trên dropdown | Chỉ tên model | Tên + nhãn (`nhanh nhất`, `rẻ nhất`...), áp dụng cả khi tải danh sách từ API | `openai.js`, `index.html`, `i18n.js` |

Xiaozhi TTS **không đổi**: `turn.go`, `ArmStreamWithSilencePrime()`, và giá trị mặc định của `alsaStart()` (30720 B, 3 s, 48000 B) giữ nguyên.

### 9.2. Khác với kế hoạch ban đầu

- **Prefill 8192 B (256 ms) không dùng.** Thử ở bản đầu thì Gemini bị giật rè vì tinyplay chỉ có vòng đệm phần cứng ~128 ms, đệm 256 ms không đủ cho jitter Wi-Fi. Log cho thấy `smooth prefill start 14400B (450ms)` và audio bị underrun. Quay lại 30720 B.
- **Đệm im lặng 256 ms ở đầu lượt đã thử rồi bỏ.** Đệm này nằm trong hàng đợi prefill nên ăn mất đệm audio thật (còn ~704 ms), và làm chữ đầu chậm thêm ~256 ms. Hằng số `oaiHeadPadBytes` hiện là `0` và có thể xóa sau khi xác nhận ổn định.
- **Tên hàm đổi:** kế hoạch ghi `alsaStartWithPrefill(prefillBytes, prefillWait)`, code thực tế là `alsaStartWithOpts(prefillBytes, prefillWait, maxSoftBytes)`. `alsaPump` nhận thêm tham số `maxSoftBytes`.
- **Hàng đợi 2 MB là bổ sung không có trong plan.** Nguyên nhân: log `smooth prefill start 48384B` cho thấy hàng đợi 48 KB bị vượt, đoạn `soft = soft[overflow:]` cắt mất byte đầu, nên mất chữ đầu câu ("Hai con vịt..." → "con vịt...").
- **Chưa làm:** chuyển struct `oaiSpeaker` sang `oai_playback.go` (phần tùy chọn trong mục 5); pre-warm WebSocket (mục 7).

### 9.3. Kết quả đo được

- Thời gian từ khi Gemini bắt đầu gửi audio đến khi robot bắt đầu phát (`[Gemini][Live] playing +X`): **1,07 – 2,36 s** (đo trên bản chưa có hàng đợi 2 MB). **Chưa đạt mục tiêu < 300 ms.**
- Hàng đợi 2 MB đã deploy, khớp md5 `d7e2b887`. Chưa có người nghe xác nhận chữ đầu câu đã đủ.
- Phần đệm 256 ms đã bỏ, chưa có người nghe xác nhận hết giật nhẹ.

### 9.4. Việc còn lại

- Chạy `go test ./internal/xiaozhi/...` (chưa chạy).
- Kiểm tra hồi quy Xiaozhi: log phải vẫn là `smooth prefill start 30720B (960ms)`.
- Kiểm tra barge-in / chạm đầu / camera (chưa test).
- Đo lại độ trễ `playing +X` sau khi người dùng xác nhận chữ đầu và độ mượt.
- Nếu vẫn giật: thử prefill 38912 B (đệm thật 960 ms + thêm 256 ms) hoặc 6144 B theo kế hoạch, và so log.
