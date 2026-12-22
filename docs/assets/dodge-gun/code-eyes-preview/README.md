# Code eyes + FX overlay preview

Preview only. Mắt vẽ bằng code theo pose lấy từ clip EMO. Súng / đạn / vệt đạn / vòng / vỡ là lớp FX riêng.

Quy trình tách FX, lý do viền mắt cũ hay dính, và quy cách GIF 3 cột: [`docs/EYE_FX_SPLIT_PREVIEW.md`](../../../EYE_FX_SPLIT_PREVIEW.md).

Clip trúng: đạn `gesture_gun_dodge1` bay sang phải tới mắt phải, rồi `gesture_gun` được lật ngang để vết lõm nằm bên phải. Mắt Vector còn lại híp theo pose EMO. FX không mang bóng mắt EMO, viền sáng, hay mắt EMO híp.

Clip hụt: cột FX chỉ còn súng, đạn và vệt đạn. Khi đạn tách khỏi mắt, bóng mắt EMO và viền sáng bị bỏ. Mắt trên cột ghép là mắt code.

Đây là mock PIL để xem hình. Trên robot, mắt do ProceduralFace live vẽ, FX overlay lên. Đường chạy, pack `robot_pack/`, và lệnh deploy: [`docs/EYE_FX_SPLIT_PREVIEW.md`](../../../EYE_FX_SPLIT_PREVIEW.md) mục 10.

## GIF 3 cột

File duyệt chính, cột trái → phải là mắt | FX | ghép:

| File | Clip |
|------|------|
| `preview/miss_eyes_fx_composite.gif` | Hụt |
| `preview/hit_eyes_fx_composite.gif` | Trúng |

Mỗi cột là frame 184×96 phóng ×2. Khe 4 pixel, nền `(12, 12, 12)`, GIF 1112×192, 66 ms/frame. Ba cột cùng một số frame. Mắt trên GIF 3 cột là teal.

Khi đạn hụt vừa tách, cột giữa chỉ còn viên đạn. Còn bóng mắt hay vành sáng thì phải tách lại lớp FX. Soi PNG trong `miss_fx/` và `hit_fx/`, vì GIF có thể gộp frame giống nhau.

## Mở các file này

Trong `preview/`:

| File | Nội dung |
|------|----------|
| `miss_eyes_teal.gif` / `miss_eyes_red.gif` | Chỉ mắt, clip hụt |
| `miss_fx.gif` | Chỉ súng + đạn + vệt đạn, clip hụt. Không bóng mắt EMO, không viền sáng |
| `miss_composite_teal.gif` / `miss_composite_red.gif` | Mắt code + FX |
| `miss_eyes_fx_composite.gif` | 3 cột: mắt \| FX \| ghép |
| `hit_eyes_*.gif` / `hit_fx.gif` / `hit_composite_*.gif` | Clip trúng |
| `hit_eyes_fx_composite.gif` | 3 cột clip trúng |
| `*_composite_*_1x.gif` | Bản ghép đúng 184×96 |

Pose từng frame: `miss_eye_pose_teal.json`, `hit_eye_pose_teal.json`.

PNG từng lớp nằm cạnh `preview/`: `miss_eyes_teal/`, `miss_fx/`, `miss_composite_teal/`, và các thư mục hit / đỏ tương ứng.

Tái tạo preview, `robot_pack/`, và pack robot `anki/vic-cloudless/wireos-sfx/hands_up/live_fx/`:

```bash
cd docs/assets/dodge-gun
python3 build_code_eyes_preview.py
```

`robot_pack/miss` có 90 PNG, `robot_pack/hit` có 130 PNG. Pose nằm cạnh đó: `miss_pose.json`, `hit_pose.json`. PNG chỉ chứa FX.

Test pack robot rồi xuất GIF overlay:

```bash
python3 docs/assets/dodge-gun/test_live_fx_overlay_gif.py
```

GIF nằm trong `docs/assets/dodge-gun/live-fx-overlay-test/preview/`. Chi tiết: [`docs/EYE_FX_SPLIT_PREVIEW.md`](../../../EYE_FX_SPLIT_PREVIEW.md) mục 10.12.
