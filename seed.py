"""Наповнення БД випадковими даними (Faker + SQLAlchemy session)."""

from __future__ import annotations

import random
from datetime import datetime, timedelta

from faker import Faker
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Grade, Group, Student, Subject, Teacher


faker = Faker("uk_UA")
Faker.seed(42)
random.seed(42)

SUBJECT_TEMPLATES = [
    "Вища математика",
    "Програмування Python",
    "Бази даних",
    "Алгоритми та структури даних",
    "Веб-технології",
    "Операційні системи",
    "Комп'ютерні мережі",
    "Штучний інтелект",
]


def random_grade_value() -> float:
    """Оцінки за 100-бальною шкалою або скорочено 2–5 — використаємо 60–100."""
    return round(random.uniform(60.0, 100.0), 2)


def random_datetime_within_year() -> datetime:
    start = datetime.now() - timedelta(days=365)
    end = datetime.now()
    delta = end - start
    seconds = random.randint(0, int(delta.total_seconds()))
    return start + timedelta(seconds=seconds)


def seed(session: Session) -> None:
    groups = [
        Group(name="ІТ-21"),
        Group(name="ІТ-22"),
        Group(name="ІТ-23"),
    ]
    session.add_all(groups)
    session.flush()

    num_teachers = random.randint(3, 5)
    teachers = [
        Teacher(full_name=faker.name()) for _ in range(num_teachers)
    ]
    session.add_all(teachers)
    session.flush()

    num_subjects = random.randint(5, 8)
    subjects: list[Subject] = []
    for i in range(num_subjects):
        t = teachers[i % len(teachers)]
        subjects.append(
            Subject(name=SUBJECT_TEMPLATES[i % len(SUBJECT_TEMPLATES)], teacher_id=t.id)
        )
    session.add_all(subjects)
    session.flush()

    num_students = random.randint(30, 50)
    students: list[Student] = []
    for _ in range(num_students):
        g = random.choice(groups)
        students.append(
            Student(full_name=faker.name(), group_id=g.id)
        )
    session.add_all(students)
    session.flush()

    subject_ids = [s.id for s in subjects]
    for st in students:
        n_grades = random.randint(10, 20)
        for _ in range(n_grades):
            sid = random.choice(subject_ids)
            session.add(
                Grade(
                    student_id=st.id,
                    subject_id=sid,
                    grade=random_grade_value(),
                    received_at=random_datetime_within_year(),
                )
            )

    session.commit()


def main() -> None:
    session = SessionLocal()
    try:
        seed(session)
        print("Seed виконано успішно.")
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


if __name__ == "__main__":
    main()
