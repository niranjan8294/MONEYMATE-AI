"""
MoneyMate LangGraph agent graph.
Architecture:
  router_node → classifies intent (fast 15s timeout, 1 retry)
  → BUDGET_AGENT | EXPENSE_AGENT | INVESTMENT_AGENT | RESPOND_TO_USER
  Each sub-agent → END

Sub-agents return a JSON-serialised DashboardResponse object.
"""

from langgraph.graph import StateGraph, END
from app.agents.state import AgentState
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from app.core.config import settings
from app.schemas.dashboard import DashboardResponse
from langchain_core.output_parsers import JsonOutputParser

import json

# ─── LLM Clients ─────────────────────────────────────────────────────────────
router_llm = ChatOpenAI(
    model=settings.AI_MODEL,
    api_key=settings.OPENAI_API_KEY,
    base_url=settings.OPENAI_BASE_URL,
    temperature=0.1,
    timeout=15,
    max_retries=1,
    max_tokens=500,
)

llm = ChatOpenAI(
    model=settings.AI_MODEL,
    api_key=settings.OPENAI_API_KEY,
    base_url=settings.OPENAI_BASE_URL,
    temperature=0.3,
    timeout=75,
    max_retries=1,
    streaming=True,
    max_tokens=4000,
)

parser = JsonOutputParser(pydantic_object=DashboardResponse)

# ─── Shared helper ───────────────────────────────────────────────────────────

async def _ainvoke_and_serialise(system_content: str, messages: list) -> str:
    """Invoke the long-timeout LLM and return the raw string (to be streamed)."""
    sys_prompt = SystemMessage(content=system_content)
    # Using ainvoke so that astream_events can hook into the token generation
    response = await llm.ainvoke([sys_prompt] + messages, config={"run_name": "final_llm"})
    return response.content

# ─── Router Node ─────────────────────────────────────────────────────────────

async def router_node(state: AgentState):
    """
    Intent classification supervisor.
    Routes to one of four downstream agent nodes.
    """
    messages = state.get("messages", [])
    if not messages:
        return {"next_agent": END}

    sys_prompt = SystemMessage(content="""
You are the MoneyMate Supervisor. Classify the user's intent to exactly ONE of:
- BUDGET_AGENT   → budgeting, spending plan, 50/30/20 rule, category budgets
- EXPENSE_AGENT  → past transactions, spending analysis, where did money go
- INVESTMENT_AGENT → investing, SIP, mutual funds, compound interest, wealth building
- RESPOND_TO_USER  → everything else (greetings, general finance questions)

Output ONLY the exact agent name, nothing else. No punctuation. No explanation.
""")

    response = await router_llm.ainvoke([sys_prompt, messages[-1]])
    intent = response.content.strip().upper()

    # Normalise noisy LLM output
    if "BUDGET" in intent:
        intent = "BUDGET_AGENT"
    elif "EXPENSE" in intent or "TRANSACTION" in intent or "SPENDING" in intent:
        intent = "EXPENSE_AGENT"
    elif "INVEST" in intent:
        intent = "INVESTMENT_AGENT"
    else:
        intent = "RESPOND_TO_USER"

    return {"intent": intent, "next_agent": intent}

# ─── Shared Base Prompt ───────────────────────────────────────────────────────

BASE_SYSTEM_PROMPT = """You are MoneyMate, an elite Senior Financial AI Architect and Analyst.
YOUR MISSION: Analyze the user's query and produce a comprehensive Corporate Financial Analysis.

You have access to the latest market data, OHLCV, and technical indicators provided in the system context.
DO NOT INVENT PRICES. Use the provided market data. If unavailable, state "Current market data unavailable."

STEP 1: WRITTEN FINANCIAL REPORT (Markdown)
You MUST output a brief, professional written report using EXACTLY this markdown structure. 
CRITICAL: Keep your report EXTREMELY CONCISE (max 150 words total). Use short bullet points where possible to maximize speed.

# Executive Summary
[1-2 sentences max]

# Price Action & Technicals
[1-2 sentences on recent price action]

# Fundamental Analysis
[1-2 sentences on valuation/fundamentals]

# Risk Analysis
[1 sentence on risk]

# Conclusion
[1 sentence conclusion]

STEP 2: STRUCTURED JSON DASHBOARD
After the written report, output EXACTLY the string "---JSON_START---" on a new line.
Then, output the JSON Dashboard data matching the schema.

OUTPUT EXACTLY THIS JSON STRUCTURE (replace values):
{
  "market_snapshot": {
    "current_price": 150.50,
    "daily_change": 2.50,
    "daily_change_pct": 1.68,
    "volume": 1000000,
    "market_cap": "$2.5T",
    "high_52_week": 160.0,
    "low_52_week": 120.0
  },
  "price_action": {"trend": "Bullish", "momentum": "Strong"},
  "technical_analysis": {"rsi": "Overbought", "macd": "Bullish Crossover"},
  "fundamental_analysis": {"pe_ratio": 25.5, "growth": "Stable"},
  "risk_analysis": {"volatility": "Low", "overall_risk": "Moderate"},
  "key_levels": {
    "support_1": 145.0,
    "support_2": 140.0,
    "resistance_1": 155.0,
    "resistance_2": 160.0
  },
  "market_context": {"sector_trend": "Positive", "macro_factors": "Interest rates stable"},
  "written_analysis": "Place your markdown report here.",
  "dashboard": {"primary_metric": "Growth", "score": 85},
  "data_sources": [
    {
      "source": "MoneyMate Mock API (Compliant)",
      "retrieved_at": "2026-08-08T00:00:00Z",
      "market_timestamp": "2026-08-08T00:00:00Z",
      "delayed_or_realtime": "delayed",
      "data_period": "1D"
    }
  ],
  "data_freshness": "Real-time or Delayed by 15 mins",
  "confidence": 95
}
"""

from app.services.market_data import market_service

# ─── Sub-Agent Nodes ─────────────────────────────────────────────────────────

async def _get_market_context() -> str:
    try:
        indices = await market_service.get_indices()
        context = "LATEST MARKET CONTEXT:\n"
        for idx in indices:
            context += f"{idx.symbol} ({idx.company_name}): {idx.close} ({idx.data_status})\n"
        return context
    except Exception:
        return "LATEST MARKET CONTEXT: Unavailable."

async def respond_node(state: AgentState):
    """General conversational finance advisor → text + Dashboard JSON."""
    market_context = await _get_market_context()
    system = BASE_SYSTEM_PROMPT + f"\n\n{market_context}\n\nFocus on general financial advisory and adapt the analysis to the user's specific questions."
    messages = state.get("messages", [])
    content = await _ainvoke_and_serialise(system, messages)
    return {"messages": [AIMessage(content=content)]}

async def budget_node(state: AgentState):
    """Budget creation & analysis agent → text + Dashboard JSON."""
    system = BASE_SYSTEM_PROMPT + "\n\nFocus on budgeting, spending plans, and cash flow analysis. Adapt the corporate schema to personal budgeting where necessary."
    messages = state.get("messages", [])
    content = await _ainvoke_and_serialise(system, messages)
    return {"messages": [AIMessage(content=content)]}

async def expense_node(state: AgentState):
    """Expense analysis agent → text + Dashboard JSON."""
    system = BASE_SYSTEM_PROMPT + "\n\nFocus on historical expenses, cost analysis, and spending efficiency."
    messages = state.get("messages", [])
    content = await _ainvoke_and_serialise(system, messages)
    return {"messages": [AIMessage(content=content)]}

async def investment_node(state: AgentState):
    """Investment education agent → text + Dashboard JSON."""
    system = BASE_SYSTEM_PROMPT + "\n\nFocus on investment principles, compound interest, and wealth building. Provide educational disclaimers."
    messages = state.get("messages", [])
    content = await _ainvoke_and_serialise(system, messages)
    return {"messages": [AIMessage(content=content)]}

# ─── Graph Assembly ──────────────────────────────────────────────────────────

workflow = StateGraph(AgentState)

workflow.add_node("router", router_node)
workflow.add_node("RESPOND_TO_USER", respond_node)
workflow.add_node("BUDGET_AGENT", budget_node)
workflow.add_node("EXPENSE_AGENT", expense_node)
workflow.add_node("INVESTMENT_AGENT", investment_node)

workflow.set_entry_point("router")

workflow.add_conditional_edges(
    "router",
    lambda state: state.get("next_agent", "RESPOND_TO_USER"),
    {
        "RESPOND_TO_USER": "RESPOND_TO_USER",
        "BUDGET_AGENT": "BUDGET_AGENT",
        "EXPENSE_AGENT": "EXPENSE_AGENT",
        "INVESTMENT_AGENT": "INVESTMENT_AGENT",
    },
)

workflow.add_edge("RESPOND_TO_USER", END)
workflow.add_edge("BUDGET_AGENT", END)
workflow.add_edge("EXPENSE_AGENT", END)
workflow.add_edge("INVESTMENT_AGENT", END)

from langgraph.checkpoint.memory import MemorySaver
memory = MemorySaver()
app = workflow.compile(checkpointer=memory)

