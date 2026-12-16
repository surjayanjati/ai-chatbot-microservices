import os;
from dotenv import load_dotenv;
from pymongo import AsyncMongoClient
from beanie import init_beanie

load_dotenv();


# main class for the mongodb connection ---------------------------------/

class MongoConfig:

    __instance=None;
    mongo_db_uri=None;
    db_name=None;
    client=None;
    def __new__(cls):
        if cls.__instance is None:
            cls.__instance=super().__new__(cls);
            cls.__instance.mongo_db_uri=os.getenv('MONGO_URI');
            cls.__instance.db_name=os.getenv('MONGO_DB_NAME')
        return cls.__instance;
   
    async def init(self,document_models:list=None):
        try:
            if not self.mongo_db_uri or not self.db_name:
                raise Exception(f'credentials of mongodb are not defined');
            self.client = AsyncMongoClient(self.mongo_db_uri)
            await init_beanie(database=self.client[self.db_name], document_models=document_models or [])
            return self.client
        except Exception as e:
            raise Exception(f'Unable to connect to mongodb {str(e)}')

    async def close(self):
        if self.client:
            await self.client.close()
    