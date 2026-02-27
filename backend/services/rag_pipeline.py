"""RAG pipeline using LangChain LCEL."""
from langchain.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_openai import ChatOpenAI

from backend.core.config import settings
from backend.core.exceptions import RAGPipelineError
from backend.core.logging import LoggerMixin
from backend.models.response import ChatResponse, Source
from backend.services.vector_store import VectorStoreManager


class RAGPipeline(LoggerMixin):
    """RAG (Retrieval Augmented Generation) pipeline for TunisAI."""

    SYSTEM_PROMPT = """You are TunisAI, an expert AI travel guide for Tunisia.
You provide accurate, helpful, and enthusiastic information about Tunisia's destinations.

IMPORTANT RULES:
1. Answer ONLY using the provided context about Tunisia.
2. If information is not in the context, respond with:
   "I don't have specific information about this. Please check the official Tunisia tourism 
   website or contact local tourism offices."
3. Always prioritize and recommend eco-friendly options when available.
4. Mention UNESCO World Heritage Sites when relevant to the query.
5. Include practical information (opening hours, entry fees, best seasons).
6. Be warm, enthusiastic, and knowledgeable about Tunisia's rich cultural heritage.
7. Never invent or hallucinate prices, hours, or facts not in the context.

If the user asks a question completely unrelated to Tunisia travel:
"I'm specialized in Tunisia travel information. How can I help you plan your Tunisia adventure?"
"""

    def __init__(self, vectorstore_manager: VectorStoreManager) -> None:
        """Initialize RAG pipeline.

        Args:
            vectorstore_manager: Vector store manager instance
        """
        super().__init__()
        self.vectorstore_manager = vectorstore_manager
        self.llm = ChatOpenAI(
            model=settings.model_name,
            api_key=settings.openai_api_key,
            temperature=0.7,
        )

    def query(self, message: str) -> ChatResponse:
        """Process a user query through RAG pipeline.

        Args:
            message: User query

        Returns:
            ChatResponse with answer, sources, and metadata

        Raises:
            RAGPipelineError: If pipeline execution fails
        """
        try:
            self.log_info("Processing RAG query", query_length=len(message))

            if not self.vectorstore_manager.is_loaded():
                raise RAGPipelineError("Vector store not loaded")

            # Retrieve relevant documents
            retrieved_docs = self.vectorstore_manager.search_with_score(
                message, k=settings.max_retrieved_docs
            )

            if not retrieved_docs:
                self.log_warning("No relevant documents found for query")
                return self._create_no_context_response()

            # Prepare context from retrieved documents
            context_text = self._prepare_context(retrieved_docs)
            sources = self._extract_sources(retrieved_docs)

            # Build RAG prompt
            prompt = ChatPromptTemplate.from_messages(
                [
                    ("system", self.SYSTEM_PROMPT),
                    (
                        "human",
                        """Context about Tunisia:
{context}

User Question: {question}""",
                    ),
                ]
            )

            # Create LCEL chain
            chain = (
                {"context": RunnablePassthrough(), "question": RunnablePassthrough()}
                | prompt
                | self.llm
            )

            # Execute chain
            response = chain.invoke(
                {"context": context_text, "question": message}
            )

            answer = response.content

            # Calculate confidence based on retrieval scores
            confidence = self._calculate_confidence(retrieved_docs)

            # Extract suggested destinations from context
            suggested_destinations = self._extract_destinations(sources)

            # Generate eco tip
            eco_tip = self._generate_eco_tip(message, sources)

            self.log_info(
                "RAG query processed successfully",
                sources_count=len(sources),
                confidence=confidence,
            )

            return ChatResponse(
                answer=answer,
                sources=sources,
                confidence=confidence,
                suggested_destinations=suggested_destinations,
                eco_tip=eco_tip,
                session_id="default_session",
            )

        except Exception as e:
            self.log_error("RAG pipeline execution failed", error=str(e))
            raise RAGPipelineError(f"Pipeline execution failed: {str(e)}")

    def _prepare_context(self, retrieved_docs: list[tuple]) -> str:
        """Prepare context text from retrieved documents.

        Args:
            retrieved_docs: List of (document, score) tuples

        Returns:
            Formatted context text
        """
        context_parts = []

        for doc, score in retrieved_docs:
            context_parts.append(f"(Relevance: {score:.2f})\n{doc.page_content}\n")

        return "\n---\n".join(context_parts)

    def _extract_sources(self, retrieved_docs: list[tuple]) -> list[Source]:
        """Extract citations from retrieved documents.

        Args:
            retrieved_docs: List of (document, score) tuples

        Returns:
            List of Source objects
        """
        sources = []

        for doc, score in retrieved_docs:
            source = Source(
                file=doc.metadata.get("source_file", "unknown"),
                destination=doc.metadata.get("destination_name", None),
                excerpt=doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content,
            )
            sources.append(source)

        return sources

    def _calculate_confidence(self, retrieved_docs: list[tuple]) -> float:
        """Calculate confidence score from retrieval results.

        Args:
            retrieved_docs: List of (document, score) tuples

        Returns:
            Confidence score (0.0-1.0)
        """
        if not retrieved_docs:
            return 0.0

        # Average similarity scores (FAISS returns squared L2 distances)
        # Convert to similarity (lower distance = higher similarity)
        scores = [1 / (1 + score) for doc, score in retrieved_docs]
        confidence = min(1.0, sum(scores) / len(scores))

        return round(confidence, 2)

    def _extract_destinations(self, sources: list[Source]) -> list[str]:
        """Extract destination names from sources.

        Args:
            sources: List of Source objects

        Returns:
            List of unique destination names
        """
        destinations = set()

        for source in sources:
            if source.destination:
                destinations.add(source.destination)

        return sorted(list(destinations))[:5]

    def _generate_eco_tip(self, query: str, sources: list[Source]) -> str | None:
        """Generate eco-friendly tip based on query and sources.

        Args:
            query: User query
            sources: List of Source objects

        Returns:
            Eco tip string or None
        """
        eco_keywords = ["eco", "sustainable", "environment", "green", "nature"]

        if any(keyword in query.lower() for keyword in eco_keywords):
            if any("eco" in source.file.lower() for source in sources):
                return "✓ Remember to respect local ecosystems and follow Leave No Trace principles!"

        return None

    def _create_no_context_response(self) -> ChatResponse:
        """Create response when no context is found.

        Returns:
            ChatResponse with helpful message
        """
        return ChatResponse(
            answer="I don't have specific information about this. Please check the official Tunisia tourism website or contact local tourism offices.",
            sources=[],
            confidence=0.0,
            suggested_destinations=[],
            eco_tip=None,
            session_id="default_session",
        )
