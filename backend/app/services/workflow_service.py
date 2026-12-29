
import uuid

from app.data.database import SessionLocal
from app.data.models import Candidate
from app.data.workflow_models import CandidateSupportTicket


def create_support_ticket(
    candidate_id: str,
    category: str,
    subject: str,
    description: str
):
    category = category.strip().upper()
    subject = subject.strip()
    description = description.strip()

    allowed_categories = {
        "ONBOARDING", "DOCUMENT", "BGV", "PROFILE", "OTHER"
    }

    if category not in allowed_categories:
        return {"success": False, "message": "Invalid ticket category."}

    if not subject or len(subject) > 200:
        return {"success": False, "message": "Invalid ticket subject."}

    if not description or len(description) > 3000:
        return {"success": False, "message": "Invalid ticket description."}

    with SessionLocal() as db:
        candidate = db.query(Candidate).filter_by(
            candidate_id=candidate_id
        ).first()

        if not candidate:
            return {"success": False, "message": "Candidate not found."}

        ticket = CandidateSupportTicket(
            id=str(uuid.uuid4()),
            candidate_id=candidate_id,
            category=category,
            subject=subject,
            description=description,
            status="OPEN"
        )

        try:
            db.add(ticket)
            db.commit()
            db.refresh(ticket)

            return {
                "success": True,
                "ticket_id": ticket.id,
                "status": ticket.status
            }

        except Exception:
            db.rollback()
            return {
                "success": False,
                "message": "Unable to create support ticket."
            }
