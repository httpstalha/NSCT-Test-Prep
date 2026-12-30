"""Practice-integrity (anti-cheat) signals for mock sessions.

This is a *practice* tool: signals are reported back to the student so they
can judge whether a mock score is trustworthy. It does not lock anyone out.
"""
from __future__ import annotations
from .models import ProctorEvent

FAST_SECONDS = 3.0          # answering a real question faster than this is suspicious
TAB_SWITCH_WARN = 3
CHANGE_WARN = 8

class Proctor:
    def __init__(self):
        self.events=[]
    def record(self, kind, detail=""):
        ev=ProctorEvent(kind=kind, detail=detail); self.events.append(ev); return ev
    def tab_switch(self): return self.record("tab_switch")
    def focus_loss(self): return self.record("focus_loss")
    def fullscreen_exit(self): return self.record("fullscreen_exit")
    def copy_paste(self): return self.record("copy_paste")
    def count(self, kind): return sum(1 for e in self.events if e.kind==kind)
    def report(self, answers):
        fast=[a for a in answers if a.seconds < FAST_SECONDS]
        fast_correct=[a for a in fast if a.correct]
        changes=sum(a.changes for a in answers)
        flags=[]
        if self.count("tab_switch")>=TAB_SWITCH_WARN: flags.append(f"{self.count('tab_switch')} tab switches during the test")
        if self.count("focus_loss")>=TAB_SWITCH_WARN: flags.append(f"{self.count('focus_loss')} focus losses")
        if self.count("copy_paste"): flags.append(f"{self.count('copy_paste')} copy/paste attempts")
        if len(fast_correct)>=3: flags.append(f"{len(fast_correct)} correct answers in under {FAST_SECONDS:.0f}s each (possible guessing/lookup)")
        if changes>=CHANGE_WARN: flags.append(f"{changes} answer changes (low confidence pattern)")
        penalty=min(40, self.count("tab_switch")*4+self.count("focus_loss")*3
                    +self.count("copy_paste")*8+len(fast_correct)*3)
        integrity=max(0,100-penalty)
        verdict=("clean" if integrity>=90 else "mostly clean" if integrity>=70
                 else "questionable" if integrity>=50 else "unreliable score")
        return {"integrity_score":integrity,"verdict":verdict,"flags":flags,
                "tab_switches":self.count("tab_switch"),"focus_losses":self.count("focus_loss"),
                "copy_paste":self.count("copy_paste"),"fast_correct":len(fast_correct),
                "answer_changes":changes,"events":len(self.events)}
