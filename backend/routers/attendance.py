from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

import database
from models.hr import Attendance as AttendanceModel
from models.user import User as UserModel
from schemas.hr import Attendance
import auth as auth_utils
from services.pdf_generator import generate_attendance_report_pdf

router = APIRouter(
    prefix="/attendance",
    tags=["Attendance Management"]
)

@router.get("/", response_model=List[Attendance])
def get_attendance(db: Session = Depends(database.get_db), current_user: UserModel = Depends(auth_utils.get_current_user)):
    if current_user.role == "hr":
        return db.query(AttendanceModel).all()
    return db.query(AttendanceModel).filter(AttendanceModel.user_id == current_user.id).all()

@router.get("/generate-attendance/{user_id}")
def generate_attendance_report(user_id: int, db: Session = Depends(database.get_db), current_user: UserModel = Depends(auth_utils.get_current_user)):
    if current_user.id != user_id and current_user.role != "hr":
        raise HTTPException(status_code=403, detail="Not authorized to view this user's attendance report")
        
    employee = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    records = db.query(AttendanceModel).filter(AttendanceModel.user_id == user_id).all()
    
    file_name = generate_attendance_report_pdf(
        employee_name=employee.name,
        user_id=user_id,
        records=records
    )
    
    return {
        "message": "Attendance report generated successfully",
        "download_link": f"/reports/{file_name}"
    }
