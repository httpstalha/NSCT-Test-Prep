import os, pytest
os.environ["NSCT_DB"]=":memory:"
from fastapi.testclient import TestClient
from nsct_prep.api import app
from nsct_prep.cli import simulate, main

client=TestClient(app)

def test_health():
    r=client.get("/health"); assert r.status_code==200 and r.json()["questions"]>=300
def test_bank_stats():
    r=client.get("/bank/stats"); assert r.json()["total"]>=300
def test_full_session_flow():
    r=client.post("/sessions",json={"student":"test","total_questions":5,"minutes":30})
    assert r.status_code==200
    sid=r.json()["session_id"]; q=r.json()["question"]
    assert "answer_index" not in q
    for _ in range(5):
        r=client.post(f"/sessions/{sid}/answer",json={"choice":0})
        assert r.status_code==200
    r=client.post(f"/sessions/{sid}/submit")
    body=r.json(); assert body["attempted"]==5 and "summary_roman_urdu" in body
def test_event_and_pause():
    r=client.post("/sessions",json={"student":"t2","total_questions":5,"minutes":30})
    sid=r.json()["session_id"]
    assert client.post(f"/sessions/{sid}/event",json={"kind":"tab_switch"}).status_code==200
    assert client.post(f"/sessions/{sid}/pause").json()["state"]=="paused"
    assert client.post(f"/sessions/{sid}/resume").json()["state"]=="active"
def test_unknown_session_404():
    assert client.get("/sessions/nope/status").status_code==404
def test_leaderboard_endpoint():
    assert client.get("/leaderboard").status_code==200
@pytest.mark.parametrize("theta",[-1.5,0,1.5])
def test_simulate(theta):
    r=simulate(theta_true=theta,questions=30,seed=5)
    assert abs(r["theta"]-theta)<1.2
def test_cli_bank(capsys):
    assert main(["bank"])==0
    assert "total" in capsys.readouterr().out
