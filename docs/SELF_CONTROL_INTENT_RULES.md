# Quy tắc self-control gắn với intent

Tài liệu này dùng khi thêm một self-control mới mà robot phải chạy một intent của engine, ví dụ animation, âm thanh hệ thống, hoặc giọng đọc của engine.

Self-control mới phải đi cùng luồng với các self-control hiện có, lấy bắn pháo hoa làm mẫu. Áp dụng cho Xiaozhi và cho các backend OpenAI, Gemini dùng chung `ToolDefs`.

**Quy trình làm + mẫu loại nhiều pha (né đạn / giơ tay):** xem [`ACTION_SELF_CONTROL_PLAYBOOK.md`](ACTION_SELF_CONTROL_PLAYBOOK.md).

**Copy asset EMO (giữ audio, hybrid mắt OLED, cập nhật `:8080` news + Lệnh thoại):** [`EMO_TO_VECTOR_PORTING_PLAYBOOK.md`](EMO_TO_VECTOR_PORTING_PLAYBOOK.md).

**Intent hành động có mắt:** mắt vẽ bằng code (ProceduralFace live, đúng màu đang cài, đúng cỡ mắt gốc idle khoảng 65 px). FX tách riêng rồi ghép lên mắt. Lớp FX bỏ fill mắt, bóng mắt, và viền sáng của mắt cũ. Không bake mắt vào PNG full-face. Preview trước khi ship bằng GIF 3 cột mắt | FX | ghép, cùng GIF từng lớp. Trên robot, `vic-anim` giữ ProceduralFace và overlay FX khi có `/run/vic-cloud/face-fx-overlay`. Chi tiết: [`EYE_FX_SPLIT_PREVIEW.md`](EYE_FX_SPLIT_PREVIEW.md) mục 10.

## Câu hỏi chỉ lấy thông tin thì AI đọc

Một số tool chỉ lấy dữ liệu rồi trả về cho model. Chúng không gắn với intent, nên AI đọc kết quả. Giọng đó là giọng AI, đi theo mức âm lượng thoại (`tts_rx_mode`, `tts_rx_gain`, `tts_gain_pct`).

Ví dụ:

- Hỏi phần trăm pin: `self.battery.get` lấy phần trăm, trạng thái sạc, và câu tóm tắt. AI nhận dữ liệu đó rồi tự nói.
- Trạng thái thiết bị: `self.get_device_status`.
- Tóm tắt và trạng thái bàn cờ: `self.chess.*`, `self.xiangqi.*`, `self.caro.*`, `self.connect4.*`, `self.reversi.*`, `self.checkers.*`, `self.go9.*`.
- Mô tả ảnh: `self.camera.analyze_photo`.
- Hiện hoặc tắt mã QR trang cấu hình: `self.vector.show_web_qr`, `self.vector.hide_web_qr`.
- Loa Bluetooth: `self.bluetooth.scan`, `self.bluetooth.status`, `self.bluetooth.connect`, `self.bluetooth.disconnect`. Các tool này gọi `/api/mods/Bluetooth/` của `wired`. Quét chờ tối đa 14 giây và kết nối chờ tối đa 15 giây, nên `turn.go` giữ lượt nói trong lúc tool chạy. Loa đã lưu được tìm theo tên người dùng đặt (`alias`) hoặc tên gốc, không phân biệt dấu và chữ hoa. Thiết bị mới chỉ được kết nối khi người dùng gọi đúng tên trong kết quả quét.

Quy tắc âm thanh theo âm lượng hệ thống, chờ intent kết thúc, và gửi `xong hành động` chỉ áp dụng khi tool chạy một intent của engine. Khi đó tiếng phát ra là hiệu ứng, animation, hoặc giọng đọc của engine.

Nếu một tool vừa lấy thông tin vừa chạy intent, phần intent theo quy tắc bên dưới. Phần AI đọc sau đó vẫn là giọng AI.

## 1. Đăng ký và gọi hành động

- Khai báo tool trong `ToolDefs` để Xiaozhi MCP và OpenAI/Gemini cùng thấy một danh sách.
- Chỉ chạy intent khi model gọi đúng tool. Không bắt keyword từ câu nói.
- Tool trả về tên intent `intent_*` và tham số mà engine nhận.
- Tham số cloud gửi đúng tên trong `user_intent_map.json`. Với mỗi cặp thay thế, chỉ gửi tên cloud, ví dụ `speakable_location_string`. Engine tự đổi sang tên nội bộ. Gửi cả hai tên sẽ bị bỏ vì đích đã có giá trị.
- Giá trị tham số phải đúng kiểu engine đang đọc. Ví dụ ngày/đêm của thời tiết là `D` hoặc `N`.
- Hành động từ giao diện web không được gắn cờ hoàn thành của self-control bằng giọng nói.

## 2. Hai chế độ làm hành động

Cài đặt `self_control_immediate` quyết định thời điểm chạy intent.

Khi tắt, giữ luồng cũ:

1. AI nói câu mô tả.
2. Sau khi câu đó phát xong, mới gửi intent cho engine.
3. Mic đóng trong lúc hành động chạy.

Khi bật, làm ngay:

1. Intent chạy ngay khi tool khớp.
2. Câu mô tả của AI trong lượt đó không được phát.
3. Mic đóng trong lúc hành động chạy.

Cả hai chế độ dùng chung phần âm lượng hệ thống và phần kết thúc hành động bên dưới.

Mọi self-control gắn với intent đều theo cùng cách kết thúc lượt, gồm pháo hoa, thời tiết, hỏi giờ, và các hành động khác trả về `intent_*`. Không làm riêng cho từng hành động.

Khi chế độ làm ngay đang bật:

1. Intent chạy ngay khi tool khớp.
2. Sau khi kết quả tool đã được gửi, kết thúc lượt hiện tại. Không chờ hết câu mô tả đang bị tắt tiếng.
3. Với thời tiết, chờ animation xong rồi mới gửi kết quả tool. Ngay sau đó kết thúc lượt, không chờ các câu thời tiết đang bị tắt tiếng.
4. Intent vẫn chạy đến khi hành động thật sự xong.

Khi chế độ nói xong mới làm đang bật, câu mô tả phải phát hết rồi intent mới chạy. Không cắt câu mô tả đó.

## 3. Âm thanh phải theo âm lượng hệ thống

Âm thanh của intent là âm thanh hệ thống: hiệu ứng, animation, và giọng đọc do engine tạo. Các âm này phải to nhỏ theo `master_volume`, giống các self-control khác.

- `master_volume` từ 0 đến 5 tương ứng mức RX `0`, `52`, `62`, `72`, `78`, `84`.
- Clip intent phát qua ALSA MultiMedia2 không đi qua Wwise `Robot_Vic_Volume`. Ngoài mức RX, PCM phải nhân thêm đường cong đó so với mức High: Low −19 dB, MediumLow −14, Medium −8, MediumHigh −3, High +3. Mute thì không phát trên loa trong. Khi `/tmp/wire-bt-route` là `1`, clip PCM của intent vẫn phát sang loa Bluetooth ở mức Medium.
- Nhạc lân và SFX giơ tay / né đạn cùng trong `vic-anim`: gain phát **`makeup=8.0`** + limiter, rồi × `scale` theo `master_volume`. Hai show giữ cùng số makeup. Log `LionDance.AudioStart` / `HandsUp.AudioReady` với `master_volume`, `scale`, `makeup`.
- Giọng AI dùng mức loa thoại riêng (`tts_rx_mode`, `tts_rx_gain`, `tts_gain_pct`). Mức này chỉ dành cho lúc AI đang nói.
- Trước khi intent bắt đầu phát âm thanh hệ thống, trả loa về mức hệ thống bằng `alsaRestoreSystemRX()`.
- Trong lúc intent đang phát, không mở lại mức loa thoại. Mức thoại làm âm thanh hệ thống to lên dù âm lượng hệ thống đang nhỏ.
- Không để giọng AI phát chồng lên âm thanh của intent. Âm thanh hệ thống và giọng AI dùng chung loa RX, nên câu AI đang phát sẽ chen vào và kéo âm lượng lên.
- Sau khi giọng AI kết thúc, loa phải trở lại mức hệ thống trước khi intent phát tiếp, nếu intent còn âm thanh.
- Kiểm tra với âm lượng hệ thống thấp, kể cả mức nhỏ nhất còn nghe được. Âm thanh intent phải nhỏ theo mức đó. Đổi âm lượng hệ thống lên thì âm thanh intent phải to theo.

## 4. Mic và kết thúc hành động

Trong lúc intent chạy, mic ở trạng thái đóng. Không tự mở lại mic giữa animation.

Khi intent thật sự kết thúc, engine ghi tín hiệu hoàn thành nếu lượt self-control bằng giọng nói đã được gắn cờ chờ. Chỉ tính là xong khi tín hiệu thuộc đúng hành động đang chạy.

- Chờ đến khi intent của hành động đó kết thúc.
- Bỏ qua tín hiệu không thuộc hành động đang chạy, kể cả `silence`.
- `silence` có thể xuất hiện trong lúc hành động vẫn đang chạy. Giữ cờ chờ để hành động thật còn báo xong được.
- Không lấy một tín hiệu hoàn thành bất kỳ làm mốc kết thúc.
- Có giới hạn thời gian chờ. Hết thời gian thì dọn cờ chờ, rồi vẫn kết thúc lượt theo mục 5.

Cài đặt `self_control_resume` (“Sau self-control”) quyết định việc mở lại mic:

Khi bật:

1. Sau khi intent kết thúc, gửi detect đúng chữ `xong hành động`.
2. Mọi loại AI, và mọi self-control có gắn với intent, đều gửi đúng cụm này. Không nối thêm tên hành động, tóm tắt thời tiết, địa điểm, nhiệt độ, hay câu hướng dẫn.
3. Nếu lượt trước còn đang kết thúc, chờ lượt đó dừng rồi mới gửi `xong hành động`. Không bỏ cụm này chỉ vì lượt trước chưa kịp dừng.
4. Xiaozhi không nhận ổn định khi listen detect mang quá nhiều ký tự. Câu dài làm lượt đó chờ giọng nói rồi hết thời gian.
5. AI được nói ở lượt tiếp theo. Lượt này phải phát được tiếng, kể cả khi lượt trước đã tắt câu mô tả.
6. Sau câu trả lời đó, mic mở lại nếu đang ở chế độ nghe liên tục.

Khi tắt:

1. Hành động kết thúc thì dừng.
2. Không gửi `xong hành động`.
3. Mic đóng cho đến khi người dùng gọi Hey Vector hoặc bấm nút lưng.

Hành vi mở và đóng mic của self-control mới phải giống các self-control khác trong cùng một lựa chọn “Sau self-control” và cùng chế độ nghe.

## 4.1 Animation và âm thanh phải cùng nhau

Mọi self-control gắn với intent đều theo quy tắc này, gồm intent thêm sau này.

- Animation, mặt, thân, và âm thanh của cùng một intent bắt đầu cùng lúc và kết thúc cùng lúc.
- Khi hoạt cảnh dừng, bị cắt, hoặc bị hoạt cảnh khác thay, âm thanh của intent đó phải dừng ngay.
- Khi âm thanh của intent hết, hoạt cảnh cũng kết thúc.
- Không để nhạc hoặc SFX chạy tiếp sau khi mặt hoặc thân đã đổi.
- Hát, pháo hoa, và xe cứu hỏa là mẫu: tiếng nằm trong cùng hoạt cảnh với chuyển động. Intent mới phải giữ cùng một vòng đời như vậy.

Múa lân cũng phải theo quy tắc này. `vic-anim` chuẩn bị PCM lúc `anim_voice_lion_dance_01` được init, mở loa cùng frame mặt đầu, và dừng nhạc đó khi animation hết hoặc bị cắt. Cloud không phát bài lân trên một luồng riêng. Nhạc lân được nhân gain phát `8.0`, qua limiter, rồi vẫn theo `master_volume`. Mặt lân giữ màu gốc của clip, không tô theo hue mắt.

Giơ tay / né đạn dùng cùng cơ chế phát PCM. `vic-anim` chuẩn bị start/stay lúc `anim_voice_hands_up_01` được init, mở loa cùng frame đầu, và dừng clip đó khi animation hết hoặc bị cắt. Frame FX đầu chờ `hands_up_dodge.pcm` chạy loa. Frame vỡ chờ `hands_up_bang.pcm` chạy loa. Cloud không phát các clip này trên ALSA. Bang do `vic-anim` nghe và ghi cờ; cloud chỉ đọc cờ rồi chạy FX, không chặn tinymix trước vòng chờ, và chuẩn bị dodge sẵn lúc await. Gain phát cùng `makeup=8.0` như múa lân.

Intent sau này nếu tiếng chưa có trong bank Wwise, vẫn phải gắn tiếng vào vòng đời animation như vậy. Không để cloud phát clip dài tách khỏi mặt và thân.

Khi `vic-anim` giữ frame đầu để chờ loa, luồng anim vẫn phải đọc message từ engine. Merry Christmas ngày 2026-12-27 trên robot `192.168.100.45` đã đo đúng lỗi này: cloud bắt đầu gửi FX ngay khi thấy cờ audio, mỗi frame khoảng 30 gói `displayFaceImageRGBChunk` dài 1209 byte, `vic-anim` đang chờ `StartChristmasAudio`, socket đầy, engine ghi `Sent -1/1209 bytes to robot (11 Resource temporarily unavailable)`, rồi `vic-engine` thoát. Show dừng sau vài giây và stack restart. Cách giữ: trong vòng chờ loa của múa lân, giơ tay, và Merry Christmas, gọi `AnimProcessMessages::DrainEngineMessages()`. `RobotConnectionManager::SendData` gửi lại khi errno là `EAGAIN`, `EWOULDBLOCK`, hoặc `ENOBUFS`. Intent mới dùng cùng kiểu chờ loa và cùng đường FX thì phải giữ hai chỗ đó. Sau khi deploy, gọi show đến hết clip. Engine còn sống, và log có `AudioStart` rồi `AudioStop` cách nhau đúng độ dài bài.

## 5. Lời AI trong lúc hành động

- Khi chế độ làm ngay đang bật, không phát câu mô tả của hành động. Chỉ giữ audio trong lúc `tools/call` của lượt đó còn đang chạy. Tool không trả intent, hoặc lượt không gọi tool, thì phát ngay khi audio tới. Tool trả intent thì bỏ phần đã giữ và cắt loa. Không giữ cả câu chat hay self-control chỉ lấy thông tin cho đến hết TTS.
- Xiaozhi vẫn có thể gửi một đoạn TTS trước khi `tools/call` bắt đầu. Đoạn đó được phát như hội thoại thường. Khi tool hành động khớp, loa bị cắt. Không được giữ mọi lượt nói chỉ để chờ xem có tool hay không.
- Clip âm thanh của intent không phát bằng hàng đợi TTS. Hàng đợi thoại chỉ giữ khoảng 1.5 giây và bỏ phần đầu, nên clip dài bị mất đoạn đầu và nghe thành tiếng khác.
- Lượt thoại đã kết thúc không được đóng loa nếu intent vừa mở một lượt phát mới.
- Lượt `xong hành động` phải nói hết câu. Nếu model gọi tool dừng trong lượt đó, không hủy loa và không mở mic trước khi câu kết thúc.
- Khi hành động tự có âm thanh hoặc giọng đọc của engine, không thêm câu AI vào giữa lúc intent đang chạy.
- Nếu “Sau self-control” đang bật, phần AI cần nói được để sang lượt `xong hành động`. Lượt đó chỉ nhận đúng cụm `xong hành động`.
- Nếu “Sau self-control” đang tắt, hành động kết thúc thì dừng, mic vẫn đóng cho đến lần đánh thức tiếp theo.
- Lượt `xong hành động` phải xóa trạng thái tắt tiếng của lượt trước, rồi mới phát câu trả lời.

## 6. Bật tắt tính năng

Nếu self-control có công tắc riêng trên trang `:8080`:

- Khi bật, câu hỏi tương ứng gọi tool self-control và chạy intent theo các mục trên.
- Khi tắt, câu hỏi đó đi theo hội thoại AI bình thường, không chạy intent của self-control.
- Công tắc chỉ đổi việc có gọi self-control hay không. Khi đã gọi, âm lượng, mic, và “Sau self-control” vẫn theo các quy tắc này.

## 7. Ngoại lệ đã có

Blackjack đóng phiên Xiaozhi sau khi xác nhận, để phần nghe tại chỗ dùng được. Self-control mới chỉ được khác luồng mic khi có yêu cầu riêng như vậy. Phần âm lượng hệ thống vẫn giữ nguyên.

Múa lân vẫn theo mic, âm lượng, immediate, và `xong hành động` như các intent khác. Ngoại lệ chỉ ở mặt: clip nguồn là nguyên mặt con lân, nên show phát sprite full-face 30s. Plan: [`voice-show-actions-lion-dance-2026-12-20.md`](voice-show-actions-lion-dance-2026-12-20.md).

Merry Christmas cũng theo cùng mic / volume / resume. Mặt là hybrid: ProceduralFace live + overlay FX. Pose file thêm `r g b` để mắt đổi màu theo clip; hết show trả hue cũ. Plan + bảng từng frame: [`voice-show-actions-christmas-song-2026-12-22.md`](voice-show-actions-christmas-song-2026-12-22.md).

Intent sau này nếu clip cũng là nguyên một mặt, không phải mắt Vector, căn khung giống múa lân:

- Đo hình chính trên mọi frame, rồi scale đều để hình đó nằm trọn trong 184×96.
- Hình chính cách mọi mép màn ít nhất 1 px. Không cắt mày, mắt, má, hay phần hình đang xem.
- Cùng một phép scale và vị trí cho mọi frame, kể cả frame mở và frame kết.
- Preview GIF có viền ngoài để thấy tỷ lệ với màn. Chỉ đưa lên robot sau khi user duyệt GIF đó.
- Không kéo giãn. Không phóng sát mép rồi cắt hình.

Ảnh chụp và một số trò cần cube có thể chờ câu nói xong rồi mới nhận intent. Việc chờ này không được mở mic giữa hành động, và không được để âm thanh intent chạy ở mức loa thoại.

## 8. Việc cần kiểm tra trước khi coi là xong

- Hỏi phần trăm pin và các câu chỉ lấy thông tin: AI đọc kết quả, không chạy intent.
- Hỏi bằng Xiaozhi và bằng backend đang dùng. Cả hai phải chạy cùng một intent và cùng một cách kết thúc.
- Chế độ nói xong mới làm: AI nói mô tả, rồi intent mới chạy.
- Chế độ làm ngay: intent chạy ngay, câu mô tả không phát. Sau khi kết quả tool đã gửi, lượt đó kết thúc mà không chờ hết audio bị tắt tiếng.
- Thời tiết ở chế độ làm ngay: animation xong và kết quả tool đã gửi thì lượt kết thúc ngay, rồi mới gửi `xong hành động` nếu “Sau self-control” đang bật.
- Mọi self-control gắn với intent dùng cùng cách kết thúc lượt này, trên Xiaozhi và trên backend đang dùng.
- Trong lúc intent chạy, không có câu AI chen vào âm thanh hệ thống.
- Animation và âm thanh của intent bắt đầu cùng lúc và kết thúc cùng lúc. Hoạt cảnh bị cắt hoặc bị thay thì âm thanh của intent đó dừng ngay.
- Âm lượng hệ thống thấp thì âm thanh intent nhỏ theo. Âm lượng hệ thống cao thì âm thanh intent to theo.
- “Sau self-control” bật: intent xong thì gửi đúng `xong hành động`, không gửi câu dài. AI nói được, mic mở lại theo chế độ nghe liên tục.
- “Sau self-control” tắt: intent xong thì dừng, mic đóng cho đến Hey Vector hoặc nút lưng.
- Tín hiệu `silence` hoặc tín hiệu của hành động khác không được kết thúc intent đang chạy.
- Nếu có công tắc riêng, tắt công tắc thì câu hỏi đi theo hội thoại AI bình thường.
