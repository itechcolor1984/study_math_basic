# -*- coding: utf-8 -*-
"""
Ung dung Flask: Luyen De Toan Tieu Hoc (Lop 1 - 5)
Chay: python app.py  (mac dinh port 5600)
"""
import os
import secrets
from datetime import datetime

from flask import Flask, render_template, redirect, url_for, request, flash, jsonify, abort
from flask_login import (
    LoginManager, login_user, logout_user, login_required, current_user
)

from models import db, User, Exam, Question, Choice, Attempt, Answer

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Danh sach cac lop duoc ho tro trong toan bo ung dung (dropdown dang ky,
# dropdown tao de cua admin, tab loc o dashboard...).
# Muon mo rong them lop moi (vd lop 6): chi can them so vao danh sach nay.
GRADE_OPTIONS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]

# Trang thai mot lan lam bai duoc coi la "da hoan thanh" va co the hien thi ket qua/lich su.
# "abandoned" (bi bo do vi hoc sinh bat dau lai de tu dau o noi khac) KHONG nam trong danh sach
# nay vi khong co completed_at/diem so hop le - khong duoc dua vao bat ky thong ke hay lich su nao.
COMPLETED_STATUSES = ("completed", "auto_submitted")

# So giay cho phep nop tre (mang cham, may vua mo lai)
SUBMIT_GRACE_SECONDS = 120


def load_secret_key():
    """Uu tien bien moi truong; neu khong co thi tu sinh 1 lan, luu trong instance/ (khong len git)."""
    if os.environ.get("SECRET_KEY"):
        return os.environ["SECRET_KEY"]
    path = os.path.join(BASE_DIR, "instance", "secret_key")
    try:
        with open(path, "x", encoding="utf-8") as f:
            f.write(secrets.token_hex(32))
    except FileExistsError:
        pass
    with open(path, encoding="utf-8") as f:
        return f.read().strip()


def to_int(value, default, low, high):
    """Doi sang so nguyen; sai kieu thi dung mac dinh, ngoai khoang thi keo ve bien."""
    try:
        return min(max(int(value), low), high)
    except (TypeError, ValueError):
        return default


def create_app():
    # Ban clone moi tu git chua co thu muc instance/ -> SQLite se bao loi neu khong tao
    os.makedirs(os.path.join(BASE_DIR, "instance"), exist_ok=True)
    app = Flask(__name__)
    app.config["SECRET_KEY"] = load_secret_key()
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "instance", "math_app.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = "login"
    login_manager.login_message = "Vui lòng đăng nhập để tiếp tục."
    login_manager.login_message_category = "warning"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    @app.context_processor
    def inject_grade_options():
        return {"grade_options": GRADE_OPTIONS}

    register_routes(app)

    # Tao bang con thieu, du chay bang python app.py, flask run hay gunicorn
    with app.app_context():
        db.create_all()
    return app


def register_routes(app):

    # ------------------------------------------------------------------
    # TRANG CHU / DASHBOARD
    # ------------------------------------------------------------------
    @app.route("/")
    def index():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        return redirect(url_for("login"))

    @app.route("/dashboard")
    @login_required
    def dashboard():
        grade_filter = request.args.get("grade", default=None, type=int)
        query = Exam.query.filter_by(is_active=True)
        if grade_filter:
            query = query.filter_by(grade=grade_filter)
        exams = query.order_by(Exam.grade.asc(), Exam.id.asc()).all()

        # lay diem cao nhat & so lan da lam cho moi de cua hoc sinh hien tai
        best_scores = {}
        attempt_counts = {}
        if not current_user.is_admin:
            rows = (
                db.session.query(Attempt.exam_id, db.func.max(Attempt.correct_count), db.func.count(Attempt.id))
                .filter(Attempt.user_id == current_user.id, Attempt.status.in_(COMPLETED_STATUSES))
                .group_by(Attempt.exam_id)
                .all()
            )
            for exam_id, best_correct, cnt in rows:
                best_scores[exam_id] = best_correct
                attempt_counts[exam_id] = cnt

        exams_by_grade = {}
        for e in exams:
            exams_by_grade.setdefault(e.grade, []).append(e)

        return render_template(
            "dashboard.html",
            exams_by_grade=exams_by_grade,
            grade_filter=grade_filter,
            best_scores=best_scores,
            attempt_counts=attempt_counts,
        )

    # ------------------------------------------------------------------
    # DANG KY / DANG NHAP / DANG XUAT
    # ------------------------------------------------------------------
    @app.route("/register", methods=["GET", "POST"])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))

        if request.method == "POST":
            username = request.form.get("username", "").strip().lower()
            password = request.form.get("password", "")
            confirm = request.form.get("confirm_password", "")
            full_name = request.form.get("full_name", "").strip()
            grade = request.form.get("grade", "1")

            error = None
            if not username or not password or not full_name:
                error = "Vui lòng điền đầy đủ thông tin."
            elif len(password) < 4:
                error = "Mật khẩu cần có ít nhất 4 ký tự."
            elif password != confirm:
                error = "Mật khẩu nhập lại không khớp."
            elif User.query.filter_by(username=username).first():
                error = "Tên đăng nhập đã được sử dụng, vui lòng chọn tên khác."

            if error:
                flash(error, "danger")
                return render_template("register.html", form=request.form)

            user = User(username=username, full_name=full_name, grade=to_int(grade, 1, 1, 12))
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            flash("Tạo tài khoản thành công! Hãy đăng nhập để bắt đầu luyện đề.", "success")
            return redirect(url_for("login"))

        return render_template("register.html", form={})

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))

        if request.method == "POST":
            username = request.form.get("username", "").strip().lower()
            password = request.form.get("password", "")
            user = User.query.filter_by(username=username).first()
            if user and user.check_password(password):
                login_user(user)
                flash(f"Chào mừng {user.full_name} trở lại!", "success")
                next_url = request.args.get("next")
                # chi cho phep chuyen huong noi bo (chong open redirect)
                if not next_url or not next_url.startswith("/") or next_url.startswith("//") or "\\" in next_url:
                    next_url = url_for("dashboard")
                return redirect(next_url)
            flash("Tên đăng nhập hoặc mật khẩu không đúng.", "danger")

        return render_template("login.html")

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        flash("Bạn đã đăng xuất.", "info")
        return redirect(url_for("login"))

    # ------------------------------------------------------------------
    # THONG TIN DE THI & BAT DAU LAM BAI
    # ------------------------------------------------------------------
    @app.route("/exam/<int:exam_id>")
    @login_required
    def exam_info(exam_id):
        exam = Exam.query.get_or_404(exam_id)
        history = (
            Attempt.query.filter_by(user_id=current_user.id, exam_id=exam.id)
            .filter(Attempt.status.in_(COMPLETED_STATUSES))
            .order_by(Attempt.completed_at.desc())
            .all()
        )
        return render_template("exam_info.html", exam=exam, history=history)

    @app.route("/exam/<int:exam_id>/start", methods=["POST"])
    @login_required
    def exam_start(exam_id):
        exam = Exam.query.get_or_404(exam_id)
        if exam.question_count == 0:
            flash("Đề thi này chưa có câu hỏi.", "warning")
            return redirect(url_for("dashboard"))

        # huy cac lan lam bai dang "in_progress" cu (cho phep bat dau lai tu dau)
        old_attempts = Attempt.query.filter_by(
            user_id=current_user.id, exam_id=exam.id, status="in_progress"
        ).all()
        for a in old_attempts:
            a.status = "abandoned"

        attempt = Attempt(
            user_id=current_user.id,
            exam_id=exam.id,
            total_questions=exam.question_count,
            started_at=datetime.utcnow(),
            status="in_progress",
        )
        db.session.add(attempt)
        db.session.commit()
        return redirect(url_for("exam_take", attempt_id=attempt.id))

    @app.route("/attempt/<int:attempt_id>/take")
    @login_required
    def exam_take(attempt_id):
        attempt = Attempt.query.get_or_404(attempt_id)
        if attempt.user_id != current_user.id:
            abort(403)
        if attempt.status != "in_progress":
            return redirect(url_for("exam_result", attempt_id=attempt.id))

        exam = attempt.exam
        questions = exam.questions.all()

        elapsed = (datetime.utcnow() - attempt.started_at).total_seconds()
        remaining = max(0, exam.duration_minutes * 60 - int(elapsed))
        if remaining <= 0:
            return redirect(url_for("exam_submit_get", attempt_id=attempt.id))

        return render_template(
            "exam_take.html", attempt=attempt, exam=exam, questions=questions, remaining=remaining
        )

    # ------------------------------------------------------------------
    # NOP BAI & KET QUA
    # ------------------------------------------------------------------
    def _grade_attempt(attempt, form_data, status):
        exam = attempt.exam
        questions = exam.questions.all()
        correct_count = 0
        for q in questions:
            choice_id = form_data.get(f"q_{q.id}")
            chosen = None
            is_correct = False
            if choice_id and choice_id.isdecimal():
                chosen = db.session.get(Choice, int(choice_id))
                if chosen and chosen.question_id == q.id and chosen.is_correct:
                    is_correct = True
            if is_correct:
                correct_count += 1
            db.session.add(
                Answer(
                    attempt_id=attempt.id,
                    question_id=q.id,
                    choice_id=chosen.id if chosen else None,
                    is_correct=is_correct,
                )
            )

        attempt.correct_count = correct_count
        attempt.score = correct_count
        attempt.total_questions = len(questions)
        attempt.completed_at = datetime.utcnow()
        attempt.duration_seconds = min(
            int((attempt.completed_at - attempt.started_at).total_seconds()), exam.duration_minutes * 60
        )
        attempt.status = status
        db.session.commit()

    @app.route("/attempt/<int:attempt_id>/submit", methods=["POST"])
    @login_required
    def exam_submit(attempt_id):
        attempt = Attempt.query.get_or_404(attempt_id)
        if attempt.user_id != current_user.id:
            abort(403)
        if attempt.status != "in_progress":
            return redirect(url_for("exam_result", attempt_id=attempt.id))

        elapsed = (datetime.utcnow() - attempt.started_at).total_seconds()
        if elapsed > attempt.exam.duration_minutes * 60 + SUBMIT_GRACE_SECONDS:
            flash("Bài nộp quá giờ nên các đáp án không được tính.", "warning")
            _grade_attempt(attempt, {}, "auto_submitted")
        else:
            is_auto = request.form.get("auto_submit") == "1"
            _grade_attempt(attempt, request.form, "auto_submitted" if is_auto else "completed")
        return redirect(url_for("exam_result", attempt_id=attempt.id))

    @app.route("/attempt/<int:attempt_id>/timeout")
    @login_required
    def exam_submit_get(attempt_id):
        """Het gio nhung trinh duyet chua kip gui form (vd: mo lai trang)."""
        attempt = Attempt.query.get_or_404(attempt_id)
        if attempt.user_id != current_user.id:
            abort(403)
        if attempt.status == "in_progress":
            _grade_attempt(attempt, {}, "auto_submitted")
        return redirect(url_for("exam_result", attempt_id=attempt.id))

    @app.route("/result/<int:attempt_id>")
    @login_required
    def exam_result(attempt_id):
        attempt = Attempt.query.get_or_404(attempt_id)
        if attempt.user_id != current_user.id and not current_user.is_admin:
            abort(403)
        if attempt.status == "in_progress":
            return redirect(url_for("exam_take", attempt_id=attempt.id))
        if attempt.status not in COMPLETED_STATUSES:
            # Lan lam bai nay da bi bo do (vd: hoc sinh bam "Bat dau lai" o noi khac
            # truoc khi nop bai lan nay) nen khong co diem so hop le de hien thi.
            flash("Lần làm bài này đã bị huỷ vì bạn đã bắt đầu một lượt làm bài mới cho đề này.", "info")
            return redirect(url_for("exam_info", exam_id=attempt.exam_id))

        answers = {a.question_id: a for a in attempt.answers}
        questions = attempt.exam.questions.all()
        detail = []
        for q in questions:
            ans = answers.get(q.id)
            correct_choice = next((c for c in q.choices if c.is_correct), None)
            detail.append({
                "question": q,
                "choices": q.choices.all(),
                "chosen_id": ans.choice_id if ans else None,
                "is_correct": ans.is_correct if ans else False,
                "correct_choice": correct_choice,
            })

        return render_template("exam_result.html", attempt=attempt, detail=detail)

    # ------------------------------------------------------------------
    # LICH SU & TIEN BO
    # ------------------------------------------------------------------
    @app.route("/history")
    @login_required
    def history():
        attempts = (
            Attempt.query.filter_by(user_id=current_user.id)
            .filter(Attempt.status.in_(COMPLETED_STATUSES))
            .order_by(Attempt.completed_at.asc())
            .all()
        )
        chart_labels = [a.completed_at.strftime("%d/%m %H:%M") for a in attempts]
        chart_scores = [a.score_on_10 for a in attempts]
        attempts_desc = list(reversed(attempts))

        avg_score = round(sum(chart_scores) / len(chart_scores), 1) if chart_scores else 0
        best_score = max(chart_scores) if chart_scores else 0

        return render_template(
            "history.html",
            attempts=attempts_desc,
            chart_labels=chart_labels,
            chart_scores=chart_scores,
            avg_score=avg_score,
            best_score=best_score,
        )

    # ------------------------------------------------------------------
    # KHU VUC QUAN TRI (ADMIN) - bo sung de / cau hoi
    # ------------------------------------------------------------------
    def admin_required():
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)

    @app.route("/admin")
    @login_required
    def admin_dashboard():
        admin_required()
        exams = Exam.query.order_by(Exam.grade.asc(), Exam.id.asc()).all()
        student_count = User.query.filter_by(is_admin=False).count()
        attempt_count = Attempt.query.filter(Attempt.status.in_(COMPLETED_STATUSES)).count()
        return render_template(
            "admin/admin_dashboard.html", exams=exams,
            student_count=student_count, attempt_count=attempt_count,
        )

    @app.route("/admin/exam/add", methods=["GET", "POST"])
    @login_required
    def admin_add_exam():
        admin_required()
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            grade = to_int(request.form.get("grade"), 1, 1, 12)
            description = request.form.get("description", "").strip()
            duration = to_int(request.form.get("duration_minutes"), 60, 1, 300)
            if not title:
                flash("Vui lòng nhập tên đề thi.", "danger")
                return render_template("admin/add_exam.html")
            exam = Exam(title=title, grade=grade, description=description, duration_minutes=duration)
            db.session.add(exam)
            db.session.commit()
            flash("Đã tạo đề thi mới. Hãy thêm câu hỏi cho đề.", "success")
            return redirect(url_for("admin_exam_questions", exam_id=exam.id))
        return render_template("admin/add_exam.html")

    @app.route("/admin/exam/<int:exam_id>/questions")
    @login_required
    def admin_exam_questions(exam_id):
        admin_required()
        exam = Exam.query.get_or_404(exam_id)
        questions = exam.questions.all()
        return render_template("admin/exam_questions.html", exam=exam, questions=questions)

    @app.route("/admin/exam/<int:exam_id>/question/add", methods=["GET", "POST"])
    @login_required
    def admin_add_question(exam_id):
        admin_required()
        exam = Exam.query.get_or_404(exam_id)
        if request.method == "POST":
            content = request.form.get("content", "").strip()
            topic = request.form.get("topic", "").strip()
            choice_texts = [request.form.get(f"choice_{i}", "").strip() for i in range(4)]
            correct_index = to_int(request.form.get("correct_index"), 0, 0, 3)

            if not content or not all(choice_texts):
                flash("Vui lòng nhập đầy đủ câu hỏi và 4 phương án.", "danger")
                return render_template("admin/add_question.html", exam=exam, form=request.form)

            order_index = exam.question_count
            question = Question(exam_id=exam.id, content=content, topic=topic, order_index=order_index)
            db.session.add(question)
            db.session.flush()
            for i, text in enumerate(choice_texts):
                db.session.add(Choice(
                    question_id=question.id, content=text,
                    is_correct=(i == correct_index), order_index=i,
                ))
            db.session.commit()
            flash("Đã thêm câu hỏi mới vào đề thi.", "success")
            return redirect(url_for("admin_exam_questions", exam_id=exam.id))

        return render_template("admin/add_question.html", exam=exam, form={})

    @app.route("/admin/question/<int:question_id>/delete", methods=["POST"])
    @login_required
    def admin_delete_question(question_id):
        admin_required()
        question = Question.query.get_or_404(question_id)
        exam_id = question.exam_id
        db.session.delete(question)
        db.session.commit()
        flash("Đã xoá câu hỏi.", "info")
        return redirect(url_for("admin_exam_questions", exam_id=exam_id))

    @app.route("/admin/exam/<int:exam_id>/toggle", methods=["POST"])
    @login_required
    def admin_toggle_exam(exam_id):
        admin_required()
        exam = Exam.query.get_or_404(exam_id)
        exam.is_active = not exam.is_active
        db.session.commit()
        return redirect(url_for("admin_dashboard"))

    # ------------------------------------------------------------------
    # QUAN LY HOC SINH (ADMIN)
    # ------------------------------------------------------------------
    @app.route("/admin/students")
    @login_required
    def admin_students():
        admin_required()
        grade_filter = request.args.get("grade", default=None, type=int)
        query = User.query.filter_by(is_admin=False)
        if grade_filter:
            query = query.filter_by(grade=grade_filter)
        students = query.order_by(User.grade.asc(), User.full_name.asc()).all()

        stats = {}
        rows = (
            db.session.query(
                Attempt.user_id,
                db.func.count(Attempt.id),
                db.func.avg(Attempt.correct_count * 10.0 / db.func.nullif(Attempt.total_questions, 0)),
            )
            .filter(Attempt.status.in_(COMPLETED_STATUSES))
            .group_by(Attempt.user_id)
            .all()
        )
        for user_id, cnt, avg_score in rows:
            stats[user_id] = {
                "attempt_count": cnt,
                "avg_score": round(avg_score, 1) if avg_score is not None else 0,
            }

        return render_template(
            "admin/students.html", students=students, stats=stats, grade_filter=grade_filter
        )

    @app.route("/admin/students/add", methods=["GET", "POST"])
    @login_required
    def admin_add_student():
        admin_required()
        if request.method == "POST":
            username = request.form.get("username", "").strip().lower()
            password = request.form.get("password", "")
            full_name = request.form.get("full_name", "").strip()
            grade = to_int(request.form.get("grade"), 1, 1, 12)

            error = None
            if not username or not password or not full_name:
                error = "Vui lòng điền đầy đủ thông tin."
            elif len(password) < 4:
                error = "Mật khẩu cần có ít nhất 4 ký tự."
            elif User.query.filter_by(username=username).first():
                error = "Tên đăng nhập đã được sử dụng, vui lòng chọn tên khác."

            if error:
                flash(error, "danger")
                return render_template("admin/add_student.html", form=request.form)

            student = User(username=username, full_name=full_name, grade=grade)
            student.set_password(password)
            db.session.add(student)
            db.session.commit()
            flash(f"Đã tạo tài khoản học sinh \"{full_name}\" ({username}).", "success")
            return redirect(url_for("admin_students"))

        return render_template("admin/add_student.html", form={})

    @app.route("/admin/students/<int:user_id>/reset_password", methods=["POST"])
    @login_required
    def admin_reset_password(user_id):
        admin_required()
        student = User.query.get_or_404(user_id)
        if student.is_admin:
            abort(403)
        new_password = request.form.get("new_password", "").strip()
        if not new_password or len(new_password) < 4:
            flash("Mật khẩu mới cần có ít nhất 4 ký tự.", "danger")
            return redirect(url_for("admin_students"))
        student.set_password(new_password)
        db.session.commit()
        flash(f"Đã đặt lại mật khẩu cho \"{student.full_name}\".", "success")
        return redirect(url_for("admin_students"))

    @app.route("/admin/students/<int:user_id>/delete", methods=["POST"])
    @login_required
    def admin_delete_student(user_id):
        admin_required()
        student = User.query.get_or_404(user_id)
        if student.is_admin:
            abort(403)
        name = student.full_name
        db.session.delete(student)  # cascade xoa luon attempts/answers cua hoc sinh nay
        db.session.commit()
        flash(f"Đã xoá tài khoản học sinh \"{name}\" và toàn bộ lịch sử làm bài liên quan.", "info")
        return redirect(url_for("admin_students"))

    @app.route("/admin/students/<int:user_id>/history")
    @login_required
    def admin_student_history(user_id):
        admin_required()
        student = User.query.get_or_404(user_id)
        if student.is_admin:
            abort(403)

        attempts = (
            Attempt.query.filter_by(user_id=student.id)
            .filter(Attempt.status.in_(COMPLETED_STATUSES))
            .order_by(Attempt.completed_at.asc())
            .all()
        )
        chart_labels = [a.completed_at.strftime("%d/%m %H:%M") for a in attempts]
        chart_scores = [a.score_on_10 for a in attempts]
        attempts_desc = list(reversed(attempts))

        avg_score = round(sum(chart_scores) / len(chart_scores), 1) if chart_scores else 0
        best_score = max(chart_scores) if chart_scores else 0

        # Tong hop diem theo tung de: de nao, lam may lan, diem cao nhat, lan gan nhat
        by_exam = {}
        for a in attempts_desc:  # da sap moi nhat truoc, nen lan dau gap la lan gan nhat
            entry = by_exam.setdefault(a.exam_id, {
                "exam": a.exam,
                "attempt_count": 0,
                "best_score": 0,
                "latest_score": a.score_on_10,
                "latest_date": a.completed_at,
                "latest_attempt_id": a.id,
            })
            entry["attempt_count"] += 1
            entry["best_score"] = max(entry["best_score"], a.score_on_10)
        exam_summary = sorted(by_exam.values(), key=lambda e: (e["exam"].grade, e["exam"].id))

        return render_template(
            "admin/student_history.html",
            student=student,
            attempts=attempts_desc,
            exam_summary=exam_summary,
            chart_labels=chart_labels,
            chart_scores=chart_scores,
            avg_score=avg_score,
            best_score=best_score,
        )

    # ------------------------------------------------------------------
    @app.errorhandler(403)
    def forbidden(e):
        return render_template("error.html", code=403, message="Bạn không có quyền truy cập trang này."), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("error.html", code=404, message="Không tìm thấy trang yêu cầu."), 404


app = create_app()

if __name__ == "__main__":
    with app.app_context():
        empty = not User.query.first() and not Exam.query.first()
    if empty:
        print("Database trong, dang tao du lieu mau...")
        from seed_data import seed
        seed(demo_account=True)
    app.run(host="0.0.0.0", port=5600, debug=os.environ.get("FLASK_DEBUG") == "1")
