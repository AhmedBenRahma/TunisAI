"""Knowledge base ingestion pipeline."""
import hashlib
from pathlib import Path

from langchain.text_splitter import MarkdownTextSplitter
from langchain_core.documents import Document

from backend.core.config import settings
from backend.core.exceptions import IngestionError
from backend.core.logging import LoggerMixin
from backend.services.vector_store import VectorStoreManager


class KnowledgeBaseIngestion(LoggerMixin):
    """Handles ingestion of markdown documents into vector store."""

    def __init__(self, vectorstore_manager: VectorStoreManager) -> None:
        """Initialize ingestion pipeline.

        Args:
            vectorstore_manager: Vector store manager instance
        """
        super().__init__()
        self.vectorstore_manager = vectorstore_manager
        self.knowledge_base_path = Path(settings.knowledge_base_path)

    def ingest(self) -> int:
        """Ingest all markdown files from knowledge base.

        Returns:
            Number of chunks successfully ingested

        Raises:
            IngestionError: If ingestion fails
        """
        try:
            if not self.knowledge_base_path.exists():
                self.log_error("Knowledge base path does not exist")
                raise IngestionError(
                    f"Knowledge base path not found: {self.knowledge_base_path}"
                )

            markdown_files = list(self.knowledge_base_path.glob("*.md"))

            if not markdown_files:
                self.log_warning("No markdown files found in knowledge base")
                raise IngestionError("No markdown files found in knowledge base")

            self.log_info(f"Found {len(markdown_files)} markdown files")

            # Load and chunk all documents
            all_documents = []
            seen_hashes = set()

            for file_path in markdown_files:
                self.log_info(f"Processing file: {file_path.name}")

                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()

                # Split markdown into chunks
                documents = self._chunk_document(content, file_path.name)

                # Deduplicate by content hash
                for doc in documents:
                    content_hash = hashlib.md5(doc.page_content.encode()).hexdigest()

                    if content_hash not in seen_hashes:
                        seen_hashes.add(content_hash)
                        all_documents.append(doc)

            if not all_documents:
                raise IngestionError("No documents created after chunking")

            self.log_info(
                "Building vector store",
                total_chunks=len(all_documents),
                unique_chunks=len(all_documents),
            )

            # Build vector store
            self.vectorstore_manager.build(all_documents)

            self.log_info(
                "Knowledge base ingestion completed",
                total_chunks=len(all_documents),
            )

            return len(all_documents)

        except IngestionError:
            raise
        except Exception as e:
            self.log_error("Knowledge base ingestion failed", error=str(e))
            raise IngestionError(f"Ingestion failed: {str(e)}")

    def _chunk_document(self, content: str, source_name: str) -> list[Document]:
        """Chunk a document using MarkdownTextSplitter.

        Args:
            content: Document content
            source_name: Name of source file

        Returns:
            List of chunked documents with metadata
        """
        splitter = MarkdownTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
        )

        chunks = splitter.split_text(content)

        documents = []
        for i, chunk in enumerate(chunks):
            # Extract destination name from content (first heading)
            destination = self._extract_destination(chunk)

            # Determine category from filename
            category = self._get_category(source_name)

            doc = Document(
                page_content=chunk,
                metadata={
                    "source_file": source_name,
                    "destination_name": destination,
                    "category": category,
                    "chunk_index": i,
                },
            )

            documents.append(doc)

        self.log_debug(
            "Document chunked",
            source=source_name,
            chunk_count=len(chunks),
        )

        return documents

    def _extract_destination(self, text: str) -> str:
        """Extract destination name from text.

        Args:
            text: Text content

        Returns:
            Destination name or 'Unknown'
        """
        lines = text.split("\n")
        for line in lines:
            if line.startswith("#"):
                return line.replace("#", "").strip()

        return "Unknown"

    def _get_category(self, filename: str) -> str:
        """Determine category from filename.

        Args:
            filename: Source filename

        Returns:
            Category name
        """
        mapping = {
            "destinations": "destinations",
            "heritage": "heritage",
            "eco": "eco",
            "health": "health",
        }

        for key, value in mapping.items():
            if key in filename.lower():
                return value

        return "general"
