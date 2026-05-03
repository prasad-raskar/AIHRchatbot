from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

import database
from models.user import Base as UserBase
from models.hr import Base as HrBase
from models.logs import Base as LogsBase, Log
from database import SessionLocal

from routers import auth, leave, salary, attendance, chat, analytics

import os

# Create tables
UserBase.metadata.create_all(bind=database.engine)
HrBase.metadata.create_all(bind=database.engine)
LogsBase.metadata.create_all(bind=database.engine)

# Ensure reports directory exists for PDFs
os.makedirs("reports", exist_ok=True)

app = FastAPI(
    title="AI HR Enterprise Assistant API",
    description="Production-ready API with Audit Logging, JWT Auth, and PDF generation.",
    version="1.0.0"
)

app.mount("/reports", StaticFiles(directory="reports"), name="reports")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def audit_log_and_error_handling_middleware(request: Request, call_next):
    # Error Handling & Auditing Middleware
    try:
        response = await call_next(request)
        
        # Log to DB (Audit)
        db = SessionLocal()
        try:
            # We don't want to log every single OPTIONS request or static file fetch
            if request.method != "OPTIONS" and not request.url.path.startswith("/reports"):
                action_desc = f"{request.method} {request.url.path} - Status: {response.status_code}"
                new_log = Log(action=action_desc)
                db.add(new_log)
                db.commit()
        except Exception as e:
            print("Audit Log Error:", e)
        finally:
            db.close()
            
        return response
    except Exception as exc:
        print(f"Global Exception Caught: {exc}")
        return JSONResponse(
            status_code=500,
            content={"message": "Internal Server Error", "details": str(exc)}
        )

# Include routers
app.include_router(auth.router)
app.include_router(leave.router)
app.include_router(salary.router)
app.include_router(attendance.router)
app.include_router(chat.router)
app.include_router(analytics.router)
