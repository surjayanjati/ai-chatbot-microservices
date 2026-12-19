from src.models.user_model import UserModel
from src.models.user_conversation_model import UserConversationModel
from src.models.message_model import Message
from src.models.user_target_model import UserTargetModel
COLLECTION_MAP = {
    "users": UserModel,
    "user_conversations": UserConversationModel,
    "messages": Message,
    "targets":UserTargetModel
}

BLOCKED_OPERATORS = {"$where", "$function", "$accumulator"}


def _has_blocked_operator(obj: object) -> bool:
    if isinstance(obj, dict):
        return any(
            k in BLOCKED_OPERATORS or _has_blocked_operator(v)
            for k, v in obj.items()
        )
    if isinstance(obj, list):
        return any(_has_blocked_operator(item) for item in obj)
    return False


class UserTools:
    """MongoDB schema inspection and read-only query helpers for MCP tools."""

    def get_collection_schema(self, collection_name: str) -> dict:
        model = COLLECTION_MAP.get(collection_name)
        if not model:
            return {
                "error": f"Unknown collection '{collection_name}'. Allowed: {list(COLLECTION_MAP.keys())}"
            }
        return {
            "collection": collection_name,
            "fields": model.model_json_schema().get("properties", {}),
        }

    async def run_read_query(
        self,
        collection_name: str,
        filter_query: dict,
        limit: int = 10,
    ) -> list[dict] | dict:
        model = COLLECTION_MAP.get(collection_name)
        if not model:
            return {
                "error": f"Unknown collection '{collection_name}'. Allowed: {list(COLLECTION_MAP.keys())}"
            }

        if _has_blocked_operator(filter_query):
            return {"error": "Unsafe operator detected in filter_query"}

        safe_limit = min(max(limit, 1), 50)
        docs = await model.find(filter_query).limit(safe_limit).to_list()
        return [doc.model_dump(mode="json") for doc in docs]
