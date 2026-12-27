"""The AI is replaced by a scripted fake, so no key or network is needed."""
from pathlib import Path

import pytest
from google.genai import types
from streamlit.testing.v1 import AppTest

from itcguard import agent, db, ui
from itcguard.matching import totals
from tests.test_matching import inv, run

APP = str(Path(__file__).parent.parent / "app.py")


class FakeClient:
    def __init__(self, final):
        self.final, self.turn, self.models = final, 0, self

    def generate_content(self, **kwargs):
        self.turn += 1
        if self.turn == 1:
            part = types.Part(function_call=types.FunctionCall(name="get_invoice", args={}))
        else:
            part = types.Part(text=self.final)
        return types.GenerateContentResponse(
            candidates=[types.Candidate(content=types.Content(role="model", parts=[part]))])


def results():
    return run([inv()], [])


def test_agent_reads_then_answers():
    reply = "EXPLANATION: Rs 180.00 is not in GSTR-2B.\nMESSAGE: Please check."
    explanation, message, used = agent.run_agent(FakeClient(reply), results()[0], results())
    assert used == ["get_invoice"] and "180" in explanation and message == "Please check."


def test_agent_rejects_invented_amount():
    reply = "EXPLANATION: Rs 999 is at risk.\nMESSAGE: Please check."
    with pytest.raises(ValueError, match="not in the records"):
        agent.run_agent(FakeClient(reply), results()[0], results())


def test_log_is_per_session(tmp_path):
    path = str(tmp_path / "d.db")
    db.log_decision(path, "me", "data", results()[0], "approved", "hi")
    assert len(db.history(path, "me", "data")) == 1
    assert db.history(path, "someone else", "data") == []


def test_app_without_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    app = AppTest.from_file(APP, default_timeout=30).run()
    assert not app.error and not app.exception
    app.sidebar.button[0].click().run()
    assert not app.error and not app.exception
    next(b for b in app.button if b.label == "Approve").click().run()
    assert not app.exception
    assert any("approved" in i.value for i in app.info)


def test_board_shows_total_and_escapes_names():
    rows = results()
    rows[0]["supplier_name"] = "<script>alert(1)</script>"
    html = ui.board(totals(rows), rows)
    assert 'data-to="180.00"' in html and "<script>alert" not in html
