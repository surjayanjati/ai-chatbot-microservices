from src.helper.user_conversation_db_helper import UserConversationDbHelper


# main class for the user conversation -------------------------/

class UserConversationUtils:

    def __init__(self, user_conversation_db_helper: UserConversationDbHelper):
        self.user_conversation_db_helper = user_conversation_db_helper

    # function for taking thread id and returning conversation id ---/
    async def getThreadId(self, thread_id: str | None, user_id: str) -> dict:
        conversation_id = thread_id
        conversation_name = None
        try:
            if thread_id:
                response = await self.user_conversation_db_helper.get_by_conversation_id(
                    thread_id, user_id
                )
                if response:
                    return {
                        "conversation_id": response.conversationId,
                        "conversation_name": response.conversationName,
                    }
            return {
                "conversation_id": conversation_id,
                "conversation_name": conversation_name,
            }
        except Exception:
            return {
                "conversation_id": conversation_id,
                "conversation_name": conversation_name,
            }
