import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app import agent_tracing, jobs_graph
from backend.tests.scripted_model import ScriptedChatModel

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_jobs_agent import (  # noqa: F401
    RESUME,
    add_app,
    agent,
    clock,
    fixed_today,
    research,
    run_now,
    run_of,
    upload_resume,
    web,
    writer,
)


def ready_app(client):
    upload_resume(client)
    return add_app(client)


from langchain_core.callbacks import BaseCallbackHandler


class Capture(BaseCallbackHandler):
    def __init__(self) -> None:
        self.seen: list[str] = []

    def _keep(self, *args, **kwargs) -> None:
        self.seen.append(repr(args) + repr(kwargs))

    def on_chain_start(self, serialized, inputs, **kwargs) -> None:
        self._keep(serialized, inputs, kwargs)

    def on_chain_end(self, outputs, **kwargs) -> None:
        self._keep(outputs, kwargs)

    def on_llm_start(self, serialized, prompts, **kwargs) -> None:
        self._keep(serialized, prompts, kwargs)

    def on_chat_model_start(self, serialized, messages, **kwargs) -> None:
        self._keep(serialized, messages, kwargs)

    def on_llm_end(self, response, **kwargs) -> None:
        self._keep(response, kwargs)

    def on_tool_start(self, serialized, input_str, **kwargs) -> None:
        self._keep(serialized, input_str, kwargs)

    def on_tool_end(self, output, **kwargs) -> None:
        self._keep(output, kwargs)


class Boom(BaseCallbackHandler):
    raise_error = True

    def on_chain_start(self, serialized, inputs, **kwargs) -> None:
        raise RuntimeError("trace failed")

    def on_chat_model_start(self, serialized, messages, **kwargs) -> None:
        raise RuntimeError("trace failed")


@pytest.fixture(autouse=True)
def reset():
    agent_tracing.set_handler_factory(None)
    jobs_graph.set_chat_model(None)
    yield
    agent_tracing.set_handler_factory(None)
    jobs_graph.set_chat_model(None)


def test_mask_trace_replaces_personal_values() -> None:
    agent_tracing.set_mask_values(
        resume=RESUME,
        profile={
            "name": "Alex Rivera",
            "email": "alex.rivera@example.com",
            "contact_information": "(415) 555-0134\n12 Oak Street, Apt 4",
        },
        people_names=["Casey Nguyen"],
    )
    masked = agent_tracing.mask_trace(
        data={
            "resume": RESUME,
            "nested": ["Alex Rivera", "casey note from Casey Nguyen", "other@example.com", "415-555-0100"],
        }
    )
    blob = str(masked)
    assert RESUME not in blob
    assert "Alex Rivera" not in blob
    assert "alex.rivera@example.com" not in blob
    assert "Casey Nguyen" not in blob
    assert "other@example.com" not in blob
    assert "[resume]" in blob
    assert "[my name]" in blob
    assert "[person]" in blob
    assert "[email]" in blob


def test_no_keys_means_no_handler(agent: TestClient) -> None:
    assert agent_tracing.handler_for_run("run", "app") is None
    assert agent.get("/api/jobs/agent/status").json()["tracing"] is False


def test_tracing_is_off_for_a_run_that_uses_a_resume(agent: TestClient) -> None:
    capture = Capture()
    agent_tracing.set_handler_factory(lambda: capture)
    jobs_graph.set_chat_model(
        ScriptedChatModel(
            script=[
                {"name": "read_resume", "args": {"reason": "Compare the resume."}},
                {"name": "finish", "args": {"reason": "Done."}},
            ]
        )
    )
    saved = ready_app(agent)
    run = run_of(agent, research(agent, saved["id"])["id"])
    assert run["state"] == "finished"
    assert capture.seen == []
    assert agent_tracing.handler_for_run("run", "app", resume_text=RESUME) is None


def test_handler_is_available_when_a_run_has_no_resume() -> None:
    capture = Capture()
    agent_tracing.set_handler_factory(lambda: capture)
    handler = agent_tracing.handler_for_run("run", "app", resume_text="")
    assert handler is not None


def test_raising_handler_does_not_fail_the_run(agent: TestClient) -> None:
    agent_tracing.set_handler_factory(lambda: Boom())
    jobs_graph.set_chat_model(ScriptedChatModel(script=[{"name": "finish", "args": {"reason": "Done."}}]))
    saved = ready_app(agent)
    run = run_of(agent, research(agent, saved["id"])["id"])
    assert run["state"] == "finished"
    assert run["research_mode"] == "agent"
