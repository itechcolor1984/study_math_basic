# Luyện Đề Toán Phổ Thông (Lớp 1 – 12)

Ứng dụng web Flask giúp học sinh luyện đề trắc nghiệm môn Toán từ lớp 1 đến lớp 12 theo chương trình phổ thông.

## Tính năng chính

- Đăng ký / đăng nhập, phân quyền học sinh và quản trị viên.
- Ngân hàng đề hiển thị đầy đủ, lọc theo từng lớp (1–12).
- Làm bài trắc nghiệm 4 đáp án, đồng hồ đếm ngược 60 phút, tự động nộp bài khi hết giờ.
- Hiển thị điểm số ngay lập tức, xem lại chi tiết từng câu với đáp án đúng.
- Lưu lịch sử, biểu đồ theo dõi tiến bộ qua từng lần làm bài.
- Làm lại bất kỳ đề cũ nào không giới hạn số lần.
- Trang quản trị tạo đề mới, thêm/xoá câu hỏi thủ công.
- **3 cách nhập đề bên ngoài**: qua giao diện web, qua file JSON, qua lệnh CLI.

---

## Cài đặt và chạy

Yêu cầu: Python 3.10+ và Git. Database **không** nằm trong repo, bạn tự tạo sau khi clone.

```bash
git clone <URL-repo>
cd <thu-muc-repo>
python -m venv .venv
# Windows:        .venv\Scripts\activate
# Linux / macOS:  source .venv/bin/activate
pip install -r requirements.txt
python seed_data.py     # tạo database + đề mẫu, in mật khẩu admin
python app.py           # mở http://localhost:5600 (database trống sẽ tự tạo dữ liệu, kèm hocsinh / 123456)
```

| Lệnh | Tác dụng |
|---|---|
| `python seed_data.py` | Tạo database nếu đang trống |
| `python seed_data.py --demo` | Kèm tài khoản `hocsinh / 123456` (chỉ để thử) |
| `python seed_data.py --admin-password "..."` | Tự đặt mật khẩu admin (từ 8 ký tự) |
| `python seed_data.py --reset` | Sao lưu rồi tạo lại database (hỏi xác nhận) |

**Cấu hình (biến môi trường, không bắt buộc)**

- `SECRET_KEY`: nếu không đặt, app tự sinh và lưu ở `instance/secret_key`.
- `FLASK_DEBUG=1`: bật debug, chỉ dùng trên máy phát triển.

Database ở `instance/math_app.db`; sao lưu bằng cách copy file này. Đề và học sinh bạn tự thêm sẽ không có trong repo.

---

## Thêm tài khoản học sinh

Có 3 cách:

### Cách 1 — Học sinh tự đăng ký (mặc định)

Vào trang chủ → **Đăng ký**, học sinh tự nhập họ tên, tên đăng nhập, lớp, mật khẩu.

### Cách 2 — Admin tạo tài khoản trực tiếp trên web

Đăng nhập `admin` → **Quản trị** → **Quản lý học sinh** → **+ Thêm học sinh**. Tại trang này admin cũng có thể:
- Lọc danh sách học sinh theo lớp.
- Xem số lần làm bài và điểm trung bình của từng học sinh.
- **Đổi mật khẩu** hộ học sinh (khi quên mật khẩu).
- **Xoá** tài khoản (sẽ xoá luôn lịch sử làm bài của học sinh đó).

### Cách 3 — Thêm hàng loạt từ file JSON (tiện khi có sẵn danh sách lớp)

Tạo file `.json` theo định dạng mẫu (xem `students_json/mau_lop5a.json`):

```json
[
  { "username": "vana2015", "password": "1234", "full_name": "Nguyễn Văn A", "grade": 5 },
  { "username": "thib2015", "password": "1234", "full_name": "Trần Thị B",   "grade": 5 }
]
```

```bash
# Kiểm tra file trước khi nhập:
python add_students.py --dry-run students_json/lop5a.json

# Nhập thật:
python add_students.py students_json/lop5a.json
```

Script tự động **bỏ qua** các `username` đã tồn tại (không ghi đè mật khẩu), nên có thể chạy lại cùng một file nhiều lần (ví dụ khi danh sách lớp có người thêm vào sau) mà không lo lỗi hay mất dữ liệu.

---

## Thêm đề / câu hỏi mới (không mất dữ liệu cũ)

### Cách 1 — Giao diện web (đơn giản nhất, không cần code)

Đăng nhập `admin` → menu **Quản trị**:
- Tạo đề mới (chọn lớp, thời gian, mô tả).
- Nhập từng câu hỏi với 4 phương án, tích vào đáp án đúng.
- Ẩn/hiện đề bất cứ lúc nào.

### Cách 2 — Nhập file JSON (thêm nhiều đề cùng lúc)

Tạo file `.json` theo định dạng mẫu (xem thư mục `exams_json/`):

```json
[
  {
    "title": "Đề ôn tập Toán lớp 10 - Số 4",
    "grade": 10,
    "duration_minutes": 60,
    "description": "Mô tả tuỳ chọn",
    "questions": [
      {
        "content": "Tính sin(90°).",
        "topic": "Lượng giác",
        "choices": [
          { "content": "1",        "is_correct": true  },
          { "content": "0",        "is_correct": false },
          { "content": "√2/2",     "is_correct": false },
          { "content": "√3/2",     "is_correct": false }
        ]
      }
    ]
  }
]
```

Nhập vào database:

```bash
# Kiểm tra file trước khi nhập (khuyên dùng):
python import_json.py --dry-run exams_json/de_lop10.json

# Nhập thật:
python import_json.py exams_json/de_lop10.json

# Nhập nhiều file cùng lúc:
python import_json.py exams_json/de_lop10.json exams_json/de_lop11.json
```

**Quy tắc file JSON:**
- Mỗi câu hỏi cần đúng **4 phương án**, đúng **1** phương án có `"is_correct": true`.
- `"topic"` và `"description"` là tuỳ chọn, có thể bỏ trống.
- Một file có thể chứa nhiều đề (array nhiều object).

### Cách 3 — Sinh tự động nhiều câu (CLI)

Dùng khi muốn thêm hẳn một đề mới được sinh tự động từ ngân hàng câu hỏi tích hợp (hỗ trợ lớp 1–12):

```bash
python manage_exams.py --grade 11 --title "Đề ôn tập Toán lớp 11 - Số 4" --count 35
```

| Tham số | Bắt buộc | Mô tả |
|---|---|---|
| `--grade` | ✓ | Lớp (1–12) |
| `--title` | ✓ | Tên đề thi |
| `--count` | không | Số câu (mặc định 30) |
| `--duration` | không | Phút làm bài (mặc định 60) |

---

## Mở rộng thêm lớp mới (nếu cần vượt quá lớp 12)

Chỉ cần sửa **một dòng** trong `app.py`:

```python
GRADE_OPTIONS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]  # thêm vào đây
```

Sau đó nhập câu hỏi bằng Cách 1 hoặc Cách 2 ở trên.

---

## Cấu trúc thư mục

```
math_app/
├── app.py               # Flask app, toàn bộ route
├── models.py            # Database models
├── question_bank.py     # Bộ sinh câu hỏi tự động, lớp 1–12
├── seed_data.py         # Reset và tạo lại database từ đầu (XOÁ data cũ)
├── manage_exams.py      # Bổ sung đề sinh tự động (KHÔNG xoá data cũ)
├── import_json.py       # Nhập đề từ file JSON (KHÔNG xoá data cũ)
├── add_students.py      # Thêm học sinh hàng loạt từ file JSON (KHÔNG xoá data cũ)
├── requirements.txt
├── exams_json/          # Thư mục chứa file JSON đề mẫu và file của bạn
│   ├── mau_lop8.json
│   └── mau_lop12.json
├── students_json/       # Thư mục chứa file JSON học sinh mẫu
│   └── mau_lop5a.json
├── instance/
│   └── math_app.db      # Database SQLite
├── static/css/ và static/js/
└── templates/           # Jinja2 templates
```

---

## Triển khai thực tế

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5600 app:app
```

Gunicorn chỉ chạy trên Linux/macOS. Chạy `python seed_data.py` trước khi khởi động.
