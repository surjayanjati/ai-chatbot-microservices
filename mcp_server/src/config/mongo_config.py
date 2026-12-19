from beanie import init_beanie
from pymongo import AsyncMongoClient
import os
from dotenv import load_dotenv

load_dotenv()


class MongoConfig:

    __instance = None
    mongo_uri: str | None = None
    mongo_db: str | None = None
    client: AsyncMongoClient | None = None

    def __new__(cls):
        if cls.__instance is None:
            cls.__instance = super().__new__(cls)
            cls.__instance.mongo_uri = os.getenv("MONGO_URI") or os.getenv("MONGODB_URI")
            cls.__instance.mongo_db = os.getenv("MONGO_DB") or os.getenv("MONGODB_DB")
        return cls.__instance

    # function for checking the mongo connection -/
    async def __checkMongoConnection(self):
        try:
            if not self.client:
                raise Exception("Client is not defined")
            await self.client.admin.command("ping")
            print("Mongodb connection successfull")
        except Exception as e:
            raise Exception(f"error has happened: {str(e)}")

    # function for initializing -----------------/
    async def init(self, document_models: list | None = None):
        try:
            if not self.mongo_uri or not self.mongo_db:
                raise ValueError("MONGODB_URI or MONGODB_DB is not defined")
            self.client = AsyncMongoClient(self.mongo_uri)
            await self.__checkMongoConnection()
            await init_beanie(
                database=self.client[self.mongo_db],
                document_models=document_models or [],
            )
            return self.client
        except Exception as e:
            print(f"Unable to connect to mongodb: {e}")
            raise

    # function for closing the connection ----------/
    async def close(self):
        try:
            if self.client:
                await self.client.close()
            print("Mongodb connection closed")
        except Exception as e:
            print(f"Unable to close the connection: {e}")
