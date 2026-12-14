# Vườn bé vui

Ứng dụng học mà chơi cho bé từ 2 tuổi, bằng tiếng Việt. Chỉ một file `index.html`, mở bằng trình duyệt là chạy, không cần cài đặt.

## Các mục

- **🎹 Đàn piano**: phím màu có tên Đô Rê Mi, chế độ hướng dẫn từng nốt (ngón tay 👇 chỉ phím cần bấm), 6 bài tập, ghi và nghe lại bài bé tự sáng tác.
- **👶 Bé 2 tuổi**: nút thật to, không có sai — con vật kêu, chọc bong bóng, ú òa, tìm màu và hình, đàn to 5 phím, chỉ bộ phận cơ thể.
- **🔢 Đếm & tính**: đếm, cộng, trừ có hình minh hoạ, 3 mức tuổi.
- **🔤 Chữ cái**: 29 chữ cái tiếng Việt, có hình và đọc phát âm, trò “Đố bé”.
- **🧩 Tư duy**: tìm quy luật, tìm thứ không cùng nhóm.
- **🃏 Trí nhớ**: lật thẻ tìm đôi.
- **🎨 Vẽ sáng tạo**: bảng vẽ, hình dán, đề vẽ ngẫu nhiên.
- **💡 Gợi ý cho ba mẹ**: câu hỏi sáng tạo mỗi ngày và các prompt để mở rộng app.

## Cách dùng

Mở `index.html` bằng Chrome, Edge hoặc Safari (để cả thư mục `audio` bên cạnh).

## Giọng đọc

Mọi câu app đọc là file mp3 giọng nữ tiếng Việt thu sẵn trong `audio/` (giọng “Thùy Dung” của VieNeu-TTS, chạy offline), nên giọng giống nhau trên mọi máy, kể cả iPad/iPhone.

Thêm câu mới: thêm vào hàm `allPhrases()` trong `src/index.html`, rồi chạy trong thư mục `phan mem`:

```
.venv\Scripts\python.exe vuon-be-vui\tao_giong.py
```

Đổi giọng: thêm `--giong "Mỹ Duyên"` (hoặc Thục Đoan, Kim Thanh).

## Sửa app

Đừng sửa thẳng `index.html`: file đó được dựng tự động từ `src/index.html`. Khi dựng, mọi đoạn code được chuyển sang dạng cũ (ES5), và CSS có thêm phần dự phòng, để Safari trên iPad đời cũ (iOS 9 trở lên) vẫn chạy được.

Sửa `src/index.html`, rồi chạy trong thư mục `vuon-be-vui` (lần đầu chạy `npm install` trước):

```
node build.js
```
