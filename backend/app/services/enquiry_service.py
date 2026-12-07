import logging

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.email_service import send_enquiry_notification
from app.models import Enquiry
from app.schemas import EnquiryCreate

logger = logging.getLogger(__name__)


class EnquiryStorageError(Exception):
    """Raised when an enquiry cannot be durably saved."""


def create_enquiry(db: Session, payload: EnquiryCreate) -> int:
    enquiry = Enquiry(
        name=payload.name,
        company=payload.company,
        email=str(payload.email),
        phone=payload.phone,
        requirements=payload.requirements,
        location=payload.location,
        details=payload.details,
        notification_status="pending",
    )
    try:
        db.add(enquiry)
        db.commit()
        db.refresh(enquiry)
    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception("Enquiry could not be saved")
        raise EnquiryStorageError from exc

    enquiry_id = enquiry.id
    try:
        sent = send_enquiry_notification(enquiry)
    except Exception:
        logger.exception("Email notification failed for enquiry id=%s", enquiry_id)
        sent = False
    notification_status = "sent" if sent else "failed"
    enquiry.notification_status = notification_status
    try:
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        logger.exception("Notification status could not be updated for enquiry id=%s", enquiry_id)

    logger.info("Enquiry saved id=%s notification_status=%s", enquiry_id, notification_status)
    return enquiry_id
