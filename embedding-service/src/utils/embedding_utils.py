import os
from fastembed import SparseTextEmbedding, TextEmbedding
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from flexmantra_auth import StorageConfig as S3SettingsConfig


class SparseVector:
    __instance = None
    embedding_model = None
    dense_model = None
    gemini_client = None
    dense_mode: str = "local"

    def __new__(cls):
        if cls.__instance is None:
            cls.__instance = super().__new__(cls)
        return cls.__instance

    def init(self):
        try:
            self.embedding_model = SparseTextEmbedding(model_name="Qdrant/bm25")
            import json
            s3_cfg = S3SettingsConfig(os.getenv("S3_BUCKET_NAME", ""))
            resp = s3_cfg.s3.get_object(Bucket=s3_cfg.bucket, Key="config/general-settings.json")
            settings = json.loads(resp["Body"].read().decode("utf-8")) or {}
            dense_provider = settings.get("cloud-dense-embedding")
            gemini_key = os.getenv("GEMINI_API_KEY")

            if dense_provider == "gemini" and gemini_key:
                self.gemini_client = GoogleGenerativeAIEmbeddings(
                    model="models/gemini-embedding-001",
                    google_api_key=gemini_key,
                )
                self.dense_mode = "gemini"
                print("Dense embedding initialized: Gemini (models/gemini-embedding-001 via LangChain)")
            else:
                self.dense_model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
                self.dense_mode = "local"
                print("Dense embedding initialized: Local (BAAI/bge-small-en-v1.5, 384-dim)")
        except Exception as e:
            raise Exception(f"error has happened while initializing the models: {e}")

    def _embed_dense_gemini(self, texts: list[str]) -> list[list[float]]:
        return self.gemini_client.embed_documents(
            texts, output_dimensionality=384
        )

    def generate_embedding(self, texts: list[str]) -> list[dict]:
        try:
            sparse_embs = list(self.embedding_model.embed(texts))
            if self.dense_mode == "gemini":
                dense_embs = self._embed_dense_gemini(texts)
            else:
                dense_embs = [d.tolist() for d in self.dense_model.embed(texts)]

            return [
                {
                    "sparse": {
                        "indices": s.indices.tolist(),
                        "values": s.values.tolist(),
                    },
                    "dense": d,
                }
                for s, d in zip(sparse_embs, dense_embs)
            ]
        except Exception as e:
            raise Exception(f"error has happened while generating the embedding: {e}")
