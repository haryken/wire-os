# Tách mắt và FX, rồi xuất GIF 3 cột

**Ngày:** 2026-12-20  
**Dùng khi:** intent hành động đụng OLED / mắt Vector, và asset gốc là frame đã gộp mắt với hiệu ứng (mẫu: clip EMO né đạn).  
**Mẫu đã duyệt:** `docs/assets/dodge-gun/code-eyes-preview/preview/miss_eyes_fx_composite.gif` và `hit_eyes_fx_composite.gif`.  
**Code preview:** `docs/assets/dodge-gun/build_code_eyes_preview.py`.

Trên robot, mắt do ProceduralFace live vẽ, đúng hue/sat đang cài. Lớp FX chỉ chứa hiệu ứng, rồi overlay lên mắt đó. Preview phải cho thấy đúng ba lớp này trước khi đưa lên firmware.

Playbook port EMO: [`EMO_TO_VECTOR_PORTING_PLAYBOOK.md`](EMO_TO_VECTOR_PORTING_PLAYBOOK.md).  
Quy trình intent: [`ACTION_SELF_CONTROL_PLAYBOOK.md`](ACTION_SELF_CONTROL_PLAYBOOK.md).  
Lưu ý ghost/viền mắt khi tách FX (Christmas + chung): [`EMO_EYE_FX_EXTRACTION_NOTES.md`](EMO_EYE_FX_EXTRACTION_NOTES.md).

---

## 1. Ba lớp phải tách

Mỗi frame preview có ba ảnh cùng kích thước OLED, cùng chỉ số frame:

| Lớp | Nội dung | Nền |
|-----|----------|-----|
| Mắt | Mắt vẽ bằng code, pose lấy từ clip gốc (offset, squash, híp, ẩn) | Đen |
| FX | Chỉ hiệu ứng | Đen. Pixel đen là trong suốt khi ghép |
| Ghép | Mắt code, rồi FX đè lên | Đen |

OLED Vector là **184×96**. Mọi PNG của ba lớp phải đúng kích thước này.

Mắt preview và mắt trên robot phải cùng tỷ lệ với mắt gốc lúc robot đứng yên. Mắt danh nghĩa của ProceduralFace chỉ là 43×57. Mặt trung tính `anim_neutraleyes_01` nhân thêm `EyeScaleX` ≈ 1.52 và `EyeScaleY` ≈ 1.15, nên mỗi mắt idle rộng và cao khoảng 65 px. Vẽ preview hoặc ép `EyeScaleX = 1` thì mắt trên GIF và trên robot nhỏ hơn mắt gốc. Pose được kéo vào trong thì giữ khe giữa hai mắt, khoảng 10 px, để mắt to không dính nhau. GIF 3 cột vẽ trên canvas 184×96 rồi phóng đều, không đổi tỷ lệ mắt.

Mắt trên lớp mắt và lớp ghép phải đổi theo màu đang xem. Preview tối thiểu hai màu: teal và đỏ. Mắt đỏ ở lại đỏ khi đạn bay qua.

Lớp FX giữ màu gốc của súng, đạn, vệt đạn, vòng, vết nứt. Màu mắt không được nướng vào lớp này.

---

## 2. Lớp FX được giữ gì

Clip còn nguyên mắt, ví dụ miss `gesture_gun_dodge1` và đoạn đạn bay của hit:

- Thân súng, nòng, viên đạn.
- Highlight sáng của thân đạn.
- Vệt đạn xanh trắng phía sau viên đạn, và cổ nối màu olive giữa vệt đó với viên đạn.
- Vệt khói / chuyển động thuộc về súng, nằm ngoài vùng mắt.

Clip vỡ, ví dụ hit sau khi đạn tới mắt:

- Vết lõm, mảnh vỡ, vòng xoáy, tia.
- Mắt còn lại do code vẽ theo dáng híp. Lớp FX không mang mắt híp của clip gốc.

Sau khi viên đạn bay khỏi mặt, lớp FX của miss để trống. Với `gesture_gun_dodge1`, các frame từ 062 trở đi không còn súng hay đạn, nên FX trống là đúng.

---

## 3. Viền mắt cũ hay dính vào FX

Frame gốc vẽ mắt và hiệu ứng chung một ảnh. Khi tách, viền mắt cũ dễ đi theo viên đạn.

Hai chỗ màu làm bộ lọc thô bị lừa:

1. **Highlight mắt cyan-trắng.** `is_white` nhận pixel kiểu `(147, 224, 220)` vì đỏ, lục, lam đều cao. `is_cyan` lại trả về sai khi pixel đã là trắng. Highlight mắt vì thế bị coi là đạn hoặc tia sáng.
2. **Bóng và viền mắt xám olive.** Pixel kiểu `(98, 98, 79)` hoặc `(146, 147, 101)` qua được `is_gun`, vì đỏ cao hơn lam. Viền này không phải thân súng.

Viền đó còn dính viên đạn thành một khối, hoặc tự thành một mảnh nhỏ. Luật “giữ khối nhỏ giống viên đạn” sẽ giữ luôn mảnh viền. Lúc đạn vừa tách, cột FX hiện lại bóng mắt cũ: một cung chữ C, một vành sáng, hoặc một mảng xám cạnh chỗ mắt vừa đứng.

Nhìn lướt trên nền đen thường không thấy viền nhạt. Phải phóng to và tăng sáng cột FX, rồi đối chiếu từng frame với PNG nguồn.

Các frame miss cần xem kỹ khi đạn tách: **032, 035, 037, 039, 040, 050**. Frame 040 từng còn vành chữ C ở khoảng x 70–85, trong khi viên đạn đã sang phải. Frame 032 từng còn bóng mắt nhạt cạnh mắt trái.

Cùng bộ tách được dùng cho đoạn đạn bay của hit, nên sửa miss thì phải xem lại FX hit ở các frame bay tương ứng.

---

## 4. Cách tách lớp FX cho clip còn nguyên mắt

Làm theo `extract_intact_fx` trong `build_code_eyes_preview.py`. Thứ tự dưới đây là quy tắc, không phải danh sách pixel để copy tay.

### 4.1 Loại màu mắt trước

Bỏ pixel đen, pixel quá tối, và mọi pixel thuộc mắt gốc:

- `is_cyan`
- `is_eye_fringe`
- highlight mắt: lục ≥ 130, lam ≥ 120, lục hơn đỏ ít nhất 16, lam hơn đỏ ít nhất 6, lục và lam gần nhau

Highlight mắt bị loại ở bước này, dù `is_white` đang nhận nó.

Mask mắt dựng từ ba nhóm màu trên, rồi nới vài pixel để phủ viền quanh mắt.

### 4.2 Lấy thân súng và thân đạn từ màu ấm

Thân súng và thân đạn là màu cam ấm: đỏ ≥ 70, đỏ hơn lục ít nhất 6, đỏ hơn lam ít nhất 18.

- Co mask màu ấm 1 pixel để lấy lõi đặc.
- Bỏ lõi dưới 10 pixel.
- Bỏ vệt ấm quá mỏng, vì đó là khói chứ không phải thân súng hay thân đạn.
- Nới lõi 3 pixel thành vùng thân. Màu ấm nằm trong vùng này được giữ, kể cả khi vùng đó chồng lên mắt. Viên đạn đang che mắt vẫn phải còn nguyên thân.

### 4.3 Cạnh mắt chỉ giữ highlight của đạn hoặc nòng

Pixel nằm trong vùng thân và sát mask mắt chỉ được giữ khi là thân ấm, highlight đạn, hoặc trắng rất sáng mà đỏ không kém lục quá nhiều.

Xám, olive, và trắng ngả cyan sát mắt bị loại. Đây là viền mắt, không phải mép đạn.

Pixel ứng viên nằm ngoài mask mắt được giữ, để vệt khói của súng ở xa mắt không bị mất. Frame đầu clip miss, khoảng 000–008, phải còn cả khẩu súng. Bộ lọc cũ từng làm frame 006–007 gần như mất súng vì khối súng cộng vệt khói bị chấm là không đủ đặc.

### 4.4 Trả lại vệt đạn, không trả lại vành mắt

Vệt đạn là dải xanh trắng nằm sau viên đạn. Điều kiện màu:

- lục hơn đỏ ít nhất 6
- lam ≥ 125
- kênh sáng nhất ≥ 140
- đỏ ≥ 110
- lục không vượt lam quá 55

Highlight xám của viền mắt thường có đỏ ≥ lục, nên không lọt vào nhóm vệt đạn.

Chỉ xét vệt trong làn ngang của viên đạn: cao hơn và thấp hơn thân đạn vài pixel, kéo về phía sau tối đa khoảng 36 pixel.

Một cụm vệt chỉ được nhận khi:

- có ít nhất 12 pixel và rộng ít nhất 8 pixel
- là dải ngang. Cung cao hơn rộng từ 4 pixel trở lên, và cao từ 14 pixel, là vành mắt
- mép phải của cụm còn gần thân đạn, trong khoảng 16 pixel, và chồng theo chiều dọc với thân đạn

Mảnh 1–2 pixel màu xanh nằm trên mép mắt, như frame miss 032 tại x 78, bị loại vì quá nhỏ.

### 4.5 Nối cổ vệt với viên đạn

Giữa dải vệt xanh và thân đạn còn một đoạn olive ngắn. Đoạn này không qua bộ lọc vệt xanh, nên nếu bỏ thì vệt bị đứt khỏi viên đạn.

Chỉ lấp đoạn đó sau khi đã nhận được một cụm vệt hợp lệ. Vùng lấp chạy từ mép phải của cụm vệt tới sát thân đạn, trong cùng dải cao với vệt và viên đạn. Pixel cyan của mắt vẫn bị loại.

Không có cụm vệt hợp lệ thì không lấp. Nhờ vậy vành mắt ở các frame đạn đã tách không được kéo trở lại.

### 4.6 Giữ cụm cuối cùng

Sau khi gom pixel:

- Cụm có ít nhất 8 pixel màu ấm thì giữ. Đây là súng hoặc đạn.
- Cụm có ít nhất 12 pixel đã được nhận là vệt đạn thì giữ, kể cả khi cụm đó chồng lên mắt vừa bị đạn rời khỏi.
- Cụm khác chỉ giữ khi có ít nhất 16 pixel và không chạm mask mắt đã nới rộng.

Không dùng lại luật cũ “khối nhỏ, đặc, kích thước giống viên đạn thì giữ”. Luật đó giữ luôn mảnh viền mắt.

---

## 5. Cách tách lớp FX cho clip vỡ

Clip vỡ đi đường `extract_fx(..., shatter=True)`.

- Bỏ fill mắt, fringe, và vùng mắt đã nới, gồm cả viền sáng.
- Mắt còn lại, viền, và bóng của mắt đó bị bỏ. Code vẽ mắt Vector híp theo pose.
- Giữ vết nứt, mảnh, vòng, và phần súng hoặc đạn còn trên frame.
- Mảnh vỡ màu cyan chỉ giữ khi nằm ngoài mask mắt. Cyan nằm trong mask mắt là mắt cũ.

Hit của mẫu này: đạn `gesture_gun_dodge1` bay sang phải tới mắt phải, frame 000–059, mắt đứng yên. Sau đó `gesture_gun` từ frame 005, lật ngang, để vết lõm nằm bên phải. Frame 000–004 của `gesture_gun` vẫn là cận cảnh khẩu súng, không phải lúc vỡ.

Cột FX của hit cũng phải sạch mắt gốc: đầu clip không còn bóng đen viền sáng, lúc vỡ không còn mắt híp cyan của clip gốc.

---

## 6. Ghép FX lên mắt

Ghép chỉ lấy pixel từ lớp FX đã tách. Lớp ghép không được tự lấy thêm pixel từ frame gốc.

Khi FX chồng lên mắt code:

- Giữ thân súng và thân đạn.
- Bỏ khói mỏng và viền tối nằm trên mắt.
- Pixel mờ không đủ sáng thì để mắt live hiện ra.

Nếu cột FX còn viền mắt, cột ghép sẽ lộ viền đó cạnh mắt code. Sửa ở bước tách. Đừng che bằng bước ghép.

---

## 7. Xuất GIF 3 cột

Mỗi clip mắt phải có một GIF 3 cột. Đây là file duyệt chính.

| Clip | File |
|------|------|
| Hụt | `miss_eyes_fx_composite.gif` |
| Trúng | `hit_eyes_fx_composite.gif` |

Thứ tự cột, từ trái sang phải:

1. **Mắt** — chỉ mắt code.
2. **FX** — chỉ hiệu ứng trên nền đen.
3. **Ghép** — mắt code cộng FX.

Ba cột lấy cùng một chỉ số frame. Mắt trên cột trái và cột phải cùng pose, cùng màu.

Quy cách đang dùng trong `side_by_side`:

| Mục | Giá trị |
|-----|---------|
| Frame gốc | 184×96 |
| Phóng GIF 3 cột | ×2, nearest neighbor, ra 368×192 mỗi cột |
| Khe giữa hai cột | 4 pixel |
| Màu khe và nền sheet | `(12, 12, 12)` |
| Kích thước GIF | 1112×192 |
| Thời gian mỗi frame | 66 ms, tương ứng 15 fps |
| Màu mắt trên GIF 3 cột | teal |
| Lặp | vô hạn |

Ngoài GIF 3 cột, vẫn xuất các GIF riêng để xem từng lớp:

- `{clip}_eyes_teal.gif`, `{clip}_eyes_red.gif`
- `{clip}_fx.gif`
- `{clip}_composite_teal.gif`, `{clip}_composite_red.gif`
- `{clip}_composite_teal_1x.gif`, `{clip}_composite_red_1x.gif` ở đúng 184×96

GIF mắt, FX, và ghép riêng đang phóng ×3. GIF 1× dùng để đối chiếu đúng pixel OLED.

Thư mục PNG là bản gốc để soi lỗi: `{clip}_eyes_teal/`, `{clip}_fx/`, `{clip}_composite_teal/`, và các thư mục đỏ tương ứng. GIF có thể gộp frame giống nhau và làm tròn thời gian. Khi nghi một frame, mở PNG cùng số frame.

Tái tạo mẫu né đạn:

```bash
cd docs/assets/dodge-gun
python3 build_code_eyes_preview.py
```

Clip mới cũng xuất cùng bộ file: PNG ba lớp, GIF từng lớp, GIF 1× của bản ghép, và GIF 3 cột. Đặt GIF 3 cột cạnh các GIF kia, tên kết thúc bằng `_eyes_fx_composite.gif`.

---

## 8. Cách duyệt GIF 3 cột

Mở GIF 3 cột và xem cột giữa trước, rồi mới xem cột ghép.

Clip miss:

- Đầu clip, cột giữa là súng và vệt khói của súng. Không có khung mắt, không có vành sáng hình mắt.
- Khi đạn còn dính mắt, cột giữa được có vệt đạn. Vệt đó là dải ngang sau viên đạn.
- Khi đạn tách ra, cột giữa chỉ còn viên đạn, và vệt ngắn nếu frame gốc còn vệt. Không còn bóng mắt, không còn cung viền, không còn chấm xám cạnh mắt cũ.
- Cột trái và cột phải cho thấy mắt code né theo đạn. Mắt trên cột ghép là mắt code, không phải mắt cyan của clip gốc.
- Sau khi đạn ra khỏi mặt, cột giữa đen.

Clip hit:

- Đoạn bay dùng cùng luật cột giữa như miss.
- Vết lõm nằm cùng phía với hướng đạn bay tới.
- Mắt còn lại trên cột ghép là mắt Vector híp.
- Cột giữa lúc vỡ không mang mắt híp hay viền mắt của clip gốc.

Xem thêm bản đỏ của GIF ghép. Mắt đỏ phải giữ đỏ trên suốt clip.

Frame nên mở lại bằng PNG, phóng to và tăng sáng cột FX:

| Clip | Frame |
|------|--------|
| Miss, súng | 003, 006 |
| Miss, còn vệt | 015, 020, 024 |
| Miss, đạn vừa tách | 032, 035, 040, 050 |
| Miss, đạn đã qua mắt phải | 058, 060 |
| Miss, hết đạn | 062 |
| Hit, đầu đoạn vỡ | frame preview ngay sau đoạn bay |

Preview chỉ được coi là xong khi cột giữa của GIF 3 cột sạch viền mắt cũ trên các frame này, và cột ghép vẫn thấy mắt code đúng màu.

---

## 9. Preview chỉ là mock để duyệt

GIF 3 cột dùng để chốt hình trước khi ship. Cột phải đã phủ FX lên mắt vẽ bằng code. Mắt trong GIF do script PIL vẽ theo pose, chưa phải renderer trên robot.

Robot phải làm cùng ba lớp đó:

- ProceduralFace live vẽ mắt, đúng hue/sat đang cài và đúng kích thước mắt Vector.
- Sprite FX lấy từ lớp đã tách. Pixel đen là trong suốt.
- Mắt né, híp, hoặc ẩn thì đổi tham số ProceduralFace cùng số frame với FX.
- Không `DisplayFaceImageRGB` cả mặt bằng PNG đã nướng mắt. Đường đó tắt KeepFaceAlive, thay cả OLED, và làm mắt đỏ thành mắt đã bake.

Mẫu duyệt: `docs/assets/dodge-gun/code-eyes-preview/`. Pack teal cũ trong `hybrid/hit_teal` và `hybrid/miss_teal` đã nướng mắt vào PNG. Không lấy pack đó làm mẫu cho tính năng mới.

Quy tắc này áp dụng cho mọi intent hành động có mắt. Playbook: [`EMO_TO_VECTOR_PORTING_PLAYBOOK.md`](EMO_TO_VECTOR_PORTING_PLAYBOOK.md), [`ACTION_SELF_CONTROL_PLAYBOOK.md`](ACTION_SELF_CONTROL_PLAYBOOK.md), [`SELF_CONTROL_INTENT_RULES.md`](SELF_CONTROL_INTENT_RULES.md).

---

## 10. Đưa lên robot: mắt live + overlay FX

Đây là đường chạy trên robot cho Hands Up hit/miss, và là mẫu để copy khi tính năng sau cũng giữ mắt live rồi phủ FX.

### 10.1 Hai process

| Process | Việc |
|---------|------|
| `vic-cloud` | Đọc pack FX + pose. Mỗi frame ghi pose, rồi gửi PNG FX đã đổi sang RGB565 qua `DisplayFaceImageRGB`. |
| `vic-anim` | Khi thấy cờ overlay: không `SetFaceImage`, không tắt KeepFaceAlive. Mỗi tick vẽ ProceduralFace theo pose, rồi dán pixel FX khác 0 lên trên. |

`DisplayFaceImageRGB` vẫn là ống gửi pixel. Khác biệt nằm ở cờ. Không có cờ thì `vic-anim` giữ hành vi cũ: nhận đủ chunk RGB thì thay cả mặt. Có cờ thì cùng các chunk đó được hiểu là lớp FX.

Mỗi frame FX đi qua engine thành khoảng 30 gói 1209 byte. Nếu `vic-anim` đang chờ loa và không đọc socket, các gói này làm socket đầy và engine cắt kết nối. Vòng chờ loa phải gọi `DrainEngineMessages()`. Quy tắc và log đã đo: [`SELF_CONTROL_INTENT_RULES.md`](SELF_CONTROL_INTENT_RULES.md) mục 4.1.

Stock firmware không ghép được kiểu này. Gửi FX-only bằng `DisplayFaceImageRGB` trên firmware cũ sẽ thay mắt bằng ảnh FX, và pixel đen che mắt.

### 10.2 File điều khiển

Thư mục `/run/vic-cloud` phải có trước khi ghi. `vic-cloud` tạo bằng `MkdirAll`.

| File | Ai ghi | Ý nghĩa |
|------|--------|---------|
| `/run/vic-cloud/face-fx-overlay` | `vic-cloud` tạo lúc bắt đầu clip, xóa lúc hết clip | `vic-anim` kiểm tra bằng `access(..., F_OK)`. Có file thì vào chế độ overlay. |
| `/run/vic-cloud/face-fx-pose` | `vic-cloud` ghi mỗi frame | Một dòng text. `vic-anim` đọc mỗi tick. |

Dòng pose, đúng 8 số, cách nhau bằng khoảng trắng:

```text
leftOx leftOy leftSquash leftVis rightOx rightOy rightSquash rightVis
```

| Trường | Đơn vị | Cách `vic-anim` áp dụng |
|--------|--------|-------------------------|
| `ox`, `oy` | pixel, cộng vào tâm mắt danh nghĩa | `EyeCenterX/Y += ox/oy`. `EyeCenterX/Y` đã là lệch pixel so với tâm danh nghĩa. |
| `squash` | hệ số | `EyeScaleY *= squash`. Sàn 0.15 để mắt híp không biến mất. |
| `vis` | `1` hoặc `0` | `0` thì `EyeScaleX = EyeScaleY = 0`, mắt đó ẩn. |

Ghi pose bằng file tạm rồi `rename`, để `vic-anim` không đọc được nửa dòng. Ghi pose frame 0 trước, rồi mới tạo cờ overlay.

Ví dụ frame hit 60, mắt phải ẩn, mắt trái híp:

```text
6.030 18.130 0.770 1 0.000 0.000 1.000 0
```

Tâm danh nghĩa V2, dùng khi đọc pose hoặc khi đối chiếu preview:

- OLED 184×96
- khoảng cách hai tâm 92
- mắt trái x = 46, mắt phải x = 138, y = 48
- mắt danh nghĩa rộng 43, cao 57, bo góc 11
- mắt gốc lúc idle lấy scale của mặt trung tính: ngang ≈ 1.52, dọc ≈ 1.15, tức khoảng 65×65 px. Đây mới là cỡ mắt phải giữ khi vẽ show.

`ox`/`oy` trong JSON pose là lệch so với tâm danh nghĩa đó. Preview lưu thêm `cx`/`cy` tuyệt đối để vẽ mock. Robot chỉ cần `ox`, `oy`, `squash`, `visible`.

Pose 11 số của Christmas đặt `EyeCenterX/Y` bằng `ox`/`oy`, giữ `EyeScaleX` và `EyeScaleY` của mặt trung tính, rồi nhân chiều cao với squash. Không cộng `ox`/`oy` lên tâm mặt trung tính: mặt đó đã lệch vào trong khoảng 8 px và mắt đã rộng 1.52 lần, cộng thêm thì hai mắt dính nhau. Nếu khe còn dưới 10 px thì đẩy mỗi mắt ra ngoài một nửa phần thiếu.

### 10.3 `vic-anim` làm gì mỗi lần

Code: `anki/victor/animProcess/src/cozmoAnim/animation/animationStreamer.cpp`.

1. Nhận đủ chunk `DisplayFaceImageRGB`.
2. Nếu có `/run/vic-cloud/face-fx-overlay`, copy RGB565 vào `_faceFxOverlay`. Không gọi `EnableKeepFaceAlive(false)`, không `SetFaceImage`.
3. Trong `Update()`, ngay trước `SendAnimationMessages`, gọi `ApplyFaceFxOverlay`.
4. `ProceduralFace::Reset()` lấy mặt trung tính Vector. `DrawFace` tô bằng hue/sat global hiện tại, nên mắt đỏ vẫn đỏ.
5. Áp pose. `GetStreamableFace` vẽ mắt vào buffer gửi OLED.
6. Với từng pixel, nếu RGB565 của FX khác 0 thì ghi đè lên mắt. Pixel 0 giữ mắt live.
7. `haveFaceToSend = true`, kể cả khi tick đó animation không có face keyframe. Overlay phải thắng mặt animation đang stream.
8. Khi cờ biến mất, nếu overlay vừa chạy thì vẽ lại ProceduralFace trung tính một lần rồi xóa trạng thái overlay. Cần bước này vì `anim_voice_hands_up_lower_01` chỉ có lift và head, không có track mắt. Không vẽ lại thì frame vỡ cuối cùng nằm lại trên OLED.

Trong lúc cờ còn, mỗi tick anim đều gửi mặt overlay. Mắt không chớp về frame animation cũ giữa hai frame FX.

### 10.4 `vic-cloud` làm gì mỗi clip

Code: `anki/vic-cloudless/internal/xiaozhi/hands_up_face.go`. Hàm phát là `playHybridFace`. Tên cũ được giữ, đường chạy mới không đọc pack hybrid.

Thứ tự:

1. Lấy clip đã preload. Cache miss thì `loadLiveFxClip`.
2. Thiếu pack thì log và bỏ OLED. Không fallback sang PNG đã nướng mắt.
3. Ghi pose frame 0.
4. Tạo cờ overlay.
5. Mỗi frame: ghi pose, gửi RGB565 FX, chờ cho đủ 66 ms.
6. Hit: frame 60 phát `hands_up_bang.pcm`. Frame 0–59 là đoạn đạn bay. Frame 60 trở đi là đoạn vỡ.
7. Miss và hit đều phát `hands_up_dodge.pcm` lúc bắt đầu clip, từ `resolveDodgeGun`.
8. Frame cuối giữ thêm 700 ms.
9. Xóa cờ và file pose.

Preload chạy khi READY xong, để bang xong là OLED chạy ngay. Preload gọi `PreloadHandsUpHybrid`, hàm này giờ nạp `live_fx`.

RGB565 do `putRGB565` ghi big-endian. `SendFaceDataAsChunks` đọc lại big-endian rồi gửi `u16`. Giữ đúng cặp này. Đổi một phía thì màu FX bị đảo byte.

Thời lượng trong request `DisplayFaceImageRGB` không giữ mặt khi đang overlay. `vic-anim` tự vẽ lại mỗi tick. Vòng 66 ms của `vic-cloud` chỉ quyết định lúc đổi frame FX và pose.

### 10.5 Pack asset trên robot

Mỗi clip gồm thư mục PNG FX và một file pose cùng số frame.

```text
live_fx/
  miss/000.png … 089.png     # 90 frame, 184×96, nền đen
  hit/000.png … 129.png      # 130 frame
  miss_pose.json
  hit_pose.json
```

Tên PNG đệm 3 chữ số để `sort.Strings` đúng thứ tự. `000.png` là frame 0.

JSON pose mà loader đọc:

```json
{
  "frames": [
    {
      "eyes": {
        "left":  {"ox": 0.0, "oy": 0.0, "squash": 1.0, "visible": true},
        "right": {"ox": 0.0, "oy": 0.0, "squash": 1.0, "visible": true}
      }
    }
  ]
}
```

Các field khác trong file preview (`cx`, `cy`, `w`, `h`, `phase`, `shatter`) được bỏ qua. Số phần tử `frames` phải bằng số PNG. Lệch thì clip không phát.

`vic-cloud` tìm pack theo thứ tự:

1. `/anki/data/assets/cozmo_resources/cloudless/sfx/hands_up/live_fx`
2. `/anki/data/assets/cozmo_resources/wireos-sfx/hands_up/live_fx`
3. `/anki/data/assets/cozmo_resources/cloudless/wireos-sfx/hands_up/live_fx`
4. `wireos-sfx/hands_up/live_fx` cạnh process, chỉ hữu ích khi chạy thử trên máy build
5. `docs/assets/dodge-gun/code-eyes-preview/robot_pack`

Nguồn trong repo:

- Script preview ghi `docs/assets/dodge-gun/code-eyes-preview/robot_pack/`
- Cùng lúc copy sang `anki/vic-cloudless/wireos-sfx/hands_up/live_fx/`

PNG trong pack robot phải trùng byte với `miss_fx/` và `hit_fx/` đã duyệt. Pack chỉ chứa FX. Không copy `miss_composite_*` hay `hit_teal` lên robot cho đường này.

### 10.6 Pose của clip né đạn đã duyệt

Miss, 90 frame: mắt né theo pose `gesture_gun_dodge1` suốt clip. Frame 30 mắt phải lệch khoảng `ox=-14`, `oy=17`. Frame 59 hai mắt lệch khoảng `ox=24`.

Hit, 130 frame:

- Frame 0–59: đoạn bay. Pose đã duyệt giữ mắt ở vị trí nghỉ, `ox=0`, `oy=0`, `squash=1`, cả hai mắt hiện. Đạn bay trên lớp FX.
- Frame 60: bắt đầu vỡ. Mắt phải `visible=false`. Mắt trái híp, `squash` khoảng 0.77 rồi xuống khoảng 0.33.
- Frame 60 cũng là lúc phát tiếng trúng.

Nếu sau này muốn mắt hit né trong đoạn bay, sửa pose preview, duyệt lại GIF 3 cột, xuất lại pack. Đừng sửa pose chỉ trên robot.

### 10.7 Tái tạo pack sau khi sửa preview

```bash
cd docs/assets/dodge-gun
python3 build_code_eyes_preview.py
```

Lệnh này xuất lại PNG ba lớp, GIF, GIF 3 cột, `robot_pack/`, và `anki/vic-cloudless/wireos-sfx/hands_up/live_fx/`.

Kiểm tra trước khi copy lên robot:

```bash
# số frame
ls docs/assets/dodge-gun/code-eyes-preview/miss_fx/*.png | wc -l    # 90
ls docs/assets/dodge-gun/code-eyes-preview/hit_fx/*.png | wc -l     # 130

# pack robot trùng lớp FX đã duyệt
cmp docs/assets/dodge-gun/code-eyes-preview/miss_fx/032.png \
    anki/vic-cloudless/wireos-sfx/hands_up/live_fx/miss/032.png
```

Soi PNG FX, không chỉ nhìn GIF. GIF có thể gộp frame giống nhau.

### 10.8 Build

`vic-cloud`:

```bash
export PATH="$HOME/.anki/go/dist/1.24.4/go/bin:$PATH"
go version    # phải là go1.24.4
cd anki/vic-cloudless
make vic-cloud
strings build/vic-cloud | grep -m1 go1.24.4
```

`Makefile` gọi `go` trên `PATH`. Máy này mặc định đang là Go 1.26, và Go 1.26 từng làm binary ARM segfault lúc start trên robot.

`vic-anim`:

```bash
cd anki/victor
export PATH="$HOME/.local/bin:$PATH"
./project/victor/scripts/victor_build_release.sh
```

Binary: `anki/victor/_build/vicos/Release/bin/vic-anim`.

Đổi overlay phải build cả hai. Chỉ thay `vic-cloud` thì firmware cũ vẫn coi RGB chunk là cả mặt. Chỉ thay `vic-anim` thì cloud cũ vẫn gửi PNG đã nướng mắt, và không tạo cờ overlay.

### 10.8.1 Lỗi build đã gặp, 2026-12-20

Hai lỗi này làm binary cũ vẫn nằm trên đĩa dù lệnh build đã chạy. Sau mỗi lần build, kiểm tra giờ sửa file và chuỗi trong binary. Đừng nhìn mỗi việc script đã thoát.

**`vic-anim`: `ImageRGB565` không có `IsAllocated()`**

Lần `victor_build_release.sh` đầu tiên thoát mã 1. `bin/vic-anim` vẫn là bản 2026-12-19, và `strings` không có `face-fx-overlay`.

Lỗi khi compile `animationStreamer.cpp`:

```text
error: no member named 'IsAllocated' in 'Anki::Vision::ImageRGB565'
```

`Vision::ImageRGB565` kế thừa `Array2d`. API đúng là `IsEmpty()`, không phải `IsAllocated()`. Bản đang chạy dùng:

```cpp
if (_faceFxOverlay.IsEmpty()) {
  _faceFxOverlay.Allocate(FACE_DISPLAY_HEIGHT, FACE_DISPLAY_WIDTH);
}
```

Constructor đã `Allocate` sẵn buffer này. Check `IsEmpty()` chỉ để phòng buffer bị mất.

Cách xác nhận build anim đã ăn code mới:

```bash
ls -l anki/victor/_build/vicos/Release/bin/vic-anim
strings anki/victor/_build/vicos/Release/bin/vic-anim | grep face-fx-overlay
```

Nếu compile một file để xem lỗi sớm:

```bash
cd anki/victor/_build/vicos/Release
ninja animProcess/CMakeFiles/victor_anim.dir/src/cozmoAnim/animation/animationStreamer.cpp.o
ninja vic-anim
```

`victor_build_release.sh` có thể configure lại CMake và compile lại nhiều file clad. Lần đó mất vài phút trước khi tới `animationStreamer.cpp`. Script thoát lỗi thì binary cũ vẫn còn, service trên robot không đổi.

**`vic-cloud`: `make` lấy Go trên `PATH`**

`anki/vic-cloudless/Makefile` gọi `go build`, không gắn sẵn Go 1.24.4. Trên máy này `go version` mặc định là `go1.26.8`. Lần `make vic-cloud` không sửa `PATH` đã ra binary chứa `go1.26.8`. Go 1.26 từng làm `vic-cloud` ARM segfault lúc start trên robot.

Phải đưa Go của Victor lên đầu `PATH` trước khi `make`:

```bash
export PATH="$HOME/.anki/go/dist/1.24.4/go/bin:$PATH"
go version
cd anki/vic-cloudless
make vic-cloud
strings build/vic-cloud | grep -m1 go1.24.4
```

`strings ... | grep go1.` phải ra `go1.24.4`. Thấy `go1.26` thì chưa được copy binary đó lên robot.

Host `go test ./internal/xiaozhi` cũng không phải cách build robot. Package đó cần `vosk_api.h`, máy này không có header đó. Test overlay trên host dùng `docs/assets/dodge-gun/test_live_fx_overlay_gif.py`.

### 10.9 Copy lên robot

Ưu tiên scp từng artifact. Full `victor_deploy_run` xóa `cloudless`. Full `vic-cloudless/deploy.sh` xóa cả thư mục `cloudless` rồi chỉ chép lại `en-US`, nên SFX và `live_fx` phải copy lại sau đó.

```bash
IP=192.168.x.x
KEY=~/ssh_root_key

ssh -i "$KEY" root@$IP 'mount -o rw,remount /'

# vic-anim trước, vì cloud mới gửi FX-only
# scp thẳng đè binary đang chạy từng bị "dest open Failure" trên .45.
# Chép vào /tmp, stop service, rồi mv.
scp -i "$KEY" anki/victor/_build/vicos/Release/bin/vic-anim root@$IP:/tmp/vic-anim
ssh -i "$KEY" root@$IP 'systemctl stop vic-anim && mv /tmp/vic-anim /anki/bin/vic-anim && chmod +x /anki/bin/vic-anim && systemctl start vic-anim'

scp -i "$KEY" anki/vic-cloudless/build/vic-cloud root@$IP:/tmp/vic-cloud

ssh -i "$KEY" root@$IP 'mkdir -p /anki/data/assets/cozmo_resources/cloudless/sfx/hands_up'
rsync -e "ssh -i $KEY" -a \
  anki/vic-cloudless/wireos-sfx/hands_up/live_fx \
  root@$IP:/anki/data/assets/cozmo_resources/cloudless/sfx/hands_up/
# PCM vẫn nằm cạnh live_fx, không nằm trong live_fx
rsync -e "ssh -i $KEY" -a \
  anki/vic-cloudless/wireos-sfx/hands_up/*.pcm \
  root@$IP:/anki/data/assets/cozmo_resources/cloudless/sfx/hands_up/

ssh -i "$KEY" root@$IP 'systemctl stop vic-cloud && mv /tmp/vic-cloud /anki/bin/vic-cloud && chmod +x /anki/bin/vic-cloud && systemctl start vic-cloud'
```

Sau restart, đợi `vic-cloud` listen lại rồi mới test. Chi tiết service: [`WIREOS_BUILD_GUIDE.md`](WIREOS_BUILD_GUIDE.md) mục 8.1 và [`voice-show-actions-hands-up-2026-12-19.md`](voice-show-actions-hands-up-2026-12-19.md).

### 10.10 Cách biết robot đang chạy đúng đường

Log `vic-cloud`:

```text
live FX preload ready hit=130 miss=90
playing live ProceduralFace + FX hit (130 frames @ 15fps, eye hue=... sat=... cache)
```

Nếu thấy `live FX pack missing` thì pack chưa nằm đúng thư mục. Nếu OLED hiện cả mặt FX trên nền đen và mắt biến mất, robot vẫn đang chạy `vic-anim` cũ.

Trên robot, trong lúc clip đang chạy:

```bash
ls -l /run/vic-cloud/face-fx-overlay /run/vic-cloud/face-fx-pose
cat /run/vic-cloud/face-fx-pose
ls /anki/data/assets/cozmo_resources/cloudless/sfx/hands_up/live_fx/hit | wc -l
```

Hết clip thì hai file trong `/run/vic-cloud` phải biến mất, và mắt live hiện lại.

Bang phải cắt cửa chờ ngay, không đợi hết 10s. Log cloud khi nhận được bang:

```text
[DodgeGun] listen end reason=bang bang=true peak=... animMax=...
```

`reason=timeout bang=false` nghĩa là `vic-anim` không ghi `/run/vic-cloud/dodge-gun-bang`. Xem `animMax=` và `/var/log/messages` dòng `MicDataProcessor.DodgeGunBang`. Ngưỡng và đèn nháy: [`voice-show-actions-hands-up-2026-12-19.md`](voice-show-actions-hands-up-2026-12-19.md).

Checklist nhìn OLED:

- Đổi màu mắt sang đỏ, chạy lại. Mắt trên hit và miss vẫn đỏ. Súng và đạn giữ màu gốc.
- Kích thước mắt là mắt Vector, không phải mắt EMO nhỏ.
- Miss: mắt né cùng lúc đạn bay. Khi đạn tách khỏi mắt, không còn vành mắt cũ.
- Hit: frame 60 mắt phải biến mất, mắt trái híp, vết lõm nằm bên phải.
- Hết clip, mắt về mặt live. Không đứng ở frame vỡ.
- Không có khoảng chớp giữa mắt live và một frame đã bake mắt.

### 10.11 Làm tính năng mắt + FX lần sau

Làm đủ các bước này, theo thứ tự:

1. Tách FX và pose theo mục 1–8. Vẽ mắt preview đúng cỡ mắt gốc idle, khoảng 65 px, rồi duyệt GIF 3 cột, teal và đỏ.
2. Xuất pack robot: thư mục PNG FX nền đen, JSON pose cùng số frame. Không bake mắt.
3. Tái sử dụng cờ `/run/vic-cloud/face-fx-overlay` và file pose 8 số. Tính năng mới không cần thêm message CLAD nếu vẫn phát từng frame RGB565 qua `DisplayFaceImageRGB`.
4. `vic-cloud` ghi pose trước, tạo cờ sau, xóa cờ khi xong, kể cả khi lỗi giữa clip.
5. Nếu animation kết thúc không có track mắt, giữ bước vẽ lại ProceduralFace khi cờ biến mất.
6. Preload pack trước lúc cần hiện OLED, để sự kiện mở màn không phải chờ decode PNG.
7. Build cả `vic-cloud` và `vic-anim`. Deploy `vic-anim` trước.
8. Test lại bằng mắt đỏ. Mắt đổi màu theo cài đặt thì đường overlay đang đúng. Mắt giữ một màu đã bake thì vẫn đang thay cả mặt.

Chỉ dùng `DisplayFaceImageRGB` thay cả mặt khi show cố ý chiếm OLED và không giữ mắt live, ví dụ một số sprite full-face. Intent hành động có mắt thì đi đường overlay ở mục 10.

Code mẫu đang chạy:

- `anki/vic-cloudless/internal/xiaozhi/hands_up_face.go`
- `anki/vic-cloudless/cloud/dodge_gun_hooks.go`
- `anki/victor/animProcess/src/cozmoAnim/animation/animationStreamer.cpp`
- `docs/assets/dodge-gun/build_code_eyes_preview.py`

### 10.12 Test host xuất GIF overlay

Trước khi deploy, chạy test này trên máy build. Nó đọc đúng pack robot `anki/vic-cloudless/wireos-sfx/hands_up/live_fx/`, ghi dòng pose 8 số giống `vic-cloud`, đọc lại dòng đó giống `vic-anim`, đổi FX sang RGB565, rồi coi pixel RGB565 bằng 0 là trong suốt.

```bash
python3 docs/assets/dodge-gun/test_live_fx_overlay_gif.py
```

Test pass khi pack trùng lớp FX đã duyệt, pose hit frame 60 ẩn mắt phải, mắt đỏ vẫn đỏ ở chỗ FX trong suốt, và GIF được ghi ra.

Mở các GIF này:

| File | Xem gì |
|------|--------|
| `docs/assets/dodge-gun/live-fx-overlay-test/preview/miss_eyes_fx_composite.gif` | 3 cột hụt: mắt \| FX \| ghép |
| `docs/assets/dodge-gun/live-fx-overlay-test/preview/hit_eyes_fx_composite.gif` | 3 cột trúng |
| `docs/assets/dodge-gun/live-fx-overlay-test/preview/miss_composite_red.gif` | Hụt, mắt đỏ |
| `docs/assets/dodge-gun/live-fx-overlay-test/preview/hit_composite_red.gif` | Trúng, mắt đỏ |

Frame PNG để soi nằm trong `live-fx-overlay-test/miss/` và `live-fx-overlay-test/hit/`, ví dụ `miss_032_sheet.png` và `hit_060_sheet.png`.

Test này kiểm tra pack, pose, và luật ghép RGB565. Mắt trên GIF do renderer preview vẽ, chưa phải ảnh chụp OLED. Hình mắt ProceduralFace trên robot có glow và mí riêng. Sau khi deploy vẫn phải nhìn robot, nhất là mắt đỏ.
