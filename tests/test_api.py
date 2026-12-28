# pylint: disable=missing-class-docstring,missing-function-docstring,unused-argument
from fastapi.testclient import TestClient
from api import main

class Fake:
    def answer(self, question, history):
        return {"answer": "ok", "citations": [{"source": "a.pdf", "page": 1, "snippet": "x"}]}

client = TestClient(main.app)

def test_health():
    assert client.get("/health").status_code == 200

def test_not_ready():
    main.state["handler"] = None
    assert client.get("/ready").status_code == 503

def test_ask_has_citations():
    main.state["handler"] = Fake()
    r = client.post("/ask", json={"question": "hi"})
    assert r.json()["citations"][0]["page"] == 1

def test_empty_question():
    assert client.post("/ask", json={"question": ""}).status_code == 422
