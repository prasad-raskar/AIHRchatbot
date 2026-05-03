from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Date, Float
from sqlalchemy.orm import relationship
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(String, default="employee")  # 'hr' or 'employee'

    attendances = relationship("Attendance", back_populates="user")
    leaves = relationship("Leave", back_populates="user")
    salaries = relationship("Salary", back_populates="user")

class Attendance(Base):
    __tablename__ = "attendances"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    date = Column(Date)
    status = Column(String)  # 'Present', 'Absent', 'Half-day'

    user = relationship("User", back_populates="attendances")

class Leave(Base):
    __tablename__ = "leaves"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    start_date = Column(Date)
    end_date = Column(Date)
    reason = Column(String)
    status = Column(String, default="Pending")  # 'Pending', 'Approved', 'Rejected'

    user = relationship("User", back_populates="leaves")

class Salary(Base):
    __tablename__ = "salaries"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    month = Column(String)  # 'YYYY-MM'
    amount = Column(Float)
    status = Column(String, default="Pending")  # 'Paid', 'Pending'

    user = relationship("User", back_populates="salaries")
