from datetime import date
from sqlalchemy.orm import Session
from app import models, schemas


def create_student(db: Session, student: schemas.StudentCreate):
    db_student = models.Student(
        student_code=student.student_code,
        full_name=student.full_name,
        department=student.department
    )
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student


def get_students(db: Session):
    return db.query(models.Student).all()


def get_student_by_id(db: Session, student_id: int):
    return db.query(models.Student).filter(models.Student.id == student_id).first()


def add_student_ear_image(db: Session, student_id: int, image_path: str, embedding_path: str):
    obj = models.StudentEarImage(
        student_id=student_id,
        image_path=image_path,
        embedding_path=embedding_path
    )
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def get_all_student_ear_images(db: Session):
    return db.query(models.StudentEarImage).all()


def create_attendance(db: Session, **kwargs):
    attendance = models.Attendance(**kwargs)
    db.add(attendance)
    db.commit()
    db.refresh(attendance)
    return attendance


def get_attendance_by_student_and_date(db: Session, student_id: int, attendance_date: date):
    return (
        db.query(models.Attendance)
        .filter(
            models.Attendance.student_id == student_id,
            models.Attendance.attendance_date == attendance_date,
            models.Attendance.status == "marked"
        )
        .first()
    )


def get_today_attendance(db: Session, attendance_date: date):
    return (
        db.query(models.Attendance)
        .filter(models.Attendance.attendance_date == attendance_date)
        .order_by(models.Attendance.id.desc())
        .all()
    )