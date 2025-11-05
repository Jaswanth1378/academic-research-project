"""
Shared in-memory session service for all agents.
"""

class InMemorySessionService:
    def __init__(self):
        self.sessions = {}

    async def create_session(self, session_id: str):
        self.sessions[session_id] = {}
        return self.sessions[session_id]

    async def get_session(self, session_id: str):
        return self.sessions.get(session_id)

    async def delete_session(self, session_id: str):
        return self.sessions.pop(session_id, None) is not None
