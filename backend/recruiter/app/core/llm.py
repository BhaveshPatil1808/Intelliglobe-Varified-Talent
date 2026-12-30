import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI

RECRUITER_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(RECRUITER_ROOT / ".env", override=False)


def get_llm():

    provider = os.getenv("LLM_PROVIDER", "groq").lower()

    if provider == "groq":

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError(
                "GROQ_API_KEY is missing in recruiter/.env"
            )

        return ChatGroq(
            model=os.getenv(
                "GROQ_MODEL",
                "openai/gpt-oss-120b"
            ),
            temperature=0,
            api_key=api_key,
        )

    if provider == "openai":

        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            raise ValueError(
                "OPENAI_API_KEY is missing in recruiter/.env"
            )

        return ChatOpenAI(
            model=os.getenv(
                "OPENAI_MODEL",
                "gpt-4.1-mini"
            ),
            temperature=0,
            api_key=api_key,
        )

    raise ValueError(
        f"Unsupported LLM_PROVIDER: {provider}"
    )