"""
Chat Router - handles chat messages and RAG queries.
"""

import json
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db, Conversation, Message, QueryLog
from app.models import ChatRequest, ChatResponse
from app.rag_pipeline import rag_query
from app.auto_title_generator import generate_title

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """Process a chat message through the RAG pipeline."""

    # Verify conversation exists
    conversation = db.query(Conversation).filter(Conversation.id == request.conversation_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # Store user message
    user_msg = Message(
        conversation_id=request.conversation_id,
        role="user",
        content=request.message,
    )
    db.add(user_msg)
    db.commit()

    # Build conversation history (last 6 messages for context)
    recent_messages = (
        db.query(Message)
        .filter(Message.conversation_id == request.conversation_id)
        .order_by(Message.timestamp.desc())
        .limit(6)
        .all()
    )
    recent_messages.reverse()
    history_parts = []
    for m in recent_messages[:-1]:  # Exclude the just-added user message
        history_parts.append(f"{m.role}: {m.content}")
    conversation_history = "\n".join(history_parts)

    # Run RAG pipeline
    result = await rag_query(request.message, conversation_history)

    # Store assistant message
    sources_json = json.dumps([s.model_dump() for s in result["sources"]])
    images_json = json.dumps(result["image_paths"])
    assistant_msg = Message(
        conversation_id=request.conversation_id,
        role="assistant",
        content=result["response"],
        sources=sources_json,
        image_paths=images_json,
    )
    db.add(assistant_msg)

    # Log the query
    query_log = QueryLog(
        conversation_id=request.conversation_id,
        user_query=request.message,
        retrieved_documents=json.dumps(result["retrieved_documents"]),
        retrieval_scores=json.dumps(result["retrieval_scores"]),
        response_time_ms=result["response_time_ms"],
    )
    db.add(query_log)

    # Auto-generate title if this is the first message
    message_count = (
        db.query(Message)
        .filter(Message.conversation_id == request.conversation_id, Message.role == "user")
        .count()
    )
    if message_count == 1:
        try:
            title = await generate_title(request.message)
            conversation.title = title
        except Exception:
            conversation.title = request.message[:50]

    conversation.updated_at = datetime.now(timezone.utc)
    db.commit()

    return ChatResponse(
        response=result["response"],
        sources=result["sources"],
        image_paths=result["image_paths"],
        conversation_id=request.conversation_id,
    )
