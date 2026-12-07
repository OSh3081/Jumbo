from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import EnquiryCreate, EnquiryResponse
from app.services.enquiry_service import EnquiryStorageError, create_enquiry

router = APIRouter(prefix="/api")
limiter = Limiter(key_func=get_remote_address, default_limits=[])


@router.post("/enquiries", response_model=EnquiryResponse, status_code=201)
@limiter.limit("5/minute")
def submit_enquiry(
    payload: EnquiryCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    if payload.website:
        # Honeypot submissions receive the same generic success response without being stored.
        return JSONResponse(
            status_code=201,
            content={"id": 0, "message": "Thanks. Your enquiry has been received."},
        )

    try:
        enquiry_id = create_enquiry(db, payload)
    except EnquiryStorageError:
        return JSONResponse(
            status_code=503,
            content={"detail": "We could not submit your enquiry. Please try again."},
        )
    return EnquiryResponse(id=enquiry_id, message="Thanks. Your enquiry has been received.")
