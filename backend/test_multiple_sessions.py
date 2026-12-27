from embedding_service import get_embedding_model
from vector_store import get_vector_store
from rag_service import create_rag_chain
from conversational_rag import ConversationalRAG


embeddings = get_embedding_model()

vector_store = get_vector_store(embeddings)

rag_chain = create_rag_chain(vector_store)

chatbot = ConversationalRAG(rag_chain)


while True:

    session_id = input("\nSession ID: ").strip()

    if session_id.lower() == "exit":
        break

    if not session_id:
        continue

    question = input("You: ").strip()

    if not question:
        continue

    result = chatbot.chat(
        session_id=session_id,
        question=question
    )

    print("Rewritten:", result["rewritten_question"])

    print("AI:", result["answer"])