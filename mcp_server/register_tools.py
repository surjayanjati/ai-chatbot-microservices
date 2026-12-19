from mcp.server.mcpserver import MCPServer
from src.tools.user_data_utils import UserTools
from src.tools.email_tools import EmailTools
from src.tools.embedding_tool import EmbeddingUtils

user_tools = UserTools()
email_tools = EmailTools()
embedding_tools = EmbeddingUtils()


def register_user_tools(mcp: MCPServer):
    @mcp.tool()
    def get_collection_schema(collection_name: str) -> dict:
        """
        Get the field schema for an allowed MongoDB collection before querying it.
        Available collections: users, user_conversations, messages, targets.
        """
        return user_tools.get_collection_schema(collection_name)

    @mcp.tool()
    async def run_read_query(
        collection_name: str,
        filter_query: dict,
        limit: int = 10,
    ) -> list[dict] | dict:
        """
        Execute a read-only MongoDB find query on an allowed collection.
        Call `get_collection_schema` first to inspect valid field names.
        Example: collection_name="users", filter_query={"user_id": "1"}, limit=10
        """
        return await user_tools.run_read_query(collection_name, filter_query, limit)

    @mcp.tool()
    async def send_email(to_email: str, subject: str, body: str) -> dict:
        """Send an email to a recipient with the given subject and body."""
        return await email_tools.send_email(to_email, subject, body)

    @mcp.tool()
    async def search_documents(
        query: str, user_id: str, limit: int = 5
    ) -> list[dict]:
        """
        Search the user's stored personal data, uploaded files, notes, and custom records in pgvector using hybrid semantic + keyword search.
        Use this tool whenever the user asks about their own information, past uploads, or personalized data, and use the returned chunks as reference to answer.
        """
        return await embedding_tools.search_documents(query, user_id, limit)

    @mcp.tool()
    async def get_latest_target(user_id: str) -> dict:
        """Fetch the latest nutrition and fitness target for a user by user_id."""
        from src.helpers.target_db_helper import target_db_helper

        latest = await target_db_helper.get_latest_target(user_id)
        if not latest:
            return {"found": False, "message": f"No targets found for user_id={user_id}"}
        return {"found": True, "user_id": user_id, "target": latest}

    @mcp.tool()
    async def get_user_physical_details(user_id: str) -> dict:
        """Fetch the user's physical details (height, weight, age, sex, birthDate) by user_id."""
        from src.models.user_details_model import UserDetailsModel

        doc = await UserDetailsModel.find_one(UserDetailsModel.userId == str(user_id))
        if not doc:
            return {"found": False, "message": f"No physical details found for user_id={user_id}"}
        return {"found": True, "user_id": user_id, "details": doc.model_dump(mode="json")}

    @mcp.tool()
    async def get_user_profile_and_targets(user_id: str) -> dict:
        """Fetch both the user's physical details and latest nutrition/fitness target in parallel by user_id."""
        import asyncio
        from src.helpers.target_db_helper import target_db_helper
        from src.models.user_details_model import UserDetailsModel

        latest_target, details_doc = await asyncio.gather(
            target_db_helper.get_latest_target(user_id),
            UserDetailsModel.find_one(UserDetailsModel.userId == str(user_id)),
        )
        return {
            "user_id": user_id,
            "target": latest_target,
            "details": details_doc.model_dump(mode="json") if details_doc else None,
        }

    @mcp.tool()
    async def get_workout_context(user_id: str) -> dict:
        """Fetch only workout-relevant user details and goals (age, sex, height, weight, goal, targetWeight, activityLevel, gymAccess) by user_id."""
        import asyncio
        from src.helpers.target_db_helper import target_db_helper
        from src.models.user_details_model import UserDetailsModel

        latest_target, details_doc = await asyncio.gather(
            target_db_helper.get_latest_target(user_id),
            UserDetailsModel.find_one(UserDetailsModel.userId == str(user_id)),
        )
        details = details_doc.model_dump(mode="json") if details_doc else {}
        target = latest_target or {}
        return {
            "user_id": user_id,
            "age": details.get("age"),
            "sex": details.get("sex"),
            "height": details.get("height"),
            "heightUnit": details.get("heightUnit"),
            "weight": details.get("weight") or target.get("weight"),
            "weightUnit": details.get("weightUnit"),
            "goal": target.get("goal"),
            "targetWeight": target.get("targetWeight"),
            "activityLevel": details.get("activityLevel"),
            "gymAccess": details.get("gymAccess"),
            "injuries": details.get("injuries", []),
            "steps": target.get("steps"),
        }
