"""Streamlit UI: live adaptive mock with timer, pace warnings, proctor signals."""
import sys, time
sys.path.insert(0,"src")
import streamlit as st
from nsct_prep.questions import QuestionBank
from nsct_prep.engine import AdaptiveSession
from nsct_prep.summary import roman_urdu_summary

st.set_page_config(page_title="NSCT Test Prep", layout="wide")
st.title("NSCT Test Prep — Adaptive Mock Test")
st.caption("IRT-based adaptive questions, real-time pace tracking, integrity signals, weak-topic analytics.")

if "bank" not in st.session_state: st.session_state.bank=QuestionBank()
bank=st.session_state.bank
st.sidebar.metric("Question bank", len(bank))
st.sidebar.json(bank.stats()["by_domain"])

name=st.sidebar.text_input("Your name","student")
total=st.sidebar.slider("Questions",10,80,40)
minutes=st.sidebar.slider("Minutes",10,120,60)
if st.sidebar.button("Start mock test"):
    s=AdaptiveSession(bank,student=name,total_questions=total,minutes=minutes)
    st.session_state.session=s; st.session_state.question=s.start()
    st.session_state.result=None

s=st.session_state.get("session")
if s and st.session_state.get("result") is None:
    status=s.live_status()
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Answered",f"{status['answered']}/{status['total']}")
    c2.metric("Projected score",status["projected_score_100"])
    c3.metric("Time left (s)",int(status["remaining_seconds"]))
    c4.metric("Percentile (simulated)",status["percentile_simulated"])
    for w in status["warnings"]: st.warning(w)
    q=st.session_state.question
    if q:
        st.subheader(f"[{q.domain} · {q.topic}] {q.prompt}")
        choice=st.radio("Choose one",q.options,index=None,key=f"q-{q.id}-{status['answered']}")
        col1,col2,col3=st.columns(3)
        if col1.button("Submit answer") and choice is not None:
            fb=s.answer(q.options.index(choice))
            st.success("Correct!" if fb["correct"] else "Wrong — "+fb["explanation"])
            st.session_state.question=s.next_question() if fb["remaining_questions"] else None
            if st.session_state.question is None:
                st.session_state.result=s.submit()
            st.rerun()
        if col2.button("I switched tabs (honesty check)"):
            s.proctor.tab_switch(); st.info("Recorded as an integrity signal.")
        if col3.button("Finish now"):
            st.session_state.result=s.submit(); st.rerun()

result=st.session_state.get("result")
if result:
    st.header(f"Score: {result['score_100']}/100")
    st.write(roman_urdu_summary(result))
    st.subheader("Domain mastery"); st.json(result["domain_mastery"])
    st.subheader("Weak topics"); st.json(result["weak_topics"])
    st.subheader("Integrity report"); st.json(result["integrity"])
    st.subheader("7-day revision plan"); st.json(result["revision_plan"])
