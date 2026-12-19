import json
from pathlib import Path
from flexmantra_auth import StorageConfig as StorageClass


class JsonUtils:
    def __init__(self):
        self.json_dir = Path(__file__).resolve().parents[1] / "json"

    def read_json(self, filename: str) -> dict:
        path = self.json_dir / filename
        if not path.exists():
            return {}
        return json.loads(path.read_text(encoding="utf-8"))

    def write_json(self, filename: str, data: dict) -> None:
        self.json_dir.mkdir(parents=True, exist_ok=True)
        path = self.json_dir / filename
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    async def load_from_s3_or_local(
        self,
        s3_key: str,
        local_filename: str,
        storage_config: StorageClass,
    ) -> dict:
        data = await storage_config.get_json(s3_key)
        if data is not None:
            return data
        return self.read_json(local_filename)
