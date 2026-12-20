
from sqlalchemy import select

from app.database.connection import SessionLocal
from app.models.entities import User

from app.ai.conversation_memory import create_conversation
from app.ai.assistant import ask_datapilot


def main():

    db = SessionLocal()

    try:
        user = db.scalar(
            select(User).where(
                User.email == "demo@datapilot.local"
            )
        )

        if user is None:
            raise ValueError(
                "Demo user not found. Run test_conversation_memory.py first."
            )

        conversation = create_conversation(
            db,
            user_id=user.id,
            title="Gemini Memory Test",
        )

        print("Conversation ID:", conversation.id)

        questions = [
            "Show total sales for 2026.",
            "Which outlet performed best?",
            "How much revenue did that outlet generate?",
        ]

        for question in questions:

            print("\n" + "=" * 60)
            print("USER:", question)

            result = ask_datapilot(
                db=db,
                question=question,
                conversation_id=conversation.id,
                user_id=user.id,
            )

            print("\nDATAPILOT:", result["answer"])

            print("\nTOOL CALLS:", result["tool_calls"])

        print("\nGemini conversation memory test completed.")

    finally:
        db.close()


if __name__ == "__main__":
    main()
