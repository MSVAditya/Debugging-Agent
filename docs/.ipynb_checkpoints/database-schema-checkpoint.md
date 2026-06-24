# Database Schema

DebugMentor uses SQLite with WAL (Write-Ahead Logging) mode for concurrent read access. The database file is located at `backend/debugmentor.db`.

## Tables

### users

Stores all user accounts (students and instructors).

```sql
CREATE TABLE users (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    name                TEXT NOT NULL,
    email               TEXT NOT NULL UNIQUE,
    password_hash       TEXT NOT NULL,
    role                TEXT NOT NULL DEFAULT 'student',
    status              TEXT NOT NULL DEFAULT 'active',
    batch               TEXT DEFAULT '',
    score               INTEGER DEFAULT 0,
    solved              INTEGER DEFAULT 0,
    streak              INTEGER DEFAULT 0,
    joined              TEXT DEFAULT '',
    submissions_count   INTEGER DEFAULT 0,
    created_at          REAL DEFAULT (strftime('%s','now')),
    last_active_date    TEXT DEFAULT ""
);
```

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Auto-increment primary key |
| name | TEXT | Full name |
| email | TEXT | Unique email (used for login) |
| password_hash | TEXT | bcrypt hash (`$2b$12$...`, 60 chars) |
| role | TEXT | `student` or `instructor` |
| status | TEXT | `active` or `blocked` |
| batch | TEXT | Student batch/year (e.g., "2024") |
| score | INTEGER | Cumulative score (+10 per first solve) |
| solved | INTEGER | Number of unique problems solved |
| streak | INTEGER | Current streak count |
| joined | TEXT | Join date string |
| submissions_count | INTEGER | Total submissions made |
| created_at | REAL | Unix timestamp of creation |
| last_active_date | TEXT | Date string of last activity |

**Password Hashing**: Passwords are hashed with bcrypt (12 rounds). Legacy SHA-256 hashes (64-char hex strings) are auto-migrated to bcrypt on login via `migrate_password_if_needed()`.

---

### problems

Stores coding problems with test cases and starter code.

```sql
CREATE TABLE problems (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    title           TEXT NOT NULL,
    lang            TEXT NOT NULL DEFAULT 'Python',
    diff            TEXT NOT NULL DEFAULT 'Easy',
    subs            INTEGER DEFAULT 0,
    fix_rate        INTEGER DEFAULT 0,
    time_limit      INTEGER DEFAULT 45,
    desc            TEXT DEFAULT '',
    hints_json      TEXT DEFAULT '[]',
    test_cases_json TEXT DEFAULT '[]',
    function_name   TEXT DEFAULT 'main',
    buggy_code      TEXT DEFAULT '',
    created_at      REAL DEFAULT (strftime('%s','now'))
);
```

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Auto-increment primary key |
| title | TEXT | Problem title (e.g., "Two Sum") |
| lang | TEXT | Programming language (Python, Java, C, C++) |
| diff | TEXT | Difficulty level (Easy, Medium, Hard) |
| subs | INTEGER | Total submission count |
| fix_rate | INTEGER | Fix rate percentage (0-100) |
| time_limit | INTEGER | Time limit in minutes |
| desc | TEXT | Problem description |
| hints_json | TEXT | JSON array of hint strings |
| test_cases_json | TEXT | JSON array of test case objects |
| function_name | TEXT | Entry function name |
| buggy_code | TEXT | Skeleton starter code (function signature + TODO) |
| created_at | REAL | Unix timestamp of creation |

**Test Case Format** (in `test_cases_json`):
```json
[
  {
    "input": "[2,7,11,15] 9",
    "expected_output": "[0, 1]",
    "description": "Basic case"
  }
]
```

**Note**: `buggy_code` contains skeleton starter code only (function signature + TODO comments + placeholder return), not buggy implementations with actual logic.

---

### submissions

Records every code submission linked to a user and optionally a problem.

```sql
CREATE TABLE submissions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER,
    problem_id  INTEGER,
    code        TEXT NOT NULL,
    language    TEXT NOT NULL DEFAULT 'Python',
    status      TEXT NOT NULL DEFAULT 'pending',
    problem_desc TEXT DEFAULT '',
    created_at  REAL DEFAULT (strftime('%s','now')),
    FOREIGN KEY (user_id)    REFERENCES users(id),
    FOREIGN KEY (problem_id) REFERENCES problems(id)
);
```

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Auto-increment primary key |
| user_id | INTEGER | FK to users.id (nullable for anonymous) |
| problem_id | INTEGER | FK to problems.id (null for custom debug) |
| code | TEXT | Submitted source code |
| language | TEXT | Language of submission |
| status | TEXT | `pending`, `completed`, or `failed` |
| problem_desc | TEXT | Problem description (for custom debug) |
| created_at | REAL | Unix timestamp |

---

### results

Stores the output of each debug session (AI fix, test results, confidence).

```sql
CREATE TABLE results (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    submission_id     INTEGER NOT NULL,
    fixed_code        TEXT DEFAULT '',
    explanation       TEXT DEFAULT '',
    root_cause        TEXT DEFAULT '',
    confidence        INTEGER DEFAULT 0,
    tests_passed      INTEGER DEFAULT 0,
    test_results_json TEXT DEFAULT '[]',
    attempts          INTEGER DEFAULT 0,
    agent_used        INTEGER DEFAULT 0,
    execution_time    REAL DEFAULT 0,
    created_at        REAL DEFAULT (strftime('%s','now')),
    concept_learned   TEXT DEFAULT '',
    FOREIGN KEY (submission_id) REFERENCES submissions(id)
);
```

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Auto-increment primary key |
| submission_id | INTEGER | FK to submissions.id |
| fixed_code | TEXT | AI-generated corrected code (no comments) |
| explanation | TEXT | Human-readable explanation of the fix |
| root_cause | TEXT | Error classification (syntax_error, logic_error, etc.) |
| confidence | INTEGER | AI confidence score (0-100) |
| tests_passed | INTEGER | Number of test cases passed |
| test_results_json | TEXT | JSON array of per-test results |
| attempts | INTEGER | Number of AI fix attempts used |
| agent_used | INTEGER | 1 if AI agent was used, 0 otherwise |
| execution_time | REAL | Total execution time in seconds |
| created_at | REAL | Unix timestamp |
| concept_learned | TEXT | Educational concept extracted from the fix |

---

### reset_codes

Stores temporary password reset codes.

```sql
CREATE TABLE reset_codes (
    email       TEXT PRIMARY KEY,
    code        TEXT NOT NULL,
    created_at  REAL DEFAULT (strftime('%s','now'))
);
```

---

## Current Data (as of March 11, 2026)

| Table | Row Count |
|-------|-----------|
| users | 20 |
| problems | 14 |
| submissions | 265 |
| results | 263 |
| reset_codes | 0 |

## Relationships

```
users (1) -----> (N) submissions
problems (1) --> (N) submissions
submissions (1) -> (1) results
```

## Configuration

- **WAL mode**: Enabled for concurrent reads (`PRAGMA journal_mode=WAL`)
- **Foreign keys**: Enabled (`PRAGMA foreign_keys=ON`)
- **Row factory**: `sqlite3.Row` (dict-like access)
- **Location**: `backend/debugmentor.db` (same directory as `database.py`)
