# Đi theo người trên bàn — những gì đã làm trong source

**Ngày:** 2026-12-27  
**Trạng thái:** đã ghi trong source local. Tài liệu này mô tả bản source, không phải xác nhận robot đang chạy bản này.  
**Thiết kế đã bàn:** [`voice-follow-person-2026-12-26.md`](voice-follow-person-2026-12-26.md)

Chế độ này dùng trên bàn. Đây chưa phải Follow Mode của Loona: robot không đi theo người quanh phòng, không né sang hai bên, và không đo khoảng cách khi chỉ thấy thân người.

Mặc định **tắt**. Tắt thì khám phá, lệnh đi dạo, chào khi thấy người, và phản ứng mép bàn giữ như trước.

## Cách bật

Trên `:8080`, **Cài đặt bot** → **Đi theo người**.

- Công tắc ghi `follow_person` vào `/data/data/com.anki.victor/persistent/xiaozhi/xiaozhi.json`.
- `vic-engine` đọc lại file đó khoảng mỗi 0.5 giây. Bật hoặc tắt có hiệu lực không cần khởi động lại.
- Thiếu file, JSON hỏng, hoặc không có khóa `follow_person` thì engine coi là tắt.
- `vic-cloud` không chạy follow. Nó vẫn phải giữ khóa này khi ghi lại `xiaozhi.json`. Nếu khóa bị bỏ, lần lưu cấu hình sau sẽ làm follow tắt lại.

## Robot làm gì khi đang bật

Thứ tự mỗi vòng, khi behavior follow đang chạy:

1. Tắt công tắc, đang có lệnh hoặc đang nói, hoặc robot không đi được: thoát follow.
2. Thấy mép bàn hoặc vật trước ngực: lùi hoặc tiến vào trong trước, chưa nhìn theo và chưa chạy tới.
3. Còn thấy mặt: nếu mặt đã gần, ở giữa khung hình, và giữ được khoảng 4 giây thì có thể rủ đập tay. Nếu mặt xa hơn khoảng 380 mm và đã gần giữa khung hình thì chạy lại gần từng đoạn ngắn. Còn lại thì ngẩng đầu và xoay thân để giữ mặt.
4. Mất mặt nhưng còn thấy thân người: xoay về phía thân để camera tìm lại mặt. Không chạy lại gần, vì bộ nhận diện người không cho khoảng cách tin được.
5. Mất cả mặt lẫn thân khoảng 2.5 giây: thoát follow, robot trở lại sinh hoạt bình thường.

Mặt được coi là còn thấy nếu lần thấy gần nhất không quá 500 ms. Thân người được coi là còn thấy trong 900 ms, vì bộ nhận diện người chậm hơn.

Chỉ chạy lại gần khi mặt đã nằm trong khoảng 12° quanh giữa khung hình, phía trước không còn mép bàn, và ngực không thấy vật trong khoảng 180 mm. Mỗi lần chạy tối đa 80 mm rồi kiểm tra lại. Dừng khi mặt còn khoảng 300 mm. Tốc độ khoảng 40 mm/s khi vừa xa hơn chỗ dừng, tăng dần tới khoảng 100 mm/s khi mặt cách khoảng 800 mm trở lên. Sau một lần lùi an toàn, robot chờ 1.2 giây rồi mới chạy tới tiếp.

## Mép bàn và vật trước ngực

Cảm biến rơi chỉ thấy mép khi robot đã tới mép. Firmware dừng bánh. Follow sau đó:

- Mép phía trước: lùi khoảng 60 mm.
- Mép phía sau: tiến vào trong khoảng 60 mm.
- Cả mép trước và mép sau: đứng yên, vì đi hướng nào cũng có thể ra khỏi bàn.

Cảm biến trước ngực dùng được khoảng 30–400 mm. Phản ứng vật cản sẵn có chỉ chạy khi vật đột ngột xuất hiện gần và đang lao tới. Follow tự đọc cảm biến này: vật đứng yên trong khoảng 120 mm, không phải càng nâng, thì lùi khoảng 40 mm. Sau đó tiếp tục coi là bị chắn cho đến khi phía trước trống khoảng 180 mm.

Hai bên thân không có cảm biến. Follow không lách sang trái hoặc sang phải.

## Những lúc không nhìn theo

Follow không chạy khi robot đang ngủ, bị nhấc lên, không đứng trên bánh, hoặc đang trên đế sạc.

Follow cũng tạm dừng khi có file báo Xiaozhi đang nghe, đang nói, đang phát, hoặc đang làm show, và khi có lệnh người dùng đang chờ hoặc đang chạy. Các file đó gồm nghe lệnh, luồng nói, phát nhạc, nghe lại, vòng Giáng sinh, vòng giơ tay, self-control đang chờ, và blackjack.

**Chào khi thấy người** vẫn là công tắc riêng. Bật follow không tự bật chào.

## Đập tay

Khi đã tới gần và còn thấy mặt, lâu lâu robot dừng chạy theo và rủ đập tay bằng hành động `FistBump` có sẵn.

Chỉ rủ khi mặt còn thấy, mặt đã ở giữa khung hình, khoảng cách khoảng 450 mm trở lại, phía trước trống, và mặt đó giữ được khoảng 4 giây. Sau một lần rủ, chờ 1200 giây. Chỉ thấy thân người thì không rủ. Cười và chớp mắt chưa gắn vào follow.

## Trang xem trên `:8080`

Khi mở mục **Đi theo người** và công tắc đang bật, trang hiện camera những gì robot thấy.

- `vic-engine` ghi `/tmp/wireos-follow-view.json` khoảng mỗi 0.12 giây: ô mặt, ô thân, robot thấy gì, robot đang làm gì.
- `wired` đọc file đó ở `/api/mods/Xiaozhi/follow_view`. File cũ hơn 2 giây thì trang báo đang chờ engine.
- Ô xanh là **Mặt người**. Ô cam là **Dáng người**.
- Bên dưới hiện diễn biến, giữ tối đa 8 dòng gần nhất.

Camera trên `wired` chỉ mở một luồng. Trang Thời gian tự do, Điều khiển, và Đi theo người dùng chung luồng đó. Khi một trang tắt camera, yêu cầu tắt được giữ ở `window.wireosCamStop`. Trang follow chờ lần tắt đó xong rồi mới mở ảnh mới, có thêm tham số thời gian để trình duyệt không dùng lại luồng cũ. Nếu sau 3 giây chưa có khung hình, hoặc sau 1.5 giây trạng thái camera báo tắt, trang tự mở lại. Rời mục follow thì camera được tắt để trang khác dùng lại.

Trang hotspot không có mục follow này.

## File đã sửa

### `anki/victor`

| File | Việc |
|------|------|
| `engine/aiComponent/behaviorComponent/behaviors/victor/behaviorFollowPerson.h` | Khai báo behavior follow |
| `engine/aiComponent/behaviorComponent/behaviors/victor/behaviorFollowPerson.cpp` | Nhìn mặt, xoay theo thân, chạy lại gần, lùi khi mép bàn hoặc vật trước ngực, rủ đập tay, ghi khung nhìn |
| `resources/config/engine/behaviorComponent/behaviors/victorBehaviorTree/followPerson.json` | Behavior `FollowPerson` và hành động đập tay `FollowFistBump` |
| `resources/config/engine/behaviorComponent/behaviors/victorBehaviorTree/globalInterruptions.json` | Đặt follow sau kiểm tra mặt bàn và trước `HighLevelAI` |
| `clad/src/clad/types/behaviorComponent/behaviorClasses.clad` | Thêm class `FollowPerson` |
| `clad/src/clad/types/behaviorComponent/behaviorIDs.clad` | Thêm id `FollowPerson` |
| `engine/aiComponent/behaviorComponent/behaviorFactory.cpp` | Tạo behavior từ class đó |
| `engine/aiComponent/behaviorComponent/sleepTracker.h` | Cho follow biết robot đang ngủ |

Danh sách file build của engine được sinh lúc build. `behaviorFollowPerson.cpp` đã có trong danh sách sinh local sau lần build trước. File sinh đó không nằm trong git.

### `anki/wired`

| File | Việc |
|------|------|
| `mods/xiaozhi.go` | Khóa `follow_person`, API `set_follow_person` và `follow_view` |
| `webroot/index.html` | Mục **Đi theo người** |
| `webroot/js/follow-person.js` | Công tắc, camera, khoanh mặt và thân, diễn biến |
| `webroot/js/i18n.js` | Chữ Việt, Anh, Ý, Trung |
| `webroot/js/jdoc-settings.js` | Mở mục thì tải follow, rời mục thì tắt camera follow |
| `webroot/js/main.js` | Rời Cài đặt bot thì tắt camera follow |
| `webroot/js/control.js` | Khi tắt camera Điều khiển, giữ yêu cầu tắt để trang follow chờ |
| `webroot/js/freetime.js` | Khi tắt camera Thời gian tự do, giữ yêu cầu tắt để trang follow chờ |
| `webroot/style.css` | Khung xem follow và danh sách diễn biến |

### `anki/vic-cloudless`

| File | Việc |
|------|------|
| `internal/xiaozhi/config.go` | Giữ `follow_person` khi cloud ghi lại `xiaozhi.json`. Cloud không điều khiển follow. |

## Giới hạn còn lại

- Đầu ngẩng tối đa khoảng 45°. Người đứng sát và cao hơn mặt bàn thì đầu có thể ngẩng hết mức mà vẫn chưa thấy hết mặt.
- Cảm biến trước ngực chỉ thấy vật thẳng phía trước và ở gần.
- Camera chỉ nhìn phía trước. Người đi vòng ra sau thì mất dấu.
- Cảm biến rơi không nhìn thấy mép từ xa. Robot chỉ bám trong phạm vi mặt bàn.
- Cười và chớp mắt chưa gắn vào follow.
- Cần `vic-engine`, `wired`, và `vic-cloud` của bản này thì công tắc, khung nhìn, và việc giữ cài đặt mới đi cùng nhau.

## Chưa làm trong lần ghi này

- Chưa đưa bản source này lên robot trong lần ghi tài liệu này.
- Chưa đổi Follow Mode thành đi theo người quanh phòng.
