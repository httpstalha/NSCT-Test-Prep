import pytest, random
from nsct_prep.questions import QuestionBank
from nsct_prep.engine import AdaptiveSession
from nsct_prep.irt import prob_correct, estimate_theta
from nsct_prep.cli import simulate
from nsct_prep.models import DOMAINS

@pytest.fixture(scope="module")
def bank(): return QuestionBank()

@pytest.mark.parametrize("theta",[-2,-1.5,-1,-0.5,0,0.5,1,1.5,2])
@pytest.mark.parametrize("seed",[1,2,3])
def test_ability_recovery(theta,seed):
    r=simulate(theta_true=theta,questions=40,seed=seed)
    assert abs(r["theta"]-theta)<1.0

@pytest.mark.parametrize("domain",DOMAINS)
def test_domain_only_session(bank,domain):
    s=AdaptiveSession(bank,total_questions=8,minutes=30,domains=[domain])
    q=s.start()
    while q:
        assert q.domain==domain
        s.answer(q.answer_index)
        q=s.next_question() if len(s.answers)<8 else None
    assert s.submit()["attempted"]==8

@pytest.mark.parametrize("n",[5,10,20,40,60])
def test_session_lengths(bank,n):
    s=AdaptiveSession(bank,total_questions=n,minutes=120)
    q=s.start()
    while q:
        s.answer(q.answer_index)
        q=s.next_question() if len(s.answers)<n else None
    r=s.submit(); assert r["attempted"]==n and r["accuracy"]==1.0

@pytest.mark.parametrize("idx",range(0,397,17))
def test_every_nth_question_wellformed(bank,idx):
    q=bank.questions[idx]
    assert q.prompt.strip() and all(o.strip() for o in q.options)
    assert q.domain in DOMAINS

@pytest.mark.parametrize("correct_ratio",[0.0,0.25,0.5,0.75,1.0])
def test_theta_ordering_by_performance(correct_ratio):
    n=40; k=int(n*correct_ratio)
    responses=[(0,1,True)]*k+[(0,1,False)]*(n-k)
    theta,_=estimate_theta(responses)
    assert -3<theta<3
    if correct_ratio==1.0: assert theta>1.5
    if correct_ratio==0.0: assert theta<-1.5
    if correct_ratio==0.5: assert abs(theta)<0.2

def test_projected_score_improves(bank):
    s=AdaptiveSession(bank,total_questions=20,minutes=60); q=s.start()
    before=s.live_status()["projected_score_100"]
    for _ in range(10):
        s.answer(q.answer_index); q=s.next_question()
    assert s.live_status()["projected_score_100"]>before

def test_sections_tracked(bank):
    s=AdaptiveSession(bank,total_questions=16,minutes=60); q=s.start()
    while q:
        s.answer(q.answer_index)
        q=s.next_question() if len(s.answers)<16 else None
    sections=s.live_status()["sections"]
    assert sum(v["answered"] for v in sections.values())==16
