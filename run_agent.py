import sys, os, asyncio, dotenv
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from academic_research.agent import root_agent
from google.adk.runners import InMemoryRunner
from google.genai import types

dotenv.load_dotenv()

async def main():
    print("=== Academic Research Agent ===")
    seminal_paper_title = input("Enter the title of the seminal paper: ")
    print("\n[Processing... Please wait]\n")
    runner = InMemoryRunner(agent=root_agent, app_name="academic-research")
    try:
        session = await runner.session_service.create_session(app_name=runner.app_name, user_id="cli_user")
        content = types.Content(parts=[types.Part(text=seminal_paper_title)])
        async for event in runner.run_async(user_id=session.user_id, session_id=session.id, new_message=content):
            if event.content and event.content.parts and event.content.parts[0].text:
                print(event.content.parts[0].text, end="", flush=True)
    except Exception as e:
        print(f"\nError running agent: {e}")
        return
    print("\n\n=== END OF OUTPUT ===")

if __name__ == "__main__":
    asyncio.run(main())