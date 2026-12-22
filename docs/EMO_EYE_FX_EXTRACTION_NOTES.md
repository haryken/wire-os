# Lưu ý khi tách hiệu ứng khỏi mắt EMO (hybrid OLED)

**Ngày:** 2026-12-22  
**Dùng khi:** làm hoạt cảnh mắt mới kiểu né đạn / Christmas — mắt Vector vẽ bằng code, còn hiệu ứng EMO tách thành lớp FX phủ lên.  
**Mẫu liên quan:**
- Né đạn (đã duyệt): [`EYE_FX_SPLIT_PREVIEW.md`](EYE_FX_SPLIT_PREVIEW.md)
- Christmas (FX **vẽ lại**, không tách mắt): `docs/assets/christmas-song/` + [`voice-show-actions-christmas-song-2026-12-22.md`](voice-show-actions-christmas-song-2026-12-22.md)

Trên OLED, pixel đen của lớp FX = trong suốt. Mọi bóng / viền mắt EMO còn sót trên cột FX sẽ đè lên mắt ProceduralFace và nhìn như “mắt cũ lòi ra”.

---

## 1. Vì sao mắt cũ hay còn sót

Frame EMO là **một ảnh đã nướng** mắt + FX. JPEG/MJPEG làm:

| Hiện tượng | Trông như gì trên cột FX | Hay bị nhầm thành |
|------------|--------------------------|-------------------|
| Fill mắt cyan / vàng | Mảng đặc | Thường lọc được bằng color key |
| **Viền / fringe JPEG** quanh plate | Vành mờ, cung chữ C, “bóng” hình mắt | Hạt sáng, bokeh, dây treo |
| Highlight mắt (cyan-trắng) | Điểm sáng trên vành | Snowflake / spark |
| Mắt đổi màu giữa clip (cyan → vàng) | Plate vàng + viền olive | Quả châu vàng / vàng kim |
| Ornament / đạn đè lên mắt | Pixel FX đúng nằm trong ROI mắt | Bị xóa nếu punch quá mạnh |

Chỉ `is_cyan` / `is_yellow` **không đủ**. Viền nhạt `max(c) < ~90` và plate vàng gần màu quả châu là hai chỗ dễ fail nhất.

---

## 2. Checklist trước khi duyệt cột FX

Với **mọi** show hybrid mới:

1. Xuất GIF 3 cột: **eyes | FX | comp** (teal + đỏ tối thiểu).  
2. Xem cột **FX một mình** trên nền đen — phóng to / tăng sáng. Nhìn lướt thường **không thấy** viền mờ.  
3. Quét các frame mắt lớn / FX đè mắt / mắt đổi màu.  
4. Cột FX **không** được còn:
   - hai hình chữ nhật / squircle mờ đúng chỗ mắt  
   - vành sáng cyan/olive ôm quanh plate  
   - “lỗ mắt” rỗng nhưng còn biên  
5. Cột FX **được** giữ: quả châu, dây, hạt, bokeh, súng/đạn, vết nứt… kể cả khi chúng nằm **trên** vùng mắt.  
6. Comp: mắt code sắc; FX phủ lên, không tạo halo mắt cũ quanh mắt mới.

Chưa sạch cột FX → **không** nướng `live_fx` / không ship intent.

---

## 3. Chiến lược tách (thứ tự nên giữ)

Áp dụng chung; chi tiết né đạn nằm ở `EYE_FX_SPLIT_PREVIEW.md`, Christmas ở `build_christmas_preview.py`.

### 3.1 Tìm plate mắt (blob), không tin từng pixel lẻ

- Lấy connected component lớn trái/phải từ **plate đặc** (cyan hoặc vàng), không gộp fringe vào blob tracking nếu fringe làm dính quả châu vào mắt.  
- Dilate + (nếu cần) bbox pad quanh blob → vùng “punch” mắt.

### 3.2 Trong vùng mắt: chỉ giữ FX rõ

Trong ROI mắt (dilate / bbox):

- Xóa plate + fringe + pixel gần **median màu plate**.  
- Chỉ giữ pixel **khác plate rõ** *và* khớp luật ornament/đạn (tím/hồng, đỏ, trắng lạnh snowflake, vàng kim có contrast, xanh bokeh **không** teal…).  
- Tránh rule “green bokeh” quá rộng: teal dư `(150, 204, 172)` dễ bị giữ như hạt xanh.

### 3.3 Ngoài vùng mắt

- Xóa fill/fringe mắt lạc.  
- Giữ particle / glow còn lại.

### 3.4 Pass dọn ghost

Sau extract: bỏ component nhỏ/mờ mà màu **tealish / olive**, hoặc hình vành rỗng đúng chỗ mắt. Đừng xóa component sáng ấm (quả châu) chỉ vì nằm gần mắt.

### 3.5 Đừng để filter “giữ sáng” nuốt viền

`is_white` / “max cao” dễ giữ highlight mắt. Né đạn đã gặp `(147, 224, 220)`. Christmas: snowflake trắng lạnh ≠ plate vàng ấm — tách bằng quan hệ kênh B với R/G, không chỉ độ sáng.

---

## 4. Bài học Christmas (2026-12-22)

Nguồn: `Christmas_song.avi` → letterbox 184×96. Script: `docs/assets/christmas-song/build_christmas_preview.py`.  
Preview: `docs/assets/christmas-song/code-eyes-preview/preview/christmas_triple_*_stride.gif`.

| Việc đã gặp | Hệ quả |
|-------------|--------|
| Fringe rộng → nuốt quả châu trên mắt | FX trống / mất bauble |
| Punch yếu / chỉ color-key | Cột FX còn **bóng mờ border mắt EMO** |
| Plate vàng mid-song gần màu gold | Còn outline olive / mắt vàng sót |
| Rule green bokeh lỏng | Giữ mảng teal dư trong ROI mắt |
| Scrub component teal quá mạnh | Mất bauble; fringe vẫn sót ở frame khác |

**Quyết định 2026-12-22:** bỏ tách pixel. Cột FX vẽ lại lớp phủ cho giống clip (quả châu, dây, bokeh, vòng hạt, sao). Pose mắt vẫn lấy từ nguồn để nheo/mở khớp. Cột FX không được còn hình mắt EMO — lúc nheo, FX trống nếu clip chưa có quả châu.

So với né đạn: súng/đạn tách màu khỏi mắt rõ hơn; Christmas FX **nằm đè lên mắt** và đổi màu plate → tách JPEG không đủ sạch.

---

## 5. Khi làm hoạt cảnh mắt mới (quy trình ngắn)

1. Phân loại asset: B — đụng OLED ([`EMO_TO_VECTOR_PORTING_PLAYBOOK.md`](EMO_TO_VECTOR_PORTING_PLAYBOOK.md)).  
2. Decode frame → OLED 184×96 (letterbox cố định).  
3. Track pose mắt từ blob plate → vẽ mắt code (reuse painter dodge-gun nếu được).  
4. Extract FX theo §3 **hoặc**, nếu tách không sạch (Christmas), **vẽ lại** lớp FX. Xuất 3 cột.  
5. Duyệt theo §2 (nhìn FX phóng to; lúc nheo không được còn mắt cũ).  
6. OK rồi mới: pack `live_fx` (PNG FX nền đen + pose), overlay như né đạn, PCM/anim lifecycle.

Không play nguyên AVI lên mặt Vector.

---

## 6. Liên kết nhanh

| Tài liệu / asset | Vai trò |
|------------------|---------|
| [`EYE_FX_SPLIT_PREVIEW.md`](EYE_FX_SPLIT_PREVIEW.md) | Playbook tách + overlay robot (né đạn) |
| `docs/assets/dodge-gun/build_code_eyes_preview.py` | Extract miss/hit đã ổn |
| `docs/assets/christmas-song/build_christmas_preview.py` | Pose từ clip + FX vẽ lại (không tách mắt EMO) |
| [`voice-show-actions-christmas-song-2026-12-22.md`](voice-show-actions-christmas-song-2026-12-22.md) | Intent Christmas + cách tạo từng frame |
| [`assets/christmas-song/frame-table.md`](assets/christmas-song/frame-table.md) | 636 frame: pose, màu, FX |
| [`voice-show-actions-hands-up-2026-12-19.md`](voice-show-actions-hands-up-2026-12-19.md) | Show né đạn / hands-up trên robot |
