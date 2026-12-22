# Christmas — bảng từng khung hình (636 frame @ 15 fps)

Mỗi hàng là một frame nguồn. Thời điểm `t = frame / 15`.
Cột mắt lấy pose + màu từ `code-eyes-preview/pose.json`.
Cột FX đếm pixel khác đen trên `code-eyes-preview/fx/NNNN.png`.
Trên robot, cùng pose/màu/FX này được phát lại: ProceduralFace live + overlay.

| Frame | t (s) | Mắt | Squash L/R | ox L/R | Màu RGB | FX px | Việc trên frame này |
|------:|------:|-----|-----------:|-------:|---------|------:|---------------------|
| 0 | 0.00 | mở vừa | 0.77/0.77 | 13.4/-13.7 | 0,251,254 | 0 | mở vừa; cyan/teal; FX trống |
| 1 | 0.07 | mở vừa | 0.75/0.74 | 13.3/-13.6 | 0,251,254 | 0 | mở vừa; cyan/teal; FX trống |
| 2 | 0.13 | nheo | 0.56/0.58 | 13.2/-13.5 | 0,251,254 | 0 | nheo; cyan/teal; FX trống |
| 3 | 0.20 | nheo | 0.35/0.37 | 12.8/-13.0 | 0,251,254 | 0 | nheo; cyan/teal; FX trống |
| 4 | 0.27 | nheo mạnh | 0.25/0.26 | 12.4/-12.7 | 0,251,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 5 | 0.33 | nheo mạnh | 0.18/0.18 | 11.6/-11.8 | 0,250,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 6 | 0.40 | nheo mạnh | 0.18/0.18 | 10.6/-10.6 | 0,251,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 7 | 0.47 | nheo mạnh | 0.18/0.18 | 10.2/-10.4 | 0,250,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 8 | 0.53 | nheo mạnh | 0.18/0.18 | 9.5/-9.8 | 0,251,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 9 | 0.60 | nheo mạnh | 0.18/0.18 | 9.5/-9.8 | 0,251,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 10 | 0.67 | nheo mạnh | 0.18/0.18 | 9.7/-9.8 | 0,250,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 11 | 0.73 | nheo mạnh | 0.18/0.18 | 9.2/-9.7 | 0,249,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 12 | 0.80 | nheo mạnh | 0.18/0.18 | 8.8/-9.0 | 0,250,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 13 | 0.87 | nheo mạnh | 0.18/0.18 | 9.6/-9.9 | 0,250,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 14 | 0.93 | nheo mạnh | 0.18/0.18 | 11.4/-11.8 | 0,251,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 15 | 1.00 | nheo mạnh | 0.18/0.18 | 11.5/-11.8 | 0,251,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 16 | 1.07 | nheo mạnh | 0.18/0.18 | 12.1/-12.4 | 0,251,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 17 | 1.13 | nheo mạnh | 0.18/0.18 | 11.4/-11.9 | 0,251,255 | 0 | nheo mạnh; cyan/teal; FX trống |
| 18 | 1.20 | nheo mạnh | 0.18/0.18 | 10.5/-10.8 | 0,250,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 19 | 1.27 | nheo mạnh | 0.18/0.18 | 9.6/-9.9 | 0,250,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 20 | 1.33 | nheo mạnh | 0.18/0.18 | 9.1/-9.4 | 0,249,252 | 0 | nheo mạnh; cyan/teal; FX trống |
| 21 | 1.40 | nheo mạnh | 0.18/0.18 | 9.2/-9.6 | 0,250,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 22 | 1.47 | nheo mạnh | 0.18/0.18 | 9.5/-9.7 | 0,250,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 23 | 1.53 | nheo mạnh | 0.18/0.18 | 10.2/-10.4 | 0,250,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 24 | 1.60 | nheo mạnh | 0.18/0.18 | 9.5/-10.0 | 0,249,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 25 | 1.67 | nheo mạnh | 0.18/0.18 | 10.1/-10.5 | 0,251,255 | 0 | nheo mạnh; cyan/teal; FX trống |
| 26 | 1.73 | nheo mạnh | 0.18/0.18 | 10.5/-10.8 | 0,251,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 27 | 1.80 | nheo mạnh | 0.18/0.18 | 10.5/-10.8 | 0,250,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 28 | 1.87 | nheo mạnh | 0.18/0.18 | 10.2/-10.5 | 0,250,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 29 | 1.93 | nheo mạnh | 0.18/0.18 | 10.2/-10.4 | 0,250,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 30 | 2.00 | nheo mạnh | 0.18/0.18 | 10.0/-10.3 | 0,250,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 31 | 2.07 | nheo mạnh | 0.18/0.18 | 9.8/-10.4 | 0,250,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 32 | 2.13 | nheo mạnh | 0.18/0.18 | 10.0/-10.0 | 0,249,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 33 | 2.20 | nheo mạnh | 0.18/0.18 | 10.7/-11.0 | 0,249,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 34 | 2.27 | nheo mạnh | 0.18/0.18 | 10.8/-11.2 | 0,250,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 35 | 2.33 | nheo mạnh | 0.18/0.18 | 11.5/-11.9 | 0,251,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 36 | 2.40 | nheo mạnh | 0.18/0.18 | 12.1/-12.4 | 0,251,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 37 | 2.47 | nheo mạnh | 0.18/0.18 | 12.4/-12.8 | 0,251,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 38 | 2.53 | nheo mạnh | 0.18/0.18 | 11.9/-12.2 | 0,251,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 39 | 2.60 | nheo mạnh | 0.18/0.18 | 11.4/-11.8 | 0,250,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 40 | 2.67 | nheo mạnh | 0.18/0.18 | 10.6/-11.0 | 0,250,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 41 | 2.73 | nheo mạnh | 0.18/0.18 | 9.9/-10.2 | 0,250,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 42 | 2.80 | nheo mạnh | 0.18/0.18 | 10.2/-10.4 | 0,249,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 43 | 2.87 | nheo mạnh | 0.18/0.18 | 10.4/-10.6 | 0,251,255 | 0 | nheo mạnh; cyan/teal; FX trống |
| 44 | 2.93 | nheo mạnh | 0.18/0.18 | 10.7/-10.9 | 0,251,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 45 | 3.00 | nheo mạnh | 0.18/0.18 | 11.1/-11.4 | 0,251,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 46 | 3.07 | nheo mạnh | 0.18/0.18 | 11.6/-12.0 | 0,251,255 | 0 | nheo mạnh; cyan/teal; FX trống |
| 47 | 3.13 | nheo mạnh | 0.18/0.18 | 11.8/-12.2 | 0,250,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 48 | 3.20 | nheo mạnh | 0.18/0.18 | 11.0/-11.3 | 0,250,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 49 | 3.27 | nheo mạnh | 0.18/0.18 | 10.6/-11.0 | 0,249,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 50 | 3.33 | nheo mạnh | 0.18/0.18 | 10.0/-10.3 | 0,249,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 51 | 3.40 | nheo mạnh | 0.18/0.18 | 10.4/-10.6 | 0,250,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 52 | 3.47 | nheo mạnh | 0.18/0.18 | 10.9/-11.2 | 0,250,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 53 | 3.53 | nheo mạnh | 0.18/0.18 | 11.0/-11.3 | 0,250,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 54 | 3.60 | nheo mạnh | 0.18/0.18 | 11.3/-11.7 | 0,250,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 55 | 3.67 | nheo mạnh | 0.18/0.18 | 11.6/-11.9 | 0,251,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 56 | 3.73 | nheo mạnh | 0.18/0.18 | 11.9/-12.4 | 0,251,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 57 | 3.80 | nheo mạnh | 0.18/0.18 | 12.4/-12.7 | 0,250,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 58 | 3.87 | nheo mạnh | 0.18/0.18 | 12.6/-13.0 | 0,251,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 59 | 3.93 | nheo mạnh | 0.18/0.18 | 12.1/-12.5 | 0,250,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 60 | 4.00 | nheo mạnh | 0.18/0.18 | 11.2/-11.6 | 0,250,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 61 | 4.07 | nheo mạnh | 0.18/0.18 | 10.4/-10.8 | 0,247,250 | 0 | nheo mạnh; cyan/teal; FX trống |
| 62 | 4.13 | nheo mạnh | 0.18/0.18 | 10.2/-10.5 | 0,250,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 63 | 4.20 | nheo mạnh | 0.18/0.18 | 10.5/-10.9 | 0,251,255 | 0 | nheo mạnh; cyan/teal; FX trống |
| 64 | 4.27 | nheo mạnh | 0.18/0.18 | 10.7/-11.2 | 0,251,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 65 | 4.33 | nheo mạnh | 0.18/0.18 | 10.6/-11.0 | 0,250,254 | 0 | nheo mạnh; cyan/teal; FX trống |
| 66 | 4.40 | nheo mạnh | 0.18/0.18 | 10.8/-11.0 | 0,249,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 67 | 4.47 | nheo mạnh | 0.18/0.18 | 10.4/-10.8 | 0,249,252 | 0 | nheo mạnh; cyan/teal; FX trống |
| 68 | 4.53 | nheo mạnh | 0.18/0.18 | 10.8/-11.0 | 0,249,252 | 0 | nheo mạnh; cyan/teal; FX trống |
| 69 | 4.60 | nheo mạnh | 0.18/0.18 | 11.6/-12.0 | 0,249,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 70 | 4.67 | nheo mạnh | 0.18/0.18 | 12.3/-12.6 | 0,249,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 71 | 4.73 | nheo mạnh | 0.18/0.18 | 12.2/-12.6 | 0,249,253 | 0 | nheo mạnh; cyan/teal; FX trống |
| 72 | 4.80 | nheo | 0.67/0.18 | 8.4/-12.8 | 40,219,188 | 0 | nheo; cyan/teal; FX trống |
| 73 | 4.87 | nheo mạnh | 0.42/0.18 | 8.4/-13.4 | 24,219,200 | 0 | nheo mạnh; cyan/teal; FX trống |
| 74 | 4.93 | nheo mạnh | 0.35/0.18 | 8.4/-13.3 | 22,232,214 | 0 | nheo mạnh; cyan/teal; FX trống |
| 75 | 5.00 | nheo mạnh | 0.33/0.18 | 8.3/-12.9 | 14,233,214 | 0 | nheo mạnh; cyan/teal; FX trống |
| 76 | 5.07 | nheo mạnh | 0.37/0.18 | 7.6/-12.4 | 19,219,202 | 25 | nheo mạnh; cyan/teal; quả châu hạ xuống |
| 77 | 5.13 | nheo | 0.53/0.18 | 6.4/-11.8 | 23,219,198 | 56 | nheo; cyan/teal; quả châu hạ xuống |
| 78 | 5.20 | nheo | 0.63/0.18 | 5.7/-11.4 | 33,219,195 | 78 | nheo; cyan/teal; quả châu hạ xuống |
| 79 | 5.27 | nheo | 0.63/0.18 | 5.0/-11.0 | 34,219,195 | 97 | nheo; cyan/teal; quả châu hạ xuống |
| 80 | 5.33 | nheo | 0.56/0.18 | 4.9/-11.1 | 36,219,194 | 158 | nheo; cyan/teal; quả châu hạ xuống |
| 81 | 5.40 | nheo | 0.58/0.18 | 5.8/-11.4 | 35,219,197 | 198 | nheo; cyan/teal; quả châu hạ xuống |
| 82 | 5.47 | nheo | 0.58/0.46 | 6.2/-8.8 | 63,219,184 | 571 | nheo; cyan/teal; quả châu hạ xuống |
| 83 | 5.53 | nheo | 0.58/0.47 | 7.3/-8.1 | 93,219,167 | 589 | nheo; xanh lá; quả châu hạ xuống |
| 84 | 5.60 | nheo | 0.58/0.61 | 8.6/-7.0 | 218,219,129 | 634 | nheo; vàng; quả châu hạ xuống |
| 85 | 5.67 | nheo | 0.56/0.46 | 9.7/-7.2 | 154,219,162 | 734 | nheo; xanh lá; quả châu hạ xuống |
| 86 | 5.73 | nheo | 0.53/0.40 | 9.6/-7.6 | 217,219,155 | 765 | nheo; vàng; quả châu hạ xuống |
| 87 | 5.80 | nheo | 0.53/0.42 | 9.1/-8.2 | 80,219,185 | 808 | nheo; cyan/teal; quả châu hạ xuống |
| 88 | 5.87 | nheo | 0.51/0.56 | 8.7/-9.7 | 182,219,158 | 905 | nheo; xanh lá; quả châu hạ xuống |
| 89 | 5.93 | nheo | 0.49/0.56 | 8.3/-10.8 | 44,219,192 | 968 | nheo; cyan/teal; quả châu hạ xuống |
| 90 | 6.00 | nheo | 0.47/0.53 | 8.0/-11.4 | 28,219,196 | 1043 | nheo; cyan/teal; quả châu hạ xuống |
| 91 | 6.07 | nheo | 0.40/0.42 | 8.1/-11.1 | 63,219,192 | 1042 | nheo; cyan/teal; 3 quả châu treo + bokeh |
| 92 | 6.13 | nheo mạnh | 0.33/0.32 | 8.4/-10.4 | 98,219,191 | 1033 | nheo mạnh; cyan/teal; 3 quả châu treo + bokeh |
| 93 | 6.20 | nheo mạnh | 0.33/0.18 | 8.3/-11.1 | 79,219,195 | 1028 | nheo mạnh; cyan/teal; 3 quả châu treo + bokeh |
| 94 | 6.27 | nheo mạnh | 0.35/0.18 | 8.5/-11.3 | 89,219,187 | 1036 | nheo mạnh; cyan/teal; 3 quả châu treo + bokeh |
| 95 | 6.33 | nheo mạnh | 0.39/0.23 | 8.5/-11.0 | 114,219,184 | 1038 | nheo mạnh; cyan/teal; 3 quả châu treo + bokeh |
| 96 | 6.40 | nheo mạnh | 0.37/0.23 | 8.7/-11.2 | 135,219,188 | 1046 | nheo mạnh; xanh lá; 3 quả châu treo + bokeh |
| 97 | 6.47 | nheo mạnh | 0.39/0.23 | 8.5/-11.1 | 171,219,184 | 1052 | nheo mạnh; xanh lá; 3 quả châu treo + bokeh |
| 98 | 6.53 | nheo mạnh | 0.37/0.23 | 8.3/-10.9 | 162,219,199 | 1051 | nheo mạnh; xanh lá; 3 quả châu treo + bokeh |
| 99 | 6.60 | nheo mạnh | 0.35/0.26 | 8.3/-10.6 | 175,219,180 | 1055 | nheo mạnh; xanh lá; 3 quả châu treo + bokeh |
| 100 | 6.67 | nheo | 0.40/0.37 | 7.9/-9.8 | 200,219,162 | 1039 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 101 | 6.73 | nheo | 0.44/0.47 | 6.7/-9.1 | 219,183,134 | 1043 | nheo; cam; 3 quả châu treo + bokeh |
| 102 | 6.80 | nheo | 0.56/0.58 | 9.0/-11.0 | 0,219,207 | 1030 | nheo; cyan/teal; 3 quả châu treo + bokeh |
| 103 | 6.87 | mở vừa | 0.67/0.70 | 10.6/-12.1 | 0,241,237 | 1039 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 104 | 6.93 | mở vừa | 0.74/0.79 | 11.9/-13.1 | 0,246,249 | 1051 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 105 | 7.00 | mở vừa | 0.88/0.88 | 13.2/-14.4 | 67,251,252 | 1064 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 106 | 7.07 | mở vừa | 0.86/0.86 | 13.0/-14.1 | 63,250,254 | 1063 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 107 | 7.13 | mở vừa | 0.96/0.93 | 11.6/-12.0 | 82,248,253 | 1054 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 108 | 7.20 | mở vừa | 0.93/0.89 | 11.3/-12.4 | 88,249,252 | 1055 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 109 | 7.27 | mở vừa | 0.93/0.96 | 11.6/-12.4 | 89,250,253 | 1053 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 110 | 7.33 | mở | 0.96/0.98 | 11.8/-11.6 | 90,252,253 | 1045 | mở; cyan/teal; 3 quả châu treo + bokeh |
| 111 | 7.40 | mở | 0.96/0.96 | 11.9/-11.3 | 86,251,252 | 1060 | mở; cyan/teal; 3 quả châu treo + bokeh |
| 112 | 7.47 | mở | 0.95/0.96 | 11.7/-10.9 | 82,252,252 | 1067 | mở; cyan/teal; 3 quả châu treo + bokeh |
| 113 | 7.53 | mở | 0.98/1.00 | 11.5/-12.0 | 79,252,252 | 1051 | mở; cyan/teal; 3 quả châu treo + bokeh |
| 114 | 7.60 | mở | 1.12/1.14 | 10.7/-12.4 | 73,251,251 | 1057 | mở; cyan/teal; 3 quả châu treo + bokeh |
| 115 | 7.67 | mở | 1.09/1.14 | 10.0/-12.0 | 61,250,251 | 1057 | mở; cyan/teal; 3 quả châu treo + bokeh |
| 116 | 7.73 | mở | 0.91/1.11 | 10.4/-11.9 | 55,252,252 | 1062 | mở; cyan/teal; 3 quả châu treo + bokeh |
| 117 | 7.80 | mở vừa | 0.93/0.91 | 10.9/-11.1 | 55,253,253 | 1054 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 118 | 7.87 | mở | 1.02/0.96 | 11.2/-11.7 | 55,253,253 | 1055 | mở; cyan/teal; 3 quả châu treo + bokeh |
| 119 | 7.93 | mở | 1.07/1.05 | 12.3/-13.4 | 56,253,253 | 1052 | mở; cyan/teal; 3 quả châu treo + bokeh |
| 120 | 8.00 | mở | 1.09/1.09 | 13.0/-14.3 | 56,251,254 | 1052 | mở; cyan/teal; 3 quả châu treo + bokeh |
| 121 | 8.07 | mở | 1.00/1.00 | 13.5/-14.2 | 56,250,253 | 1063 | mở; cyan/teal; 3 quả châu treo + bokeh |
| 122 | 8.13 | mở vừa | 0.91/0.91 | 13.5/-13.8 | 57,248,249 | 1057 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 123 | 8.20 | mở vừa | 0.84/0.84 | 13.1/-13.3 | 58,247,244 | 1052 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 124 | 8.27 | mở vừa | 0.67/0.70 | 12.3/-11.9 | 59,237,216 | 1041 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 125 | 8.33 | nheo | 0.53/0.56 | 11.5/-9.9 | 93,219,207 | 1049 | nheo; cyan/teal; 3 quả châu treo + bokeh |
| 126 | 8.40 | nheo | 0.56/0.61 | 12.1/-11.6 | 84,236,213 | 1065 | nheo; cyan/teal; 3 quả châu treo + bokeh |
| 127 | 8.47 | mở vừa | 0.79/0.79 | 13.1/-13.2 | 86,241,216 | 1043 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 128 | 8.53 | mở vừa | 0.84/0.84 | 13.4/-13.8 | 83,245,215 | 1059 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 129 | 8.60 | mở vừa | 0.84/0.82 | 12.7/-13.7 | 74,249,223 | 1047 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 130 | 8.67 | mở vừa | 0.81/0.81 | 12.1/-13.4 | 66,250,226 | 1034 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 131 | 8.73 | mở vừa | 0.77/0.79 | 11.8/-13.4 | 79,250,231 | 1042 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 132 | 8.80 | mở vừa | 0.75/0.79 | 11.6/-13.4 | 99,251,221 | 1029 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 133 | 8.87 | mở vừa | 0.75/0.79 | 11.7/-13.4 | 119,250,203 | 1044 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 134 | 8.93 | mở vừa | 0.75/0.79 | 11.7/-13.3 | 137,250,183 | 1041 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 135 | 9.00 | nheo | 0.53/0.58 | 10.5/-12.9 | 120,244,197 | 1035 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 136 | 9.07 | nheo | 0.49/0.51 | 7.8/-12.6 | 165,219,186 | 1032 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 137 | 9.13 | mở vừa | 0.65/0.70 | 11.4/-12.9 | 81,239,216 | 1036 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 138 | 9.20 | mở vừa | 0.88/0.86 | 13.4/-13.9 | 57,248,234 | 1041 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 139 | 9.27 | mở vừa | 0.88/0.88 | 13.5/-13.5 | 56,247,233 | 1032 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 140 | 9.33 | mở vừa | 0.86/0.88 | 13.3/-13.1 | 58,245,230 | 1045 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 141 | 9.40 | mở vừa | 0.86/0.84 | 13.1/-12.8 | 58,245,232 | 1031 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 142 | 9.47 | mở vừa | 0.86/0.84 | 13.1/-12.8 | 58,246,232 | 1034 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 143 | 9.53 | mở vừa | 0.84/0.84 | 13.1/-13.0 | 57,248,242 | 1048 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 144 | 9.60 | mở vừa | 0.84/0.84 | 12.8/-13.4 | 57,250,246 | 1028 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 145 | 9.67 | mở vừa | 0.84/0.95 | 12.2/-14.2 | 56,252,247 | 1034 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 146 | 9.73 | mở vừa | 0.82/0.84 | 11.7/-13.5 | 56,253,249 | 1050 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 147 | 9.80 | mở vừa | 0.81/0.82 | 11.7/-13.5 | 56,253,250 | 1036 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 148 | 9.87 | mở vừa | 0.81/0.82 | 11.7/-13.5 | 55,253,253 | 1041 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 149 | 9.93 | mở vừa | 0.79/0.82 | 11.4/-13.5 | 55,253,253 | 1039 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 150 | 10.00 | mở vừa | 0.77/0.84 | 11.3/-13.7 | 55,253,253 | 1043 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 151 | 10.07 | mở vừa | 0.86/0.79 | 12.4/-13.2 | 56,250,253 | 1034 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 152 | 10.13 | mở vừa | 0.84/0.79 | 12.8/-13.3 | 59,244,232 | 1045 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 153 | 10.20 | mở vừa | 0.86/0.89 | 13.4/-13.7 | 66,243,228 | 1053 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 154 | 10.27 | mở vừa | 0.89/0.86 | 13.7/-13.9 | 58,245,236 | 1050 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 155 | 10.33 | mở vừa | 0.86/0.82 | 13.3/-13.4 | 83,245,218 | 1053 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 156 | 10.40 | mở vừa | 0.86/0.82 | 13.2/-13.1 | 113,243,177 | 1035 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 157 | 10.47 | mở vừa | 0.84/0.82 | 13.2/-12.8 | 140,244,153 | 1041 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 158 | 10.53 | mở vừa | 0.84/0.82 | 13.1/-12.7 | 174,245,134 | 1047 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 159 | 10.60 | mở vừa | 0.82/0.82 | 12.9/-12.9 | 146,248,161 | 1035 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 160 | 10.67 | mở vừa | 0.86/0.86 | 11.8/-13.6 | 122,249,187 | 1041 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 161 | 10.73 | mở vừa | 0.86/0.89 | 10.5/-14.3 | 99,252,211 | 1056 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 162 | 10.80 | mở vừa | 0.86/0.89 | 9.3/-15.2 | 75,251,234 | 1046 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 163 | 10.87 | mở vừa | 0.86/0.91 | 9.6/-15.4 | 56,252,255 | 1042 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 164 | 10.93 | mở vừa | 0.84/0.95 | 10.3/-16.0 | 56,252,255 | 1037 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 165 | 11.00 | mở vừa | 0.84/0.95 | 10.2/-16.0 | 56,252,255 | 1034 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 166 | 11.07 | mở vừa | 0.89/0.95 | 9.8/-16.0 | 56,252,255 | 1021 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 167 | 11.13 | mở vừa | 0.91/0.96 | 9.7/-15.9 | 56,252,255 | 1020 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 168 | 11.20 | mở vừa | 0.89/0.93 | 9.9/-15.7 | 56,251,254 | 1029 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 169 | 11.27 | mở vừa | 0.91/0.93 | 10.2/-15.3 | 56,250,253 | 999 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 170 | 11.33 | mở vừa | 0.89/0.91 | 12.5/-12.6 | 56,252,253 | 1015 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 171 | 11.40 | mở vừa | 0.88/0.88 | 14.8/-9.6 | 57,247,250 | 1004 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 172 | 11.47 | mở vừa | 0.96/0.93 | 16.1/-9.3 | 57,245,248 | 1020 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 173 | 11.53 | mở vừa | 0.95/0.93 | 15.8/-9.3 | 57,247,251 | 1016 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 174 | 11.60 | mở vừa | 0.95/0.91 | 15.3/-9.1 | 57,247,251 | 1005 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 175 | 11.67 | mở vừa | 0.93/0.93 | 14.8/-9.4 | 56,248,252 | 1019 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 176 | 11.73 | mở vừa | 0.86/0.86 | 13.8/-12.3 | 60,242,228 | 1023 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 177 | 11.80 | mở vừa | 0.79/0.77 | 13.0/-12.3 | 61,244,232 | 1030 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 178 | 11.87 | mở vừa | 0.70/0.70 | 12.2/-12.1 | 60,245,240 | 1019 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 179 | 11.93 | mở vừa | 0.79/0.79 | 12.3/-12.1 | 56,249,252 | 1034 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 180 | 12.00 | mở vừa | 0.79/0.79 | 12.2/-12.1 | 56,249,252 | 1025 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 181 | 12.07 | mở vừa | 0.79/0.79 | 12.5/-11.5 | 57,247,250 | 997 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 182 | 12.13 | mở vừa | 0.79/0.79 | 12.7/-10.7 | 57,245,250 | 1013 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 183 | 12.20 | mở vừa | 0.79/0.79 | 13.0/-10.5 | 58,247,247 | 998 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 184 | 12.27 | mở vừa | 0.79/0.79 | 13.5/-10.5 | 59,246,242 | 1012 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 185 | 12.33 | mở vừa | 0.79/0.79 | 14.3/-10.5 | 59,244,232 | 1026 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 186 | 12.40 | mở vừa | 0.79/0.79 | 15.0/-10.6 | 66,242,225 | 1028 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 187 | 12.47 | mở vừa | 0.79/0.79 | 14.4/-11.6 | 80,239,218 | 1049 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 188 | 12.53 | mở vừa | 0.77/0.77 | 12.8/-12.7 | 90,236,215 | 1037 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 189 | 12.60 | mở vừa | 0.79/0.79 | 11.7/-13.6 | 87,237,216 | 1030 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 190 | 12.67 | mở vừa | 0.79/0.79 | 11.8/-13.9 | 85,237,217 | 1030 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 191 | 12.73 | mở vừa | 0.79/0.79 | 11.9/-14.0 | 82,239,218 | 1039 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 192 | 12.80 | mở vừa | 0.79/0.79 | 12.0/-14.5 | 77,240,222 | 1042 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 193 | 12.87 | mở vừa | 0.79/0.79 | 11.7/-14.6 | 60,243,229 | 1033 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 194 | 12.93 | mở vừa | 0.82/0.82 | 11.9/-14.0 | 57,250,251 | 1046 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 195 | 13.00 | mở vừa | 0.84/0.82 | 12.1/-13.1 | 56,251,254 | 1035 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 196 | 13.07 | mở vừa | 0.86/0.86 | 12.5/-12.4 | 56,251,254 | 1030 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 197 | 13.13 | mở vừa | 0.84/0.84 | 12.6/-11.4 | 56,252,253 | 1033 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 198 | 13.20 | mở vừa | 0.81/0.82 | 12.6/-11.2 | 56,250,254 | 1033 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 199 | 13.27 | mở vừa | 0.81/0.82 | 12.9/-11.2 | 56,250,253 | 1034 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 200 | 13.33 | mở vừa | 0.81/0.82 | 13.4/-11.3 | 57,249,250 | 1023 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 201 | 13.40 | mở vừa | 0.79/0.81 | 13.7/-12.0 | 58,247,244 | 1035 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 202 | 13.47 | mở vừa | 0.79/0.79 | 13.4/-12.6 | 63,243,226 | 1025 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 203 | 13.53 | mở vừa | 0.77/0.77 | 12.4/-13.3 | 74,239,220 | 1024 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 204 | 13.60 | mở vừa | 0.81/0.81 | 11.7/-13.8 | 77,238,217 | 1022 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 205 | 13.67 | mở vừa | 0.84/0.84 | 11.8/-13.9 | 76,238,220 | 1020 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 206 | 13.73 | mở vừa | 0.88/0.88 | 12.2/-14.1 | 72,239,221 | 1017 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 207 | 13.80 | mở vừa | 0.84/0.84 | 12.1/-14.3 | 65,240,222 | 1006 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 208 | 13.87 | mở vừa | 0.81/0.82 | 12.0/-14.5 | 60,242,224 | 1003 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 209 | 13.93 | mở vừa | 0.77/0.79 | 11.5/-14.1 | 58,244,235 | 988 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 210 | 14.00 | mở vừa | 0.81/0.81 | 11.6/-13.5 | 56,251,252 | 997 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 211 | 14.07 | mở vừa | 0.84/0.84 | 12.2/-12.6 | 56,252,253 | 1022 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 212 | 14.13 | mở vừa | 0.88/0.88 | 12.8/-11.9 | 55,252,252 | 1026 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 213 | 14.20 | mở vừa | 0.84/0.84 | 12.6/-11.6 | 55,252,251 | 1017 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 214 | 14.27 | mở vừa | 0.81/0.81 | 12.5/-11.5 | 57,251,251 | 1021 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 215 | 14.33 | mở vừa | 0.79/0.79 | 12.6/-11.4 | 55,251,250 | 1021 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 216 | 14.40 | mở vừa | 0.77/0.77 | 12.8/-11.1 | 56,248,245 | 1024 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 217 | 14.47 | mở vừa | 0.82/0.82 | 13.1/-12.2 | 57,249,250 | 1019 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 218 | 14.53 | mở vừa | 0.89/0.91 | 12.8/-13.4 | 56,249,252 | 1045 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 219 | 14.60 | mở | 0.96/1.00 | 12.1/-14.1 | 56,249,252 | 1037 | mở; cyan/teal; 3 quả châu treo + bokeh |
| 220 | 14.67 | mở | 0.98/1.00 | 12.1/-13.7 | 57,248,251 | 1139 | mở; cyan/teal; 3 quả châu treo + bokeh; vòng hạt hồng |
| 221 | 14.73 | mở | 0.95/1.00 | 11.8/-13.3 | 57,250,251 | 1145 | mở; cyan/teal; 3 quả châu treo + bokeh; vòng hạt hồng |
| 222 | 14.80 | mở | 0.95/0.96 | 11.2/-12.9 | 57,249,250 | 1139 | mở; cyan/teal; 3 quả châu treo + bokeh; vòng hạt hồng |
| 223 | 14.87 | mở vừa | 0.88/0.89 | 11.6/-13.3 | 57,250,251 | 1132 | mở vừa; cyan/teal; 3 quả châu treo + bokeh; vòng hạt hồng |
| 224 | 14.93 | mở vừa | 0.84/0.88 | 12.0/-14.2 | 57,248,251 | 1131 | mở vừa; cyan/teal; 3 quả châu treo + bokeh; vòng hạt hồng |
| 225 | 15.00 | mở vừa | 0.91/0.89 | 11.7/-14.5 | 56,251,254 | 1137 | mở vừa; cyan/teal; 3 quả châu treo + bokeh; vòng hạt hồng |
| 226 | 15.07 | mở vừa | 0.91/0.89 | 11.1/-14.4 | 56,252,255 | 1141 | mở vừa; cyan/teal; 3 quả châu treo + bokeh; vòng hạt hồng |
| 227 | 15.13 | mở vừa | 0.89/0.84 | 10.8/-14.3 | 56,252,255 | 1129 | mở vừa; cyan/teal; 3 quả châu treo + bokeh; vòng hạt hồng |
| 228 | 15.20 | mở vừa | 0.91/0.91 | 10.3/-14.4 | 89,253,254 | 1145 | mở vừa; cyan/teal; 3 quả châu treo + bokeh; vòng hạt hồng |
| 229 | 15.27 | mở vừa | 0.91/0.96 | 10.1/-11.5 | 94,252,230 | 1127 | mở vừa; cyan/teal; 3 quả châu treo + bokeh; vòng hạt hồng |
| 230 | 15.33 | mở vừa | 0.91/0.93 | 10.3/-11.7 | 101,249,203 | 1112 | mở vừa; cyan/teal; 3 quả châu treo + bokeh; vòng hạt hồng |
| 231 | 15.40 | mở vừa | 0.88/0.91 | 10.9/-11.7 | 123,236,198 | 1110 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 232 | 15.47 | mở vừa | 0.86/0.91 | 10.9/-12.8 | 144,236,166 | 1101 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 233 | 15.53 | mở vừa | 0.88/0.95 | 10.9/-13.2 | 167,238,146 | 1101 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 234 | 15.60 | mở vừa | 0.91/0.96 | 11.3/-13.4 | 190,237,122 | 1097 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 235 | 15.67 | mở vừa | 0.88/0.93 | 11.8/-12.7 | 208,238,83 | 1097 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 236 | 15.73 | mở vừa | 0.84/0.86 | 11.8/-12.9 | 225,237,63 | 1109 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 237 | 15.80 | mở vừa | 0.79/0.79 | 12.3/-13.1 | 226,238,59 | 1107 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 238 | 15.87 | mở vừa | 0.70/0.70 | 12.6/-12.5 | 228,240,57 | 1111 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 239 | 15.93 | mở vừa | 0.72/0.72 | 12.8/-12.8 | 229,241,57 | 1098 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 240 | 16.00 | mở vừa | 0.74/0.74 | 12.9/-13.4 | 232,242,58 | 1110 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 241 | 16.07 | mở vừa | 0.77/0.77 | 12.6/-13.6 | 234,247,56 | 1085 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 242 | 16.13 | mở vừa | 0.81/0.81 | 12.1/-13.6 | 238,252,55 | 1102 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 243 | 16.20 | mở vừa | 0.82/0.86 | 12.0/-13.8 | 240,254,55 | 1130 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 244 | 16.27 | mở vừa | 0.86/0.93 | 12.2/-13.9 | 240,254,55 | 1104 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 245 | 16.33 | mở vừa | 0.79/0.81 | 11.6/-13.5 | 239,254,55 | 1097 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 246 | 16.40 | mở vừa | 0.68/0.70 | 11.2/-13.0 | 236,254,55 | 1105 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 247 | 16.47 | mở vừa | 0.72/0.72 | 11.5/-13.1 | 235,253,55 | 1099 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 248 | 16.53 | mở vừa | 0.74/0.74 | 12.2/-13.4 | 234,248,56 | 1105 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 249 | 16.60 | mở vừa | 0.77/0.77 | 13.0/-13.6 | 231,245,57 | 1101 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 250 | 16.67 | mở vừa | 0.82/0.82 | 13.4/-13.7 | 234,248,56 | 1104 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 251 | 16.73 | mở vừa | 0.91/0.91 | 13.6/-13.5 | 235,252,55 | 1111 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 252 | 16.80 | mở vừa | 0.81/0.81 | 13.3/-12.9 | 230,242,58 | 1122 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 253 | 16.87 | mở vừa | 0.70/0.68 | 12.8/-12.4 | 226,239,58 | 1102 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 254 | 16.93 | mở vừa | 0.72/0.72 | 12.9/-12.7 | 225,238,59 | 1094 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 255 | 17.00 | mở vừa | 0.74/0.74 | 13.1/-13.1 | 226,239,58 | 1124 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 256 | 17.07 | mở vừa | 0.77/0.77 | 13.0/-13.4 | 228,242,58 | 1015 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 257 | 17.13 | mở vừa | 0.82/0.82 | 12.5/-13.6 | 235,253,55 | 1025 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 258 | 17.20 | mở vừa | 0.88/0.88 | 12.2/-13.8 | 237,254,55 | 1038 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 259 | 17.27 | mở vừa | 0.77/0.79 | 11.7/-13.3 | 236,254,55 | 1013 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 260 | 17.33 | mở vừa | 0.68/0.70 | 11.2/-13.0 | 235,254,55 | 1017 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 261 | 17.40 | mở vừa | 0.72/0.72 | 11.4/-13.0 | 235,254,55 | 1012 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 262 | 17.47 | mở vừa | 0.74/0.74 | 11.6/-13.2 | 236,253,55 | 1011 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 263 | 17.53 | mở vừa | 0.77/0.77 | 11.9/-13.4 | 236,251,55 | 997 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 264 | 17.60 | mở vừa | 0.74/0.77 | 12.1/-13.3 | 237,252,55 | 1003 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 265 | 17.67 | mở vừa | 0.77/0.82 | 11.8/-12.9 | 235,253,55 | 1001 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 266 | 17.73 | mở vừa | 0.81/0.81 | 12.3/-12.7 | 235,249,56 | 993 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 267 | 17.80 | mở vừa | 0.79/0.81 | 12.9/-13.0 | 235,247,56 | 996 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 268 | 17.87 | mở vừa | 0.81/0.79 | 13.4/-13.1 | 230,243,56 | 989 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 269 | 17.93 | mở vừa | 0.79/0.79 | 13.3/-13.0 | 227,239,58 | 990 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 270 | 18.00 | mở vừa | 0.75/0.77 | 13.0/-13.1 | 227,239,64 | 993 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 271 | 18.07 | mở vừa | 0.86/0.82 | 13.5/-13.4 | 228,242,58 | 978 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 272 | 18.13 | mở vừa | 0.84/0.84 | 12.8/-13.4 | 229,252,54 | 981 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 273 | 18.20 | mở vừa | 0.82/0.82 | 12.2/-13.5 | 229,253,54 | 979 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 274 | 18.27 | mở vừa | 0.88/0.86 | 12.0/-13.8 | 231,253,54 | 974 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 275 | 18.33 | mở vừa | 0.84/0.82 | 11.8/-13.7 | 232,254,54 | 984 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 276 | 18.40 | mở vừa | 0.77/0.79 | 11.6/-13.5 | 235,254,55 | 989 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 277 | 18.47 | mở vừa | 0.82/0.82 | 11.3/-13.6 | 234,254,54 | 991 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 278 | 18.53 | mở vừa | 0.88/0.91 | 11.3/-13.6 | 232,254,54 | 978 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 279 | 18.60 | mở | 0.93/0.98 | 11.1/-13.6 | 231,253,54 | 983 | mở; vàng; 3 quả châu treo + bokeh |
| 280 | 18.67 | mở vừa | 0.89/0.95 | 11.6/-13.7 | 186,254,78 | 982 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 281 | 18.73 | mở vừa | 0.84/0.86 | 12.2/-13.5 | 142,252,104 | 979 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 282 | 18.80 | mở vừa | 0.77/0.79 | 12.7/-13.4 | 96,249,131 | 997 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 283 | 18.87 | mở vừa | 0.74/0.74 | 13.1/-13.3 | 58,243,156 | 992 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 284 | 18.93 | mở vừa | 0.67/0.67 | 13.1/-12.9 | 74,239,152 | 981 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 285 | 19.00 | nheo | 0.60/0.60 | 12.8/-12.2 | 79,238,150 | 987 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 286 | 19.07 | nheo | 0.53/0.54 | 12.4/-12.0 | 87,238,149 | 975 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 287 | 19.13 | nheo | 0.58/0.60 | 11.9/-11.9 | 78,239,152 | 969 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 288 | 19.20 | nheo | 0.60/0.63 | 11.1/-11.8 | 68,238,153 | 982 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 289 | 19.27 | nheo | 0.54/0.53 | 10.7/-12.7 | 116,243,123 | 976 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 290 | 19.33 | nheo | 0.47/0.46 | 10.7/-13.2 | 178,245,92 | 957 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 291 | 19.40 | nheo | 0.46/0.46 | 10.5/-13.4 | 227,250,57 | 974 | nheo; vàng; 3 quả châu treo + bokeh |
| 292 | 19.47 | nheo | 0.46/0.46 | 10.4/-13.2 | 231,249,57 | 993 | nheo; vàng; 3 quả châu treo + bokeh |
| 293 | 19.53 | nheo | 0.46/0.46 | 10.4/-13.3 | 229,247,56 | 964 | nheo; vàng; 3 quả châu treo + bokeh |
| 294 | 19.60 | nheo | 0.44/0.44 | 10.3/-13.2 | 232,233,60 | 978 | nheo; vàng; 3 quả châu treo + bokeh |
| 295 | 19.67 | nheo | 0.49/0.53 | 10.7/-13.6 | 231,244,57 | 975 | nheo; vàng; 3 quả châu treo + bokeh |
| 296 | 19.73 | nheo | 0.54/0.56 | 10.4/-13.7 | 225,239,58 | 969 | nheo; vàng; 3 quả châu treo + bokeh |
| 297 | 19.80 | nheo | 0.42/0.46 | 10.9/-13.1 | 217,223,67 | 965 | nheo; vàng; 3 quả châu treo + bokeh |
| 298 | 19.87 | nheo | 0.39/0.35 | 10.9/-11.9 | 219,206,78 | 974 | nheo; vàng; 3 quả châu treo + bokeh |
| 299 | 19.93 | nheo mạnh | 0.39/0.30 | 11.5/-11.1 | 219,216,86 | 975 | nheo mạnh; vàng; 3 quả châu treo + bokeh |
| 300 | 20.00 | nheo mạnh | 0.35/0.26 | 12.5/-10.8 | 207,219,88 | 975 | nheo mạnh; vàng; 3 quả châu treo + bokeh |
| 301 | 20.07 | nheo mạnh | 0.37/0.25 | 12.0/-10.3 | 201,219,88 | 1005 | nheo mạnh; vàng; 3 quả châu treo + bokeh |
| 302 | 20.13 | nheo mạnh | 0.35/0.26 | 11.5/-10.1 | 201,219,86 | 999 | nheo mạnh; vàng; 3 quả châu treo + bokeh |
| 303 | 20.20 | nheo mạnh | 0.33/0.30 | 10.6/-9.8 | 201,219,82 | 993 | nheo mạnh; vàng; 3 quả châu treo + bokeh |
| 304 | 20.27 | nheo mạnh | 0.35/0.33 | 9.4/-9.9 | 209,219,88 | 995 | nheo mạnh; vàng; 3 quả châu treo + bokeh |
| 305 | 20.33 | nheo mạnh | 0.33/0.30 | 8.1/-10.6 | 211,219,98 | 983 | nheo mạnh; vàng; 3 quả châu treo + bokeh |
| 306 | 20.40 | nheo mạnh | 0.30/0.25 | 6.9/-12.2 | 211,219,88 | 986 | nheo mạnh; vàng; 3 quả châu treo + bokeh |
| 307 | 20.47 | nheo mạnh | 0.33/0.18 | 6.9/-12.6 | 219,190,74 | 973 | nheo mạnh; vàng; 3 quả châu treo + bokeh |
| 308 | 20.53 | nheo mạnh | 0.32/0.33 | 8.9/-13.6 | 219,140,62 | 989 | nheo mạnh; cam; 3 quả châu treo + bokeh |
| 309 | 20.60 | nheo | 0.35/0.39 | 9.3/-13.6 | 236,149,59 | 986 | nheo; cam; 3 quả châu treo + bokeh |
| 310 | 20.67 | nheo | 0.44/0.49 | 10.2/-13.6 | 241,151,59 | 1003 | nheo; cam; 3 quả châu treo + bokeh |
| 311 | 20.73 | nheo | 0.46/0.47 | 10.5/-13.4 | 238,155,60 | 986 | nheo; cam; 3 quả châu treo + bokeh |
| 312 | 20.80 | nheo | 0.46/0.49 | 11.2/-13.5 | 234,158,63 | 988 | nheo; cam; 3 quả châu treo + bokeh |
| 313 | 20.87 | nheo | 0.47/0.47 | 12.2/-13.4 | 233,160,68 | 998 | nheo; cam; 3 quả châu treo + bokeh |
| 314 | 20.93 | nheo | 0.51/0.46 | 12.6/-13.3 | 231,160,71 | 982 | nheo; cam; 3 quả châu treo + bokeh |
| 315 | 21.00 | nheo | 0.47/0.46 | 12.9/-13.5 | 219,201,177 | 1002 | nheo; cam; 3 quả châu treo + bokeh |
| 316 | 21.07 | nheo | 0.49/0.47 | 12.6/-12.9 | 102,159,219 | 1014 | nheo; xanh dương; 3 quả châu treo + bokeh |
| 317 | 21.13 | nheo | 0.49/0.49 | 12.4/-12.5 | 101,158,219 | 997 | nheo; xanh dương; 3 quả châu treo + bokeh |
| 318 | 21.20 | nheo | 0.49/0.49 | 12.5/-12.3 | 96,154,221 | 1004 | nheo; xanh dương; 3 quả châu treo + bokeh |
| 319 | 21.27 | nheo | 0.51/0.51 | 12.7/-12.9 | 93,153,224 | 1031 | nheo; xanh dương; 3 quả châu treo + bokeh |
| 320 | 21.33 | nheo | 0.51/0.53 | 12.9/-13.3 | 86,148,225 | 1019 | nheo; xanh dương; 3 quả châu treo + bokeh |
| 321 | 21.40 | nheo | 0.53/0.51 | 12.3/-13.2 | 87,146,219 | 1019 | nheo; xanh dương; 3 quả châu treo + bokeh |
| 322 | 21.47 | nheo | 0.54/0.53 | 11.4/-13.5 | 103,154,219 | 1015 | nheo; xanh dương; 3 quả châu treo + bokeh |
| 323 | 21.53 | nheo | 0.51/0.51 | 10.9/-13.8 | 104,212,219 | 1032 | nheo; cyan/teal; 3 quả châu treo + bokeh |
| 324 | 21.60 | nheo | 0.49/0.49 | 10.9/-13.5 | 86,219,162 | 1015 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 325 | 21.67 | nheo | 0.47/0.46 | 10.9/-13.3 | 86,220,160 | 1029 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 326 | 21.73 | nheo | 0.47/0.46 | 10.7/-13.3 | 88,219,160 | 1047 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 327 | 21.80 | nheo | 0.47/0.46 | 10.9/-13.2 | 82,219,157 | 1024 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 328 | 21.87 | nheo | 0.47/0.47 | 11.5/-13.1 | 80,237,159 | 1038 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 329 | 21.93 | nheo | 0.56/0.56 | 12.7/-13.6 | 84,234,158 | 1027 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 330 | 22.00 | nheo | 0.53/0.51 | 13.0/-13.4 | 137,225,127 | 1022 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 331 | 22.07 | nheo | 0.51/0.46 | 12.7/-13.3 | 187,223,100 | 1061 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 332 | 22.13 | nheo | 0.51/0.46 | 12.8/-13.2 | 226,227,78 | 1038 | nheo; vàng; 3 quả châu treo + bokeh |
| 333 | 22.20 | nheo | 0.51/0.46 | 12.7/-12.9 | 225,234,75 | 1048 | nheo; vàng; 3 quả châu treo + bokeh |
| 334 | 22.27 | nheo | 0.47/0.47 | 12.9/-12.6 | 227,239,68 | 1030 | nheo; vàng; 3 quả châu treo + bokeh |
| 335 | 22.33 | nheo | 0.49/0.49 | 12.3/-12.5 | 229,239,68 | 1035 | nheo; vàng; 3 quả châu treo + bokeh |
| 336 | 22.40 | nheo | 0.56/0.56 | 12.7/-13.5 | 232,242,60 | 1032 | nheo; vàng; 3 quả châu treo + bokeh |
| 337 | 22.47 | nheo | 0.53/0.51 | 12.0/-13.4 | 230,239,59 | 1050 | nheo; vàng; 3 quả châu treo + bokeh |
| 338 | 22.53 | nheo | 0.49/0.46 | 10.9/-13.3 | 228,210,66 | 1050 | nheo; vàng; 3 quả châu treo + bokeh |
| 339 | 22.60 | nheo | 0.47/0.44 | 10.7/-13.3 | 226,213,68 | 1044 | nheo; vàng; 3 quả châu treo + bokeh |
| 340 | 22.67 | nheo | 0.47/0.46 | 10.8/-13.3 | 156,219,148 | 1058 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 341 | 22.73 | nheo | 0.47/0.47 | 10.6/-13.2 | 63,219,224 | 1044 | nheo; cyan/teal; 3 quả châu treo + bokeh |
| 342 | 22.80 | nheo | 0.49/0.53 | 10.6/-13.3 | 59,236,241 | 1035 | nheo; cyan/teal; 3 quả châu treo + bokeh |
| 343 | 22.87 | nheo | 0.56/0.58 | 11.4/-13.7 | 77,221,216 | 1059 | nheo; cyan/teal; 3 quả châu treo + bokeh |
| 344 | 22.93 | nheo | 0.53/0.53 | 12.0/-13.4 | 91,219,205 | 1045 | nheo; cyan/teal; 3 quả châu treo + bokeh |
| 345 | 23.00 | nheo | 0.49/0.46 | 12.4/-13.2 | 115,219,204 | 1181 | nheo; cyan/teal; 3 quả châu treo + bokeh; vòng hạt xanh |
| 346 | 23.07 | nheo | 0.49/0.46 | 12.6/-13.4 | 109,219,210 | 1190 | nheo; cyan/teal; 3 quả châu treo + bokeh; vòng hạt xanh |
| 347 | 23.13 | nheo | 0.49/0.46 | 12.8/-13.3 | 106,219,203 | 1176 | nheo; cyan/teal; 3 quả châu treo + bokeh; vòng hạt xanh |
| 348 | 23.20 | nheo | 0.47/0.46 | 12.9/-13.1 | 187,219,157 | 1183 | nheo; xanh lá; 3 quả châu treo + bokeh; vòng hạt xanh |
| 349 | 23.27 | nheo | 0.47/0.47 | 12.6/-12.5 | 238,164,73 | 1191 | nheo; cam; 3 quả châu treo + bokeh; vòng hạt xanh |
| 350 | 23.33 | nheo | 0.56/0.56 | 13.0/-13.0 | 238,162,69 | 1187 | nheo; cam; 3 quả châu treo + bokeh; vòng hạt xanh |
| 351 | 23.40 | nheo | 0.53/0.53 | 12.8/-13.2 | 239,160,67 | 1171 | nheo; cam; 3 quả châu treo + bokeh; vòng hạt xanh |
| 352 | 23.47 | nheo | 0.51/0.46 | 12.1/-13.1 | 238,160,66 | 1193 | nheo; cam; 3 quả châu treo + bokeh; vòng hạt xanh |
| 353 | 23.53 | nheo | 0.49/0.46 | 11.3/-13.1 | 234,157,63 | 1177 | nheo; cam; 3 quả châu treo + bokeh; vòng hạt xanh |
| 354 | 23.60 | nheo | 0.49/0.46 | 10.7/-13.0 | 236,150,64 | 1157 | nheo; cam; 3 quả châu treo + bokeh; vòng hạt xanh |
| 355 | 23.67 | nheo | 0.47/0.46 | 10.3/-12.9 | 237,148,60 | 1187 | nheo; cam; 3 quả châu treo + bokeh; vòng hạt xanh |
| 356 | 23.73 | nheo | 0.46/0.46 | 10.4/-13.2 | 219,189,209 | 1171 | nheo; nhạt; 3 quả châu treo + bokeh; vòng hạt xanh |
| 357 | 23.80 | nheo | 0.51/0.54 | 10.5/-13.0 | 55,135,251 | 1185 | nheo; xanh dương; 3 quả châu treo + bokeh; vòng hạt xanh |
| 358 | 23.87 | nheo | 0.49/0.49 | 10.6/-12.9 | 59,136,239 | 1191 | nheo; xanh dương; 3 quả châu treo + bokeh; vòng hạt xanh |
| 359 | 23.93 | nheo | 0.47/0.47 | 11.0/-12.9 | 90,152,219 | 1195 | nheo; xanh dương; 3 quả châu treo + bokeh; vòng hạt xanh |
| 360 | 24.00 | nheo | 0.49/0.46 | 11.8/-12.7 | 122,156,219 | 1190 | nheo; xanh dương; 3 quả châu treo + bokeh; vòng hạt xanh |
| 361 | 24.07 | nheo | 0.49/0.47 | 12.7/-12.9 | 100,157,219 | 1183 | nheo; xanh dương; 3 quả châu treo + bokeh; vòng hạt xanh |
| 362 | 24.13 | nheo | 0.49/0.49 | 12.5/-12.9 | 93,152,224 | 1180 | nheo; xanh dương; 3 quả châu treo + bokeh; vòng hạt xanh |
| 363 | 24.20 | nheo | 0.53/0.56 | 12.3/-12.5 | 86,147,220 | 1164 | nheo; xanh dương; 3 quả châu treo + bokeh; vòng hạt xanh |
| 364 | 24.27 | nheo | 0.56/0.56 | 13.2/-13.0 | 109,219,206 | 1176 | nheo; cyan/teal; 3 quả châu treo + bokeh; vòng hạt xanh |
| 365 | 24.33 | nheo | 0.53/0.53 | 13.0/-12.8 | 94,239,153 | 1181 | nheo; xanh lá; 3 quả châu treo + bokeh; vòng hạt xanh |
| 366 | 24.40 | nheo | 0.49/0.46 | 12.8/-12.8 | 95,232,158 | 1197 | nheo; xanh lá; 3 quả châu treo + bokeh; vòng hạt xanh |
| 367 | 24.47 | nheo | 0.49/0.44 | 12.7/-13.0 | 95,230,160 | 1179 | nheo; xanh lá; 3 quả châu treo + bokeh; vòng hạt xanh |
| 368 | 24.53 | nheo | 0.49/0.46 | 12.4/-13.1 | 91,236,160 | 1173 | nheo; xanh lá; 3 quả châu treo + bokeh; vòng hạt xanh |
| 369 | 24.60 | nheo | 0.54/0.56 | 12.1/-13.5 | 78,240,161 | 1169 | nheo; xanh lá; 3 quả châu treo + bokeh; vòng hạt xanh |
| 370 | 24.67 | nheo | 0.53/0.53 | 10.9/-13.4 | 65,245,163 | 1185 | nheo; xanh lá; 3 quả châu treo + bokeh; vòng hạt xanh |
| 371 | 24.73 | nheo | 0.49/0.47 | 10.6/-13.3 | 110,254,125 | 1176 | nheo; xanh lá; 3 quả châu treo + bokeh; vòng hạt xanh |
| 372 | 24.80 | nheo | 0.47/0.47 | 10.4/-13.2 | 175,252,89 | 1185 | nheo; xanh lá; 3 quả châu treo + bokeh; vòng hạt xanh |
| 373 | 24.87 | nheo | 0.47/0.47 | 10.5/-13.4 | 232,228,60 | 1197 | nheo; vàng; 3 quả châu treo + bokeh; vòng hạt xanh |
| 374 | 24.93 | nheo | 0.47/0.46 | 10.9/-13.3 | 226,216,67 | 1196 | nheo; vàng; 3 quả châu treo + bokeh; vòng hạt xanh |
| 375 | 25.00 | nheo | 0.54/0.54 | 11.2/-13.6 | 227,214,62 | 1193 | nheo; vàng; 3 quả châu treo + bokeh; vòng hạt xanh |
| 376 | 25.07 | nheo | 0.53/0.53 | 11.7/-13.5 | 230,243,57 | 1199 | nheo; vàng; 3 quả châu treo + bokeh; vòng hạt xanh |
| 377 | 25.13 | nheo | 0.56/0.56 | 11.6/-13.4 | 228,241,58 | 1202 | nheo; vàng; 3 quả châu treo + bokeh; vòng hạt xanh |
| 378 | 25.20 | nheo | 0.47/0.49 | 12.5/-13.1 | 228,240,64 | 1193 | nheo; vàng; 3 quả châu treo + bokeh; vòng hạt xanh |
| 379 | 25.27 | nheo | 0.47/0.47 | 12.8/-13.2 | 227,239,69 | 1194 | nheo; vàng; 3 quả châu treo + bokeh; vòng hạt xanh |
| 380 | 25.33 | nheo | 0.49/0.46 | 12.8/-12.9 | 224,220,80 | 1194 | nheo; vàng; 3 quả châu treo + bokeh; vòng hạt xanh |
| 381 | 25.40 | nheo | 0.54/0.54 | 13.1/-12.9 | 156,235,141 | 1073 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 382 | 25.47 | nheo | 0.53/0.53 | 12.8/-12.6 | 89,233,219 | 1078 | nheo; cyan/teal; 3 quả châu treo + bokeh |
| 383 | 25.53 | nheo | 0.53/0.56 | 12.1/-12.1 | 79,232,219 | 1062 | nheo; cyan/teal; 3 quả châu treo + bokeh |
| 384 | 25.60 | nheo | 0.47/0.49 | 12.2/-12.7 | 82,235,222 | 1060 | nheo; cyan/teal; 3 quả châu treo + bokeh |
| 385 | 25.67 | nheo | 0.47/0.47 | 11.7/-13.3 | 79,236,226 | 1070 | nheo; cyan/teal; 3 quả châu treo + bokeh |
| 386 | 25.73 | nheo | 0.49/0.46 | 11.1/-13.1 | 100,219,213 | 1066 | nheo; cyan/teal; 3 quả châu treo + bokeh |
| 387 | 25.80 | nheo | 0.47/0.47 | 10.6/-13.1 | 60,229,235 | 1058 | nheo; cyan/teal; 3 quả châu treo + bokeh |
| 388 | 25.87 | nheo | 0.46/0.51 | 10.7/-13.1 | 54,242,253 | 1048 | nheo; cyan/teal; 3 quả châu treo + bokeh |
| 389 | 25.93 | nheo | 0.53/0.51 | 10.7/-13.4 | 168,219,166 | 1040 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 390 | 26.00 | nheo | 0.58/0.58 | 11.0/-13.5 | 243,149,58 | 1050 | nheo; cam; 3 quả châu treo + bokeh |
| 391 | 26.07 | nheo | 0.54/0.53 | 11.2/-13.2 | 235,146,63 | 1050 | nheo; cam; 3 quả châu treo + bokeh |
| 392 | 26.13 | nheo | 0.51/0.51 | 11.6/-13.3 | 232,148,69 | 1058 | nheo; cam; 3 quả châu treo + bokeh |
| 393 | 26.20 | mở vừa | 0.63/0.63 | 12.6/-13.7 | 242,153,73 | 1025 | mở vừa; cam; 3 quả châu treo + bokeh |
| 394 | 26.27 | mở vừa | 0.77/0.77 | 13.0/-14.0 | 246,152,77 | 1036 | mở vừa; cam; 3 quả châu treo + bokeh |
| 395 | 26.33 | mở vừa | 0.88/0.89 | 12.8/-13.6 | 250,150,82 | 1038 | mở vừa; cam; 3 quả châu treo + bokeh |
| 396 | 26.40 | mở | 1.02/1.00 | 13.1/-13.0 | 251,148,86 | 1043 | mở; cam; 3 quả châu treo + bokeh |
| 397 | 26.47 | mở vừa | 0.88/0.91 | 11.5/-10.3 | 179,187,219 | 1037 | mở vừa; xanh dương; 3 quả châu treo + bokeh |
| 398 | 26.53 | mở vừa | 0.93/0.95 | 13.0/-13.0 | 55,136,251 | 1027 | mở vừa; xanh dương; 3 quả châu treo + bokeh |
| 399 | 26.60 | mở vừa | 0.88/0.88 | 13.2/-13.5 | 56,137,248 | 1031 | mở vừa; xanh dương; 3 quả châu treo + bokeh |
| 400 | 26.67 | mở vừa | 0.88/0.89 | 12.9/-13.7 | 57,138,244 | 1027 | mở vừa; xanh dương; 3 quả châu treo + bokeh |
| 401 | 26.73 | mở vừa | 0.82/0.82 | 12.3/-13.7 | 56,136,250 | 1021 | mở vừa; xanh dương; 3 quả châu treo + bokeh |
| 402 | 26.80 | mở vừa | 0.79/0.79 | 11.6/-13.5 | 55,135,254 | 1013 | mở vừa; xanh dương; 3 quả châu treo + bokeh |
| 403 | 26.87 | mở vừa | 0.79/0.82 | 11.5/-13.4 | 55,135,254 | 1018 | mở vừa; xanh dương; 3 quả châu treo + bokeh |
| 404 | 26.93 | mở vừa | 0.82/0.84 | 11.6/-13.5 | 55,135,254 | 1015 | mở vừa; xanh dương; 3 quả châu treo + bokeh |
| 405 | 27.00 | mở vừa | 0.81/0.81 | 11.7/-13.6 | 61,204,221 | 1029 | mở vừa; cyan/teal; 3 quả châu treo + bokeh |
| 406 | 27.07 | mở vừa | 0.81/0.82 | 11.8/-13.6 | 54,255,167 | 1032 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 407 | 27.13 | mở vừa | 0.82/0.84 | 12.1/-13.8 | 55,253,167 | 1029 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 408 | 27.20 | mở vừa | 0.82/0.82 | 12.3/-13.8 | 55,253,167 | 1036 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 409 | 27.27 | mở vừa | 0.81/0.81 | 12.8/-13.5 | 55,253,166 | 1034 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 410 | 27.33 | mở vừa | 0.81/0.82 | 12.9/-13.4 | 56,250,163 | 1032 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 411 | 27.40 | mở vừa | 0.75/0.75 | 11.9/-11.7 | 58,235,148 | 1050 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 412 | 27.47 | mở vừa | 0.70/0.72 | 12.1/-10.0 | 135,219,109 | 1049 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 413 | 27.53 | mở vừa | 0.79/0.79 | 12.7/-11.7 | 165,236,83 | 1043 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 414 | 27.60 | mở vừa | 0.86/0.88 | 14.0/-13.6 | 226,246,54 | 1040 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 415 | 27.67 | mở vừa | 0.84/0.84 | 13.5/-13.7 | 224,250,53 | 1052 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 416 | 27.73 | mở vừa | 0.82/0.82 | 13.0/-13.7 | 224,250,53 | 1058 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 417 | 27.80 | mở vừa | 0.81/0.81 | 12.4/-13.8 | 226,253,54 | 1037 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 418 | 27.87 | mở vừa | 0.81/0.79 | 11.8/-13.5 | 230,253,54 | 1023 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 419 | 27.93 | mở vừa | 0.89/0.81 | 12.4/-13.5 | 234,254,55 | 1032 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 420 | 28.00 | mở vừa | 0.81/0.81 | 11.7/-13.6 | 234,254,54 | 1021 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 421 | 28.07 | mở vừa | 0.79/0.82 | 11.7/-13.6 | 234,254,54 | 1029 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 422 | 28.13 | mở vừa | 0.79/0.82 | 11.6/-13.7 | 212,254,54 | 1040 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 423 | 28.20 | mở vừa | 0.79/0.82 | 11.8/-13.7 | 188,254,52 | 1033 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 424 | 28.27 | mở vừa | 0.79/0.91 | 12.1/-14.4 | 186,254,52 | 1004 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 425 | 28.33 | mở vừa | 0.81/0.82 | 12.6/-13.7 | 188,253,53 | 1013 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 426 | 28.40 | mở vừa | 0.81/0.82 | 13.0/-13.5 | 188,252,53 | 1016 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 427 | 28.47 | mở vừa | 0.81/0.82 | 13.2/-13.3 | 188,248,54 | 1009 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 428 | 28.53 | mở vừa | 0.81/0.82 | 13.3/-13.1 | 188,246,54 | 1008 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 429 | 28.60 | mở vừa | 0.82/0.82 | 13.2/-12.8 | 188,246,54 | 1000 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 430 | 28.67 | mở vừa | 0.82/0.82 | 13.2/-12.9 | 223,210,61 | 993 | mở vừa; vàng; 3 quả châu treo + bokeh |
| 431 | 28.73 | mở vừa | 0.91/0.82 | 13.8/-13.1 | 243,153,58 | 1004 | mở vừa; cam; 3 quả châu treo + bokeh |
| 432 | 28.80 | mở vừa | 0.82/0.91 | 12.6/-14.3 | 247,152,58 | 992 | mở vừa; cam; 3 quả châu treo + bokeh |
| 433 | 28.87 | mở vừa | 0.82/0.82 | 11.9/-13.6 | 253,151,56 | 993 | mở vừa; cam; 3 quả châu treo + bokeh |
| 434 | 28.93 | mở vừa | 0.82/0.82 | 11.6/-13.6 | 254,154,58 | 1000 | mở vừa; cam; 3 quả châu treo + bokeh |
| 435 | 29.00 | mở vừa | 0.84/0.82 | 11.3/-13.6 | 254,157,62 | 984 | mở vừa; cam; 3 quả châu treo + bokeh |
| 436 | 29.07 | mở vừa | 0.88/0.84 | 12.0/-12.6 | 254,159,64 | 990 | mở vừa; cam; 3 quả châu treo + bokeh |
| 437 | 29.13 | mở vừa | 0.93/0.89 | 12.3/-11.8 | 254,160,66 | 1007 | mở vừa; cam; 3 quả châu treo + bokeh |
| 438 | 29.20 | mở vừa | 0.91/0.91 | 12.4/-11.9 | 219,190,202 | 1008 | mở vừa; nhạt; 3 quả châu treo + bokeh |
| 439 | 29.27 | mở | 0.91/1.04 | 12.7/-12.2 | 81,146,253 | 992 | mở; xanh dương; 3 quả châu treo + bokeh |
| 440 | 29.33 | mở vừa | 0.91/0.96 | 13.0/-11.8 | 81,146,253 | 1023 | mở vừa; xanh dương; 3 quả châu treo + bokeh |
| 441 | 29.40 | mở vừa | 0.91/0.95 | 13.6/-11.6 | 81,146,253 | 1013 | mở vừa; xanh dương; 3 quả châu treo + bokeh |
| 442 | 29.47 | mở vừa | 0.93/0.95 | 14.2/-11.5 | 79,145,252 | 1005 | mở vừa; xanh dương; 3 quả châu treo + bokeh |
| 443 | 29.53 | mở | 1.00/0.95 | 14.1/-12.5 | 80,144,253 | 1013 | mở; xanh dương; 3 quả châu treo + bokeh |
| 444 | 29.60 | mở | 0.98/0.98 | 12.2/-13.5 | 82,145,250 | 1009 | mở; xanh dương; 3 quả châu treo + bokeh |
| 445 | 29.67 | mở | 0.95/0.98 | 11.8/-13.4 | 81,145,251 | 1011 | mở; xanh dương; 3 quả châu treo + bokeh |
| 446 | 29.73 | mở | 0.95/0.96 | 11.8/-13.6 | 90,210,223 | 1015 | mở; cyan/teal; 3 quả châu treo + bokeh |
| 447 | 29.80 | mở vừa | 0.93/0.96 | 11.5/-13.8 | 83,254,171 | 1018 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 448 | 29.87 | mở | 0.93/1.05 | 11.3/-14.7 | 84,253,173 | 1024 | mở; xanh lá; 3 quả châu treo + bokeh |
| 449 | 29.93 | mở | 0.96/0.98 | 10.9/-14.4 | 83,253,173 | 1027 | mở; xanh lá; 3 quả châu treo + bokeh |
| 450 | 30.00 | mở | 1.04/0.93 | 11.1/-14.5 | 84,254,174 | 1015 | mở; xanh lá; 3 quả châu treo + bokeh |
| 451 | 30.07 | mở | 0.98/0.93 | 10.3/-14.7 | 85,254,174 | 1009 | mở; xanh lá; 3 quả châu treo + bokeh |
| 452 | 30.13 | mở | 1.00/0.98 | 10.6/-12.2 | 117,251,171 | 1025 | mở; xanh lá; 3 quả châu treo + bokeh |
| 453 | 30.20 | mở vừa | 0.88/0.89 | 10.6/-11.6 | 152,248,133 | 1017 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 454 | 30.27 | mở vừa | 0.86/0.89 | 10.5/-12.1 | 187,248,110 | 1024 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 455 | 30.33 | mở vừa | 0.88/0.89 | 11.0/-12.8 | 236,246,99 | 1134 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 456 | 30.40 | mở vừa | 0.86/0.91 | 11.3/-12.8 | 232,243,109 | 1123 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 457 | 30.47 | mở vừa | 0.86/0.93 | 11.2/-13.0 | 229,241,111 | 1116 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 458 | 30.53 | mở vừa | 0.89/0.88 | 10.6/-12.0 | 229,233,116 | 1117 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 459 | 30.60 | mở vừa | 0.89/0.86 | 11.3/-13.4 | 230,219,117 | 1111 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 460 | 30.67 | mở vừa | 0.89/0.88 | 11.5/-13.8 | 232,207,93 | 1111 | mở vừa; vàng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 461 | 30.73 | mở vừa | 0.82/0.77 | 11.9/-13.6 | 232,195,100 | 1124 | mở vừa; cam; 3 quả châu treo + bokeh; vòng hạt hồng |
| 462 | 30.80 | mở vừa | 0.81/0.74 | 12.3/-13.6 | 234,181,106 | 1115 | mở vừa; cam; 3 quả châu treo + bokeh; vòng hạt hồng |
| 463 | 30.87 | mở vừa | 0.86/0.75 | 14.6/-11.9 | 243,162,114 | 1122 | mở vừa; cam; 3 quả châu treo + bokeh; vòng hạt hồng |
| 464 | 30.93 | mở vừa | 0.88/0.88 | 14.1/-9.9 | 244,144,121 | 1124 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 465 | 31.00 | mở vừa | 0.88/0.89 | 13.5/-10.1 | 245,142,121 | 1106 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 466 | 31.07 | mở vừa | 0.88/0.88 | 12.9/-10.3 | 244,144,120 | 1108 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 467 | 31.13 | mở vừa | 0.89/0.84 | 12.6/-10.3 | 243,144,121 | 1108 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 468 | 31.20 | mở vừa | 0.77/0.86 | 12.1/-10.5 | 242,144,121 | 1101 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 469 | 31.27 | mở vừa | 0.79/0.81 | 11.9/-12.4 | 240,145,121 | 1093 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 470 | 31.33 | mở vừa | 0.75/0.79 | 12.0/-12.6 | 239,145,121 | 1114 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 471 | 31.40 | mở vừa | 0.75/0.79 | 12.3/-12.7 | 239,146,121 | 1115 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 472 | 31.47 | mở vừa | 0.75/0.77 | 12.7/-12.7 | 237,147,121 | 1108 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 473 | 31.53 | mở vừa | 0.75/0.77 | 13.7/-12.6 | 236,146,120 | 1118 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 474 | 31.60 | mở vừa | 0.72/0.72 | 14.7/-11.8 | 86,248,169 | 1111 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 475 | 31.67 | mở vừa | 0.74/0.67 | 15.2/-10.9 | 86,243,165 | 1120 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 476 | 31.73 | mở vừa | 0.74/0.72 | 15.9/-13.2 | 89,242,161 | 1116 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 477 | 31.80 | mở vừa | 0.70/0.74 | 15.7/-15.0 | 92,243,163 | 1122 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 478 | 31.87 | mở vừa | 0.65/0.75 | 12.6/-15.2 | 95,240,161 | 1114 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 479 | 31.93 | mở vừa | 0.70/0.77 | 12.6/-15.3 | 94,244,167 | 1119 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 480 | 32.00 | mở vừa | 0.75/0.77 | 12.8/-15.7 | 94,247,171 | 1125 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 481 | 32.07 | mở vừa | 0.77/0.81 | 12.1/-15.5 | 236,147,124 | 1111 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 482 | 32.13 | mở vừa | 0.75/0.77 | 11.1/-15.2 | 237,147,124 | 1139 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 483 | 32.20 | mở vừa | 0.75/0.77 | 10.8/-15.2 | 237,148,124 | 1087 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 484 | 32.27 | mở vừa | 0.75/0.75 | 10.8/-15.1 | 237,147,124 | 1116 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 485 | 32.33 | mở vừa | 0.75/0.81 | 10.8/-15.1 | 236,147,123 | 1135 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 486 | 32.40 | mở vừa | 0.75/0.77 | 11.4/-13.3 | 236,144,122 | 1122 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 487 | 32.47 | mở vừa | 0.75/0.77 | 12.3/-11.4 | 235,144,119 | 1132 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 488 | 32.53 | mở vừa | 0.75/0.77 | 12.7/-11.4 | 235,144,118 | 1124 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 489 | 32.60 | mở vừa | 0.75/0.77 | 13.5/-11.3 | 234,144,118 | 1118 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 490 | 32.67 | mở vừa | 0.74/0.74 | 14.0/-11.1 | 84,245,168 | 1118 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 491 | 32.73 | mở vừa | 0.72/0.72 | 15.0/-13.4 | 88,243,164 | 1098 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 492 | 32.80 | mở vừa | 0.68/0.68 | 15.9/-14.6 | 93,240,161 | 1109 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 493 | 32.87 | mở vừa | 0.70/0.70 | 16.1/-15.0 | 92,242,165 | 1096 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 494 | 32.93 | mở vừa | 0.75/0.75 | 15.9/-15.3 | 90,244,167 | 1114 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 495 | 33.00 | mở vừa | 0.75/0.75 | 15.4/-15.4 | 91,246,168 | 1096 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 496 | 33.07 | mở vừa | 0.72/0.77 | 14.5/-15.7 | 90,250,172 | 1081 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 497 | 33.13 | mở vừa | 0.72/0.77 | 12.8/-13.8 | 90,253,172 | 1100 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 498 | 33.20 | mở vừa | 0.74/0.72 | 11.0/-11.1 | 83,253,173 | 1082 | mở vừa; xanh lá; 3 quả châu treo + bokeh; vòng hạt hồng |
| 499 | 33.27 | mở vừa | 0.75/0.75 | 10.8/-11.1 | 236,143,119 | 1090 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 500 | 33.33 | mở vừa | 0.75/0.74 | 10.9/-11.0 | 236,143,119 | 1087 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; vòng hạt hồng |
| 501 | 33.40 | mở vừa | 0.75/0.74 | 10.8/-11.1 | 236,143,119 | 1036 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh |
| 502 | 33.47 | mở vừa | 0.75/0.75 | 10.7/-11.2 | 236,143,119 | 1026 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh |
| 503 | 33.53 | mở vừa | 0.70/0.77 | 11.4/-13.1 | 236,146,122 | 1026 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh |
| 504 | 33.60 | mở vừa | 0.68/0.74 | 12.2/-15.0 | 234,149,122 | 1012 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh |
| 505 | 33.67 | mở vừa | 0.88/0.79 | 13.7/-15.3 | 231,150,122 | 1038 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh |
| 506 | 33.73 | mở | 1.04/1.02 | 14.5/-16.0 | 94,243,162 | 996 | mở; xanh lá; 3 quả châu treo + bokeh |
| 507 | 33.80 | mở | 1.12/1.15 | 14.2/-15.5 | 95,240,157 | 981 | mở; xanh lá; 3 quả châu treo + bokeh |
| 508 | 33.87 | mở | 1.15/1.15 | 12.3/-13.8 | 83,236,154 | 994 | mở; xanh lá; 3 quả châu treo + bokeh |
| 509 | 33.93 | mở | 1.12/1.12 | 11.6/-11.8 | 79,238,155 | 1016 | mở; xanh lá; 3 quả châu treo + bokeh |
| 510 | 34.00 | mở vừa | 0.74/1.07 | 12.0/-11.5 | 83,240,158 | 994 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 511 | 34.07 | mở vừa | 0.74/0.74 | 12.0/-11.0 | 87,242,163 | 992 | mở vừa; xanh lá; 3 quả châu treo + bokeh |
| 512 | 34.13 | mở vừa | 0.74/0.74 | 12.0/-11.0 | 229,143,117 | 1025 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh |
| 513 | 34.20 | mở vừa | 0.72/0.72 | 11.7/-10.9 | 230,138,115 | 1005 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh |
| 514 | 34.27 | mở | 1.07/1.00 | 10.7/-10.4 | 226,131,111 | 994 | mở; đỏ/hồng; 3 quả châu treo + bokeh |
| 515 | 34.33 | mở | 1.15/1.05 | 10.2/-10.3 | 224,133,113 | 993 | mở; đỏ/hồng; 3 quả châu treo + bokeh |
| 516 | 34.40 | mở vừa | 0.68/1.04 | 10.9/-11.3 | 230,136,117 | 1011 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh |
| 517 | 34.47 | nheo | 0.49/0.51 | 10.6/-13.4 | 81,247,164 | 986 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 518 | 34.53 | nheo | 0.39/0.46 | 8.7/-15.6 | 111,219,149 | 996 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 519 | 34.60 | nheo | 0.37/0.40 | 8.7/-15.0 | 106,219,155 | 1009 | nheo; xanh lá; 3 quả châu treo + bokeh |
| 520 | 34.67 | nheo | 0.40/0.44 | 10.6/-14.5 | 91,231,156 | 1002 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 521 | 34.73 | nheo | 0.44/0.46 | 12.2/-13.5 | 93,240,158 | 1041 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 522 | 34.80 | nheo | 0.49/0.51 | 12.7/-13.4 | 101,241,158 | 1043 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 523 | 34.87 | nheo | 0.49/0.51 | 12.7/-12.9 | 129,230,149 | 1034 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 524 | 34.93 | nheo | 0.51/0.53 | 12.8/-12.6 | 156,219,143 | 1058 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 525 | 35.00 | nheo | 0.49/0.53 | 12.8/-12.3 | 184,219,148 | 1051 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 526 | 35.07 | nheo | 0.51/0.51 | 12.8/-12.5 | 219,216,153 | 1049 | nheo; vàng; 3 quả châu treo + bokeh; sao đáy |
| 527 | 35.13 | nheo | 0.61/0.53 | 12.8/-12.8 | 219,177,131 | 1071 | nheo; cam; 3 quả châu treo + bokeh; sao đáy |
| 528 | 35.20 | nheo | 0.61/0.61 | 12.0/-12.9 | 229,149,121 | 1081 | nheo; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy |
| 529 | 35.27 | mở vừa | 0.65/0.68 | 10.8/-12.7 | 94,246,168 | 1090 | mở vừa; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 530 | 35.33 | mở vừa | 0.61/0.63 | 10.5/-13.1 | 97,249,172 | 1114 | mở vừa; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 531 | 35.40 | nheo | 0.58/0.53 | 10.3/-13.3 | 97,253,172 | 1137 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 532 | 35.47 | nheo | 0.51/0.49 | 10.6/-13.3 | 99,252,170 | 1110 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 533 | 35.53 | nheo | 0.51/0.49 | 10.4/-13.5 | 96,252,168 | 1117 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 534 | 35.60 | nheo | 0.51/0.54 | 10.4/-13.8 | 100,251,168 | 1123 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 535 | 35.67 | nheo | 0.51/0.54 | 10.7/-13.7 | 104,247,165 | 1131 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 536 | 35.73 | nheo | 0.58/0.61 | 11.1/-13.7 | 100,246,169 | 1125 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 537 | 35.80 | mở vừa | 0.68/0.70 | 11.6/-13.5 | 233,148,122 | 1132 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy |
| 538 | 35.87 | mở vừa | 0.63/0.68 | 12.2/-13.3 | 229,149,121 | 1145 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy |
| 539 | 35.93 | nheo | 0.58/0.60 | 12.7/-13.0 | 226,150,118 | 1154 | nheo; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy |
| 540 | 36.00 | nheo | 0.54/0.54 | 12.9/-12.8 | 225,159,118 | 1132 | nheo; cam; 3 quả châu treo + bokeh; sao đáy |
| 541 | 36.07 | nheo | 0.53/0.53 | 12.8/-12.5 | 225,157,118 | 1128 | nheo; cam; 3 quả châu treo + bokeh; sao đáy |
| 542 | 36.13 | mở vừa | 0.68/0.56 | 11.9/-12.8 | 219,147,112 | 1114 | mở vừa; cam; 3 quả châu treo + bokeh; sao đáy |
| 543 | 36.20 | nheo | 0.56/0.60 | 12.2/-12.5 | 226,152,119 | 1131 | nheo; cam; 3 quả châu treo + bokeh; sao đáy |
| 544 | 36.27 | mở vừa | 0.67/0.68 | 11.6/-12.6 | 219,154,128 | 1122 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy |
| 545 | 36.33 | mở vừa | 0.67/0.67 | 11.8/-13.2 | 224,151,129 | 1161 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy |
| 546 | 36.40 | nheo | 0.61/0.58 | 10.5/-13.1 | 102,243,173 | 1151 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 547 | 36.47 | nheo | 0.60/0.49 | 9.9/-12.8 | 106,246,172 | 1133 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 548 | 36.53 | nheo | 0.54/0.53 | 10.6/-12.8 | 100,251,168 | 1134 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 549 | 36.60 | nheo | 0.53/0.58 | 10.7/-12.2 | 98,245,168 | 1162 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 550 | 36.67 | mở vừa | 0.58/0.68 | 10.3/-12.3 | 96,248,167 | 1139 | mở vừa; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 551 | 36.73 | mở vừa | 0.61/0.67 | 10.1/-13.7 | 96,250,169 | 1130 | mở vừa; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 552 | 36.80 | mở vừa | 0.65/0.65 | 11.6/-13.9 | 98,251,171 | 1139 | mở vừa; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 553 | 36.87 | nheo | 0.56/0.61 | 12.3/-13.6 | 104,242,164 | 1166 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 554 | 36.93 | nheo | 0.53/0.53 | 12.5/-13.3 | 116,241,160 | 1149 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 555 | 37.00 | nheo | 0.53/0.56 | 12.8/-13.2 | 227,157,119 | 1162 | nheo; cam; 3 quả châu treo + bokeh; sao đáy |
| 556 | 37.07 | nheo | 0.54/0.53 | 12.8/-12.8 | 225,159,118 | 1137 | nheo; cam; 3 quả châu treo + bokeh; sao đáy |
| 557 | 37.13 | nheo | 0.58/0.61 | 12.7/-12.4 | 223,150,115 | 1122 | nheo; cam; 3 quả châu treo + bokeh; sao đáy |
| 558 | 37.20 | mở vừa | 0.63/0.65 | 12.4/-12.0 | 225,147,116 | 1117 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy |
| 559 | 37.27 | mở vừa | 0.65/0.65 | 12.8/-13.0 | 229,148,121 | 1127 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy |
| 560 | 37.33 | nheo | 0.61/0.61 | 12.4/-13.2 | 229,149,122 | 1148 | nheo; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy |
| 561 | 37.40 | nheo | 0.54/0.56 | 11.6/-13.5 | 231,151,125 | 1155 | nheo; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy |
| 562 | 37.47 | nheo | 0.51/0.51 | 10.7/-13.4 | 105,248,168 | 1148 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 563 | 37.53 | nheo | 0.51/0.49 | 10.4/-13.5 | 101,251,170 | 1135 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 564 | 37.60 | nheo | 0.58/0.54 | 10.3/-13.5 | 92,254,172 | 1138 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 565 | 37.67 | mở vừa | 0.65/0.65 | 9.9/-13.7 | 89,253,171 | 1142 | mở vừa; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 566 | 37.73 | mở vừa | 0.74/0.72 | 9.5/-13.9 | 86,248,167 | 1110 | mở vừa; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 567 | 37.80 | mở vừa | 0.67/0.68 | 10.1/-14.0 | 90,250,169 | 1135 | mở vừa; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 568 | 37.87 | nheo | 0.60/0.63 | 11.1/-14.1 | 234,149,122 | 1128 | nheo; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy |
| 569 | 37.93 | nheo | 0.51/0.56 | 12.1/-14.0 | 230,150,123 | 1126 | nheo; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy |
| 570 | 38.00 | nheo | 0.54/0.58 | 12.5/-13.9 | 229,149,118 | 1149 | nheo; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy |
| 571 | 38.07 | nheo | 0.54/0.58 | 12.5/-13.6 | 222,149,113 | 1154 | nheo; cam; 3 quả châu treo + bokeh; sao đáy |
| 572 | 38.13 | nheo | 0.54/0.54 | 12.8/-13.2 | 219,150,111 | 1128 | nheo; cam; 3 quả châu treo + bokeh; sao đáy |
| 573 | 38.20 | nheo | 0.53/0.53 | 12.5/-12.9 | 126,219,145 | 1129 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 574 | 38.27 | nheo | 0.49/0.49 | 11.8/-12.4 | 148,219,136 | 1146 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy |
| 575 | 38.33 | nheo | 0.47/0.47 | 11.5/-12.4 | 137,219,145 | 1174 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 576 | 38.40 | nheo | 0.46/0.47 | 11.0/-12.6 | 135,219,140 | 1148 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 577 | 38.47 | nheo | 0.46/0.46 | 10.3/-12.7 | 140,219,149 | 1157 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 578 | 38.53 | nheo | 0.44/0.46 | 9.7/-12.8 | 127,219,148 | 1177 | nheo; xanh lá; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 579 | 38.60 | nheo | 0.47/0.49 | 10.0/-13.4 | 219,150,108 | 1194 | nheo; cam; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 580 | 38.67 | nheo | 0.44/0.49 | 9.5/-13.5 | 219,149,107 | 1185 | nheo; cam; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 581 | 38.73 | nheo | 0.42/0.47 | 9.4/-13.5 | 219,151,108 | 1184 | nheo; cam; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 582 | 38.80 | nheo | 0.40/0.46 | 9.4/-13.5 | 219,148,110 | 1230 | nheo; cam; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 583 | 38.87 | nheo | 0.40/0.44 | 9.7/-13.6 | 219,147,109 | 1246 | nheo; cam; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 584 | 38.93 | nheo | 0.40/0.44 | 9.7/-13.7 | 219,152,109 | 1232 | nheo; cam; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 585 | 39.00 | nheo | 0.40/0.42 | 9.7/-13.7 | 219,150,110 | 1262 | nheo; cam; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 586 | 39.07 | nheo | 0.40/0.42 | 9.7/-13.8 | 219,148,111 | 1286 | nheo; cam; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 587 | 39.13 | nheo | 0.40/0.39 | 9.6/-13.7 | 219,148,111 | 1292 | nheo; cam; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 588 | 39.20 | nheo | 0.40/0.37 | 9.6/-13.8 | 219,150,113 | 1299 | nheo; cam; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 589 | 39.27 | nheo | 0.40/0.35 | 9.6/-13.7 | 219,150,112 | 1315 | nheo; cam; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 590 | 39.33 | nheo | 0.40/0.33 | 9.6/-13.8 | 219,148,110 | 1324 | nheo; cam; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 591 | 39.40 | nheo | 0.39/0.32 | 9.6/-13.7 | 219,152,114 | 1319 | nheo; cam; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 592 | 39.47 | nheo | 0.39/0.32 | 9.5/-13.8 | 219,158,112 | 1327 | nheo; cam; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 593 | 39.53 | nheo mạnh | 0.40/0.28 | 9.4/-13.5 | 219,158,116 | 1317 | nheo mạnh; cam; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 594 | 39.60 | nheo | 0.40/0.30 | 9.4/-13.8 | 219,160,114 | 1320 | nheo; cam; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 595 | 39.67 | nheo mạnh | 0.40/0.28 | 9.3/-13.6 | 219,156,114 | 1322 | nheo mạnh; cam; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 596 | 39.73 | nheo mạnh | 0.40/0.26 | 9.2/-13.4 | 219,161,118 | 1313 | nheo mạnh; cam; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 597 | 39.80 | nheo | 0.42/0.30 | 9.5/-13.8 | 219,159,112 | 1303 | nheo; cam; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 598 | 39.87 | nheo | 0.42/0.33 | 10.4/-14.2 | 219,153,121 | 1318 | nheo; cam; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 599 | 39.93 | nheo | 0.44/0.42 | 11.6/-14.0 | 222,151,121 | 1310 | nheo; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 600 | 40.00 | nheo | 0.51/0.56 | 12.5/-13.9 | 230,153,122 | 1317 | nheo; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 601 | 40.07 | mở vừa | 0.63/0.65 | 12.6/-13.8 | 233,149,122 | 1297 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 602 | 40.13 | mở vừa | 0.77/0.79 | 12.7/-14.0 | 235,149,123 | 1222 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 603 | 40.20 | mở vừa | 0.86/0.86 | 12.9/-14.1 | 236,148,123 | 1157 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 604 | 40.27 | mở vừa | 0.84/0.86 | 12.7/-14.0 | 237,148,122 | 1092 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 605 | 40.33 | mở vừa | 0.84/0.82 | 12.4/-13.7 | 237,147,122 | 1036 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 606 | 40.40 | mở vừa | 0.86/0.84 | 12.5/-13.7 | 237,147,122 | 1004 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 607 | 40.47 | mở vừa | 0.88/0.86 | 12.6/-13.7 | 237,147,122 | 982 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 608 | 40.53 | mở vừa | 0.88/0.86 | 12.6/-13.6 | 237,147,122 | 941 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 609 | 40.60 | mở vừa | 0.88/0.88 | 12.6/-13.6 | 237,147,122 | 891 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 610 | 40.67 | mở vừa | 0.88/0.88 | 12.6/-13.6 | 237,147,122 | 793 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; sao đáy; sao xanh giữa |
| 611 | 40.73 | mở vừa | 0.88/0.86 | 12.6/-13.6 | 237,147,122 | 751 | mở vừa; đỏ/hồng; 3 quả châu treo + bokeh; sao xanh giữa |
| 612 | 40.80 | mở | 0.96/0.95 | 11.8/-11.6 | 236,169,122 | 702 | mở; cam; 3 quả châu treo + bokeh; sao xanh giữa |
| 613 | 40.87 | mở | 1.04/0.89 | 11.4/-11.7 | 193,219,114 | 667 | mở; xanh lá; 3 quả châu treo + bokeh; sao xanh giữa |
| 614 | 40.93 | mở | 1.04/0.91 | 11.1/-12.0 | 88,225,208 | 641 | mở; cyan/teal; 3 quả châu treo + bokeh; sao xanh giữa |
| 615 | 41.00 | mở | 1.04/0.93 | 11.9/-12.2 | 78,207,225 | 589 | mở; cyan/teal; 3 quả châu treo + bokeh; sao xanh giữa |
| 616 | 41.07 | mở vừa | 0.88/0.98 | 12.2/-12.4 | 61,185,234 | 575 | mở vừa; cyan/teal; 3 quả châu treo + bokeh; sao xanh giữa |
| 617 | 41.13 | mở vừa | 0.86/0.96 | 11.9/-12.1 | 48,165,238 | 551 | mở vừa; xanh dương; 3 quả châu treo + bokeh; sao xanh giữa |
| 618 | 41.20 | mở vừa | 0.89/1.00 | 11.4/-10.9 | 27,143,243 | 532 | mở vừa; xanh dương; quả châu kéo lên / FX tắt dần; sao xanh giữa |
| 619 | 41.27 | mở vừa | 0.93/0.91 | 12.1/-11.3 | 14,164,236 | 485 | mở vừa; cyan/teal; quả châu kéo lên / FX tắt dần |
| 620 | 41.33 | mở vừa | 0.88/0.91 | 12.3/-13.2 | 16,227,232 | 470 | mở vừa; cyan/teal; quả châu kéo lên / FX tắt dần |
| 621 | 41.40 | mở vừa | 0.91/0.82 | 12.3/-13.4 | 12,232,237 | 462 | mở vừa; cyan/teal; quả châu kéo lên / FX tắt dần |
| 622 | 41.47 | mở vừa | 0.98/0.89 | 12.9/-13.6 | 10,240,244 | 400 | mở vừa; cyan/teal; quả châu kéo lên / FX tắt dần |
| 623 | 41.53 | mở vừa | 0.96/0.86 | 13.6/-13.3 | 1,250,255 | 72 | mở vừa; cyan/teal; quả châu kéo lên / FX tắt dần |
| 624 | 41.60 | mở vừa | 0.77/0.88 | 13.5/-12.7 | 0,250,255 | 37 | mở vừa; cyan/teal; quả châu kéo lên / FX tắt dần |
| 625 | 41.67 | mở vừa | 0.75/0.93 | 13.3/-12.6 | 0,250,255 | 30 | mở vừa; cyan/teal; quả châu kéo lên / FX tắt dần |
| 626 | 41.73 | mở vừa | 0.75/0.75 | 13.2/-13.5 | 1,250,255 | 0 | mở vừa; cyan/teal; FX trống |
| 627 | 41.80 | mở vừa | 0.75/0.75 | 13.2/-13.4 | 0,251,254 | 0 | mở vừa; cyan/teal; FX trống |
| 628 | 41.87 | mở vừa | 0.75/0.75 | 13.0/-13.3 | 0,251,254 | 0 | mở vừa; cyan/teal; FX trống |
| 629 | 41.93 | mở vừa | 0.75/0.75 | 13.1/-13.3 | 0,251,254 | 0 | mở vừa; cyan/teal; FX trống |
| 630 | 42.00 | mở vừa | 0.75/0.74 | 13.1/-13.4 | 0,251,254 | 0 | mở vừa; cyan/teal; FX trống |
| 631 | 42.07 | mở vừa | 0.75/0.75 | 13.2/-13.5 | 0,251,254 | 0 | mở vừa; cyan/teal; FX trống |
| 632 | 42.13 | mở vừa | 0.75/0.75 | 13.2/-13.6 | 0,251,254 | 0 | mở vừa; cyan/teal; FX trống |
| 633 | 42.20 | mở vừa | 0.75/0.75 | 13.3/-13.6 | 0,251,254 | 0 | mở vừa; cyan/teal; FX trống |
| 634 | 42.27 | mở vừa | 0.77/0.77 | 13.4/-13.7 | 0,251,254 | 0 | mở vừa; cyan/teal; FX trống |
| 635 | 42.33 | mở vừa | 0.77/0.77 | 13.5/-13.7 | 0,251,254 | 0 | mở vừa; cyan/teal; FX trống |
