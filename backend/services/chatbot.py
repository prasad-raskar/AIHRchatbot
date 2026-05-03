import re
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from models.user import User
from models.hr import LeaveRequest, Salary, Attendance
import os

# In-memory dictionary to maintain context across messages
# In production, this should be stored in a database or Redis cache mapped by user_id
CHAT_CONTEXT: Dict[int, List[Dict[str, str]]] = {}

class HRChatbotBase:
    """
    Base class for HR Chatbots to ensure a common interface.
    """
    def __init__(self, db: Session, current_user: User):
        self.db = db
        self.user = current_user
        
        # Initialize context for user
        if self.user.id not in CHAT_CONTEXT:
            CHAT_CONTEXT[self.user.id] = []
            
        self.history = CHAT_CONTEXT[self.user.id]

    def add_to_history(self, role: str, content: str):
        self.history.append({"role": role, "content": content})
        # Keep history bounded
        if len(self.history) > 10:
            self.history.pop(0)

    def process_message(self, message: str) -> str:
        self.add_to_history("user", message)
        reply = self._generate_reply(message)
        self.add_to_history("assistant", reply)
        return reply

    def _generate_reply(self, message: str) -> str:
        raise NotImplementedError("Subclasses must implement _generate_reply")

    # Reusable Database Query Methods
    def get_leave_balance(self) -> str:
        total_quota = 20
        approved_leaves = self.db.query(LeaveRequest).filter(
            LeaveRequest.user_id == self.user.id,
            LeaveRequest.status == "Approved"
        ).count()
        
        pending_leaves = self.db.query(LeaveRequest).filter(
            LeaveRequest.user_id == self.user.id,
            LeaveRequest.status == "Pending"
        ).count()
        
        balance = total_quota - approved_leaves
        return f"You currently have {balance} days of leave balance remaining out of your {total_quota}-day quota. You also have {pending_leaves} pending leave requests."

    def get_salary_slip(self) -> str:
        latest_salary = self.db.query(Salary).filter(
            Salary.user_id == self.user.id
        ).order_by(Salary.month.desc()).first()
        
        if not latest_salary:
            return "I couldn't find any salary records for you in the system."
            
        base_reply = f"Your latest salary slip for {latest_salary.month} shows an amount of ₹{latest_salary.amount:,.2f}."
        
        # Generate PDF link if available
        try:
            from routers.salary import generate_salary_slip_link
            res = generate_salary_slip_link(user_id=self.user.id, db=self.db, current_user=self.user)
            base_reply += f" I have generated your PDF. You can download it here: http://localhost:8888{res['download_link']}"
        except Exception:
            pass
            
        return base_reply

    def get_attendance_status(self) -> str:
        latest_attendance = self.db.query(Attendance).filter(
            Attendance.user_id == self.user.id
        ).order_by(Attendance.date.desc()).first()
        
        if not latest_attendance:
            return "You don't have any recent attendance records."
            
        base_reply = f"Your last recorded attendance was on {latest_attendance.date.strftime('%B %d, %Y')} with status: {latest_attendance.status}."
        
        # Generate PDF link if available
        try:
            from routers.attendance import generate_attendance_report
            res = generate_attendance_report(user_id=self.user.id, db=self.db, current_user=self.user)
            base_reply += f" Download full attendance PDF report here: http://localhost:8888{res['download_link']}"
        except Exception:
            pass
            
        return base_reply


class RuleBasedHRChatbot(HRChatbotBase):
    """
    Regex-based HR Chatbot acting as a fallback or primary bot.
    """
    def _generate_reply(self, message: str) -> str:
        msg = message.lower()
        
        # Check context for multi-turn conversations
        if len(self.history) >= 2:
            last_bot_msg = self.history[-2]["content"].lower()
            if "download it here" in last_bot_msg and "thank" in msg:
                return "You're welcome! Let me know if you need anything else."

        # Intent Matching
        if re.search(r'\bleave balance\b|\bleaves\b', msg):
            return self.get_leave_balance()
            
        elif re.search(r'\bsalary\b|\bpay slip\b|\bpay\b', msg):
            return self.get_salary_slip()
            
        elif re.search(r'\battendance\b|\bpresent\b', msg):
            return self.get_attendance_status()
            
        else:
            return (
                "I am your AI HR Assistant. I can currently help you with: \n"
                "- Checking your leave balance \n"
                "- Viewing your latest salary slip \n"
                "- Checking your recent attendance status"
            )


class LLMHRChatbot(HRChatbotBase):
    """
    Scalable LLM-based HR Chatbot (e.g. OpenAI / Langchain).
    """
    def __init__(self, db: Session, current_user: User):
        super().__init__(db, current_user)
        self.api_key = os.getenv("OPENAI_API_KEY")

    def _generate_reply(self, message: str) -> str:
        if not self.api_key:
            # Fallback to rule-based if no API key is provided
            fallback_bot = RuleBasedHRChatbot(db=self.db, current_user=self.user)
            return fallback_bot._generate_reply(message)

        # Here you would integrate the OpenAI API or any local NLP model
        # 1. Provide self.history as the messages array
        # 2. Add System Prompt with available tools/functions:
        #    - get_leave_balance()
        #    - get_salary_slip()
        #    - get_attendance_status()
        # 3. Parse LLM intent and trigger the correct DB method
        
        return "LLM integration is ready. Provide API key to activate!"

# Factory function to get the appropriate chatbot
def get_hr_chatbot(db: Session, current_user: User, use_ai: bool = False) -> HRChatbotBase:
    if use_ai and os.getenv("OPENAI_API_KEY"):
        return LLMHRChatbot(db=db, current_user=current_user)
    return RuleBasedHRChatbot(db=db, current_user=current_user)
