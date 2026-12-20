
import json

from app.database.connection import SessionLocal
from app.ai.conversation_memory import get_recent_tool_messages

def main():
    db = SessionLocal()

    try:
        records = get_recent_tool_messages(
            db=db,
            conversation_id=17,
            user_id=1,
            limit=5,
        )

        print("\nLATEST TOOL RECORDS:")
        for index, record in enumerate(records, start=1):
            print(f"\n--- Record {index} ---")
            print("Created:", record.get("created_at"))

            try:
                content = json.loads(record["content"])
                print(json.dumps(content, indent=2))
            except (json.JSONDecodeError, TypeError):
                print(record.get("content"))

    finally:
        db.close()


if __name__ == "__main__":
    main()
