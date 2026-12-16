from fastembed import SparseTextEmbedding, TextEmbedding

# class for the sparse + dense vectors ----------------------/
class SparseVector:
    __instance = None
    embedding_model = None
    dense_model = None

    def __new__(cls):
        if cls.__instance is None:
            cls.__instance = super().__new__(cls)
        return cls.__instance

    def init(self):
        try:
            self.embedding_model = SparseTextEmbedding(model_name="Qdrant/bm25")
            self.dense_model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
            print("sparse and dense (384-dim) models initialized")
        except Exception as e:
            raise Exception(f"error has happened while initializing the models: {e}")

    def generate_embedding(self, texts: list[str]) -> list[dict]:
        try:
            sparse_embs = list(self.embedding_model.embed(texts))
            dense_embs = list(self.dense_model.embed(texts))
            return [
                {
                    "sparse": {
                        "indices": s.indices.tolist(),
                        "values": s.values.tolist(),
                    },
                    "dense": d.tolist(),
                }
                for s, d in zip(sparse_embs, dense_embs)
            ]
        except Exception as e:
            print(f"error has happened while generating the embedding: {e}")
            return []

