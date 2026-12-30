from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from langchain_core.output_parsers import StrOutputParser

from langchain_core.messages import BaseMessage

from app.rag.generation.llm_service import get_llm

REWRITE_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
        Rewrite the latest user question into a
        standalone search query using the conversation
        history.

        Preserve the original intent.
        Do not answer the question.
        Do not invent information.

        If the question is already standalone,
        return it unchanged.
        """,
        ),
        MessagesPlaceholder("history"),
        ("human", "{question}"),
    ]
)


def rewrite_query(question: str, history: list[BaseMessage]) -> str:

    if not history:

        return question

    chain = REWRITE_PROMPT | get_llm() | StrOutputParser()

    result = chain.invoke({"question": question, "history": history})

    return result.strip() or question
