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
            raise ValueError("Demo user not found.")

        conversation = create_conversation(
            db,
            user_id=user.id,
            title="Follow-up Result Reuse Test",
        )

        print("\n========== QUESTION 1 ==========")

        first = ask_datapilot(
            db=db,
            question="Show the top 5 products for 2026 by revenue.",
            conversation_id=conversation.id,
            user_id=user.id,
        )

        print("\nANSWER 1:")
        print(first["answer"])
        print("\nTOOL CALLS 1:")
        print(first["tool_calls"])
        print("\nTOKEN USAGE 1:")
        print(first["token_usage"])

        print("\n========== QUESTION 2 ==========")

        second = ask_datapilot(
            db=db,
            question="Which of those products generated the most gross profit?",
            conversation_id=conversation.id,
            user_id=user.id,
        )

        print("\nANSWER 2:")
        print(second["answer"])
        print("\nTOOL CALLS 2:")
        print(second["tool_calls"])
        print("\nTOKEN USAGE 2:")
        print(second["token_usage"])

        if not second["tool_calls"]:
            print("\nPOSSIBLE RESULT REUSE: No analytics tools were called.")
        else:
            print("\nANALYTICS TOOL CALLED: Inspect whether it was necessary.")

    finally:
        db.close()


if __name__ == "__main__":
    main()