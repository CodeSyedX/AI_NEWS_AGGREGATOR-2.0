import os

import chromadb

from google import genai

from chromadb.api.types import EmbeddingFunction, Documents, Embeddings
# --- NEW: Define a robust, custom embedding bridge for Gemini ---
# --- NEW: Define a robust, custom embedding bridge for Gemini ---
class GeminiEmbeddingBridge(EmbeddingFunction):
    def __init__(self):
        # Automatically reads GEMINI_API_KEY from your environment/.env file
        self.client = genai.Client()
        # --- FIXED: Use the universally supported native endpoint model identifier ---
        self.model_name = "gemini-embedding-2" 

    def __call__(self, input: Documents) -> Embeddings:
        """Invoked automatically by ChromaDB during upserts and queries."""
        try:
            # If input is a single string, wrap it in a list for consistent batch handling
            contents = [input] if isinstance(input, str) else input
            
            response = self.client.models.embed_content(
                model=self.model_name,
                contents=contents
            )
            
            # Map out the values from the returned embedding list
            return [e.values for e in response.embeddings]
            
        except Exception as e:
            print(f"❌ Gemini Cloud Embedding generation failed: {e}")
            raise e
class RAGMatrix:
    def __init__(self):
        # Initialize a persistent local vector store inside your app directory
        db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "chroma_db")
        self.chroma_client = chromadb.PersistentClient(path=db_path)
        
        # Instantiate our direct API bridge function
        self.embedding_function = GeminiEmbeddingBridge()
        
        # --- SAFELY HANDLE CONFIGURATION MISMATCH CONFLICTS ---
        try:
            self.collection = self.chroma_client.get_or_create_collection(
                name="tech_news_vectors",
                embedding_function=self.embedding_function
            )
        except ValueError as e:
            if "Embedding function conflict" in str(e):
                print("🔄 Resetting database schema to use custom Gemini embedding bridge...")
                try:
                    self.chroma_client.delete_collection("tech_news_vectors")
                except Exception:
                    pass
                self.collection = self.chroma_client.get_or_create_collection(
                    name="tech_news_vectors",
                    embedding_function=self.embedding_function
                )
            else:
                raise e

    def add_articles_to_vector_store(self, articles: list):
        """
        Takes raw news items, parses their textual contents, sends them to the
        Gemini Embeddings API, and upserts them into the vector store.
        """
        if not articles:
            return

        documents = []
        metadatas = []
        ids = []

        for idx, art in enumerate(articles):
            content = f"Title: {art.get('title', '')}\nDescription: {art.get('description', '')}"
            url = art.get('url', f"internal_id_{idx}")
            
            documents.append(content)
            metadatas.append({
                "source": art.get("source_platform", "Web Scraping"),
                "url": url,
                "title": art.get("title", "Tech Update")
            })
            ids.append(url)

        self.collection.upsert(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )

    def retrieve_relevant_context(self, target_field: str, limit: int = 5) -> str:
        """
        Performs a cloud-computed semantic vector search matching the candidate's 
        career track against the vector index.
        """
        if self.collection.count() == 0:
            return ""

        results = self.collection.query(
            query_texts=[f"Advanced tools, upskilling tutorials, frameworks, and innovations relevant to an engineering professional working in {target_field}"],
            n_results=min(limit, self.collection.count())
        )

        context_blocks = []
        if results and 'documents' in results and results['documents']:
            for doc, meta in zip(results['documents'][0], results['metadatas'][0]):
                context_blocks.append(f"Source: {meta.get('source')}\nLink: {meta.get('url')}\n{doc}\n---")
                
        return "\n".join(context_blocks)

    def clear_old_vectors(self):
        """Resets the vector pool index to prevent outdated cache noise over time."""
        try:
            self.chroma_client.delete_collection("tech_news_vectors")
            self.collection = self.chroma_client.get_or_create_collection(
                name="tech_news_vectors",
                embedding_function=self.embedding_function
            )
        except Exception:
            pass