"""Chat endpoint for conversational AI."""
from fastapi import APIRouter, HTTPException, status

from backend.core.logging import get_logger
from backend.models.request import ChatRequest
from backend.models.response import ChatResponse

logger = get_logger(__name__)
router = APIRouter()


@router.post("/api/chat", response_model=ChatResponse, status_code=status.HTTP_200_OK)
async def chat(
    request: ChatRequest,
    rag_pipeline = None,
) -> ChatResponse:
    """Chat endpoint for conversational queries.
    
    Args:
        request: ChatRequest with user message
        rag_pipeline: Injected RAG pipeline
        
    Returns:
        ChatResponse with answer and sources
        
    Raises:
        HTTPException: If RAG pipeline fails
    """
    try:
        if not rag_pipeline:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="RAG pipeline not initialized",
            )
        
        logger.info(
            "Processing chat request",
            message_length=len(request.message),
            session_id=request.session_id,
        )
        
        # Process through RAG pipeline
        response = rag_pipeline.query(request.message)
        
        # Update session ID
        response.session_id = request.session_id
        
        logger.info(
            "Chat request processed successfully",
            sources_count=len(response.sources),
            confidence=response.confidence,
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Chat endpoint error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process chat request",
        )
