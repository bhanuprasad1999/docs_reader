from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct
from sentence_transformers import SentenceTransformer
import uuid

class KnowledgeBase:
    def __init__(self, collection_name="python_docs"):
        self.collection_name = collection_name
        
        # 1. Initialize Qdrant Client (pointing to your local Docker container)
        self.qdrant_client = QdrantClient(url="local_qdrant:6333")
        
        # 2. Load the 300M EmbeddingGemma model via SentenceTransformers
        # Note: If accessing the gated repository for the first time, 
        # make sure you have run `huggingface-cli login` with your HF Token.
        print("Loading EmbeddingGemma-300M model...")
        self.embed_model = SentenceTransformer("google/embeddinggemma-300m")
        
        # EmbeddingGemma natively outputs a 2048-dimensional vector space
        self.vector_dimension = 768
        
        self._setup_collection()

    def _setup_collection(self):
        """Creates the Qdrant collection if it doesn't already exist."""
        collections = self.qdrant_client.get_collections()
        exists = any(c.name == self.collection_name for c in collections.collections)
        
        if not exists:
            print(f"Creating collection '{self.collection_name}' with {self.vector_dimension} dimensions...")
            self.qdrant_client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=self.vector_dimension,
                    distance=Distance.COSINE # Cosine distance is ideal for text similarity
                )
            )

    def upload_document_chunks(self, chunks: list[str], metadata_list: list[dict]):
        """Generates vectors using EmbeddingGemma and upserts them to Qdrant."""
        if len(chunks) != len(metadata_list):
            raise ValueError("Chunks and metadata lists must be of equal length.")
            
        print(f"Generating vectors for {len(chunks)} chunks...")
        # SentenceTransformers generates a list of numpy arrays
        embeddings = self.embed_model.encode(chunks)
        
        points = []
        for i, chunk in enumerate(chunks):
            # Formulate the payload data we want available alongside our vector
            payload = metadata_list[i]
            payload["text_content"] = chunk # Always store the raw text to pass to Gemma-LLM later
            
            points.append(
                PointStruct(
                    id=str(uuid.uuid4()), # Generate a unique string UUID for Qdrant
                    vector=embeddings[i].tolist(),
                    payload=payload
                )
            )
            
        print("Upserting points to Qdrant...")
        self.qdrant_client.upsert(
            collection_name=self.collection_name,
            points=points
        )
        print("Ingestion complete.")

    def search_relevant_context(self, query: str, limit=3):
        """Converts user query to a vector and performs a similarity search."""
        # Query must be encoded using the exact same embedding model
        query_vector = self.embed_model.encode(query).tolist()
        search_results = self.qdrant_client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            with_vectors=True,
            with_payload=True,
        ).points
        
        return search_results

# --- Example Usage Run ---
if __name__ == "__main__":
    # Initialize the pipeline
    kb = KnowledgeBase()



    # 2. Simulate a user querying their network docs via the Angular frontend
    user_query = "define Python?"
    print(f"\nSearching for: '{user_query}'")
    
    results = kb.search_relevant_context(user_query, limit=1)

    for hit in results:
        print(f"Extracted Context: {hit.payload}")