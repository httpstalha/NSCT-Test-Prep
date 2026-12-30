import pytest
from nsct_prep.questions import QuestionBank
from nsct_prep.engine import AdaptiveSession, SessionError

@pytest.fixture(scope="module")
def bank(): return QuestionBank()

class FakeClock:
    def __init__(self): self.t=1000.0
    def __call__(self): return self.t
    def advance(self,s): self.t+=s

def make(bank,total=10,minutes=60,clock=None):
    s=AdaptiveSession(bank,total_questions=total,minutes=minutes,clock=clock or FakeClock())
    return s

def test_start_gives_question(bank):
    s=make(bank); q=s.start(); assert q is not None and s.state=="active"
def test_double_start_rejected(bank):
    s=make(bank); s.start()
    with pytest.raises(SessionError): s.start()
def test_answer_feedback(bank):
    s=make(bank); q=s.start(); fb=s.answer(q.answer_index)
    assert fb["correct"] and fb["answered"]==1 and fb["explanation"]
def test_wrong_answer(bank):
    s=make(bank); q=s.start(); fb=s.answer((q.answer_index+1)%4)
    assert not fb["correct"]
def test_theta_rises_with_correct_answers(bank):
    s=make(bank,total=15); q=s.start()
    for _ in range(10):
        s.answer(q.answer_index); q=s.next_question()
    assert s.theta>0.8
def test_theta_falls_with_wrong_answers(bank):
    s=make(bank,total=15); q=s.start()
    for _ in range(10):
        s.answer((q.answer_index+1)%4); q=s.next_question()
    assert s.theta<-0.8
def test_no_repeated_questions(bank):
    s=make(bank,total=30); q=s.start(); seen=[]
    while q:
        seen.append(q.id); s.answer(q.answer_index)
        q=s.next_question() if len(s.answers)<30 else None
    assert len(seen)==len(set(seen))==30
def test_domain_balance(bank):
    s=make(bank,total=40); q=s.start()
    while q:
        s.answer(q.answer_index)
        q=s.next_question() if len(s.answers)<40 else None
    from collections import Counter
    counts=Counter(a.domain for a in s.answers)
    assert len(counts)>=7 and max(counts.values())<=10
def test_pause_resume(bank):
    clock=FakeClock(); s=make(bank,clock=clock); s.start()
    clock.advance(60); s.pause(); clock.advance(600)
    assert s.elapsed()==pytest.approx(60)
    s.resume(); clock.advance(30); assert s.elapsed()==pytest.approx(90)
def test_timeout_auto_submit(bank):
    clock=FakeClock(); s=make(bank,minutes=1,clock=clock); q=s.start()
    clock.advance(120)
    with pytest.raises(SessionError): s.answer(q.answer_index)
    assert s.state=="submitted"
def test_live_status_fields(bank):
    s=make(bank); q=s.start(); s.answer(q.answer_index)
    st=s.live_status()
    for k in ("answered","projected_score_100","remaining_seconds","warnings","sections"):
        assert k in st
def test_pace_warning(bank):
    clock=FakeClock(); s=make(bank,total=40,minutes=15,clock=clock); q=s.start()
    for _ in range(6):
        clock.advance(120); s.answer(q.answer_index); q=s.next_question()
    assert any("Pace" in w for w in s.live_status()["warnings"])
def test_submit_result(bank):
    s=make(bank,total=5); q=s.start()
    while q:
        s.answer(q.answer_index)
        q=s.next_question() if len(s.answers)<5 else None
    r=s.submit()
    assert r["attempted"]==5 and r["correct"]==5 and "integrity" in r and "revision_plan" in r
def test_double_submit_rejected(bank):
    s=make(bank); s.start(); s.submit()
    with pytest.raises(SessionError): s.submit()
def test_answer_out_of_range(bank):
    s=make(bank); s.start()
    with pytest.raises(SessionError): s.answer(99)
def test_change_tracking(bank):
    s=make(bank); q=s.start()
    s.change_choice(0); s.change_choice(1); s.change_choice(2)
    s.answer(q.answer_index)
    assert s.answers[0].changes==2
