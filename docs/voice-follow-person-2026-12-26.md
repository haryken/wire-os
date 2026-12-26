# Nhìn theo người trên bàn

**Ngày:** 2026-12-26  
**Trạng thái:** bản thiết kế đã bàn. Phần đã làm trong source được ghi ở [`voice-follow-person-implementation-2026-12-27.md`](voice-follow-person-implementation-2026-12-27.md).  
**Phạm vi:** chế độ Vector nhìn theo người khi robot đứng trên bàn. Đây chưa phải Follow Mode đầy đủ của Loona.

Robot hiện tại chưa có chế độ này. Khi tắt, khám phá, lệnh **đi dạo**, chào khi thấy người, và các phản ứng mép bàn giữ nguyên như bản đang dùng.

## Loona làm gì

Follow Mode của Loona dùng camera để nhận diện người, theo dõi liên tục, tiến hoặc xoay theo mục tiêu, đổi tốc độ theo khoảng cách, hạn chế va chạm, và có thể dừng lại để tương tác khi tới gần.

## Vector đang có sẵn

- Camera gắn trên đầu. Đầu chỉ ngẩng lên xuống, khoảng −22° đến +45°. Nhìn sang trái hoặc sang phải thì cả thân phải xoay.
- Nhận diện mặt: biết vị trí mặt và khoảng cách gần đúng. `TrackFaceAction` đã ngẩng đầu và xoay thân để giữ mặt.
- Nhận diện người: model `person_detector`, ảnh 128×128, lưới 6×6, `minScore` 0.5. Kết quả là có người, vị trí gần đúng trong khung hình, và độ lớn vùng người. Hiện bộ này chỉ được dùng để nhìn thêm vài giây khi đang tìm mặt. Nó thô hơn nhận diện mặt và không cho khoảng cách chính xác như mặt.
- 4 cảm biến rơi ở bốn góc. Khi đang chạy, firmware dừng bánh nếu thấy mép. Phản ứng mép bàn sẵn có lùi khoảng 60 mm.
- 1 cảm biến tiệm cận phía trước, dùng được khoảng 30–400 mm. Phản ứng vật cản đột ngột chỉ chạy khi vật ở trong khoảng 100 mm và đang lao tới. Vật đứng yên phía trước lúc robot chạy tới thì phản ứng đó không tự lùi.
- Cảm biến tiệm cận chỉ nhìn thẳng phía trước. Hai bên thân không có cảm biến. Điểm này không dùng để nói Loona hơn Vector: mô tả Follow Mode của Loona không nêu cảm biến hai bên.
- Lệnh **lại đây** lái tới mặt và dừng khoảng 20 cm. Nếu chỉ thấy thân người, robot nhìn thêm vài giây để tìm mặt, chưa thấy mặt thì không lái tới.
- **Chào khi thấy người** chỉ nói khi thấy mặt xuất hiện. Công tắc này tách riêng, mặc định tắt.

Trên bàn, phần hợp với Vector là nhìn theo: người nghiêng sang đâu thì thân xoay theo hướng đó, đầu vẫn ngước nhìn mặt. Tự bò theo người quanh phòng dễ bị mép bàn chặn, và camera mất người khi người đi vòng ra sau.

## Những gì đã bàn

### Cách dùng

Chế độ dự kiến tên **Nhìn theo người**, dùng trên bàn.

- Công tắc Tắt/Bật trên `:8080`, mục **Cài đặt bot**, cạnh **Chào khi thấy người**. Mặc định tắt. Đổi công tắc thì có hiệu lực ngay, không cần khởi động lại.
- Tắt thì robot không nhìn theo và không chạy theo kiểu này. Khám phá và lệnh **đi dạo** chạy như cũ.
- Bật thì khi robot thấy người, việc nhìn theo được ưu tiên trong lúc đó. Mất dấu thì robot trở lại sinh hoạt bình thường.

### Khi đang bật

- Bạn nghiêng trái hoặc phải thì robot xoay thân theo, để mặt nằm giữa khung hình. Đầu vẫn ngẩng nhìn mặt.
- Bạn lùi ra xa thì robot chạy lại gần để vẫn nhìn thấy mặt, rồi dừng khi đã đủ gần. Không áp sát vào người.
- Vừa lùi vừa lệch sang một bên thì ưu tiên giữ mặt ở giữa khung hình trước, rồi mới tiến tới.
- Thấy mép bàn thì dừng và lùi vào trong mặt bàn. Lùi xong, nếu vẫn thấy người, nhìn theo tiếp.
- Có vật trước ngực thì lùi đến khi phía trước trống, rồi nhìn theo tiếp.
- Phía trước còn mép bàn hoặc còn vật cản thì không chạy tới.

### Nhận cả mặt và người

Đã chốt hướng dùng cả hai bộ nhận diện:

- Thấy mặt thì bám mặt, vì mặt mới đủ chính xác để giữ giữa khung hình và để biết khoảng cách.
- Mất mặt nhưng vẫn thấy thân người, ví dụ quay lưng hoặc che mặt, thì robot biết đó là người và xoay theo vị trí thân người.
- Thấy lại mặt thì quay về bám mặt.
- Mất cả mặt lẫn thân thì robot không còn biết người ở đâu.

Bộ nhận diện người biết có người và người đang lệch trái hay phải. Nó không đo khoảng cách chính xác. Vì vậy chạy lại gần chỉ làm khi còn thấy mặt.

### Những lúc không nhìn theo

Robot không nhìn theo khi đang ngủ, đang bị nhấc lên, đang trên đế sạc, đang nghe lệnh, đang trò chuyện, đang phát nhạc, hoặc đang chạy lệnh vừa nói như nhảy, múa lân, về sạc. Lệnh của bạn được ưu tiên.

**Chào khi thấy người** không tự chạy chỉ vì chế độ nhìn theo đang bật.

### Giới hạn đã nói trước

- Đầu ngẩng tối đa khoảng 45°. Người đứng rất sát và rất cao so với mặt bàn thì đầu có thể ngẩng hết mức mà vẫn chưa thấy hết mặt.
- Cảm biến trước ngực chỉ thấy vật ở gần. Vật ở xa thì robot chưa biết để lùi.
- Trên bàn nhỏ, robot có thể lùi nhiều lần nếu vừa xoay đã tới mép. Đó là cách giữ robot khỏi rơi.
- Camera chỉ nhìn phía trước. Người đi vòng ra sau thì mất dấu.

## Khác với Loona

Danh sách này là các điểm Vector còn khác Loona, để bàn từng mục rồi cập nhật lại tài liệu này.

Mục 1 đến mục 5 đã bàn. Mục 5 đã chốt: dùng trên bàn, thấy mép bàn thì lùi vào trong.

1. **Nhận người hay chỉ nhận mặt**  
   Loona nhận ra người trong camera. Bản mô tả lúc đầu của Vector chỉ bám khi thấy mặt. Bạn quay lưng hoặc mặt bị che thì Vector dừng.  
   Đã bàn: Vector đã có bộ nhận diện người, biết trong khung hình có người kể cả khi chưa thấy mặt. Bám chính xác để mặt nằm giữa khung hình thì vẫn cần thấy mặt. Hướng đã chọn: dùng cả mặt và người. Mục này vẫn còn khác Loona ở độ chính xác, chưa phải đã giống Loona.

2. **Tốc độ theo khoảng cách**  
   Loona đi nhanh khi xa, chậm khi gần. Vector mới dừng khi đã đủ gần để nhìn mặt.  
   Đã bàn: làm được một phần, trên bàn, và chưa giống đường tốc độ liên tục của Loona.  
   Khi còn thấy mặt, vị trí mặt cho khoảng cách gần đúng. Mặt đi xa thì robot chạy theo nhanh hơn. Mặt lại gần thì chạy chậm lại, rồi dừng khi đã đủ gần để nhìn mặt. Lệnh **lại đây** hiện dừng cách mặt khoảng 200 mm. Bánh xe tối đa khoảng 220 mm/s.  
   Tốc độ cụ thể không được chốt bằng một con số lúc bàn. Bản source local dùng mức trên bàn, thấp hơn tốc độ tối đa: khoảng 40 mm/s khi mặt vừa xa hơn chỗ dừng, tăng dần tới khoảng 100 mm/s khi mặt cách khoảng 800 mm trở lên. Robot bắt đầu chạy lại khi mặt xa hơn khoảng 380 mm và đã nằm giữa khung hình, rồi dừng khi còn khoảng 300 mm. Chỉ thấy thân người thì không chạy tới.  
   Khi chỉ thấy thân người, bộ nhận diện người không cho khoảng cách. Vùng người nhỏ đi thì có thể đoán người đã xa hơn, nhưng không đủ chắc để tăng tốc. Chỉ thấy thân thì xoay theo người, không chạy nhanh theo.  
   Cảm biến rơi dừng bánh khi robot đang chạy và cảm biến đã tới mép. Đó là dừng ngay tại mép, không phải nhìn thấy mép từ xa rồi phanh sớm. Dừng xong phải lùi vào trong mặt bàn. Chạy càng nhanh thì quãng còn lại sau lúc cảm biến thấy mép càng ngắn. Trên bàn, tốc độ chạy theo phải thấp hơn tốc độ tối đa, và vẫn giữ lùi khi thấy mép.

3. **Né vật cản khi đang đi**  
   Loona né vật cản trong lúc đi. Vector trên bàn chỉ lùi khi thấy mép bàn hoặc vật ngay trước ngực. Cảm biến trước ngực chỉ thấy vật ở gần.  
   Đã bàn: Loona cũng không có cảm biến hai bên, nên không lấy chuyện thiếu cảm biến hai bên làm điểm Loona hơn Vector.  
   Vector làm được phần dừng và lùi khi đang đi. Cảm biến trước ngực thấy vật thẳng phía trước, khoảng 30–400 mm, khi thân robot không nghiêng quá 5° và càng nâng không che cảm biến. Phản ứng sẵn có chỉ chạy khi vật đột ngột xuất hiện trong khoảng 100 mm, robot không đang xoay, và vật đang lao tới. Cốc hoặc tay đứng yên phía trước, lúc robot chạy tới, không làm phản ứng đó tự lùi. Chế độ nhìn theo phải tự đọc cảm biến này: thấy vật gần trước ngực thì dừng và lùi, kể cả vật đứng yên.  
   Lách sang trái hoặc sang phải để vòng qua vật thì không làm trên bàn. Camera và cảm biến trước ngực không thấy hết hai bên, và đường vòng có thể là mép bàn. Cách đã bàn là lùi đến khi phía trước trống, rồi nhìn theo tiếp.

4. **Tới gần rồi tương tác**  
   Loona tới gần thì dừng và làm hành động tương tác. Vector khi follow chỉ nhìn và đi theo. Chào khi thấy người vẫn là công tắc riêng.  
   Đã bàn: làm được một phần, bằng hành động đã có trong code. Đã chốt: khi follow, lâu lâu thấy mặt thì rủ đập tay. Cười và chớp mắt chưa chốt.  
   Khi đã tới gần và còn thấy mặt, robot có thể dừng chạy theo rồi nhìn mặt. `InteractWithFaces` đã nhìn mặt khoảng 12–60 giây và phát animation lúc nhìn mặt, gồm mắt vui và chớp mắt. Vector không cười bằng miệng.  
   Rủ đập tay cũng đã có sẵn: `FistBump` nhìn mặt, phát `FistBumpRequestOnce`, nâng càng, rồi chờ người đập vào càng. Không có khối lệnh kiểu thấy người là chạy ngay hành động này. Có một đường tự chạy, không cần câu lệnh: khi robot đang quan sát, thấy mặt đã nhận ra trong khoảng 1000 mm, hết thời gian chờ giao tiếp 1800 giây, và mức kích thích từ 0.5, robot vào `Socializing`. Sau khi nhìn mặt, `SocializeInteraction` mới có thể chọn đập tay, với trọng số 0.4, thời gian chờ 300 giây, và hành động đập tay còn thời gian chờ 1200 giây. Lệnh `intent_play_fistbump` cũng gọi được hành động này.  
   Chỉ thấy thân người thì không rủ đập tay, vì hành động đập tay cần thấy mặt. **Chào khi thấy người** vẫn là công tắc riêng, chào bằng lời nói, không phải cười hay đập tay.  
   Đã chốt gắn vào follow: khi robot đã tới gần và còn thấy mặt, lâu lâu robot dừng chạy theo, rủ đập tay bằng hành động `FistBump` có sẵn, rồi chờ người đập càng. Trong lúc chờ, việc chạy theo tạm dừng. Chỉ thấy thân người thì không rủ. Không rủ lại mỗi lần vừa tới gần. Lần chờ dùng cùng kiểu lâu lâu như đường tự động hiện có: không rủ lại trước khi hết thời gian chờ đập tay.  
   Bản source local chỉ rủ khi mặt còn thấy, mặt đã ở giữa khung hình, khoảng cách khoảng 450 mm trở lại, và mặt đó giữ được khoảng 4 giây. Sau một lần rủ, robot chờ 1200 giây, cùng thời gian chờ của hành động đập tay sẵn có, rồi mới rủ lại. Cười và chớp mắt chưa gắn vào follow.

5. **Đi trong phòng hay ở trên bàn**  
   Loona đi theo người trong phòng. Vector đang được mô tả để dùng trên bàn: thấy mép bàn thì lùi vào trong.  
   Đã chốt: Vector dùng trên bàn như vậy. Robot không đi theo người xuống sàn hay quanh phòng.  
   Khi đang nhìn theo, cảm biến rơi thấy mép thì robot dừng bánh ngay tại mép, rồi lùi vào trong mặt bàn. Lùi xong, nếu vẫn thấy mặt hoặc thân người, robot nhìn theo tiếp. Phía trước còn mép thì không chạy tới.  
   Cảm biến rơi chỉ thấy mép khi robot đã tới mép, không nhìn thấy mép từ xa. Vì vậy trên bàn robot chỉ bám người trong phạm vi mặt bàn. Bạn đi ra khỏi bàn thì robot dừng ở mép, không đuổi theo xuống sàn.

## Đã làm trong source local

- Công tắc **Đi theo người** trên `:8080`, mặc định tắt. Engine đọc `follow_person` trong `xiaozhi.json`.
- Khi bật, robot bám mặt, mất mặt thì xoay theo thân người, chạy lại gần khi mặt ra xa, lùi khi thấy mép bàn hoặc vật trước ngực.
- Khi đã tới gần và còn thấy mặt, lâu lâu robot rủ đập tay.
- Khi bật **Đi theo người** và mở mục đó trên `:8080`, trang hiện camera những gì robot thấy. Mặt được khoanh bằng ô **Mặt người**, thân người được khoanh bằng ô **Dáng người**. Bên dưới hiện diễn biến: robot thấy gì và robot đang làm gì.
- Cười và chớp mắt chưa gắn vào follow.

## Chưa làm

- Chưa đưa chế độ này lên robot trong lần bàn ngày 2026-12-26.
- Phần source đã làm được ghi riêng ngày 2026-12-27. Tài liệu này vẫn là bản thiết kế đã bàn.
