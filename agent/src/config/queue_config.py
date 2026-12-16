import asyncio
import json
import os
import boto3
from dotenv import load_dotenv
from src.interface.queue_interface import QueueMessagePayload

load_dotenv()


class QueueConfig:
    __instance = None
    sqs = None
    queue_url: str = ""

    def __new__(cls):
        if cls.__instance is None:
            cls.__instance = super().__new__(cls)
            cls.__instance.queue_url = os.getenv("SQS_QUEUE_URL", "")
            cls.__instance.sqs = boto3.client(
                "sqs",
                region_name=os.getenv("AWS_REGION", "ap-southeast-2"),
                aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
                aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
            )
        return cls.__instance

    async def send_message(self, payload: QueueMessagePayload) -> dict:
        if not self.queue_url:
            raise ValueError("SQS_QUEUE_URL is not defined")
        res = await asyncio.to_thread(
            self.sqs.send_message,
            QueueUrl=self.queue_url,
            MessageBody=json.dumps(payload),
        )
        print(f"Message pushed to SQS queue: {payload['senderType']} ({payload['conversationId']})")
        return res
