import pytest
from fastapi.testclient import TestClient

from app.engine import evaluator
from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_evaluate_arithmetic():
    r = client.post("/evaluate", json={"expression": "2+3*4"})
    assert r.status_code == 200
    assert r.json()["result"] == "14"


def test_evaluate_simplifies():
    r = client.post("/evaluate", json={"expression": "(x^2-1)/(x-1)"})
    assert r.json()["result"] == "x + 1"


def test_numeric_value():
    r = client.post("/evaluate", json={"expression": "sqrt(2)"})
    assert r.json()["numeric"].startswith("1.414")


@pytest.mark.parametrize("bad", ["__import__('os')", "foo(3)", "2 +"])
def test_bad_input_returns_400(bad):
    r = client.post("/evaluate", json={"expression": bad})
    assert r.status_code == 400


def test_runaway_expression_times_out(monkeypatch):
    monkeypatch.setattr(evaluator, "TIMEOUT_SECONDS", 3.0)
    r = client.post("/evaluate", json={"expression": "9**9**9"})
    assert r.status_code == 408