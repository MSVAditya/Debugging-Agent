# DebugMentor Frontend

React + Vite frontend for the DebugMentor educational debugging platform. Single-page application with role-based views for students and instructors, dark/light theme support, and an integrated code editor.

## Tech Stack

- **Framework**: React 19 (Vite)
- **Code Editor**: CodeMirror 6 (with language extensions for Python, Java, C, C++)
- **Styling**: Inline styles via theme objects (no CSS framework)
- **Fonts**: Barlow Condensed (display), DM Sans (body), JetBrains Mono (code)
- **API Client**: Custom fetch wrapper with JWT auto-refresh

## Quick Start

```bash
# Install dependencies
npm install

# Start dev server (accessible on LAN)
npx vite --host 0.0.0.0 --port 5173

# Build for production
npx vite build --mode development
```

The dev server proxies `/api/*` requests to `http://localhost:8000` (backend).

## Project Structure

```
frontend/src/
  main.jsx                    # Vite entry point
  App.jsx                     # Root SPA component (auth, routing, layout)
  index.css                   # Global CSS

  api/
    client.js                 # API client (get/post/put/del), JWT token management

  config/
    theme.js                  # Dark (D) and Light (L) theme objects, fonts (F)
    constants.js              # Languages, nav items, page labels, pipeline stages

  components/
    CodeEditor.jsx            # CodeMirror 6 editor with dark/light themes
    DebugEngine.jsx           # Debug pipeline visualization
    DragHandle.jsx            # Resizable panel drag handle
    Logo.jsx                  # App logo
    layout/
      Sidebar.jsx             # Collapsible navigation sidebar
      Topbar.jsx              # Top bar with breadcrumb and theme toggle
    ui/
      Btn.jsx                 # Button
      Chip.jsx                # Tag/chip
      FilterTabs.jsx          # Tab-based filtering
      Input.jsx               # Text input
      Modal.jsx               # Modal dialog
      PageHdr.jsx             # Page header
      SearchBar.jsx           # Search input
      Sel.jsx                 # Select dropdown
      Spin.jsx                # Loading spinner
      StatCard.jsx            # Statistics card
      Table.jsx               # Data table
      Textarea.jsx            # Textarea
      Toast.jsx               # Toast notifications

  pages/
    auth/
      LoginPage.jsx           # Login (email + password, role from backend)
      RegisterPage.jsx        # Student registration
      ForgotPage.jsx          # Forgot password
      ResetPage.jsx           # Reset password with code

    student/
      CustomDebugPage.jsx     # Free-form code debugging with AI
      ProblemsPage.jsx        # Browse predefined problem set
      PredefinedDebugPage.jsx # Debug a specific predefined problem
      StudentHistoryPage.jsx  # View past submissions
      ProfilePage.jsx         # User profile (shared by both roles)

    instructor/
      InstructorDashboard.jsx # Overview dashboard
      ManageStudentsPage.jsx  # CRUD students, block/unblock
      ActiveStudentsPage.jsx  # View active students
      ProblemMgmtPage.jsx     # CRUD problems
      AllSubmissionsPage.jsx  # View all submissions
      PerformancePage.jsx     # Student performance tracking
      SolvedStudentsPage.jsx  # Students who solved problems
```

## Theme System

All styling is done via inline `style={{}}` props using theme objects from `config/theme.js`:

- **`D`** (Dark): bg `#1a1a1a`, accent `#89E900` (neon green), editor bg `#0d0d0d`
- **`L`** (Light): bg `#ecedf5`, accent `#27187E` (deep indigo), editor bg `#fafbfc`
- **`F`** (Fonts): display = Barlow Condensed, body = DM Sans, mono = JetBrains Mono
- **`T`**: Active theme (`D` or `L`), toggled via Topbar
- Components check `T.id === "dark"` for conditional styling

## Role-Based Navigation

| Role | Pages |
|------|-------|
| Student | Custom Debugger, Problem Set, My History, Profile |
| Instructor | Dashboard, Manage Students, Active Students, Problem Management, Performance Tracker, Problem Solved, Profile |

Role is determined by the backend (`res.role` from login response), not by the frontend UI.

## Authentication Flow

1. User logs in via `POST /api/auth/login`
2. JWT stored in `localStorage` as `dm_tok`
3. All API calls include `Authorization: Bearer <token>` header
4. Auto-refresh runs every 5 minutes -- refreshes if token expires within 30 minutes
5. Session restore on page reload via `GET /api/auth/me`

## Supported Languages

Python, Java, C, C++ (configured in `constants.js` as `LANGS`)
