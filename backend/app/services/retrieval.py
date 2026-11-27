import logging
from typing import List, Dict, Any, Optional
from pinecone import Pinecone
from app.core.config import settings
from app.services.llm import get_embeddings

logger = logging.getLogger(__name__)

class RetrievalService:
    def __init__(self):
        self._embeddings = None
        self._pc = None
        self._index = None

    @property
    def embeddings(self):
        if self._embeddings is None:
            self._embeddings = get_embeddings()
        return self._embeddings

    @property
    def pc(self):
        if self._pc is None:
            self._pc = Pinecone(api_key=settings.PINECONE_API_KEY)
        return self._pc

    @property
    def index(self):
        if self._index is None:
            self._index = self.pc.Index(settings.PINECONE_INDEX_NAME)
        return self._index

    def query_topic_chunks(
        self,
        topic_id: Optional[int],
        query: str,
        top_k: int = 4
    ) -> List[Dict[str, Any]]:
        """
        Retrieves top-k relevant chunks from Pinecone.
        If topic_id is provided, filters to that topic; otherwise performs global semantic search.
        """
        try:
            query_vector = self.embeddings.embed_query(query)
            query_kwargs: Dict[str, Any] = {
                "vector": query_vector,
                "top_k": top_k,
                "include_metadata": True
            }
            if topic_id:
                query_kwargs["filter"] = {"topic_id": {"$eq": topic_id}}

            response = self.index.query(**query_kwargs)

            results = []
            for match in response.matches:
                metadata = match.metadata or {}
                chunk_data = {
                    "id": match.id,
                    "score": float(match.score),
                    "text": metadata.get("text", ""),
                    "topic_id": metadata.get("topic_id"),
                    "subject": metadata.get("subject", "Computer Science"),
                    "source_type": metadata.get("source_type", "pdf"),
                    "source_url_or_filename": metadata.get("source_url_or_filename", "University Syllabus")
                }
                results.append(chunk_data)
                logger.info(
                    f"[Retrieval] Chunk {match.id} (topic_id={topic_id}) similarity score: {match.score:.4f} | source: {chunk_data['source_url_or_filename']}"
                )

            return results
        except Exception as e:
            logger.error(f"[Retrieval] Error querying Pinecone index: {e}")
            return []

    def query_uploaded_doc_chunks(
        self,
        filename: str,
        query: str,
        top_k: int = 4,
        student_id: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieves top-k relevant chunks filtered strictly to a student's uploaded document.
        """
        try:
            query_vector = self.embeddings.embed_query(query)
            filter_kwargs: Dict[str, Any] = {
                "source_type": {"$eq": "uploaded_pdf"},
                "filename": {"$eq": filename}
            }
            if student_id:
                filter_kwargs["student_id"] = {"$eq": student_id}

            response = self.index.query(
                vector=query_vector,
                top_k=top_k,
                include_metadata=True,
                filter=filter_kwargs
            )

            results = []
            for match in response.matches:
                metadata = match.metadata or {}
                chunk_data = {
                    "id": match.id,
                    "score": float(match.score),
                    "text": metadata.get("text", ""),
                    "page": metadata.get("page", 1),
                    "filename": metadata.get("filename", filename),
                    "source_type": "uploaded_pdf",
                    "source_url_or_filename": metadata.get(
                        "source_url_or_filename",
                        f"{filename} (Page {metadata.get('page', 1)})"
                    )
                }
                results.append(chunk_data)
                logger.info(
                    f"[Retrieval] Uploaded Doc Chunk {match.id} (file={filename}, page={chunk_data['page']}) similarity score: {match.score:.4f}"
                )

            return results
        except Exception as e:
            logger.error(f"[Retrieval] Error querying uploaded doc '{filename}' from Pinecone: {e}")
            return []

    def upsert_document_chunks(
        self,
        chunks: List[Dict[str, Any]],
        batch_size: int = 5
    ) -> int:
        """
        Embeds and upserts custom document chunks into Pinecone.
        Each chunk item should have:
          - id: str
          - text: str
          - metadata: dict (with source_type, filename, page, student_id, etc.)
        """
        if not chunks:
            return 0

        total_upserted = 0
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            texts = [c["text"] for c in batch]
            try:
                embeddings = self.embeddings.embed_documents(texts)
                vectors = []
                for chunk, emb in zip(batch, embeddings):
                    vectors.append({
                        "id": chunk["id"],
                        "values": emb,
                        "metadata": chunk["metadata"]
                    })
                if vectors:
                    self.index.upsert(vectors=vectors)
                    total_upserted += len(vectors)
            except Exception as e:
                logger.error(f"[Retrieval] Error embedding/upserting batch {i}: {e}")
                raise e

        return total_upserted

    def delete_uploaded_doc(self, filename: str, student_id: Optional[int] = None) -> bool:
        """Deletes all chunks associated with a specific uploaded document from Pinecone."""
        try:
            filter_kwargs: Dict[str, Any] = {
                "source_type": {"$eq": "uploaded_pdf"},
                "filename": {"$eq": filename}
            }
            if student_id:
                filter_kwargs["student_id"] = {"$eq": student_id}
            self.index.delete(filter=filter_kwargs)
            logger.info(f"[Retrieval] Deleted vectors for file '{filename}' from Pinecone.")
            return True
        except Exception as e:
            logger.warning(f"[Retrieval] Could not delete vectors for {filename}: {e}")
            return False

    def get_index_stats(self) -> Dict[str, Any]:
        """Returns live Pinecone index health & vector telemetry."""
        try:
            stats = self.index.describe_index_stats()
            return {
                "status": "connected",
                "index_name": settings.PINECONE_INDEX_NAME,
                "dimension": stats.dimension,
                "total_vector_count": stats.total_vector_count,
                "metric": stats.metric,
                "embedding_model": settings.EMBEDDING_MODEL,
                "provider": settings.EMBEDDING_PROVIDER
            }
        except Exception as e:
            logger.warning(f"[Retrieval] Could not fetch Pinecone stats: {e}")
            return {
                "status": "degraded_fallback",
                "index_name": settings.PINECONE_INDEX_NAME,
                "error": str(e),
                "embedding_model": settings.EMBEDDING_MODEL
            }

retrieval_service = RetrievalService()
