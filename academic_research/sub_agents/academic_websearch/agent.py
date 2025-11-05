from google.adk.agents import LlmAgent
from google.adk.tools import google_search
from . import prompt

MODEL = "gemini-2.5-pro"

academic_websearch_agent = LlmAgent(
    model=MODEL,
    name="academic_websearch_agent",
    description="Finds recent academic papers that cite a given seminal paper. The required argument is `seminal_paper`.",
    instruction=prompt.ACADEMIC_WEBSEARCH_PROMPT,
    output_key="recent_citing_papers",
    tools=[google_search],
)