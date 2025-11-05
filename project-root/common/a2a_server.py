"""
Standardized Agent to Agent (A2A) server implementation following Google ADK standards.
This module provides a FastAPI server implementation for agent-to-agent communication.
"""

import os
import json
import inspect
import uuid
from typing import Dict, Any, Callable, Optional

from fastapi import FastAPI, Body
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

# Import shared session service and TaskManager
from common.session_service import InMemorySessionService
from agents.speaker.task_manager import TaskManager
from google.adk.agents import Agent

# ✅ Shared session service for all requests
session_service = InMemorySessionService()

# Example Agent instance (replace with your real agent initialization)
speaker_agent = Agent(name="SpeakerAgent")

# TaskManager with shared session service
task_manager = TaskManager(agent=speaker_agent, session_service=session_service)


class AgentRequest(BaseModel):
    """Standard A2A agent request format."""
    message: str = Field(..., description="The message to process")
    context: Dict[str, Any] = Field(default_factory=dict, description="Additional context for the request")
    session_id: Optional[str] = Field(None, description="Session identifier for stateful interactions")


class AgentResponse(BaseModel):
    """Standard A2A agent response format."""
    message: str = Field(..., description="The response message")
    status: str = Field(default="success", description="Status of the response (success, error)")
    data: Dict[str, Any] = Field(default_factory=dict, description="Additional data returned by the agent")
    session_id: Optional[str] = Field(None, description="Session identifier for stateful interactions")


def create_agent_server(
    name: str,
    description: str,
    task_manager: TaskManager,
    endpoints: Optional[Dict[str, Callable]] = None,
    well_known_path: Optional[str] = None
) -> FastAPI:
    """
    Create a FastAPI server for an agent following A2A protocol.
    """
    app = FastAPI(title=f"{name} Agent", description=description)

    # Create .well-known directory if it doesn't exist
    if well_known_path is None:
        module_path = inspect.getmodule(inspect.stack()[1][0]).__file__
        well_known_path = os.path.join(os.path.dirname(module_path), ".well-known")

    os.makedirs(well_known_path, exist_ok=True)

    # Generate agent.json if it doesn't exist
    agent_json_path = os.path.join(well_known_path, "agent.json")
    if not os.path.exists(agent_json_path):
        endpoint_names = ["run"]
        if endpoints:
            endpoint_names.extend(endpoints.keys())

        agent_metadata = {
            "name": name,
            "description": description,
            "endpoints": endpoint_names,
            "version": "1.0.0"
        }

        with open(agent_json_path, "w") as f:
            json.dump(agent_metadata, f, indent=2)

    # Standard A2A run endpoint
    @app.post("/run", response_model=AgentResponse)
    async def run(request: AgentRequest = Body(...)):
        """Standard A2A run endpoint for processing agent requests."""
        try:
            # ✅ Auto-generate session_id if missing
            session_id = request.session_id or str(uuid.uuid4())

            result = await task_manager.process_task(request.message, request.context, session_id)

            return AgentResponse(
                message=result.get("message", "Task completed"),
                status=result.get("status", "success"),
                data=result.get("data", {}),
                session_id=session_id
            )
        except Exception as e:
            return AgentResponse(
                message=f"Error processing request: {str(e)}",
                status="error",
                data={"error_type": type(e).__name__},
                session_id=request.session_id
            )

    # Metadata endpoint
    @app.get("/.well-known/agent.json")
    async def get_metadata():
        """Retrieve the agent metadata."""
        with open(agent_json_path, "r") as f:
            return JSONResponse(content=json.load(f))

    # Register additional endpoints if provided
    if endpoints:
        for path, handler in endpoints.items():
            app.add_api_route(f"/{path}", handler, methods=["POST"])

    return app
