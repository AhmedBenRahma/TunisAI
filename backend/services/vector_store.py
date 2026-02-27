"""Vector store management using FAISS."""
from pathlib import Path
from typing import Any

import numpy as np
from faiss import IndexFlatL2, read_index, write_index
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings

from backend.core.config import settings
from backend.core.exceptions import VectorStoreError
from backend.core.logging import LoggerMixin


class VectorStoreManager(LoggerMixin):
    """Manages FAISS vector store for embeddings and similarity search."""

    def __init__(self) -> None:
        """Initialize vector store manager."""
        super().__init__()
        self.vectorstore_path = Path(settings.vectorstore_path)
        self.vectorstore_path.mkdir(parents=True, exist_ok=True)
        self.index_path = self.vectorstore_path / "faiss.index"
        self.docstore_path = self.vectorstore_path / "docstore.pkl"
        self.index_to_docstore_path = self.vectorstore_path / "index_to_docstore_id.pkl"
        self.embeddings = OpenAIEmbeddings(
            model=settings.embedding_model,
            api_key=settings.openai_api_key,
        )
        self.vectorstore: FAISS | None = None
        self.chunk_count = 0

    def build(self, documents: list[Any]) -> None:
        """Build vector store from documents.

        Args:
            documents: List of LangChain Document objects

        Raises:
            VectorStoreError: If building fails
        """
        try:
            if not documents:
                self.log_warning("Attempted to build vectorstore with empty documents")
                raise VectorStoreError("No documents provided for vectorstore build")

            self.log_info(f"Building vector store with {len(documents)} documents")

            self.vectorstore = FAISS.from_documents(
                documents,
                self.embeddings,
            )
            self.chunk_count = len(documents)

            self.save()
            self.log_info(
                "Vector store built successfully",
                documents_count=len(documents),
            )

        except Exception as e:
            self.log_error("Failed to build vector store", error=str(e))
            raise VectorStoreError(f"Vector store build failed: {str(e)}")

    def save(self) -> None:
        """Persist vector store to disk.

        Raises:
            VectorStoreError: If save fails
        """
        try:
            if self.vectorstore is None:
                raise VectorStoreError("Cannot save: vectorstore not initialized")

            self.vectorstore.save_local(str(self.vectorstore_path))
            self.log_info("Vector store saved successfully")

        except Exception as e:
            self.log_error("Failed to save vector store", error=str(e))
            raise VectorStoreError(f"Vector store save failed: {str(e)}")

    def load(self) -> bool:
        """Load vector store from disk.

        Returns:
            True if loaded successfully, False if index doesn't exist
        """
        try:
            if not self.index_path.exists():
                self.log_info("Vector store index not found on disk")
                return False

            self.vectorstore = FAISS.load_local(
                str(self.vectorstore_path),
                self.embeddings,
            )
            self.chunk_count = self.vectorstore.index.ntotal
            self.log_info(
                "Vector store loaded successfully",
                chunks_count=self.chunk_count,
            )
            return True

        except Exception as e:
            self.log_error("Failed to load vector store", error=str(e))
            return False

    def search_with_score(
        self, query: str, k: int = 5
    ) -> list[tuple[Any, float]]:
        """Search for documents similar to query.

        Args:
            query: Search query string
            k: Number of results to return

        Returns:
            List of (document, similarity_score) tuples

        Raises:
            VectorStoreError: If search fails
        """
        try:
            if self.vectorstore is None:
                raise VectorStoreError("Vector store not loaded")

            results = self.vectorstore.similarity_search_with_score(
                query, k=min(k, settings.max_retrieved_docs)
            )

            self.log_debug(
                "Vector store search completed",
                query_length=len(query),
                results_count=len(results),
            )

            return results

        except Exception as e:
            self.log_error("Vector store search failed", error=str(e))
            raise VectorStoreError(f"Search failed: {str(e)}")

    def is_loaded(self) -> bool:
        """Check if vector store is loaded.

        Returns:
            True if vectorstore is initialized
        """
        return self.vectorstore is not None

    def get_chunk_count(self) -> int:
        """Get number of chunks in vectorstore.

        Returns:
            Number of chunks indexed
        """
        return self.chunk_count
