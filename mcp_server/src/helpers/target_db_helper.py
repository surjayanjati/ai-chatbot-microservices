from src.models.user_target_model import UserTargetsModel


class TargetDbHelper:
    async def get_latest_target(self, user_id: str) -> dict | None:
        doc = await UserTargetsModel.find_one(UserTargetsModel.userId == str(user_id))
        if not doc or not doc.targets:
            return None
        latest = max(doc.targets, key=lambda t: t.createdAt)
        return latest.model_dump(mode="json")


target_db_helper = TargetDbHelper()
