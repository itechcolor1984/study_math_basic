# -*- coding: utf-8 -*-
"""
Script BO SUNG de thi moi vao ngan hang cau hoi - KHONG xoa du lieu cu
(khac voi seed_data.py la script khoi tao lan dau, se xoa va tao lai tu dau).

Dung khi muon them de thi moi (tu dong sinh cau hoi) cho mot lop DA CO san
"factory" sinh cau hoi trong question_bank.py (hien tai la lop 1-5).

Vi du:
    python manage_exams.py --grade 3 --title "Đề ôn tập Toán lớp 3 - Số 4" --count 30

    python manage_exams.py --grade 5 --title "Đề thi thử Toán lớp 5 - Số 4" --count 35 --duration 60

Neu muon them mot LOP MOI hoan toan (vd lop 6) ma chua co factory sinh cau hoi
tu dong, script nay se bao loi va huong dan dung trang Quan tri (/admin) de
tao de + nhap tung cau hoi thu cong (khong can sua code).
"""
import argparse
from datetime import datetime

from app import create_app
from models import db, Exam, Question, Choice
from question_bank import build_exam_questions, FACTORIES_BY_GRADE


def add_exam(grade, title, count, duration=60, description=None, seed=None):
    if grade not in FACTORIES_BY_GRADE:
        available = ", ".join(str(g) for g in sorted(FACTORIES_BY_GRADE.keys()))
        print(f"Lớp {grade} chưa có bộ sinh câu hỏi tự động trong question_bank.py.")
        print(f"Các lớp đang hỗ trợ sinh tự động: {available}")
        print("=> Hãy dùng script import_json.py để nhập đề từ file JSON,")
        print("   hoặc dùng trang Quản trị (/admin) để tạo đề và nhập từng câu hỏi thủ công.")
        return None

    app = create_app()
    with app.app_context():
        seed_value = seed if seed is not None else int(datetime.utcnow().timestamp())
        questions = build_exam_questions(grade, seed_value, count)

        if len(questions) < count:
            print(f"Lưu ý: chỉ sinh được {len(questions)}/{count} câu (do trùng nội dung). "
                  f"Có thể tăng số dạng câu hỏi trong question_bank.py cho lớp {grade} nếu cần nhiều câu hơn.")

        exam = Exam(
            title=title,
            grade=grade,
            description=description or (
                f"Đề trắc nghiệm trộn kiến thức Toán lớp {grade} theo chương trình Kết nối tri thức, "
                f"gồm {len(questions)} câu hỏi, làm trong {duration} phút."
            ),
            duration_minutes=duration,
            is_active=True,
        )
        db.session.add(exam)
        db.session.flush()  # co exam.id

        for order_i, q in enumerate(questions):
            question = Question(exam_id=exam.id, content=q["content"], topic=q["topic"], order_index=order_i)
            db.session.add(question)
            db.session.flush()
            for c_i, (text, is_correct) in enumerate(q["choices"]):
                db.session.add(Choice(
                    question_id=question.id, content=text, is_correct=is_correct, order_index=c_i,
                ))

        db.session.commit()
        print(f"Đã thêm đề '{title}' (lớp {grade}) với {len(questions)} câu hỏi. (Exam ID = {exam.id})")
        print("Dữ liệu học sinh, lịch sử và điểm số cũ KHÔNG bị ảnh hưởng.")
        return exam.id


def main():
    parser = argparse.ArgumentParser(
        description="Bổ sung đề thi mới vào ngân hàng câu hỏi (không xoá dữ liệu cũ)."
    )
    parser.add_argument("--grade", type=int, required=True, help="Lớp, ví dụ: 1, 2, 3, 4, 5")
    parser.add_argument("--title", type=str, required=True, help="Tên đề thi")
    parser.add_argument("--count", type=int, default=30, help="Số câu hỏi (mặc định 30)")
    parser.add_argument("--duration", type=int, default=60, help="Thời gian làm bài, phút (mặc định 60)")
    parser.add_argument("--description", type=str, default=None, help="Mô tả đề thi (tuỳ chọn)")
    parser.add_argument("--seed", type=int, default=None, help="Seed để tái tạo lại đúng bộ câu hỏi này (tuỳ chọn)")
    args = parser.parse_args()
    add_exam(args.grade, args.title, args.count, args.duration, args.description, args.seed)


if __name__ == "__main__":
    main()
