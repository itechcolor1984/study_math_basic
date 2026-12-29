# -*- coding: utf-8 -*-
"""
Cac model du lieu (database models) cho ung dung
Luyen De Toan Tieu Hoc
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(db.Model, UserMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    grade = db.Column(db.Integer, nullable=False, default=1)  # lop 1-12
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    attempts = db.relationship(
        "Attempt", backref="user", lazy="dynamic", cascade="all, delete-orphan"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Exam(db.Model):
    __tablename__ = "exams"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    grade = db.Column(db.Integer, nullable=False)  # lop 1-5
    description = db.Column(db.String(400), default="")
    duration_minutes = db.Column(db.Integer, default=60, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    questions = db.relationship(
        "Question",
        backref="exam",
        lazy="dynamic",
        cascade="all, delete-orphan",
        order_by="Question.order_index",
    )
    attempts = db.relationship("Attempt", backref="exam", lazy="dynamic")

    @property
    def question_count(self):
        return self.questions.count()


class Question(db.Model):
    __tablename__ = "questions"

    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey("exams.id"), nullable=False)
    content = db.Column(db.Text, nullable=False)
    topic = db.Column(db.String(120), default="")
    order_index = db.Column(db.Integer, default=0)

    choices = db.relationship(
        "Choice",
        backref="question",
        lazy="dynamic",
        cascade="all, delete-orphan",
        order_by="Choice.order_index",
    )


class Choice(db.Model):
    __tablename__ = "choices"

    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey("questions.id"), nullable=False)
    content = db.Column(db.String(300), nullable=False)
    is_correct = db.Column(db.Boolean, default=False, nullable=False)
    order_index = db.Column(db.Integer, default=0)  # 0=A,1=B,2=C,3=D


class Attempt(db.Model):
    __tablename__ = "attempts"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    exam_id = db.Column(db.Integer, db.ForeignKey("exams.id"), nullable=False)
    score = db.Column(db.Integer, default=0)
    total_questions = db.Column(db.Integer, default=0)
    correct_count = db.Column(db.Integer, default=0)
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)
    duration_seconds = db.Column(db.Integer, nullable=True)
    status = db.Column(db.String(20), default="in_progress")  # in_progress / completed / auto_submitted / abandoned

    answers = db.relationship(
        "Answer", backref="attempt", lazy="dynamic", cascade="all, delete-orphan"
    )

    @property
    def percentage(self):
        if not self.total_questions:
            return 0
        return round(self.correct_count * 100.0 / self.total_questions, 1)

    @property
    def score_on_10(self):
        if not self.total_questions:
            return 0
        return round(self.correct_count * 10.0 / self.total_questions, 1)


class Answer(db.Model):
    __tablename__ = "answers"

    id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(db.Integer, db.ForeignKey("attempts.id"), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey("questions.id"), nullable=False)
    choice_id = db.Column(db.Integer, db.ForeignKey("choices.id"), nullable=True)
    is_correct = db.Column(db.Boolean, default=False)
