from sqlalchemy import Column, Integer, String, Date, Float, ForeignKey
from database import Base
from sqlalchemy.orm import relationship

class Attendance(Base):
    __tablename__ = "attendances"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    date = Column(Date)
    status = Column(String)

    user = relationship("User", back_populates="attendances")

class LeaveRequest(Base):
    __tablename__ = "leave_requests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    reason = Column(String)
    status = Column(String, default="Pending")
    date = Column(Date)

    user = relationship("User", back_populates="leave_requests")

class Salary(Base):
    __tablename__ = "salaries"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    month = Column(String)
    amount = Column(Float)

    user = relationship("User", back_populates="salaries")
