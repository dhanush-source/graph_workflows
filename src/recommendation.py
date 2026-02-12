from .config import ChatbotState, get_model
from .types import RecommendationInput, Recommedation
from .mcp import get_mcp_client
from langgraph.graph.state import StateGraph, START, END
from langgraph.types import interrupt
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
import json


TAGS = ["recommendation", "variant_metadata"]


# ─── Helper: ensure RecommendationInput ───
def _ensure_rec_input(val) -> RecommendationInput | None:
    """Convert dict (from checkpoint deserialization) back to RecommendationInput."""
    if val is None:
        return None
    if isinstance(val, RecommendationInput):
        return val
    if isinstance(val, dict):
        return RecommendationInput(**val)
    return None


def _is_complete(rec_input: RecommendationInput) -> bool:
    """Check if all required fields are present (using 'is not None' to avoid falsy traps)."""
    return (
        rec_input.members is not None
        and rec_input.sum_insured is not None
        and rec_input.pincode is not None
    )


# ─── NODE 1: extract_recommendation_input ───
async def extract_recommendation_input(state: ChatbotState) -> dict:
    """Extract structured recommendation input (members, sum_insured, pincode) from chat history."""
    existing = _ensure_rec_input(state.get("recommendation_input"))
    existing_data = existing.model_dump(exclude_none=True) if existing else {}

    model = get_model()
    structured_model = model.with_structured_output(RecommendationInput)

    system_prompt = SystemMessage(content=(
        "You are a health insurance recommendation assistant. "
        "Extract the following fields from the conversation:\n"
        "- members: Dict of member relationships and ages (e.g. {'self': 30, 'spouse': 28, 'son1': 5}). "
        "Supported relationships: self, spouse, mother, father, son, daughter (with optional numbers like son1, son2).\n"
        "- sum_insured: Coverage amount in INR (e.g. 500000, 1000000).\n"
        "- pincode: 6-digit Indian pincode.\n\n"
        "If any required field is still missing, set follow_up_question to a specific, friendly question asking for it. "
        "Ask multiple questions if needed to gather all required information.\n\n"
        f"Already extracted from prior turns (merge with new info, don't lose existing data): {json.dumps(existing_data)}"
    ))

    messages = [system_prompt] + list(state["messages"])
    result: RecommendationInput = await structured_model.ainvoke(messages)

    # Merge: keep previously extracted fields if the new extraction returned None
    if existing:
        merged = RecommendationInput(
            members=result.members if result.members is not None else existing.members,
            sum_insured=result.sum_insured if result.sum_insured is not None else existing.sum_insured,
            pincode=result.pincode if result.pincode is not None else existing.pincode,
            follow_up_question=result.follow_up_question,
        )
    else:
        merged = result

    return {"recommendation_input": merged}


# ─── NODE 2: check_input (with interrupt) ───
async def check_input(state: ChatbotState) -> dict:
    """If recommendation_input is incomplete, interrupt to ask for the missing field."""
    rec_input = _ensure_rec_input(state["recommendation_input"])

    if _is_complete(rec_input):
        return {}

    question = rec_input.follow_up_question or "Could you provide more details?"
    user_answer = interrupt(question)

    return {
        "messages": [
            AIMessage(content=question),
            HumanMessage(content=user_answer),
        ],
    }


# ─── Routing after check_input ───
def route_after_check(state: ChatbotState) -> str:
    rec_input = _ensure_rec_input(state["recommendation_input"])
    if _is_complete(rec_input):
        return "call_tool"
    return "extract_recommendation_input"


# ─── NODE 3: call_tool ───
async def call_tool(state: ChatbotState) -> dict:
    """Call the recommendation tool with the extracted input."""
    rec_input = _ensure_rec_input(state["recommendation_input"])

    client = get_mcp_client(TAGS)
    tools = await client.get_tools()
    model = get_model().bind_tools(tools)

    tool_args = json.dumps({
        "members": rec_input.members,
        "sum_insured": rec_input.sum_insured,
        "pincode": rec_input.pincode,
    })

    system_prompt = SystemMessage(content=(
        "You have access to recommendation tools. "
        "Call the get_recommendation tool with exactly these arguments:\n\n"
        f"{tool_args}"
    ))

    ai_message = await model.ainvoke([system_prompt] + list(state["messages"]))

    result_messages = [ai_message]
    for tool_call in ai_message.tool_calls:
        for tool in tools:
            if tool.name == tool_call["name"]:
                result = await tool.ainvoke(tool_call["args"])
                result_messages.append(
                    ToolMessage(content=str(result), tool_call_id=tool_call["id"])
                )
                break

    return {"messages": result_messages}


# ─── NODE 4: generate_recommendation ───
async def generate_recommendation(state: ChatbotState) -> dict:
    """Generate a structured Recommedation from the tool output."""
    model = get_model()
    structured_model = model.with_structured_output(Recommedation)

    system_prompt = SystemMessage(content=(
        "You are a product recommendation expert. "
        "Based on the tool output in the conversation, generate a comprehensive recommendation. "
        "Include a quick analysis, a features comparison table, considerations for each option, "
        "and a final conclusion."
    ))

    messages = [system_prompt] + list(state["messages"])
    result: Recommedation = await structured_model.ainvoke(messages)

    return {"recommendation": result}


# ─── GRAPH ASSEMBLY ───
recommendation_graph = StateGraph(ChatbotState)

recommendation_graph.add_node("extract_recommendation_input", extract_recommendation_input)
recommendation_graph.add_node("check_input", check_input)
recommendation_graph.add_node("call_tool", call_tool)
recommendation_graph.add_node("generate_recommendation", generate_recommendation)

recommendation_graph.add_edge(START, "extract_recommendation_input")
recommendation_graph.add_edge("extract_recommendation_input", "check_input")
recommendation_graph.add_conditional_edges(
    "check_input",
    route_after_check,
    {"call_tool": "call_tool", "extract_recommendation_input": "extract_recommendation_input"},
)
recommendation_graph.add_edge("call_tool", "generate_recommendation")
recommendation_graph.add_edge("generate_recommendation", END)
