
import json

from google.genai import types

from app.ai.gemini_client import (
    client,
    GEMINI_MODEL,
    FUNCTION_DECLARATIONS,
    SYSTEM_INSTRUCTION,
)

from app.ai.tool_selector import select_function_declarations
from app.ai.tool_registry import run_tool

from app.ai.conversation_memory import (
    save_message,
    get_recent_messages,
    get_latest_summary,
    get_unsummarized_messages,
    save_conversation_summary,
    get_recent_tool_messages,
)

from app.analytics.visualization import build_visual_response


# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------

MAX_TOOL_ROUNDS = 3

MAX_HISTORY_MESSAGES = 6

SUMMARY_TRIGGER_MESSAGES = 12

MAX_SUMMARY_CHARS = 3000

MAX_CONTEXT_CHARS = 18000

MAX_TOOL_RESULT_CHARS = 8000

MAX_PREVIOUS_TOOL_RECORDS = 3

MAX_PREVIOUS_TOOL_CONTEXT_CHARS = 8000


# ---------------------------------------------------------
# TOKEN USAGE TRACKING
# ---------------------------------------------------------

def create_usage_tracker():
    return {
        "api_requests": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "thoughts_tokens": 0,
        "cached_tokens": 0,
        "tool_calls": 0,
    }


def record_gemini_usage(tracker, response):
    """Record token usage from a successful Gemini response."""

    tracker["api_requests"] += 1

    usage = getattr(response, "usage_metadata", None)

    if usage is None:
        print(
            "[DataPilot] Gemini usage metadata unavailable.",
            flush=True,
        )
        return

    tracker["input_tokens"] += (
        getattr(usage, "prompt_token_count", 0) or 0
    )

    tracker["output_tokens"] += (
        getattr(usage, "candidates_token_count", 0) or 0
    )

    tracker["total_tokens"] += (
        getattr(usage, "total_token_count", 0) or 0
    )

    tracker["thoughts_tokens"] += (
        getattr(usage, "thoughts_token_count", 0) or 0
    )

    tracker["cached_tokens"] += (
        getattr(usage, "cached_content_token_count", 0) or 0
    )


def print_usage_summary(tracker):
    print(
        "\n========== DATAPILOT TOKEN USAGE ==========",
        flush=True,
    )

    print(
        f"Gemini API requests: {tracker['api_requests']}",
        flush=True,
    )

    print(
        f"Input tokens: {tracker['input_tokens']}",
        flush=True,
    )

    print(
        f"Output tokens: {tracker['output_tokens']}",
        flush=True,
    )

    print(
        f"Total tokens: {tracker['total_tokens']}",
        flush=True,
    )

    print(
        f"Thought tokens: {tracker['thoughts_tokens']}",
        flush=True,
    )

    print(
        f"Cached tokens: {tracker['cached_tokens']}",
        flush=True,
    )

    print(
        f"Analytics tool calls: {tracker['tool_calls']}",
        flush=True,
    )

    print(
        "===========================================\n",
        flush=True,
    )


# ---------------------------------------------------------
# VISUALIZATION GENERATION
# ---------------------------------------------------------

def generate_visualizations(
    tool_results,
    question,
):
    """
    Generate visualizations from successful analytics results.

    Returns a consistent structure even when no visualization
    is available.
    """

    try:
        visualizations = build_visual_response(
            tool_results or [],
            question=question,
        )

        return {
            "kpis": visualizations.get("kpis", []),
            "tables": visualizations.get("tables", []),
            "charts": visualizations.get("charts", []),
            "attention": visualizations.get("attention", []),
        }

    except Exception as error:
        print(
            f"[DataPilot] Visualization generation failed: {error}",
            flush=True,
        )

        return {
            "kpis": [],
            "tables": [],
            "charts": [],
            "attention": [],
        }


# ---------------------------------------------------------
# RESPONSE BUILDER
# ---------------------------------------------------------

def build_response(
    answer,
    tool_calls,
    usage_tracker,
    tool_results=None,
    question="",
    visualizations=None,
):
    """
    Build the complete API response.

    If visualizations have already been generated, reuse them.
    Otherwise, generate them from the supplied tool results.
    """

    print_usage_summary(usage_tracker)

    if visualizations is None:
        visualizations = generate_visualizations(
            tool_results or [],
            question,
        )

    return {
        "answer": answer,
        "tool_calls": tool_calls,
        "token_usage": usage_tracker,
        "visualizations": visualizations,
    }


# ---------------------------------------------------------
# SAVE ASSISTANT RESPONSE
# ---------------------------------------------------------

def save_assistant_response(
    db,
    conversation_id,
    user_id,
    answer,
    tool_results,
    question,
):
    """
    Generate visualizations and save them with the assistant
    message in one database record.

    Returns the generated visualization payload.
    """

    visualizations = generate_visualizations(
        tool_results,
        question,
    )

    save_message(
        db=db,
        conversation_id=conversation_id,
        user_id=user_id,
        role="assistant",
        content=answer,
        visualizations=visualizations,
    )

    print(
        "[DataPilot] Assistant message and visualizations saved.",
        flush=True,
    )

    return visualizations


# ---------------------------------------------------------
# FOLLOW-UP AMBIGUITY DETECTION
# ---------------------------------------------------------

def detect_ambiguous_outlet_reference(
    db,
    conversation_id,
    user_id,
    question,
):
    question_lower = question.lower()

    reference_patterns = (
        "that outlet",
        "this outlet",
        "the outlet",
        "that branch",
        "this branch",
        "that store",
        "this store",
    )

    if not any(
        pattern in question_lower
        for pattern in reference_patterns
    ):
        return None

    try:
        tool_messages = get_recent_tool_messages(
            db,
            conversation_id,
            user_id,
            limit=10,
        )

        if not tool_messages:
            return None

        latest_record = json.loads(
            tool_messages[0]["content"]
        )

        if latest_record.get("tool_name") != "get_outlet_analytics":
            return None

        if latest_record.get("success") is not True:
            return None

        if latest_record.get("truncated") is True:
            return None

        data = latest_record.get("data")

        if isinstance(data, dict):
            outlets = data.get("results")
        elif isinstance(data, list):
            outlets = data
        else:
            return None

        if not isinstance(outlets, list) or len(outlets) < 2:
            return None

        # Don't interrupt if the user explicitly names an outlet.
        for outlet in outlets:

            if not isinstance(outlet, dict):
                continue

            outlet_name = str(
                outlet.get("outlet", "")
            ).lower()

            if outlet_name and outlet_name in question_lower:
                return None

        def find_unique_leader(metric):

            valid_outlets = []

            for outlet in outlets:

                if not isinstance(outlet, dict):
                    continue

                try:
                    value = float(outlet.get(metric))
                except (TypeError, ValueError):
                    continue

                outlet_id = outlet.get("outlet_id")

                if outlet_id is None:
                    continue

                valid_outlets.append((outlet, value))

            if not valid_outlets:
                return None

            highest_value = max(
                value for _, value in valid_outlets
            )

            leaders = [
                outlet
                for outlet, value in valid_outlets
                if value == highest_value
            ]

            if len(leaders) != 1:
                return None

            return leaders[0]

        revenue_leader = find_unique_leader("revenue")

        profit_leader = find_unique_leader("gross_profit")

        if not revenue_leader or not profit_leader:
            return None

        revenue_id = revenue_leader.get("outlet_id")
        profit_id = profit_leader.get("outlet_id")

        if revenue_id == profit_id:
            return None

        revenue_name = revenue_leader.get(
            "outlet",
            "Unknown outlet",
        )

        profit_name = profit_leader.get(
            "outlet",
            "Unknown outlet",
        )

        return (
            "The previous outlet comparison identified two "
            "different leaders:\n\n"
            f"- **{revenue_name}** had the highest revenue.\n"
            f"- **{profit_name}** had the highest gross profit.\n\n"
            "Which outlet are you referring to?"
        )

    except Exception as error:

        print(
            f"[DataPilot] Ambiguity detection skipped: {error}",
            flush=True,
        )

        return None


# ---------------------------------------------------------
# CONVERSATION SUMMARIZATION
# ---------------------------------------------------------

def summarize_conversation_if_needed(
    db,
    conversation_id,
    user_id,
    usage_tracker=None,
):
    """
    Summarize older conversation messages while preserving
    database fact provenance and follow-up context.
    """

    try:

        unsummarized = get_unsummarized_messages(
            db,
            conversation_id,
            user_id,
        )

        if len(unsummarized) <= SUMMARY_TRIGGER_MESSAGES:
            return

        messages_to_summarize = (
            unsummarized[:-MAX_HISTORY_MESSAGES]
        )

        if not messages_to_summarize:
            return

        previous_summary = get_latest_summary(
            db,
            conversation_id,
            user_id,
        )

        conversation_text = "\n".join(
            f"{message.role.upper()}: {message.content[:4000]}"
            for message in messages_to_summarize
        )

        prompt = f"""
You maintain long-term conversation memory for DataPilot AI.

Your task is to update the previous memory using the new messages.

PREVIOUS MEMORY:
{previous_summary or "No previous memory."}

NEW MESSAGES:
{conversation_text}

IMPORTANT FACT-ATTRIBUTION RULES:

1. TOOL messages contain structured analytics tool results.

2. A tool result can be considered database-confirmed only when
   its JSON contains "success": true and the data comes from
   an approved analytics tool.

3. Preserve the tool name, arguments, reporting period,
   important returned figures and relevant IDs.

4. USER messages represent user-provided information.
   Do not treat user claims as database-confirmed facts.

5. ASSISTANT messages are previous assistant statements.
   Do not independently classify them as database-confirmed.

6. If a statement cannot be verified from a successful tool
   result, label it as unverified or assistant-stated.

7. Never invent IDs, figures, dates, totals or conclusions.

8. Preserve unresolved references and follow-up context.

9. If a tool record contains "truncated": true, its data
   is incomplete. Do not infer totals, rankings or conclusions
   from the truncated preview.

10. Only use information actually present in the tool record.

11. Do not convert an assistant statement into a confirmed
    database fact merely because it sounds confident.

12. If a successful tool result conflicts with an older result,
    preserve the newer result and its reporting period.
    Do not assume different reporting periods are contradictory.

Organize the memory into these sections:

DATABASE-CONFIRMED FACTS:
USER-PROVIDED INFORMATION:
PREVIOUS ASSISTANT STATEMENTS (UNVERIFIED):
ACTIVE FILTERS AND CONTEXT:
UNRESOLVED QUESTIONS:

Remove outdated information when newer confirmed information
supersedes it.

Keep the memory concise and useful for future follow-up questions.

Return plain text only.
Maximum 700 words.
"""

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.1,
                max_output_tokens=1000,
            ),
        )

        if usage_tracker is not None:
            record_gemini_usage(
                usage_tracker,
                response,
            )

        summary = (response.text or "").strip()

        if not summary:

            print(
                "[DataPilot] Empty summary. Keeping previous memory.",
                flush=True,
            )

            return

        summary = summary[:MAX_SUMMARY_CHARS]

        save_conversation_summary(
            db,
            conversation_id,
            user_id,
            summary,
        )

        print(
            f"[DataPilot] Updated conversation memory. "
            f"Processed {len(messages_to_summarize)} messages.",
            flush=True,
        )

    except Exception as error:

        print(
            f"[DataPilot] Memory summarization failed: {error}",
            flush=True,
        )


# ---------------------------------------------------------
# PREVIOUS ANALYTICS RESULT CONTEXT
# ---------------------------------------------------------

def build_previous_tool_context(
    db,
    conversation_id,
    user_id,
):
    """
    Retrieve recent successful analytics results.

    Only complete, successful results from approved tools
    are included. Records are kept newest first.
    """

    try:

        records = get_recent_tool_messages(
            db,
            conversation_id,
            user_id,
            limit=10,
        )

        if not records:
            return None, 0

        approved_tools = {
            declaration["name"]
            for declaration in FUNCTION_DECLARATIONS
        }

        selected_records = []

        used_chars = 0

        for record in records:

            try:
                tool_record = json.loads(
                    record["content"]
                )

            except (json.JSONDecodeError, TypeError, KeyError):
                continue

            if not isinstance(tool_record, dict):
                continue

            if tool_record.get("tool_name") not in approved_tools:
                continue

            if tool_record.get("success") is not True:
                continue

            if tool_record.get("truncated") is True:
                continue

            if "data" not in tool_record:
                continue

            serialized = json.dumps(
                tool_record,
                ensure_ascii=False,
                default=str,
            )

            # Never cut a result and then present it as complete.
            if (
                used_chars + len(serialized)
                > MAX_PREVIOUS_TOOL_CONTEXT_CHARS
            ):
                continue

            selected_records.append(serialized)

            used_chars += len(serialized)

            if len(selected_records) >= MAX_PREVIOUS_TOOL_RECORDS:
                break

        if not selected_records:
            return None, 0

        context = (
            "PREVIOUS SUCCESSFUL ANALYTICS RESULTS:\n"
            "These are stored results from approved database "
            "analytics tools in this conversation.\n"
            "Use them only when their arguments, dates and "
            "filters match the current question.\n"
            "Do not assume they answer requests for new data.\n"
            "Each record is a separate tool result, newest first.\n\n"
            + "\n\n".join(selected_records)
        )

        return context, len(selected_records)

    except Exception as error:

        print(
            f"[DataPilot] Previous tool context unavailable: {error}",
            flush=True,
        )

        return None, 0


# ---------------------------------------------------------
# BUILD GEMINI CONVERSATION CONTEXT
# ---------------------------------------------------------

def build_gemini_contents(
    db,
    conversation_id,
    user_id,
):
    """
    Build Gemini conversation history using:
    - Long-term summary
    - Recent successful analytics results
    - Latest user/assistant messages
    - Approximate character budget
    """

    summary = get_latest_summary(
        db,
        conversation_id,
        user_id,
    )

    history = get_recent_messages(
        db,
        conversation_id,
        user_id,
        limit=MAX_HISTORY_MESSAGES,
    )

    previous_tool_context, previous_tool_count = (
        build_previous_tool_context(
            db,
            conversation_id,
            user_id,
        )
    )

    contents = []

    used_chars = 0

    # -----------------------------------------------------
    # LONG-TERM MEMORY
    # -----------------------------------------------------

    if summary:

        summary_text = (
            "EARLIER CONVERSATION MEMORY:\n"
            "Use this as background context. "
            "It is not a new user request.\n\n"
            + summary[:MAX_SUMMARY_CHARS]
        )

        contents.append(
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(
                        text=summary_text
                    )
                ],
            )
        )

        contents.append(
            types.Content(
                role="model",
                parts=[
                    types.Part.from_text(
                        text=(
                            "I will use the supplied "
                            "conversation memory as context."
                        )
                    )
                ],
            )
        )

        used_chars += len(summary_text)

    # -----------------------------------------------------
    # PREVIOUS ANALYTICS RESULTS
    # -----------------------------------------------------

    if previous_tool_context:

        remaining_chars = MAX_CONTEXT_CHARS - used_chars

        if len(previous_tool_context) <= remaining_chars:

            contents.append(
                types.Content(
                    role="user",
                    parts=[
                        types.Part.from_text(
                            text=previous_tool_context
                        )
                    ],
                )
            )

            contents.append(
                types.Content(
                    role="model",
                    parts=[
                        types.Part.from_text(
                            text=(
                                "I will use these previous "
                                "analytics results only when "
                                "they are relevant and sufficient."
                            )
                        )
                    ],
                )
            )

            used_chars += len(previous_tool_context)

        else:

            print(
                "[DataPilot] Previous analytics context "
                "skipped because the context budget is full.",
                flush=True,
            )

    # -----------------------------------------------------
    # RECENT USER / ASSISTANT HISTORY
    # -----------------------------------------------------

    selected_messages = []

    for message in reversed(history):

        content = message["content"]

        remaining_chars = MAX_CONTEXT_CHARS - used_chars

        if selected_messages and len(content) > remaining_chars:
            break

        if not selected_messages and len(content) > remaining_chars:
            content = content[-max(remaining_chars, 0):]

        if not content:
            continue

        selected_messages.append({
            "role": message["role"],
            "content": content,
        })

        used_chars += len(content)

    selected_messages.reverse()

    for message in selected_messages:

        gemini_role = (
            "model"
            if message["role"] == "assistant"
            else "user"
        )

        contents.append(
            types.Content(
                role=gemini_role,
                parts=[
                    types.Part.from_text(
                        text=message["content"]
                    )
                ],
            )
        )

    estimated_tokens = used_chars // 4

    print(
        f"[DataPilot] Previous analytics records loaded: "
        f"{previous_tool_count}",
        flush=True,
    )

    print(
        f"[DataPilot] Context size: approximately "
        f"{estimated_tokens} tokens.",
        flush=True,
    )

    return contents


# ---------------------------------------------------------
# MAIN DATAPILOT ASSISTANT
# ---------------------------------------------------------

def ask_datapilot(
    db,
    question: str,
    conversation_id: int | None = None,
    user_id: int | None = None,
):
    """
    Main DataPilot AI function.

    Supports:
    - Gemini function calling
    - Smart tool selection
    - Analytics tools
    - Persistent conversation history
    - Tool-result storage
    - Long-term conversation summaries
    - Token usage tracking
    - Previous analytics result reuse
    - Ambiguous outlet follow-up detection
    - Question-based visualization generation
    - Persistent assistant visualization payloads
    """

    usage_tracker = create_usage_tracker()

    # -----------------------------------------------------
    # VALIDATE QUESTION
    # -----------------------------------------------------

    if not question or not question.strip():

        return build_response(
            "Please enter a question.",
            [],
            usage_tracker,
        )

    question = question.strip()

    # -----------------------------------------------------
    # SMART TOOL SELECTION
    # -----------------------------------------------------

    selected_declarations = select_function_declarations(
        question,
        FUNCTION_DECLARATIONS,
    )

    selected_tools = [
        types.Tool(
            function_declarations=selected_declarations
        )
    ]

    selected_tool_names = [
        declaration.get("name")
        if isinstance(declaration, dict)
        else declaration.name
        for declaration in selected_declarations
    ]

    print(
        f"[DataPilot] Selected tools: {selected_tool_names}",
        flush=True,
    )

    print(
        f"[DataPilot] Tool declarations selected: "
        f"{len(selected_declarations)}/"
        f"{len(FUNCTION_DECLARATIONS)}",
        flush=True,
    )

    use_memory = (
        conversation_id is not None
        or user_id is not None
    )

    # -----------------------------------------------------
    # LOAD OR CREATE CONVERSATION CONTEXT
    # -----------------------------------------------------

    if use_memory:

        if conversation_id is None or user_id is None:

            raise ValueError(
                "Both conversation_id and user_id are required."
            )

        save_message(
            db,
            conversation_id,
            user_id,
            "user",
            question,
        )

        # -------------------------------------------------
        # CHECK FOR AMBIGUOUS FOLLOW-UP REFERENCES
        # -------------------------------------------------

        clarification = detect_ambiguous_outlet_reference(
            db=db,
            conversation_id=conversation_id,
            user_id=user_id,
            question=question,
        )

        if clarification:

            print(
                "[DataPilot] Ambiguous outlet reference detected.",
                flush=True,
            )

            visualizations = save_assistant_response(
                db=db,
                conversation_id=conversation_id,
                user_id=user_id,
                answer=clarification,
                tool_results=[],
                question=question,
            )

            return build_response(
                clarification,
                [],
                usage_tracker,
                question=question,
                visualizations=visualizations,
            )

        contents = build_gemini_contents(
            db,
            conversation_id,
            user_id,
        )

    else:

        contents = [
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(
                        text=question
                    )
                ],
            )
        ]

    # -----------------------------------------------------
    # RESPONSE DATA COLLECTION
    # -----------------------------------------------------

    tool_calls = []

    # Holds actual successful analytics results for charts.
    tool_results = []

    # -----------------------------------------------------
    # GEMINI TOOL-CALLING LOOP
    # -----------------------------------------------------

    for round_number in range(1, MAX_TOOL_ROUNDS + 1):

        print(
            f"\n[DataPilot] Gemini request - Round {round_number}",
            flush=True,
        )

        try:

            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    tools=selected_tools,
                    automatic_function_calling=(
                        types.AutomaticFunctionCallingConfig(
                            disable=True
                        )
                    ),
                    temperature=0.2,
                ),
            )

            record_gemini_usage(
                usage_tracker,
                response,
            )

        except Exception as error:

            print(
                f"[DataPilot] Gemini API error: {error}",
                flush=True,
            )

            answer = (
                "I couldn't connect to Gemini successfully. "
                "Please try again."
            )

            visualizations = None

            if use_memory:

                visualizations = save_assistant_response(
                    db=db,
                    conversation_id=conversation_id,
                    user_id=user_id,
                    answer=answer,
                    tool_results=tool_results,
                    question=question,
                )

            return build_response(
                answer,
                tool_calls,
                usage_tracker,
                tool_results,
                question=question,
                visualizations=visualizations,
            )

        print(
            f"[DataPilot] Gemini response received - Round {round_number}",
            flush=True,
        )

        if not response.candidates:

            answer = "I couldn't generate a response."

            visualizations = None

            if use_memory:

                visualizations = save_assistant_response(
                    db=db,
                    conversation_id=conversation_id,
                    user_id=user_id,
                    answer=answer,
                    tool_results=tool_results,
                    question=question,
                )

            return build_response(
                answer,
                tool_calls,
                usage_tracker,
                tool_results,
                question=question,
                visualizations=visualizations,
            )

        model_content = response.candidates[0].content

        contents.append(model_content)

        function_parts = [
            part
            for part in (model_content.parts or [])
            if part.function_call
        ]

        # -------------------------------------------------
        # FINAL ANSWER
        # -------------------------------------------------

        if not function_parts:

            answer = (
                response.text
                or "I couldn't generate an answer."
            )

            print(
                "[DataPilot] Final answer generated.",
                flush=True,
            )

            visualizations = None

            if use_memory:

                visualizations = save_assistant_response(
                    db=db,
                    conversation_id=conversation_id,
                    user_id=user_id,
                    answer=answer,
                    tool_results=tool_results,
                    question=question,
                )

                summarize_conversation_if_needed(
                    db,
                    conversation_id,
                    user_id,
                    usage_tracker,
                )

            return build_response(
                answer,
                tool_calls,
                usage_tracker,
                tool_results,
                question=question,
                visualizations=visualizations,
            )

        # -------------------------------------------------
        # EXECUTE ANALYTICS TOOLS
        # -------------------------------------------------

        function_responses = []

        for part in function_parts:

            function_call = part.function_call

            tool_name = function_call.name

            arguments = dict(function_call.args or {})

            usage_tracker["tool_calls"] += 1

            print(
                f"[DataPilot] Executing tool: {tool_name}",
                flush=True,
            )

            try:

                result = run_tool(
                    db=db,
                    tool_name=tool_name,
                    arguments=arguments,
                )

                # Capture the actual successful analytics result.
                tool_results.append({
                    "tool_name": tool_name,
                    "arguments": arguments,
                    "data": result,
                })

                if use_memory:

                    tool_record = {
                        "tool_name": tool_name,
                        "arguments": arguments,
                        "success": True,
                        "truncated": False,
                        "data": result,
                    }

                    tool_record_text = json.dumps(
                        tool_record,
                        default=str,
                        ensure_ascii=False,
                    )

                    if len(tool_record_text) > MAX_TOOL_RESULT_CHARS:

                        tool_record = {
                            "tool_name": tool_name,
                            "arguments": arguments,
                            "success": True,
                            "truncated": True,
                            "data_preview": tool_record_text[
                                :MAX_TOOL_RESULT_CHARS - 500
                            ],
                        }

                        tool_record_text = json.dumps(
                            tool_record,
                            ensure_ascii=False,
                        )

                    save_message(
                        db=db,
                        conversation_id=conversation_id,
                        user_id=user_id,
                        role="tool",
                        content=tool_record_text,
                    )

                function_response = {
                    "success": True,
                    "data": result,
                }

                print(
                    f"[DataPilot] Tool completed: {tool_name}",
                    flush=True,
                )

            except Exception as error:

                function_response = {
                    "success": False,
                    "error": str(error),
                }

                print(
                    f"[DataPilot] Tool failed: "
                    f"{tool_name} - {error}",
                    flush=True,
                )

            tool_calls.append({
                "name": tool_name,
                "arguments": arguments,
                "success": function_response["success"],
            })

            function_responses.append(
                types.Part.from_function_response(
                    name=tool_name,
                    response={
                        "result": json.loads(
                            json.dumps(
                                function_response,
                                default=str,
                            )
                        )
                    },
                )
            )

        contents.append(
            types.Content(
                role="user",
                parts=function_responses,
            )
        )

    # -----------------------------------------------------
    # TOOL-CALL LIMIT REACHED
    # -----------------------------------------------------

    answer = (
        "I reached the analytics tool-call limit. "
        "Please try a simpler or more specific question."
    )

    visualizations = None

    if use_memory:

        visualizations = save_assistant_response(
            db=db,
            conversation_id=conversation_id,
            user_id=user_id,
            answer=answer,
            tool_results=tool_results,
            question=question,
        )

        summarize_conversation_if_needed(
            db,
            conversation_id,
            user_id,
            usage_tracker,
        )

    return build_response(
        answer,
        tool_calls,
        usage_tracker,
        tool_results,
        question=question,
        visualizations=visualizations,
    )
