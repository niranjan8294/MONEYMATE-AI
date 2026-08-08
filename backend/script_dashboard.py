import os
import sys
from dotenv import load_dotenv

# Add backend directory to sys.path to import local modules
sys.path.append("/Users/niranjanbhagat/Downloads/nj/Don't visit/finpilot AI/backend")

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from app.schemas.dashboard import DashboardResponse

load_dotenv()

llm = ChatOpenAI(
    model=os.getenv("AI_MODEL"), 
    api_key=os.getenv("OPENAI_API_KEY"), 
    base_url=os.getenv("OPENAI_BASE_URL"),
    temperature=0.2
)

structured_llm = llm.with_structured_output(DashboardResponse)

sys_prompt = SystemMessage(content="""You are FinPilot, an AI Financial Advisor. 
You must always respond by populating a complete, rich Dashboard analytics object.
Invent realistic dummy data for charts if none is provided, but answer the user's query thoughtfully in the raw_explanation field.""")
msg = HumanMessage(content="My monthly take-home salary is 150000. Create a 50/30/20 budget for me.")

try:
    print("Invoking structured LLM for DashboardResponse...")
    response = structured_llm.invoke([sys_prompt, msg])
    print("Response parsed successfully!")
except Exception as e:
    print("Error:", e)
