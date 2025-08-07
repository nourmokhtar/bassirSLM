from uuid import uuid4
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams, CollectionStatus
from sentence_transformers import SentenceTransformer

class QdrantManager:
    def __init__(self, url, api_key, collection_name):
        self.client = QdrantClient(url=url, api_key=api_key)
        self.collection_name = collection_name
        self.model = SentenceTransformer("all-MiniLM-L6-v2")

    def recreate_collection(self):
        try:
            info = self.client.get_collection(self.collection_name)
            if info.status == CollectionStatus.GREEN:
                self.client.delete_collection(self.collection_name)
                print("🗑️ Deleted existing collection.")
        except Exception:
            pass

        self.client.recreate_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(size=384, distance=Distance.COSINE)
        )
        print("✅ Created new collection.")

    def embed_and_upload(self, records, batch_size=500):
        texts = [r["text"] for r in records]
        print("🔄 Embedding texts...")
        vectors = self.model.encode(texts, show_progress_bar=True).tolist()

        print("🚀 Uploading to Qdrant in batches...")
        for i in range(0, len(records), batch_size):
            batch_records = records[i:i+batch_size]
            batch_vectors = vectors[i:i+batch_size]

            points = [
                {
                    "id": str(uuid4()),
                    "vector": vector,
                    "payload": {
                        "text": r["text"],
                        **r["metadata"]
                    }
                }
                for r, vector in zip(batch_records, batch_vectors)
            ]

            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            print(f"Uploaded batch {i//batch_size + 1} with {len(points)} points.")

        print(f"✅ Uploaded total {len(records)} vectors.")

    def search_collection(self, query_text, top_k=5):
        query_vector = self.model.encode([query_text])[0].tolist()
        results = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=top_k,
        )
        return [
            {
                "score": r.score,
                "category": r.payload.get("category"),
                "country": r.payload.get("country"),
                "text": r.payload.get("text"),
            }
            for r in results
        ]
