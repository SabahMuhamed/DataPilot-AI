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
            title="Fresh Analytics Data Test",
        )

        first = ask_datapilot(
            db=db,
            question="Show the top 5 products for 2026 by revenue.",
            conversation_id=conversation.id,
            user_id=user.id,
        )

        print("\nFIRST QUESTION TOOL CALLS:")
        print(first["tool_calls"])

        second = ask_datapilot(
            db=db,
           question="Now show the top 5 products for November 2026 by revenue.",
            conversation_id=conversation.id,
            user_id=user.id,
        )

        print("\nSECOND ANSWER:")
        print(second["answer"])

        print("\nSECOND QUESTION TOOL CALLS:")
        print(second["tool_calls"])

        print("\nSECOND QUESTION TOKEN USAGE:")
        print(second["token_usage"])

        if second["tool_calls"]:
            print("\nFresh analytics data was requested.")
        else:
            print("\nNo analytics tool was called. Inspect this result.")

    finally:
        db.close()


if __name__ == "__main__":
    main()
