"""
SQLite database layer for DebugMentor.
Provides persistent storage for users, problems, submissions, and results.
Uses Python's built-in sqlite3 module (no extra dependencies).
"""

import sqlite3
import hashlib
import bcrypt
import os
import json
import time
from typing import Optional, List, Dict, Any
from contextlib import contextmanager

# Database file location (same directory as this module)
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "debugmentor.db")

# ─── Password hashing ──────────────────────────────────────────

_LEGACY_SALT = "debugmentor-salt-2024"

def hash_password(password: str) -> str:
    """Hash a password with bcrypt (auto-generates per-user salt, 12 rounds)."""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(rounds=12)).decode('utf-8')

def verify_password(password: str, password_hash: str) -> bool:
    """Verify password. Supports both bcrypt ($2b$...) and legacy SHA-256 hashes."""
    if password_hash.startswith('$2b$'):
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    return hashlib.sha256(f"{_LEGACY_SALT}{password}".encode()).hexdigest() == password_hash

def migrate_password_if_needed(user_id: int, password: str, stored_hash: str):
    """If stored hash is legacy SHA-256, re-hash with bcrypt and update DB."""
    if not stored_hash.startswith('$2b$'):
        new_hash = hash_password(password)
        with get_db() as conn:
            conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (new_hash, user_id))

# ─── Connection helper ──────────────────────────────────────────

@contextmanager
def get_db():
    """Context manager for database connections. Returns rows as dicts."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

# ─── Schema creation ───────────────────────────────────────────

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL,
    email       TEXT    NOT NULL UNIQUE,
    password_hash TEXT  NOT NULL,
    role        TEXT    NOT NULL DEFAULT 'student',
    status      TEXT    NOT NULL DEFAULT 'active',
    batch       TEXT    DEFAULT '',
    score       INTEGER DEFAULT 0,
    solved      INTEGER DEFAULT 0,
    streak      INTEGER DEFAULT 0,
    last_active_date TEXT DEFAULT '',
    joined      TEXT    DEFAULT '',
    submissions_count INTEGER DEFAULT 0,
    created_at  REAL    DEFAULT (strftime('%s','now'))
);

CREATE TABLE IF NOT EXISTS problems (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    title           TEXT    NOT NULL,
    lang            TEXT    NOT NULL DEFAULT 'Python',
    diff            TEXT    NOT NULL DEFAULT 'Easy',
    subs            INTEGER DEFAULT 0,
    fix_rate        INTEGER DEFAULT 0,
    time_limit      INTEGER DEFAULT 45,
    desc            TEXT    DEFAULT '',
    hints_json      TEXT    DEFAULT '[]',
    test_cases_json TEXT    DEFAULT '[]',
    function_name   TEXT    DEFAULT 'main',
    buggy_code      TEXT    DEFAULT '',
    created_at      REAL    DEFAULT (strftime('%s','now'))
);

CREATE TABLE IF NOT EXISTS submissions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER,
    problem_id  INTEGER,
    code        TEXT    NOT NULL,
    language    TEXT    NOT NULL DEFAULT 'Python',
    status      TEXT    NOT NULL DEFAULT 'pending',
    problem_desc TEXT   DEFAULT '',
    created_at  REAL    DEFAULT (strftime('%s','now')),
    FOREIGN KEY (user_id)    REFERENCES users(id),
    FOREIGN KEY (problem_id) REFERENCES problems(id)
);

CREATE TABLE IF NOT EXISTS results (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    submission_id     INTEGER NOT NULL,
    fixed_code        TEXT    DEFAULT '',
    explanation       TEXT    DEFAULT '',
    root_cause        TEXT    DEFAULT '',
    concept_learned   TEXT    DEFAULT '',
    confidence        INTEGER DEFAULT 0,
    tests_passed      INTEGER DEFAULT 0,
    test_results_json TEXT    DEFAULT '[]',
    attempts          INTEGER DEFAULT 0,
    agent_used        INTEGER DEFAULT 0,
    execution_time    REAL    DEFAULT 0,
    created_at        REAL    DEFAULT (strftime('%s','now')),
    FOREIGN KEY (submission_id) REFERENCES submissions(id)
);

CREATE TABLE IF NOT EXISTS reset_codes (
    email       TEXT    PRIMARY KEY,
    code        TEXT    NOT NULL,
    created_at  REAL    DEFAULT (strftime('%s','now'))
);
"""

def create_tables():
    """Create all tables if they don't exist."""
    with get_db() as conn:
        conn.executescript(SCHEMA)
        # Migration: add concept_learned column if it doesn't exist yet
        try:
            conn.execute("ALTER TABLE results ADD COLUMN concept_learned TEXT DEFAULT ''")
        except Exception:
            pass  # Column already exists
        # Migration: add last_active_date column for streak tracking
        try:
            conn.execute("ALTER TABLE users ADD COLUMN last_active_date TEXT DEFAULT ''")
        except Exception:
            pass  # Column already exists

# ─── Seed data ─────────────────────────────────────────────────

SEED_USERS = [
    {"name": "Ravi Kumar",      "email": "student@pvp.edu",     "password": "password", "role": "student",     "batch": "CSE-A", "score": 340, "solved": 8, "streak": 5, "joined": "Jan 2024", "submissions_count": 24},
    {"name": "Dr. Priya Sharma","email": "instructor@pvp.edu",  "password": "password", "role": "instructor",  "batch": "",      "score": 0,   "solved": 0, "streak": 0, "joined": "Jan 2024", "submissions_count": 0},
    {"name": "Ravi Kumar",      "email": "ravi@pvp.edu",        "password": "password", "role": "student",     "batch": "CSE-A", "score": 340, "solved": 8, "streak": 5, "joined": "Jan 2024", "submissions_count": 24},
    {"name": "Priya Mehta",     "email": "priya@pvp.edu",       "password": "password", "role": "student",     "batch": "CSE-A", "score": 310, "solved": 7, "streak": 3, "joined": "Jan 2024", "submissions_count": 19},
    {"name": "Arjun Singh",     "email": "arjun@pvp.edu",       "password": "password", "role": "student",     "batch": "CSE-B", "score": 290, "solved": 6, "streak": 7, "joined": "Feb 2024", "submissions_count": 21},
    {"name": "Sita Reddy",      "email": "sita@pvp.edu",        "password": "password", "role": "student",     "batch": "CSE-A", "score": 260, "solved": 5, "streak": 2, "joined": "Jan 2024", "submissions_count": 14, "status": "blocked"},
    {"name": "Kiran Teja",      "email": "kiran@pvp.edu",       "password": "password", "role": "student",     "batch": "CSE-B", "score": 240, "solved": 5, "streak": 4, "joined": "Feb 2024", "submissions_count": 16},
    {"name": "Ananya Das",      "email": "ananya@pvp.edu",      "password": "password", "role": "student",     "batch": "CSE-C", "score": 210, "solved": 4, "streak": 0, "joined": "Mar 2024", "submissions_count": 12},
    {"name": "Rohit Sharma",    "email": "rohit@pvp.edu",       "password": "password", "role": "student",     "batch": "CSE-B", "score": 190, "solved": 4, "streak": 1, "joined": "Feb 2024", "submissions_count": 9, "status": "blocked"},
    {"name": "Deepa Nair",      "email": "deepa@pvp.edu",       "password": "password", "role": "student",     "batch": "CSE-C", "score": 160, "solved": 3, "streak": 0, "joined": "Mar 2024", "submissions_count": 7},
]

SEED_PROBLEMS = [
    {
        "title": "Binary Search Boundary Error",
        "lang": "Python",
        "diff": "Easy",
        "subs": 24,
        "fix_rate": 79,
        "time_limit": 45,
        "desc": "Fix the loop termination condition causing infinite loop on edge inputs.",
        "hints": ["Check what happens when target is at the boundaries", "The search window must always shrink", "What value should left and right converge to?"],
        "test_cases": [
            {"input": "[1,3,5,7,9], 7", "expected_output": "3"},
            {"input": "[2,4,6,8], 1", "expected_output": "-1"},
            {"input": "[1], 1", "expected_output": "0"},
            {"input": "[], 5", "expected_output": "-1"},
            {"input": "[1,3,5], 1", "expected_output": "0"},
            {"input": "[1,3,5], 5", "expected_output": "2"}
        ],
        "function_name": "binary_search",
        "buggy_code": "def binary_search(arr, target):\n    # TODO: Implement binary search\n    # Return the index of target in sorted array arr, or -1 if not found\n    # Hint: Use two pointers (left, right) and narrow the search range\n    pass\n"
    },
    {
        "title": "Array Bounds Violation",
        "lang": "C",
        "diff": "Easy",
        "subs": 18,
        "fix_rate": 67,
        "time_limit": 30,
        "desc": "Pointer arithmetic exceeds allocated buffer on large input arrays.",
        "hints": ["Count from 0 in C arrays", "n elements means valid indices 0 to n-1"],
        "test_cases": [
            {"input": "5\n1 2 3 4 5", "expected_output": "15"},
            {"input": "3\n10 20 30", "expected_output": "60"}
        ],
        "function_name": "array_sum",
        "buggy_code": "#include <stdio.h>\n\nint main() {\n    // TODO: Read N integers and print their sum\n    // Input format: first line is N, second line has N space-separated integers\n    // Output: print the sum\n\n    return 0;\n}\n"
    },
    {
        "title": "String Equality Reference Bug",
        "lang": "Java",
        "diff": "Easy",
        "subs": 31,
        "fix_rate": 84,
        "time_limit": 30,
        "desc": "== compares references, not string contents.",
        "hints": ["== checks reference identity", "Use .equals() for content comparison"],
        "test_cases": [
            {"input": "\"hello\",\"hello\"", "expected_output": "true"},
            {"input": "\"abc\",\"abc\"", "expected_output": "true"}
        ],
        "function_name": "isEqual",
        "buggy_code": "public class Solution {\n    public static boolean isEqual(String a, String b) {\n        // TODO: Compare two strings for equality\n        // Return true if strings have the same content, false otherwise\n        // Hint: Think about how Java compares String objects\n        return false;\n    }\n}\n"
    },
    {
        "title": "Merge Sort TLE -- O(n^2)",
        "lang": "Python",
        "diff": "Hard",
        "subs": 9,
        "fix_rate": 44,
        "time_limit": 90,
        "desc": "Quadratic approach fails on large inputs.",
        "hints": ["O(n^2) is too slow", "Use divide and conquer"],
        "test_cases": [
            {"input": "[5,3,1,4,2]", "expected_output": "[1, 2, 3, 4, 5]"},
            {"input": "[3,1,2]", "expected_output": "[1, 2, 3]"}
        ],
        "function_name": "sort",
        "buggy_code": "def sort(arr):\n    # TODO: Implement an efficient sorting algorithm\n    # Return the sorted array\n    # Hint: Consider merge sort or another O(n log n) approach\n    # A naive O(n^2) approach will be too slow for large inputs\n    pass\n"
    },
]

SEED_SUBMISSIONS = [
    {"user_email": "ravi@pvp.edu",   "problem_id": 1, "code": "def binary_search(arr,t):\n ...", "language": "Python", "status": "passed"},
    {"user_email": "priya@pvp.edu",  "problem_id": 1, "code": "def binary_search(arr,t):\n ...", "language": "Python", "status": "passed"},
    {"user_email": "arjun@pvp.edu",  "problem_id": 2, "code": "#include <stdio.h>\nint main(){...}", "language": "C", "status": "failed"},
    {"user_email": "ravi@pvp.edu",   "problem_id": 2, "code": "#include <stdio.h>\nint main(){...}", "language": "C", "status": "passed"},
    {"user_email": "sita@pvp.edu",   "problem_id": 1, "code": "def binary_search(arr,t):\n ...", "language": "Python", "status": "failed"},
    {"user_email": "kiran@pvp.edu",  "problem_id": 3, "code": "public class Solution{...}", "language": "Java", "status": "passed"},
    {"user_email": "ananya@pvp.edu", "problem_id": 4, "code": "def sort(arr):\n ...", "language": "Python", "status": "failed"},
]

def seed_data():
    """Populate the database with initial demo data if empty."""
    with get_db() as conn:
        # Check if already seeded
        count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if count > 0:
            return False  # Already seeded

        # Seed users
        for u in SEED_USERS:
            conn.execute(
                """INSERT INTO users (name, email, password_hash, role, status, batch, score, solved, streak, joined, submissions_count)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (u["name"], u["email"], hash_password(u["password"]), u["role"],
                 u.get("status", "active"), u.get("batch", ""), u.get("score", 0),
                 u.get("solved", 0), u.get("streak", 0), u.get("joined", ""),
                 u.get("submissions_count", 0))
            )

        # Seed problems
        for p in SEED_PROBLEMS:
            conn.execute(
                """INSERT INTO problems (title, lang, diff, subs, fix_rate, time_limit, desc, hints_json, test_cases_json, function_name, buggy_code)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (p["title"], p["lang"], p["diff"], p["subs"], p["fix_rate"],
                 p["time_limit"], p["desc"], json.dumps(p["hints"]),
                 json.dumps(p["test_cases"]), p["function_name"], p.get("buggy_code", ""))
            )

        # Seed submissions (look up user_id by email)
        for s in SEED_SUBMISSIONS:
            user = conn.execute("SELECT id FROM users WHERE email = ?", (s["user_email"],)).fetchone()
            if user:
                conn.execute(
                    """INSERT INTO submissions (user_id, problem_id, code, language, status)
                       VALUES (?, ?, ?, ?, ?)""",
                    (user["id"], s["problem_id"], s["code"], s["language"], s["status"])
                )

        return True  # Seeded successfully

# ─── CRUD: Users ───────────────────────────────────────────────

def get_user_by_email(email: str) -> Optional[Dict]:
    """Get a user by email. Returns dict or None."""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        return dict(row) if row else None

def get_user_by_id(user_id: int) -> Optional[Dict]:
    """Get a user by ID."""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return dict(row) if row else None

def get_all_students() -> List[Dict]:
    """Get all users with role='student'."""
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM users WHERE role = 'student' ORDER BY id").fetchall()
        return [dict(r) for r in rows]

def create_user(name: str, email: str, password: str, role: str = "student", batch: str = "") -> int:
    """Create a new user. Returns the new user's ID."""
    with get_db() as conn:
        cursor = conn.execute(
            """INSERT INTO users (name, email, password_hash, role, batch, joined)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (name, email, hash_password(password), role, batch,
             time.strftime("%b %Y"))
        )
        return cursor.lastrowid

def update_user_status(user_id: int, status: str):
    """Toggle user active/blocked status."""
    with get_db() as conn:
        conn.execute("UPDATE users SET status = ? WHERE id = ?", (status, user_id))

def delete_user(user_id: int):
    """Delete a user by ID. Also deletes associated submissions and results to handle foreign key constraints."""
    with get_db() as conn:
        # Delete results associated with user's submissions
        conn.execute(
            """DELETE FROM results WHERE submission_id IN (
                SELECT id FROM submissions WHERE user_id = ?
            )""",
            (user_id,)
        )
        # Delete user's submissions
        conn.execute("DELETE FROM submissions WHERE user_id = ?", (user_id,))
        # Delete the user
        conn.execute("DELETE FROM users WHERE id = ?", (user_id,))

def update_user_password(email: str, new_password: str):
    """Update a user's password."""
    with get_db() as conn:
        conn.execute("UPDATE users SET password_hash = ? WHERE email = ?",
                     (hash_password(new_password), email))

def update_user_stats(user_id: int, score_delta: int = 0, solved_delta: int = 0, submissions_delta: int = 0):
    """Update a user's stats after a submission.
    
    Streak logic (based on last_active_date):
      - If last_active_date == today  → no streak change (already counted today)
      - If last_active_date == yesterday → streak += 1, update date
      - Otherwise (first time or gap) → streak = 1, update date
    
    Only updates streak when there is actual activity (submissions_delta > 0).
    """
    import datetime
    today = datetime.date.today().isoformat()  # e.g. "2026-03-10"
    yesterday = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()

    with get_db() as conn:
        user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if not user:
            return
        new_score = user["score"] + score_delta
        new_solved = user["solved"] + solved_delta
        new_subs = user["submissions_count"] + submissions_delta

        # Streak calculation
        last_date = user["last_active_date"] or ""
        old_streak = user["streak"] or 0

        if submissions_delta > 0:
            if last_date == today:
                # Already active today — no streak change
                new_streak = old_streak
            elif last_date == yesterday:
                # Consecutive day — increment streak
                new_streak = old_streak + 1
            else:
                # Gap or first activity — reset to 1
                new_streak = 1
            new_last_date = today
        else:
            new_streak = old_streak
            new_last_date = last_date

        conn.execute(
            "UPDATE users SET score=?, solved=?, streak=?, submissions_count=?, last_active_date=? WHERE id=?",
            (new_score, new_solved, new_streak, new_subs, new_last_date, user_id)
        )


def has_user_solved_problem(user_id: int, problem_id: int) -> bool:
    """Check if user already has a 'passed' submission for a given problem.
    Used to deduplicate score/solved increments."""
    if not problem_id:
        return False
    with get_db() as conn:
        row = conn.execute(
            "SELECT 1 FROM submissions WHERE user_id = ? AND problem_id = ? AND status = 'passed' LIMIT 1",
            (user_id, problem_id)
        ).fetchone()
        return row is not None

def update_user_profile(user_id: int, name: str = None, email: str = None) -> Dict:
    """Update a user's profile fields (name, email).
    Returns {'ok': True} on success, or {'error': '...'} on failure."""
    with get_db() as conn:
        user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if not user:
            return {"error": "User not found"}
        sets = []
        vals = []
        if name is not None and name.strip():
            sets.append("name = ?")
            vals.append(name.strip())
        if email is not None and email.strip():
            # Check uniqueness
            existing = conn.execute("SELECT id FROM users WHERE email = ? AND id != ?",
                                    (email.strip(), user_id)).fetchone()
            if existing:
                return {"error": "Email already in use by another account"}
            sets.append("email = ?")
            vals.append(email.strip())
        if not sets:
            return {"error": "No fields to update"}
        vals.append(user_id)
        conn.execute(f"UPDATE users SET {', '.join(sets)} WHERE id = ?", vals)
        return {"ok": True}

# ─── CRUD: Problems ───────────────────────────────────────────

def get_all_problems() -> List[Dict]:
    """Get all problems with parsed JSON fields."""
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM problems ORDER BY id").fetchall()
        result = []
        for r in rows:
            d = dict(r)
            d["hints"] = json.loads(d.get("hints_json") or "[]")
            d["test_cases"] = json.loads(d.get("test_cases_json") or "[]")
            # Remove raw JSON fields from output
            d.pop("hints_json", None)
            d.pop("test_cases_json", None)
            # Compat field names
            d["fixRate"] = d.pop("fix_rate", 0)
            d["timeLimit"] = d.pop("time_limit", 45)
            result.append(d)
        return result

def get_problem_by_id(problem_id: int) -> Optional[Dict]:
    """Get a single problem by ID."""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM problems WHERE id = ?", (problem_id,)).fetchone()
        if not row:
            return None
        d = dict(row)
        d["hints"] = json.loads(d.get("hints_json") or "[]")
        d["test_cases"] = json.loads(d.get("test_cases_json") or "[]")
        d.pop("hints_json", None)
        d.pop("test_cases_json", None)
        d["fixRate"] = d.pop("fix_rate", 0)
        d["timeLimit"] = d.pop("time_limit", 45)
        return d

def create_problem(title: str, lang: str, diff: str, desc: str,
                   hints: List[str] = None, test_cases: List[Dict] = None,
                   function_name: str = "main", time_limit: int = 45,
                   buggy_code: str = "") -> int:
    """Create a new problem. Returns the new problem's ID."""
    with get_db() as conn:
        cursor = conn.execute(
            """INSERT INTO problems (title, lang, diff, desc, hints_json, test_cases_json, function_name, time_limit, buggy_code)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (title, lang, diff, desc, json.dumps(hints or []),
             json.dumps(test_cases or []), function_name, time_limit, buggy_code)
        )
        return cursor.lastrowid

def update_problem(problem_id: int, **kwargs):
    """Update a problem's fields."""
    with get_db() as conn:
        # Map friendly names to DB columns
        field_map = {
            "title": "title", "lang": "lang", "diff": "diff", "desc": "desc",
            "function_name": "function_name", "time_limit": "time_limit",
            "buggy_code": "buggy_code", "subs": "subs", "fix_rate": "fix_rate",
            "fixRate": "fix_rate", "timeLimit": "time_limit",
        }
        sets = []
        vals = []
        for k, v in kwargs.items():
            if k == "hints":
                sets.append("hints_json = ?")
                vals.append(json.dumps(v))
            elif k == "test_cases":
                sets.append("test_cases_json = ?")
                vals.append(json.dumps(v))
            elif k in field_map:
                sets.append(f"{field_map[k]} = ?")
                vals.append(v)
        if sets:
            vals.append(problem_id)
            conn.execute(f"UPDATE problems SET {', '.join(sets)} WHERE id = ?", vals)

def delete_problem(problem_id: int):
    """Delete a problem by ID."""
    with get_db() as conn:
        conn.execute("DELETE FROM problems WHERE id = ?", (problem_id,))

def increment_problem_subs(problem_id: int):
    """Increment the submission count for a problem."""
    with get_db() as conn:
        conn.execute("UPDATE problems SET subs = subs + 1 WHERE id = ?", (problem_id,))

# ─── CRUD: Submissions ────────────────────────────────────────

def create_submission(user_id: Optional[int], problem_id: Optional[int],
                      code: str, language: str, status: str = "pending",
                      problem_desc: str = "") -> int:
    """Create a new submission. Returns the new submission's ID."""
    with get_db() as conn:
        cursor = conn.execute(
            """INSERT INTO submissions (user_id, problem_id, code, language, status, problem_desc)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, problem_id, code, language, status, problem_desc)
        )
        return cursor.lastrowid

def update_submission_status(submission_id: int, status: str):
    """Update a submission's status."""
    with get_db() as conn:
        conn.execute("UPDATE submissions SET status = ? WHERE id = ?", (status, submission_id))

def get_submissions_by_user(user_id: int) -> List[Dict]:
    """Get all submissions for a user, with problem titles."""
    with get_db() as conn:
        rows = conn.execute(
            """SELECT s.*, p.title as problem_title, p.lang as problem_lang
               FROM submissions s
               LEFT JOIN problems p ON s.problem_id = p.id
               WHERE s.user_id = ?
               ORDER BY s.created_at DESC""",
            (user_id,)
        ).fetchall()
        return [dict(r) for r in rows]

def get_all_submissions() -> List[Dict]:
    """Get all submissions with user names and problem titles."""
    with get_db() as conn:
        rows = conn.execute(
            """SELECT s.*, u.name as student_name, u.email as student_email,
                      p.title as problem_title, p.lang as problem_lang
               FROM submissions s
               LEFT JOIN users u ON s.user_id = u.id
               LEFT JOIN problems p ON s.problem_id = p.id
               ORDER BY s.created_at DESC"""
        ).fetchall()
        return [dict(r) for r in rows]

# ─── CRUD: Results ─────────────────────────────────────────────

def create_result(submission_id: int, fixed_code: str = "", explanation: str = "",
                  root_cause: str = "", concept_learned: str = "", confidence: int = 0,
                  tests_passed: bool = False,
                  test_results: List[Dict] = None, attempts: int = 0,
                  agent_used: bool = False, execution_time: float = 0) -> int:
    """Save a debug result. Returns the result's ID."""
    with get_db() as conn:
        cursor = conn.execute(
            """INSERT INTO results (submission_id, fixed_code, explanation, root_cause,
                                   concept_learned, confidence, tests_passed,
                                   test_results_json, attempts,
                                   agent_used, execution_time)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (submission_id, fixed_code, explanation, root_cause, concept_learned,
             confidence, 1 if tests_passed else 0, json.dumps(test_results or []),
             attempts, 1 if agent_used else 0, execution_time)
        )
        return cursor.lastrowid

def get_result_by_submission(submission_id: int) -> Optional[Dict]:
    """Get the debug result for a submission."""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM results WHERE submission_id = ?", (submission_id,)).fetchone()
        if not row:
            return None
        d = dict(row)
        d["test_results"] = json.loads(d.get("test_results_json") or "[]")
        d.pop("test_results_json", None)
        d["tests_passed"] = bool(d["tests_passed"])
        d["agent_used"] = bool(d["agent_used"])
        return d

def get_submissions_with_results(user_id: Optional[int] = None) -> List[Dict]:
    """Get submissions joined with their results. Optionally filter by user."""
    with get_db() as conn:
        query = """
            SELECT s.*, u.name as student_name, u.email as student_email,
                   p.title as problem_title, p.lang as problem_lang,
                   r.fixed_code, r.explanation, r.root_cause, r.confidence,
                   r.tests_passed, r.test_results_json, r.attempts as result_attempts,
                   r.agent_used, r.execution_time
            FROM submissions s
            LEFT JOIN users u ON s.user_id = u.id
            LEFT JOIN problems p ON s.problem_id = p.id
            LEFT JOIN results r ON r.submission_id = s.id
        """
        params = []
        if user_id is not None:
            query += " WHERE s.user_id = ?"
            params.append(user_id)
        query += " ORDER BY s.created_at DESC"
        rows = conn.execute(query, params).fetchall()
        result = []
        for row in rows:
            d = dict(row)
            if d.get("test_results_json"):
                d["test_results"] = json.loads(d["test_results_json"])
            else:
                d["test_results"] = []
            d.pop("test_results_json", None)
            if d.get("tests_passed") is not None:
                d["tests_passed"] = bool(d["tests_passed"])
            if d.get("agent_used") is not None:
                d["agent_used"] = bool(d["agent_used"])
            result.append(d)
        return result

# ─── CRUD: Reset codes ────────────────────────────────────────

def store_reset_code(email: str, code: str):
    """Store or update a password reset code."""
    with get_db() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO reset_codes (email, code, created_at) VALUES (?, ?, ?)",
            (email, code, time.time())
        )

def get_reset_code(code: str) -> Optional[str]:
    """Look up an email by reset code. Returns email or None."""
    with get_db() as conn:
        row = conn.execute("SELECT email FROM reset_codes WHERE code = ?", (code,)).fetchone()
        return row["email"] if row else None

def delete_reset_code(email: str):
    """Delete a used reset code."""
    with get_db() as conn:
        conn.execute("DELETE FROM reset_codes WHERE email = ?", (email,))

# ─── Initialize ────────────────────────────────────────────────

def init_db():
    """Create tables and seed data. Safe to call multiple times."""
    create_tables()
    seeded = seed_data()
    if seeded:
        print(f"[DB] Database created and seeded at {DB_PATH}")
    else:
        print(f"[DB] Database already exists at {DB_PATH}")
    return seeded

# Auto-initialize when imported
if __name__ == "__main__":
    init_db()
    # Print summary
    with get_db() as conn:
        for table in ["users", "problems", "submissions", "results", "reset_codes"]:
            count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"  {table}: {count} rows")
