"""Roman Urdu + English result summaries."""
from __future__ import annotations

def roman_urdu_summary(result):
    weak=result.get("weak_topics") or []
    weak_txt=", ".join(w["topic"] for w in weak[:3]) or "koi khaas kamzor topic nahi"
    return (f"Tumhara score {result['score_100']}/100 hai "
            f"({result['correct']}/{result['attempted']} sahi, accuracy {int(result['accuracy']*100)}%). "
            f"Simulated cohort mein tum takreeban {result['percentile_simulated']}th percentile par ho. "
            f"Readiness {result['readiness']}/100 hai. Kamzor topics: {weak_txt}. "
            f"Integrity: {result['integrity']['verdict']} ({result['integrity']['integrity_score']}/100). "
            f"Revision plan tayyar hai — kamzor topics se shuru karo, phir full mock do.")

def english_summary(result):
    weak=result.get("weak_topics") or []
    weak_txt=", ".join(w["topic"] for w in weak[:3]) or "no major weak topic"
    return (f"Score {result['score_100']}/100 ({result['correct']}/{result['attempted']} correct, "
            f"{int(result['accuracy']*100)}% accuracy), ~{result['percentile_simulated']}th percentile "
            f"vs simulated cohort, readiness {result['readiness']}/100. Weak topics: {weak_txt}. "
            f"Integrity: {result['integrity']['verdict']} ({result['integrity']['integrity_score']}/100).")
