import logging
import smtplib
import ssl
from email.message import EmailMessage

from app.config import settings
from app.models import Enquiry

logger = logging.getLogger(__name__)


def send_enquiry_notification(enquiry: Enquiry) -> bool:
    if (
        settings.smtp_host == "smtp.example.com"
        or settings.email_from == "website@example.com"
        or settings.business_email == "business@example.com"
    ):
        logger.warning("Email notification is not configured for enquiry id=%s", enquiry.id)
        return False

    message = EmailMessage()
    message["Subject"] = f"New Jumbo lifting enquiry #{enquiry.id}"
    message["From"] = settings.email_from
    message["To"] = settings.business_email
    message.set_content(
        "A new quote enquiry was submitted.\n\n"
        f"Name: {enquiry.name}\nCompany: {enquiry.company or 'Not provided'}\n"
        f"Email: {enquiry.email}\nPhone: {enquiry.phone or 'Not provided'}\n"
        f"Requirements: {enquiry.requirements}\nLocation: {enquiry.location or 'Not provided'}\n"
        f"Additional details: {enquiry.details or 'Not provided'}\n"
    )

    try:
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as server:
            if settings.smtp_use_tls:
                server.starttls(context=ssl.create_default_context())
            if settings.smtp_username and settings.smtp_username != "replace-me":
                server.login(settings.smtp_username, settings.smtp_password)
            server.send_message(message)
    except (OSError, smtplib.SMTPException):
        logger.warning("Email notification failed for enquiry id=%s", enquiry.id)
        return False
    return True
