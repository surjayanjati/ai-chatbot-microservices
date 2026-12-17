import asyncio
import json
import os
from typing import Protocol
import boto3
from dotenv import load_dotenv

load_dotenv()


class StorageStrategy(Protocol):
    async def upload(
        self, file_bytes: bytes, key: str, content_type: str | None = None
    ) -> str: ...


class AwsStorageConfig:
    def __init__(self):
        self.region = os.getenv("AWS_REGION", "ap-southeast-2")
        self.bucket = os.getenv("S3_BUCKET_NAME", "")
        self.s3 = boto3.client(
            "s3",
            region_name=self.region,
            aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
            aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
        )

    async def upload(
        self, file_bytes: bytes, key: str, content_type: str | None = None
    ) -> str:
        if not self.bucket:
            raise ValueError("S3_BUCKET_NAME is not defined")

        params = {
            "Bucket": self.bucket,
            "Key": key,
            "Body": file_bytes,
        }
        if content_type:
            params["ContentType"] = content_type

        await asyncio.to_thread(self.s3.put_object, **params)
        print(f"File uploaded to S3: {key}")
        return f"https://{self.bucket}.s3.{self.region}.amazonaws.com/{key}"


class StorageAdapter:
    def __init__(self, strategy: StorageStrategy | None = None):
        self.strategy: StorageStrategy = strategy or AwsStorageConfig()

    def set_strategy(self, strategy: StorageStrategy) -> None:
        self.strategy = strategy

    async def upload(
        self, file_bytes: bytes, key: str, content_type: str | None = None
    ) -> str:
        return await self.strategy.upload(file_bytes, key, content_type)


class StorageClass:
    def __init__(self, adapter: StorageAdapter | None = None):
        self.adapter = adapter or StorageAdapter()

    def set_strategy(self, strategy: StorageStrategy) -> None:
        self.adapter.set_strategy(strategy)

    def build_key(self, user_id: str | int, filename: str) -> str:
        return f"{user_id}/ai-chat/{filename}"

    async def upload_file(
        self,
        file_bytes: bytes,
        user_id: str | int,
        filename: str,
        content_type: str | None = None,
    ) -> str:
        key = self.build_key(user_id, filename)
        return await self.adapter.upload(file_bytes, key, content_type)

    async def get_json(self, key: str) -> dict | None:
        aws = self.adapter.strategy
        if not isinstance(aws, AwsStorageConfig) or not aws.bucket:
            return None
        try:
            res = await asyncio.to_thread(
                aws.s3.get_object, Bucket=aws.bucket, Key=key
            )
            body = await asyncio.to_thread(res["Body"].read)
            return json.loads(body.decode("utf-8"))
        except Exception:
            return None

    async def put_json(self, key: str, data: dict) -> str:
        payload = json.dumps(data, indent=2).encode("utf-8")
        return await self.adapter.upload(payload, key, "application/json")
