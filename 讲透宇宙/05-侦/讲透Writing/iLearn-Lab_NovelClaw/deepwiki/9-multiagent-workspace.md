<!-- source: DeepWiki mcp.deepwiki.com · repo iLearn-Lab/NovelClaw · page 9 MultiAgent Workspace · fetched 2026-11-12 -->

# MultiAgent Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.multiagent.example
- apps/multiagent/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/main.py
- scripts/bootstrap-shared-venv.ps1

</details>



The **MultiAgent Workspace** (accessible on port `8011`) serves as a high-level ideation and rapid-prototyping layer within the NovelClaw ecosystem. While it shares core agent logic and user management with the primary NovelClaw service, it is optimized for a different execution model focused on process isolation and internationalization. It acts as the "Mode A" option in the service selection gateway.

### High-Level Architecture
The MultiAgent service mirrors the `novelclaw` architecture but diverges in its execution strategy and localization support. It provides a FastAPI-based backend that handles job management, provider configuration, and an iterative **Idea Copilot** phase to refine story concepts before generation.

Title: MultiAgent Service Topology
```mermaid
graph TD
    subgraph "MultiAgent Workspace (Port 8011)"
        A["app/multiagent/local_web_portal/app/main.py"] -- "Syncs Users" --> B["auth_bridge.py"]
        A -- "Launches Subprocesses" --> C["job_launcher.py"]
        A -- "Localization" --> D["i18n.py"]
        C -- "Spawns" --> E["worker_process.py"]
    end

    subgraph "External Dependencies"
        F["Auth Portal (Port 8010)"] -- "SQLite Sync" --> B
        G["Shared Venv (.venv-shared)"] -- "Runtime" --> E
    end

    subgraph "Workflow Engine"
        E -- "Executes" --> H["CompositiveExecutor"]
        H -- "Uses" --> I["BaseAgent / Creative Agents"]
    end
```
Sources: [apps/multiagent/local_web_portal/app/main.py:70-82](), [apps/multiagent/local_web_portal/app/auth_bridge.py:1-10](), [apps/multiagent/local_web_portal/app/job_launcher.py:1-15]()

### Role as Ideation Layer
The workspace is designed for users who require a structured, agent-driven approach to story planning. It utilizes the `IdeaCopilotAgent` [apps/multiagent/local_web_portal/app/main.py:21-29]() to facilitate a multi-turn dialogue, ensuring the narrative brief is sufficiently detailed before committing to a long-form generation job.

Key characteristics include:
*   **Process-Based Execution**: Unlike the threaded model in NovelClaw, MultiAgent uses `job_launcher.py` to spawn independent subprocesses for each writing task [apps/multiagent/local_web_portal/app/job_launcher.py:33-40]().
*   **Internationalization (i18n)**: Features a dedicated `i18n.py` module for dynamic translation of the UI and event labels, whereas NovelClaw uses a hardcoded fallback dictionary in its main application file [apps/multiagent/local_web_portal/app/main.py:32-32](), [apps/novelclaw/local_web_portal/app/main.py:82-160]().
*   **Auth Synchronization**: Uses an `auth_bridge` to propagate user identities from the central `auth-portal` database [apps/multiagent/local_web_portal/app/main.py:30-30]().

### Technical Components

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Backend Entry** | `apps/multiagent/local_web_portal/app/main.py` | FastAPI application, route definitions, and session management. |
| **Job Launcher** | `job_launcher.py` | Manages the lifecycle of generation jobs by spawning `worker_process.py` instances. |
| **Auth Bridge** | `auth_bridge.py` | Syncs user records from the `auth-portal` SQLite database to the local workspace. |
| **i18n Module** | `i18n.py` | Handles Jinja2 template localization and translation lookups. |

Title: MultiAgent Logic to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Direction["'Launch a new job'"]
        Identity["'Who is this user?'"]
        Language["'Show in Chinese'"]
    end

    subgraph "Code Entity Space"
        Direction --> JL["job_launcher.py: start_generation_job_process()"]
        Identity --> AB["auth_bridge.py: sync_user_from_auth_db()"]
        Language --> I18N["i18n.py: translate()"]
    end

    JL --> WP["worker_process.py"]
    AB --> DB[("app.db (User Table)")]
```
Sources: [apps/multiagent/local_web_portal/app/main.py:30-33](), [apps/multiagent/local_web_portal/app/job_launcher.py:1-20]()

### Shared Infrastructure
The MultiAgent workspace relies on the shared virtual environment (`.venv-shared`) created during the system bootstrap process [scripts/bootstrap-shared-venv.ps1:1-10](). This ensures that both MultiAgent and NovelClaw utilize identical versions of the `agents`, `workflow`, and `rag` modules, maintaining consistency in narrative quality across both modes.

### Sub-Pages
For detailed technical documentation on specific aspects of the MultiAgent workspace, see the following child pages:

*   **[MultiAgent Portal Backend](#9.1)**: Deep dive into the FastAPI application, the subprocess execution model (`job_launcher.py`), and the `i18n` implementation.
*   **[MultiAgent vs NovelClaw: Differences and Shared Patterns](#9.2)**: A comparative analysis of the two workspaces, focusing on when to use each and the underlying architectural divergences.

Sources: [apps/multiagent/local_web_portal/app/main.py:1-45](), [scripts/bootstrap-shared-venv.ps1:90-94]()

---

