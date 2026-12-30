"""FastAPI backend: real-time adaptive sessions over HTTP."""
from __future__ import annotations
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from .questions import QuestionBank
from .engine import AdaptiveSession, SessionError
from .store import Store
from .summary import roman_urdu_summary, english_summary

app=FastAPI(title="NSCT Test Prep", version="1.0.0",
            description="Adaptive NSCT mock-test platform: IRT ability estimation, "
                        "real-time session state, proctoring signals, analytics.")
BANK=QuestionBank()
SESSIONS={}
STORE=Store(os.environ.get("NSCT_DB","nsct_prep.db"))

class StartReq(BaseModel):
    student: str="student"; total_questions: int=40; minutes: int=60
class AnswerReq(BaseModel):
    choice: int
class EventReq(BaseModel):
    kind: str; detail: str=""

def _sess(sid):
    s=SESSIONS.get(sid)
    if s is None: raise HTTPException(404,"session not found")
    return s

@app.get("/health")
def health(): return {"status":"ok","questions":len(BANK)}
@app.get("/bank/stats")
def bank_stats(): return BANK.stats()
@app.post("/sessions")
def start(req: StartReq):
    s=AdaptiveSession(BANK,student=req.student,total_questions=req.total_questions,minutes=req.minutes)
    q=s.start(); SESSIONS[s.id]=s
    return {"session_id":s.id,"question":q.public() if q else None,"status":s.live_status()}
@app.get("/sessions/{sid}/status")
def status(sid: str): return _sess(sid).live_status()
@app.get("/sessions/{sid}/next")
def next_q(sid: str):
    s=_sess(sid)
    try: q=s.next_question()
    except SessionError as e: raise HTTPException(409,str(e))
    return {"question":q.public() if q else None,"status":s.live_status()}
@app.post("/sessions/{sid}/answer")
def answer(sid: str, req: AnswerReq):
    s=_sess(sid)
    try: fb=s.answer(req.choice)
    except SessionError as e: raise HTTPException(409,str(e))
    nxt=None
    if fb["remaining_questions"]>0:
        try:
            q=s.next_question(); nxt=q.public() if q else None
        except SessionError: nxt=None
    return {"feedback":fb,"next_question":nxt,"status":s.live_status()}
@app.post("/sessions/{sid}/event")
def event(sid: str, req: EventReq):
    s=_sess(sid); s.proctor.record(req.kind,req.detail)
    return {"recorded":req.kind,"events":len(s.proctor.events)}
@app.post("/sessions/{sid}/pause")
def pause(sid: str):
    s=_sess(sid)
    try: s.pause()
    except SessionError as e: raise HTTPException(409,str(e))
    return s.live_status()
@app.post("/sessions/{sid}/resume")
def resume(sid: str):
    s=_sess(sid)
    try: s.resume()
    except SessionError as e: raise HTTPException(409,str(e))
    return s.live_status()
@app.post("/sessions/{sid}/submit")
def submit(sid: str):
    s=_sess(sid)
    try: result=s.submit()
    except SessionError as e: raise HTTPException(409,str(e))
    STORE.save_attempt(result)
    result["summary_en"]=english_summary(result)
    result["summary_roman_urdu"]=roman_urdu_summary(result)
    return result
@app.get("/leaderboard")
def leaderboard(limit: int=10): return STORE.leaderboard(limit)
@app.get("/students/{student}/history")
def history(student: str): return {"history":STORE.history(student),
                                   "streak_days":STORE.streak(student),
                                   "best_score":STORE.best(student)}
