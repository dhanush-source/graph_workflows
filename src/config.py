from langchain.chat_models import init_chat_model
from typing_extensions import TypedDict
from typing import List, Dict, Any, Optional, Annotated
from langchain_core.messages import AnyMessage
from .types import Recommedation, RecommendationInput
from operator import add
from .mcp import get_mcp_client


class ChatbotState(TypedDict):
    messages: Annotated[List[AnyMessage], add]
    recommendation: Recommedation
    recommendation_input: Optional[RecommendationInput]


def get_model():
    return init_chat_model(
        model="gemini-2.5-flash",
        model_provider="google_vertexai",
        project="oneassure-non-prod",
        location="us-central1",
    )


async def get_model_with_tools(tags: List[str]):
    model = get_model()
    mcp_client = get_mcp_client(tags)
    tools = await mcp_client.get_tools()
    model_with_tools = model.bind_tools(tools)
    return model_with_tools
