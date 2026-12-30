"""CLI: simulated adaptive mock, bank stats, leaderboard."""
from __future__ import annotations
import argparse, json, random
from .questions import QuestionBank
from .engine import AdaptiveSession
from .irt import prob_correct
from .summary import roman_urdu_summary

def simulate(theta_true=0.5, questions=40, seed=3, student="demo"):
    bank=QuestionBank(); rng=random.Random(seed)
    s=AdaptiveSession(bank,student=student,total_questions=questions,minutes=60)
    q=s.start()
    while q is not None:
        p=prob_correct(theta_true,q.difficulty,q.discrimination)
        choice=q.answer_index if rng.random()<p else (q.answer_index+1)%len(q.options)
        s.answer(choice)
        q=s.next_question() if len(s.answers)<questions else None
    return s.submit()

def main(argv=None):
    ap=argparse.ArgumentParser(prog="nsct-prep",description="NSCT adaptive mock-test platform")
    sub=ap.add_subparsers(dest="cmd",required=True)
    sub.add_parser("bank",help="question bank statistics")
    sim=sub.add_parser("simulate",help="run a simulated adaptive mock")
    sim.add_argument("--theta",type=float,default=0.5)
    sim.add_argument("--questions",type=int,default=40)
    sim.add_argument("--seed",type=int,default=3)
    args=ap.parse_args(argv)
    if args.cmd=="bank":
        print(json.dumps(QuestionBank().stats(),indent=2))
    elif args.cmd=="simulate":
        result=simulate(args.theta,args.questions,args.seed)
        print(json.dumps({k:result[k] for k in
              ("theta","score_100","correct","attempted","accuracy",
               "percentile_simulated","readiness")},indent=2))
        print(roman_urdu_summary(result))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
