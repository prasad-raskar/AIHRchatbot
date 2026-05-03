from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Time, Enum as SAEnum, Float
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from database import Base


class AttendanceStatus(str, enum.Enum):
    PRESENT = "present"
    ABSENT = "absent"
    HALF_DAY = "half_day"
    WORK_FROM_HOME = "work_from_home"
    HOLIDAY = "holiday"
    WEEKEND = "weekend"


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    date = Column(DateTime, nullable=False)
    check_in = Column(DateTime)
    check_out = Column(DateTime)
    status = Column(SAEnum(AttendanceStatus), default=AttendanceStatus.PRESENT)
    working_hours = Column(Float, default=0.0)
    notes = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="attendance_records")
