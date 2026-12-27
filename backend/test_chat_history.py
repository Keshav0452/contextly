from langchain_core.prompts import (
    ChatPromptTemplate,
    MessagesPlaceholder
)

from langchain_core.runnables.history import (
    RunnableWithMessageHistory
)

from chat_history import ChatHistoryStore

from llm_service import get_llm


store = ChatHistoryStore()

model = get_llm()


prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant."),

    MessagesPlaceholder(
        variable_name="history"
    ),

    ("human", "{question}")
])


chain = prompt | model


conversation = RunnableWithMessageHistory(
    chain,

    store.get_history,

    input_messages_key="question",

    history_messages_key="history"
)


config = {
    "configurable": {
        "session_id": "session_1"
    }
}


while True:

    question = input("\nYou: ")

    if question.lower() == "exit":
        break

    response = conversation.invoke(
        {"question": question},
        config=config
    )

    print("AI:", response.text)