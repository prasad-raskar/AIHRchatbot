import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SMTP_USERNAME = os.getenv("SMTP_USERNAME", "dummy@example.com")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "dummy_password")
FROM_EMAIL = os.getenv("FROM_EMAIL", "hr@aihrsolutions.com")

class EmailService:
    @staticmethod
    def send_email(to_email: str, subject: str, body: str):
        # In a real environment, this connects to SMTP or SendGrid.
        # For development, we log it unless actual credentials are provided in .env
        if SMTP_PASSWORD == "dummy_password":
            logger.info(f"\n--- MOCK EMAIL ---")
            logger.info(f"To: {to_email}")
            logger.info(f"Subject: {subject}")
            logger.info(f"Body snippet: {body[:100]}...")
            logger.info(f"------------------\n")
            return True

        msg = MIMEMultipart()
        msg['From'] = FROM_EMAIL
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'html'))

        try:
            server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
            server.starttls()
            server.login(SMTP_USERNAME, SMTP_PASSWORD)
            server.send_message(msg)
            server.quit()
            logger.info(f"Email sent successfully to {to_email}")
            return True
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {str(e)}")
            return False

    @classmethod
    def send_leave_approval(cls, to_email: str, employee_name: str, status: str, reason: str):
        subject = f"Leave Request {status}"
        body = f"""
        <html>
            <body>
                <h2>Hi {employee_name},</h2>
                <p>Your recent leave request for '<strong>{reason}</strong>' has been <strong>{status}</strong> by HR.</p>
                <p>If you have any questions, please check your dashboard or use the HR chatbot.</p>
                <br>
                <p>Best Regards,</p>
                <p>AI HR Solutions Team</p>
            </body>
        </html>
        """
        return cls.send_email(to_email, subject, body)

    @classmethod
    def send_salary_slip(cls, to_email: str, employee_name: str, month: str, link: str):
        subject = f"Salary Slip Available: {month}"
        body = f"""
        <html>
            <body>
                <h2>Hi {employee_name},</h2>
                <p>Your salary slip for the month of <strong>{month}</strong> is now available.</p>
                <p>You can view and download it from your dashboard or access it via the chatbot.</p>
                <p><a href="http://localhost:5174{link}">Click here to view your slip</a> (Ensure you are logged in)</p>
                <br>
                <p>Best Regards,</p>
                <p>AI HR Solutions Team</p>
            </body>
        </html>
        """
        return cls.send_email(to_email, subject, body)

    @classmethod
    def send_system_notification(cls, to_email: str, title: str, message: str):
        subject = f"System Notification: {title}"
        body = f"""
        <html>
            <body>
                <p><strong>{title}</strong></p>
                <p>{message}</p>
                <br>
                <p>Best Regards,</p>
                <p>AI HR Solutions Team</p>
            </body>
        </html>
        """
        return cls.send_email(to_email, subject, body)
