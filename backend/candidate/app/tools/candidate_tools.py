
from typing import Optional

from langchain_core.tools import tool

from app.data.candidate_repository import candidate_repository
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
    # This ID must come only from the authenticated API.
    if not isinstance(candidate_id, str) or not candidate_id.strip():
        raise ValueError("A valid authenticated candidate ID is required.")

    @tool
    def get_candidate_profile():
        """Read the authenticated candidate's own profile."""
        try:
            result = candidate_repository.get_profile(candidate_id)

            if not isinstance(result, dict):
                return {
                    "success": False,
                    "message": "Profile information is unavailable.",
                }

            if result.get("error"):
                return {
                    "success": False,
                    "message": result["error"],
                }

            return {
                "success": True,
                "profile": result,
            }

        except Exception:
            return {
                "success": False,
                "message": "Unable to retrieve profile information.",
            }

    @tool
    def get_required_documents():
        """Read the authenticated candidate's document workflow statuses."""
        try:
            result = candidate_repository.get_documents(candidate_id)

            if not isinstance(result, dict):
                return {
                    "success": False,
                    "message": "Document information is unavailable.",
                }

            return {
                "success": True,
                "documents": result,
            }

        except Exception:
            return {
                "success": False,
                "message": "Unable to retrieve document information.",
            }

    @tool
    def get_onboarding_progress():
        """Read the authenticated candidate's onboarding progress."""
        try:
            result = candidate_repository.get_status(candidate_id)

            if not isinstance(result, dict) or result.get("error"):
                return {
                    "success": False,
                    "message": (
                        result.get("error", "Onboarding progress is unavailable.")
                        if isinstance(result, dict)
                        else "Onboarding progress is unavailable."
                    ),
                }

            return {
                "success": True,
                "progress": result,
            }

        except Exception:
            return {
                "success": False,
                "message": "Unable to retrieve onboarding progress.",
            }

    @tool
    def update_candidate_profile(
        preferred_role: Optional[str] = None,
        location: Optional[str] = None,
        notice_period: Optional[str] = None,
    ):
        """
        Update only profile fields explicitly provided by the candidate.
        Never modify BGV consent, document statuses, or verification outcomes.
        """
        try:
            preferred_role_value = validate_profile_value(
                preferred_role, "Preferred role", 150
            )
            location_value = validate_profile_value(
                location, "Location", 150
            )
            notice_period_value = validate_profile_value(
                notice_period, "Notice period", 100
            )

            if all(
                value is None
                for value in (
                    preferred_role_value,
                    location_value,
                    notice_period_value,
                )
            ):
                return {
                    "success": False,
                    "message": "At least one profile field is required.",
                }

            result = candidate_repository.update_profile(
                candidate_id=candidate_id,
                preferred_role=preferred_role_value,
                location=location_value,
                notice_period=notice_period_value,
            )

            if not isinstance(result, dict):
                return {
                    "success": False,
                    "message": "Unable to confirm the profile update.",
                }

            return result

        except ValueError as exc:
            return {
                "success": False,
                "message": str(exc),
            }

        except Exception:
            return {
                "success": False,
                "message": "Unable to update profile. Please try again.",
            }

    @tool
    def raise_support_request(
        category: str,
        subject: str,
        description: str,
    ):
        """
        Create a support request only when the candidate explicitly
        requests human assistance.
        """
        return create_support_ticket(
            candidate_id=candidate_id,
            category=category,
            subject=subject,
            description=description,
        )

    return [
        get_candidate_profile,
        get_required_documents,
        get_onboarding_progress,
        update_candidate_profile,
        raise_support_request,
    ]
