from pydantic import BaseModel, Field

from langchain_core.prompts import ChatPromptTemplate

from llm_service import get_llm


class GeneratedQueries(BaseModel):

    queries: list[str] = Field(
        description="Three alternative search queries"
    )


QUERY_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are a search query generation assistant.

        Generate three alternative versions of the
        user's question for document retrieval.

        Rules:
        - Preserve the original intent.
        - Use different terminology.
        - Preserve important names, IDs and constraints.
        - Do not answer the question.
        - Do not introduce new assumptions.
        """
    ),
    (
        "human",
        "{question}"
    )
])


class QueryGenerator:

    def __init__(self):

        model = get_llm()

        self.chain = (
            QUERY_PROMPT
            | model.with_structured_output(
                GeneratedQueries
            )
        )


    def generate(self, query: str) -> list[str]:

        if not query.strip():
            return []

        result = self.chain.invoke({
            "question": query
        })

        queries = [query]

        queries.extend(result.queries[:3])

        return list(dict.fromkeys(
            q.strip() for q in queries if q.strip()
        ))