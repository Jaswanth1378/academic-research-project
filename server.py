import asyncio
import uuid
import json
import dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

dotenv.load_dotenv()

from academic_research.agent import root_agent
from google.adk.runners import InMemoryRunner
from google.genai import types

# --- Data Models for API ---
class Part(BaseModel):
    text: str

class Content(BaseModel):
    parts: list[Part]

# --- Custom JSON Serializer ---
def custom_json_serializer(obj):
    """Custom JSON serializer to handle sets and bytes safely."""
    if isinstance(obj, set):
        return list(obj)
    if isinstance(obj, bytes):
        try:
            return obj.decode("utf-8")
        except UnicodeDecodeError:
            return obj.hex()
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")

# --- FastAPI App Setup ---
app = FastAPI(title="Academic Research Agent Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

runner = InMemoryRunner(agent=root_agent, app_name="academic_research")
sessions = {}

# --- API Endpoints ---
@app.post("/sessions")
async def create_session():
    """Create a new agent session for frontend."""
    session_id = str(uuid.uuid4())
    session = await runner.session_service.create_session(
        app_name=runner.app_name, user_id="user"
    )
    sessions[session_id] = session.id
    print(f"✅ New session created. Frontend ID: {session_id}, Backend ID: {session.id}")
    return {"id": session_id}


async def run_agent_stream(session_id: str, message: Content):
    """Stream agent responses back to the frontend."""
    if session_id not in sessions:
        error_json = json.dumps({"error": "Session not found"})
        yield f"data: {error_json}\n\n"
        return

    real_session_id = sessions[session_id]

    # ✅ Only use parts, no metadata
    user_text = message.parts[0].text if message.parts else "Unknown Paper"
    user_content = types.Content(parts=[types.Part(text=user_text)])

    try:
        async for event in runner.run_async(
            user_id="user", session_id=real_session_id, new_message=user_content
        ):
            event_dict = event.dict()
            print("🔹 Event keys:", list(event_dict.keys()))
            event_json = json.dumps(event_dict, default=custom_json_serializer)
            yield f"data: {event_json}\n\n"
            await asyncio.sleep(0.01)

        # ✅ End of stream marker
        yield "data: [DONE]\n\n"

    except Exception as e:
        print(f"❌ Error during agent run: {e}")
        error_json = json.dumps({"error": str(e)})
        yield f"data: {error_json}\n\n"


@app.post("/sessions/{session_id}/run")
def run_session(session_id: str, message: Content):
    print(f"📩 Received message for session {session_id}: {message.parts[0].text}")
    return StreamingResponse(
        run_agent_stream(session_id, message),
        media_type="text/event-stream"
    )
