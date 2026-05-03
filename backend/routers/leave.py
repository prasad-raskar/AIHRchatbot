from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

import database
from models.hr import LeaveRequest as LeaveModel
from models.user import User as UserModel
from schemas.hr import LeaveRequest, LeaveRequestCreate
import auth as auth_utils
from services.email_service import EmailService

router = APIRouter(
    prefix="/leave",
    tags=["Leave Management"]
)

@router.post("/", response_model=LeaveRequest)
def apply_leave(leave: LeaveRequestCreate, db: Session = Depends(database.get_db), current_user: UserModel = Depends(auth_utils.get_current_user)):
    db_leave = LeaveModel(**leave.model_dump(), user_id=current_user.id)
    db.add(db_leave)
    db.commit()
    db.refresh(db_leave)
    return db_leave

@router.get("/", response_model=List[LeaveRequest])
def get_leaves(db: Session = Depends(database.get_db), current_user: UserModel = Depends(auth_utils.get_current_user)):
    if current_user.role == "hr":
        return db.query(LeaveModel).all()
    return db.query(LeaveModel).filter(LeaveModel.user_id == current_user.id).all()

@router.put("/{leave_id}/approve", response_model=LeaveRequest)
def approve_leave(leave_id: int, db: Session = Depends(database.get_db), hr_user: UserModel = Depends(auth_utils.get_hr_user)):
    leave = db.query(LeaveModel).filter(LeaveModel.id == leave_id).first()
    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")
    leave.status = "Approved"
    db.commit()
    db.refresh(leave)
    
    # Send Email Notification
    employee = db.query(UserModel).filter(UserModel.id == leave.user_id).first()
    if employee:
        EmailService.send_leave_approval(employee.email, employee.name, "Approved", leave.reason)
        
    return leave

@router.put("/{leave_id}/reject", response_model=LeaveRequest)
def reject_leave(leave_id: int, db: Session = Depends(database.get_db), hr_user: UserModel = Depends(auth_utils.get_hr_user)):
    leave = db.query(LeaveModel).filter(LeaveModel.id == leave_id).first()
    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")
    leave.status = "Rejected"
    db.commit()
    db.refresh(leave)
    
    # Send Email Notification
    employee = db.query(UserModel).filter(UserModel.id == leave.user_id).first()
    if employee:
        EmailService.send_leave_approval(employee.email, employee.name, "Rejected", leave.reason)
        
    return leave
