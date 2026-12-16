from typing import Any, TypeVar
from beanie import Document

T = TypeVar("T", bound=Document)


class DbHelper:
    """Generic MongoDB/Beanie operations helper."""

    async def find_one(self, model: type[T], query: dict[str, Any]) -> T | None:
        return await model.find_one(query)

    async def find_many(
        self,
        model: type[T],
        query: dict[str, Any] | None = None,
        sort: str | None = None,
    ) -> list[T]:
        cursor = model.find(query or {})
        if sort:
            cursor = cursor.sort(sort)
        return await cursor.to_list()

    async def create(self, document: T) -> T:
        return await document.insert()

    async def insert_many(self, model: type[T], documents: list[T]):
        return await model.insert_many(documents)

    async def update_one(
        self, model: type[T], query: dict[str, Any], update: dict[str, Any]
    ) -> T | None:
        doc = await model.find_one(query)
        if doc is None:
            return None
        await doc.update(update)
        return await model.find_one(query)

    async def push_to_array(
        self, model: type[T], query: dict[str, Any], array_field: str, item: Any
    ) -> T | None:
        payload = item.model_dump() if hasattr(item, "model_dump") else item
        return await self.update_one(model, query, {"$push": {array_field: payload}})

    async def delete_one(self, model: type[T], query: dict[str, Any]) -> bool:
        doc = await model.find_one(query)
        if doc is None:
            return False
        await doc.delete()
        return True
