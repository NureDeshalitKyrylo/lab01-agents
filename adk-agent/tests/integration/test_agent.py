"""Наскрізна перевірка потребує ключа Gemini та доступу до API."""

import os

import pytest
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from app.agent import root_agent


@pytest.mark.skipif(
    not (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")),
    reason="Потрібен ключ Gemini API",
)
def test_agent_returns_recipe():
    sessions = InMemorySessionService()
    session = sessions.create_session_sync(app_name="test", user_id="test_user")
    runner = Runner(agent=root_agent, session_service=sessions, app_name="test")
    message = types.Content(
        role="user",
        parts=[types.Part.from_text(text="Створи рецепт овочевого супу на 2 порції.")],
    )
    events = list(
        runner.run(user_id="test_user", session_id=session.id, new_message=message)
    )
    assert any(
        event.content
        and event.content.parts
        and any(part.text for part in event.content.parts)
        for event in events
    )
