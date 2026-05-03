from sqlalchemy import Column, Integer, String, DateTime
from database import Base
import datetime

class Log(Base):
    __tablename__ = "logs"

    id = Column(Integer, primary_key=True, index=True)
    action = Column(String)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
