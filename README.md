# video-slideshow-after-effects

Dựng video slideshow du lịch 1920x1080, 30 fps từ ảnh + video trong 4 thư mục, chuyển cảnh theo nhịp nhạc.
Dựng bằng Python (OpenCV) và ffmpeg, không cần After Effects.

Repo chỉ chứa mã nguồn. Ảnh, video, nhạc của khách không được đưa lên đây (xem `.gitignore`).

## Cách chạy

Cần: `ffmpeg`, `pip install opencv-python-headless numpy pillow librosa`.

1. Đặt file vào `src/1` … `src/4` và nhạc vào `song.mp3`.
   Hoặc lưu trang `https://drive.google.com/embeddedfolderview?id=<ID>#list` của từng thư mục thành `list/1.html` … `list/4.html` rồi chạy `python3 fetch.py`.
2. Tải font `Pacifico-Regular.ttf` và `BebasNeue-Regular.ttf` (Google Fonts) vào `fonts/`.
3. `mkdir -p prev clips parts m`
4. `python3 prep.py`: thu nhỏ ảnh vào `img/`, tạo bảng ảnh xem trước.
5. `python3 beat.py`: dò nhịp nhạc (nhịp đang dùng ghi sẵn trong `render.py` và `audio.py`).
6. `bash clips.sh`: cắt các đoạn video của thư mục 3.
7. `python3 render.py info > info.txt; cat info.txt`: xem thời lượng, kiểm tra đủ ảnh và đúng thứ tự.
8. `python3 audio.py`: lặp nhạc theo đúng độ dài video.
9. `bash run.sh`: xuất 16 phần vào `parts/`.
10. Ghép:
    `for f in parts/*.mp4; do echo "file '$PWD/$f'"; done > parts.txt`
    `ffmpeg -f concat -safe 0 -i parts.txt -i audio.m4a -map 0:v -map 1:a -c copy -movflags +faststart video.mp4`

## File

- `render.py`: kịch bản cảnh, bố cục ảnh, xuất khung hình
- `travel.py`: hiệu ứng du lịch (bản đồ, máy bay, bưu thiếp, mây, sóng, màn trập…)
- `mid.py`, `prof.py`: xem thử khung hình, đo tốc độ

Tên file, mốc cắt video và tên địa điểm trong `clips.sh` và `render.py` viết riêng cho chuyến đi này.
