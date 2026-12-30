
import uuid

from sqlalchemy import func

from app.data.database import SessionLocal
from app.data.models import Candidate
from app.data.workflow_models import CandidateSupportTicket


ALLOWED_CATEGORIES = {
    "ONBOARDING",
    "DOCUMENT",
    "BGV",
    "PROFILE",
    "OTHER",
}


def create_support_ticket(
    candidate_id: str,
    category: str,
    subject: str,
    description: str,
):
    # Validate types before using string methods.
    if not isinstance(candidate_id, str) or not candidate_id.strip():
        return {"success": False, "message": "Invalid candidate."}

    if not isinstance(category, str):
        return {"success": False, "message": "Invalid ticket category."}

    if not isinstance(subject, str):
        return {"success": False, "message": "Invalid ticket subject."}

    if not isinstance(description, str):
        return {"success": False, "message": "Invalid ticket description."}

    category = category.strip().upper()
    subject = subject.strip()
    description = description.strip()

    if category not in ALLOWED_CATEGORIES:
        return {"success": False, "message": "Invalid ticket category."}

    if not subject or len(subject) > 200:
        return {"success": False, "message": "Subject must be 1–200 characters."}

    if not description or len(description) > 3000:
        return {"success": False, "message": "Description must be 1–3000 characters."}

    try:
        with SessionLocal() as db:
            candidate = db.query(Candidate).filter_by(
                candidate_id=candidate_id
            ).first()

            if not candidate:
                return {"success": False, "message": "Candidate not found."}

            # Avoid creating another identical open ticket.
            existing = db.query(CandidateSupportTicket).filter(
                CandidateSupportTicket.candidate_id == candidate_id,
                CandidateSupportTicket.category == category,
                func.lower(CandidateSupportTicket.subject) == subject.lower(),
                CandidateSupportTicket.status == "OPEN",
            ).order_by(
                CandidateSupportTicket.created_at.desc()
            ).first()

            if existing:
                return {
                    "success": True,
                    "created": False,
                    "duplicate": True,
                    "ticket_id": existing.id,
                    "status": existing.status,
                    "message": "A matching open support request already exists.",
                }

            ticket = CandidateSupportTicket(
                id=str(uuid.uuid4()),
                candidate_id=candidate_id,
                category=category,
                subject=subject,
                description=description,
                status="OPEN",
            )

            db.add(ticket)
            db.commit()
            db.refresh(ticket)

            return {
                "success": True,
                "created": True,
                "duplicate": False,
                "ticket_id": ticket.id,
                "status": ticket.status,
                "message": "Support request created successfully.",
            }

    except Exception:
        # Do not expose database or internal exception details.
        return {
            "success": False,
            "message": "Unable to create support ticket. Please try again.",
        }
