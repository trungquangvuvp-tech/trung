# Đánh giá tập 1 bản 4 — “Mỗi người chỉ được nói 20 từ mỗi ngày”

Ngày dựng: đêm 28/12/2026. File: `output/tap-01-v4.mp4` — 259,47 giây (4 phút 19 giây), 39.914.551 byte (~38 MB),
dọc 1080×1920, 30 fps, H.264 + AAC. Chưa đăng lên nền tảng nào, chờ Hạ duyệt.

## Cách làm
- Hình ảnh 3D chuyển động thật bằng Blender 4.2.23 LTS headless trên VM (PC của Hạ offline với Muse lúc dựng):
  nhân vật blocky có khớp tay/chân/đầu (Mít áo vàng mũ xanh, mẹ, Bơ, cô giáo, người bán bánh),
  5 bối cảnh (đường thị trấn, phòng ngủ, lớp học, hàng bánh, bàn ăn/cửa nhà), máy quay di chuyển trong không gian 3D.
  Hành động: đi bộ tay chân đung đưa, vẫy tay, giơ tay phát biểu, chạy, nhảy/rung khi ăn cay, viết thư, ôm, đọc thư.
- Số đếm là text object 3D trên đầu Mít, đúng dãy 20 → 16 → 7 → 3 → 0 → 3 (phép đếm 4+9+4+3=20, kiểm tra tự động trong code).
- Lời kể 736 chữ, 14 đoạn, giọng TTS tiếng Việt tăng tốc atempo=1,2 đúng yêu cầu; phụ đề lớn highlight từ khóa; nhạc nền nhẹ dưới giọng.
- Đánh đổi kỹ thuật: Eevee trên VM không có GPU chạy ~2 phút/khung nên render Cycles 1 sample, vật liệu emission + shading theo normal,
  ở 540×960 @20fps rồi upscale Lanczos lên 1080×1920 @30fps. Hình 3D hơi mềm, chuyển động 20fps gốc, nhưng là chuyển động thật, không phải zoom ảnh tĩnh.

## Tự kiểm tra (đã xem trực tiếp 9 khung QC + so khung liên tiếp)
- Khung 2s: hook “MỖI NGÀY CHỈ ĐƯỢC NÓI 20 TỪ!” rõ, phụ đề rõ, số 20 trên đầu Mít.
- Khung 65s: số 16, Mít vẫy tay, mẹ ở cửa. Khung 135s: số 3, hàng bánh, người bán sau quầy.
- Khung 170s: số 0 đỏ trước bảng lớp. Khung 205s: số 0, mẹ bên bàn ăn, Mít cầm giấy. Khung 255s: số 3, câu hỏi khán giả.
- Chuyển động: so 2 khung cách nhau 0,5s ở cảnh đi bộ, 3,17% pixel thay đổi rõ (>20 mức sáng) — nhân vật/máy quay di chuyển thật.
- Âm lượng: mean −20,5 dB, max −0,3 dB, không rè/vỡ tiếng. Phụ đề không mất đoạn nào trong các khung đã kiểm.

## Điểm tự đánh giá (thang 10)
- Hook: 8,5 — luật lạ + số 20 hiện ngay giây đầu, chữ hook lớn.
- Giữ chân: 8,0 — mỗi cảnh ~17–19s, số đếm tụt dần tạo tò mò; đoạn giữa (đi học) hơi đều.
- Hình ảnh/chuyển động: 7,0 — 3D động thật, màu tươi, nhưng nhân vật còn đơn giản, biểu cảm ít, hình upscale hơi mềm, phần dưới khung trống nhiều (dành cho phụ đề).
- Giọng đọc: 8,0 — 1,2x nghe nhanh gọn, rõ chữ; vẫn là giọng TTS nên cảm xúc đoạn thư chưa sâu.
- Kết thúc: 8,5 — “Con thương mẹ.” + câu hỏi bình luận, khép vòng số 3.
- Tổng thể: **8,0/10**.

## Lỗi còn lại (không nghiêm trọng, không cần render lại ngay)
1. Nhân vật phụ đôi lúc bị cắt ở mép khung khi máy quay lia (cảnh lớp học, cảnh mở đầu).
2. Người bán bánh bị mái che quầy che mất nửa mặt ở một số khung.
3. Biểu cảm khuôn mặt cố định (mắt/miệng không đổi khi cay, khóc, ngạc nhiên).
4. Cảnh viết thư: tờ giấy trắng, chưa có chữ viết tay hiện dần.
5. Chuyển động gốc 20fps, xem kỹ sẽ thấy hơi giật nhẹ so với 30fps thật.

## Đề xuất bản 5
- Render trên PC của Hạ bằng Blender portable ổ E (có GPU tích hợp, Eevee thật) ở 720×1280 hoặc 1080×1920 @30fps.
- Thêm biểu cảm: mắt nhắm khi cay, miệng há khi số về 0, má hồng, nước mắt khối nhỏ.
- Thêm hiệu ứng: số đếm nảy/pop khi tụt, bong bóng thoại “...” khi hết từ, chữ trên thư hiện dần.
- Cận cảnh hơn ở đoạn mẹ đọc thư, giảm khoảng trống dưới khung; thêm SFX nhỏ (chuông, tiếng “bíp” khi mất từ, im lặng 0,5s ở số 0).
