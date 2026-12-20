
from sqlalchemy import select

from app.database.connection import SessionLocal
from app.models.entities import User

from app.ai.conversation_memory import (
    create_conversation,
    save_message,
    get_latest_summary,
    get_recent_messages,
)

from app.ai.assistant import summarize_conversation_if_needed


def main():

    db = SessionLocal()

    try:
        user = db.scalar(
            select(User).where(
                User.email == "demo@datapilot.local"
            )
        )

        if user is None:
            raise ValueError("Demo user not found.")

        conversation = create_conversation(
            db,
            user.id,
            "Memory Summary Test",
        )

        print("Conversation ID:", conversation.id)

        # Add 14 messages to trigger summarization.
        for index in range(7):

            save_message(
                db,
                conversation.id,
                user.id,
                "user",
                (
                    f"Question {index + 1}: "
                    "Show sales performance for 2026."
                ),
            )

            save_message(
                db,
                conversation.id,
                user.id,
                "assistant",
                (
                    f"Response {index + 1}: "
                    "The Bengaluru Branch had strong sales performance."
                ),
            )

        print("\nRunning summarization...")

        summarize_conversation_if_needed(
            db,
            conversation.id,
            user.id,
        )

        summary = get_latest_summary(
            db,
            conversation.id,
            user.id,
        )

        print("\nSAVED SUMMARY:")
        print(summary or "No summary generated.")

        history = get_recent_messages(
            db,
            conversation.id,
            user.id,
            limit=6,
        )

        print("\nRECENT MESSAGES:", len(history))

        for message in history:
            print(message["role"].upper(), ":", message["content"])

        assert summary, "Summary was not saved."
        assert len(history) == 6, "Expected six recent messages."

        print("\nMemory summary test passed.")

    finally:
        db.close()


if __name__ == "__main__":
    main()
