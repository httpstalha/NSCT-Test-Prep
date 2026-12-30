import pytest
from nsct_prep.models import AnswerRecord
from nsct_prep import analytics
from nsct_prep.proctor import Proctor
from nsct_prep.store import Store
from nsct_prep.summary import roman_urdu_summary, english_summary

def ans(domain="maths",topic="algebra",correct=True,seconds=30,changes=0):
    return AnswerRecord(question_id="q",domain=domain,topic=topic,chosen=0,
                        correct=correct,seconds=seconds,difficulty=0,changes=changes)

@pytest.mark.parametrize("theta,lo,hi",[(-2,0,10),(0,45,55),(2,90,100)])
def test_percentile(theta,lo,hi):
    assert lo<=analytics.percentile_estimate(theta)<=hi
def test_mastery():
    m=analytics.domain_mastery([ans(correct=True),ans(correct=False)])
    assert m["maths"]["accuracy"]==0.5 and m["maths"]["attempted"]==2
def test_weak_topics():
    answers=[ans(topic="algebra",correct=False)]*3+[ans(topic="sets",correct=True)]*3
    weak=analytics.weak_topics(answers)
    assert weak and weak[0]["topic"]=="maths/algebra"
def test_strong_topics():
    answers=[ans(topic="sets",correct=True)]*3
    assert analytics.strong_topics(answers)[0]["topic"]=="maths/sets"
def test_readiness_range():
    assert 0<=analytics.readiness_score(0,[ans()]*10)<=100
    assert analytics.readiness_score(2,[ans()]*40)>analytics.readiness_score(-2,[ans(correct=False)]*5)
def test_revision_plan_length():
    plan=analytics.revision_plan([ans(correct=False)]*5,days=7)
    assert len(plan)==7 and plan[-1]["activity"].startswith("Full")
def test_cohort_sim():
    c=analytics.simulate_cohort(500); assert len(c)==500 and c==sorted(c)

def test_proctor_clean():
    p=Proctor(); r=p.report([ans(seconds=40)]*10)
    assert r["integrity_score"]==100 and r["verdict"]=="clean"
def test_proctor_tab_switches():
    p=Proctor()
    for _ in range(5): p.tab_switch()
    r=p.report([ans()]*10)
    assert r["integrity_score"]<100 and r["flags"]
def test_proctor_fast_correct_flag():
    p=Proctor(); r=p.report([ans(seconds=1)]*5)
    assert r["fast_correct"]==5 and any("under" in f for f in r["flags"])
def test_proctor_copy_paste():
    p=Proctor(); p.copy_paste()
    assert p.report([ans()])["copy_paste"]==1

def fake_result(student="ali",score=80):
    return {"student":student,"session_id":"s1","theta":1.0,"score_100":score,
            "accuracy":0.8,"attempted":40,"correct":32,
            "integrity":{"integrity_score":95,"verdict":"clean"},"percentile_simulated":84.0,
            "readiness":75,"weak_topics":[]}
def test_store_roundtrip(tmp_path):
    st=Store(str(tmp_path/"t.db")); st.save_attempt(fake_result())
    assert st.best("ali")==80 and len(st.history("ali"))==1
    assert st.leaderboard()[0]["student"]=="ali"
    assert st.streak("ali")>=1
def test_store_leaderboard_order(tmp_path):
    st=Store(str(tmp_path/"t.db"))
    st.save_attempt(fake_result("ali",70)); st.save_attempt(fake_result("sara",90))
    assert st.leaderboard()[0]["student"]=="sara"
def test_summaries():
    r=fake_result()
    assert "score" in roman_urdu_summary(r).lower()
    assert "Score" in english_summary(r)
