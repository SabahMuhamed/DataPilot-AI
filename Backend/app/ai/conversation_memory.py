
from datetime import datetime

from sqlalchemy import select, desc
from sqlalchemy.orm import Session

from app.models.entities import User, Conversation, Message


# ---------------------------------------------------------
# CREATE CONVERSATION
# ---------------------------------------------------------

def create_conversation(
    db: Session,
    user_id: int,
    title: str = "New conversation",
):
    user = db.scalar(
        select(User).where(User.id == user_id)
    )

    if user is None:
        raise ValueError("User does not exist.")

    conversation = Conversation(
        user_id=user_id,
        title=title[:200],
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation


# ---------------------------------------------------------
# GET CONVERSATION
# ---------------------------------------------------------

def get_conversation(
    db: Session,
    conversation_id: int,
    user_id: int,
):
    return db.scalar(
        select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id,
        )
    )


# ---------------------------------------------------------
# SAVE MESSAGE
# ---------------------------------------------------------

def save_message(
    db: Session,
    conversation_id: int,
    user_id: int,
    role: str,
    content: str,
    visualizations: dict | None = None,
):
    allowed_roles = (
        "user",
        "assistant",
        "summary",
        "tool",
    )

    if role not in allowed_roles:
        raise ValueError("Invalid message role.")

    if not content or not content.strip():
        raise ValueError("Message content cannot be empty.")

    conversation = get_conversation(
        db,
        conversation_id,
        user_id,
    )

    if conversation is None:
        raise ValueError("Conversation not found.")

    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content.strip(),
        visualizations=visualizations if role == "assistant" else None,
    )

    db.add(message)

    if role == "user" and conversation.title == "New conversation":
        conversation.title = content.strip()[:200]

    conversation.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(message)

    return message


# ---------------------------------------------------------
# GET LATEST SUMMARY RECORD
# ---------------------------------------------------------

def get_latest_summary_record(
    db: Session,
    conversation_id: int,
    user_id: int,
):
    conversation = get_conversation(
        db,
        conversation_id,
        user_id,
    )

    if conversation is None:
        raise ValueError("Conversation not found.")

    return db.scalar(
        select(Message)
        .where(
            Message.conversation_id == conversation_id,
            Message.role == "summary",
        )
        .order_by(desc(Message.id))
        .limit(1)
    )


# ---------------------------------------------------------
# GET LATEST SUMMARY
# ---------------------------------------------------------

def get_latest_summary(
    db: Session,
    conversation_id: int,
    user_id: int,
):
    record = get_latest_summary_record(
        db,
        conversation_id,
        user_id,
    )

    return record.content if record else None


# ---------------------------------------------------------
# SAVE CONVERSATION SUMMARY
# ---------------------------------------------------------

def save_conversation_summary(
    db: Session,
    conversation_id: int,
    user_id: int,
    summary_text: str,
):
    return save_message(
        db=db,
        conversation_id=conversation_id,
        user_id=user_id,
        role="summary",
        content=summary_text,
    )


# ---------------------------------------------------------
# GET RECENT MESSAGES
# ---------------------------------------------------------

def get_recent_messages(
    db: Session,
    conversation_id: int,
    user_id: int,
    limit: int = 6,
):
    if not 1 <= limit <= 50:
        raise ValueError(
            "Message limit must be between 1 and 50."
        )

    conversation = get_conversation(
        db,
        conversation_id,
        user_id,
    )

    if conversation is None:
        raise ValueError("Conversation not found.")

    messages = db.scalars(
        select(Message)
        .where(
            Message.conversation_id == conversation_id,
            Message.role.in_(["user", "assistant"]),
        )
        .order_by(desc(Message.id))
        .limit(limit)
    ).all()

    messages.reverse()

    return [
        {
            "role": message.role,
            "content": message.content,
            "created_at": (
                message.created_at.isoformat()
                if message.created_at
                else None
            ),
            "visualizations": (
                message.visualizations
                if message.role == "assistant"
                else None
            ),
        }
        for message in messages
    ]


# ---------------------------------------------------------
# GET UNSUMMARIZED MESSAGES
# ---------------------------------------------------------

def get_unsummarized_messages(
    db: Session,
    conversation_id: int,
    user_id: int,
):
    """
    Return user, assistant and tool messages created
    after the latest summary.
    """

    conversation = get_conversation(
        db,
        conversation_id,
        user_id,
    )

    if conversation is None:
        raise ValueError("Conversation not found.")

    latest_summary = get_latest_summary_record(
        db,
        conversation_id,
        user_id,
    )

    query = select(Message).where(
        Message.conversation_id == conversation_id,
        Message.role.in_(["user", "assistant", "tool"]),
    )

    if latest_summary is not None:
        query = query.where(
            Message.id > latest_summary.id
        )

    messages = db.scalars(
        query.order_by(Message.id.asc())
    ).all()

    return list(messages)


# ---------------------------------------------------------
# GET COMPLETE CONVERSATION CONTEXT
# ---------------------------------------------------------

def get_conversation_context(
    db: Session,
    conversation_id: int,
    user_id: int,
    limit: int = 6,
):
    return {
        "summary": get_latest_summary(
            db,
            conversation_id,
            user_id,
        ),
        "messages": get_recent_messages(
            db,
            conversation_id,
            user_id,
            limit,
        ),
    }


# ---------------------------------------------------------
# LIST USER CONVERSATIONS
# ---------------------------------------------------------

def list_conversations(
    db: Session,
    user_id: int,
):
    return db.scalars(
        select(Conversation)
        .where(
            Conversation.user_id == user_id
        )
        .order_by(desc(Conversation.updated_at))
    ).all()


# ---------------------------------------------------------
# GET RECENT TOOL MESSAGES
# ---------------------------------------------------------

def get_recent_tool_messages(
    db: Session,
    conversation_id: int,
    user_id: int,
    limit: int = 10,
):
    """
    Retrieve recent analytics tool records for this conversation.
    Tool records are returned newest first.
    """

    if not 1 <= limit <= 50:
        raise ValueError(
            "Tool message limit must be between 1 and 50."
        )

    conversation = get_conversation(
        db,
        conversation_id,
        user_id,
    )

    if conversation is None:
        raise ValueError("Conversation not found.")

    messages = db.scalars(
        select(Message)
        .where(
            Message.conversation_id == conversation_id,
            Message.role == "tool",
        )
        .order_by(desc(Message.id))
        .limit(limit)
    ).all()

    return [
        {
            "content": message.content,
            "created_at": (
                message.created_at.isoformat()
                if message.created_at
                else None
            ),
        }
        for message in messages
    ]
