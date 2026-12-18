from typing import Any, Literal, NotRequired, TypedDict


class QueueMessagePayload(TypedDict):
    conversationId: str
    senderId: str
    senderType: Literal["user", "ai"]
    content: str
    attachments: NotRequired[list[str]]
    data: NotRequired[dict[str, Any] | list[Any] | None]
    conversationName: NotRequired[str]
    metadata: NotRequired[dict[str, Any]]
    timestamp: NotRequired[str]
