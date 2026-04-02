import os
import shutil
from datetime import datetime
from typing import List
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app import models, schemas, crud
from app.services.embedding_service import EmbeddingService
from app.services.recognition_service import RecognitionService

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Ear Biometric Attendance System")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
embedding_service = EmbeddingService()
recognition_service = RecognitionService()

UPLOAD_ROOT = "app/uploads/students"
ATTENDANCE_UPLOAD_ROOT = "app/uploads/attendance"
VALID_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


@app.get("/")
def root():
    return {"message": "Ear biometric attendance API is running"}


@app.post("/students", response_model=schemas.StudentResponse)
def create_student(student: schemas.StudentCreate, db: Session = Depends(get_db)):
    return crud.create_student(db, student)


@app.get("/students", response_model=list[schemas.StudentResponse])
def list_students(db: Session = Depends(get_db)):
    return crud.get_students(db)


@app.post("/students/{student_id}/enroll-images")
def enroll_student_images(
    student_id: int,
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    student = crud.get_student_by_id(db, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    if len(files) < 3:
        raise HTTPException(
            status_code=400,
            detail="At least 3 ear images are required for enrollment"
        )

    student_dir = os.path.join(UPLOAD_ROOT, str(student_id), "images")
    embedding_dir = os.path.join(UPLOAD_ROOT, str(student_id), "embeddings")
    os.makedirs(student_dir, exist_ok=True)
    os.makedirs(embedding_dir, exist_ok=True)

    saved = []

    for idx, file in enumerate(files, start=1):
        ext = os.path.splitext(file.filename)[1].lower() or ".jpg"

        if ext not in VALID_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type: {file.filename}"
            )

        image_path = os.path.join(student_dir, f"ear_{idx}{ext}")

        with open(image_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        embedding = embedding_service.extract_embedding(image_path)
        embedding_path = os.path.join(embedding_dir, f"ear_{idx}.npy")
        embedding_service.save_embedding(embedding, embedding_path)

        crud.add_student_ear_image(db, student_id, image_path, embedding_path)

        saved.append({
            "image_path": image_path,
            "embedding_path": embedding_path
        })

    return {
        "message": "Enrollment completed",
        "student_id": student_id,
        "saved_files": saved
    }


@app.post("/attendance/recognize")
def recognize_attendance(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    os.makedirs(ATTENDANCE_UPLOAD_ROOT, exist_ok=True)

    ext = os.path.splitext(file.filename)[1].lower() or ".jpg"
    if ext not in VALID_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Invalid file type")

    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    image_path = os.path.join(ATTENDANCE_UPLOAD_ROOT, f"attendance_{timestamp_str}{ext}")

    with open(image_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    query_embedding = embedding_service.extract_embedding(image_path)

    enrolled = crud.get_all_student_ear_images(db)

    enrolled_records = []
    for item in enrolled:
        enrolled_records.append({
            "student_id": item.student.id,
            "student_name": item.student.full_name,
            "embedding_path": item.embedding_path
        })

    result = recognition_service.recognize(query_embedding, enrolled_records)

    now = datetime.now()

    if result["student_id"] is not None and result["status"] == "marked":
        existing = crud.get_attendance_by_student_and_date(
            db,
            result["student_id"],
            now.date()
        )

        if existing:
            return {
                "message": "Attendance already marked for today",
                "attendance_id": existing.id,
                "matched_student_id": result["student_id"],
                "matched_name": result["student_name"],
                "confidence": result["confidence"],
                "status": "already_marked",
                "top_candidates": result["top_candidates"]
            }

    attendance = crud.create_attendance(
        db,
        student_id=result["student_id"],
        attendance_date=now.date(),
        attendance_time=now.time().replace(microsecond=0),
        confidence=result["confidence"],
        status=result["status"],
        matched_name=result["student_name"],
        image_path=image_path
    )

    return {
        "message": "Recognition complete",
        "attendance_id": attendance.id,
        "matched_student_id": result["student_id"],
        "matched_name": result["student_name"],
        "confidence": result["confidence"],
        "status": result["status"],
        "top_candidates": result["top_candidates"]
    }


@app.get("/attendance", response_model=list[schemas.AttendanceResponse])
def list_attendance(db: Session = Depends(get_db)):
    return db.query(models.Attendance).order_by(models.Attendance.id.desc()).all()


@app.get("/attendance/today", response_model=list[schemas.AttendanceResponse])
def list_today_attendance(db: Session = Depends(get_db)):
    today = datetime.now().date()
    return crud.get_today_attendance(db, today)