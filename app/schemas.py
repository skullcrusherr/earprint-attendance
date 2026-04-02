from pydantic import BaseModel
from typing import Optional
from datetime import datetime, date, time


class StudentCreate(BaseModel):
    student_code: str
    full_name: str
    department: Optional[str] = None


class StudentResponse(BaseModel):
    id: int
    student_code: str
    full_name: str
    department: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class AttendanceResponse(BaseModel):
    id: int
    student_id: Optional[int]
    attendance_date: date
    attendance_time: time
    confidence: float
    status: str
    matched_name: Optional[str]
    image_path: str
    created_at: datetime

    class Config:
        from_attributes = True