from typing import TypedDict, Annotated, Sequence
import operator
from langchain_core.messages import BaseMessage

def add_messages(left: Sequence[BaseMessage], right: Sequence[BaseMessage]):
    """Appends new messages to the existing state."""
    return list(left) + list(right)

class AgentState(TypedDict):
    """
    The state of the conversation and agent routing in LangGraph.
    """
    messages: Annotated[Sequence[BaseMessage], add_messages]
    user_id: int
    intent: str
    context: dict
    next_agent: str
    errors: list[str]
