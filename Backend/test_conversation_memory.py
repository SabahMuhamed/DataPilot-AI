
from sqlalchemy import select

from app.database.connection import SessionLocal

from app.models.entities import User

from app.ai.conversation_memory import (
    create_conversation,
    save_message,
    get_recent_messages,
    list_conversations,
)


def main():

    db = SessionLocal()

    try:
        # Create or reuse a test user.
        user = db.scalar(
            select(User).where(
                User.email == "demo@datapilot.local"
            )
        )

        if user is None:
            user = User(
                name="DataPilot Demo",
                email="demo@datapilot.local",
                password_hash="temporary-demo-only",
                is_active=True,
            )

            db.add(user)
            db.commit()
            db.refresh(user)

        print("Test user ID:", user.id)

        # Create a conversation.
        conversation = create_conversation(
            db,
            user_id=user.id,
        )

        print("\nConversation created:", conversation.id)

        # Save user question.
        save_message(
            db,
            conversation.id,
            user.id,
            "user",
            "Show total sales for 2026.",
        )

        # Save assistant response.
        save_message(
            db,
            conversation.id,
            user.id,
            "assistant",
            "Total revenue was ₹68.34 lakh.",
        )

        # Save follow-up question.
        save_message(
            db,
            conversation.id,
            user.id,
            "user",
            "Which outlet performed best?",
        )

        # Retrieve conversation history.
        print("\nCONVERSATION HISTORY:")

        history = get_recent_messages(
            db,
            conversation.id,
            user.id,
            limit=10,
        )

        for message in history:
            print(f"\n{message['role'].upper()}:")
            print(message["content"])

        # List conversations.
        print("\nTOTAL CONVERSATIONS:")

        conversations = list_conversations(
            db,
            user.id,
        )

        print(len(conversations))

        print("\nConversation memory test completed.")

    finally:
        db.close()


if __name__ == "__main__":
    main()
