from chat_history import ChatHistoryStore

from query_rewriter import QueryRewriter

from rag_service import generate_answer


class ConversationalRAG:

    def __init__(self, rag_chain):

        self.rag_chain = rag_chain

        self.history_store = ChatHistoryStore()

        self.query_rewriter = QueryRewriter()


    def chat(
        self,
        session_id: str,
        question: str
    ) -> dict:

        # 1. Fetch session history

        history = self.history_store.get_history(
            session_id
        )


        # 2. Rewrite current question

        recent_messages = (
            self.history_store.get_recent_messages(session_id)
        )

        rewritten_question = self.query_rewriter.rewrite(
             question=question,
              history=recent_messages   
        )


        # 3. Execute existing RAG pipeline

        result = generate_answer(
            rewritten_question,
            self.rag_chain
        )


        # 4. Update conversation history

        history.add_user_message(question)

        history.add_ai_message(result["answer"])


        # 5. Return final response

        return {
            "session_id": session_id,
            "question": question,
            "rewritten_question": rewritten_question,
            "answer": result["answer"],
            "sources": result["sources"],
            "invalid_citations": result["invalid_citations"]
        }