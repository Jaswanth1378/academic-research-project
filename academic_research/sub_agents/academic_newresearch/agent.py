from google.adk.agents import LlmAgent
from . import prompt

MODEL = "gemini-2.5-pro"

academic_newresearch_agent = LlmAgent(
    model=MODEL,
    name="academic_newresearch_agent",
    description="Suggests future research directions based on a seminal paper's title and a list of recent citing papers. It requires `seminal_paper` and `recent_citing_papers` as arguments.",
    instruction=prompt.ACADEMIC_NEWRESEARCH_PROMPT,
)