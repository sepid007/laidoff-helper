import json

from backend.app import jobs_graph, money_ai


def test_writing_request_sets_store_false(monkeypatch) -> None:
    captured: dict = {}

    class FakeResponse:
        def read(self) -> bytes:
            return json.dumps({"choices": [{"message": {"content": "ok"}}]}).encode()

        def __enter__(self):
            return self

        def __exit__(self, *args) -> None:
            return None

    def fake_urlopen(request, timeout=0):
        captured["body"] = json.loads(request.data.decode())
        return FakeResponse()

    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(money_ai.urllib.request, "urlopen", fake_urlopen)
    money_ai.set_completer(None)
    assert money_ai.complete("system", "user") == "ok"
    assert captured["body"]["store"] is False


def test_research_model_sets_store_false(monkeypatch) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    jobs_graph.set_chat_model(None)
    model = jobs_graph._model(10)
    assert model.store is False
