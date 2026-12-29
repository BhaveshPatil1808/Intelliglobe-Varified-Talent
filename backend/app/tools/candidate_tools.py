from typing import Optional

from langchain_core.tools import tool

from app.data.candidate_repository import candidate_repository
from langchain_core.tools import tool
from app.services.workflow_service import create_support_ticket

def validate_profile_value(value, field_name, max_length):
    if value is None:
        return None

    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be text.")

    value = value.strip()

    if not value:
        raise ValueError(f"{field_name} cannot be empty.")

    if len(value) > max_length:
        raise ValueError(
            f"{field_name} exceeds the maximum allowed length."
        )

    return value


def get_candidate_tools(candidate_id: str):

    # Candidate ID comes only from the authenticated API.
    if not isinstance(candidate_id, str) or not candidate_id.strip():
        raise ValueError("A valid authenticated candidate ID is required.")

    
    @tool
    def raise_support_request(category: str, subject: str, description: str):
        """Create a support request for the authenticated candidate.
        Use when the candidate explicitly requests human assistance."""

        return create_support_ticket(
            candidate_id=candidate_id,
            category=category,
            subject=subject,
            description=description
        )
    @tool
    def get_candidate_profile():
        """Read the authenticated candidate's own profile."""
        try:
            return candidate_repository.get_profile(candidate_id)
        except Exception:
            return {
                "success": False,
                "message": "Unable to retrieve profile information."
            }

    @tool
    def get_required_documents():
        """Read the authenticated candidate's document workflow statuses."""
        try:
            return candidate_repository.get_documents(candidate_id)
        except Exception:
            return {
                "success": False,
                "message": "Unable to retrieve document information."
            }

    @tool
    def get_onboarding_progress():
        """Read the authenticated candidate's onboarding progress."""
        try:
            return candidate_repository.get_status(candidate_id)
        except Exception:
            return {
                "success": False,
                "message": "Unable to retrieve onboarding progress."
            }

    @tool
    def update_candidate_profile(
        preferred_role: Optional[str] = None,
        location: Optional[str] = None,
        notice_period: Optional[str] = None
    ):
        """
        Update only the authenticated candidate's own profile.
        Use only information explicitly provided by the candidate.
        Never use this tool to change BGV consent or document status.
        """

        try:
            preferred_role = validate_profile_value(
                preferred_role, "Preferred role", 150
            )
            location = validate_profile_value(
                location, "Location", 150
            )
            notice_period = validate_profile_value(
                notice_period, "Notice period", 100
            )

            if all(
                value is None
                for value in [preferred_role, location, notice_period]
            ):
                return {
                    "success": False,
                    "message": "At least one profile field is required."
                }

            return candidate_repository.update_profile(
                candidate_id=candidate_id,
                preferred_role=preferred_role,
                location=location,
                notice_period=notice_period
            )

        except ValueError as exc:
            return {
                "success": False,
                "message": str(exc)
            }

        except Exception:
            return {
                "success": False,
                "message": "Unable to update profile. Please try again."
            }

    return [
        get_candidate_profile,
        get_required_documents,
        get_onboarding_progress,
        update_candidate_profile,
        raise_support_request
    ]