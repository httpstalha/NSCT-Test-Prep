import pytest, math
from nsct_prep.irt import prob_correct, fisher_information, estimate_theta, theta_to_score, select_next
from nsct_prep.questions import QuestionBank

@pytest.mark.parametrize("theta",[-3,-2,-1,0,1,2,3])
def test_prob_at_difficulty_is_half(theta):
    assert prob_correct(theta,theta)==pytest.approx(0.5)
@pytest.mark.parametrize("theta",[-2,-1,0,1,2])
def test_prob_monotonic(theta):
    assert prob_correct(theta+0.5,0)>prob_correct(theta,0)
def test_prob_bounds():
    assert 0<prob_correct(-4,2)<0.01 and prob_correct(4,-2)>0.99
def test_information_peaks_at_difficulty():
    assert fisher_information(0,0)>fisher_information(0,2)
    assert fisher_information(1,1)>fisher_information(1,-1)
def test_theta_all_correct_high():
    theta,se=estimate_theta([(0,1,True)]*20); assert theta>1.5 and se<0.6
def test_theta_all_wrong_low():
    theta,se=estimate_theta([(0,1,False)]*20); assert theta<-1.5
def test_theta_mixed_near_zero():
    theta,_=estimate_theta([(0,1,True),(0,1,False)]*10); assert abs(theta)<0.3
def test_theta_harder_items_raise_estimate():
    easy,_=estimate_theta([(-2,1,True)]*10); hard,_=estimate_theta([(2,1,True)]*10)
    assert hard>easy
def test_se_shrinks_with_more_items():
    _,se5=estimate_theta([(0,1,True)]*5); _,se40=estimate_theta([(0,1,True)]*40)
    assert se40<se5
@pytest.mark.parametrize("theta,lo,hi",[(-3,0,15),(0,45,55),(3,85,100)])
def test_score_mapping(theta,lo,hi):
    assert lo<=theta_to_score(theta)<=hi
def test_select_next_picks_informative():
    bank=QuestionBank(); q=select_next(bank.questions,0.0,set())
    assert abs(q.difficulty)<0.6
def test_select_next_skips_used():
    bank=QuestionBank(); q1=select_next(bank.questions,0.0,set())
    q2=select_next(bank.questions,0.0,{q1.id}); assert q2.id!=q1.id
def test_select_next_quota():
    bank=QuestionBank()
    counts={d:99 for d in bank.domains()}; counts["maths"]=0
    quota={d:5 for d in bank.domains()}
    q=select_next(bank.questions,0.0,set(),counts,quota)
    assert q.domain=="maths"
