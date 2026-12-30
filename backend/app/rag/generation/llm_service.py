from functools import lru_cache

from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI

from app.core.config import settings, BASE_DIR

load_dotenv(BASE_DIR / ".env")


@lru_cache(maxsize=1)
def get_llm():

    return ChatGoogleGenerativeAI(model=settings.llm_model)
