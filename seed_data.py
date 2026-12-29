# -*- coding: utf-8 -*-
"""
Script khoi tao du lieu mau (seed) cho ung dung Luyen De Toan Tieu Hoc.
Chay: python seed_data.py
Se tao file database instance/math_app.db voi:
 - 1 tai khoan admin (admin / admin123)
 - 1 tai khoan hoc sinh demo (hocsinh / 123456)
 - Nhieu de thi (moi lop 1-5 co 3 de), moi de la trac nghiem 4 dap an
"""
import os
from app import create_app
from models import db, User, Exam, Question, Choice
from question_bank import build_exam_questions

QUESTION_COUNT_BY_GRADE = {
    1: 25, 2: 28, 3: 30, 4: 32, 5: 35,
    6: 30, 7: 30, 8: 32, 9: 32, 10: 35, 11: 35, 12: 35,
}
EXAMS_PER_GRADE = 3

EXAM_TITLES = {
    1:  ["Đề ôn tập Toán lớp 1 - Số {n}",  "Đề luyện tập Toán lớp 1 - Số {n}",  "Đề kiểm tra Toán lớp 1 - Số {n}"],
    2:  ["Đề ôn tập Toán lớp 2 - Số {n}",  "Đề luyện tập Toán lớp 2 - Số {n}",  "Đề kiểm tra Toán lớp 2 - Số {n}"],
    3:  ["Đề ôn tập Toán lớp 3 - Số {n}",  "Đề luyện tập Toán lớp 3 - Số {n}",  "Đề kiểm tra Toán lớp 3 - Số {n}"],
    4:  ["Đề ôn tập Toán lớp 4 - Số {n}",  "Đề luyện tập Toán lớp 4 - Số {n}",  "Đề kiểm tra Toán lớp 4 - Số {n}"],
    5:  ["Đề ôn tập Toán lớp 5 - Số {n}",  "Đề luyện tập Toán lớp 5 - Số {n}",  "Đề kiểm tra Toán lớp 5 - Số {n}"],
    6:  ["Đề ôn tập Toán lớp 6 - Số {n}",  "Đề luyện tập Toán lớp 6 - Số {n}",  "Đề kiểm tra Toán lớp 6 - Số {n}"],
    7:  ["Đề ôn tập Toán lớp 7 - Số {n}",  "Đề luyện tập Toán lớp 7 - Số {n}",  "Đề kiểm tra Toán lớp 7 - Số {n}"],
    8:  ["Đề ôn tập Toán lớp 8 - Số {n}",  "Đề luyện tập Toán lớp 8 - Số {n}",  "Đề kiểm tra Toán lớp 8 - Số {n}"],
    9:  ["Đề ôn tập Toán lớp 9 - Số {n}",  "Đề luyện tập Toán lớp 9 - Số {n}",  "Đề kiểm tra Toán lớp 9 - Số {n}"],
    10: ["Đề ôn tập Toán lớp 10 - Số {n}", "Đề luyện tập Toán lớp 10 - Số {n}", "Đề kiểm tra Toán lớp 10 - Số {n}"],
    11: ["Đề ôn tập Toán lớp 11 - Số {n}", "Đề luyện tập Toán lớp 11 - Số {n}", "Đề kiểm tra Toán lớp 11 - Số {n}"],
    12: ["Đề ôn tập Toán lớp 12 - Số {n}", "Đề luyện tập Toán lớp 12 - Số {n}", "Đề kiểm tra Toán lớp 12 - Số {n}"],
}


def seed():
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()

        admin = User(username="admin", full_name="Quản trị viên", grade=5, is_admin=True)
        admin.set_password("admin123")
        db.session.add(admin)

        demo = User(username="hocsinh", full_name="Học sinh Demo", grade=3, is_admin=False)
        demo.set_password("123456")
        db.session.add(demo)
        db.session.commit()

        total_exams = 0
        total_questions = 0
        for grade in range(1, 13):
            count = QUESTION_COUNT_BY_GRADE[grade]
            for n in range(1, EXAMS_PER_GRADE + 1):
                title = EXAM_TITLES[grade][n - 1].format(n=n)
                exam = Exam(
                    title=title,
                    grade=grade,
                    description=f"Đề trắc nghiệm trộn kiến thức Toán lớp {grade} theo chương trình phổ thông, gồm {count} câu hỏi, làm trong 60 phút.",
                    duration_minutes=60,
                    is_active=True,
                )
                db.session.add(exam)
                db.session.flush()  # co exam.id

                seed_value = grade * 1000 + n
                questions = build_exam_questions(grade, seed_value, count)
                for order_i, q in enumerate(questions):
                    question = Question(
                        exam_id=exam.id,
                        content=q["content"],
                        topic=q["topic"],
                        order_index=order_i,
                    )
                    db.session.add(question)
                    db.session.flush()
                    for c_i, (text, is_correct) in enumerate(q["choices"]):
                        db.session.add(
                            Choice(
                                question_id=question.id,
                                content=text,
                                is_correct=is_correct,
                                order_index=c_i,
                            )
                        )
                    total_questions += 1
                total_exams += 1

        db.session.commit()
        print(f"Da tao {total_exams} de thi va {total_questions} cau hoi.")
        print("Tai khoan admin: admin / admin123")
        print("Tai khoan demo : hocsinh / 123456")


if __name__ == "__main__":
    seed()
