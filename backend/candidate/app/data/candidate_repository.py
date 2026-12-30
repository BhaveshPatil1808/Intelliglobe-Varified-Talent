
import uuid

from sqlalchemy.orm import joinedload

from app.data.database import SessionLocal
from app.data.models import (
    Candidate,
    CandidateProfile,
    CandidateDocument
)


REQUIRED_DOCUMENTS = [
    "identity_proof",
    "education_proof",
    "employment_proof",
    "address_proof",
    "photograph"
]


class CandidateRepository:

    def get_candidate(self, candidate_id):
        with SessionLocal() as db:
            candidate = db.query(Candidate).filter(
                Candidate.candidate_id == candidate_id
            ).first()

            if not candidate:
                return None

            return {
                "candidate_id": candidate.candidate_id,
                "name": candidate.name
            }

    def get_profile(self, candidate_id):
        with SessionLocal() as db:
            candidate = db.query(Candidate).filter(
                Candidate.candidate_id == candidate_id
            ).first()

            if not candidate:
                return {"error": "Candidate not found"}

            profile = db.query(CandidateProfile).filter(
                CandidateProfile.candidate_id == candidate_id
            ).first()

            if not profile:
                return {"error": "Candidate profile not found"}

            return {
                "preferred_role": profile.preferred_role,
                "location": profile.location,
                "notice_period": profile.notice_period,
            }

    def update_profile(
        self,
        candidate_id,
        preferred_role=None,
        location=None,
        notice_period=None):
        
        with SessionLocal() as db:
            try:
                candidate = db.query(Candidate).filter(
                    Candidate.candidate_id == candidate_id
                ).first()

                if not candidate:
                    return {
                        "success": False,
                        "message": "Candidate not found"
                    }

                profile = db.query(CandidateProfile).filter(
                    CandidateProfile.candidate_id == candidate_id
                ).first()

                if not profile:
                    profile = CandidateProfile(
                        candidate_id=candidate_id
                    )
                    db.add(profile)

                # Update only fields explicitly provided.
                if preferred_role is not None:
                    profile.preferred_role = preferred_role.strip()

                if location is not None:
                    profile.location = location.strip()

                if notice_period is not None:
                    profile.notice_period = notice_period.strip()

                db.commit()
                db.refresh(profile)

                return {
                    "success": True,
                    "message": "Candidate profile updated successfully",
                    "profile": {
                        "preferred_role": profile.preferred_role,
                        "location": profile.location,
                        "notice_period": profile.notice_period
                    }
                }

            except Exception:
                db.rollback()
                raise

    def get_documents(self, candidate_id):
        with SessionLocal() as db:
            documents = db.query(CandidateDocument).filter(
                CandidateDocument.candidate_id == candidate_id
            ).order_by(CandidateDocument.document_type).all()

            return {
                document.document_type: document.status
                for document in documents
            }

    def get_status(self, candidate_id):
        with SessionLocal() as db:
            candidate = (
                db.query(Candidate)
                .options(
                    joinedload(Candidate.profile),
                    joinedload(Candidate.documents),
                    joinedload(Candidate.consents)
                )
                .filter(
                    Candidate.candidate_id == candidate_id
                )
                .first()
            )

            if not candidate:
                return {"error": "Candidate not found"}

            profile = candidate.profile

            profile_data = {
                "preferred_role": profile.preferred_role if profile else None,
                "location": profile.location if profile else None,
                "notice_period": profile.notice_period if profile else None
            }

            documents = {
                document.document_type: document.status
                for document in candidate.documents
            }

            for document_type in REQUIRED_DOCUMENTS:
                documents.setdefault(document_type, "pending")

            documents_received = sum(
                status == "received"
                for status in documents.values()
            )

            # Consent is read-only for the agent.
            # It must only be captured by the platform consent workflow.
            bgv_consent = any(
                consent.consent_type == "bgv"
                and consent.granted
                for consent in candidate.consents
            )

            return {
                "profile": profile_data,
                "documents_received": documents_received,
                "total_documents": len(REQUIRED_DOCUMENTS),
                "pending_documents": [
                    name for name in REQUIRED_DOCUMENTS
                    if documents.get(name) == "pending"
                ],
                "bgv_consent": bgv_consent
            }

    def create_demo_candidate(self):
        candidate_id = "candidate_001"

        with SessionLocal() as db:
            existing = db.query(Candidate).filter(
                Candidate.candidate_id == candidate_id
            ).first()

            if existing:
                return "Demo candidate already exists"

            candidate = Candidate(
                candidate_id=candidate_id,
                name="Demo Candidate",
                profile=CandidateProfile(
                    preferred_role=None,
                    location=None,
                    notice_period=None
                )
            )

            for document_type in REQUIRED_DOCUMENTS:
                candidate.documents.append(
                    CandidateDocument(
                        id=str(uuid.uuid4()),
                        document_type=document_type,
                        status="pending"
                    )
                )

            db.add(candidate)
            db.commit()

            return "Demo candidate created successfully"


candidate_repository = CandidateRepository()
