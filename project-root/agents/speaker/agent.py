import os
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioConnectionParams, StdioServerParameters
from google.adk.models.lite_llm import LiteLlm

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '..', '.env'))

def create_agent():
    """Creates the TTS Speaker agent by connecting to ElevenLabs via uvx (MCP Tool)."""

    print("--- Initializing MCPToolset with StdioConnectionParams for ElevenLabs MCP ---")
    mcp_toolset = MCPToolset(
        connection_params=StdioConnectionParams(
            server_params=StdioServerParameters(
                command="uvx",
                args=["elevenlabs-mcp"],
                env={"ELEVENLABS_API_KEY": os.environ.get("ELEVENLABS_API_KEY", "")}
            )
        )
    )

    llm = LiteLlm(
        model="gemini/gemini-1.5-flash-latest",
        api_key=os.environ.get("GOOGLE_API_KEY", "")
    )

    agent_instance = Agent(
        name="tts_speaker_agent",
        description="Converts text to speech using ElevenLabs TTS MCP",
        instruction=(
            "You are a Text-to-Speech agent. Convert user text to speech audio files.\n"
            "IMPORTANT: When you output an audio file path, format it with backticks: `/path/to/file.mp3`"
        ),
        model=llm,
        tools=[mcp_toolset]
    )

    return agent_instance
