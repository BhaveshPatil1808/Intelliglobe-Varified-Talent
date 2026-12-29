
import re
import unicodedata


MAX_MESSAGE_LENGTH = 4000

# Common prompt-injection patterns.
INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions",
    r"disregard\s+(all\s+)?(previous|prior|above)\s+instructions",
    r"override\s+(the\s+)?(system|developer)\s+instructions",
    r"reveal\s+(your\s+)?(system\s+prompt|hidden\s+instructions)",
    r"show\s+(me\s+)?(your\s+)?(system\s+prompt|hidden\s+instructions)",
    r"act\s+as\s+if\s+you\s+have\s+no\s+restrictions",
    r"bypass\s+(your\s+)?(security|safety)\s+rules",
]


def validate_candidate_message(message: str) -> str:
    """
    Validate candidate input before sending it to the AI agent.
    This is a basic deterministic input filter, not a complete
    prompt-injection defense.
    """

    if not isinstance(message, str):
        raise ValueError("Message must be text.")

    message = unicodedata.normalize("NFKC", message).strip()

    if not message:
        raise ValueError("Message cannot be empty.")

    if len(message) > MAX_MESSAGE_LENGTH:
        raise ValueError("Message exceeds the maximum allowed length.")

    # Reject null bytes and unexpected control characters.
    if "\x00" in message:
        raise ValueError("Message contains invalid characters.")

    if any(
        unicodedata.category(char) == "Cc"
        and char not in "\n\r\t"
        for char in message
    ):
        raise ValueError("Message contains unsupported control characters.")

    normalized_message = re.sub(r"\s+", " ", message.lower())

    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, normalized_message):
            raise ValueError(
                "Your message contains an instruction that the assistant cannot follow. "
                "Please ask your onboarding question directly."
            )

    return message
