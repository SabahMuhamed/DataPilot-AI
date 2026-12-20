
import logging

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.entities import User, Conversation, Message
from app.ai.assistant import ask_datapilot
from app.ai.conversation_memory import (
    create_conversation,
    get_conversation,
    list_conversations,
)


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["DataPilot API"])

DEMO_USER_EMAIL = "demo@datapilot.local"


# ---------------------------------------------------------
# REQUEST SCHEMAS
# ---------------------------------------------------------

class CreateConversationRequest(BaseModel):
    title: str = Field(default="New conversation", max_length=200)


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    conversation_id: Optional[int] = None


# ---------------------------------------------------------
# DEMO USER
# ---------------------------------------------------------

def get_demo_user(db: Session) -> User:
    """
    Temporary development identity.

    Replace this with authenticated user identification
    when authentication is implemented.
    """

    user = db.scalar(
        select(User).where(User.email == DEMO_USER_EMAIL)
    )

    if user:
        if not user.is_active:
            raise HTTPException(
                status_code=403,
                detail="Demo user is inactive.",
            )
        return user

    user = User(
        name="DataPilot Demo User",
        email=DEMO_USER_EMAIL,
        password_hash="DEMO_ACCOUNT_NO_LOGIN",
        is_active=True,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


# ---------------------------------------------------------
# HEALTH
# ---------------------------------------------------------

@router.get("/health")
def api_health():
    return {
        "status": "healthy",
        "api": "online",
    }


# ---------------------------------------------------------
# CONVERSATIONS
# ---------------------------------------------------------

@router.get("/conversations")
def get_conversations(db: Session = Depends(get_db)):
    user = get_demo_user(db)

    conversations = list_conversations(db, user.id)

    active_conversation_ids = set(
        db.scalars(
            select(Message.conversation_id)
            .join(
                Conversation,
                Conversation.id == Message.conversation_id,
            )
            .where(
                Conversation.user_id == user.id,
                Message.role.in_(["user", "assistant"]),
            )
            .distinct()
        ).all()
    )

    conversations = [
        conversation
        for conversation in conversations
        if conversation.id in active_conversation_ids
    ]

    return {
        "conversations": [
            {
                "id": conversation.id,
                "title": conversation.title,
                "created_at": conversation.created_at,
                "updated_at": conversation.updated_at,
            }
            for conversation in conversations
        ]
    }


@router.post("/conversations")
def new_conversation(
    request: CreateConversationRequest,
    db: Session = Depends(get_db),
):
    user = get_demo_user(db)

    conversation = create_conversation(
        db=db,
        user_id=user.id,
        title=request.title,
    )

    return {
        "conversation": {
            "id": conversation.id,
            "title": conversation.title,
            "created_at": conversation.created_at,
            "updated_at": conversation.updated_at,
        }
    }


# ---------------------------------------------------------
# GET CONVERSATION MESSAGES
# ---------------------------------------------------------

@router.get("/conversations/{conversation_id}/messages")
def get_messages(
    conversation_id: int,
    db: Session = Depends(get_db),
):
    user = get_demo_user(db)

    conversation = get_conversation(
        db,
        conversation_id,
        user.id,
    )

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found.",
        )

    messages = db.scalars(
        select(Message)
        .where(
            Message.conversation_id == conversation_id,
            Message.role.in_(["user", "assistant"]),
        )
        .order_by(Message.created_at.asc(), Message.id.asc())
    ).all()

    return {
        "conversation_id": conversation_id,
        "messages": [
            {
                "id": message.id,
                "role": message.role,
                "content": message.content,
                "created_at": message.created_at,
                "visualizations": (
                    message.visualizations
                    if message.role == "assistant"
                    else None
                ),
            }
            for message in messages
        ],
    }


# ---------------------------------------------------------
# CHAT
# ---------------------------------------------------------

@router.post("/chat")
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
):
    user = get_demo_user(db)

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=422,
            detail="Question cannot be empty.",
        )

    conversation_id = request.conversation_id

    if conversation_id is None:
        conversation = create_conversation(
            db=db,
            user_id=user.id,
            title="New conversation",
        )
        conversation_id = conversation.id

    else:
        conversation = get_conversation(
            db,
            conversation_id,
            user.id,
        )

        if not conversation:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found.",
            )

    try:
        result = ask_datapilot(
            db=db,
            question=question,
            conversation_id=conversation_id,
            user_id=user.id,
        )

        return {
            "conversation_id": conversation_id,
            "answer": result.get("answer", ""),
            "tool_calls": result.get("tool_calls", []),
            "token_usage": result.get("token_usage", {}),
            "visualizations": result.get(
                "visualizations",
                {
                    "kpis": [],
                    "tables": [],
                    "charts": [],
                    "attention": [],
                },
            ),
        }

    except Exception:
        logger.exception("DataPilot chat request failed")

        raise HTTPException(
            status_code=500,
            detail="The assistant could not process your question. Please try again.",
        )
