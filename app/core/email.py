import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.core.config import settings
from loguru import logger
import asyncio
from concurrent.futures import ThreadPoolExecutor

executor = ThreadPoolExecutor(max_workers=3)

def _send_email_sync(to_email: str, subject: str, body: str, is_html: bool = False):
    if not settings.smtp_host or not settings.smtp_port:
        logger.warning(f"SMTP is not configured. SIMULATED EMAIL to {to_email}: {subject} | {body}")
        return False

    msg = MIMEMultipart()
    msg['From'] = settings.smtp_from
    msg['To'] = to_email
    msg['Subject'] = subject

    content_type = "html" if is_html else "plain"
    msg.attach(MIMEText(body, content_type))

    try:
        server = smtplib.SMTP(settings.smtp_host, settings.smtp_port)
        server.starttls()
        if settings.smtp_user and settings.smtp_password:
            server.login(settings.smtp_user, settings.smtp_password)
        
        server.send_message(msg)
        server.quit()
        logger.info(f"Successfully sent email to {to_email}")
        return True
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {str(e)}")
        return False

async def send_email(to_email: str, subject: str, body: str, is_html: bool = False):
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(executor, _send_email_sync, to_email, subject, body, is_html)

async def send_verification_email(to_email: str, code: str):
    subject = "Project Echo - Verification Code"
    body = f"""
    <html>
        <body>
            <h2>Welcome to Project Echo!</h2>
            <p>Your verification code is: <strong>{code}</strong></p>
            <p>Please enter this code in the app to activate your account.</p>
        </body>
    </html>
    """
    return await send_email(to_email, subject, body, is_html=True)
