# Authentication & Security

## Password Hashing

### Current System: bcrypt (12 rounds)

All passwords are hashed using bcrypt with 12 rounds and a per-user random salt baked into the hash.

```python
import bcrypt

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(rounds=12)).decode('utf-8')
```

- Bcrypt hashes start with `$2b$12$` and are 60 characters long
- Each user has a unique random salt (embedded in the hash)
- Identical passwords produce different hashes

### Legacy Migration

Previously, the system used SHA-256 with a static salt (`debugmentor-salt-2024`). This was insecure because identical passwords produced identical hashes.

The migration is handled transparently:

1. **`verify_password()`** detects hash format:
   - If hash starts with `$2b$` -- verify with bcrypt
   - If hash is a 64-char hex string -- verify with legacy SHA-256
2. **`migrate_password_if_needed()`** is called on every login and password change:
   - If the stored hash is SHA-256, it re-hashes with bcrypt and updates the database
3. All 22 users were bulk-converted to bcrypt in March 2026

## JWT Authentication

### Token Format
- Algorithm: HS256
- Secret: `JWT_SECRET` environment variable (default: `debugmentor-dev-secret-key-change-in-production`)
- Expiry: 86400 seconds (24 hours)
- Payload: `{ "user_id": int, "role": str, "exp": timestamp }`

### Token Lifecycle
```
1. Login (POST /api/auth/login)
   -> Backend creates JWT with 24h expiry
   -> Frontend stores in localStorage as "dm_tok"

2. Every API call
   -> Frontend sends Authorization: Bearer <token>
   -> Backend decodes and validates

3. Auto-refresh (every 5 minutes)
   -> Frontend checks token expiry
   -> If < 30 minutes remaining: POST /api/auth/refresh
   -> Backend issues new JWT, frontend replaces old one

4. Session restore (page reload)
   -> Frontend sends GET /api/auth/me with stored token
   -> Backend validates and returns user info
```

### Auth Dependencies (backend)

Three FastAPI dependency functions in `auth.py`:

| Function | Behavior |
|----------|----------|
| `get_current_user()` | Returns user dict or `None` (doesn't raise on missing token) |
| `require_user()` | Returns user dict, raises 401 if no/invalid token |
| `require_instructor()` | Returns user dict, raises 403 if not instructor role |

## Role-Based Access Control

### Roles
- **student**: Can debug code, view problems, see own history, edit own profile
- **instructor**: Can manage students, manage problems, view all submissions, see analytics

### Enforcement Layers

1. **Backend (primary)**: Each endpoint specifies its auth dependency (`require_user`, `require_instructor`, or none)
2. **Frontend (secondary)**: `changePage()` in `App.jsx` validates navigation against allowed pages per role

### Student Pages
`custom-debug`, `problems`, `history`, `profile`

### Instructor Pages
`dashboard`, `students`, `active-students`, `problems-mgmt`, `performance`, `solved-students`, `profile`

### Role Source
Role comes from the backend database (`users.role`), returned in the login response as `res.role`. The frontend does NOT have a role selector -- it uses whatever the backend says.

## Account Blocking

### How It Works
1. Instructors toggle block status via `PUT /api/students/{id}/toggle-block`
2. Backend updates `users.status` between `active` and `blocked`
3. On login, blocked users receive a `403 Account is blocked` response before any JWT is issued
4. The `/api/auth/me` endpoint also checks status (belt and suspenders)

### Currently Blocked Users
- Sita Reddy (ID 6) -- blocked
- Rohit Sharma (ID 9) -- blocked

## Security Summary

| Threat | Mitigation |
|--------|-----------|
| Password cracking | bcrypt (12 rounds), per-user salt |
| Token theft | 24h expiry, auto-refresh, localStorage |
| Privilege escalation | Backend role check on every protected endpoint |
| Blocked user access | Login-time block check (403 before JWT) |
| Code execution attacks | Docker sandbox with memory/CPU/time limits |
| SQL injection | Parameterized queries via sqlite3 |
| CORS attacks | Origin whitelist in config |
| Input validation | Pydantic schemas on all inputs |
