from pydantic import BaseModel
from datetime import date
from typing import Optional

class LeaveRequestCreate(BaseModel):
    reason: str
    date: date

class LeaveRequest(LeaveRequestCreate):
    id: int
    user_id: int
    status: str

    class Config:
        from_attributes = True

class Attendance(BaseModel):
    id: int
    user_id: int
    date: date
    status: str

    class Config:
        from_attributes = True

class Salary(BaseModel):
    id: int
    user_id: int
    month: str
    amount: float

    class Config:
        from_attributes = True
