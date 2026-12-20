
from sqlalchemy import select

from app.database.connection import SessionLocal
from app.models.entities import User
from app.ai.conversation_memory import create_conversation, save_message
from app.ai.assistant import build_previous_tool_context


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
            title="Previous Tool Context Test",
        )

        # Simulate a successful analytics result.
        tool_record = {
            "tool_name": "get_top_products",
            "arguments": {
                "start_date": "2026-01-01",
                "end_date": "2026-12-20",
                "limit": 5,
                "sort_by": "revenue",
            },
            "success": True,
            "truncated": False,
            "data": {
                "results": [
                    {
                        "product": "Laptop Pro 14",
                        "revenue": 1560000,
                        "units_sold": 24,
                        "gross_profit": 240000,
                    },
                    {
                        "product": "Laptop Air 13",
                        "revenue": 1352000,
                        "units_sold": 26,
                        "gross_profit": 208000,
                    },
                ]
            },
        }

        import json

        save_message(
            db=db,
            conversation_id=conversation.id,
            user_id=user.id,
            role="tool",
            content=json.dumps(tool_record),
        )

        context, count = build_previous_tool_context(
            db=db,
            conversation_id=conversation.id,
            user_id=user.id,
        )

        print("\nRECORD COUNT:", count)
        print("\nPREVIOUS ANALYTICS CONTEXT:\n")
        print(context)

        assert count == 1
        assert "get_top_products" in context
        assert "Laptop Pro 14" in context

        print("\nPrevious tool context test PASSED.")

    finally:
        db.close()


if __name__ == "__main__":
    main()
