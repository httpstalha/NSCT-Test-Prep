from __future__ import annotations
from dataclasses import dataclass, field, asdict
import time, uuid

DOMAINS = ["programming","dsa","databases","operating_systems","networks",
           "software_engineering","maths","verbal_analytical"]

@dataclass
class Question:
    id: str
    domain: str
    topic: str
    prompt: str
    options: list
    answer_index: int
    explanation: str
    difficulty: float          # IRT b parameter, roughly -2.5..2.5
    discrimination: float = 1.0  # IRT a parameter
    source: str = "curated"
    def public(self):
        d = asdict(self); d.pop("answer_index"); d.pop("explanation"); return d
    def check(self, idx): return idx == self.answer_index

@dataclass
class AnswerRecord:
    question_id: str; domain: str; topic: str; chosen: int; correct: bool
    seconds: float; difficulty: float; changes: int = 0; ts: float = field(default_factory=time.time)

@dataclass
class ProctorEvent:
    kind: str; ts: float = field(default_factory=time.time); detail: str = ""

def new_id(prefix="s"): return f"{prefix}-{uuid.uuid4().hex[:10]}"
