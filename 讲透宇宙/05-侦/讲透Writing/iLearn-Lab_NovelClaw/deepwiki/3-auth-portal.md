<!-- source: DeepWiki mcp.deepwiki.com · repo iLearn-Lab/NovelClaw · page 3 Auth Portal · fetched 2026-11-12 -->

# Auth Portal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.auth-portal.example
- README.md

</details>



The **Auth Portal** serves as the primary entry point and gateway for the NovelClaw ecosystem. Running on port `8010`, it provides a unified interface for users to select their desired writing experience—either the high-speed **MultiAgent** ideation lane or the comprehensive **NovelClaw** long-form workspace.

As a public-facing service, it manages the initial session establishment and user identity propagation across the distributed service topology.

### Service Role and Topology

In the NovelClaw architecture, the Auth Portal acts as the "Front Door." While the writing services (MultiAgent on port `8011` and NovelClaw on port `8012`) handle the heavy lifting of LLM orchestration and manuscript management, the Auth Portal ensures that user sessions are initialized correctly before redirection.

The following diagram illustrates how the Auth Portal bridges the user's entry into the specific functional codebases.

**Auth Portal Gateway Mapping**
```mermaid
graph TD
    User["User Browser"] -- "HTTP GET /select-mode" --> Portal["auth-portal (Port 8010)"]
    
    subgraph "Code Entity Space"
        Portal -- "renders" --> UI["select_mode.html"]
        UI -- "Mode A Link" --> MA["MultiAgent (Port 8011)"]
        UI -- "Mode B Link" --> NC["NovelClaw (Port 8012)"]
    end

    subgraph "Data Persistence"
        Portal -- "writes" --> DB[("app.db (SQLite)")]
        MA -- "reads via auth_bridge.py" --> DB
    end

    style Portal stroke-width:2px
    style DB stroke-dasharray: 5 5
```
Sources: [README.md:58-62](), [README.md:131-136](), [.env.auth-portal.example:11-12]()

### High-Level Components

The Auth Portal is built using FastAPI and focuses on three core responsibilities:

1.  **Mode Selection**: Users choose between `mode_a` (MultiAgent) and `mode_b` (NovelClaw). This selection determines the destination service for the writing project.
2.  **Identity Management**: It maintains a SQLite database (`app.db`) containing `User` models. It supports a "Preview User" mechanism to allow immediate access without complex registration flows in local environments.
3.  **Session Middleware**: It utilizes `SessionMiddleware` to manage client-side cookies, ensuring that once a user is identified at the portal, their identity can be verified by the downstream services.

For details on the FastAPI implementation and the UI logic, see [Auth Portal Application](#3.1).

### Cross-Service Synchronization

Because NovelClaw is a multi-service architecture, the user identity created in the Auth Portal must be accessible to the MultiAgent and NovelClaw services. This is achieved through a shared database pattern and a specialized "Auth Bridge."

*   **Shared Database**: Downstream services point to the Auth Portal's database via the `AUTH_DATABASE_URL` environment variable.
*   **Auth Bridge**: The MultiAgent service, for instance, uses an `auth_bridge.py` module to query the portal's database directly, ensuring that user records are synchronized without needing a centralized OAuth server.

For details on the synchronization mechanism and the `lru_cache` engine pattern, see [Auth Bridge and Cross-Service User Sync](#3.2).

### Service Configuration

The Auth Portal is configured via environment variables, primarily defining its network footprint and database location.

| Variable | Purpose | Default/Example |
| :--- | :--- | :--- |
| `PORT` | The network port for the portal service. | `8010` |
| `DATABASE_URL` | Path to the SQLite database for user records. | `sqlite:///./local_web_portal/data/app.db` |
| `SECRET_KEY` | Used for signing session cookies. | `your-secret-key-here` |

**Identity Propagation Logic**
```mermaid
sequenceDiagram
    participant U as User
    participant P as auth-portal (8010)
    participant DB as SQLite (app.db)
    participant MA as multiagent (8011)

    U->>P: Access /select-mode
    P->>DB: Create/Verify User Session
    P-->>U: Redirect to MultiAgent (Port 8011)
    U->>MA: Request /dashboard
    MA->>DB: auth_bridge.py queries User ID
    DB-->>MA: Return User Record
    MA-->>U: Render Workspace
```
Sources: [.env.auth-portal.example:4-13](), [README.md:131-140]()

---
**Child Pages:**
*   [Auth Portal Application](#3.1)
*   [Auth Bridge and Cross-Service User Sync](#3.2)

---

