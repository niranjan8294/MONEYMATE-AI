import os
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()

class DummyResponse(BaseModel):
    summary: str = Field(description="A summary of the user's request")
    score: int = Field(description="A random score from 1 to 100")

llm = ChatOpenAI(
    model=os.getenv("AI_MODEL"), 
    api_key=os.getenv("OPENAI_API_KEY"), 
    base_url=os.getenv("OPENAI_BASE_URL"),
    temperature=0.2
)

structured_llm = llm.with_structured_output(DummyResponse, method="json_mode")

try:
    print("Invoking structured LLM with json_mode...")
    response = structured_llm.invoke("My name is John and I like finance")
    print("Response:", response.model_dump_json())
except Exception as e:
    print("Error:", e)
