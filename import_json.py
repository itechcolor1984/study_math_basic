# -*- coding: utf-8 -*-
"""
Script NHAP DE THI tu file JSON vao database.
KHONG xoa du lieu cu - hoc sinh, lich su, diem so hien co van giu nguyen.

--- DINH DANG FILE JSON ---
Mot file JSON co the chua mot hoac nhieu de thi, la mot array cac object:

[
  {
    "title": "Đề ôn tập Toán lớp 8 - Số 4",
    "grade": 8,
    "duration_minutes": 60,
    "description": "Mô tả tuỳ chọn",
    "questions": [
      {
        "content": "Giải phương trình: 3x + 6 = 0. Tìm x.",
        "topic": "Phương trình bậc nhất",
        "choices": [
          { "content": "-2", "is_correct": true  },
          { "content": "2",  "is_correct": false },
          { "content": "-3", "is_correct": false },
          { "content": "6",  "is_correct": false }
        ]
      }
    ]
  }
]

Qui tac:
- Moi cau hoi can co DUNG 4 choice.
- DUNG 1 choice co "is_correct": true.
- "topic" la tuy chon (co the bo trong).
- "duration_minutes" va "description" la tuy chon (mac dinh 60 phut).

--- VI DU SU DUNG ---
    # Nhap mot file:
    python import_json.py exams/de_lop8.json

    # Nhap nhieu file:
    python import_json.py exams/de_lop10.json exams/de_lop11.json exams/de_lop12.json

    # Kiem tra file truoc khi nhap (khong ghi vao database):
    python import_json.py --dry-run exams/de_lop8.json
"""
import argparse
import json
import os
import sys

from app import create_app
from models import db, Exam, Question, Choice


def validate_exam(exam_data, file_path, index):
    """Tra ve danh sach loi cua 1 exam object."""
    errors = []
    prefix = f"[{file_path}] Đề thứ {index + 1}"

    if not exam_data.get("title"):
        errors.append(f"{prefix}: Thiếu trường 'title'.")
    grade = exam_data.get("grade")
    if not isinstance(grade, int) or not (1 <= grade <= 12):
        errors.append(f"{prefix}: 'grade' phải là số nguyên từ 1 đến 12 (hiện tại: {grade!r}).")
    questions = exam_data.get("questions", [])
    if not isinstance(questions, list) or len(questions) == 0:
        errors.append(f"{prefix}: 'questions' phải là danh sách không rỗng.")
        return errors  # khong the tiep tuc kiem tra tung cau

    for qi, q in enumerate(questions):
        qprefix = f"{prefix} > Câu {qi + 1}"
        if not q.get("content", "").strip():
            errors.append(f"{qprefix}: Thiếu nội dung câu hỏi ('content').")
        choices = q.get("choices", [])
        if len(choices) != 4:
            errors.append(f"{qprefix}: Cần đúng 4 phương án (hiện có {len(choices)}).")
            continue
        correct_count = sum(1 for c in choices if c.get("is_correct", False))
        if correct_count != 1:
            errors.append(f"{qprefix}: Phải có đúng 1 đáp án đúng ('is_correct': true), hiện có {correct_count}.")
        for ci, c in enumerate(choices):
            if not c.get("content", "").strip():
                errors.append(f"{qprefix} > Phương án {ci + 1}: Thiếu nội dung ('content').")
    return errors


def import_file(file_path, dry_run=False, app=None):
    """Doc va nhap 1 file JSON. Tra ve (ok_count, error_count)."""
    print(f"\n📂 Đang xử lý: {file_path}")

    if not os.path.exists(file_path):
        print(f"  ❌ Không tìm thấy file: {file_path}")
        return 0, 1

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"  ❌ File JSON không hợp lệ: {e}")
        return 0, 1

    # Cho phep ca object don le lan array
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list):
        print(f"  ❌ File phải là một JSON array hoặc một JSON object.")
        return 0, 1

    # --- Kiem tra toan bo truoc khi ghi bat cu gi ---
    all_errors = []
    for i, exam_data in enumerate(data):
        all_errors.extend(validate_exam(exam_data, file_path, i))

    if all_errors:
        print(f"  ❌ Phát hiện {len(all_errors)} lỗi, không nhập file này:")
        for err in all_errors:
            print(f"     • {err}")
        return 0, len(data)

    # --- Ghi vao database ---
    if dry_run:
        print(f"  ✅ [DRY RUN] File hợp lệ: {len(data)} đề, sẽ tạo ra {sum(len(e.get('questions', [])) for e in data)} câu hỏi (chưa ghi vào database).")
        return len(data), 0

    ok = 0
    with app.app_context():
        for exam_data in data:
            exam = Exam(
                title=exam_data["title"].strip(),
                grade=exam_data["grade"],
                description=exam_data.get("description", "").strip(),
                duration_minutes=int(exam_data.get("duration_minutes", 60)),
                is_active=True,
            )
            db.session.add(exam)
            db.session.flush()

            for qi, q_data in enumerate(exam_data["questions"]):
                q = Question(
                    exam_id=exam.id,
                    content=q_data["content"].strip(),
                    topic=q_data.get("topic", "").strip(),
                    order_index=qi,
                )
                db.session.add(q)
                db.session.flush()
                for ci, c_data in enumerate(q_data["choices"]):
                    db.session.add(Choice(
                        question_id=q.id,
                        content=c_data["content"].strip(),
                        is_correct=bool(c_data.get("is_correct", False)),
                        order_index=ci,
                    ))
            db.session.commit()
            print(f"  ✅ Đã nhập: \"{exam.title}\" — Lớp {exam.grade}, {len(exam_data['questions'])} câu (ID={exam.id})")
            ok += 1
    return ok, 0


def main():
    parser = argparse.ArgumentParser(
        description="Nhập đề thi vào database từ file JSON (không xoá dữ liệu cũ).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("files", nargs="+", metavar="FILE.json", help="Một hoặc nhiều file JSON cần nhập.")
    parser.add_argument("--dry-run", action="store_true", help="Kiểm tra file mà không ghi vào database.")
    args = parser.parse_args()

    app = create_app() if not args.dry_run else None

    total_ok, total_err = 0, 0
    for f in args.files:
        ok, err = import_file(f, dry_run=args.dry_run, app=app)
        total_ok += ok
        total_err += err

    print(f"\n{'═' * 50}")
    if args.dry_run:
        print(f"[DRY RUN] Tổng: {total_ok} file hợp lệ, {total_err} file có lỗi.")
    else:
        print(f"Hoàn thành: {total_ok} đề đã nhập thành công, {total_err} đề có lỗi.")
        if total_ok > 0:
            print("Dữ liệu học sinh, lịch sử và điểm số cũ KHÔNG bị ảnh hưởng.")


if __name__ == "__main__":
    main()
