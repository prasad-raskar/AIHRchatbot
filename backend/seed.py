from sqlalchemy.orm import Session
from datetime import date
from database import engine, SessionLocal
from models.user import Base as UserBase, User
from models.hr import Base as HrBase, Attendance, LeaveRequest, Salary
import auth

UserBase.metadata.create_all(bind=engine)
HrBase.metadata.create_all(bind=engine)

db = SessionLocal()

# Check if user exists
user = db.query(User).filter(User.name == "admin").first()
if not user:
    hashed_password = auth.get_password_hash("admin123")
    admin_user = User(name="admin", email="admin@example.com", password=hashed_password, role="hr")
    db.add(admin_user)
    
    employee_user = User(name="employee", email="employee@example.com", password=auth.get_password_hash("employee123"), role="employee")
    db.add(employee_user)
    db.commit()
    
    # Add dummy data for employee
    attendance = Attendance(user_id=employee_user.id, date=date(2026, 5, 2), status="Present")
    leave1 = LeaveRequest(user_id=employee_user.id, reason="Sick Leave", status="Approved", date=date(2026, 4, 15))
    leave2 = LeaveRequest(user_id=employee_user.id, reason="Vacation", status="Pending", date=date(2026, 6, 10))
    salary = Salary(user_id=employee_user.id, month="2026-04", amount=75000.0)
    
    db.add_all([attendance, leave1, leave2, salary])
    db.commit()
    
    print("Database seeded with 'admin' and 'employee' + dummy HR records.")
else:
    print("Database already seeded.")

db.close()
