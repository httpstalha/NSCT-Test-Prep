# NSCT Test Prep

[![CI](https://github.com/httpstalha/NSCT-Test-Prep/actions/workflows/ci.yml/badge.svg)](https://github.com/httpstalha/NSCT-Test-Prep/actions/workflows/ci.yml)

An **adaptive mock-test platform for the NSCT** (National Skill Competency
Test) taken by Computer Science and Software Engineering graduates in
Pakistan. Instead of a fixed question paper, the test adapts to you in real
time: every answer re-estimates your ability using Item Response Theory
(IRT), and the next question is chosen to be maximally informative at your
current level — the same principle behind modern computerised adaptive tests.

## Why this exists

NSCT-style preparation usually means static PDFs and fixed mock papers. A
fixed paper wastes questions: strong students get bored on easy items, weak
students guess through hard ones, and the final score says little about
*which* topics are weak. This platform fixes that with:

- **Adaptive engine (2PL IRT)** — ability (theta) is re-estimated after every
  answer by MAP Newton–Raphson; the next item maximises Fisher information at
  your theta, balanced across all eight NSCT domains.
- **~400-question bank** — 96 curated questions across programming, DSA,
  databases, operating systems, networks, software engineering, maths and
  verbal/analytical reasoning, plus parameterised generators (arithmetic,
  sequences, probability, binary, code-output, complexity…) producing
  hundreds of unique auto-graded variants with worked explanations.
- **Real-time session state** — live projected score, percentile estimate,
  per-section progress, pace warnings ("you are averaging 120s/question,
  only 45s/question left"), pause/resume and auto-submit on timeout.
- **Practice-integrity signals** — tab switches, focus loss, copy/paste,
  answer changes and suspiciously fast correct answers feed an integrity
  score, so you know whether a mock score is trustworthy.
- **Analytics that tell you what to study next** — subject-wise mastery,
  weak-topic detection, readiness score and a generated 7-day revision plan
  targeting your weakest areas.
- **Persistence** — SQLite attempt history, leaderboard and daily streaks.
- **Roman Urdu summary** alongside the English result.
- **Fully offline** — no API keys, no external services.

## Architecture

```mermaid
flowchart LR
    UI["Streamlit UI"] --> ENG["Adaptive Session Engine"]
    API["FastAPI backend"] --> ENG
    CLI["CLI simulator"] --> ENG
    ENG --> IRT["IRT: theta estimation<br/>+ item selection"]
    ENG --> BANK["Question Bank<br/>curated + generated"]
    ENG --> PROC["Proctor<br/>integrity signals"]
    ENG --> ANA["Analytics<br/>mastery, weak topics,<br/>readiness, revision plan"]
    ANA --> DB[("SQLite<br/>attempts, leaderboard, streaks")]
```

## Quick start

```bash
pip install -r requirements.txt

# API (interactive docs at http://localhost:8000/docs)
PYTHONPATH=src uvicorn nsct_prep.api:app --reload

# Streamlit UI
streamlit run app/streamlit_app.py

# CLI: bank statistics and a simulated adaptive mock
PYTHONPATH=src python -m nsct_prep.cli bank
PYTHONPATH=src python -m nsct_prep.cli simulate --theta 0.8 --questions 40
```

Or with Docker:

```bash
docker compose up --build   # API on :8000, UI on :8501
```

## API overview

| Endpoint | Purpose |
| --- | --- |
| `POST /sessions` | Start an adaptive session, returns first question |
| `POST /sessions/{id}/answer` | Answer; returns feedback + next question + live status |
| `GET /sessions/{id}/status` | Real-time state: projection, pace, sections, warnings |
| `POST /sessions/{id}/event` | Record a proctoring event (tab switch, focus loss…) |
| `POST /sessions/{id}/pause` / `/resume` | Pause and resume the clock |
| `POST /sessions/{id}/submit` | Final result: score, mastery, weak topics, integrity, revision plan |
| `GET /leaderboard` | Best scores across students |
| `GET /students/{name}/history` | Attempt history, streak, best score |
| `GET /bank/stats` | Question-bank size by domain |

## How the adaptive engine works

Each question has an IRT difficulty `b` and discrimination `a`. The
probability of a correct answer at ability `theta` is the 2PL logistic
`P = 1 / (1 + exp(-a(theta - b)))`. After every answer, theta is re-estimated
by maximising the posterior (normal prior, Newton–Raphson), and the next
question is the unused item with the highest Fisher information
`a^2 P (1-P)` at the current theta, subject to per-domain quotas so every
NSCT section is covered. Scores are reported on a 0–100 scale with a
standard error, so you can see how precise the estimate is.

## Evaluation

`python eval/run_eval.py` runs an honest offline simulation: students with
known true ability answer through the 2PL model, and the adaptive test's
ability estimate is compared against a fixed-difficulty test of the same
length. Adaptive selection consistently estimates ability more accurately
(lower theta MAE), especially for strong and weak students whom a fixed
paper measures poorly. This is a synthetic simulation — it validates the
engine, it is not a claim about real NSCT scores. Percentiles are likewise
computed against a simulated cohort and labelled as such everywhere.

## Tests

```bash
python -m pytest -q
```

The suite covers the question bank (shape, uniqueness, domain coverage), IRT
math (probability, information, theta recovery, item selection), the session
state machine (pause/resume, timeout auto-submit, pace warnings, domain
balance, no repeated questions), analytics, proctoring signals, SQLite
persistence, the FastAPI endpoints and the CLI.

## Project layout

```
src/nsct_prep/
  models.py      Question / answer / proctor-event dataclasses
  questions.py   Curated seeds + parameterised generators + bank
  irt.py         2PL probability, theta estimation, item selection
  engine.py      Adaptive timed session state machine
  analytics.py   Mastery, weak topics, percentile, readiness, revision plan
  proctor.py     Practice-integrity signals and report
  store.py       SQLite attempts, leaderboard, streaks
  summary.py     English + Roman Urdu result summaries
  api.py         FastAPI backend
  cli.py         Command-line simulator
app/streamlit_app.py   Live mock-test UI
eval/run_eval.py       Adaptive vs fixed-test simulation
tests/                 Pytest suite
```

## Limitations

- Practice questions are original and NSCT-style; they are not official NSCT
  items, and scores do not predict an official result.
- Percentiles use a simulated cohort, not real candidate data.
- Integrity signals are self-reported by the client; this is a practice
  honesty tool, not a secure proctoring system.

## License

MIT — see [LICENSE](LICENSE).
