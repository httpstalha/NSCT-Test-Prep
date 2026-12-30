"""SQLite persistence: attempts, leaderboard, streaks."""
from __future__ import annotations
import json, sqlite3, time
from datetime import date, timedelta

class Store:
    def __init__(self, path="nsct_prep.db"):
        self.conn=sqlite3.connect(path, check_same_thread=False); self.conn.row_factory=sqlite3.Row
        self.conn.executescript("""
        CREATE TABLE IF NOT EXISTS attempts(
          id INTEGER PRIMARY KEY AUTOINCREMENT, student TEXT, session_id TEXT,
          theta REAL, score REAL, accuracy REAL, attempted INT, correct INT,
          integrity INT, ts REAL, result_json TEXT);
        CREATE INDEX IF NOT EXISTS idx_attempts_student ON attempts(student);
        """); self.conn.commit()
    def save_attempt(self, result):
        cur=self.conn.execute(
            "INSERT INTO attempts(student,session_id,theta,score,accuracy,attempted,correct,integrity,ts,result_json)"
            " VALUES(?,?,?,?,?,?,?,?,?,?)",
            (result["student"],result["session_id"],result["theta"],result["score_100"],
             result["accuracy"],result["attempted"],result["correct"],
             result["integrity"]["integrity_score"],time.time(),json.dumps(result)))
        self.conn.commit(); return cur.lastrowid
    def history(self, student, limit=20):
        rows=self.conn.execute("SELECT * FROM attempts WHERE student=? ORDER BY ts DESC LIMIT ?",
                               (student,limit)).fetchall()
        return [dict(r) for r in rows]
    def leaderboard(self, limit=10):
        rows=self.conn.execute(
            "SELECT student, MAX(score) best, AVG(score) avg_score, COUNT(*) attempts"
            " FROM attempts GROUP BY student ORDER BY best DESC LIMIT ?",(limit,)).fetchall()
        return [{"student":r["student"],"best_score":r["best"],
                 "avg_score":round(r["avg_score"],1),"attempts":r["attempts"]} for r in rows]
    def streak(self, student, today=None):
        today=today or date.today()
        rows=self.conn.execute("SELECT DISTINCT date(ts,'unixepoch','localtime') d FROM attempts WHERE student=?",
                               (student,)).fetchall()
        days={r["d"] for r in rows}; streak=0; cursor=today
        if cursor.isoformat() not in days: cursor-=timedelta(days=1)
        while cursor.isoformat() in days:
            streak+=1; cursor-=timedelta(days=1)
        return streak
    def best(self, student):
        r=self.conn.execute("SELECT MAX(score) b FROM attempts WHERE student=?",(student,)).fetchone()
        return r["b"]
    def close(self): self.conn.close()
