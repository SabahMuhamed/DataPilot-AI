from app.database.connection import SessionLocal
from app.ai.assistant import ask_datapilot


def main():
    db = SessionLocal()

    questions = [
        "What is our total revenue and profit for 2026?",
        "Show me the top 5 products by revenue in 2026.",
        "Compare sales across all outlets in 2026.",
        "How many products are currently low on stock?",
        "Show employee performance for 2026.",
         "What is our total revenue and profit for 2026?",
    ]

    try:
        for question in questions:
            print("\n" + "=" * 70)
            print("QUESTION:", question)

            result = ask_datapilot(db, question)

            print("\nDATAPILOT ANSWER:")
            print(result["answer"])

            print("\nFUNCTIONS USED:")
            for tool in result["tool_calls"]:
                print(tool)

    finally:
        db.close()


if __name__ == "__main__":
    main()