from agents.speaker.task_manager import TaskManager
from common.a2a_server import create_agent_server
from google.adk.agents import Agent
from google.adk.sessions import InMemorySessionService
from google.adk.artifacts.in_memory_artifact_service import InMemoryArtifactService

# Initialize agent
speaker_agent = Agent(name="SpeakerAgent")

# Initialize ADK services
session_service = InMemorySessionService()
artifact_service = InMemoryArtifactService()

# Initialize TaskManager with all required arguments
task_manager = TaskManager(
    agent=speaker_agent,
    session_service=session_service,
    artifact_service=artifact_service   # <-- Add this
)

# Create FastAPI app
app = create_agent_server(
    name="SpeakerAgent",
    description="Speaker Agent for TTS and chat via A2A",
    task_manager=task_manager
)
