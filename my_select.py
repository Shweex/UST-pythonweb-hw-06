"""Вибірки до бази навчального процесу (SQLAlchemy session)."""

from __future__ import annotations

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from models import Grade, Group, Student, Subject


def select_1(session: Session):
    """
    5 студентів із найбільшим середнім балом з усіх предметів.
    Повертає список рядків (id, ПІБ, середній бал).
    """
    stmt: Select = (
        select(Student.id, Student.full_name, func.avg(Grade.grade).label("avg_grade"))
        .join(Grade, Grade.student_id == Student.id)
        .group_by(Student.id)
        .order_by(func.avg(Grade.grade).desc())
        .limit(5)
    )
    return list(session.execute(stmt).all())


def select_2(session: Session, subject_id: int):
    """
    Студент із найвищим середнім балом з певного предмета (один запис).
    """
    stmt: Select = (
        select(Student.id, Student.full_name, func.avg(Grade.grade).label("avg_grade"))
        .join(Grade, Grade.student_id == Student.id)
        .where(Grade.subject_id == subject_id)
        .group_by(Student.id)
        .order_by(func.avg(Grade.grade).desc())
        .limit(1)
    )
    return session.execute(stmt).first()


def select_3(session: Session, subject_id: int):
    """
    Середній бал у групах з певного предмета.
    Повертає список (group_id, назва групи, середній бал).
    """
    stmt: Select = (
        select(Group.id, Group.name, func.avg(Grade.grade).label("avg_grade"))
        .join(Student, Student.group_id == Group.id)
        .join(Grade, Grade.student_id == Student.id)
        .where(Grade.subject_id == subject_id)
        .group_by(Group.id)
        .order_by(Group.id)
    )
    return list(session.execute(stmt).all())


def select_4(session: Session):
    """Середній бал на потоці (по всій таблиці оцінок)."""
    stmt = select(func.avg(Grade.grade))
    return session.scalar(stmt)


def select_5(session: Session, teacher_id: int):
    """Які курси читає певний викладач."""
    stmt = select(Subject).where(Subject.teacher_id == teacher_id).order_by(Subject.id)
    return list(session.scalars(stmt).all())


def select_6(session: Session, group_id: int):
    """Список студентів у певній групі."""
    stmt = select(Student).where(Student.group_id == group_id).order_by(Student.id)
    return list(session.scalars(stmt).all())


def select_7(session: Session, group_id: int, subject_id: int):
    """Оцінки студентів у окремій групі з певного предмета."""
    stmt: Select = (
        select(Student.full_name, Grade.grade, Grade.received_at)
        .join(Grade, Grade.student_id == Student.id)
        .where(Student.group_id == group_id, Grade.subject_id == subject_id)
        .order_by(Student.full_name, Grade.received_at)
    )
    return list(session.execute(stmt).all())


def select_8(session: Session, teacher_id: int):
    """
    Середній бал, який ставить певний викладач зі своїх предметів
    (по всіх оцінках з предметів цього викладача).
    """
    stmt = (
        select(func.avg(Grade.grade))
        .select_from(Grade)
        .join(Subject, Grade.subject_id == Subject.id)
        .where(Subject.teacher_id == teacher_id)
    )
    return session.scalar(stmt)


def select_9(session: Session, student_id: int):
    """Список курсів (предметів), з яких у студента є оцінки."""
    stmt = (
        select(Subject)
        .distinct()
        .join(Grade, Grade.subject_id == Subject.id)
        .where(Grade.student_id == student_id)
        .order_by(Subject.name)
    )
    return list(session.scalars(stmt).all())


def select_10(session: Session, student_id: int, teacher_id: int):
    """
    Курси, які певному студенту читає певний викладач
    (перетин предметів викладача та оцінок студента).
    """
    stmt = (
        select(Subject)
        .distinct()
        .join(Grade, Grade.subject_id == Subject.id)
        .where(Grade.student_id == student_id, Subject.teacher_id == teacher_id)
        .order_by(Subject.name)
    )
    return list(session.scalars(stmt).all())


def demo_run() -> None:
    """Приклад виклику всіх функцій (потрібні валідні id у вашій БД)."""
    from database import SessionLocal

    s = SessionLocal()
    try:
        print("select_1:", select_1(s))
        print("select_4:", select_4(s))
    finally:
        s.close()


if __name__ == "__main__":
    demo_run()
