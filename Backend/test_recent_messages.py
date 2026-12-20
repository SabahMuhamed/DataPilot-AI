
from sqlalchemy import select

from app.database.connection import SessionLocal
from app.models.entities import User
from app.ai.conversation_memory import (
    create_conversation,
    save_message,
    get_recent_tool_messages,
)

import json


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
            "Tool Retrieval Test",
        )

        sample_result = {
            "tool_name": "get_outlet_analytics",
            "arguments": {},
            "success": True,
            "truncated": False,
            "data": [
                {
                    "outlet_id": 4,
                    "outlet": "Bengaluru Branch",
                    "city": "Bengaluru",
                    "revenue": 2126850.0,
                    "gross_profit": 382300.0,
                },
                {
                    "outlet_id": 3,
                    "outlet": "Kochi Main",
                    "city": "Kochi",
                    "revenue": 1983850.0,
                    "gross_profit": 390000.0,
                },
            ],
        }

        save_message(
            db,
            conversation.id,
            user.id,
            "tool",
            json.dumps(sample_result),
        )

        results = get_recent_tool_messages(
            db,
            conversation.id,
            user.id,
        )

        print("Retrieved tool records:", len(results))

        for record in results:
            print(json.dumps(
                json.loads(record["content"]),
                indent=2,
            ))

        print("\nTool retrieval test completed.")

    finally:
        db.close()


if __name__ == "__main__":
    main()

