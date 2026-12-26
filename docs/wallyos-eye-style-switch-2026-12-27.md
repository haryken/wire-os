# Đổi kiểu mắt WireOS và WallyOS

**Ngày:** 2026-12-27  
**Trạng thái:** mới xem source. Chưa sửa code, chưa làm nút trên `:8080`, chưa đưa lên robot.  
**Source đã xem:** WireOS trong repo này, và WallyOS tại `/home/linh/Projects/WallyOS`.

Câu hỏi đã bàn: trên `:8080` có làm được công tắc đổi giữa mắt WireOS hiện tại và mắt kiểu WallyOS hay không, và việc đó có đổi lệnh hay hành động không.

## Kết luận ngắn

Làm được công tắc, nhưng không phải chỉ thêm một nút trên trang web.

Mắt được vẽ trong `vic-anim`. Trang `:8080` hiện chỉ đổi màu mắt và độ bão hòa. Muốn đổi kiểu mắt thì `vic-anim` phải đọc một cài đặt và vẽ lại theo kiểu đó. Nếu `vic-anim` đọc lại cài đặt trong lúc đang chạy, mắt đổi được ngay sau khi đã đưa bản mới lên robot, không cần khởi động lại cả robot. Nếu chỉ đổi hằng số lúc biên dịch, muốn đổi kiểu phải đưa bản `vic-anim` khác.

Đổi kiểu mắt không đổi intent và không đổi hành động. Robot vẫn nghe lệnh như cũ, vẫn chạy cùng các behavior. Chỉ hình mắt trên màn hình đổi.

Robot này nghe lệnh qua Xiaozhi, không qua wire-pod. Các câu nói và intent riêng của WallyOS chưa chạy trên robot này chỉ vì đã có trong source WallyOS.

## Mắt WireOS hiện tại

File chính:

- `anki/victor/cannedAnimLib/proceduralFace/proceduralFace.h`
- `anki/victor/cannedAnimLib/proceduralFace/proceduralFace.cpp`
- `anki/victor/cannedAnimLib/proceduralFace/proceduralFaceDrawer.cpp`

Số đo mắt thường, không phải bản X-ray:

| Mục | WireOS hiện tại |
|-----|-----------------|
| Chiều cao mắt danh nghĩa | 57 |
| Chiều rộng mắt danh nghĩa | 43 |
| Khoảng cách hai mắt | 92 |
| Scanline | Có code, biên dịch đang tắt: `PROCEDURALFACE_SCANLINE_FEATURE` là 0 |
| Glow | Biên dịch đang tắt: `PROCEDURALFACE_GLOW_FEATURE` là 0 |

Trên `:8080`, mục **Màu mắt** đổi preset, màu tùy chỉnh, hue, và saturation. Mục này không đổi kích thước mắt, không bật scanline, và không chọn hình phủ trong mắt.

## Mắt WallyOS khác ở đâu

WallyOS vẫn dùng cùng bộ vẽ mắt procedural, rồi chỉnh thêm:

| Mục | WallyOS |
|-----|---------|
| Chiều cao mắt danh nghĩa | 59 |
| Chiều rộng mắt danh nghĩa | 45 |
| Khoảng cách hai mắt | 94 |
| Scanline | Biên dịch đang bật. Mặc định vẽ scanline |
| Cỡ mắt lúc chạy | `small`, `medium`, `normal`, `large`, lưu ở `persistent/wally/eye_size`. `vic-anim` đọc lại trong khoảng 1 giây |
| Độ đậm scanline | `off`, `faint`, `light`, `normal`, lưu ở `persistent/wally/scanlines` |
| Hình phủ trong mắt | Cờ, ếch, cầu vồng, galaxy, hoặc ảnh riêng, lưu ở `persistent/wally/face_overlay` |

Cỡ mắt của WallyOS không đổi mí mắt, góc mắt, hay vị trí mắt. Nó chỉ nhân chiều rộng và chiều cao của mắt. `normal` giữ nguyên hình như clip đã vẽ. `small` lấy cỡ mắt Cozmo. `large` phóng 1.1 lần, và bị chặn để mắt không bị cắt ở mép màn hình.

Scanline và hình phủ được `vic-anim` đọc lại khoảng mỗi giây, nên đổi được ngay khi file cài đặt đổi.

## Hình phủ trong mắt

Hình phủ đã có sẵn trên WireOS hiện tại. Bộ vẽ mắt đọc ảnh trong `anki/victor/resources/assets/faceOverlays/`: lesbian, gay, bi, trans, pan, frog, all, galaxy. Ảnh riêng nằm ở `/data/data/customFaceOverlay.jpg`.

Trên robot hiện tại, các hình này bật bằng biến console của `vic-anim`, gồm `ProcFace_CustomEyes` và `ProcFace_FlavorOfGay`. Trang `:8080` chưa có nút cho các hình đó.

WallyOS đưa cùng bộ hình đó ra cài đặt. Hình có sẵn nằm trên robot. Chỉ ảnh riêng mới được robot lấy từ wire-pod: khi chọn `custom`, robot gọi `GET http://<wire-pod>:8080/api-sdk/face_overlay_image?serial=<esn>` khoảng mỗi 15 giây và lưu `/data/data/customFaceOverlay.jpg`. Ảnh game trên mặt robot cũng đã nằm trong animation của robot. wire-pod chỉ gửi tên overlay, không gửi từng khung hình game.

## Nếu sau này làm công tắc

Việc cần làm nằm ở phần vẽ mắt, không nằm ở behavior:

1. Chọn kiểu mắt sẽ đổi: chỉ cỡ mắt danh nghĩa, chỉ scanline, cả hai, hay thêm cỡ mắt lúc chạy như WallyOS.
2. Để `vic-anim` đọc một file cài đặt và áp dụng khi đang chạy, giống cách WallyOS đọc `persistent/wally/`.
3. Thêm nút trên `:8080` để ghi file đó. Nút web một mình không đổi được mắt.
4. Giữ nguyên màu mắt đang chọn. Đổi kiểu mắt không được reset hue và saturation.
5. Kiểm tra các show đang vẽ mắt sống, vì show đó cũng đi qua cùng bộ vẽ mắt.

Mức sửa là vừa: phải sửa `vic-anim` và trang cài đặt, rồi build và đưa `vic-anim` cùng trang web lên robot. Không cần đổi cây behavior, intent, hay cloud.

## Việc chưa làm

- Chưa chọn sẽ đổi những gì khi bấm công tắc.
- Chưa sửa `vic-anim`.
- Chưa thêm nút trên `:8080`.
- Chưa đưa thay đổi mắt lên robot.
