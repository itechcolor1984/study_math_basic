# -*- coding: utf-8 -*-
"""
Script THEM HOC SINH HANG LOAT tu file JSON vao database.
KHONG xoa du lieu cu - cac tai khoan, lich su, diem so hien co van giu nguyen.
Username da ton tai se duoc BO QUA (khong ghi de mat khau), de co the chay lai
file nhieu lan ma khong lo loi neu mot vai hoc sinh da duoc tao truoc do.

--- DINH DANG FILE JSON ---
Mot array cac object hoc sinh:

[
  { "username": "vana2015", "password": "1234", "full_name": "Nguyễn Văn A", "grade": 5 },
  { "username": "thib2015", "password": "1234", "full_name": "Trần Thị B",  "grade": 5 }
]

Qui tac:
- "username": chu thuong, khong dau cach, phai duy nhat trong he thong.
- "password": it nhat 4 ky tu.
- "full_name": ten day du hoc sinh.
- "grade": so nguyen tu 1 den 12.

--- VI DU SU DUNG ---
    # Kiem tra file truoc khi them (khong ghi vao database):
    python add_students.py --dry-run students/lop5a.json

    # Them that su:
    python add_students.py students/lop5a.json

    # Them nhieu file cung luc:
    python add_students.py students/lop5a.json students/lop5b.json
"""
import argparse
import json
import os

from app import create_app
from models import db, User


def validate_student(s, file_path, index):
    errors = []
    prefix = f"[{file_path}] Học sinh thứ {index + 1}"

    username = s.get("username", "").strip().lower()
    if not username:
        errors.append(f"{prefix}: Thiếu 'username'.")
    elif " " in username:
        errors.append(f"{prefix}: 'username' không được chứa khoảng trắng ({username!r}).")

    password = s.get("password", "")
    if not password or len(password) < 4:
        errors.append(f"{prefix}: 'password' cần có ít nhất 4 ký tự.")

    if not s.get("full_name", "").strip():
        errors.append(f"{prefix}: Thiếu 'full_name'.")

    grade = s.get("grade")
    if not isinstance(grade, int) or not (1 <= grade <= 12):
        errors.append(f"{prefix}: 'grade' phải là số nguyên từ 1 đến 12 (hiện tại: {grade!r}).")

    return errors


def import_file(file_path, dry_run, app):
    print(f"\n📂 Đang xử lý: {file_path}")

    if not os.path.exists(file_path):
        print(f"  ❌ Không tìm thấy file: {file_path}")
        return 0, 0, 1

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"  ❌ File JSON không hợp lệ: {e}")
        return 0, 0, 1

    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list):
        print("  ❌ File phải là một JSON array hoặc một JSON object.")
        return 0, 0, 1

    all_errors = []
    for i, s in enumerate(data):
        all_errors.extend(validate_student(s, file_path, i))

    if all_errors:
        print(f"  ❌ Phát hiện {len(all_errors)} lỗi, không nhập file này:")
        for err in all_errors:
            print(f"     • {err}")
        return 0, 0, len(data)

    if dry_run:
        print(f"  ✅ [DRY RUN] File hợp lệ: {len(data)} học sinh (chưa ghi vào database).")
        return len(data), 0, 0

    created, skipped = 0, 0
    with app.app_context():
        for s in data:
            username = s["username"].strip().lower()
            existing = User.query.filter_by(username=username).first()
            if existing:
                print(f"  ⏭️  Bỏ qua \"{s['full_name']}\" — username \"{username}\" đã tồn tại.")
                skipped += 1
                continue
            user = User(username=username, full_name=s["full_name"].strip(), grade=s["grade"])
            user.set_password(s["password"])
            db.session.add(user)
            db.session.commit()
            print(f"  ✅ Đã tạo: \"{user.full_name}\" ({username}) — Lớp {user.grade}")
            created += 1

    return created, skipped, 0


def main():
    parser = argparse.ArgumentParser(
        description="Thêm học sinh hàng loạt từ file JSON (không xoá dữ liệu cũ, bỏ qua username trùng).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("files", nargs="+", metavar="FILE.json")
    parser.add_argument("--dry-run", action="store_true", help="Kiểm tra file mà không ghi vào database.")
    args = parser.parse_args()

    app = create_app() if not args.dry_run else None

    total_created, total_skipped, total_err = 0, 0, 0
    for f in args.files:
        c, s, e = import_file(f, args.dry_run, app)
        total_created += c
        total_skipped += s
        total_err += e

    print(f"\n{'═' * 50}")
    if args.dry_run:
        print(f"[DRY RUN] {total_created} học sinh hợp lệ, {total_err} file lỗi.")
    else:
        print(f"Hoàn thành: {total_created} học sinh đã tạo, {total_skipped} bỏ qua (trùng username), {total_err} file lỗi.")


if __name__ == "__main__":
    main()
