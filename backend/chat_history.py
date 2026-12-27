from langchain_core.chat_history import (
    InMemoryChatMessageHistory
)

from langchain_core.messages import BaseMessage

from config import MAX_HISTORY_MESSAGES


class ChatHistoryStore:

    def __init__(self):

        self.sessions = {}


    def get_history(
        self,
        session_id: str
    ) -> InMemoryChatMessageHistory:

        if session_id not in self.sessions:

            self.sessions[session_id] = (
                InMemoryChatMessageHistory()
            )

        return self.sessions[session_id]


    def get_recent_messages(
        self,
        session_id: str,
        limit: int = MAX_HISTORY_MESSAGES
    ) -> list[BaseMessage]:

        if limit <= 0:
            return []

        history = self.get_history(session_id)

        return history.messages[-limit:]


    def clear_history(self, session_id: str):

        if session_id in self.sessions:

            self.sessions[session_id].clear()