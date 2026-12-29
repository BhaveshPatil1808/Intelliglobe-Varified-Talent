
import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI

load_dotenv()


def get_llm():

    provider = os.getenv(
        "LLM_PROVIDER", "groq"
    ).lower()

    if provider == "groq":

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError("GROQ_API_KEY is missing")

        return ChatGroq(
            model=os.getenv(
                "GROQ_MODEL",
                "llama-3.3-70b-versatile"
            ),
            temperature=0,
            api_key=api_key
        )

    elif provider == "openai":

        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            raise ValueError("OPENAI_API_KEY is missing")

        return ChatOpenAI(
            model=os.getenv(
                "OPENAI_MODEL",
                "gpt-4.1-mini"
            ),
            temperature=0,
            api_key=api_key
        )

    else:
        raise ValueError(
            f"Unsupported LLM provider: {provider}"
        )
