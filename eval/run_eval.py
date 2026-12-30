"""Offline evaluation (synthetic, honest): does adaptive selection estimate
ability more accurately than a fixed-difficulty test of the same length?
Simulated students with known true theta answer via the 2PL model."""
import sys, os, json, random, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__),"..","src"))
from nsct_prep.questions import QuestionBank
from nsct_prep.engine import AdaptiveSession
from nsct_prep.irt import prob_correct, estimate_theta

def run_adaptive(bank, theta_true, n, rng):
    s=AdaptiveSession(bank,total_questions=n,minutes=600)
    q=s.start()
    while q is not None:
        p=prob_correct(theta_true,q.difficulty,q.discrimination)
        s.answer(q.answer_index if rng.random()<p else (q.answer_index+1)%len(q.options))
        q=s.next_question() if len(s.answers)<n else None
    return s.theta

def run_fixed(bank, theta_true, n, rng):
    fixed=sorted(bank.questions,key=lambda q:abs(q.difficulty))[:n]
    responses=[]
    for q in fixed:
        p=prob_correct(theta_true,q.difficulty,q.discrimination)
        responses.append((q.difficulty,q.discrimination,rng.random()<p))
    return estimate_theta(responses)[0]

def main():
    bank=QuestionBank(); rng=random.Random(11)
    thetas=[-2,-1.5,-1,-0.5,0,0.5,1,1.5,2]
    for n in (20,40):
        err_a=[]; err_f=[]
        for t in thetas:
            for rep in range(12):
                err_a.append(abs(run_adaptive(bank,t,n,rng)-t))
                err_f.append(abs(run_fixed(bank,t,n,rng)-t))
        mae_a=sum(err_a)/len(err_a); mae_f=sum(err_f)/len(err_f)
        print(f"questions={n}: adaptive theta MAE={mae_a:.3f} | fixed-test theta MAE={mae_f:.3f} "
              f"| adaptive better by {100*(mae_f-mae_a)/mae_f:.1f}%")
    print(f"question bank: {len(bank)} questions, domains={bank.domains()}")
    print("NOTE: synthetic simulation with known true ability; not a claim about real NSCT scores.")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
