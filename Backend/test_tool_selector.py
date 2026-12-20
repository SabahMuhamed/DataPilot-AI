
from app.ai.gemini_client import FUNCTION_DECLARATIONS
from app.ai.tool_selector import select_function_declarations


test_questions = [
    "Show total revenue for 2026",
    "Show the top 5 products",
    "Which outlets performed best?",
    "Show low stock products",
    "How many employees do we have?",
    "Show sales and inventory",
    "How much revenue did that outlet generate?",
    "Hello",
]


for question in test_questions:
    selected = select_function_declarations(
        question,
        FUNCTION_DECLARATIONS,
    )

    names = [
        item.name if hasattr(item, "name") else item.get("name")
        for item in selected
    ]

    print("\nQUESTION:", question)
    print("SELECTED TOOLS:", names)
    print("TOOL COUNT:", len(names))
