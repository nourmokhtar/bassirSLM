from qdrant_manager import QdrantManager

QDRANT_URL = "https://e80c833c-de7b-47d6-abcd-cf7fb67cbd18.us-east4-0.gcp.cloud.qdrant.io"
QDRANT_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.JjZ8R6APyiqWLLrn1ZAJIfmMpot82E9y3s6RUGpOVgk"
COLLECTION_NAME = "travel_knowledge"



def main():
    qdrant_mgr = QdrantManager(QDRANT_URL, QDRANT_API_KEY, COLLECTION_NAME)
    
  
    while True:
        query = input("\nEnter your search query (or 'exit'): ")
        if query.lower() == 'exit':
            break
        results = qdrant_mgr.search_collection(query)
        for i, r in enumerate(results):
            print(f"\nResult #{i+1} (score: {r['score']:.4f})")
            print(f"Category: {r['category']}")
            print(f"Country: {r['country']}")
            print(f"Text: {r['text']}")

if __name__ == "__main__":
    main()
