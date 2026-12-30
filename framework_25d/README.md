# Framework hoạt hình 2.5D của Vũ Quang Trung

Bộ script **tự viết riêng cho kênh** (clean-room): nhân vật phẳng PNG tách
lớp đứng trong bối cảnh 3D Blender có đèn, bóng và máy quay thật, render
chuỗi khung rồi ghép bằng FFmpeg. Không sao chép code của bất kỳ repo nào;
chỉ dùng ý tưởng chức năng chung của thể loại hoạt hình 2.5D. Giấy phép
**MIT**, chủ sở hữu: Vũ Quang Trung (xem `LICENSE`) — dùng, sửa, đăng kiếm tiền thoải mái.

## Cần có

- Blender portable trên ổ E: `E:\KenhStory\Apps\Blender\blender.exe`
- Python 3.10+ kèm Pillow: `pip install pillow`
- FFmpeg trong PATH

## Các file

| File | Việc |
|---|---|
| `make_character.py` | Vẽ nhân vật tách lớp đầu/thân/tay/chân/mắt/mày/miệng + badge đếm từ bằng Pillow |
| `stage.py` | Dựng bối cảnh 3D trong Blender: phòng, phòng tối, đường phố, lớp học, hàng bánh (3 lớp sâu), hàm `box/cyl/plane/light/camera` |
| `actor.py` | Gắn lớp nhân vật vào Blender, biểu cảm ghép lớp, đi bộ/vẫy tay/ngồi/giơ tay/nhảy/viết/ôm/gật đầu, badge trên đầu |
| `render_scene.py` | Điểm vào render: stills kiểm tra bố cục, chuỗi PNG 15fps bỏ qua khung đã có |
| `render_episode.py` | Render cả tập theo `timeline.json`: nhiều nhân vật/cảnh, badge đổi theo mốc thoại, đạo cụ chữ, sub-shot lia chậm; `--flat` vật liệu emission phẳng render CPU nhanh |
| `assemble.py` | Ghép khung + giọng đọc + phụ đề ASS karaoke + loudnorm thành MP4 dọc 1080×1920, 30fps |

## Chạy trên PC Windows (ổ E)

Mở PowerShell trong thư mục chứa bộ script này:

```powershell
# 1. Tạo nhân vật + badge vào E:\KenhStory\assets
python make_character.py --project-dir E:/KenhStory

# 2. Render 3 khung kiểm tra bố cục (cảnh đường, nhân vật đi bộ)
E:\KenhStory\Apps\Blender\blender.exe -b --python render_scene.py -- --project-dir E:/KenhStory --scene street --mode still

# 3. Render chuỗi khung 15fps (4500 khung ≈ 5 phút); chạy lại sẽ bỏ qua khung đã có
E:\KenhStory\Apps\Blender\blender.exe -b --python render_scene.py -- --project-dir E:/KenhStory --scene street --mode sequence --frames 4500

# 4. Ghép video dọc kèm giọng đọc và mốc từng chữ (JSON [{word,start,end}])
python assemble.py --project-dir E:/KenhStory --audio E:/KenhStory/voice.mp3 --words E:/KenhStory/words.json
```

Tuỳ chọn render: `--scene room|room_night|street|classroom|stall`, `--action walk|wave|sit|idle`,
`--character mit|me|bo|co|ban`, `--badge 20|16|7|3|0`, `--width/--height`,
`--engine eevee` (mặc định, hợp PC có card đồ họa tích hợp) hoặc
`--engine cycles` (CPU, chậm hơn nhưng chạy mọi máy).

## Ghi chú

- Đường dẫn dự án luôn truyền qua `--project-dir`, không ghi cứng đường dẫn
  của máy nào; đặt dự án trên ổ E để tránh đầy ổ C.
- Biểu cảm ghép từ lớp mắt/mày/miệng: `neutral, smile, happy, surprised,
  sad, cry, silent` (silent = dấu ba chấm khi hết từ).
- Đi bộ: chân luân phiên, tay ngược chân, thân nhún theo nhịp bước.
- Muốn thêm nhân vật/bối cảnh: thêm hàm vẽ trong `make_character.py` hoặc
  hàm cảnh trong `stage.py` rồi đăng ký vào `SCENES`.
