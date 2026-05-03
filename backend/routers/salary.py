from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from typing import List

import database
from models.hr import Salary as SalaryModel
from models.user import User as UserModel
from schemas.hr import Salary
import auth as auth_utils
from services.pdf_generator import generate_salary_slip_pdf
from services.email_service import EmailService

router = APIRouter(
    prefix="/salary",
    tags=["Salary Management"]
)

@router.get("/", response_model=List[Salary])
def get_salaries(db: Session = Depends(database.get_db), current_user: UserModel = Depends(auth_utils.get_current_user)):
    if current_user.role == "hr":
        return db.query(SalaryModel).all()
    return db.query(SalaryModel).filter(SalaryModel.user_id == current_user.id).all()

@router.get("/{month}", response_model=Salary)
def get_salary_by_month(month: str, db: Session = Depends(database.get_db), current_user: UserModel = Depends(auth_utils.get_current_user)):
    salary = db.query(SalaryModel).filter(
        SalaryModel.user_id == current_user.id,
        SalaryModel.month == month
    ).first()
    if not salary:
        raise HTTPException(status_code=404, detail="Salary slip not found for this month")
    return salary

@router.get("/{month}/pdf")
def get_salary_pdf(month: str, db: Session = Depends(database.get_db), current_user: UserModel = Depends(auth_utils.get_current_user)):
    salary = db.query(SalaryModel).filter(
        SalaryModel.user_id == current_user.id,
        SalaryModel.month == month
    ).first()
    
    if not salary:
        raise HTTPException(status_code=404, detail="Salary slip not found")

    file_name = generate_salary_slip_pdf(
        employee_name=current_user.name,
        month=salary.month,
        amount=salary.amount,
        user_id=current_user.id
    )
    
    import os
    file_path = os.path.join("reports", file_name)
    with open(file_path, "rb") as f:
        pdf_bytes = f.read()
    
    headers = {
        'Content-Disposition': f'attachment; filename="{file_name}"'
    }
    return Response(content=pdf_bytes, media_type="application/pdf", headers=headers)

@router.get("/generate-salary-slip/{user_id}")
def generate_salary_slip_link(user_id: int, db: Session = Depends(database.get_db), current_user: UserModel = Depends(auth_utils.get_current_user)):
    if current_user.id != user_id and current_user.role != "hr":
        raise HTTPException(status_code=403, detail="Not authorized to view this user's salary slip")
        
    salary = db.query(SalaryModel).filter(SalaryModel.user_id == user_id).order_by(SalaryModel.month.desc()).first()
    if not salary:
        raise HTTPException(status_code=404, detail="Salary data not found")
        
    employee = db.query(UserModel).filter(UserModel.id == user_id).first()
    
    file_name = generate_salary_slip_pdf(
        employee_name=employee.name,
        month=salary.month,
        amount=salary.amount,
        user_id=user_id
    )
    
    download_link = f"/reports/{file_name}"
    
    # Send Email Notification
    EmailService.send_salary_slip(employee.email, employee.name, salary.month, download_link)
    
    return {
        "message": "Salary slip generated successfully",
        "download_link": download_link
    }
