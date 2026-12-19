import asyncio
from datetime import datetime, timezone
from typing import Literal
from flexmantra_auth import QueueMap, RabbitMQConfig
from src.interface.queue_interface import QueueMessagePayload
from src.utils.general_utils import GeneralUtils
from src.utils.user_conversation_utils import UserConversationUtils


class ConversationService:
    def __init__(
        self,
        user_conversation_utils: UserConversationUtils,
        general_utils: GeneralUtils,
        rabbitmq_config: RabbitMQConfig | None,
        queue_map: QueueMap,
    ):
        self.user_conversation_utils = user_conversation_utils
        self.generate_utils = general_utils
        self.rabbitmq_config = rabbitmq_config
        self.queue_map = queue_map

    def generate_thread_id(self, thread_id: str | None) -> str:
        return thread_id if thread_id else self.generate_utils.generateUniqueId()

    async def resolve_conversation(
        self, thread_id: str | None, user_id: str | int
    ) -> tuple[str, str | None]:
        resolved_thread_id = self.generate_thread_id(thread_id)
        conv = await self.user_conversation_utils.getThreadId(
            resolved_thread_id, str(user_id)
        )
        return conv["conversation_id"], conv["conversation_name"]

    async def save_conversation(
        self,
        conversation_id: str,
        user_id: str | int,
        conversation_name: str | None,
        final_title: str,
    ) -> None:
        if not conversation_name:
            await self.user_conversation_utils.user_conversation_db_helper.create_or_add_conversation(
                user_id=str(user_id),
                conversation_id=conversation_id,
                conversation_name=final_title,
            )

    async def push_to_queue(self, payload: QueueMessagePayload) -> dict:
        if self.rabbitmq_config:
            cfg = self.queue_map.get_config("chat")
            await self.rabbitmq_config.publish(
                exchange=cfg.exchange,
                routing_key=cfg.routing_key,
                payload=dict(payload),
                exchange_type=cfg.exchange_type,
            )

    def build_queue_payload(
        self,
        conversation_id: str,
        sender_id: str,
        sender_type: Literal["user", "ai"],
        content: str,
        conversation_name: str,
        timestamp: str,
        attachments: list[str] | None = None,
        data: dict | list | None = None,
    ) -> QueueMessagePayload:
        payload: QueueMessagePayload = {
            "conversationId": conversation_id,
            "senderId": sender_id,
            "senderType": sender_type,
            "content": content,
            "conversationName": conversation_name,
            "timestamp": timestamp,
        }
        if attachments:
            payload["attachments"] = attachments
        if data is not None:
            payload["data"] = data
        return payload

    async def push_conversation_turn(
        self,
        conversation_id: str,
        user_id: str | int,
        user_prompt: str,
        ai_answer: str,
        conversation_name: str,
        user_timestamp: str,
        attachments: list[str] | None = None,
        ai_data: dict | list | None = None,
    ) -> QueueMessagePayload:
        user_payload = self.build_queue_payload(
            conversation_id=conversation_id,
            sender_id=str(user_id),
            sender_type="user",
            content=user_prompt,
            conversation_name=conversation_name,
            timestamp=user_timestamp,
            attachments=attachments,
        )
        ai_payload = self.build_queue_payload(
            conversation_id=conversation_id,
            sender_id=str(user_id),
            sender_type="ai",
            content=ai_answer,
            conversation_name=conversation_name,
            timestamp=datetime.now(timezone.utc).isoformat(),
            data=ai_data,
        )
        await asyncio.gather(
            self.push_to_queue(user_payload),
            self.push_to_queue(ai_payload),
        )
        return ai_payload
