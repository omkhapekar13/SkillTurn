import os
import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
load_dotenv(Path(__file__).parent / ".env")
load_dotenv(Path(__file__).parent.parent / ".env")

logger = logging.getLogger(__name__)


def _get_smtp_config():
    return {
        "host": os.getenv("SMTP_HOST", "smtp.gmail.com"),
        "port": int(os.getenv("SMTP_PORT", "587")),
        "user": os.getenv("SMTP_USER", ""),
        "password": os.getenv("SMTP_PASSWORD", "").replace(" ", ""),
        "from_name": os.getenv("SMTP_FROM_NAME", "SkillTurn"),
    }


def is_smtp_configured() -> bool:
    cfg = _get_smtp_config()
    return bool(cfg["host"] and cfg["user"] and cfg["password"])


def send_otp_email(to_email: str, otp: str, expire_minutes: int = 10, usernames: list[str] | None = None) -> bool:
    """Send a 6-digit password reset OTP email via SMTP (STARTTLS)."""
    cfg = _get_smtp_config()
    if not (cfg["host"] and cfg["user"] and cfg["password"]):
        logger.warning("SMTP is not configured; cannot send OTP email.")
        return False

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"Your SkillTurn Password Reset Code: {otp}"
    msg["From"] = f"{cfg['from_name']} <{cfg['user']}>"
    msg["To"] = to_email

    account_note_text = ""
    account_note_html = ""
    if usernames:
        joined = ", ".join(usernames)
        account_note_text = f"Account username(s): {joined}\n\n"
        account_note_html = (
            f'<p style="margin: 0 0 12px; font-size: 13px; color: #49454F;">'
            f'Account username(s): <strong>{joined}</strong></p>'
        )

    text_body = (
        f"Hi,\n\n"
        f"Your SkillTurn password reset OTP is: {otp}\n\n"
        f"{account_note_text}"
        f"This code expires in {expire_minutes} minutes and can only be used once.\n"
        f"If you did not request a password reset, you can safely ignore this email.\n\n"
        f"— SkillTurn"
    )

    html_body = f"""\
<!DOCTYPE html>
<html>
  <body style="font-family: Arial, sans-serif; background: #f6f4fb; padding: 24px; color: #1c1b1f;">
    <div style="max-width: 480px; margin: 0 auto; background: #ffffff; border-radius: 16px; padding: 32px; border: 1px solid #e7e0ec;">
      <h2 style="margin: 0 0 8px; color: #6750A4;">SkillTurn</h2>
      <p style="margin: 0 0 20px; color: #49454F; font-size: 15px;">
        Use the verification code below to reset your password:
      </p>
      <div style="text-align: center; background: #f3edf7; border-radius: 12px; padding: 18px; margin: 20px 0;">
        <span style="font-size: 32px; font-weight: 700; letter-spacing: 8px; color: #21005D;">{otp}</span>
      </div>
      {account_note_html}
      <p style="margin: 0 0 12px; font-size: 14px; color: #49454F;">
        This code expires in <strong>{expire_minutes} minutes</strong> and can only be used once.
      </p>
      <p style="margin: 0; font-size: 13px; color: #79747E;">
        If you didn't request this password reset, you can safely ignore this email.
      </p>
    </div>
  </body>
</html>
"""

    msg.attach(MIMEText(text_body, "plain"))
    msg.attach(MIMEText(html_body, "html"))

    try:
        with smtplib.SMTP(cfg["host"], cfg["port"], timeout=15) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(cfg["user"], cfg["password"])
            server.sendmail(cfg["user"], [to_email], msg.as_string())
        return True
    except Exception as e:
        logger.error("Failed to send OTP email to %s: %s", to_email, e)
        return False
