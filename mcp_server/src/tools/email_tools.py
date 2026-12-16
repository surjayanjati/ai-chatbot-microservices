import os
from email.message import EmailMessage
import aiosmtplib
from dotenv import load_dotenv

load_dotenv()


class EmailTools:
    """Async SMTP email sending helper for MCP tools."""

    def __init__(self):
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "465"))
        self.smtp_secure = os.getenv("SMTP_SECURE", "true").lower() == "true"
        self.smtp_user = os.getenv("SMTP_USER")
        self.smtp_pass = os.getenv("SMTP_PASS")
        self.email_from = os.getenv("EMAIL_FROM") or self.smtp_user

    async def send_email(self, to_email: str, subject: str, body: str) -> dict:
        if not self.smtp_user or not self.smtp_pass:
            return {"success": False, "message": "SMTP credentials are not configured"}

        try:
            msg = EmailMessage()
            msg["From"] = self.email_from
            msg["To"] = to_email
            msg["Subject"] = subject
            msg.set_content(body)

            await aiosmtplib.send(
                msg,
                hostname=self.smtp_host,
                port=self.smtp_port,
                use_tls=self.smtp_secure,
                start_tls=not self.smtp_secure,
                username=self.smtp_user,
                password=self.smtp_pass,
            )
            return {"success": True, "message": f"Email sent to {to_email}"}
        except Exception as e:
            return {"success": False, "message": f"Failed to send email: {str(e)}"}
