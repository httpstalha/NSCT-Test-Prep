"""2PL Item Response Theory: ability (theta) estimation + item selection."""
from __future__ import annotations
import math

def prob_correct(theta, difficulty, discrimination=1.0):
    z = discrimination*(theta-difficulty)
    if z > 35: return 1.0
    if z < -35: return 0.0
    return 1.0/(1.0+math.exp(-z))

def fisher_information(theta, difficulty, discrimination=1.0):
    p = prob_correct(theta, difficulty, discrimination)
    return discrimination**2 * p * (1-p)

def estimate_theta(responses, prior_mean=0.0, prior_sd=1.0, iters=60):
    """MAP estimate of theta from [(difficulty, discrimination, correct), ...].
    Newton-Raphson on log-posterior with a normal prior (keeps theta finite
    for all-correct / all-wrong patterns). Returns (theta, standard_error)."""
    theta = prior_mean
    for _ in range(iters):
        grad = -(theta-prior_mean)/prior_sd**2
        info = 1.0/prior_sd**2
        for b,a,correct in responses:
            p = prob_correct(theta,b,a)
            grad += a*((1.0 if correct else 0.0)-p)
            info += a*a*p*(1-p)
        step = grad/info
        theta += max(-1.0,min(1.0,step))
        theta = max(-4.0,min(4.0,theta))
        if abs(step) < 1e-7: break
    info = 1.0/prior_sd**2 + sum(fisher_information(theta,b,a) for b,a,_ in responses)
    return round(theta,4), round(1.0/math.sqrt(info),4)

def theta_to_score(theta, lo=0, hi=100):
    """Map theta (-3..3 typical) onto a 0-100 reporting scale (logistic)."""
    return round(lo + (hi-lo)/(1.0+math.exp(-1.1*theta)),1)

def select_next(candidates, theta, used_ids, domain_counts=None, domain_quota=None):
    """Pick the unused item with max Fisher information at theta, honouring an
    optional per-domain quota so sections stay balanced."""
    best=None; best_info=-1.0
    for q in candidates:
        if q.id in used_ids: continue
        if domain_quota and domain_counts is not None:
            if domain_counts.get(q.domain,0) >= domain_quota.get(q.domain,10**9): continue
        info=fisher_information(theta,q.difficulty,q.discrimination)
        if info>best_info: best,best_info=q,info
    if best is None and domain_quota:  # quota exhausted everywhere: relax
        return select_next(candidates,theta,used_ids)
    return best
