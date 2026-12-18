import json
import os
import boto3
from dotenv import load_dotenv

load_dotenv()


class S3SettingsConfig:
    def __init__(self):
        self.region = os.getenv("AWS_REGION", "ap-southeast-2")
        self.bucket = os.getenv("S3_BUCKET_NAME", "")
        self.s3 = boto3.client(
            "s3",
            region_name=self.region,
            aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
            aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
        )

    def get_json(self, key: str) -> dict | None:
        if not self.bucket:
            return None
        try:
            res = self.s3.get_object(Bucket=self.bucket, Key=key)
            return json.loads(res["Body"].read().decode("utf-8"))
        except Exception:
            return None
