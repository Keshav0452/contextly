from langchain_core.prompts import (
    ChatPromptTemplate,
    MessagesPlaceholder
)

from langchain_core.output_parsers import (
    StrOutputParser
)

from langchain_core.messages import BaseMessage

from llm_service import get_llm


REWRITE_PROMPT = ChatPromptTemplate.from_messages([

    ("system", """
    Given the conversation history and the latest
    user question, rewrite the question into a
    standalone question.

    Rules:
    - Preserve the original intent.
    - Resolve references using conversation history.
    - Do not answer the question.
    - Do not introduce new information.
    - If the question is already standalone,
      return it unchanged.
    - If a reference cannot be resolved,
      do not invent its meaning.
    - Return only the rewritten question.
    """),

    MessagesPlaceholder("history"),

    ("human", "{question}")

])


class QueryRewriter:

    def __init__(self):

        model = get_llm()

        self.chain = (
            REWRITE_PROMPT
            | model
            | StrOutputParser()
        )


    def rewrite(
        self,
        question: str,
        history: list[BaseMessage]
    ) -> str:

        if not history:
            return question

        rewritten_question = self.chain.invoke({
            "history": history,
            "question": question
        })

        return rewritten_question.strip() or question