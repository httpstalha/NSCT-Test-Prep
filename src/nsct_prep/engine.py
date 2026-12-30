"""Adaptive, timed, real-time mock-test session engine.

State machine: created -> active <-> paused -> submitted (manual or timeout).
Every answer re-estimates ability (theta) and the next question is chosen by
maximum Fisher information at the current theta, balanced across domains.
"""
from __future__ import annotations
import math, time
from collections import Counter
from .models import AnswerRecord, new_id, DOMAINS
from .irt import estimate_theta, select_next, theta_to_score, prob_correct
from .proctor import Proctor
from . import analytics

class SessionError(Exception): pass

class AdaptiveSession:
    def __init__(self, bank, student="student", total_questions=40,
                 minutes=60, domains=None, clock=time.time):
        self.id=new_id("sess"); self.bank=bank; self.student=student
        self.total=total_questions; self.budget_seconds=minutes*60
        self.domains=domains or DOMAINS; self.clock=clock
        self.state="created"; self.answers=[]; self.current=None
        self.theta=0.0; self.se=1.0; self.proctor=Proctor()
        self._started_at=None; self._paused_total=0.0; self._paused_at=None
        self._q_started_at=None; self._changes=0; self._pending_choice=None
        per_domain=math.ceil(total_questions/max(1,len(self.domains)))+2
        self.quota={d:per_domain for d in self.domains}

    # ---- lifecycle -------------------------------------------------------
    def start(self):
        if self.state!="created": raise SessionError(f"cannot start from {self.state}")
        self.state="active"; self._started_at=self.clock()
        return self.next_question()
    def pause(self):
        if self.state!="active": raise SessionError("only an active session can pause")
        self.state="paused"; self._paused_at=self.clock()
    def resume(self):
        if self.state!="paused": raise SessionError("only a paused session can resume")
        self._paused_total+=self.clock()-self._paused_at; self._paused_at=None
        self.state="active"; self._q_started_at=self.clock()
    def elapsed(self):
        if self._started_at is None: return 0.0
        end=self._paused_at if self.state=="paused" else self.clock()
        return max(0.0,end-self._started_at-self._paused_total)
    def remaining(self): return max(0.0,self.budget_seconds-self.elapsed())
    def timed_out(self): return self.state=="active" and self.remaining()<=0

    # ---- question flow ---------------------------------------------------
    def next_question(self):
        if self.state!="active": raise SessionError(f"session is {self.state}")
        if self.timed_out(): self.submit(auto=True); raise SessionError("time up: auto-submitted")
        if len(self.answers)>=self.total: return None
        used={a.question_id for a in self.answers}
        counts=Counter(a.domain for a in self.answers)
        pool=[q for q in self.bank.questions if q.domain in self.domains]
        q=select_next(pool,self.theta,used,counts,self.quota)
        self.current=q; self._q_started_at=self.clock()
        self._changes=0; self._pending_choice=None
        return q
    def change_choice(self, idx):
        """Record an answer change before final submission (proctor signal)."""
        if self._pending_choice is not None and idx!=self._pending_choice:
            self._changes+=1
        self._pending_choice=idx
    def answer(self, idx):
        if self.state!="active" or self.current is None:
            raise SessionError("no active question to answer")
        if self.timed_out():
            self.submit(auto=True); raise SessionError("time up: auto-submitted")
        q=self.current
        if not (0<=idx<len(q.options)): raise SessionError("choice out of range")
        secs=max(0.0,self.clock()-self._q_started_at)
        rec=AnswerRecord(question_id=q.id,domain=q.domain,topic=q.topic,chosen=idx,
                         correct=q.check(idx),seconds=round(secs,2),
                         difficulty=q.difficulty,changes=self._changes)
        self.answers.append(rec); self.current=None
        responses=[(self.bank.get(a.question_id).difficulty,
                    self.bank.get(a.question_id).discrimination,a.correct) for a in self.answers]
        self.theta,self.se=estimate_theta(responses)
        return {"correct":rec.correct,"explanation":q.explanation,
                "correct_index":q.answer_index,"theta":self.theta,
                "score_100":theta_to_score(self.theta),
                "answered":len(self.answers),"remaining_questions":self.total-len(self.answers)}

    # ---- real-time status ------------------------------------------------
    def live_status(self):
        done=len(self.answers); correct=sum(1 for a in self.answers if a.correct)
        elapsed=self.elapsed(); remaining=self.remaining()
        pace_needed=(remaining/max(1,self.total-done)) if done<self.total else 0
        avg_secs=(elapsed/done) if done else 0.0
        warnings=[]
        if done>=5 and avg_secs>pace_needed*1.25 and remaining>0:
            warnings.append(f"Pace warning: averaging {avg_secs:.0f}s/question, "
                            f"you have {pace_needed:.0f}s/question left. Speed up.")
        if remaining<300 and self.state=="active":
            warnings.append("Less than 5 minutes left.")
        # projected final score if ability stays at theta
        proj=theta_to_score(self.theta)
        section={}
        for d in self.domains:
            da=[a for a in self.answers if a.domain==d]
            section[d]={"answered":len(da),
                        "correct":sum(1 for a in da if a.correct),
                        "quota":self.quota.get(d,0)}
        return {"session_id":self.id,"state":self.state,"student":self.student,
                "answered":done,"total":self.total,"correct":correct,
                "accuracy":round(correct/done,3) if done else 0.0,
                "theta":self.theta,"standard_error":self.se,
                "projected_score_100":proj,
                "percentile_simulated":analytics.percentile_estimate(self.theta),
                "elapsed_seconds":round(elapsed,1),"remaining_seconds":round(remaining,1),
                "avg_seconds_per_question":round(avg_secs,1),
                "seconds_available_per_question":round(pace_needed,1),
                "warnings":warnings,"sections":section,
                "expected_correct_probability_next":round(prob_correct(self.theta,self.theta),3)}

    def submit(self, auto=False):
        if self.state=="submitted": raise SessionError("already submitted")
        self.state="submitted"; self.current=None
        result=analytics.result_summary(self.theta,self.se,self.answers)
        result.update({"session_id":self.id,"student":self.student,
                       "auto_submitted":auto,
                       "time_used_seconds":round(self.elapsed(),1),
                       "integrity":self.proctor.report(self.answers),
                       "revision_plan":analytics.revision_plan(self.answers)})
        return result
