"""Mastery, weak-topic detection, percentile, readiness and revision plans."""
from __future__ import annotations
import math, random
from collections import defaultdict
from .irt import theta_to_score

def domain_mastery(answers):
    agg=defaultdict(lambda:[0,0,0.0])
    for a in answers:
        agg[a.domain][0]+=1; agg[a.domain][1]+=1 if a.correct else 0; agg[a.domain][2]+=a.seconds
    out={}
    for d,(n,c,secs) in agg.items():
        out[d]={"attempted":n,"correct":c,"accuracy":round(c/n,3) if n else 0.0,
                "avg_seconds":round(secs/n,1) if n else 0.0}
    return out

def topic_mastery(answers):
    agg=defaultdict(lambda:[0,0])
    for a in answers:
        agg[(a.domain,a.topic)][0]+=1; agg[(a.domain,a.topic)][1]+=1 if a.correct else 0
    return {f"{d}/{t}":{"attempted":n,"correct":c,"accuracy":round(c/n,3)}
            for (d,t),(n,c) in agg.items()}

def weak_topics(answers, min_attempts=2, threshold=0.6):
    tm=topic_mastery(answers)
    weak=[{"topic":k,**v} for k,v in tm.items()
          if v["attempted"]>=min_attempts and v["accuracy"]<threshold]
    return sorted(weak,key=lambda w:(w["accuracy"],-w["attempted"]))

def strong_topics(answers, min_attempts=2, threshold=0.85):
    tm=topic_mastery(answers)
    return sorted([{"topic":k,**v} for k,v in tm.items()
                   if v["attempted"]>=min_attempts and v["accuracy"]>=threshold],
                  key=lambda w:-w["accuracy"])

def percentile_estimate(theta, cohort_mean=0.0, cohort_sd=1.0):
    """Percentile of theta in a normal simulated cohort (honest estimate,
    labelled as simulated wherever shown)."""
    z=(theta-cohort_mean)/cohort_sd
    return round(50*(1+math.erf(z/math.sqrt(2))),1)

def simulate_cohort(n=2000, seed=7, mean=0.0, sd=1.0):
    rng=random.Random(seed); return sorted(rng.gauss(mean,sd) for _ in range(n))

def readiness_score(theta, answers, target_theta=0.8):
    """0-100 readiness: ability vs target (60%), coverage of domains (20%),
    recent accuracy (20%)."""
    ability=max(0.0,min(1.0,(theta+2.5)/(target_theta+2.5)))
    domains={a.domain for a in answers}
    coverage=min(1.0,len(domains)/8)
    acc=(sum(1 for a in answers if a.correct)/len(answers)) if answers else 0.0
    return round(100*(0.6*ability+0.2*coverage+0.2*acc),1)

def revision_plan(answers, days=7, minutes_per_day=90):
    weak=weak_topics(answers)
    mastery=domain_mastery(answers)
    ranked=sorted(mastery.items(),key=lambda kv:kv[1]["accuracy"])
    focus=[d for d,_ in ranked[:4]] or ["programming","dsa"]
    plan=[]
    for day in range(1,days+1):
        domain=focus[(day-1)%len(focus)]
        topics=[w["topic"] for w in weak if w["topic"].startswith(domain+"/")]
        plan.append({"day":day,"domain":domain,"minutes":minutes_per_day,
                     "focus_topics":topics[:3] or [f"{domain} fundamentals"],
                     "activity":"30 min concept revision + 25 adaptive questions + review every mistake"
                     if day<days else "Full timed mock test + integrity review + weak-topic re-check"})
    return plan

def result_summary(theta, se, answers):
    n=len(answers); c=sum(1 for a in answers if a.correct)
    return {"theta":theta,"standard_error":se,"score_100":theta_to_score(theta),
            "attempted":n,"correct":c,"accuracy":round(c/n,3) if n else 0.0,
            "percentile_simulated":percentile_estimate(theta),
            "readiness":readiness_score(theta,answers),
            "domain_mastery":domain_mastery(answers),
            "weak_topics":weak_topics(answers),"strong_topics":strong_topics(answers)}
