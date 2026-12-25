from langchain_google_genai import ChatGoogleGenerativeAI
from config import LLM_MODEL, TEMPERATURE


def get_llm() -> ChatGoogleGenerativeAI:

    model = ChatGoogleGenerativeAI(
        model=LLM_MODEL,
        temperature=TEMPERATURE
    )

    return model