from datetime import datetime, timezone
from src.helper.message_db_helper import MessageDbHelper
from src.utils.agent_utils import AgentResponse
from src.models.message_model import MessageRole


class MessageUtils:

    def __init__(self, message_db_helper: MessageDbHelper):
        self.message_db_helper = message_db_helper

    # function for building the user messages list -----------------/
    def buildMessage(
        self,
        content: str,
        user_id: str,
        conversation_id: str,
        role_type: MessageRole,
    ) -> dict:
        return {
            "role": role_type,
            "content": content,
            "createdAt": datetime.now(timezone.utc),
            "user_id": str(user_id),
            "conversation_id": conversation_id,
        }

    async def storeMessages(
        self,
        conversation_id: str,
        user_id: str,
        user_prompt: str,
        ai_response: AgentResponse | dict,
        system_prompt: str,
    ):
        try:
            answer = (
                ai_response.get("answer", "")
                if isinstance(ai_response, dict)
                else ai_response.answer
            )

            # checking whether this is the first message in the thread --/
            response = await self.message_db_helper.get_messages_by_conversation_id(
                conversation_id
            )
            messageArray = []
            if response and len(response) > 0:
                messageArray.append(
                    self.buildMessage(user_prompt, user_id, conversation_id, MessageRole.USER)
                )
                messageArray.append(
                    self.buildMessage(answer, user_id, conversation_id, MessageRole.ASSISTANT)
                )
            else:
                messageArray.append(
                    self.buildMessage(system_prompt, user_id, conversation_id, MessageRole.SYSTEM)
                )
                messageArray.append(
                    self.buildMessage(user_prompt, user_id, conversation_id, MessageRole.USER)
                )
                messageArray.append(
                    self.buildMessage(answer, user_id, conversation_id, MessageRole.ASSISTANT)
                )
                print("this is first message")

            # now saving the data inside messages ---------------/
            await self.message_db_helper.create_messages(messageArray)
        except Exception as e:
            raise Exception(f"Error has happened while storing the message {str(e)}")



