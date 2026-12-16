<!-- source: DeepWiki mcp.deepwiki.com · repo iLearn-Lab/NovelClaw · page 11 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README.zh-CN.md
- apps/multiagent/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js
- apps/novelclaw/local_web_portal/app/templates/base.html
- apps/novelclaw/workflow/executor.py
- scripts/bootstrap-shared-venv.ps1

</details>



This page provides definitions for the domain-specific terminology, technical jargon, and architectural concepts used within the NovelClaw codebase. It serves as a primer for onboarding engineers to bridge the gap between creative writing concepts and their technical implementations.

## Core System Entities

The following terms describe the fundamental data structures and execution units within the system.

| Term | Definition | Key Code Entities |
| :--- | :--- | :--- |
| **Session** | A persistent container for a specific creative project, managing the dialogue history between the user and the Idea Copilot. | `IdeaCopilotSession` [apps/novelclaw/local_web_portal/app/models.py:41-41]() |
| **Run (Job)** | A specific execution instance of the generation pipeline. One session can have multiple runs if the user restarts or continues writing. | `GenerationJob` [apps/novelclaw/local_web_portal/app/models.py:41-41]() |
| **Memory Bank** | A structured storage unit (JSON or Vector) that holds narrative state like character profiles, world-building facts, and plot points. | `MemorySystem` [apps/novelclaw/workflow/executor.py:48-48](), `CLAW_BANKS` |
| **Claw Mode** | An autonomous agentic execution mode where the system uses a ReAct loop to select tools (Capabilities) to fulfill a writing brief. | `_claw_mode` [apps/novelclaw/workflow/executor.py:74-75](), `OpenClawManager` |
| **Manuscript** | The final prose output of a project, organized into chapters and stored as physical files in the run directory. | `chapters/` [apps/novelclaw/local_web_portal/app/main.py:176-176]() |

### System Entity Mapping
The following diagram illustrates how user-facing concepts map to backend database models and filesystem artifacts.

**Concept to Code Entity Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space (User UI)"
        A["'Writing Project'"]
        B["'AI Discussion'"]
        C["'Writing Task'"]
        D["'Drafted Chapters'"]
    end

    subgraph "Code Entity Space (Backend/DB)"
        A --> E["IdeaCopilotSession (SQLAlchemy)"]
        B --> F["dump_state / load_state (JSON)"]
        C --> G["GenerationJob (SQLAlchemy)"]
        D --> H["RUNS_DIR/<run_id>/chapters/ (Filesystem)"]
    end

    E -- "references" --> G
    G -- "logs to" --> I["progress.log / worker.log"]
    F -- "stored in" --> E
    
    style E stroke-width:2px
    style G stroke-width:2px
    style H stroke-width:2px
```
Sources: [apps/novelclaw/local_web_portal/app/models.py:41-41](), [apps/novelclaw/local_web_portal/app/main.py:174-176](), [apps/novelclaw/agents/idea_copilot_agent.py:33-35]()

---

## Technical Jargon & Abbreviations

### Execution Concepts
*   **Compositive Executor**: The central orchestrator that manages the transition between different writing phases (planning, drafting, editing).
    *   *Source:* [apps/novelclaw/workflow/executor.py:30-31]()
*   **Capability**: A specific tool or "skill" that an agent can invoke (e.g., `plot_strategy`, `draft_chapter`).
    *   *Source:* `CAPABILITY_REGISTRY` [apps/novelclaw/local_web_portal/app/main.py:52-52]()
*   **Progress Event**: A structured log entry used to update the UI on the internal state of the worker (e.g., "Claw builds global outline").
    *   *Source:* `EVENT_LABELS` [apps/novelclaw/local_web_portal/app/main.py:57-67]()
*   **Stall Detection**: A startup routine that identifies jobs marked as `running` but lacking recent heartbeats, moving them to `failed`.
    *   *Source:* [apps/multiagent/local_web_portal/app/main.py:102-120]()

### Narrative Control Concepts
*   **Idea Copilot**: A multi-turn dialogue agent that refines a raw prompt into a structured "Writing Brief" before generation begins.
    *   *Source:* `IdeaCopilotAgent` [apps/novelclaw/local_web_portal/app/main.py:28-38]()
*   **Consistency Checker**: A module that validates new prose against existing Memory Banks to prevent "hallucinations" (e.g., changing a character's eye color).
    *   *Source:* `ConsistencyChecker` [apps/novelclaw/workflow/executor.py:55-58]()
*   **Turning Point Tracker**: A system that identifies critical narrative shifts and updates the `continuity_facts` memory bank.
    *   *Source:* `TurningPointTracker` [apps/novelclaw/workflow/executor.py:51-53]()

---

## Data Flow & IPC

NovelClaw uses a mix of Database state and Filesystem-based Inter-Process Communication (IPC) to manage the lifecycle of a writing job.

**Job Execution and IPC Flow**
```mermaid
sequenceDiagram
    participant Web as FastAPI (main.py)
    participant DB as SQLite (app.db)
    participant FS as Filesystem (RUNS_DIR)
    participant Worker as Worker Process (job_runner.py)

    Web->>DB: Create GenerationJob (status=queued)
    Web->>Worker: spawn thread/subprocess
    Worker->>DB: Update status=running
    loop Generation Loop
        Worker->>FS: Append to progress.log
        Worker->>FS: Write chapter_1.txt
        Web->>FS: Read progress.log (Polling)
        Web->>Web: Update Dashboard UI
    end
    Note over Worker, FS: User clicks "Stop"
    Web->>FS: Create cancel.flag
    Worker->>FS: Detect cancel.flag
    Worker->>DB: Update status=failed/cancelled
```
Sources: [apps/novelclaw/local_web_portal/app/main.py:40-41](), [apps/novelclaw/local_web_portal/app/job_runner.py:1-20](), [apps/novelclaw/local_web_portal/app/main.py:174-180]()

---

## Domain Mapping Table

| Code Term | Domain Meaning | Implementation Detail |
| :--- | :--- | :--- |
| `target_length` | Word count goal | Normalized via regex to ensure safe integer values. [apps/novelclaw/workflow/executor.py:122-148]() |
| `claw_ask.json` | Human-in-the-Loop | File created by `OpenClawManager` when it needs user input during a run. |
| `shared-venv` | Environment Strategy | A single virtual environment used by all three services to save disk space and simplify dependency management. [scripts/bootstrap-shared-venv.ps1:1-5]() |
| `auth_bridge` | Identity Sync | Mechanism in `multiagent` to read user data from the `auth-portal` SQLite database. [apps/multiagent/local_web_portal/app/main.py:30-30]() |
| `refined_idea` | The Writing Brief | The final output of the Idea Copilot, used as the `topic` for the `CompositiveExecutor`. [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:18-18]() |

Sources: [apps/novelclaw/workflow/executor.py:122-148](), [scripts/bootstrap-shared-venv.ps1:1-5](), [apps/multiagent/local_web_portal/app/main.py:30-30]()