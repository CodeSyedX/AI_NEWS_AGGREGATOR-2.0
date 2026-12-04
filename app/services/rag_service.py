import logging
import os

import chromadb
from chromadb.api.types import Documents, EmbeddingFunction, Embeddings
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)


class GeminiEmbeddingBridge(EmbeddingFunction):
    """Embeds text with Gemini; called by ChromaDB for queries and by RAGMatrix for upserts."""

    # Max texts per embed_content request (API batch limit).
    BATCH_SIZE = 100

    def __init__(self):
        # Automatically reads GEMINI_API_KEY from your environment/.env file
        self.client = genai.Client()
        self.model_name = "gemini-embedding-2"

    def __call__(self, input: Documents) -> Embeddings:
        """Return exactly one embedding per input text, in order."""
        texts = [input] if isinstance(input, str) else list(input)
        embeddings: Embeddings = []
        for start in range(0, len(texts), self.BATCH_SIZE):
            batch = texts[start:start + self.BATCH_SIZE]
            # Each text must be its own Content. gemini-embedding-2 treats a plain list of
            # strings as the parts of ONE input and returns a single combined embedding,
            # which made ChromaDB fail with "Inconsistent number of IDs, embeddings, documents...".
            response = self.client.models.embed_content(
                model=self.model_name,
                contents=[types.Content(parts=[types.Part(text=t)]) for t in batch],
            )
            vectors = [e.values for e in (response.embeddings or [])]
            if len(vectors) != len(batch):
                raise ValueError(
                    f"Gemini returned {len(vectors)} embeddings for {len(batch)} texts "
                    f"(model {self.model_name}); refusing to misalign vectors and documents."
                )
            embeddings.extend(vectors)
        return embeddings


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

    def add_articles_to_vector_store(self, articles: list) -> int:
        """
        Embeds news items with Gemini and upserts them into the vector store.
        Articles without a URL (the ID) or without any text are skipped, as are repeated URLs
        within the batch. Returns the number of articles stored.
        """
        if not articles:
            return 0

        ids: list[str] = []
        documents: list[str] = []
        metadatas: list[dict] = []
        seen_ids: set[str] = set()
        dropped = {"missing_id": 0, "empty_text": 0, "duplicate_id": 0, "missing_embedding": 0}

        for art in articles:
            # `or ''` also covers keys that are present but None.
            url = (art.get("url") or "").strip()
            title = (art.get("title") or "").strip()
            description = (art.get("description") or "").strip()

            if not url:
                dropped["missing_id"] += 1
                continue
            if not title and not description:
                dropped["empty_text"] += 1
                continue
            if url in seen_ids:
                # Same ID twice in one upsert batch is ambiguous; keep the first occurrence.
                dropped["duplicate_id"] += 1
                continue
            seen_ids.add(url)

            ids.append(url)
            documents.append(f"Title: {title}\nDescription: {description}")
            # Chroma metadata values must be str/int/float/bool: never None.
            metadatas.append({
                "source": (art.get("source_platform") or "Web").strip() or "Web",
                "url": url,
                "title": title or "Tech Update",
            })

        if not ids:
            logger.warning(f"No storable articles out of {len(articles)} (dropped: {dropped}).")
            return 0

        # Embed explicitly (instead of letting Chroma do it inside upsert) so the counts can be
        # checked and any article whose embedding came back empty can be dropped first.
        embeddings = self.embedding_function(documents)
        keep = [i for i, vector in enumerate(embeddings) if vector is not None and len(vector) > 0]
        dropped["missing_embedding"] = len(ids) - len(keep)
        if dropped["missing_embedding"]:
            ids = [ids[i] for i in keep]
            documents = [documents[i] for i in keep]
            metadatas = [metadatas[i] for i in keep]
            embeddings = [embeddings[i] for i in keep]

        assert len(ids) == len(embeddings) == len(documents) == len(metadatas), (
            f"Vector store batch misaligned: {len(ids)} ids, {len(embeddings)} embeddings, "
            f"{len(documents)} documents, {len(metadatas)} metadatas"
        )

        total_dropped = sum(dropped.values())
        if total_dropped:
            logger.warning(
                f"Skipped {total_dropped} of {len(articles)} articles before vector upsert: "
                + ", ".join(f"{reason}={n}" for reason, n in dropped.items() if n)
            )

        if not ids:
            return 0

        self.collection.upsert(ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas)
        return len(ids)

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
