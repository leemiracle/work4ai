<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/drama-skills · page 4 Dashboard & Creator Workspace · fetched 2026-11-12 -->

# Dashboard & Creator Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- DESIGN.md
- docs/assets/dashboard-zh.png
- skills/short-drama/assets/dashboard/app.js
- skills/short-drama/assets/dashboard/index.html
- skills/short-drama/assets/dashboard/styles.css
- skills/short-drama/references/runtime-preflight.md
- skills/short-drama/scripts/dashboard_server.py
- tests/test_dashboard_server.py

</details>



The **Dashboard** is a local, zero-dependency web interface designed for writers and directors to manage short-drama projects. It provides a "Creator-First" workspace that abstracts the underlying filesystem into a structured, single-page application (SPA). The dashboard serves as a read-write interface for the [The Five Creator Documents](#1.2) while delegating heavy production and analysis tasks to the specialized CLI skills.

## Workspace Design & Philosophy

The workspace is built on a "Director's Worktable" metaphor, prioritizing a calm, high-contrast reading environment over administrative complexity [DESIGN.md:97-98](). It adheres to a single-page information architecture where the project status, content directory, and reading area are always visible [DESIGN.md:35-49]().

### Key Principles
*   **One Page, One Reading Area**: The interface avoids tabs, pop-ups, or "engineering modes" [DESIGN.md:20-22]().
*   **Logical Organization**: Content is organized by project, episode, scene, and character rather than raw file paths [DESIGN.md:29-30]().
*   **Explicit Persistence**: Saving persists text to disk but never automatically triggers external production or media generation [DESIGN.md:31-31]().
*   **Creator Projection**: Technical metadata (hashes, internal IDs, transaction logs) are hidden from the UI, focusing only on story-relevant content [DESIGN.md:92-93]().

### Component Relationships
The following diagram illustrates how the Dashboard bridges the Natural Language space of the creator with the Code Entity space of the repository.

**Dashboard Architecture & Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Browser)"
        UI["Creator Workspace (app.js)"]
        MD_Editor["Markdown Editor"]
        Media_Prev["Media Gallery"]
    end

    subgraph "Code Entity Space (Local Server)"
        Server["dashboard_server.py (ThreadingHTTPServer)"]
        Store["ProjectStore Class"]
        PTool["project_tool.py (Backend Contract)"]
    end

    subgraph "Filesystem Space"
        Manifest["short-drama.json"]
        Docs["剧本.md / 分镜.md"]
        Media["Production Artifacts (.mp4/.png)"]
    end

    UI -- "REST API (/api/file)" --> Server
    Server -- "atomic_replace" --> Store
    Store -- "project_status()" --> PTool
    PTool -- "Read/Verify" --> Manifest
    Store -- "Safe Read" --> Docs
    Server -- "Serve" --> Media
```
**Sources:** [skills/short-drama/scripts/dashboard_server.py:28-32](), [skills/short-drama/assets/dashboard/app.js:4-20](), [DESIGN.md:35-49]()

---

## Dashboard Server (Backend)

The backend is a loopback-only `ThreadingHTTPServer` defined in `dashboard_server.py` [skills/short-drama/scripts/dashboard_server.py:28-28](). It is designed to be lightweight, requiring only the Python standard library [skills/short-drama/scripts/dashboard_server.py:35-43]().

### Core Responsibilities
*   **Security & Isolation**: Enforces loopback-only access, validates `Host`/`Origin` headers, and strictly refuses to follow symlinks or reparse points to prevent path traversal [skills/short-drama/scripts/dashboard_server.py:119-125, 171-180]().
*   **Project Discovery**: Scans the workspace for `short-drama.json` manifests to populate the project picker [skills/short-drama/scripts/dashboard_server.py:756-775]().
*   **Coordinated Edits**: Implements SHA-256 versioning to prevent "lost updates." If a file changes on disk (e.g., via a CLI skill), the dashboard refuses to save until the creator reloads the latest version [skills/short-drama/scripts/dashboard_server.py:142-143, 623-640]().
*   **Atomic Operations**: Uses temporary files and atomic replacements for all save operations to ensure file integrity [skills/short-drama/scripts/dashboard_server.py:107-110]().

For detailed API specifications and security controls, see [Dashboard Server (Backend)](#4.1).

**Sources:** [skills/short-drama/scripts/dashboard_server.py:1-110](), [tests/test_dashboard_server.py:98-127]()

---

## Dashboard Frontend (SPA)

The frontend is a vanilla JavaScript application (`app.js`) that renders a responsive "Creator Desk" [skills/short-drama/assets/dashboard/app.js:1-20](). It categorizes project files into logical sections to guide the creative flow.

### Content Grouping (`SECTION_ORDER`)
The frontend maps raw filenames to creator-friendly labels and groups them by stage:
| Group | Description | Included Files (Examples) |
| :--- | :--- | :--- |
| **Story** | Scripts and beats | `剧本.md`, `beats.jsonl` |
| **Cast** | Characters and props | `characters.jsonl`, `looks.jsonl` |
| **Visual** | Design and references | `视觉设定.md`, `image-prompts.md` |
| **Storyboard** | Shots and keyframes | `分镜.md`, `keyframes.jsonl` |
| **Production** | Generated media | `.mp4`, `.png`, `.wav` |

**Sources:** [skills/short-drama/assets/dashboard/app.js:41-55, 107-141]()

### UI Components
*   **Project Overview**: Displays high-level stats (episode count, media count) and a visual "Episode Strip" for progress tracking [skills/short-drama/assets/dashboard/index.html:27-53]().
*   **Document Pane**: A dual-mode area supporting Markdown preview (rendered via a safe local parser) and a plain-text editor [skills/short-drama/assets/dashboard/index.html:64-83]().
*   **Media Gallery**: Automatically detects and displays production outputs linked to the current project [skills/short-drama/assets/dashboard/app.js:57-60]().

For details on state management and UI rendering, see [Dashboard Frontend (SPA)](#4.2).

**Sources:** [skills/short-drama/assets/dashboard/app.js:4-20](), [DESIGN.md:56-68]()

---

## Integration & Security Model

The Dashboard integrates with the rest of the suite via the **Dashboard Contract** defined in `project_tool.py`.

### The Dashboard Contract
The `ProjectStore` class requires a backend tool that implements specific methods for status reporting and lifecycle management [skills/short-drama/scripts/dashboard_server.py:206-221](). This ensures the dashboard remains decoupled from the specific logic of how a project is analyzed or validated.

### Security Constraints
| Feature | Implementation |
| :--- | :--- |
| **Network** | Bound to `127.0.0.1` only; no external access [skills/short-drama/scripts/dashboard_server.py:119-125](). |
| **Path Safety** | Refusal of symlinks (`O_NOFOLLOW`) and directory pinning via descriptors (on POSIX) [skills/short-drama/scripts/dashboard_server.py:97-106](). |
| **Data Integrity** | SHA-256 conflict detection during `POST /api/file` [skills/short-drama/scripts/dashboard_server.py:623-640](). |
| **Content Safety** | No arbitrary HTML injection; project text is treated as data, not code [DESIGN.md:141-141](). |

**Sources:** [skills/short-drama/scripts/dashboard_server.py:97-106, 119-125](), [tests/test_dashboard_server.py:98-103]()

---

