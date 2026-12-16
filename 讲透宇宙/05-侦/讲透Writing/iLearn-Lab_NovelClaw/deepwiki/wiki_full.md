# Page: NovelClaw Overview

# NovelClaw Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README.zh-CN.md
- docs/dynamic-memory.png
- docs/hero.png
- docs/readme-triptych-en.png
- docs/workflow.png

</details>



NovelClaw is a structured long-form fiction writing workspace designed to move beyond simple one-shot prompt interfaces. It provides an inspectable, multi-agent environment where authors can manage ongoing writing sessions, monitor chapter-by-chapter generation, and maintain narrative continuity through editable memory banks and storyboards [README.md:1-28]().

The system is designed for serial writing and complex narrative development, treating long-form fiction as a continuous workspace rather than a single generation event [README.md:72-82]().

## Three-Service Architecture

NovelClaw operates as a distributed system composed of three distinct services that work in tandem to provide identity, ideation, and the core writing environment.

### Service Topology

| Service | Role | Default Port |
|:---|:---|:---|
| **Auth Portal** | Public gateway and identity provider. | `8010` |
| **MultiAgent** | Rapid ideation and parallel agent workflows. | `8011` |
| **NovelClaw** | Core writing workspace and chapter generation engine. | `8012` |

For details on how these services interrelate and the shared environment strategy, see [Architecture and Service Topology](#1.1).

### System Data Flow

The following diagram illustrates the high-level flow from user entry to the final manuscript generation across the three services.

**NovelClaw Service Interaction**
```mermaid
graph TD
    User["User"] --> Portal["Auth Portal (Port 8010)"]
    Portal -->|"/select-mode"| Choice{"Mode Selection"}
    
    Choice -->|Mode A| MA["MultiAgent (Port 8011)"]
    Choice -->|Mode B| NC["NovelClaw (Port 8012)"]
    
    subgraph "NovelClaw Workspace"
        NC --> IC["IdeaCopilotAgent"]
        IC -->|Generate Brief| CE["CompositiveExecutor"]
        CE -->|Iterative Loop| Writer["WriterAgent"]
        Writer -->|Drafts| MS["Manuscript"]
        CE -->|Update| MB["MemorySystem"]
    end
    
    subgraph "Shared Infrastructure"
        DB[("SQLite: app.db")]
        Venv[(".venv-shared")]
    end
    
    Portal -.-> DB
    MA -.-> DB
    NC -.-> DB
```
Sources: [README.md:53-59](), [README.md:131-143](), [README.zh-CN.md:183-189]()

## Key Concepts and Workspace Components

NovelClaw introduces several domain-specific concepts to manage the complexity of long-form writing:

*   **Sessions & Runs:** Work is organized into `IdeaCopilotSession` records for ideation and `GenerationJob` records (Runs) for the actual writing process [apps/novelclaw/local_web_portal/app/models.py:102-132]().
*   **Memory Banks:** A set of 16 specialized `CLAW_BANKS` (e.g., `world_state`, `character_profiles`) that maintain narrative consistency [apps/novelclaw/rag/memory_system.py:15-38]().
*   **Storyboard & Manuscript:** The `Storyboard` acts as the structural outline, while the `Manuscript` provides the final prose surface for review [README.md:86-98]().
*   **Claw Mode:** An autonomous agentic loop powered by `OpenClawManager` that uses tools to plan, research, and draft chapters [apps/novelclaw/workflow/claw_manager.py:22-45]().

For a full definition of these terms and their code implementations, see [Core Concepts and Terminology](#1.2).

## System Integration Map

This diagram bridges the conceptual "Natural Language Space" (how users interact) with the "Code Entity Space" (how the system is implemented).

**Conceptual to Code Mapping**
```mermaid
graph LR
    subgraph "User Interaction (NL Space)"
        Chat["Chat with Assistant"]
        Plan["Story Planning"]
        Draft["Chapter Drafting"]
    end

    subgraph "System Implementation (Code Space)"
        Chat --> IC_Route["/idea-copilot/reply"]
        IC_Route --> IC_Agent["IdeaCopilotAgent"]
        
        Plan --> Storyboard["Storyboard Class"]
        Storyboard --> Analyzer["IdeaAnalyzer"]
        
        Draft --> Executor["CompositiveExecutor"]
        Executor --> OpenClaw["OpenClawManager"]
        OpenClaw --> Tools["CAPABILITY_REGISTRY"]
    end
```
Sources: [apps/novelclaw/local_web_portal/app/main.py:284-310](), [apps/novelclaw/workflow/executor.py:40-60](), [apps/novelclaw/workflow/claw_manager.py:47-80]()

## Project Structure and Navigation

The codebase is organized into three primary applications located in the `apps/` directory:

*   **`apps/auth-portal/`**: Contains the FastAPI logic for user authentication and mode redirection.
*   **`apps/multiagent/`**: Contains the ideation-focused workspace.
*   **`apps/novelclaw/`**: The primary writing workspace, including:
    *   `local_web_portal/`: The FastAPI backend and Jinja2 templates.
    *   `workflow/`: The core generation logic and orchestrators.
    *   `agents/`: Specialized LLM agent definitions.
    *   `rag/`: Memory and retrieval systems.

For infrastructure details such as Nginx configurations and systemd units, refer to the `infra/` directory [README.md:120-121]().

Sources: [README.md:145-151](), [README.zh-CN.md:63-75]()

---

# Page: Architecture and Service Topology

# Architecture and Service Topology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- README.md
- apps/multiagent/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/main.py
- scripts/bootstrap-shared-venv.ps1

</details>



The NovelClaw system is organized as a distributed three-service architecture designed to separate public entry and authentication from specialized writing workflows. The architecture facilitates a transition from high-level ideation to granular, long-form manuscript generation.

## Three-Service Architecture

The system consists of three distinct FastAPI applications, each serving a specific role in the user journey. These services communicate primarily through shared database records and filesystem artifacts.

| Service | Port | Primary Responsibility |
| :--- | :--- | :--- |
| **Auth Portal** | `8010` | Public gateway, user registration, and mode selection (`/select-mode`). |
| **MultiAgent** | `8011` | Rapid ideation lane; utilizes a process-based launcher for parallel generation tasks. |
| **NovelClaw** | `8012` | The core long-form workspace; supports memory-aware drafting and "Claw Mode" human-in-the-loop interaction. |

### Shared Virtual Environment Strategy
To simplify deployment and ensure dependency consistency across the distributed services, NovelClaw utilizes a shared virtual environment strategy. The `scripts/bootstrap-shared-venv.ps1` script creates a single `.venv-shared` directory at the project root [scripts/bootstrap-shared-venv.ps1:3-10](). This script installs a "light" version of requirements for all services, skipping heavy machine learning packages like `torch` or `transformers` to maintain a portable footprint [scripts/bootstrap-shared-venv.ps1:55-68]().

**Sources:**
- [README.md:58-62]()
- [scripts/bootstrap-shared-venv.ps1:1-97]()
- [apps/novelclaw/local_web_portal/app/main.py:15-23]()
- [apps/multiagent/local_web_portal/app/main.py:13-19]()

---

## Service Interrelation and Data Flow

The flow of data starts at the **Auth Portal**, which manages user identity. When a user selects a writing mode, they are redirected to either the **MultiAgent** or **NovelClaw** workspace.

### User Identity Synchronization
While each service has its own database, identity is propagated via an "Auth Bridge" pattern. The MultiAgent service, for instance, uses `auth_bridge.py` to sync user records from the central auth-portal database into its local session context [apps/multiagent/local_web_portal/app/main.py:30-34]().

### Manuscript Generation Workflow
The generation process follows a structured pipeline across the services:
1.  **Idea Copilot Phase**: Users engage with the `IdeaCopilotAgent` to refine a story premise [apps/novelclaw/local_web_portal/app/main.py:28-38]().
2.  **Job Creation**: Once an idea is confirmed, a `GenerationJob` record is created in the database [apps/novelclaw/local_web_portal/app/models.py:41]().
3.  **Worker Execution**: In the NovelClaw service, the `job_runner.py` manages a threaded worker that executes the `CompositiveExecutor` loop [apps/novelclaw/local_web_portal/app/main.py:40-41]().
4.  **Artifact Persistence**: Chapters, logs, and memory snapshots are saved to the `runs/<run_id>/` directory on the filesystem [apps/novelclaw/local_web_portal/app/settings.py:51]().

### Service Topology Diagram
The following diagram illustrates the relationship between services and the underlying storage.

**Title: Distributed Service Topology**
```mermaid
graph TD
    User["User Browser"]
    
    subgraph "Public Gateway"
        Portal["auth-portal (Port 8010)"]
    end

    subgraph "Writing Workspaces"
        MA["multiagent (Port 8011)"]
        NC["novelclaw (Port 8012)"]
    end

    subgraph "Shared Resources"
        Venv[".venv-shared"]
        AuthDB[("auth.db (SQLite)")]
        RunsDir["/runs/ (Filesystem)"]
    end

    User -->|"/select-mode"| Portal
    Portal -->|Redirect| MA
    Portal -->|Redirect| NC
    
    MA -->|sync_user_from_auth_db| AuthDB
    NC -->|open_auth_db| AuthDB
    
    MA -->|Writes| RunsDir
    NC -->|Writes| RunsDir
    
    Portal -.-> Venv
    MA -.-> Venv
    NC -.-> Venv
```

**Sources:**
- [apps/novelclaw/local_web_portal/app/main.py:39-41]()
- [apps/multiagent/local_web_portal/app/main.py:30-34]()
- [apps/multiagent/local_web_portal/app/main.py:85-96]()
- [scripts/bootstrap-shared-venv.ps1:2-3]()

---

## Technical Implementation of Data Flow

The transition from a natural language idea to a structured manuscript involves several code entities. The `IdeaCopilotAgent` acts as the bridge between user input and the generation engine.

### Idea Copilot to Generation Job
When a user finishes refining their idea, the system calls `build_generation_idea` to package the conversation history into a configuration object for the `GenerationJob` [apps/novelclaw/local_web_portal/app/main.py:32-38]().

### Entity Space Mapping
The following diagram maps the transition from high-level user interaction (Natural Language Space) to the internal database and worker entities (Code Entity Space).

**Title: Natural Language to Code Entity Mapping**
```mermaid
sequenceDiagram
    participant U as User (UI)
    participant IC as IdeaCopilotAgent
    participant DB as SQLAlchemy Models
    participant JR as job_runner.py
    participant FS as Filesystem (runs/)

    U->>IC: submit_reply (Natural Language)
    IC->>IC: dump_state()
    IC->>DB: Update IdeaCopilotSession
    U->>DB: confirm_refined_idea()
    DB->>DB: Create GenerationJob
    DB->>JR: run_generation_job(job_id)
    JR->>FS: Create progress.log
    JR->>FS: Write chapters/chapter_1.txt
```

**Sources:**
- [apps/novelclaw/local_web_portal/app/main.py:28-41]()
- [apps/multiagent/local_web_portal/app/main.py:21-29]()
- [apps/novelclaw/local_web_portal/app/main.py:57-79]()

---

## Runtime Artifacts and Persistence

NovelClaw relies heavily on the filesystem for IPC (Inter-Process Communication) and persistence of large text artifacts that are unsuitable for SQLite.

### Directory Structure
Each generation run is isolated within a unique subdirectory:
*   `runs/<run_id>/progress.log`: Real-time status updates displayed in the UI [apps/novelclaw/local_web_portal/app/main.py:57-67]().
*   `runs/<run_id>/chapters/`: Individual text files for each drafted chapter.
*   `runs/<run_id>/claw_ask.json`: Used in "Claw Mode" to pause execution and request human input.

### Database Models
The `models.py` file in each service defines the core entities:
*   `User`: Handles authentication and profile settings [apps/novelclaw/local_web_portal/app/models.py:41]().
*   `GenerationJob`: Tracks the state (`queued`, `running`, `completed`, `failed`) and configuration of a writing task [apps/multiagent/local_web_portal/app/main.py:109-120]().
*   `ApiCredential`: Stores encrypted keys for LLM providers [apps/novelclaw/local_web_portal/app/models.py:41]().

**Sources:**
- [apps/novelclaw/local_web_portal/app/main.py:164-177]()
- [apps/multiagent/local_web_portal/app/main.py:100-137]()
- [apps/novelclaw/local_web_portal/app/models.py:41]()
- [.dockerignore:33-39]()

---

# Page: Core Concepts and Terminology

# Core Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README.zh-CN.md
- apps/novelclaw/workflow/executor.py

</details>



This page defines the foundational domain concepts and technical terminology used throughout the NovelClaw system. It serves as a conceptual primer for engineers to understand how long-form fiction generation is structured, tracked, and controlled within the codebase.

## System Hierarchy: Sessions and Runs

NovelClaw organizes work into a two-tier hierarchy to ensure that creative ideation is preserved across multiple execution attempts.

| Concept | Technical Entity | Description |
| :--- | :--- | :--- |
| **Session** | `IdeaCopilotSession` | A persistent container for a specific story project. It holds the initial premise, the iterative dialogue history from the Idea Copilot, and the final writing brief. [apps/novelclaw/local_web_portal/app/main.py:100-115]() |
| **Run** | `GenerationJob` | A single execution instance of the writing engine. One Session can have multiple Runs (e.g., if a user wants to restart the generation with different parameters). Each Run has its own unique `run_id` and filesystem directory. [apps/novelclaw/local_web_portal/app/main.py:65-90]() |

### Data Flow: Session to Run
The transition from ideation to execution occurs when the `IdeaCopilotAgent` determines the user is ready or the user clicks "Confirm". This triggers the creation of a `GenerationJob`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Premise["User Premise"]
        Dialogue["Copilot Dialogue"]
        Brief["Writing Brief"]
    end

    subgraph "Code Entity Space (SQLAlchemy Models)"
        Session["IdeaCopilotSession (db)"]
        Job["GenerationJob (db)"]
    end

    subgraph "Filesystem Space"
        RunDir["/runs/{run_id}/"]
    end

    Premise --> Session
    Dialogue --> Session
    Session -- "confirm_idea()" --> Job
    Job -- "worker_process.py" --> RunDir
```
Sources: [apps/novelclaw/local_web_portal/app/main.py:65-115](), [apps/novelclaw/workflow/executor.py:30-70]()

---

## Memory Architecture: The Claw Banks

NovelClaw does not rely on a single flat context window. Instead, it uses a structured memory system composed of **16 CLAW_BANKS**. This allows the `CompositiveExecutor` to retrieve specific narrative facts without overwhelming the LLM with irrelevant text.

### Key Memory Banks
*   **`session_profile`**: Global metadata about the story (genre, tone).
*   **`story_premise`**: The core "hook" and high-level plot.
*   **`chapter_briefs`**: Outlines for every planned chapter.
*   **`entity_state`**: Current status of characters (e.g., "John is currently injured").
*   **`continuity_facts`**: Hard facts established in previous chapters to prevent contradictions.

### Implementation
The `MemorySystem` class manages these banks, typically stored in `memory_index.json` within the run directory. It interacts with the `ConsistencyChecker` to validate new drafts against existing memory.

Sources: [apps/novelclaw/workflow/executor.py:48-58](), [apps/novelclaw/workflow/executor.py:165-170]()

---

## Execution Modes: Claw vs. Workflow

The system supports different strategies for generating text, defined by the `execution_mode` in `Config`.

1.  **Claw Mode (Autonomous)**: Uses the `OpenClawManager`. It is a ReAct-style agent loop where the LLM selects tools (capabilities) from the `CAPABILITY_REGISTRY` to move the story forward. It can "ask" the human for input via `claw_ask.json`. [apps/novelclaw/workflow/executor.py:74-76](), [apps/novelclaw/workflow/executor.py:16-16]()
2.  **Workflow Mode (Structured)**: A more deterministic pipeline that follows a strict sequence: Analyze -> Plan -> Outline -> Draft -> Edit. [apps/novelclaw/workflow/executor.py:100-107]()

### Capability Registry and Tools
In Claw Mode, the agent has access to specific "capabilities" (slugs):
*   `plot_strategy`: Planning the next narrative arc.
*   `draft_chapter`: Invoking the `WriterAgent`.
*   `enrich_character`: Updating the character bank.

Sources: [apps/novelclaw/workflow/executor.py:37-37](), [apps/novelclaw/workflow/executor.py:160-162]()

---

## Observability: progress.log and Events

Because long-form generation can take minutes or hours, NovelClaw uses an event-driven logging system to provide real-time feedback to the UI.

### Event Structure
The `CompositiveExecutor` emits events via `_append_progress_event`. These are appended to `progress.log` in the run directory.

| Event Type | Description |
| :--- | :--- |
| `claw_bootstrap` | Initializing the autonomous plan. [apps/novelclaw/workflow/executor.py:90-99]() |
| `chapter_start` | Beginning work on a specific chapter index. |
| `agent_score` | The `EvaluatorAgent` has assigned a quality score to a draft. |
| `memory_update` | A significant fact has been committed to a Claw Bank. |

```mermaid
sequenceDiagram
    participant Worker as worker_process.py
    participant Exec as CompositiveExecutor
    participant Log as progress.log
    participant UI as Dashboard (JS Polling)

    Worker->>Exec: run()
    Exec->>Exec: _build_claw_bootstrap_plan()
    Exec->>Log: append "claw_bootstrap" event
    UI->>Log: GET /jobs/{id}/progress
    Log-->>UI: return latest events
    UI->>UI: Update Progress Bar/Terminal
```
Sources: [apps/novelclaw/workflow/executor.py:90-99](), [apps/novelclaw/workflow/executor.py:157-159]()

---

## Human-in-the-Loop (HITL) Workflow

NovelClaw is designed as a "Workspace," not a "Generator." This means the human is an active participant.

1.  **Idea Copilot Phase**: A chat-based refinement period where the `IdeaCopilotAgent` asks clarifying questions about the user's premise. [apps/novelclaw/workflow/executor.py:67-67]()
2.  **Live Run Interaction**: In Claw Mode, the agent may pause execution and write a request to `claw_ask.json`. The backend waits for a `claw_reply.json` (written by the user via the UI) before resuming the loop.
3.  **Manuscript Review**: Users can view the `Storyboard` (outlines) and `Manuscript` (finished prose) at any time. If a chapter is unsatisfactory, the user can trigger a "Regenerate" or "Edit" job.

Sources: [apps/novelclaw/workflow/executor.py:61-63](), [apps/novelclaw/workflow/executor.py:180-190]()

---

# Page: Getting Started and Deployment

# Getting Started and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DEPLOYMENT.md
- DOCKER_DEPLOYMENT.md
- RUN_LOCAL_WEB.md
- docs/DEPLOYMENT.zh-CN.md
- docs/LOCAL_RUN.zh-CN.md

</details>



This page provides a high-level overview of how to set up and run the NovelClaw ecosystem. NovelClaw consists of three primary services that must be configured and executed to provide the full long-form fiction writing experience.

## Deployment Architecture Overview

The system is designed to run as a distributed set of services, communicating via HTTP and sharing a common filesystem structure for runs and data persistence.

### Service Topology
NovelClaw operates across three distinct ports:
*   **Auth Portal (Port 8010):** The public entry point for mode selection [RUN_LOCAL_WEB.md:53]().
*   **MultiAgent (Port 8011):** An optional rapid ideation workspace [RUN_LOCAL_WEB.md:54]().
*   **NovelClaw (Port 8012):** The main writing workspace and workflow engine [RUN_LOCAL_WEB.md:55]().

### Code-to-System Mapping
The following diagram illustrates how the conceptual services map to specific code entities and deployment artifacts.

**Service Entity Mapping**
```mermaid
graph TD
    subgraph "Public Entry"
        A["Auth Portal"] -->|"port 8010"| AP["apps/auth-portal"]
    end

    subgraph "Workspaces"
        B["MultiAgent"] -->|"port 8011"| MA["apps/multiagent"]
        C["NovelClaw"] -->|"port 8012"| NC["apps/novelclaw"]
    end

    subgraph "Shared Resources"
        VENV[".venv-shared"]
        ENV[".env files"]
        RUNS["apps/novelclaw/local_web_portal/runs"]
    end

    AP -.-> VENV
    MA -.-> VENV
    NC -.-> VENV
    
    NC --> RUNS
```
Sources: [RUN_LOCAL_WEB.md:26-29](), [DOCKER_DEPLOYMENT.md:75-79](), [DEPLOYMENT.md:7-9]()

---

## Local Development Setup

For developers looking to run NovelClaw on a local machine, the project provides automated scripts to handle environment preparation and service orchestration.

The recommended local path involves starting all three services and accessing the system via the Auth Portal [RUN_LOCAL_WEB.md:9-16](). Key components of the local setup include:
*   **Shared Virtual Environment:** A single `.venv-shared` is used across all services to simplify dependency management [RUN_LOCAL_WEB.md:28]().
*   **Automated Bootstrapping:** The `START_LOCAL.bat` script automates environment variable creation from safe defaults and starts the listeners [RUN_LOCAL_WEB.md:20-30]().
*   **Manual Control:** Granular control is available via PowerShell scripts in the `scripts/` directory for environment setup and service management [RUN_LOCAL_WEB.md:37-43]().

For a step-by-step guide on environment variables and Python requirements, see **[Local Development Setup](#2.1)**.

---

## Docker Deployment

NovelClaw supports containerized deployment using Docker and Docker Compose, which encapsulates the multi-service architecture into a single command.

### Container Strategy
The Docker configuration maps local directories to container volumes to ensure data persistence for SQLite databases and generated manuscript artifacts [DOCKER_DEPLOYMENT.md:73-80]().

**Docker Component Interaction**
```mermaid
graph LR
    subgraph "Docker Host"
        DC["docker-compose.yml"]
        ENV[".env files"]
    end

    subgraph "Containers"
        NC_CONT["novelclaw-workspace"]
        MA_CONT["multiagent-workspace"]
        AP_CONT["auth-portal-workspace"]
    end

    subgraph "Volumes"
        DB_VOL["/data (SQLite)"]
        RUN_VOL["/runs (Artifacts)"]
    end

    DC --> NC_CONT
    DC --> MA_CONT
    DC --> AP_CONT
    
    NC_CONT --> DB_VOL
    NC_CONT --> RUN_VOL
    MA_CONT --> DB_VOL
```
Sources: [DOCKER_DEPLOYMENT.md:30-38](), [DOCKER_DEPLOYMENT.md:73-80](), [DOCKER_DEPLOYMENT.md:104-105]()

For details on Dockerfile structure and compose configurations, see **[Docker Deployment](#2.2)**.

---

## Production Deployment (Bare Metal)

For production environments, the system is typically deployed using a reverse proxy and systemd service managers.

### Deployment Components
*   **Nginx:** Acts as the primary ingress, routing traffic to the appropriate service based on URL paths (e.g., `/claw/` to port 8012) [DEPLOYMENT.md:109-114]().
*   **Systemd:** Manages the lifecycle of the three Python processes, ensuring they restart on failure and load the correct environment variables from `/etc/novelclaw/` [DEPLOYMENT.md:39-44]().
*   **File Layout:** The standard production layout places code in `/opt/novelclaw` and configuration in `/etc/novelclaw` [DEPLOYMENT.md:25-37]().

For Nginx configuration templates and systemd unit files, see **[Docker Deployment](#2.2)** (which also covers production infrastructure references).

Sources: [DEPLOYMENT.md:13-22](), [DEPLOYMENT.md:88-99](), [DEPLOYMENT.md:103-114]()

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.auth-portal.example
- .env.multiagent.example
- .env.novelclaw.example
- DEPLOYMENT.md
- RUN_LOCAL_WEB.md
- apps/multiagent/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/main.py
- docs/DEPLOYMENT.zh-CN.md
- docs/LOCAL_RUN.zh-CN.md
- scripts/bootstrap-shared-venv.ps1

</details>



This page provides a technical guide for setting up and running the NovelClaw ecosystem on a local development machine. The system consists of three distinct services—**Auth Portal**, **MultiAgent**, and **NovelClaw**—which share a common virtual environment and interoperate via local networking and shared database access.

## System Requirements

NovelClaw requires **Python 3.10+** [scripts/bootstrap-shared-venv.ps1:22-22](). The bootstrap script searches for Python using the following command candidates in order: `py -3`, `python`, or `python3` [scripts/bootstrap-shared-venv.ps1:6-10]().

## Environment Configuration

Each service requires a `.env` file located in its respective directory within `apps/`. These files define server networking, database connections, and API credentials.

### Configuration Templates
The codebase provides example templates that should be copied to `.env` files:

| Service | Template File | Default Port | Purpose |
| :--- | :--- | :--- | :--- |
| **Auth Portal** | `.env.auth-portal.example` | `8010` | Public gateway and mode selection [apps/auth-portal/.env.auth-portal.example:12-12]() |
| **MultiAgent** | `.env.multiagent.example` | `8011` | Rapid ideation workspace [apps/multiagent/.env.multiagent.example:13-13]() |
| **NovelClaw** | `.env.novelclaw.example` | `8012` | Main long-form writing workspace [apps/novelclaw/.env.novelclaw.example:13-13]() |

### Key Variables
*   `DATABASE_URL`: Points to the SQLite database (typically `./local_web_portal/data/app.db`) [.env.novelclaw.example:9-9]().
*   `RUNS_DIR`: Filesystem path where generation artifacts and logs are stored [.env.novelclaw.example:16-16]().
*   `SECRET_KEY`: Used for session signing via `SessionMiddleware` [.env.auth-portal.example:8-8]().

**Sources:** [.env.auth-portal.example:1-13](), [.env.multiagent.example:1-14](), [.env.novelclaw.example:1-18](), [RUN_LOCAL_WEB.md:53-55]()

## Shared Virtual Environment Bootstrapping

NovelClaw uses a "shared venv" strategy to minimize disk usage and ensure dependency consistency across the three services. The `bootstrap-shared-venv.ps1` script automates this process.

### Implementation Details: `bootstrap-shared-venv.ps1`
1.  **Venv Creation**: Creates a virtual environment at the project root named `.venv-shared` [scripts/bootstrap-shared-venv.ps1:3-3]().
2.  **Core Upgrades**: Updates `pip`, `setuptools`, and `wheel` [scripts/bootstrap-shared-venv.ps1:41-41]().
3.  **Lightweight Installation**: The function `Install-RequirementFileLight` [scripts/bootstrap-shared-venv.ps1:46-46]() filters out heavy machine-learning dependencies (e.g., `torch`, `transformers`, `sentence-transformers`) during the initial bootstrap to speed up setup [scripts/bootstrap-shared-venv.ps1:56-68]().
4.  **Multi-Service Aggregation**: It sequentially installs requirements from:
    *   `apps/auth-portal/requirements.txt` [scripts/bootstrap-shared-venv.ps1:90-90]()
    *   `apps/multiagent/requirements.txt` [scripts/bootstrap-shared-venv.ps1:91-92]()
    *   `apps/novelclaw/requirements.txt` [scripts/bootstrap-shared-venv.ps1:93-94]()

### Bootstrap Flow Diagram

Title: Virtual Environment Bootstrap Logic
```mermaid
graph TD
    Start["Start bootstrap-shared-venv.ps1"] --> CheckVenv{"Test-Path .venv-shared?"}
    CheckVenv -- No --> ResolvePy["Resolve-BootstrapPython"]
    ResolvePy --> CreateVenv["python -m venv .venv-shared"]
    CreateVenv --> UpgradePip["pip install --upgrade pip"]
    CheckVenv -- Yes --> UpgradePip
    UpgradePip --> InstallPortal["Install Auth Portal Req"]
    InstallPortal --> InstallMA["Install MultiAgent Req"]
    InstallMA --> InstallNC["Install NovelClaw Req"]
    InstallNC --> Done["[ok] shared venv ready"]

    subgraph "Install-RequirementFileLight"
        Filter["Filter out torch/transformers"]
        Pip["pip install -r filtered_temp.txt"]
    end
```
**Sources:** [scripts/bootstrap-shared-venv.ps1:1-97]()

## Starting the Services

The local stack can be managed using PowerShell scripts provided in the root and `scripts/` directory.

### Automated Startup
The `START_LOCAL.bat` script performs the following sequence [RUN_LOCAL_WEB.md:20-29]():
1.  Terminates any existing processes listening on ports `8010`, `8011`, and `8012`.
2.  Executes `setup-local-env.ps1` to generate `.env` files from templates.
3.  Runs `bootstrap-shared-venv.ps1`.
4.  Launches all three FastAPI services.

### Manual Commands
For granular control, developers can run:
```powershell
.\scripts\setup-local-env.ps1 -Overwrite
.\scripts\bootstrap-shared-venv.ps1
.\scripts\start-all-local.ps1 -UseSharedVenv
```
[RUN_LOCAL_WEB.md:40-42]()

### Service Topology Diagram

Title: Local Service Interconnect
```mermaid
graph LR
    subgraph "User Browser"
        UI["http://127.0.0.1:8010"]
    end

    subgraph "Service Layer"
        Portal["Auth Portal (8010)"]
        MA["MultiAgent (8011)"]
        NC["NovelClaw (8012)"]
    end

    subgraph "Data Layer"
        DB[("SQLite app.db")]
        Files["/local_web_portal/runs/"]
    end

    UI --> Portal
    Portal -- "Redirects to" --> MA
    Portal -- "Redirects to" --> NC
    
    MA --> DB
    NC --> DB
    NC --> Files
    
    NC -- "job_runner.py" --> Worker["Threaded Worker"]
    MA -- "job_launcher.py" --> Subprocess["External Process"]
```
**Sources:** [RUN_LOCAL_WEB.md:3-7](), [apps/novelclaw/local_web_portal/app/main.py:39-41](), [apps/multiagent/local_web_portal/app/main.py:33-34]()

## Post-Startup Verification

Once the services are running, the following steps confirm a functional environment:
1.  **Mode Selection**: Navigate to `http://127.0.0.1:8010/select-mode` [RUN_LOCAL_WEB.md:12-12]().
2.  **Provider Setup**: Go to the Models page (`/console/models`) and save an API key [RUN_LOCAL_WEB.md:14-14](). This triggers `encrypt_api_key` and stores it in the `ApiCredential` model [apps/novelclaw/local_web_portal/app/main.py:50-50]().
3.  **Session Initialization**: Start a writing session in `/console/chat` [RUN_LOCAL_WEB.md:15-15](). This creates an `IdeaCopilotSession` [apps/novelclaw/local_web_portal/app/main.py:41-41]().
4.  **Run Execution**: Verify that tasks appear in `/console/tasks` and that the `job_runner.py` thread starts processing the `GenerationJob` [apps/novelclaw/local_web_portal/app/main.py:40-41]().

**Sources:** [RUN_LOCAL_WEB.md:9-17](), [apps/novelclaw/local_web_portal/app/main.py:1-53]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- DOCKER_DEPLOYMENT.md
- DOCKER_DEPLOYMENT.zh-CN.md
- Dockerfile
- docker-compose.yml
- docker-start.bat
- docker-start.sh

</details>



This page provides technical details for containerized deployment of NovelClaw using Docker and Docker Compose. The architecture encapsulates the three primary services—`auth-portal`, `multiagent`, and `novelclaw`—into a unified environment, ensuring cross-platform consistency and simplified dependency management.

## Dockerfile Architecture

The system utilizes a single `Dockerfile` located at the project root to build a unified image based on `python:3.10-slim` [[Dockerfile:1-2]](). This image contains the source code and dependencies for all three services, which are then instantiated as separate containers with different entry points in the orchestration layer.

### Build Stages and Dependencies
1.  **System Dependencies**: Installs `gcc`, `g++`, and `git` required for compiling certain Python packages and handling repository-based assets [[Dockerfile:7-11]]().
2.  **Source Injection**: Copies the `apps/`, `scripts/`, and `infra/` directories into the `/app` workspace [[Dockerfile:14-16]]().
3.  **Dependency Layering**:
    *   Upgrades core build tools (`pip`, `setuptools`, `wheel`) [[Dockerfile:19]]().
    *   Installs `auth-portal` requirements [[Dockerfile:22]]().
    *   Installs `multiagent` core and web portal requirements [[Dockerfile:25-26]]().
    *   Installs `novelclaw` core and web portal requirements [[Dockerfile:29-30]]().
4.  **Filesystem Initialization**: Creates persistent data directories for SQLite databases and run artifacts within the image to ensure correct permissions [[Dockerfile:33-36]]().

### Container Environment Mapping

The following diagram illustrates how the `Dockerfile` maps the local project structure to the internal container filesystem.

**Figure 1: Docker Image Filesystem Mapping**
```mermaid
graph TD
    subgraph "Local Filesystem"
        L_APPS["apps/"]
        L_SCRIPTS["scripts/"]
        L_INFRA["infra/"]
    end

    subgraph "Docker Image (/app/)"
        I_APPS["apps/"]
        I_SCRIPTS["scripts/"]
        I_INFRA["infra/"]
        I_DATA["apps/*/local_web_portal/data/"]
        I_RUNS["apps/novelclaw/local_web_portal/runs/"]
    end

    L_APPS -- "COPY" --> I_APPS
    L_SCRIPTS -- "COPY" --> I_SCRIPTS
    L_INFRA -- "COPY" --> I_INFRA
    I_APPS -- "RUN mkdir -p" --> I_DATA
    I_APPS -- "RUN mkdir -p" --> I_RUNS
```
**Sources:** [[Dockerfile:1-43]]()

## Docker Compose Service Definitions

The `docker-compose.yml` file defines the service topology and networking. It orchestrates three containers using the same base image but overriding the `command` and `working_dir` to target specific services [[docker-compose.yml:3-52]]().

### Service Configuration Table

| Service Name | Container Name | Host Port | Internal Port | Working Directory | Command (Entry Point) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `auth-portal` | `novelclaw-auth-portal` | 8010 | 8010 | `/app/apps/auth-portal` | `uvicorn local_web_portal.app.main:app` [[docker-compose.yml:8]]() |
| `multiagent` | `novelclaw-multiagent` | 8011 | 8011 | `/app/apps/multiagent` | `uvicorn local_web_portal.app.main:app` [[docker-compose.yml:24]]() |
| `novelclaw` | `novelclaw-workspace` | 8012 | 8012 | `/app/apps/novelclaw` | `uvicorn local_web_portal.app.main:app` [[docker-compose.yml:40]]() |

### Persistence and Networking
*   **Volumes**: Host directories are mounted to ensure SQLite databases (`*.db`) and writing artifacts (`runs/`) persist across container restarts [[docker-compose.yml:11-13, 27-29, 43-46]]().
*   **Environment**: `.env` files for each service are mounted individually to the respective service directories [[docker-compose.yml:13, 29, 46]]().
*   **Network**: All services share a bridge network named `novelclaw-network` [[docker-compose.yml:54-55]]().

**Sources:** [[docker-compose.yml:1-56]](), [[DOCKER_DEPLOYMENT.md:73-80]]()

## Deployment Scripts and Initialization

To simplify the deployment workflow, the repository provides `docker-start.sh` (Linux/Mac) and `docker-start.bat` (Windows). These scripts automate the environment preparation before invoking `docker-compose`.

### Initialization Logic
1.  **Prerequisite Check**: Validates that Docker and Docker Compose are installed and running [[docker-start.sh:12-21](), [[docker-start.bat:9-15]]().
2.  **Environment Setup**:
    *   Checks for the existence of `.env` files in `apps/auth-portal/`, `apps/multiagent/`, and `apps/novelclaw/`.
    *   If missing, it copies the corresponding `.example` files [[docker-start.sh:29-48](), [[docker-start.bat:23-42]]().
3.  **Directory Provisioning**: Explicitly creates the `data/` and `runs/` directories on the host to prevent permission issues when Docker mounts them [[docker-start.sh:61-64](), [[docker-start.bat:55-58]]().
4.  **Orchestration**: Executes `docker-compose build` followed by `docker-compose up -d` [[docker-start.sh:70-74](), [[docker-start.bat:64-68]]().

**Figure 2: Deployment Script Data Flow**
```mermaid
sequenceDiagram
    participant U as "User"
    participant S as "docker-start.sh/bat"
    participant FS as "Host Filesystem"
    participant DC as "Docker Compose"

    U->>S: Execute Script
    S->>FS: Check/Copy .env.example to .env
    S->>FS: mkdir -p apps/*/local_web_portal/data
    S->>DC: docker-compose build
    S->>DC: docker-compose up -d
    DC->>FS: Mount Volumes (data/, .env)
    DC->>U: Services Available (8010, 8011, 8012)
```
**Sources:** [[docker-start.sh:1-98]](), [[docker-start.bat:1-95]]()

## Build Optimization and Exclusion

The `.dockerignore` file is configured to minimize image size and prevent sensitive or unnecessary files from entering the build context.

### Key Exclusion Patterns
*   **Virtual Environments**: `.venv`, `.venv-shared`, and `venv` are ignored as dependencies are installed directly into the image's system Python [[.dockerignore:15-17]]().
*   **Local Runtime Data**: `*.db`, `*.log`, and `runs/` directories are excluded to ensure the image starts with a clean state [[.dockerignore:34-39]]().
*   **Platform-Specific Binaries**: Windows-specific files like `ISTask.dll` and various `.ps1` or `.bat` scripts are omitted from the Linux-based container [[.dockerignore:51-54, 61]]().
*   **Infra Configs**: Production Nginx and systemd configs are excluded from the app image as they are intended for the host or separate proxy containers [[.dockerignore:57-58]]().

**Sources:** [[.dockerignore:1-62]]()

## Infrastructure and Production Considerations

While the Docker Compose setup is suitable for local development and small-scale deployment, the `infra/` directory provides assets for hardened production environments.

### Production Recommendations
*   **Nginx Reverse Proxy**: Use the templates in `infra/nginx/` to route traffic to the containerized services, providing a single entry point and SSL termination [[DOCKER_DEPLOYMENT.md:111]]().
*   **Systemd Integration**: For deployments not using Docker, `infra/systemd/` contains unit files to manage the services [[DOCKER_DEPLOYMENT.md:117]]().
*   **External Databases**: For high-concurrency environments, it is recommended to replace the SQLite-based volumes with an external database service [[DOCKER_DEPLOYMENT.md:113]]().

**Sources:** [[DOCKER_DEPLOYMENT.md:107-117]](), [[DOCKER_DEPLOYMENT.zh-CN.md:120-130]]()

---

# Page: Auth Portal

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

# Page: Auth Portal Application

# Auth Portal Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.auth-portal.example
- apps/multiagent/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/main.py
- scripts/bootstrap-shared-venv.ps1

</details>



The **Auth Portal** serves as the unified entry point for the NovelClaw system. Operating on port `8010`, it acts as a gateway where users authenticate and select between two primary workspace environments: **MultiAgent** (Mode A) and **NovelClaw** (Mode B). It manages user sessions across the service topology and provides a mechanism for "Preview Users" to access the system without complex registration.

## Core Application Structure

The application is built using **FastAPI** and utilizes **Starlette's SessionMiddleware** for persistent client-side session management. It relies on a SQLite database to store user credentials and profiles.

### Key Components

| Component | Responsibility |
| :--- | :--- |
| **FastAPI App** | The core web server handling routes like `/select-mode` and `/preview-user`. |
| **SessionMiddleware** | Manages signed cookies to track `uid` and `lang` across requests. |
| **SQLite User Model** | Stores persistent user data, including hashed passwords and language preferences. |
| **Mode Selector** | Orchestrates redirects to either the MultiAgent portal (`8011`) or NovelClaw portal (`8012`). |

**Sources:**
- `apps/auth-portal/.env.auth-portal.example:5-12` (Port and Database configuration)
- `apps/multiagent/local_web_portal/app/main.py:71-78` (Middleware implementation reference)
- `apps/novelclaw/local_web_portal/app/main.py:21-21` (SessionMiddleware usage)

## User Management and Authentication

The system uses a `User` model backed by SQLAlchemy. Authentication is handled via standard login/register flows, but a specialized **Preview User** mechanism is provided for rapid onboarding.

### Preview User Mechanism
The preview mechanism allows users to bypass formal registration. When a user enters a preview name, the system:
1. Generates a "preview user" record in the SQLite database.
2. Assigns a unique `uid` to the session.
3. Redirects the user to the mode selection screen.

### Session Persistence
Sessions are secured using a `SECRET_KEY` defined in the environment configuration. The session cookie stores the `uid`, which is then used by downstream services (MultiAgent and NovelClaw) to identify the user via the **Auth Bridge**.

**Sources:**
- `.env.auth-portal.example:8-8` (Secret key configuration)
- `apps/multiagent/local_web_portal/app/main.py:141-148` (Retrieving `uid` from session)
- `apps/novelclaw/local_web_portal/app/main.py:41-41` (User model reference)

## Mode Selection and Data Flow

The central feature of the Auth Portal is the `/select-mode` route. This interface allows users to toggle between two distinct writing workflows.

### Workspace Modes
*   **Mode A (MultiAgent):** Redirects to the `multiagent` service. This mode uses a subprocess-based job launcher (`job_launcher.py`) and is designed for rapid, parallelized agentic tasks.
*   **Mode B (NovelClaw):** Redirects to the `novelclaw` service. This is the "Claw" mode, featuring the `OpenClawManager` and a threaded `job_runner.py` for long-form narrative generation.

### UI Language Toggling
The Auth Portal supports language selection (English and Chinese). This preference is stored in the session and propagated to the workspaces to ensure a consistent internationalized experience via `i18n.py` or the `_ZH_FALLBACKS` dictionary.

### Data Flow: Entry to Workspace
The following diagram illustrates how a user moves from the Auth Portal into a specific workspace.

**Auth Portal Entry Flow**
```mermaid
graph TD
    User["User Browser"] -->|GET /| Portal["Auth Portal (Port 8010)"]
    Portal -->|Check Session| SessionCheck{"uid in Session?"}
    SessionCheck -- "No" --> Login["Login / Preview User"]
    SessionCheck -- "Yes" --> SelectMode["/select-mode UI"]
    
    Login -->|POST /preview-user| CreateUser["Create User in app.db"]
    CreateUser -->|Set uid| SelectMode
    
    SelectMode -->|Click Mode A| ModeA["Redirect to :8011 (MultiAgent)"]
    SelectMode -->|Click Mode B| ModeB["Redirect to :8012 (NovelClaw)"]
    
    ModeA --> SyncA["auth_bridge.py Syncs User"]
    ModeB --> SyncB["NovelClaw App.db Access"]
```
**Sources:**
- `apps/multiagent/local_web_portal/app/main.py:85-96` (Shared portal paths)
- `apps/multiagent/local_web_portal/app/main.py:30-30` (Auth bridge sync)
- `apps/novelclaw/local_web_portal/app/main.py:82-100` (Language fallbacks)

## Implementation Details

### Database Integration
The Auth Portal shares its database schema with the other services to ensure identity consistency. The `DATABASE_URL` typically points to a SQLite file located at `./local_web_portal/data/app.db`.

### Cross-Service Redirection
Redirection is handled using `RedirectResponse` with `status_code=303`. The portal calculates the target URL based on the `shared_portal_url` and `base_path` settings to ensure compatibility with Nginx reverse proxy configurations.

**System Entity Mapping**
```mermaid
graph LR
    subgraph "Auth Portal Entity Space"
        FastAPI_App["FastAPI (app)"]
        Session_MW["SessionMiddleware"]
        User_Model["User (SQLAlchemy Model)"]
    end

    subgraph "Database Space"
        SQLite_DB["app.db (SQLite)"]
    end

    subgraph "Workspace Space"
        MultiAgent_Svc["MultiAgent Portal (:8011)"]
        NovelClaw_Svc["NovelClaw Portal (:8012)"]
    end

    FastAPI_App --> Session_MW
    FastAPI_App -->|Query/Write| User_Model
    User_Model -->|Persist| SQLite_DB
    FastAPI_App -->|303 Redirect| MultiAgent_Svc
    FastAPI_App -->|303 Redirect| NovelClaw_Svc
```

**Sources:**
- `apps/multiagent/local_web_portal/app/main.py:188-206` (Redirect implementation)
- `apps/multiagent/local_web_portal/app/main.py:100-101` (Database metadata creation)
- `.env.auth-portal.example:5-5` (Database URL configuration)
- `scripts/bootstrap-shared-venv.ps1:90-94` (Dependency installation for all services)

---

# Page: Auth Bridge and Cross-Service User Sync

# Auth Bridge and Cross-Service User Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.multiagent.example
- apps/multiagent/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/main.py
- scripts/bootstrap-shared-venv.ps1

</details>



The NovelClaw system utilizes a distributed architecture where user authentication is centralized in the `auth-portal` service, while the writing workspaces (`multiagent` and `novelclaw`) maintain their own local databases for session and job management. To ensure a seamless user experience, the system implements an **Auth Bridge** pattern. This mechanism allows downstream services to verify user identities and synchronize user records from the central authentication database without requiring a shared global database for all application data.

## Sync Mechanism and Data Flow

The synchronization process is triggered whenever a request is made to a protected route in the `multiagent` portal. The service extracts the `uid` from the session cookie and uses the `auth_bridge` to ensure the local database has a matching record with up-to-date metadata (email, username, etc.).

### Cross-Service Identity Propagation

1.  **Session Identification**: The `SessionMiddleware` [apps/multiagent/local_web_portal/app/main.py:71-78]() manages the `uid` stored in the encrypted session cookie.
2.  **User Extraction**: The function `_current_user` [apps/multiagent/local_web_portal/app/main.py:140-148]() retrieves the `uid`.
3.  **Bridge Execution**: Instead of querying the local `User` table directly, it calls `sync_user_from_auth_db` [apps/multiagent/local_web_portal/app/auth_bridge.py:28-66]().
4.  **Remote Lookup**: The bridge connects to the `AUTH_DATABASE_URL` [apps/multiagent/local_web_portal/app/auth_bridge.py:22]() (typically the `auth-portal` SQLite file).
5.  **Local Upsert**: If the user exists in the auth database but not locally, a new record is created. If they exist in both, the local record is updated to match the auth database's current state.

### Logic Flow: User Synchronization
The following diagram illustrates how the `multiagent` service interacts with the `auth-portal` database via the `auth_bridge`.

```mermaid
sequenceDiagram
    participant Client as "Browser"
    participant MA as "MultiAgent App (main.py)"
    participant Bridge as "auth_bridge.py"
    participant AuthDB as "Auth Portal DB (SQLite)"
    participant LocalDB as "MultiAgent DB (SQLite)"

    Client->>MA: Request /dashboard
    MA->>MA: _current_user(request)
    MA->>Bridge: sync_user_from_auth_db(db, user_id)
    Bridge->>Bridge: get_auth_engine() (LRU Cached)
    Bridge->>AuthDB: SELECT * FROM users WHERE id = user_id
    AuthDB-->>Bridge: User Record (email, username, etc)
    Bridge->>LocalDB: SELECT * FROM users WHERE id = user_id
    alt User Missing Locally
        Bridge->>LocalDB: INSERT INTO users (...)
    else User Exists
        Bridge->>LocalDB: UPDATE users SET email=..., username=...
    end
    Bridge-->>MA: Local User Object
    MA-->>Client: Render Dashboard
```
**Sources:** [apps/multiagent/local_web_portal/app/main.py:140-148](), [apps/multiagent/local_web_portal/app/auth_bridge.py:28-66]()

## Implementation Details

### The LRU-Cached Engine Pattern
To avoid the overhead of recreating database engines on every request, `auth_bridge.py` uses the `@lru_cache` decorator on the engine creation function. This ensures that the connection pool to the authentication database is persisted across the lifecycle of the FastAPI worker process.

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Engine Factory** | `get_auth_engine()` | Creates a SQLAlchemy engine for the auth database [apps/multiagent/local_web_portal/app/auth_bridge.py:16-25](). |
| **Sync Logic** | `sync_user_from_auth_db()` | Coordinates the cross-database data movement [apps/multiagent/local_web_portal/app/auth_bridge.py:28-66](). |
| **Auth Schema** | `AuthUser` | A minimal SQLAlchemy model representing the user table in the `auth-portal` [apps/multiagent/local_web_portal/app/auth_bridge.py:11-14](). |

### Configuration
The bridge relies on the `AUTH_DATABASE_URL` environment variable. In a standard deployment, this points to the relative path of the `auth-portal` database file.

*   **Default Path**: `sqlite:///../auth-portal/local_web_portal/data/app.db` [apps/multiagent/local_web_portal/app/auth_bridge.py:22]()
*   **Fallback**: If the environment variable is not set, it defaults to the `auth-portal` directory structure relative to the `multiagent` app.

**Sources:** [apps/multiagent/local_web_portal/app/auth_bridge.py:1-25]()

## Code Entity Mapping

The following diagram maps the high-level "Auth Bridge" concept to specific functions and classes within the codebase.

```mermaid
classDiagram
    class FastAPI_App {
        +_current_user(Request, Session)
        +_require_user(Request, Session)
    }
    class AuthBridge {
        +get_auth_engine()
        +sync_user_from_auth_db(db, user_id)
    }
    class Models {
        <<SQLAlchemy>>
        User
        AuthUser
    }
    
    FastAPI_App ..> AuthBridge : calls
    AuthBridge ..> Models : uses AuthUser for source
    AuthBridge ..> Models : updates User for target
    AuthBridge : @lru_cache get_auth_engine
```

**Sources:** [apps/multiagent/local_web_portal/app/main.py:140-155](), [apps/multiagent/local_web_portal/app/auth_bridge.py:11-66]()

## Security Considerations

1.  **Session Secret Consistency**: Both the `auth-portal` and the downstream services must share the same `SESSION_SECRET` to correctly decrypt the session cookies [apps/multiagent/local_web_portal/app/main.py:73]().
2.  **Read-Only Access**: While the bridge has write access to the *local* database, it only performs `SELECT` operations on the *authentication* database [apps/multiagent/local_web_portal/app/auth_bridge.py:41]().
3.  **Scoped Sync**: The synchronization is scoped strictly to the `user_id` present in the session, preventing unauthorized bulk data exposure [apps/multiagent/local_web_portal/app/auth_bridge.py:28]().

**Sources:** [apps/multiagent/local_web_portal/app/main.py:71-78](), [apps/multiagent/local_web_portal/app/auth_bridge.py:28-45]()

---

# Page: NovelClaw Core Workspace

# NovelClaw Core Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/novelclaw/local_web_portal/app/templates/base.html
- apps/novelclaw/workflow/executor.py

</details>



The **NovelClaw Core Workspace** (running on port `8012`) is the primary environment for long-form fiction generation and narrative management. It integrates a FastAPI backend with a sophisticated multi-agent workflow engine to handle complex storytelling tasks, from initial ideation to multi-chapter manuscript production.

### High-Level Architecture

The workspace is built on a decoupled architecture where the web server manages state and user interaction, while a dedicated worker process handles the computationally expensive generation logic.

```mermaid
graph TD
    subgraph "Web Layer (Port 8012)"
        A["FastAPI App [main.py]"] --> B["SQLAlchemy DB [app.db]"]
        A --> C["Jinja2 Templates [Console UI]"]
    end

    subgraph "Execution Layer"
        D["Job Runner [job_runner.py]"] --> E["CompositiveExecutor [executor.py]"]
        E --> F["OpenClawManager [claw_manager.py]"]
        E --> G["Memory System [rag/]"]
    end

    A -- "Creates Job" --> B
    D -- "Polls & Executes" --> B
    E -- "Logs Events" --> H["progress.log / worker.log"]
    A -- "Polls Progress" --> H
```
**Sources:** [apps/novelclaw/local_web_portal/app/main.py:1-50](), [apps/novelclaw/workflow/executor.py:30-73]()

---

### Web Portal Backend
The backend is a FastAPI application that serves as the administrative and operational hub. It manages user authentication, provider configurations (LLM API keys), and the lifecycle of generation sessions.

*   **Route Management:** Handles endpoints for chat, storyboard editing, memory bank management, and manuscript exports.
*   **Security:** Uses Fernet encryption for sensitive API credentials and bcrypt for user passwords.
*   **Persistence:** Tracks `GenerationJob`, `IdeaCopilotSession`, and `ProviderConfig` via SQLAlchemy.

For details, see [Web Portal Backend](#4.1).

**Sources:** [apps/novelclaw/local_web_portal/app/main.py:1-100]()

---

### Job Execution and Worker Process
To prevent long-running LLM calls from blocking the web server, NovelClaw utilizes a threaded `job_runner.py`.

*   **Worker Process:** Jobs are executed in a subprocess or dedicated thread, communicating with the frontend via filesystem IPC (`progress.log`, `claw_ask.json`).
*   **Lifecycle:** Includes stall detection and startup recovery to ensure interrupted jobs can be resumed or safely failed.

For details, see [Job Execution and Worker Process](#4.2).

---

### Console UI and Templates
The "Console" is a Jinja2-based single-page-application-like interface. It provides a specialized environment for "Human-in-the-Loop" writing.

*   **Sidebar Navigation:** Provides quick access to "Memory Zones" (Premise, Author Brief, Canon State) and "Craft Tools" (Style, Characters, World).
*   **Contextual UI:** The sidebar uses a `session_suffix` to maintain state across different views of the same project [apps/novelclaw/local_web_portal/app/templates/base.html:30-31]().

For details, see [Console UI and Templates](#4.3).

---

### Dashboard and Live Run Interface
The Dashboard is the primary workspace where the transition from ideation to generation occurs.

*   **Idea Copilot Phase:** An interactive chat interface used to refine the story premise.
*   **Live Run:** Once a job starts, the UI switches to a real-time monitoring mode, displaying the "Mission Focus" and live logs from the `CompositiveExecutor`.

For details, see [Dashboard and Live Run Interface](#4.4).

---

### Core Entity Mapping
This diagram bridges the functional workspace components to their respective code entities.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Direction["'Write a Sci-Fi Novel'"]
        State["'Current Chapter Progress'"]
    end

    subgraph "Code Entity Space"
        Direction --> |"POST /idea-copilot/reply"| Agent["IdeaCopilotAgent"]
        Agent --> |"Creates"| Job["GenerationJob [Model]"]
        Job --> |"Managed by"| Runner["JobRunner [job_runner.py]"]
        Runner --> |"Invokes"| Exec["CompositiveExecutor [executor.py]"]
        Exec --> |"Updates"| Mem["MemorySystem [rag/memory_system.py]"]
    end
```
**Sources:** [apps/novelclaw/workflow/executor.py:30-73](), [apps/novelclaw/local_web_portal/app/main.py:1-50]()

### Workflow Orchestration
The `CompositiveExecutor` acts as the "brain" of the workspace, coordinating various specialized agents.

| Component | Responsibility | Code Entity |
| :--- | :--- | :--- |
| **Orchestrator** | Coordinates agents and chapter loops | `CompositiveExecutor` [apps/novelclaw/workflow/executor.py:30]() |
| **Autonomous Agent** | Handles tool-use and "Claw Mode" | `OpenClawManager` [apps/novelclaw/workflow/claw_manager.py:1]() |
| **Quality Control** | Scores and evaluates drafts | `RewardSystem` [apps/novelclaw/workflow/reward_system.py:1]() |
| **Memory Manager** | Maintains narrative continuity | `MemorySystem` [apps/novelclaw/rag/memory_system.py:1]() |

**Sources:** [apps/novelclaw/workflow/executor.py:164-178]()

---

# Page: Web Portal Backend

# Web Portal Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.novelclaw.example
- apps/multiagent/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/templates/base.html
- scripts/bootstrap-shared-venv.ps1

</details>



The **Web Portal Backend** for NovelClaw is a FastAPI-based service responsible for managing the user lifecycle, story generation jobs, model configurations, and the persistence of narrative assets. It serves as the bridge between the high-level user interface and the underlying `CompositiveExecutor` and `OpenClawManager` workflow engines.

The backend is primarily defined in `apps/novelclaw/local_web_portal/app/main.py` [apps/novelclaw/local_web_portal/app/main.py:1-100](). It handles complex state transitions for the **Idea Copilot**, manages the **Job Runner** thread, and provides secure storage for API credentials.

### System Architecture and Data Flow

The backend operates within a three-service topology. While the `auth-portal` handles initial gateway duties, the NovelClaw backend (port 8012) maintains its own local state for project-specific data.

**Natural Language to Code Entity Mapping**
The following diagram illustrates how user-facing concepts in the "Natural Language Space" map to specific code entities and database models within the NovelClaw backend.

| Natural Language Concept | Code Entity / Model | Implementation File |
| :--- | :--- | :--- |
| **Writing Session** | `IdeaCopilotSession` | [apps/novelclaw/local_web_portal/app/models.py:41-41]() |
| **Generation Task** | `GenerationJob` | [apps/novelclaw/local_web_portal/app/models.py:41-41]() |
| **Model Config** | `ProviderConfig` | [apps/novelclaw/local_web_portal/app/models.py:41-41]() |
| **API Keys** | `ApiCredential` | [apps/novelclaw/local_web_portal/app/models.py:41-41]() |
| **Claw Skills** | `CapabilityPreference` | [apps/novelclaw/local_web_portal/app/models.py:41-41]() |

**Data Flow: From Idea to Manuscript**
This diagram shows the transition of data from the initial chat interface through the database models to the execution engine.

```mermaid
graph TD
    User["User Interface"] -- "POST /idea-copilot/reply" --> Main["main.py: IdeaCopilot Routes"]
    Main -- "Update State" --> ICS["Model: IdeaCopilotSession"]
    ICS -- "Confirm & Transition" --> GJ["Model: GenerationJob"]
    GJ -- "Thread Start" --> JR["job_runner.py: run_generation_job"]
    JR -- "Instantiate" --> CE["executor.py: CompositiveExecutor"]
    CE -- "Read/Write" --> FS["Filesystem: /runs/{run_id}/"]
    
    subgraph "Database (SQLAlchemy)"
        ICS
        GJ
        UserTable["Model: User"]
    end
```
Sources: [apps/novelclaw/local_web_portal/app/main.py:28-41](), [apps/novelclaw/local_web_portal/app/models.py:41-41](), [apps/novelclaw/local_web_portal/app/main.py:100-138]()

### Database Models and Security

The backend utilizes SQLAlchemy for ORM, targeting a SQLite database located at `local_web_portal/data/app.db` [apps/novelclaw/local_web_portal/app/main.py:9-9]().

#### Key Models
*   **User**: Stores account details and password hashes [apps/novelclaw/local_web_portal/app/models.py:41-41]().
*   **GenerationJob**: Tracks the lifecycle of a writing task (`queued`, `running`, `completed`, `failed`) and stores metadata like `chapter_count` and `error_message` [apps/novelclaw/local_web_portal/app/main.py:104-138]().
*   **IdeaCopilotSession**: Persists the iterative dialogue state between the user and the `IdeaCopilotAgent` [apps/novelclaw/local_web_portal/app/main.py:28-38]().
*   **ApiCredential**: Stores encrypted API keys for providers like OpenAI or Anthropic [apps/novelclaw/local_web_portal/app/main.py:50-50]().

#### Security Implementation
*   **Encryption**: API keys are never stored in plain text. The system uses **Fernet symmetric encryption** via `encrypt_api_key` and `decrypt_api_key` [apps/novelclaw/local_web_portal/app/security.py:50-50]().
*   **Password Hashing**: User passwords are secured using `bcrypt` via `hash_password` and `verify_password` [apps/novelclaw/local_web_portal/app/security.py:50-50]().
*   **Session Management**: FastAPI `SessionMiddleware` manages user sessions using a `SESSION_SECRET` [apps/novelclaw/local_web_portal/app/main.py:71-78]().

Sources: [apps/novelclaw/local_web_portal/app/main.py:39-51](), [apps/novelclaw/local_web_portal/app/models.py:41-41](), [apps/novelclaw/local_web_portal/app/security.py:50-50]()

### HTTP Route Groups

The backend is organized into several functional route groups:

| Route Group | Purpose | Key Functions |
| :--- | :--- | :--- |
| **/console/chat** | Main workspace UI | Renders `dashboard.html` [apps/novelclaw/local_web_portal/app/main.py:104-104]() |
| **/idea-copilot** | Story refinement logic | `start`, `reply`, `confirm` [apps/novelclaw/local_web_portal/app/main.py:28-38]() |
| **/jobs** | Generation job control | `run_generation_job`, status polling [apps/novelclaw/local_web_portal/app/main.py:40-41]() |
| **/providers** | Model & API management | `get_provider_specs`, key storage [apps/novelclaw/local_web_portal/app/main.py:42-49]() |
| **/console/memory** | RAG & Continuity view | Accesses `MemorySystem` zones [apps/novelclaw/local_web_portal/app/main.py:24-24]() |
| **/manuscript** | Content export | ZIP generation, chapter reading [apps/novelclaw/local_web_portal/app/main.py:6-8]() |

Sources: [apps/novelclaw/local_web_portal/app/main.py:24-51]()

### Provider Registry and Settings Resolution

NovelClaw uses a flexible provider system to support multiple LLM backends. The `provider_registry.py` handles the normalization of model "slugs" and API formats [apps/novelclaw/local_web_portal/app/provider_registry.py:42-49]().

**Settings Resolution Hierarchy:**
1.  **Environment Variables**: Defined in `.env.novelclaw` (e.g., `DATABASE_URL`, `RUNS_DIR`) [.env.novelclaw.example:1-18]().
2.  **Config Class**: The `Config` object in `config.py` provides defaults and parses env vars [apps/novelclaw/local_web_portal/app/main.py:23-23]().
3.  **Runtime Settings**: The `settings` object in `settings.py` resolves paths relative to `BASE_DIR` [apps/novelclaw/local_web_portal/app/main.py:51-51]().

**Provider Interaction Diagram**
This diagram shows how the backend resolves which model to use for a specific job.

```mermaid
graph LR
    subgraph "main.py: Provider Resolution"
        Req["Request: provider_slug"] -- "lookup" --> PR["provider_registry.py"]
        PR -- "get_provider_specs" --> Specs["ProviderSpec List"]
    end
    
    subgraph "Database"
        PC["Model: ProviderConfig"] -- "contains" --> ModelName["Model Name (e.g. gpt-4)"]
        AC["Model: ApiCredential"] -- "decrypts to" --> APIKey["Plaintext Key"]
    end
    
    Specs --> LLMC["utils/llm_client.py: LLMClient"]
    ModelName --> LLMC
    APIKey --> LLMC
```
Sources: [apps/novelclaw/local_web_portal/app/main.py:26-49](), [apps/novelclaw/local_web_portal/app/models.py:41-41](), [.env.novelclaw.example:1-18]()

### Job Execution and Startup Recovery

When a user confirms a refined idea, the backend transitions the `IdeaCopilotSession` into a `GenerationJob`.

*   **Threaded Execution**: Jobs are executed in a background thread using `run_generation_job` to avoid blocking the FastAPI event loop [apps/novelclaw/local_web_portal/app/main.py:40-40]().
*   **Startup Recovery**: During the `startup` event, the backend checks for "stale" jobs. Any job marked as `running` or `queued` that hasn't been updated within the `startup_recovery_seconds` threshold is automatically marked as `failed` [apps/multiagent/local_web_portal/app/main.py:99-138](). This ensures the UI doesn't show perpetual "Running" states after a server crash.

Sources: [apps/novelclaw/local_web_portal/app/main.py:40-40](), [apps/multiagent/local_web_portal/app/main.py:99-138]()

---

# Page: Job Execution and Worker Process

# Job Execution and Worker Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/multiagent/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/main.py
- apps/novelclaw/workflow/executor.py
- scripts/bootstrap-shared-venv.ps1

</details>



This page details the lifecycle of a generation job in NovelClaw, from its creation via the Idea Copilot to its execution within a dedicated worker process. It covers the threaded management of jobs, the subprocess-based execution model, and the filesystem-based Inter-Process Communication (IPC) used for Human-in-the-Loop (HITL) interactions.

## Job Lifecycle and Management

Generation jobs are represented by the `GenerationJob` SQLAlchemy model [apps/novelclaw/local_web_portal/app/models.py:53-85](). When a user confirms a story brief in the Idea Copilot, a job is created with a `queued` status.

### Startup Recovery
Upon application startup, the system performs a recovery check to handle stale jobs resulting from unexpected service restarts.
*   **Running Cutoff**: Jobs marked as `running` but without a heartbeat within the `startup_recovery_seconds` window are marked as `failed` [apps/novelclaw/local_web_portal/app/main.py:112-127]().
*   **Queued Cutoff**: Jobs that have remained `queued` longer than `stale_queued_seconds` are also marked as `failed` [apps/novelclaw/local_web_portal/app/main.py:129-135]().

### Threaded Job Runner
The `job_runner.py` module manages a background thread that monitors the database for queued jobs.

1.  **Polling**: The runner continuously checks for jobs with `status="queued"`.
2.  **Concurrency**: It ensures only one job runs at a time per instance to prevent resource contention.
3.  **Execution**: When a job is picked up, the status is updated to `running`, and `run_generation_job` invokes the worker subprocess [apps/novelclaw/local_web_portal/app/job_runner.py:25-60]().

**Sources:** [apps/novelclaw/local_web_portal/app/main.py:109-145](), [apps/novelclaw/local_web_portal/app/job_runner.py:1-70]()

## Worker Process Architecture

NovelClaw uses a subprocess model for job execution to ensure memory isolation and to allow the `CompositiveExecutor` to run independently of the FastAPI web server.

### The Entry Point: `worker_process.py`
The `worker_process.py` script is the entry point for the subprocess. It performs the following steps:
1.  **Environment Setup**: Loads configuration and initializes the `LLMClient`.
2.  **Context Assembly**: Reconstructs the generation context (topic, idea, style tags) from the `GenerationJob` record.
3.  **Executor Initialization**: Instantiates the `CompositiveExecutor` [apps/novelclaw/workflow/executor.py:30-73]().
4.  **Execution**: Calls `executor.generate_long_text()` to begin the iterative writing loop [apps/novelclaw/workflow/executor.py:210-250]().

### Process Flow Diagram
The following diagram illustrates the transition from the Web Portal to the Worker Process.

**Job Dispatch and Execution Flow**
```mermaid
graph TD
    subgraph "Web Portal Space (Main Process)"
        A["main.py: /idea-copilot/confirm"] --> B["SQLAlchemy: GenerationJob (status='queued')"]
        B --> C["job_runner.py: Threaded Poller"]
        C --> D["job_runner.py: run_generation_job()"]
    end

    subgraph "Worker Space (Subprocess)"
        D -- "python worker_process.py --job_id" --> E["worker_process.py: main()"]
        E --> F["executor.py: CompositiveExecutor"]
        F --> G["executor.py: generate_long_text()"]
        G --> H["claw_manager.py: OpenClawManager"]
    end

    subgraph "Filesystem IPC"
        H -- "Write progress" --> I["runs/{id}/progress.log"]
        H -- "Check cancel" --> J["runs/{id}/cancel.flag"]
    end
```
**Sources:** [apps/novelclaw/local_web_portal/app/job_runner.py:40-65](), [apps/novelclaw/workflow/executor.py:30-250]()

## Filesystem IPC and Progress Tracking

Because the worker runs in a separate process, communication with the UI is handled via specific files located in the `runs/<job_id>/` directory.

### Progress and Logging
*   **`worker.log`**: Contains the raw stdout/stderr of the worker process, used for deep technical debugging.
*   **`progress.log`**: A structured log of events (e.g., `chapter_start`, `outline_ready`) used by the frontend to render the progress bar and status updates [apps/novelclaw/local_web_portal/app/main.py:57-80]().
*   **`output.txt`**: The current accumulated manuscript text.

### Human-in-the-Loop (Claw Mode)
When `execution_mode` is set to `claw`, the `OpenClawManager` may pause execution to ask the user for clarification or feedback. This is handled via JSON files:
1.  **`claw_ask.json`**: The worker writes the question and available options to this file and enters a wait loop.
2.  **`claw_reply.json`**: The Web Portal writes the user's response to this file. The worker detects the file, reads the content, deletes it, and resumes execution.

### Cancellation Mechanism
The worker process periodically checks for the existence of a `cancel.flag` file in the run directory. If found, the `CompositiveExecutor` terminates the current loop gracefully, and the `job_runner` updates the database status to `failed` [apps/novelclaw/local_web_portal/app/job_runner.py:55-62]().

**Sources:** [apps/novelclaw/workflow/executor.py:90-107](), [apps/novelclaw/local_web_portal/app/main.py:57-80](), [apps/novelclaw/local_web_portal/app/settings.py:51-51]()

## Chapter Management and ZIP Export

As the `CompositiveExecutor` completes chapters, they are stored as individual files within the `runs/<job_id>/chapters/` directory.

### ZIP Packaging
The system provides a route to download the entire manuscript as a ZIP archive.
*   **Function**: `download_job_chapters` in `main.py`.
*   **Logic**: It iterates through the `chapters/` directory, adding each `.txt` or `.md` file to a `ZipFile` object [apps/novelclaw/local_web_portal/app/main.py:8-18]().
*   **Naming**: The ZIP file is named using the job ID or the book title if available.

**Sources:** [apps/novelclaw/local_web_portal/app/main.py:1-20]()

## Implementation Details: MultiAgent vs NovelClaw

While both services handle jobs, they use different execution strategies:

| Feature | NovelClaw (`port 8012`) | MultiAgent (`port 8011`) |
| :--- | :--- | :--- |
| **Runner** | `job_runner.py` (Threaded) | `job_launcher.py` (Process-based) |
| **Concurrency** | Single active job per instance | Multiple subprocesses |
| **Agent Loop** | `OpenClawManager` (ReAct) | `executor.py` (Fixed Workflow) |
| **IPC** | `claw_ask.json` / `claw_reply.json` | Not supported (Non-interactive) |

**Sources:** [apps/novelclaw/local_web_portal/app/job_runner.py:1-10](), [apps/multiagent/local_web_portal/app/job_launcher.py:1-10]()

---

# Page: Console UI and Templates

# Console UI and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/novelclaw/local_web_portal/app/templates/base.html
- apps/novelclaw/local_web_portal/app/templates/dashboard.html
- apps/novelclaw/local_web_portal/app/templates/server_dashboard_live.html

</details>



The NovelClaw user interface is built using **Jinja2** templates and a responsive **Console Shell** architecture. It provides a specialized writing environment that integrates multi-turn dialogue (Idea Copilot) with deep-dive views into the narrative engine's state, including memory banks, storyboards, and manuscript progress.

## Console Shell and Base Layout

The core of the UI is defined in `base.html`, which implements the `console-shell` layout. This layout provides a persistent sidebar and a main content area.

### Sidebar Navigation and Persistence
The sidebar is structured into functional groups (Conversation, Studio, Memory, Craft Tools) and utilizes several state-management techniques:

*   **Session Suffix Context**: Most navigation links append a `session_suffix` (e.g., `?session_id=123`) to maintain the context of the currently active project as the user navigates between different views [apps/novelclaw/local_web_portal/app/templates/base.html:30-30]().
*   **Sidebar Collapse**: The sidebar's collapsed/expanded state is managed via a toggle button [apps/novelclaw/local_web_portal/app/templates/base.html:41-41](). The state is persisted in `localStorage` and applied via the `is-collapsed` class on the `console-sidebar` element.
*   **Custom Label Persistence**: The system supports persistent custom labels for navigation items, identified by `data-user-label-key` attributes [apps/novelclaw/local_web_portal/app/templates/base.html:46-46]().

### Data Flow: Base Template to View
The following diagram illustrates how global state and session context are injected into the Jinja2 rendering pipeline for the console shell.

**Console UI Data Flow**
```mermaid
graph TD
    subgraph "Backend (FastAPI/Jinja2 Context)"
        A["Request Context"] --> B["ui_text() / ui_texts"]
        A --> C["active_session Object"]
        A --> D["status_summary Dictionary"]
    end

    subgraph "base.html (Console Shell)"
        B --> E["Localization Labels"]
        C --> F["session_suffix Generation"]
        D --> G["Sidebar Status Card"]
        F --> H["Nav Links (?session_id=...)"]
    end

    subgraph "Client-side Persistence"
        I["localStorage"] -- "sidebar_collapsed" --> J["DOM: .console-sidebar"]
        I -- "nav_labels" --> K["DOM: [data-user-label-key]"]
    end
```
Sources: [apps/novelclaw/local_web_portal/app/templates/base.html:2-25](), [apps/novelclaw/local_web_portal/app/templates/base.html:30-31](), [apps/novelclaw/local_web_portal/app/templates/base.html:75-85]()

## Template Hierarchy

The console utilizes a set of specialized templates for different workspace zones. Most of these extend `base.html`.

| Template | Purpose | Key Features |
| :--- | :--- | :--- |
| `dashboard.html` | The primary workspace. | Switches between Idea Copilot and Live Run views. |
| `console_models.html` | Provider/Model config. | API key management and capability preferences. |
| `console_manuscript.html`| Manuscript viewer. | Multi-mode view: Read, Outline, and Planning. |
| `console_storyboard.html`| Narrative timeline. | Visualizes chapter-by-chapter plot beats. |
| `console_memory.html` | Memory bank browser. | Visualizes the 16 CLAW_BANKS (e.g., world_state). |
| `console_status.html` | System diagnostics. | Displays job logs, worker status, and event history. |

### Memory Zone Navigation
The memory system is divided into "Zones" to help users navigate the large volume of narrative data. In `base.html`, specific routes are mapped to these zones:
*   **Story Premise**: `/console/memory/zone/premise` [apps/novelclaw/local_web_portal/app/templates/base.html:59-59]()
*   **Canon State**: `/console/memory/zone/canon_state` [apps/novelclaw/local_web_portal/app/templates/base.html:63-63]()
*   **Runtime**: `/console/memory/zone/runtime` [apps/novelclaw/local_web_portal/app/templates/base.html:64-64]()

Sources: [apps/novelclaw/local_web_portal/app/templates/base.html:58-65](), [apps/novelclaw/local_web_portal/app/templates/dashboard.html:1-5]()

## Dashboard Implementation

The `dashboard.html` template serves as the `Conversation Workspace`. It is a complex template that handles the transition from the **Idea Copilot** phase to the **Live Run** phase.

### Layout and Data Attributes
The dashboard uses `data-*` attributes to pass configuration and localization strings to the client-side JavaScript (`idea_copilot_live.js` and `chat_run_live.js`):
*   `data-idea-copilot-root`: Identifies the root element for the Idea Copilot engine [apps/novelclaw/local_web_portal/app/templates/dashboard.html:7-7]().
*   `data-session-id`: Passes the `chat_session.id` for polling [apps/novelclaw/local_web_portal/app/templates/dashboard.html:9-9]().
*   `data-label-thinking`: Localization for the AI's processing state [apps/novelclaw/local_web_portal/app/templates/dashboard.html:12-12]().

### Sidebar Mission Focus
While in the dashboard, the sidebar displays a "Mission Focus" card. This card shows:
1.  **Refined Idea**: The current summarized version of the story brief [apps/novelclaw/local_web_portal/app/templates/dashboard.html:66-66]().
2.  **Inline Editor**: A hidden form that allows manual editing of the brief, which triggers a call to `saveBrief(session_id)` [apps/novelclaw/local_web_portal/app/templates/dashboard.html:67-74]().
3.  **Quick Stats**: Displays round count, session status, and memory count [apps/novelclaw/local_web_portal/app/templates/dashboard.html:76-92]().

**Dashboard Component Mapping**
```mermaid
graph LR
    subgraph "Browser DOM (dashboard.html)"
        D_ROOT["[data-idea-copilot-root]"]
        D_SIDE["[chat-side-panel]"]
        D_CHAT["[chat-stage]"]
    end

    subgraph "Code Entities"
        D_ROOT --- JS_COPILOT["idea_copilot_live.js"]
        D_SIDE --- BRIEF_EDIT["saveBrief() function"]
        D_CHAT --- POLL_ROUTE["/idea-copilot/{id}/poll"]
    end

    subgraph "Data Attributes"
        D_ROOT --- ATTR_ID["data-session-id"]
        D_ROOT --- ATTR_REPLY["data-reply-pending"]
    end
```
Sources: [apps/novelclaw/local_web_portal/app/templates/dashboard.html:5-23](), [apps/novelclaw/local_web_portal/app/templates/dashboard.html:57-75](), [apps/novelclaw/local_web_portal/app/templates/dashboard.html:110-116]()

## Live Run Transition

When a `GenerationJob` is initiated from the Idea Copilot, the dashboard transitions to a "Live Run" view. This is facilitated by `server_dashboard_live.html`, which extends `dashboard.html` [apps/novelclaw/local_web_portal/app/templates/server_dashboard_live.html:1-1]().

In this mode:
1.  The `data-label-run-started` message is displayed [apps/novelclaw/local_web_portal/app/templates/dashboard.html:22-22]().
2.  The UI begins polling for job progress rather than copilot turns.
3.  The sidebar's "Quick Jump" section provides direct access to the `Storyboard` and `Manuscript` as they are being generated [apps/novelclaw/local_web_portal/app/templates/dashboard.html:112-113]().

Sources: [apps/novelclaw/local_web_portal/app/templates/dashboard.html:22-22](), [apps/novelclaw/local_web_portal/app/templates/server_dashboard_live.html:1-1]()

---

# Page: Dashboard and Live Run Interface

# Dashboard and Live Run Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/novelclaw/local_web_portal/app/static/chat_run_live.js
- apps/novelclaw/local_web_portal/app/templates/dashboard.html
- apps/novelclaw/local_web_portal/app/templates/server_dashboard_live.html

</details>



The **Dashboard** is the primary conversation workspace in NovelClaw. It facilitates the transition from the **Idea Copilot** phase (iterative story refinement) to the **Live Run** phase (autonomous or semi-autonomous manuscript generation). It serves as a unified command center, replacing traditional multi-page administrative interfaces with a single-thread interaction model.

## 1. Conversation Workspace Architecture

The dashboard is implemented via `dashboard.html` and operates in two distinct logical states:
1.  **Idea Copilot Mode**: A polling-based chat interface where the user collaborates with an agent to define the "Mission Focus" (Writing Brief).
2.  **Live Run Mode**: Triggered when the backend assigns a `final_job_id` to the session, indicating that the `CompositiveExecutor` has begun processing.

### Data Flow: Copilot to Live Run
The client-side logic monitors the session state via `idea_copilot_live.js`. When the backend `IdeaCopilotAgent` detects a "generation intent" and creates a `GenerationJob`, the frontend detects the `final_job_id` and reloads the interface into the Live Run view.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input"]
        Brief["Mission Focus (Brief)"]
        Chat["Chat History"]
    end

    subgraph "Code Entity Space"
        IC_Agent["IdeaCopilotAgent (apps/novelclaw/agents/idea_copilot.py)"]
        Session["IdeaCopilotSession (SQLAlchemy Model)"]
        Job["GenerationJob (SQLAlchemy Model)"]
        Dashboard["dashboard.html (Jinja2 Template)"]
        JS_Live["chat_run_live.js (Client-side Runtime)"]
    end

    User -->|POST /idea-copilot/{id}/reply| IC_Agent
    IC_Agent -->|Update| Session
    Session -->|Polled by| Dashboard
    IC_Agent -->|intent_detected| Job
    Job -->|final_job_id| Session
    Dashboard -->|Detects final_job_id| JS_Live
    JS_Live -->|Polls /jobs/{id}/progress| Job
```
**Sources:**
- `apps/novelclaw/local_web_portal/app/templates/dashboard.html:5-23` (Data attributes for state binding)
- `apps/novelclaw/local_web_portal/app/templates/dashboard.html:150-165` (Chat input and polling logic)
- `apps/novelclaw/local_web_portal/app/static/chat_run_live.js:1-50` (Runtime initialization)

---

## 2. Mission Focus and Current Brief

The **Mission Focus** (or Current Brief) is the "Source of Truth" for the generation engine. It is displayed in a dedicated side panel and can be edited manually by the user at any time during the Copilot phase.

### Key Components
- **Brief Block**: Displays `latest_turn.refined_idea` or the session's `original_idea` [apps/novelclaw/local_web_portal/app/templates/dashboard.html:61-66]().
- **Inline Editor**: Allows manual overrides of the AI-generated brief via `saveBrief()` [apps/novelclaw/local_web_portal/app/templates/dashboard.html:67-74]().
- **Readiness Hint**: A score-based suggestion from the `IdeaCopilotAgent` indicating if the brief is detailed enough for generation [apps/novelclaw/local_web_portal/app/templates/dashboard.html:93]().

**Sources:**
- `apps/novelclaw/local_web_portal/app/templates/dashboard.html:60-94` (Mission Focus sidebar implementation)

---

## 3. Live Run Interface and `chat_run_live.js`

Once a `GenerationJob` is active, the interface switches to `server_dashboard_live.html` (which extends `dashboard.html`). The logic is driven by `chat_run_live.js`, which implements a sophisticated polling architecture to visualize the `OpenClawManager` ReAct loop.

### Runtime Controls and Event Processing
The frontend parses the `progress.log` from the worker process using `parseTraceEntries` [apps/novelclaw/local_web_portal/app/static/chat_run_live.js:57-66](). It maps internal system events to UI components:

| Event Name | UI Representation | Code Reference |
| :--- | :--- | :--- |
| `claw_loop_start` | Loop Banner | [chat_run_live.js:126-129]() |
| `claw_action_start` | Tool Card (Running) | [chat_run_live.js:130-133]() |
| `claw_action_result` | Tool Card (Complete) | [chat_run_live.js:134-147]() |
| `claw_ask_user` | Interactive Question | [chat_run_live.js:159]() |

### Tool Metadata Mapping
The interface uses `TOOL_META` to associate `OpenClaw` capability slugs with icons and human-readable labels:
- `plot_strategy`: (PL) Planning
- `draft_chapter`: (DR) Drafting
- `enrich_character`: (CHR) Characterization
- `ask_user`: (ASK) Human-in-the-loop interaction

**Sources:**
- `apps/novelclaw/local_web_portal/app/static/chat_run_live.js:84-97` (Tool metadata definitions)
- `apps/novelclaw/local_web_portal/app/static/chat_run_live.js:121-170` (Event to UI mapping logic)

---

## 4. Client-Side Polling Architecture

The dashboard maintains state through a multi-tiered polling mechanism.

### The Polling Loop
The `pollProgress` function in `chat_run_live.js` (and similar logic in the Copilot phase) performs the following:
1.  **Fetch**: Requests `/jobs/{job_id}/progress` or `/idea-copilot/{id}/poll`.
2.  **Diff**: Compares the new event stream with the current UI state.
3.  **Render**: Appends new "Trace Items" (banners, tool cards, or messages) to the `chat-thread-container`.
4.  **Auto-Scroll**: Ensures the latest activity is visible unless the user has manually scrolled up.

```mermaid
sequenceDiagram
    participant Browser as Client (chat_run_live.js)
    participant Server as FastAPI (app/main.py)
    participant Worker as JobRunner (job_runner.py)

    Note over Browser, Worker: Live Run Polling Loop
    loop Every 1000ms
        Browser->>Server: GET /jobs/{job_id}/progress
        Server->>Worker: Read progress.log
        Worker-->>Server: Raw [event] lines
        Server-->>Browser: JSON { progress_text, status, ... }
        Browser->>Browser: parseTraceEntries()
        Browser->>Browser: buildDisplayItems()
        Browser->>Browser: Update DOM
    end
```

### Human-in-the-Loop (HITL) Handling
When the `OpenClawManager` invokes the `ask_user` tool, the backend writes to `claw_ask.json`. The frontend:
1.  Detects the `claw_ask_user` event.
2.  Renders a specialized input card.
3.  Sends the response via `POST /jobs/{job_id}/reply`, which the worker picks up from `claw_reply.json`.

**Sources:**
- `apps/novelclaw/local_web_portal/app/static/chat_run_live.js:159-170` (Handling user interaction events)
- `apps/novelclaw/local_web_portal/app/templates/dashboard.html:150-165` (Chat input container)

---

# Page: Idea Copilot

# Idea Copilot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js
- apps/novelclaw/local_web_portal/app/templates/idea_copilot.html

</details>



The **Idea Copilot** is a specialized subsystem designed to bridge the gap between a user's initial, often vague story premise and a structured, actionable writing brief. It facilitates an iterative, multi-turn dialogue where the AI acts as a creative consultant—analyzing the idea, identifying gaps (e.g., character motivation, world-building logic), and proposing a refined version of the story.

This process ensures that the **Workflow Engine** receives a high-quality "Strategic Planning" packet, significantly improving the coherence and depth of the generated manuscript.

## Conceptual Overview

The Idea Copilot operates as a stateful conversation machine. Unlike a standard chatbot, it is goal-oriented: its objective is to reach a "ready" state where the user is satisfied with the refined brief.

### Key Components
*   **IdeaCopilotAgent**: The brain of the subsystem. It generates structured responses containing an analysis, a set of targeted questions, and a "Current Refined Idea".
*   **IdeaCopilotSession**: A database entity that persists the state of the conversation, including the original premise, the evolving refined idea, and the message history.
*   **Transition Logic**: Mechanisms to detect user intent (e.g., "I'm ready to start") and automatically hand off the refined brief to a `GenerationJob`.

### Natural Language to Code Entity Mapping

The following diagram illustrates how user interactions in the UI map to specific backend classes and routes.

**Diagram: Interaction Flow and Code Entities**
```mermaid
sequenceDiagram
    participant U as User (Browser)
    participant R as FastAPI Routes (main.py)
    participant A as IdeaCopilotAgent
    participant DB as SQLAlchemy (IdeaCopilotSession)
    participant W as Worker (job_runner.py)

    U->>R: POST /idea-copilot/start [apps/novelclaw/local_web_portal/app/main.py:534-585]()
    R->>DB: Create Session
    R->>A: first_turn(premise) [apps/novelclaw/agents/idea_copilot.py:65-72]()
    A-->>R: Analysis + Questions + Refined Idea
    R->>DB: Save Turn
    R-->>U: Redirect to /idea-copilot/{id}

    U->>R: POST /idea-copilot/{id}/reply [apps/novelclaw/local_web_portal/app/main.py:633-668]()
    R->>A: next_turn(user_reply) [apps/novelclaw/agents/idea_copilot.py:74-81]()
    A-->>R: New Turn Data
    R->>DB: Update Session

    U->>R: POST /idea-copilot/{id}/confirm [apps/novelclaw/local_web_portal/app/main.py:683-714]()
    R->>W: Create GenerationJob [apps/novelclaw/local_web_portal/app/main.py:702-710]()
    W-->>U: Redirect to Workspace
```
**Sources:** [apps/novelclaw/local_web_portal/app/main.py:534-714](), [apps/novelclaw/agents/idea_copilot.py:65-81]()

---

## 5.1 Idea Copilot Backend and State Machine

The backend logic is centered around the `IdeaCopilotAgent` and the management of `IdeaCopilotSession` states. The system uses a specific JSON-based state serialization to maintain context between HTTP requests.

*   **Intent Detection**: The system uses both heuristic checks (e.g., `_heuristic_generation_intent`) and LLM-based analysis (`_model_generation_intent`) to determine if a user's reply signifies they are ready to begin the full writing process.
*   **State Management**: The `IdeaCopilotSession` model stores the `state_json`, which is managed via `dump_state` and `load_state` methods to ensure the LLM history and internal variables are preserved.
*   **Job Transition**: Once confirmed, the `refined_idea` is extracted and used as the `mission_focus` for a new `GenerationJob`.

For technical details on the state machine and routes, see **[Idea Copilot Backend and State Machine](#5.1)**.

**Sources:** [apps/novelclaw/local_web_portal/app/main.py:534-714](), [apps/novelclaw/agents/idea_copilot.py:20-100]()

---

## 5.2 Idea Copilot Frontend

The frontend provides a dual-panel interface designed for creative collaboration. It uses a polling architecture to provide real-time feedback without full page reloads.

*   **Dual-Panel Layout**: The `idea_copilot.html` template splits the view into a **Timeline Panel** (showing the current refined draft and status) and a **Chat Panel** (the conversation stream).
*   **Real-time Interaction**: `idea_copilot_live.js` implements a 900ms polling engine that checks the session status and fetches new messages.
*   **Typewriter Animation**: To improve UX, assistant responses are rendered using a typewriter effect, progressively showing the analysis, questions, and the updated brief.
*   **State Binding**: UI elements use `data-attribute` binding (e.g., `data-refined-idea`, `data-round-count`) to update automatically when the backend state changes.

For details on the template structure and JavaScript polling logic, see **[Idea Copilot Frontend](#5.2)**.

**Sources:** [apps/novelclaw/local_web_portal/app/templates/idea_copilot.html:13-114](), [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:1-127]()

---

## Data Structure: The Copilot Turn

The communication between the frontend and backend relies on a structured "Turn" object. This ensures the UI can separate the AI's critique from the actual story content.

| Field | Description | Code Reference |
| :--- | :--- | :--- |
| `analysis` | The AI's thoughts on the current state of the idea. | `[apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:17-17]()` |
| `questions` | A list of specific questions for the user to answer. | `[apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:19-19]()` |
| `refined_idea` | The updated version of the story brief. | `[apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:18-18]()` |
| `ready_hint` | A suggestion or prompt indicating readiness to start. | `[apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:123-123]()` |

**Diagram: Data Flow and State Persistence**
```mermaid
graph LR
    subgraph "Frontend (Browser)"
        UI["idea_copilot.html"]
        JS["idea_copilot_live.js"]
    end

    subgraph "Backend (FastAPI)"
        R["/idea-copilot/reply"]
        Agent["IdeaCopilotAgent"]
    end

    subgraph "Database (SQLite)"
        S["IdeaCopilotSession Table"]
    end

    UI -- "User Input" --> JS
    JS -- "POST Request" --> R
    R -- "load_state()" --> Agent
    Agent -- "Process" --> Agent
    Agent -- "dump_state()" --> R
    R -- "Update state_json" --> S
    S -- "Poll Response" --> JS
    JS -- "DOM Update" --> UI
```
**Sources:** [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:115-125](), [apps/novelclaw/local_web_portal/app/templates/idea_copilot.html:60-76]()

---

# Page: Idea Copilot Backend and State Machine

# Idea Copilot Backend and State Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/multiagent/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/templates/idea_copilot.html
- scripts/bootstrap-shared-venv.ps1

</details>



The Idea Copilot serves as the iterative dialogue interface between the user and the system before a full generation job begins. It utilizes a state-managed session to refine a raw story premise into a structured writing brief. This process is governed by the `IdeaCopilotAgent`, which manages multi-turn conversations, assesses "readiness" for generation, and handles the transition from natural language chat to a structured `GenerationJob`.

### IdeaCopilotSession and State Serialization

The lifecycle of an idea refinement process is persisted in the `IdeaCopilotSession` SQLAlchemy model [apps/novelclaw/local_web_portal/app/models.py:72-87](). This model stores the original premise, the current refined version, and a serialized `state_json` blob.

State management functions in `agents/idea_copilot_agent.py` handle the conversion between the database's JSON storage and the runtime conversation objects:
*   **`dump_state`**: Serializes the list of conversation turns (analysis, questions, refined ideas) into a JSON string for database storage [apps/novelclaw/local_web_portal/app/main.py:33-33]().
*   **`load_state`**: Reconstitutes the conversation history and metadata from the database [apps/novelclaw/local_web_portal/app/main.py:35-35]().

**Sources:** [apps/novelclaw/local_web_portal/app/models.py:72-87](), [apps/novelclaw/local_web_portal/app/main.py:28-38]()

### The IdeaCopilotAgent

The `IdeaCopilotAgent` is responsible for analyzing user input and generating a structured response. Unlike standard chat agents, its output is strictly partitioned into three components:
1.  **Analysis**: A critique of the current story idea (e.g., identifying missing conflict or vague character motivations).
2.  **Next Questions**: A set of targeted questions to prompt the user for missing details.
3.  **Refined Idea**: An updated version of the story brief incorporating all previous feedback.

The agent also calculates a **Readiness Score** (0-100). When the score is sufficiently high, or the user expresses intent to start, the system suggests transitioning to the full generation workflow.

**Sources:** [apps/novelclaw/local_web_portal/app/main.py:28-38](), [apps/novelclaw/local_web_portal/app/templates/idea_copilot.html:13-20]()

### Intent Detection and Automatic Transition

The backend employs two methods to determine if a user is ready to move from "Refinement" to "Generation":

| Method | Implementation | Description |
| :--- | :--- | :--- |
| **Heuristic Intent** | `_heuristic_generation_intent` | Scans user text for keywords like "start", "begin", "go", "confirm", or "创作" (create) [apps/novelclaw/local_web_portal/app/main.py:53-53](). |
| **Model Intent** | `_model_generation_intent` | Uses the LLM to classify if the user's latest reply implies they are satisfied with the draft and want to start the book [apps/novelclaw/local_web_portal/app/main.py:53-53](). |

When intent is detected or the user manually clicks "Confirm", the `build_generation_idea` function [apps/novelclaw/local_web_portal/app/main.py:32-32]() packages the `refined_idea` into a format suitable for the `GenerationJob`.

**Sources:** [apps/novelclaw/local_web_portal/app/main.py:32-38](), [apps/novelclaw/local_web_portal/app/templates/idea_copilot.html:89-91]()

### Data Flow: From Chat to Generation Job

The following diagram illustrates how user interactions via the `/idea-copilot/*` routes trigger state updates and eventual job creation.

**Idea Copilot State Transition Diagram**
```mermaid
graph TD
    User["User (Browser)"] -- "POST /idea-copilot/start" --> RouteStart["/idea-copilot/start"]
    RouteStart --> DB_Session["IdeaCopilotSession (status='active')"]
    
    User -- "POST /idea-copilot/{id}/reply" --> RouteReply["/idea-copilot/{id}/reply"]
    RouteReply --> Load["load_state()"]
    Load --> Agent["IdeaCopilotAgent.run()"]
    Agent --> Intent{"Intent Detected?"}
    
    Intent -- "No" --> Save["dump_state()"]
    Save --> DB_Session
    DB_Session --> User
    
    Intent -- "Yes / Manual Confirm" --> RouteConfirm["/idea-copilot/{id}/confirm"]
    RouteConfirm --> BuildBrief["build_generation_idea()"]
    BuildBrief --> CreateJob["Create GenerationJob"]
    CreateJob --> Worker["run_generation_job() (Thread)"]
    Worker --> JobStatus["GenerationJob (status='running')"]
    JobStatus --> Redirect["Redirect to /console/chat?session_id={id}"]
```
**Sources:** [apps/novelclaw/local_web_portal/app/main.py:28-41](), [apps/novelclaw/local_web_portal/app/templates/idea_copilot.html:79-95]()

### Route Implementation Details

The backend exposes several critical endpoints for managing the Copilot state:

*   **`/idea-copilot/{id}/reply`**: Accepts a `reply` string from the user. It calls `append_user_reply` [apps/novelclaw/local_web_portal/app/main.py:31-31](), invokes the agent, and then calls `append_assistant_turn` [apps/novelclaw/local_web_portal/app/main.py:30-30]() to update the history.
*   **`/idea-copilot/{id}/confirm`**: Finalizes the session. It transitions the `IdeaCopilotSession` status to `completed` and creates a `GenerationJob` [apps/novelclaw/local_web_portal/app/main.py:41-41]().
*   **`/idea-copilot/{id}/cancel`**: Sets the session status to `cancelled`, preventing further turns [apps/novelclaw/local_web_portal/app/templates/idea_copilot.html:92-94]().
*   **`/idea-copilot/{id}/delete`**: Removes the session record and associated `state_json` from the database [apps/novelclaw/local_web_portal/app/templates/idea_copilot.html:17-20]().

**Sources:** [apps/novelclaw/local_web_portal/app/main.py:28-41](), [apps/novelclaw/local_web_portal/app/templates/idea_copilot.html:13-102]()

### Mapping Natural Language to Code Entities

The Copilot bridges the gap between raw user input and the structured parameters required by the `CompositiveExecutor`.

**Entity Mapping Diagram**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["User Input: 'Write a noir sci-fi'"]
        Chat["Conversation History (Turns)"]
    end

    subgraph "Code Entity Space"
        Agent["IdeaCopilotAgent"]
        SessionModel["IdeaCopilotSession (SQLAlchemy)"]
        JobModel["GenerationJob (SQLAlchemy)"]
        StateBlob["state_json (Serialized List[Turn])"]
    end

    Input --> Agent
    Agent --> StateBlob
    StateBlob -- "load_state / dump_state" --- SessionModel
    SessionModel -- "build_generation_idea()" --> JobModel
    JobModel -- "run_generation_job()" --> Executor["CompositiveExecutor"]
```
**Sources:** [apps/novelclaw/local_web_portal/app/main.py:28-41](), [apps/novelclaw/local_web_portal/app/models.py:72-87]()

---

# Page: Idea Copilot Frontend

# Idea Copilot Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js
- apps/novelclaw/local_web_portal/app/templates/idea_copilot.html

</details>



The Idea Copilot Frontend provides a specialized, iterative interface for refining story premises before they are committed to the generation engine. It transforms the standard chat experience into a dual-panel workspace where users collaborate with an AI agent to build a structured writing brief.

## Layout and State Binding

The interface is defined in `idea_copilot.html` and managed by `idea_copilot_live.js`. It utilizes a dual-panel layout designed for high-density information display and creative brainstorming.

### Dual-Panel Structure
*   **Timeline Panel (Left):** Displays the persistent state of the idea, including the "Original Idea", the "Current Refined Draft", and the "Current Claw Focus" (analysis and questions) [apps/novelclaw/local_web_portal/app/templates/idea_copilot.html:47-76]().
*   **Chat Panel (Right):** Contains the "Conversation Flow", showing the history of exchanges between the user and the Copilot [apps/novelclaw/local_web_portal/app/templates/idea_copilot.html:105-114]().

### Data-Attribute State Binding
The frontend uses HTML5 `data-*` attributes on the root element (`[data-idea-copilot-root]`) to bridge server-side Jinja2 variables into the JavaScript runtime [apps/novelclaw/local_web_portal/app/templates/idea_copilot.html:13-13](). Key attributes include:
*   `data-session-id`: The UUID of the current `IdeaCopilotSession`.
*   `data-reply-pending`: A boolean indicating if the backend is currently processing a response.
*   `data-layout`: Determines the rendering style (e.g., "detail" for the standalone page vs "dashboard" for embedded views) [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:132-132]().

**Sources:**
* [apps/novelclaw/local_web_portal/app/templates/idea_copilot.html:1-123]()
* [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:127-142]()

## Polling Engine and State Synchronization

The frontend maintains synchronization with the `IdeaCopilotAgent` backend through a 900ms polling engine implemented in `idea_copilot_live.js`.

### Polling Logic
The engine initiates a fetch request to `/idea-copilot/{sessionId}/state` [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:180-180](). 

| Component | Logic |
| :--- | :--- |
| **Interval** | Fixed at 900ms [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:207-207](). |
| **Tiered Recovery** | On fetch failure, the engine logs the error and continues polling unless the session is explicitly terminated [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:202-205](). |
| **State Detection** | If `payload.reply_pending` transitions from `true` to `false`, the UI triggers the typewriter animation for the new message [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:192-195](). |
| **Redirect** | If `payload.final_job_id` is detected, the engine redirects the user to the main workspace [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:183-186](). |

### Sequence: State Polling and Redirect
This diagram illustrates the relationship between the polling engine in `idea_copilot_live.js` and the state API.

```mermaid
sequenceDiagram
    participant UI as "idea_copilot_live.js (Browser)"
    participant API as "app/main.py (/idea-copilot/{id}/state)"
    participant DB as "IdeaCopilotSession (SQLAlchemy)"

    loop Every 900ms
        UI->>API: GET State
        API->>DB: Query Session
        DB-->>API: Session Record
        API-->>UI: JSON (reply_pending, final_job_id, messages)
        
        alt reply_pending == true
            UI->>UI: Show "Thinking" dots
        else final_job_id != null
            UI->>UI: window.location.href = /console/chat?session_id=...
        end
    end
```
**Sources:**
* [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:178-208]()
* [apps/novelclaw/local_web_portal/app/templates/idea_copilot.html:13-13]()

## Message Rendering and Animation

The Copilot frontend distinguishes between standard chat and the structured data returned by the `IdeaCopilotAgent`.

### Optimistic User Rendering
When a user submits a reply via `[data-idea-reply-form]`, the frontend:
1.  Intercepts the submit event [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:143-146]().
2.  Optimistically renders the user's message in the feed immediately [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:154-154]().
3.  Appends a "Thinking" placeholder for the assistant [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:155-155]().
4.  Posts the data to the backend via `fetch` [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:157-157]().

### Typewriter Animation
Assistant responses are structured into three components: `analysis`, `questions`, and `refined_idea`. The `animateAssistant` function provides a typewriter effect for the `analysis` section to simulate real-time thought processing [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:78-105]().

*   **Tick Rate:** 18ms [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:90-90]().
*   **Speed:** Calculated dynamically based on text length to ensure long analyses don't take too long to render [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:89-89]().
*   **Sequence:** Once the `analysis` completes, the `questions` (as an `<li>` list) and the `refined_idea` (as a `soft-block`) are revealed instantly [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:93-100]().

### Data Mapping: Natural Language to Code Entities
The following table maps UI components to the specific code properties in the `IdeaCopilotSession` state.

| UI Element | Code Property (JS/JSON) | Template Element |
| :--- | :--- | :--- |
| **Analysis** | `latest_turn.analysis` | `[data-live-analysis]` |
| **Questions** | `latest_turn.questions` | `[data-live-questions]` |
| **Refined Idea** | `refined_idea` | `[data-refined-idea]` |
| **Round Count** | `round_count` | `[data-round-count]` |
| **Ready Hint** | `latest_turn.ready_hint` | `[data-ready-hint]` |

**Sources:**
* [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:16-105]()
* [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:115-125]()
* [apps/novelclaw/local_web_portal/app/templates/idea_copilot.html:59-76]()

## Workspace Redirect and Handoff

The transition from the Idea Copilot to the main Writing Workspace occurs when the user clicks the "Hand off to NovelClaw" button [apps/novelclaw/local_web_portal/app/templates/idea_copilot.html:89-91]().

1.  The user triggers the `/confirm` route on the backend.
2.  The backend creates a `GenerationJob` and assigns its ID to the `final_job_id` field of the `IdeaCopilotSession`.
3.  The next poll from `idea_copilot_live.js` detects the presence of `final_job_id` [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:183-183]().
4.  The frontend performs a hard redirect to the console dashboard [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:185-185]().

```mermaid
graph TD
    subgraph "Browser (idea_copilot_live.js)"
        POLL["pollState()"]
        RENDER["renderMessages()"]
        ANIM["animateAssistant()"]
        REDIRECT["window.location.href"]
    end

    subgraph "Backend (app/main.py)"
        REPLY["/idea-copilot/{id}/reply"]
        CONFIRM["/idea-copilot/{id}/confirm"]
        STATE_API["/idea-copilot/{id}/state"]
    end

    POLL -- "Request JSON" --> STATE_API
    STATE_API -- "final_job_id" --> POLL
    POLL -- "Trigger" --> REDIRECT
    
    REPLY -- "Sets reply_pending=true" --> STATE_API
    CONFIRM -- "Sets final_job_id" --> STATE_API
```

**Sources:**
* [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:180-188]()
* [apps/novelclaw/local_web_portal/app/templates/idea_copilot.html:89-95]()

---

# Page: Workflow Engine

# Workflow Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/multiagent/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/main.py
- apps/novelclaw/workflow/executor.py
- scripts/bootstrap-shared-venv.ps1

</details>



The **Workflow Engine** is the central orchestration layer of NovelClaw, responsible for transforming a high-level story brief into a multi-chapter manuscript. It resides in `apps/novelclaw/workflow/` and manages the lifecycle of a generation job, from initial strategic planning to iterative drafting and final quality refinement.

The engine operates in two primary modes:
1.  **Claw Mode (Autonomous):** Uses the `OpenClawManager` to drive a ReAct-based agentic loop, allowing the AI to autonomously select tools and manage its own sub-tasks.
2.  **Workflow Mode (Structured):** Uses a predefined pipeline managed by `CompositiveExecutor` for predictable, step-by-step generation.

### Core Orchestration

The `CompositiveExecutor` is the primary entry point for all long-form text generation tasks [apps/novelclaw/workflow/executor.py:30-31](). It initializes the necessary infrastructure, including the `LLMClient`, `MemorySystem`, and the suite of specialized agents (Plot, Character, World, Writer, etc.) [apps/novelclaw/workflow/executor.py:33-72]().

#### High-Level System Flow
The following diagram illustrates how the `CompositiveExecutor` bridges the high-level user intent with the low-level agentic execution.

**Workflow Orchestration Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserBrief["User Writing Brief"]
        StoryIdea["Refined Story Idea"]
    end

    subgraph "Workflow Engine (Code Entity Space)"
        Executor["CompositiveExecutor [executor.py]"]
        ClawMgr["OpenClawManager [claw_manager.py]"]
        PlanPacket["Planning Packet [organizer.py]"]
    end

    subgraph "Execution Layer"
        Loop["Chapter Generation Loop"]
        Registry["CAPABILITY_REGISTRY [capability_registry.py]"]
    end

    UserBrief -->|IdeaCopilotAgent| StoryIdea
    StoryIdea -->|generate_long_text| Executor
    Executor -->|if execution_mode == 'claw'| ClawMgr
    Executor -->|_ensure_strategic_outline_assets| PlanPacket
    ClawMgr -->|dispatch| Registry
    PlanPacket --> Loop
```
Sources: [apps/novelclaw/workflow/executor.py:30-72](), [apps/novelclaw/workflow/claw_manager.py:12-25](), [apps/novelclaw/workflow/organizer.py:10-20]()

---

### Primary Components

#### 6.1 CompositiveExecutor and Chapter Generation Loop
The `generate_long_text` method in `executor.py` governs the iterative loop that produces chapters one by one. It handles context assembly for the current chapter, calculates length bounds, and invokes the `WriterAgent`. It also manages "agentic subrounds" where the `EvaluatorAgent` and `ConsistencyChecker` provide feedback for the `WriterAgent` to revise the draft before moving forward.

For details, see [CompositiveExecutor and Chapter Generation Loop](#6.1).

#### 6.2 OpenClaw Manager and Capability Registry
When `execution_mode` is set to `claw`, the `OpenClawManager` takes control [apps/novelclaw/workflow/executor.py:74-75](). It implements a ReAct (Reasoning and Acting) loop where the model selects tools from the `CAPABILITY_REGISTRY`. This allows for autonomous behaviors such as "enriching world details" or "retrieving context" before drafting a chapter. It uses filesystem IPC (`claw_ask.json`) to handle Human-in-the-Loop (HITL) interactions.

For details, see [OpenClaw Manager and Capability Registry](#6.2).

#### 6.3 Strategic Planning and Outline Generation
Before drafting begins, the engine performs a planning phase. The `IdeaAnalyzer` infers genre and style [apps/novelclaw/workflow/executor.py:67](), while the `AdaptiveOrganizer` generates a global strategic outline and precomputes chapter-level outlines [apps/novelclaw/workflow/executor.py:68](). This ensures that the long-form generation maintains a coherent narrative arc.

For details, see [Strategic Planning and Outline Generation](#6.3).

#### 6.4 Quality Control and Reward System
NovelClaw employs a `RewardSystem` that uses a weighted formula (coherence, consistency, length, etc.) to score drafts [apps/novelclaw/workflow/executor.py:72](). The `EvaluatorAgent` and `JudgeAgent` provide qualitative assessments, while the `ConsistencyChecker` and `RealtimeEditor` perform surgical fixes to the text to ensure it adheres to the established story facts in the `MemorySystem`.

For details, see [Quality Control and Reward System](#6.4).

---

### Code Entity Association

The engine acts as the glue between the data models (Manuscript, Storyboard) and the generative agents.

**Data and Logic Mapping**
```mermaid
graph LR
    subgraph "Data Storage"
        DB_Job[("GenerationJob [models.py]")]
        DB_Mem[("MemorySystem [memory_system.py]")]
        Files[("runs/run_id/ [filesystem]")]
    end

    subgraph "Workflow Logic"
        Exec["CompositiveExecutor"]
        Editor["RealtimeEditor"]
        Tracker["TurningPointTracker"]
    end

    subgraph "Agents"
        Writer["WriterAgent"]
        Eval["EvaluatorAgent"]
    end

    Exec -->|updates| DB_Job
    Exec -->|reads/writes| DB_Mem
    Writer -->|generates| Files
    Editor -->|modifies| Files
    Tracker -->|logs to| DB_Mem
```
Sources: [apps/novelclaw/workflow/executor.py:48-63](), [apps/novelclaw/local_web_portal/app/models.py:41](), [apps/novelclaw/rag/memory_system.py:10-20]()

### Execution Modes Comparison

| Mode | Orchestrator | Behavior |
| :--- | :--- | :--- |
| **Claw** | `OpenClawManager` | Autonomous tool selection; highly flexible; supports HITL via `ask_user`. |
| **Workflow** | `CompositiveExecutor` | Linear, structured pipeline; predictable execution steps. |
| **Fast** | `CompositiveExecutor` | Reduced subrounds and skipping of intensive quality checks for speed. |
| **Unfixed** | `CompositiveExecutor` | Experimental mode with relaxed constraints on chapter length and structure. |

Sources: [apps/novelclaw/workflow/executor.py:74-107]()

---

# Page: CompositiveExecutor and Chapter Generation Loop

# CompositiveExecutor and Chapter Generation Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/novelclaw/workflow/executor.py

</details>



The `CompositiveExecutor` is the central orchestration engine of the NovelClaw workflow. It manages the lifecycle of a long-form text generation project, transitioning from initial strategic planning to an iterative chapter-by-chapter generation loop. It coordinates specialized agents, manages narrative memory, and enforces quality through a multi-stage evaluation and editing pipeline.

## Overview and Execution Modes

The `CompositiveExecutor` class, defined in `apps/novelclaw/workflow/executor.py`, serves as the entry point for the `generate_long_text` method. Depending on the configuration, it operates in different modes that determine the level of agent autonomy and the structure of the workflow.

| Mode | Code Identifier | Description |
| :--- | :--- | :--- |
| **Claw Mode** | `claw` | An autonomous, agentic mode managed by `OpenClawManager`. It uses a ReAct loop to select tools (capabilities) dynamically. |
| **Workflow Mode** | `workflow` | A structured, pipeline-based approach that follows a predefined sequence of planning and execution steps. |
| **Fast Mode** | `fast` | A streamlined version of the workflow mode with reduced agentic sub-rounds and simplified evaluation to increase speed. |
| **Unfixed Mode** | `unfixed` | A mode that allows for more fluid transitions between chapters without strict adherence to a pre-computed outline. |

Sources: [apps/novelclaw/workflow/executor.py:30-76](), [apps/novelclaw/workflow/executor.py:233-245]()

## System Architecture: Code Entity Space

The following diagram bridges the natural language concepts of "Execution" to the specific classes and files in the codebase.

**Executor Component Relationship**
```mermaid
graph TD
    subgraph "Orchestration Layer"
        CE["CompositiveExecutor (executor.py)"]
    end

    subgraph "Planning & Strategy"
        IA["IdeaAnalyzer (idea_analyzer.py)"]
        AZ["Analyzer (analyzer.py)"]
        AO["AdaptiveOrganizer (organizer.py)"]
    end

    subgraph "Agentic Execution"
        OCM["OpenClawManager (claw_manager.py)"]
        WA["WriterAgent (writer_agent.py)"]
        EA["EvaluatorAgent (evaluator_agent.py)"]
    end

    subgraph "Narrative Guardrails"
        MS["MemorySystem (memory_system.py)"]
        CC["ConsistencyChecker (consistency_checker.py)"]
        RE["RealtimeEditor (realtime_editor.py)"]
    end

    CE --> IA
    CE --> AZ
    CE --> AO
    CE --> OCM
    CE --> WA
    CE --> MS
    WA --> MS
    CE --> CC
    CC --> RE
    EA --> CE
```
Sources: [apps/novelclaw/workflow/executor.py:30-72](), [apps/novelclaw/workflow/executor.py:164-179]()

## The Chapter Generation Loop

The core of the `CompositiveExecutor` is the iterative loop that generates a manuscript chapter by chapter. This loop ensures that each segment of the story remains consistent with the global outline and the evolving "memory" of the narrative.

### 1. Context Assembly and Planning
Before writing begins, the executor assembles the "Chapter Brief". This includes:
*   **Strategic Outline Assets:** Global plot points and character arcs ensured via `_ensure_strategic_outline_assets` [apps/novelclaw/workflow/executor.py:346-372]().
*   **Precomputed Outlines:** Specific beats for the current chapter generated by `_precompute_chapter_outlines` [apps/novelclaw/workflow/executor.py:440-455]().
*   **Memory Retrieval:** Relevant facts from the `MemorySystem` (e.g., character locations, current world state) [apps/novelclaw/workflow/executor.py:47-49]().

### 2. Drafting and Agentic Sub-rounds
The `WriterAgent` generates the initial draft. In `workflow` mode, the executor may perform multiple "sub-rounds" where the `EvaluatorAgent` scores the draft and the `WriterAgent` performs revisions based on the feedback.

### 3. Consistency and Refinement
Once a draft is generated, it passes through a validation pipeline:
*   **ConsistencyChecker:** Scans the text for contradictions against the `MemorySystem` [apps/novelclaw/workflow/executor.py:55-58]().
*   **RealtimeEditor:** Performs surgical edits to fix identified consistency errors without rewriting the entire chapter [apps/novelclaw/workflow/executor.py:61-63]().
*   **TurningPointTracker:** Identifies major plot shifts to update the story's permanent record [apps/novelclaw/workflow/executor.py:51-53]().

### 4. Length Bound Calculation
The executor dynamically calculates the target length for each chapter using `_estimate_chapter_count` and `_normalize_target_length`. It attempts to distribute the total `target_length` across the estimated number of chapters to ensure a balanced pace [apps/novelclaw/workflow/executor.py:87-88](), [apps/novelclaw/workflow/executor.py:122-148]().

## Execution Flow: `generate_long_text`

The following diagram illustrates the data flow within the main entry point of the executor.

**Chapter Generation Sequence**
```mermaid
sequenceDiagram
    participant User as JobRunner
    participant CE as CompositiveExecutor
    participant AO as AdaptiveOrganizer
    participant WA as WriterAgent
    participant CC as ConsistencyChecker
    participant MS as MemorySystem

    User->>CE: generate_long_text(topic, target_length)
    CE->>CE: _ensure_strategic_outline_assets()
    CE->>AO: _precompute_chapter_outlines()
    
    loop For Each Chapter
        CE->>MS: Retrieve Context (CLAW_BANKS)
        CE->>WA: draft_chapter(brief, context)
        WA-->>CE: Raw Draft
        CE->>CC: check_consistency(draft)
        CC-->>CE: Issues & Corrections
        CE->>CE: _realtime_edit_flow()
        CE->>MS: update_memory(chapter_summary, turning_points)
        CE->>CE: _stitch_chapters()
    end
    
    CE-->>User: Final Manuscript
```
Sources: [apps/novelclaw/workflow/executor.py:233-310](), [apps/novelclaw/workflow/executor.py:440-470]()

## Quality Control and Scoring

The `RewardSystem` is used by the `EvaluatorAgent` to provide a quantitative score for each chapter draft. The scoring is based on five key dimensions:

| Dimension | Weight | Responsibility |
| :--- | :--- | :--- |
| **Coherence** | 30% | Logic and flow of the narrative. |
| **Overall Quality** | 35% | Prose quality and engagement. |
| **Consistency** | 20% | Adherence to established facts and character traits. |
| **Length** | 10% | Adherence to the calculated length bound. |
| **Structure** | 5% | Proper formatting and chapter boundaries. |

Sources: [apps/novelclaw/workflow/executor.py:72](), [apps/novelclaw/workflow/reward_system.py]() (referenced)

## Chapter Stitching and Finalization

After the loop completes, the executor performs final text refinement. The `_stitch_chapters` method (and associated logic in the generation loop) combines the individual chapter files into a cohesive manuscript. This process involves:
1.  Removing redundant headers or markers generated by the LLM.
2.  Ensuring smooth transitions between chapter boundaries.
3.  Applying final global style adjustments if a `style_guide` is present in the `MemorySystem`.

Sources: [apps/novelclaw/workflow/executor.py:38-39](), [apps/novelclaw/workflow/executor.py:180-195]()

---

# Page: OpenClaw Manager and Capability Registry

# OpenClaw Manager and Capability Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/multiagent/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/main.py
- apps/novelclaw/workflow/executor.py
- scripts/bootstrap-shared-venv.ps1

</details>



The **OpenClaw Manager** is the autonomous orchestration engine of NovelClaw. Unlike the linear chapter-by-chapter loop of the standard workflow, the OpenClaw Manager implements a **ReAct (Reasoning and Acting)** agent loop that allows the system to dynamically select tools (capabilities) based on the current state of the manuscript and the user's objectives.

## 1. Autonomous ReAct Loop

The core of the autonomous mode is the `OpenClawManager` class in `apps/novelclaw/workflow/claw_manager.py`. It manages a multi-step execution loop where an LLM acts as the "brain," deciding which capabilities to invoke to fulfill a high-level writing brief.

### Implementation Details
The loop operates through a series of "steps," with a safety limit defined by `CLAW_MAX_STEPS` in the environment configuration (defaulting to 6) [apps/novelclaw/workflow/executor.py:94-94]().

1.  **Context Assembly**: The manager gathers the current project state, including the story premise, character profiles, and existing manuscript [apps/novelclaw/workflow/claw_manager.py:221-240]().
2.  **Reasoning**: The LLM evaluates the state and outputs a "Thought" and a "Call" (a capability slug and its arguments).
3.  **Action**: The `OpenClawManager` executes the requested capability.
4.  **Observation**: The result of the capability (e.g., a drafted chapter or a retrieved world fact) is fed back into the conversation history for the next step.

### System Flow: Natural Language to Code Execution
The following diagram illustrates how a natural language request from the user is translated into specific code entities and capability executions.

**Figure 1: OpenClaw Command and Control Flow**
```mermaid
graph TD
    User["User Prompt (Natural Language)"] --> Copilot["IdeaCopilotAgent"]
    Copilot --> Brief["Writing Brief (JSON/Text)"]
    Brief --> Manager["OpenClawManager.run()"]
    
    subgraph "ReAct Loop (claw_manager.py)"
        Manager --> Think["LLM 'Thought' Process"]
        Think --> Call["Capability Call (Slug + Args)"]
        Call --> Registry["CAPABILITY_REGISTRY"]
        Registry --> Exec["Execute Capability Function"]
        Exec --> Obs["Observation (Result)"]
        Obs --> Think
    end

    Exec --> FS["Filesystem (Manuscript/Memory)"]
    Exec --> IPC["Human-in-the-Loop (claw_ask.json)"]
```
**Sources:** [apps/novelclaw/workflow/claw_manager.py:165-210](), [apps/novelclaw/workflow/executor.py:74-107]()

---

## 2. Capability Registry

The `CAPABILITY_REGISTRY` is a centralized map of "tools" available to the OpenClaw agent. Each capability is defined by a unique slug, a description for the LLM, and a corresponding implementation function.

### Key Capability Slugs
The system supports a wide range of specialized writing tasks:

| Slug | Responsibility | Code Entity |
| :--- | :--- | :--- |
| `plot_strategy` | Generates or refines the narrative arc. | `PlotAgent` |
| `enrich_character` | Expands character backgrounds and motives. | `CharacterAgent` |
| `enrich_world` | Builds setting rules and lore. | `WorldAgent` |
| `retrieve_context` | Queries the RAG system for specific facts. | `RetrievalAgent` |
| `draft_chapter` | Generates prose for a specific chapter. | `WriterAgent` |
| `rewrite_chapter` | Revises existing text based on feedback. | `WriterAgent` |
| `finalize` | Signals that the mission is complete. | `OpenClawManager` |
| `ask_user` | Requests clarification or feedback. | `OpenClawManager` |

**Sources:** [apps/novelclaw/capability_registry.py:1-53](), [apps/novelclaw/workflow/executor.py:163-178]()

---

## 3. Human-in-the-Loop IPC

NovelClaw uses a filesystem-based Inter-Process Communication (IPC) mechanism to facilitate real-time interaction between the autonomous agent (running in a background thread) and the web user.

### The `ask_user` Mechanism
When the agent invokes the `ask_user` capability, the `OpenClawManager` pauses execution and writes a request to the filesystem.

1.  **Request**: The manager creates `claw_ask.json` in the run's directory [apps/novelclaw/local_web_portal/app/job_runner.py:110-120]().
2.  **Polling**: The web frontend (via `chat_run_live.js`) detects the presence of this file and displays a prompt to the user.
3.  **Reply**: Once the user submits their answer, the backend writes `claw_reply.json`.
4.  **Resume**: The `OpenClawManager` detects the reply file, consumes it as an "Observation," deletes the IPC files, and continues the loop.

**Figure 2: Filesystem IPC Architecture**
```mermaid
sequenceDiagram
    participant Agent as OpenClawManager (Thread)
    participant FS as Filesystem (runs/{id}/)
    participant Web as FastAPI (local_web_portal)
    participant User as Web UI (Browser)

    Agent->>FS: Write claw_ask.json (question)
    loop Polling
        Web->>FS: Check for claw_ask.json
    end
    Web->>User: Display "Agent is asking..."
    User->>Web: Submit Answer
    Web->>FS: Write claw_reply.json (answer)
    FS->>Agent: Agent detects claw_reply.json
    Agent->>FS: Delete claw_ask.json & claw_reply.json
    Agent->>Agent: Process Observation & Resume
```
**Sources:** [apps/novelclaw/local_web_portal/app/job_runner.py:100-140](), [apps/novelclaw/workflow/claw_manager.py:250-280]()

---

## 4. Safety and Limits

To prevent infinite loops and excessive API consumption, the `OpenClawManager` enforces several constraints:

*   **Step Limit**: The loop terminates automatically if it reaches the `max_steps` threshold [apps/novelclaw/workflow/claw_manager.py:170-175]().
*   **Finalization Requirement**: The agent must explicitly call the `finalize` tool to mark a job as "completed." If it times out or hits the step limit without finalizing, the job may be marked as "failed" or "incomplete" depending on the context [apps/novelclaw/local_web_portal/app/main.py:122-135]().
*   **Capability Filtering**: The manager only allows the use of capabilities that are explicitly enabled in the `CapabilityPreference` for the current user/session [apps/novelclaw/local_web_portal/app/main.py:52-53]().

**Sources:** [apps/novelclaw/workflow/executor.py:74-107](), [apps/novelclaw/local_web_portal/app/models.py:41-41]()

---

# Page: Strategic Planning and Outline Generation

# Strategic Planning and Outline Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/novelclaw/workflow/executor.py

</details>



The **Strategic Planning and Outline Generation** phase is the architectural foundation of the NovelClaw workflow. Before any prose is drafted, the system transforms a raw user premise or "Idea Copilot" brief into a structured execution plan. This process involves analyzing the genre and style, assessing task complexity, generating a global narrative arc, and pre-computing chapter-level instructions to ensure long-form consistency.

## Planning Pipeline Overview

The planning pipeline is orchestrated by the `CompositiveExecutor` and relies on several specialized modules to transition from "Natural Language Idea" to "Structured Generation Plan."

### Core Components

| Component | Class / Module | Role |
| :--- | :--- | :--- |
| **Idea Analyzer** | `IdeaAnalyzer` | Infers genre, style tags, and core themes from the raw input. |
| **Complexity Analyzer** | `Analyzer` | Evaluates the difficulty of the task and estimates required resources/iterations. |
| **Adaptive Organizer** | `AdaptiveOrganizer` | Generates the global story outline and character/world blueprints. |
| **Strategic Planner** | `CompositiveExecutor` | Coordinates the sequence of planning events and assembles the "Planning Packet." |

## Implementation Logic and Data Flow

The planning process is triggered within the `generate_long_text` method of the `CompositiveExecutor`. It follows a strictly ordered sequence to ensure that later stages (like chapter drafting) have access to a rich context.

### Strategic Planning Sequence
1.  **Language Detection**: The system detects the input language to set the runtime locale for agents [apps/novelclaw/workflow/executor.py:109-118]().
2.  **Idea Analysis**: The `IdeaAnalyzer` extracts metadata (genre, style) [apps/novelclaw/workflow/executor.py:67-67]().
3.  **Task Assessment**: The `Analyzer` performs a complexity check to determine the "Planning Packet" structure [apps/novelclaw/workflow/executor.py:66-66]().
4.  **Strategic Outline Generation**: The system calls `_ensure_strategic_outline_assets` to create the Storyboard [apps/novelclaw/workflow/executor.py:180-210]().
5.  **Chapter Precomputation**: If long-form mode is active, `_precompute_chapter_outlines` generates a list of chapter briefs [apps/novelclaw/workflow/executor.py:212-240]().

### Diagram: Planning Data Flow (Code Entity Space)

The following diagram illustrates how the `CompositiveExecutor` interacts with the specialized planning classes.

```mermaid
graph TD
    subgraph "Planning Initialization"
        CE["CompositiveExecutor"] --> IA["IdeaAnalyzer"]
        CE --> AZ["Analyzer"]
    end

    subgraph "Outline Generation"
        CE --> ORG["AdaptiveOrganizer"]
        ORG --> MS["MemorySystem (Claw Banks)"]
    end

    subgraph "Output Artifacts"
        IA --> |"genre, style_tags"| PP["Planning Packet"]
        AZ --> |"complexity, task_analysis"| PP
        ORG --> |"global_outline"| MS
        CE --> |"chapter_briefs"| MS
    end

    MS -.-> |"Context Injection"| WA["WriterAgent"]
```
Sources: [apps/novelclaw/workflow/executor.py:30-73](), [apps/novelclaw/workflow/executor.py:180-240]()

## Key Functions and Modules

### IdeaAnalyzer and Genre Inference
The `IdeaAnalyzer` uses LLM prompts to categorize the user's request. This metadata is critical for the `WriterAgent` to adopt the correct tone.
*   **Location**: `apps/novelclaw/utils/idea_analyzer.py`
*   **Function**: Extracts `genre`, `style_tags`, and `core_conflict`.

### Analyzer for Task Complexity
The `Analyzer` assesses whether the request is a "short story" or a "long-form novel."
*   **Location**: `apps/novelclaw/workflow/analyzer.py`
*   **Logic**: It calculates `estimated_iterations` based on the `target_length` and the inherent complexity of the plot [apps/novelclaw/workflow/executor.py:87-88]().

### Global Outline Generation (`_ensure_strategic_outline_assets`)
This internal method in `CompositiveExecutor` ensures that the `MemorySystem` (specifically the Storyboard) is populated before writing begins.
*   **Implementation**: It calls the `AdaptiveOrganizer` to generate a high-level plot structure.
*   **Storage**: Results are saved into `CLAW_BANKS["story_premise"]` and `CLAW_BANKS["session_profile"]` [apps/novelclaw/workflow/executor.py:180-210]().

### Chapter Outline Precomputation (`_precompute_chapter_outlines`)
For long-form projects, the system does not plan chapter-by-chapter in real-time. Instead, it pre-computes a sequence of chapter briefs to maintain a coherent "North Star."
*   **Input**: The global outline and the target chapter count.
*   **Output**: A list of JSON objects containing `chapter_number`, `title`, and `plot_summary`.
*   **Refinement**: These are stored in `CLAW_BANKS["chapter_briefs"]` [apps/novelclaw/workflow/executor.py:212-240]().

## The Planning Packet and Organizer

The `AdaptiveOrganizer` is the primary engine for structural creativity. It doesn't just write a list; it builds a relational web of story elements.

### Organizer Data Mapping

| Code Entity | Target Memory Bank | Description |
| :--- | :--- | :--- |
| `Organizer.generate_world()` | `world_state` | Defines geography, magic systems, or societal rules. |
| `Organizer.generate_characters()` | `entity_state` | Creates character profiles, motives, and backstories. |
| `Organizer.generate_plot_arc()` | `story_premise` | Maps the Three-Act Structure or Hero's Journey. |

### Diagram: Strategic Asset Assembly

This diagram shows how the `AdaptiveOrganizer` populates the `MemorySystem` which later feeds the `WriterAgent`.

```mermaid
sequenceDiagram
    participant CE as CompositiveExecutor
    participant ORG as AdaptiveOrganizer
    participant MS as MemorySystem
    participant LLM as LLMClient

    CE->>ORG: organize_storyboard(topic, analysis)
    ORG->>LLM: Request: "Create World/Character Blueprint"
    LLM-->>ORG: Returns JSON Blueprint
    ORG->>MS: update_bank("entity_state", characters)
    ORG->>MS: update_bank("world_state", world_rules)
    CE->>ORG: precompute_chapters(global_arc)
    ORG->>MS: update_bank("chapter_briefs", list_of_chapters)
```
Sources: [apps/novelclaw/workflow/executor.py:68-68](), [apps/novelclaw/workflow/executor.py:180-240](), [apps/novelclaw/rag/memory_system.py:48-49]()

## Execution Modes and Planning

The planning depth varies based on the `execution_mode` configured in the environment [apps/novelclaw/workflow/executor.py:74-75]():

1.  **Claw Mode**: High autonomy. The `OpenClawManager` may decide to re-plan or call the `plot_strategy` tool dynamically [apps/novelclaw/workflow/claw_manager.py:16-16]().
2.  **Workflow Mode**: Strict linear execution. The pre-computed chapter outlines are followed sequentially without deviation.
3.  **Fast Mode**: Minimal planning. Skips deep character/world building to jump directly to drafting.

Sources: [apps/novelclaw/workflow/executor.py:30-108](), [apps/novelclaw/workflow/executor.py:180-240](), [apps/novelclaw/workflow/claw_manager.py:16-16]().

---

# Page: Quality Control and Reward System

# Quality Control and Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/novelclaw/workflow/executor.py

</details>



The Quality Control (QC) and Reward System in NovelClaw is a multi-layered pipeline designed to ensure narrative coherence, stylistic consistency, and structural integrity throughout long-form fiction generation. It combines quantitative scoring via the `RewardSystem` with qualitative agentic review via the `EvaluatorAgent`, `JudgeAgent`, and `ConsistencyChecker`.

## Reward System Scoring Formula

The `RewardSystem` class implements a weighted scoring mechanism used to evaluate generated drafts. This score determines whether a chapter is accepted or requires iterative refinement.

| Metric | Weight | Description |
| :--- | :--- | :--- |
| **Coherence** | 30% | Logical flow and narrative clarity. |
| **Overall Quality** | 35% | General prose quality and engagement. |
| **Consistency** | 20% | Adherence to established character profiles and world rules. |
| **Length** | 10% | Proximity to the target word count. |
| **Structure** | 5% | Proper formatting and scene transitions. |

The scoring logic is encapsulated in the `RewardSystem` which calculates a final scalar value based on these dimensions [apps/novelclaw/workflow/reward_system.py:1-50]().

### Sources:
- [apps/novelclaw/workflow/reward_system.py:1-50]()
- [apps/novelclaw/workflow/executor.py:26-26]()
- [apps/novelclaw/workflow/executor.py:72-72]()

## Evaluator and Judge Agents

The system employs two specialized agents to perform qualitative analysis of drafts generated by the `WriterAgent`.

### EvaluatorAgent
The `EvaluatorAgent` performs a detailed critique of a single draft. It looks for specific narrative flaws, such as pacing issues or "telling instead of showing."
- **Input**: Generated text, chapter brief, and style guide.
- **Output**: A structured evaluation containing scores for the metrics defined in the Reward System and specific suggestions for improvement.
- **Implementation**: Defined in `EvaluatorAgent` [apps/novelclaw/agents/evaluator_agent.py:1-60]().

### JudgeAgent
The `JudgeAgent` is used when multiple drafts are generated (e.g., during a "best-of-N" sampling phase). It compares two or more versions of the same chapter and selects the superior one based on the project's strategic goals.
- **Role**: Acts as a tie-breaker or selector in high-fidelity execution modes.
- **Implementation**: Defined in `JudgeAgent` [apps/novelclaw/agents/judge_agent.py:1-45]().

### Sources:
- [apps/novelclaw/agents/evaluator_agent.py:1-60]()
- [apps/novelclaw/agents/judge_agent.py:1-45]()
- [apps/novelclaw/workflow/executor.py:24-25]()
- [apps/novelclaw/workflow/executor.py:171-178]()

## Consistency and Surgical Editing

To prevent "hallucinations" and narrative drift in long novels, NovelClaw uses a feedback loop between the `ConsistencyChecker` and the `RealtimeEditor`.

### ConsistencyChecker
This component validates the generated draft against the project's **Claw Banks** (Memory System). It specifically checks for:
- **Character Consistency**: Are characters acting according to their profiles in `entity_state`?
- **World Consistency**: Are the physical rules of the setting maintained as defined in `world_state`?
- **Continuity**: Are previous plot events (from `continuity_facts`) respected?

### RealtimeEditor
If the `ConsistencyChecker` identifies minor factual errors (e.g., a character's eye color changing), the `RealtimeEditor` is invoked. Instead of regenerating the entire chapter, it performs **surgical fixes**—targeted text replacements to correct specific discrepancies while preserving the surrounding prose.

### Sources:
- [apps/novelclaw/rag/consistency_checker.py:1-80]()
- [apps/novelclaw/rag/realtime_editor.py:1-75]()
- [apps/novelclaw/workflow/executor.py:55-63]()

## Length Enforcement Strategies

The `CompositiveExecutor` manages chapter length through three primary strategies to ensure the manuscript meets the user's `target_length` [apps/novelclaw/workflow/executor.py:122-149]().

1.  **Continuation**: If a draft is significantly shorter than the `per_chapter_target`, the `WriterAgent` is prompted to continue the scene rather than concluding it.
2.  **Shrink**: If the draft is excessively long, the `RealtimeEditor` or `WriterAgent` is tasked with condensing descriptions or removing filler while maintaining plot beats.
3.  **Soft Truncate**: A logical stopping point is identified if the chapter exceeds limits, moving the remaining planned beats to the subsequent chapter's brief.

### Sources:
- [apps/novelclaw/workflow/executor.py:87-107]()
- [apps/novelclaw/workflow/executor.py:122-149]()

## Data Flow: Quality Assurance Pipeline

The diagram below illustrates the flow from a raw draft to an accepted chapter within the `CompositiveExecutor`.

**Title: Quality Assurance Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Draft["Raw Chapter Draft (Text)"]
        Critique["Critique & Feedback (Text)"]
        FixedText["Corrected Chapter (Text)"]
    end

    subgraph "Code Entity Space"
        WA["WriterAgent"]
        EA["EvaluatorAgent"]
        RS["RewardSystem"]
        CC["ConsistencyChecker"]
        RE["RealtimeEditor"]
        MS["MemorySystem (Claw Banks)"]
    end

    WA -->| "generates" | Draft
    Draft --> EA
    EA -->| "scores & feedback" | RS
    RS -->| "weighted score" | Decision{Score > Threshold?}
    
    Draft --> CC
    MS -->| "context" | CC
    CC -->| "violations" | RE
    RE -->| "surgical fix" | FixedText
    
    Decision -->| "No" | WA
    Decision -->| "Yes" | FixedText
    FixedText -->| "Finalize" | MS
```

### Sources:
- [apps/novelclaw/workflow/executor.py:164-178]()
- [apps/novelclaw/workflow/reward_system.py:10-40]()
- [apps/novelclaw/rag/memory_system.py:1-50]()

## Implementation Mapping

The following diagram maps the logical QC components to their specific class implementations and file locations.

**Title: Quality Control Component Mapping**
```mermaid
classDiagram
    class CompositiveExecutor {
        +reward_system: RewardSystem
        +evaluator_agent: EvaluatorAgent
        +consistency_checker: ConsistencyChecker
        +realtime_editor: RealtimeEditor
    }
    
    class RewardSystem {
        <<apps/novelclaw/workflow/reward_system.py>>
        +calculate_score(metrics: dict)
    }
    
    class EvaluatorAgent {
        <<apps/novelclaw/agents/evaluator_agent.py>>
        +evaluate(text: str, brief: str)
    }
    
    class ConsistencyChecker {
        <<apps/novelclaw/rag/consistency_checker.py>>
        +check(text: str, memory: MemorySystem)
    }
    
    class RealtimeEditor {
        <<apps/novelclaw/rag/realtime_editor.py>>
        +apply_fixes(text: str, issues: list)
    }

    CompositiveExecutor *-- RewardSystem
    CompositiveExecutor *-- EvaluatorAgent
    CompositiveExecutor *-- ConsistencyChecker
    CompositiveExecutor *-- RealtimeEditor
```

### Sources:
- [apps/novelclaw/workflow/executor.py:30-73]()
- [apps/novelclaw/workflow/reward_system.py:1-20]()
- [apps/novelclaw/agents/evaluator_agent.py:1-20]()
- [apps/novelclaw/rag/consistency_checker.py:1-20]()
- [apps/novelclaw/rag/realtime_editor.py:1-20]()

---

# Page: Agents

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/multiagent/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/main.py
- apps/novelclaw/workflow/executor.py
- scripts/bootstrap-shared-venv.ps1

</details>



The Agent layer in NovelClaw is a collection of specialized LLM-driven components designed to handle specific aspects of the creative writing process. These agents are not merely wrappers around prompts; they are stateful entities that leverage the RAG (Retrieval-Augmented Generation) pipeline, dynamic memory banks, and domain-specific logic to maintain narrative continuity.

The system distinguishes between **Creative Agents** (used during the generation loop in `CompositiveExecutor`) and the **IdeaCopilotAgent** (used during the initial refinement phase). All agents inherit from a common foundation to ensure consistent behavior across different LLM providers and languages.

## Agent Architecture Overview

NovelClaw uses a modular agent architecture where each class is responsible for a single domain (e.g., world-building, character consistency, or prose generation). These agents are instantiated within the `CompositiveExecutor` and are provided with access to the `MemorySystem` and `Retriever`.

### System Hierarchy Diagram

The following diagram illustrates how the `CompositiveExecutor` coordinates various agent entities and their relationship to the underlying code infrastructure.

**Agent Coordination and Entity Mapping**
```mermaid
graph TD
    subgraph "Execution Layer (Workflow)"
        CE["CompositiveExecutor [apps/novelclaw/workflow/executor.py]"]
        OCM["OpenClawManager [apps/novelclaw/workflow/claw_manager.py]"]
    end

    subgraph "Agent Layer (Specialized Entities)"
        BA["BaseAgent [apps/novelclaw/agents/base.py]"]
        WA["WriterAgent [apps/novelclaw/agents/writer_agent.py]"]
        PA["PlotAgent [apps/novelclaw/agents/plot_agent.py]"]
        CA["CharacterAgent [apps/novelclaw/agents/character_agent.py]"]
        ICA["IdeaCopilotAgent [apps/novelclaw/agents/idea_copilot_agent.py]"]
    end

    subgraph "Infrastructure Layer"
        MS["MemorySystem [apps/novelclaw/rag/memory_system.py]"]
        RT["Retriever [apps/novelclaw/rag/retriever.py]"]
        LLM["LLMClient [apps/novelclaw/utils/llm_client.py]"]
    end

    CE --> WA
    CE --> PA
    CE --> CA
    OCM --> BA
    
    WA -- inherits --> BA
    PA -- inherits --> BA
    CA -- inherits --> BA
    ICA -- inherits --> BA

    BA --> MS
    BA --> RT
    BA --> LLM
```
**Sources:** [apps/novelclaw/workflow/executor.py:163-178](), [apps/novelclaw/agents/idea_copilot_agent.py:45-50](), [apps/novelclaw/workflow/claw_manager.py:16-30]()

---

## Shared Foundation: BaseAgent

All agents in the system extend the `BaseAgent` abstract class. This foundation provides the necessary plumbing for multi-language support, RAG integration, and memory access. It standardizes how prompts are constructed by injecting relevant context from the `MemorySystem` before sending requests to the `LLMClient`.

Key responsibilities include:
*   **Context Assembly**: Automatically building message lists that include RAG results and historical context.
*   **Language Detection**: Handling transitions between English and Chinese based on runtime configuration.
*   **Memory Integration**: Interfacing with the 16 specialized memory banks (e.g., `world_state`, `entity_state`).

For details on the implementation of these shared utilities, see [BaseAgent and Shared Infrastructure](#7.1).

**Sources:** [apps/novelclaw/workflow/executor.py:150-156](), [apps/novelclaw/workflow/executor.py:165-170]()

---

## Creative Writing Agents

The generation workflow employs a suite of domain-specific agents. These agents are orchestrated by the `CompositiveExecutor` to transform high-level plot points into detailed prose while maintaining consistency.

| Agent Class | Primary Responsibility | Key Files |
| :--- | :--- | :--- |
| `WriterAgent` | Generates the actual prose for chapters based on outlines and style guides. | `writer_agent.py` |
| `PlotAgent` | Manages plot progression, conflict escalation, and turning points. | `plot_agent.py` |
| `CharacterAgent` | Maintains character profiles, motives, and relationship dynamics. | `character_agent.py` |
| `WorldAgent` | Enforces world-building rules, setting facts, and "canon" consistency. | `world_agent.py` |
| `EvaluatorAgent` | Provides quality scoring for generated drafts (coherence, style, etc.). | `evaluator_agent.py` |
| `JudgeAgent` | Compares multiple drafts to select the best version for the manuscript. | `judge_agent.py` |

For a deep dive into how these agents interact during the writing loop, see [Creative Writing Agents](#7.2).

**Sources:** [apps/novelclaw/workflow/executor.py:19-25](), [apps/novelclaw/workflow/executor.py:164-178]()

---

## The Idea Copilot Agent

Unlike the writing agents that operate in an autonomous loop, the `IdeaCopilotAgent` is designed for human-in-the-loop interaction. It serves as the primary interface for the "Idea Refinement" phase, where it analyzes user premises and asks clarifying questions to build a comprehensive "Writing Brief."

**Agent State and Data Flow**
```mermaid
graph LR
    User["User Input"] --> ICA["IdeaCopilotAgent [apps/novelclaw/agents/idea_copilot_agent.py]"]
    ICA --> ID["Intent Detection [_model_generation_intent]"]
    ICA --> RS["Readiness Scoring [readiness]"]
    ICA --> State["Session State [dump_state]"]
    State --> DB["SQLAlchemy: IdeaCopilotSession"]
    
    subgraph "Response Structure"
        ICA --> Analysis["analysis"]
        ICA --> Questions["next_questions"]
        ICA --> Refined["refined_idea"]
    end
```

The `IdeaCopilotAgent` is responsible for:
*   **Dialogue Management**: Tracking multi-turn conversations and maintaining a structured "Refined Idea."
*   **Readiness Assessment**: Determining if the current brief is detailed enough to start the generation job.
*   **Handoff**: Preparing the final JSON payload for the `CompositiveExecutor`.

For details on the copilot's internal state machine and refinement logic, see [IdeaCopilotAgent](#7.3).

**Sources:** [apps/novelclaw/agents/idea_copilot_agent.py:45-120](), [apps/novelclaw/local_web_portal/app/main.py:28-38]()

---

# Page: BaseAgent and Shared Infrastructure

# BaseAgent and Shared Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/novelclaw/workflow/executor.py

</details>



The `BaseAgent` class serves as the foundational abstract class for all specialized agents within the NovelClaw ecosystem. It provides a standardized interface for interacting with Large Language Models (LLMs) while integrating the shared infrastructure required for long-form fiction generation, including Retrieval-Augmented Generation (RAG), dynamic memory banks, and multi-language support.

## BaseAgent Implementation

Every specialized agent—such as the `WriterAgent`, `PlotAgent`, or `CharacterAgent`—inherits from `BaseAgent`. This inheritance ensures that all agents have consistent access to the project's knowledge base and memory systems.

### Constructor Parameters

The `BaseAgent` constructor initializes the core components required for agentic operations:

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `config` | `Config` | System configuration containing model parameters and execution flags. |
| `llm_client` | `LLMClient` | The unified interface for calling LLM providers (OpenAI, Anthropic, etc.). |
| `retriever` | `Retriever` | Handles vector-based retrieval from the static knowledge base. |
| `memory_system` | `MemorySystem` | Manages the 16 "Claw Banks" of dynamic story memory. |
| `static_kb` | `StaticKnowledgeBase` | Provides access to domain-specific fixed knowledge (e.g., genre rules). |

Sources: [apps/novelclaw/workflow/executor.py:165-170](), [apps/novelclaw/workflow/executor.py:33-48]()

### System Component Architecture

The following diagram illustrates how `BaseAgent` sits at the center of the shared infrastructure, bridging the gap between raw LLM capabilities and the specialized fiction-writing domain.

**Diagram: BaseAgent Shared Infrastructure Topology**
```mermaid
graph TD
    subgraph "Shared Infrastructure"
        LLMC["LLMClient (utils/llm_client.py)"]
        MEM["MemorySystem (rag/memory_system.py)"]
        RET["Retriever (rag/retriever.py)"]
        SKB["StaticKnowledgeBase (rag/static_kb.py)"]
    end

    subgraph "BaseAgent Core (agents/base_agent.py)"
        BA["BaseAgent Class"]
        BM["_build_messages()"]
        LD["Language Detection (_is_en)"]
        CH["Conversation History"]
    end

    subgraph "Specialized Agents"
        WA["WriterAgent"]
        PA["PlotAgent"]
        CA["CharacterAgent"]
    end

    BA --> LLMC
    BA --> MEM
    BA --> RET
    BA --> SKB
    
    WA -- inherits --> BA
    PA -- inherits --> BA
    CA -- inherits --> BA

    BM -- fetches --> MEM
    BM -- fetches --> RET
```
Sources: [apps/novelclaw/workflow/executor.py:165-179](), [apps/novelclaw/workflow/executor.py:30-72]()

## Message Construction and RAG Integration

The primary responsibility of the `BaseAgent` (via the `_build_messages` pattern) is to assemble the prompt context by merging various data streams.

### _build_messages Workflow

1.  **System Prompt Assembly**: The agent's core instructions are retrieved.
2.  **RAG Injection**: If `enable_rag` is true, the `Retriever` fetches relevant snippets from the vector store based on the current task.
3.  **Memory Integration**: The `MemorySystem` provides context from the 16 CLAW_BANKS (e.g., `session_profile`, `story_premise`, `entity_state`).
4.  **History Management**: Recent conversation turns are appended to maintain short-term coherence.

Sources: [apps/novelclaw/workflow/executor.py:42-48](), [apps/novelclaw/workflow/executor.py:180-190]()

## Language and Localization

NovelClaw supports both English and Chinese workflows. The `BaseAgent` infrastructure handles runtime language detection and prompt switching.

*   **Language Detection**: The `_is_en()` method checks the `lang` attribute to determine if the agent should operate in English mode.
*   **Prompt Switching**: The `_prompt(zh, en)` and `_tag(zh, en)` utility functions allow agents to select the appropriate localized string at runtime.
*   **Dynamic Refresh**: When the system language changes, the `CompositiveExecutor` triggers `_refresh_agents_for_language()`, which reinstantiates agents with the updated language configuration.

Sources: [apps/novelclaw/workflow/executor.py:119-121](), [apps/novelclaw/workflow/executor.py:150-156](), [apps/novelclaw/workflow/executor.py:163-179]()

## Runtime Override Flags

Agents respect several runtime flags defined in the `Config` object that alter their behavior:

*   **Execution Mode**: Determined by `_claw_mode()`. If set to "claw", agents operate within the `OpenClawManager` ReAct loop.
*   **Capability Checks**: The `_capability_enabled(slug)` function determines if an agent can use specific tools (e.g., `evaluator`, `judge`).
*   **Length Normalization**: The `_normalize_target_length` utility ensures that agents receive consistent integer targets for prose generation, preventing errors from malformed LLM outputs.

Sources: [apps/novelclaw/workflow/executor.py:74-75](), [apps/novelclaw/workflow/executor.py:122-148](), [apps/novelclaw/workflow/executor.py:160-161]()

## Data Flow: Agent Initialization in CompositiveExecutor

The `CompositiveExecutor` acts as the orchestrator that instantiates and manages the lifecycle of all agents.

**Diagram: Agent Lifecycle and Data Flow**
```mermaid
sequenceDiagram
    participant CE as CompositiveExecutor
    participant BA as BaseAgent (Infrastructure)
    participant WA as WriterAgent
    participant MS as MemorySystem

    CE->>CE: _refresh_agents_for_language()
    create participant WA
    CE->>WA: __init__(config, llm_client, retriever, memory_system)
    WA->>BA: super().__init__()
    
    Note over CE, WA: Generation Loop Starts
    
    CE->>WA: generate_chapter(chapter_brief)
    WA->>MS: get_context(["story_premise", "character_profiles"])
    MS-->>WA: Context Data
    WA->>BA: _build_messages(context)
    BA-->>WA: Formatted Prompt
    WA->>CE: Chapter Draft
```
Sources: [apps/novelclaw/workflow/executor.py:33-72](), [apps/novelclaw/workflow/executor.py:163-179]()

---

# Page: Creative Writing Agents

# Creative Writing Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/novelclaw/workflow/executor.py

</details>



This page details the specialized multi-agent architecture within NovelClaw responsible for narrative construction, world-building, and prose generation. These agents are designed to operate both within a structured workflow and autonomously under the `OpenClawManager` ReAct loop.

## Overview of Agent Architecture

All creative agents inherit from a common `BaseAgent` foundation, providing them with unified access to the `LLMClient`, `MemorySystem` (Claw Banks), and `Retriever`. This architecture ensures that while each agent has a specific domain focus (e.g., plot vs. character), they all share a consistent view of the story's "canon" stored in the RAG and memory layers.

### Agent Lifecycle and Initialization
Agents are instantiated within the `CompositiveExecutor` and are refreshed whenever the system language changes to ensure prompt templates match the target output language.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Executor["CompositiveExecutor"]
        Base["BaseAgent"]
        Plot["PlotAgent"]
        Char["CharacterAgent"]
        World["WorldAgent"]
        Write["WriterAgent"]
        Eval["EvaluatorAgent"]
    end

    Executor -- "instantiates" --> Plot
    Executor -- "instantiates" --> Char
    Executor -- "instantiates" --> World
    Executor -- "instantiates" --> Write
    
    Plot -- "inherits" --> Base
    Char -- "inherits" --> Base
    World -- "inherits" --> Base
    Write -- "inherits" --> Base

    Base -- "uses" --> LLM["LLMClient"]
    Base -- "queries" --> MS["MemorySystem (Claw Banks)"]
    Base -- "retrieves" --> R["Retriever (Vector Store)"]
```
**Sources:** [apps/novelclaw/workflow/executor.py:163-179](), [apps/novelclaw/workflow/executor.py:30-72]()

---

## Domain-Specific Agents

### 1. PlotAgent
The `PlotAgent` is responsible for high-level narrative structure, conflict escalation, and turning point management. It interacts heavily with the `TurningPointTracker` to ensure that significant story shifts are recorded and projected into future chapters.

*   **Key Functions:** Generating plot lines, defining conflict beats, and ensuring narrative momentum.
*   **Data Flow:** Pulls `story_premise` and `chapter_briefs` from the `MemorySystem` to maintain continuity.

**Sources:** [apps/novelclaw/workflow/executor.py:165-165](), [apps/novelclaw/workflow/executor.py:51-53]()

### 2. CharacterAgent
The `CharacterAgent` manages the "Dramatis Personae" of the novel. It handles character profiles, motives, and the evolution of relationships.

*   **Key Functions:** Creating character sheets, defining speech patterns, and updating `relationship_state` in the memory banks.
*   **Integration:** Injected into the `WriterAgent`'s context to ensure characters remain "in character" during prose generation.

**Sources:** [apps/novelclaw/workflow/executor.py:166-166](), [apps/novelclaw/workflow/executor.py:70-70]()

### 3. WorldAgent
The `WorldAgent` acts as the custodian of the story's setting and rules (the "Bible").

*   **Key Functions:** Defining world rules, geography, and setting facts.
*   **Canon Management:** Updates the `world_state` and `continuity_facts` memory banks to prevent contradictions (e.g., a character using magic in a "no-magic" zone).

**Sources:** [apps/novelclaw/workflow/executor.py:167-167]()

### 4. WriterAgent
The `WriterAgent` is the primary engine for prose generation. Unlike other agents that focus on metadata, this agent focuses on style, tone, and descriptive richness.

*   **Key Functions:** Drafting chapter content, expanding scene cards into full prose, and adhering to the `style_guide`.
*   **Context Assembly:** Receives a "Planning Packet" from the `AdaptiveOrganizer` which includes the specific chapter brief and relevant character/world snippets.

**Sources:** [apps/novelclaw/workflow/executor.py:169-169](), [apps/novelclaw/workflow/executor.py:103-103]()

---

## Quality and Retrieval Agents

### EvaluatorAgent and JudgeAgent
These agents form the "Quality Control" layer of the pipeline.

| Agent | Responsibility | Implementation Detail |
| :--- | :--- | :--- |
| `EvaluatorAgent` | Quality Scoring | Scores drafts based on the `RewardSystem` formula (coherence, consistency, etc.). |
| `JudgeAgent` | Draft Comparison | Used in "agentic subrounds" to compare two versions of a paragraph/chapter and select the superior one. |

**Sources:** [apps/novelclaw/workflow/executor.py:171-178](), [apps/novelclaw/workflow/executor.py:24-26]()

### RetrievalAgent
The `RetrievalAgent` serves as a bridge to the knowledge base. It is used primarily in `Claw Mode` when the system needs to perform complex queries across the project's entire history or external static knowledge.

**Sources:** [apps/novelclaw/workflow/executor.py:168-168]()

---

## Agent Interaction in the Execution Loop

The following diagram illustrates how these agents interact during a standard chapter generation cycle within the `CompositiveExecutor`.

```mermaid
sequenceDiagram
    participant Exec as CompositiveExecutor
    participant Org as AdaptiveOrganizer
    participant Plot as PlotAgent
    participant Write as WriterAgent
    participant Eval as EvaluatorAgent
    participant Mem as MemorySystem

    Exec->>Org: Request Chapter Plan
    Org->>Mem: Fetch context
    Org-->>Exec: Planning Packet
    Exec->>Plot: Refine Turning Points
    Plot-->>Exec: Scene Beats
    Exec->>Write: Generate Prose
    Write->>Mem: Query Character/World Banks
    Write-->>Exec: Draft Text
    Exec->>Eval: Score Draft
    Eval-->>Exec: Reward Score
    alt Score < Threshold
        Exec->>Write: Rewrite with Feedback
    end
    Exec->>Mem: Update Continuity Banks
```

**Sources:** [apps/novelclaw/workflow/executor.py:30-107](), [apps/novelclaw/workflow/executor.py:163-179]()

---

# Page: IdeaCopilotAgent

# IdeaCopilotAgent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/multiagent/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/templates/idea_copilot.html
- scripts/bootstrap-shared-venv.ps1

</details>



The `IdeaCopilotAgent` is a specialized agent designed for multi-turn dialogue management during the initial phase of a writing project. Its primary purpose is to transform a user's raw premise into a structured, high-quality writing brief through iterative analysis, questioning, and refinement. This agent serves as the bridge between a user's vague idea and the rigorous requirements of the `CompositiveExecutor`.

## Overview and Purpose

The `IdeaCopilotAgent` operates within an `IdeaCopilotSession` [apps/novelclaw/local_web_portal/app/models.py:34-45](). Unlike creative agents that produce prose, this agent focuses on:
- **Structural Analysis**: Identifying missing narrative elements (genre, tone, conflict, pacing).
- **Iterative Refinement**: Maintaining a "Refined Idea" draft that evolves as the user provides more details.
- **Readiness Scoring**: Assessing whether the current brief is sufficient to begin automated generation.
- **Intent Detection**: Recognizing when a user is ready to transition from chatting to writing.

Sources: [apps/novelclaw/agents/idea_copilot_agent.py:10-50](), [apps/novelclaw/local_web_portal/app/main.py:151-163]()

## Data Flow: Idea to Execution

The transition from the Idea Copilot phase to the Generation phase is a critical handoff in the NovelClaw workflow.

### Code Entity Space Mapping
The following diagram illustrates how natural language interactions are processed by code entities to prepare for the `CompositiveExecutor`.

**Idea Copilot Handoff Pipeline**
```mermaid
graph TD
    User["User Input"] -- "POST /reply" --> RouteReply["main.py: _reply_idea_copilot"]
    RouteReply --> ICA["IdeaCopilotAgent: chat()"]
    ICA -- "Generates" --> Turn["Turn Object (analysis, questions, refined_idea)"]
    Turn -- "append_assistant_turn" --> DB["SQLAlchemy: IdeaCopilotSession"]
    
    User -- "POST /confirm" --> RouteConfirm["main.py: _confirm_idea_copilot"]
    RouteConfirm --> BuildBrief["idea_copilot_agent.py: build_generation_idea"]
    BuildBrief -- "Structured Dict" --> JobRunner["job_runner.py: run_generation_job"]
    JobRunner -- "Spawns" --> Executor["executor.py: CompositiveExecutor"]

    subgraph "Natural Language Space"
    User
    end

    subgraph "Code Entity Space"
    RouteReply
    ICA
    DB
    BuildBrief
    JobRunner
    Executor
    end
```
Sources: [apps/novelclaw/local_web_portal/app/main.py:1120-1180](), [apps/novelclaw/agents/idea_copilot_agent.py:110-150](), [apps/novelclaw/local_web_portal/app/job_runner.py:15-30]()

## Response Structure

The `IdeaCopilotAgent` does not return simple strings. It produces a structured response containing three distinct components, which are rendered in the UI typewriter-style to guide the user.

| Component | Code Reference | Description |
| :--- | :--- | :--- |
| **Analysis** | `msg.analysis` | The agent's critique of the current story state and what is missing. |
| **Next Questions** | `msg.questions` | A list of specific prompts for the user to answer to fill narrative gaps. |
| **Refined Idea** | `msg.refined_idea` | A consolidated version of the story premise incorporating all previous feedback. |

These components are extracted from the LLM response using structured parsing or JSON schema enforcement within the agent's `chat` method [apps/novelclaw/agents/idea_copilot_agent.py:60-95]().

Sources: [apps/novelclaw/local_web_portal/app/templates/idea_copilot.html:117-130](), [apps/novelclaw/agents/idea_copilot_agent.py:55-100]()

## Readiness and Intent Detection

The agent integrates logic to determine if the conversation has reached a point of "readiness."

### Readiness Scoring
The agent evaluates the `refined_idea` against several criteria:
1. **Clarity of Conflict**: Is the core struggle defined?
2. **Character Motivation**: Are the protagonists' goals clear?
3. **World Logic**: Are the constraints of the setting established?

### Intent Detection Integration
While the user can manually click "Hand off to NovelClaw" [apps/novelclaw/local_web_portal/app/templates/idea_copilot.html:90](), the backend also monitors for "generation intent." This is handled via:
- **Heuristic Detection**: Checking for keywords like "start," "write," or "begin."
- **Model-based Detection**: Asking the LLM if the user's latest message indicates they are satisfied with the current brief.

Sources: [apps/novelclaw/local_web_portal/app/main.py:1135-1150](), [apps/novelclaw/agents/idea_copilot_agent.py:160-185]()

## State Management and Persistence

The state of an `IdeaCopilotAgent` session is serialized and stored in the database to allow for multi-day ideation.

**State Serialization Flow**
```mermaid
graph LR
    Session["IdeaCopilotSession (DB)"] -- "load_state" --> ICA["IdeaCopilotAgent Instance"]
    ICA -- "chat / update" --> ICA
    ICA -- "dump_state" --> SessionJSON["JSON Blob in DB"]
    
    subgraph "Database Models"
    Session
    SessionJSON
    end
    
    subgraph "Runtime Logic"
    ICA
    end
```

Key functions for state management:
- `load_state(session_id)`: Reconstructs the agent's memory and current refined draft from the database [apps/novelclaw/agents/idea_copilot_agent.py:200-215]().
- `dump_state(agent_instance)`: Serializes the current conversation history and metadata back to JSON [apps/novelclaw/agents/idea_copilot_agent.py:220-235]().
- `append_user_reply()`: Injects user input into the history before the next LLM call [apps/novelclaw/agents/idea_copilot_agent.py:240-250]().

Sources: [apps/novelclaw/agents/idea_copilot_agent.py:200-250](), [apps/novelclaw/local_web_portal/app/main.py:1125-1140]()

## Preparing the Writing Brief

When the session is confirmed, `build_generation_idea` [apps/novelclaw/agents/idea_copilot_agent.py:260]() is called. This function performs the following:
1. **Aggregation**: Collects the `original_idea`, the final `refined_idea`, and the full chat transcript.
2. **Preference Merging**: Merges user-specific `CapabilityPreference` (e.g., preferred style or length) into the brief [apps/novelclaw/local_web_portal/app/main.py:36-38]().
3. **Job Creation**: Creates a new `GenerationJob` entry in the database with the `status` set to `queued` [apps/novelclaw/local_web_portal/app/main.py:1160-1175]().

This prepared brief is what the `CompositiveExecutor` eventually receives to initialize its `MemorySystem` and `ClawBanks`.

Sources: [apps/novelclaw/agents/idea_copilot_agent.py:255-280](), [apps/novelclaw/local_web_portal/app/main.py:1155-1180]()

---

# Page: Memory and RAG Systems

# Memory and RAG Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/novelclaw/local_web_portal/app/templates/base.html
- apps/novelclaw/workflow/executor.py

</details>



NovelClaw utilizes a multi-layered memory architecture to solve the "long-context" problem inherent in novel writing. Unlike simple chat interfaces that rely solely on window context, NovelClaw maintains narrative continuity across hundreds of thousands of words through a combination of structured **Claw Banks**, vector-based **Retrieval-Augmented Generation (RAG)**, and automated **Consistency Checking**.

The system ensures that a character introduced in Chapter 1 retains their eye color, personality traits, and past decisions in Chapter 50 without exhausting the LLM's context window.

### Architecture Overview

The memory subsystem is integrated directly into the `CompositiveExecutor` [apps/novelclaw/workflow/executor.py:48-63](), which coordinates four primary components:

1.  **MemorySystem**: Manages structured narrative data (Claw Banks).
2.  **Retriever**: Handles vector-based semantic search across the manuscript and knowledge bases.
3.  **ConsistencyChecker**: Validates new drafts against established canon.
4.  **RealtimeEditor**: Performs surgical text corrections based on memory violations.

### Narrative Memory Flow

The following diagram illustrates how narrative data flows from the generation process into the long-term memory systems and back into the LLM context.

**Figure 1: Narrative Data & Code Entity Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Narrative)"
        A["Draft Prose"] -- "Fact Extraction" --> B["Narrative Facts"]
        B -- "Indexing" --> C["Project Memory"]
        C -- "Context Injection" --> D["Next Chapter Prompt"]
    end

    subgraph "Code Entity Space (Implementation)"
        E["WriterAgent"] -- "generates" --> F["Manuscript File"]
        F -- "processed by" --> G["MemorySystem.update_chapter_memory()"]
        G -- "updates" --> H["CLAW_BANKS (JSON)"]
        G -- "embeds in" --> I["VectorStore (ChromaDB)"]
        I -- "queried by" --> J["Retriever.retrieve()"]
        J -- "injected via" --> K["BaseAgent._build_messages()"]
    end

    E -.-> A
    H -.-> C
    K -.-> D
```
**Sources:** [apps/novelclaw/rag/memory_system.py:1-50](), [apps/novelclaw/agents/base_agent.py:110-145](), [apps/novelclaw/workflow/executor.py:164-179]()

---

### 8.1 MemorySystem and Claw Banks
The `MemorySystem` is the central authority for "Project Memory." It organizes information into 16 specialized **CLAW_BANKS**, such as `entity_state` (characters), `world_state` (settings), and `continuity_facts`. This structured approach allows agents to perform targeted lookups rather than relying on noisy semantic searches for critical facts.

*   **Schema**: Managed via `memory_index.json`.
*   **Key Feature**: Automatic rolling summaries and fact card extraction after each chapter.

For details, see [MemorySystem and Claw Banks](#8.1).

**Sources:** [apps/novelclaw/rag/memory_system.py:25-80]()

### 8.2 RAG Pipeline: Retriever and VectorStore
While Claw Banks handle structured facts, the RAG pipeline manages unstructured "knowledge." The `Retriever` [apps/novelclaw/rag/retriever.py:15-30]() interfaces with a `VectorStore` (backed by ChromaDB) to perform semantic searches across two domains:
1.  **Static Knowledge Base**: Lore, research materials, or genre-specific tropes provided by the user.
2.  **Dynamic Project Memory**: The evolving manuscript itself, chunked and embedded by the `DocumentProcessor`.

For details, see [RAG Pipeline: Retriever, VectorStore, and Document Processor](#8.2).

**Sources:** [apps/novelclaw/rag/retriever.py:10-50](), [apps/novelclaw/workflow/executor.py:42-45]()

### 8.3 Consistency and Realtime Editing
The `ConsistencyChecker` acts as the "Editor-in-Chief." It compares the output of the `WriterAgent` against the `MemorySystem` to detect contradictions (e.g., a dead character reappearing). If a violation is found, the `RealtimeEditor` [apps/novelclaw/rag/realtime_editor.py:15-40]() is invoked to perform surgical, non-destructive edits to the prose to align it with the established canon.

*   **TurningPointTracker**: Monitors the narrative for major shifts (e.g., a betrayal) and updates the memory banks to reflect the new status quo.

For details, see [Consistency Checker, Realtime Editor, and Turning Point Tracker](#8.3).

**Sources:** [apps/novelclaw/workflow/executor.py:51-63](), [apps/novelclaw/rag/consistency_checker.py:10-35]()

---

### System Integration Matrix

The following table describes how memory components are exposed to the UI via the `Web Portal Backend` [apps/novelclaw/local_web_portal/app/main.py]().

| Feature | Code Entity | UI Template | Purpose |
| :--- | :--- | :--- | :--- |
| **Story Premise** | `CLAW_BANKS["story_premise"]` | `console_memory_zone.html` | High-level narrative goals. |
| **Character Profiles**| `CharacterAgent` / `entity_state` | `console_characters.html` | Tracks character evolution. |
| **World Building** | `WorldAgent` / `world_state` | `console_world.html` | Tracks locations and rules. |
| **Continuity Log** | `TurningPointTracker` | `console_status.html` | Log of narrative milestones. |

**Sources:** [apps/novelclaw/local_web_portal/app/templates/base.html:58-65](), [apps/novelclaw/workflow/executor.py:164-175]()

---

# Page: MemorySystem and Claw Banks

# MemorySystem and Claw Banks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/novelclaw/workflow/executor.py

</details>



The `MemorySystem` is the core architectural component responsible for maintaining narrative continuity and project-specific state within NovelClaw. Unlike static knowledge bases, the `MemorySystem` manages dynamic, evolving information across 16 specialized "Claw Banks," enabling agents to retrieve relevant story facts, character states, and stylistic constraints during the generation process.

## MemorySystem Overview

The `MemorySystem` class, defined in `apps/novelclaw/rag/memory_system.py`, acts as an orchestrator for project-level memory. It manages the persistence of structured data (JSON) and, when enabled, vector-based retrieval for long-form context.

### Key Responsibilities
*   **Bank Management**: Maintains 16 distinct `CLAW_BANKS` for different narrative domains [apps/novelclaw/rag/memory_system.py:10-45]().
*   **State Persistence**: Handles the serialization of memory banks to the `memory_index.json` file within the project's run directory [apps/novelclaw/rag/memory_system.py:108-120]().
*   **Vector Integration**: Toggles vector memory via `enable_vector_memory` to allow semantic search over past chapters and facts [apps/novelclaw/rag/memory_system.py:58-62]().
*   **Fact Extraction**: Extracts "Fact Cards" from generated text to update the memory banks dynamically [apps/novelclaw/rag/memory_system.py:310-330]().

### Code Entity Space Mapping
The following diagram illustrates how the `MemorySystem` bridges the gap between the high-level narrative concepts and the underlying code implementation.

**Memory System Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Story Premise"]
        B["Character Profiles"]
        C["World Rules"]
        D["Plot Continuity"]
    end

    subgraph "Code Entity Space"
        MS["MemorySystem Class"]
        MI["memory_index.json"]
        VS["VectorStore (ChromaDB)"]
        
        subgraph "Claw Banks (Data Structures)"
            CB1["session_profile"]
            CB2["story_premise"]
            CB3["entity_state"]
            CB4["continuity_facts"]
        end
    end

    A --> CB2
    B --> CB3
    C --> CB1
    D --> CB4

    CB1 & CB2 & CB3 & CB4 --> MS
    MS --> MI
    MS -.->|"If enable_vector_memory"| VS
```
**Sources:** [apps/novelclaw/rag/memory_system.py:10-70](), [apps/novelclaw/workflow/executor.py:48-53]()

---

## The 16 Claw Banks

NovelClaw categorizes memory into 16 specific banks. This granularity allows the `CompositiveExecutor` and specialized agents (like `CharacterAgent` or `WorldAgent`) to query only the relevant subset of information, reducing prompt noise.

| Bank Name | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `session_profile` | High-level project metadata | Stores genre, target length, and audience. |
| `story_premise` | The core "hook" | Original idea or refined premise from Idea Copilot. |
| `style_guide` | Prose constraints | Tone, vocabulary preferences, and formatting rules. |
| `chapter_briefs` | Structural roadmap | Summaries and goals for every planned chapter. |
| `scene_cards` | Granular plot beats | Detailed breakdown of scenes within a chapter. |
| `entity_state` | Character tracking | Current location, health, and status of characters. |
| `relationship_state`| Social graph | Evolving dynamics between entities. |
| `world_state` | Setting details | Map locations, magic systems, or technical rules. |
| `continuity_facts` | Historical truth | Verified events that have already occurred in-text. |
| `decision_log` | Narrative choices | Log of "Why" certain plot directions were taken. |
| `turning_points` | Major shifts | Significant narrative changes tracked by `TurningPointTracker`. |
| `vocabulary_bank` | Specific terms | Project-specific jargon or naming conventions. |
| `conflict_stack` | Tension tracking | Active unresolved conflicts and their status. |
| `thematic_ledger` | Abstract motifs | Recurring themes and symbols to reinforce. |
| `author_notes` | Manual overrides | Direct instructions provided by the human user. |
| `draft_history` | Versioning | Metadata about previous iterations of text. |

**Sources:** [apps/novelclaw/rag/memory_system.py:12-45]()

---

## Data Flow and Implementation

The `MemorySystem` is initialized within the `CompositiveExecutor` and passed to every agent.

### Initialization and Loading
When a `GenerationJob` starts, the `MemorySystem` looks for an existing `memory_index.json`. If found, it loads the state; otherwise, it initializes empty banks [apps/novelclaw/rag/memory_system.py:85-105]().

### Fact Extraction Loop
As the `WriterAgent` produces prose, the `MemorySystem` performs "Fact Card Extraction":
1.  **Input**: New chapter text.
2.  **Processing**: The system uses a specialized prompt to identify new facts about characters, world-building, or plot [apps/novelclaw/rag/memory_system.py:340-360]().
3.  **Update**: New facts are appended to `continuity_facts` or `entity_state`.
4.  **Sync**: The `memory_index.json` is updated on disk to ensure persistence across worker restarts [apps/novelclaw/rag/memory_system.py:115-120]().

**Data Flow: Text to Memory**
```mermaid
sequenceDiagram
    participant W as WriterAgent
    participant MS as MemorySystem
    participant FS as FileSystem (memory_index.json)
    participant VS as VectorStore

    W->>MS: update_memory(new_chapter_text)
    activate MS
    MS->>MS: extract_fact_cards(text)
    MS->>MS: update_banks(facts)
    MS->>FS: save_to_json()
    alt Vector Enabled
        MS->>VS: add_documents(chapter_chunks)
    end
    deactivate MS
    Note over MS, FS: Narrative Continuity Synchronized
```
**Sources:** [apps/novelclaw/rag/memory_system.py:310-380](), [apps/novelclaw/workflow/executor.py:165-175]()

---

## Technical Details

### memory_index.json Schema
The `memory_index.json` is the ground truth for a project's state. It follows a simple key-value structure where keys correspond to the `CLAW_BANKS` names.

```json
{
  "session_profile": { "genre": "Sci-Fi", "tone": "Grimdark" },
  "entity_state": [
    { "name": "Protagonist", "status": "Injured", "location": "Mars Base" }
  ],
  "continuity_facts": [
    "The oxygen scrubber failed in Chapter 2.",
    "The traitor was revealed to be the Chef."
  ]
}
```

### Rolling Summaries
To prevent context window overflow in long novels, the `MemorySystem` implements a rolling summary mechanism. It maintains a compressed version of the `continuity_facts` and `chapter_briefs` to provide a "Context Window Friendly" view for the LLM [apps/novelclaw/rag/memory_system.py:250-280]().

### Legacy Migration
The system includes a `_migrate_legacy_data` method. This ensures that projects created in older versions of NovelClaw (which may have used a single "context" field) are automatically mapped into the new 16-bank structure [apps/novelclaw/rag/memory_system.py:130-150]().

**Sources:** [apps/novelclaw/rag/memory_system.py:10-150]()

---

# Page: RAG Pipeline: Retriever, VectorStore, and Document Processor

# RAG Pipeline: Retriever, VectorStore, and Document Processor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/novelclaw/workflow/executor.py

</details>



The Retrieval-Augmented Generation (RAG) pipeline in NovelClaw provides the architectural foundation for maintaining narrative consistency and domain-specific knowledge across long-form creative projects. It manages the flow of information from static knowledge bases and dynamic project memory into the LLM context via specialized retrieval and processing components.

## Pipeline Architecture and Data Flow

The RAG stack is integrated into the `CompositiveExecutor` and individual agents. It distinguishes between **Static Knowledge** (domain-specific facts) and **Dynamic Project Memory** (narrative continuity).

### System Integration Diagram
This diagram illustrates how the RAG components bridge the gap between raw document storage and the agentic execution loop.

**Diagram: RAG Component Interaction**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Documents (.txt, .md, .pdf)"]
        B["User Query / Agent Prompt"]
    end

    subgraph "Code Entity Space: apps/novelclaw/rag/"
        C["DocumentProcessor"]
        D["VectorStore (ChromaDB)"]
        E["Retriever"]
        F["MemorySystem"]
    end

    subgraph "Execution Loop"
        G["BaseAgent"]
        H["CompositiveExecutor"]
    end

    A -->|"chunk & embed"| C
    C -->|"persist"| D
    B -->|"query"| E
    E -->|"similarity search"| D
    D -->|"context fragments"| E
    E -->|"injected context"| G
    F -->|"narrative banks"| G
    H -->|"orchestrate"| G
    G -->|"inference"| I["LLM Response"]
```
Sources: [apps/novelclaw/workflow/executor.py:9-13](), [apps/novelclaw/workflow/executor.py:41-49]()

---

## The Retriever

The `Retriever` class is the primary interface for fetching relevant context. It supports both enabled and disabled modes to optimize performance and token usage.

### Implementation Details
*   **Initialization**: The `Retriever` is conditionally initialized in `CompositiveExecutor` based on the `enable_rag` configuration flag [apps/novelclaw/workflow/executor.py:41-42]().
*   **Collection Management**: It targets specific collections within the VectorStore, such as the `knowledge_base` for static domain info [apps/novelclaw/workflow/executor.py:42]().
*   **Agent Integration**: Every specialized agent (Plot, Character, World, Writer) receives a reference to the `Retriever` during instantiation [apps/novelclaw/workflow/executor.py:164-170]().

### Configuration Parameters
| Parameter | Description | Source |
| :--- | :--- | :--- |
| `enable_rag` | Boolean flag to toggle the entire RAG pipeline. | [apps/novelclaw/workflow/executor.py:42]() |
| `knowledge_vector_db_path` | Filesystem path to the persistent ChromaDB storage. | [apps/novelclaw/workflow/executor.py:42]() |
| `collection_name` | The specific namespace within the VectorStore (e.g., "knowledge_base"). | [apps/novelclaw/workflow/executor.py:42]() |

Sources: [apps/novelclaw/workflow/executor.py:41-49](), [apps/novelclaw/workflow/executor.py:164-170]()

---

## VectorStore and DocumentProcessor

NovelClaw utilizes **ChromaDB** as its underlying vector database. The `VectorStore` manages the lifecycle of embeddings, while the `DocumentProcessor` handles the transformation of text into searchable units.

### Processing Workflow
1.  **Chunking**: The `DocumentProcessor` splits large text files into smaller, overlapping segments to preserve local context.
2.  **Embedding**: Text chunks are converted into high-dimensional vectors using the embedding model specified in the `Config`.
3.  **Storage**: Vectors and their associated metadata (source file, page number, etc.) are stored in ChromaDB collections.

**Diagram: Document to Vector Mapping**
```mermaid
sequenceDiagram
    participant DP as DocumentProcessor
    participant VS as VectorStore (ChromaDB)
    participant LLM as Embedding Model
    
    DP->>DP: "Read File (e.g., World_Settings.md)"
    DP->>DP: "RecursiveCharacterTextSplitter(chunk_size=1000)"
    loop Each Chunk
        DP->>LLM: "get_embeddings(text_chunk)"
        LLM-->>DP: "vector_1xN"
        DP->>VS: "add_to_collection(vector, metadata)"
    end
    VS-->>DP: "Index Updated"
```

---

## Static KnowledgeBase vs. Dynamic Project Memory

A critical distinction in NovelClaw's RAG architecture is the separation of static domain knowledge from the evolving state of the story.

### StaticKnowledgeBase
*   **Purpose**: Provides fixed "lore" or technical facts that do not change during the writing process.
*   **Source**: External documents provided by the user (e.g., a series bible or historical research).
*   **Status**: In current versions, the `static_kb` is often initialized as `None` in the `CompositiveExecutor` to prioritize the more performant `MemorySystem` [apps/novelclaw/workflow/executor.py:45]().

### Dynamic Memory (MemorySystem)
*   **Purpose**: Tracks narrative state, character development, and plot progress.
*   **Implementation**: Managed via the `MemorySystem` class, which uses 16 distinct "CLAW Banks" (e.g., `entity_state`, `world_state`, `continuity_facts`) [apps/novelclaw/workflow/executor.py:48]().
*   **Flow**: As the `WriterAgent` generates text, the `TurningPointTracker` and `ConsistencyChecker` update these banks in real-time [apps/novelclaw/workflow/executor.py:50-58]().

### Comparison Table
| Feature | Static KnowledgeBase | MemorySystem (Dynamic) |
| :--- | :--- | :--- |
| **Persistence** | Immutable during a Run | Mutable; updated per chapter |
| **Search Method** | Vector Similarity (Retriever) | Key-value + Vector Hybrid |
| **Key File** | `rag/static_kb.py` | `rag/memory_system.py` |
| **Orchestrator** | `Retriever` | `MemorySystem` |

Sources: [apps/novelclaw/workflow/executor.py:44-58](), [apps/novelclaw/workflow/executor.py:164-177]()

---

## Agentic Context Assembly

When an agent (e.g., `WriterAgent`) prepares to generate prose, it calls its internal `_build_messages` method. This method aggregates data from the RAG pipeline to construct the final prompt.

1.  **Retrieval**: The agent uses the `Retriever` to find relevant snippets from the `knowledge_base` based on the current chapter brief.
2.  **Memory Injection**: The agent queries the `MemorySystem` for the latest `entity_state` (character status) and `continuity_facts`.
3.  **Prompt Synthesis**: These elements are combined with the system prompt and conversation history.

Sources: [apps/novelclaw/workflow/executor.py:164-170](), [apps/novelclaw/agents/base_agent.py (implied by executor instantiation)]()

---

# Page: Consistency Checker, Realtime Editor, and Turning Point Tracker

# Consistency Checker, Realtime Editor, and Turning Point Tracker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/novelclaw/workflow/executor.py

</details>



This section details the narrative consistency subsystems within the NovelClaw workflow. These components—`ConsistencyChecker`, `RealtimeEditor`, and `TurningPointTracker`—work in tandem to ensure that long-form fiction maintains logical coherence, character integrity, and world-building stability across multiple chapters.

## Narrative Consistency Architecture

The narrative consistency pipeline is integrated into the `CompositiveExecutor` and is triggered during the chapter generation loop. While the `WriterAgent` focuses on prose, these subsystems act as a "proofreading and continuity" layer.

### System Interaction Diagram
The following diagram illustrates how these entities interact within the `CompositiveExecutor` during a writing run.

**Diagram: Narrative Consistency Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Draft["Chapter Draft (Prose)"]
        Memories["Memory Banks (Facts/States)"]
        Feedback["Consistency Feedback (NL)"]
    end

    subgraph "Code Entity Space (apps/novelclaw/)"
        Executor["workflow/executor.py: CompositiveExecutor"]
        Checker["rag/consistency_checker.py: ConsistencyChecker"]
        Editor["rag/realtime_editor.py: RealtimeEditor"]
        Tracker["rag/turning_point_tracker.py: TurningPointTracker"]
        MemorySys["rag/memory_system.py: MemorySystem"]
    end

    Executor -->|1. Provide Draft| Checker
    Checker -->|2. Query Context| MemorySys
    MemorySys -.->|Fetch| Memories
    Checker -->|3. Generate Issues| Feedback
    
    Feedback -->|4. Analyze Impact| Tracker
    Tracker -->|5. Update| MemorySys
    
    Feedback -->|6. Pass Issues| Editor
    Editor -->|7. Apply Fixes| Draft
    Editor -->|8. Final Polish| Executor
```
Sources: `[apps/novelclaw/workflow/executor.py:50-63]()`, `[apps/novelclaw/workflow/executor.py:164-179]()`

---

## Consistency Checker

The `ConsistencyChecker` is responsible for validating the current chapter draft against the established "canon" stored in the `MemorySystem`. It specifically looks for contradictions in character traits, physical locations, and established plot facts.

### Key Functions and Implementation
- **Initialization**: It is initialized within the `CompositiveExecutor` and requires access to the `LLMClient` and `MemorySystem` `[apps/novelclaw/workflow/executor.py:55-58]()`.
- **Validation Logic**: It performs a cross-reference between the draft and the 16 `CLAW_BANKS` (such as `entity_state`, `world_state`, and `continuity_facts`).
- **Output**: It generates a list of "Consistency Violations" which include the detected contradiction and the source memory it violates.

Sources: `[apps/novelclaw/workflow/executor.py:55-58]()`, `[apps/novelclaw/rag/memory_system.py:10-25]()`

---

## Realtime Editor

The `RealtimeEditor` performs "surgical" modifications to the text. Unlike a full rewrite, the editor targets specific segments of the draft to resolve issues identified by the `ConsistencyChecker` or to incorporate updates from the `TurningPointTracker`.

### Integration in the Workflow
The `RealtimeEditor` is invoked after a draft has been generated but before it is finalized into the manuscript. It uses the `LLMClient` to perform instruction-based editing on the raw text.

**Code Entity Association**
| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Editor Instance** | `self.realtime_editor` | Managed by `CompositiveExecutor` `[apps/novelclaw/workflow/executor.py:61-63]()` |
| **Modification Engine** | `RealtimeEditor.edit()` | Applies LLM-driven diffs to the manuscript draft |
| **Context Injection** | `TurningPointTracker` | Provides the "reason for change" to the editor |

Sources: `[apps/novelclaw/workflow/executor.py:61-63]()`, `[apps/novelclaw/workflow/executor.py:13-13]()`

---

## Turning Point Tracker

The `TurningPointTracker` monitors the narrative for significant shifts that require updates to the global story state. This includes character deaths, major relationship changes, or the discovery of new world-building elements.

### Functionality
1. **Detection**: It analyzes the current chapter to identify "Turning Points"—events that render previous memory entries obsolete or require new entries.
2. **Memory Updates**: It interacts with the `MemorySystem` to update `chapter_briefs`, `scene_cards`, and `decision_log` `[apps/novelclaw/workflow/executor.py:51-53]()`.
3. **Future Guidance**: The tracked turning points are used to influence the planning of subsequent chapters, ensuring the `PlotAgent` and `WriterAgent` are aware of the new status quo.

### Data Flow for Turning Points
The tracker ensures that the "Project Memory" (dynamic RAG) stays synchronized with the evolving prose.

**Diagram: Turning Point Update Loop**
```mermaid
sequenceDiagram
    participant W as WriterAgent
    participant T as TurningPointTracker
    participant M as MemorySystem
    participant E as RealtimeEditor

    W->>T: Submit Chapter Draft
    T->>T: Identify Narrative Shifts
    T->>M: Update entity_state & relationship_state
    T->>E: Signal required textual adjustments
    E->>W: Return refined draft
```
Sources: `[apps/novelclaw/workflow/executor.py:51-53]()`, `[apps/novelclaw/workflow/executor.py:164-170]()`

---

## Summary of Subsystem Roles

| Subsystem | Primary Goal | Input | Output |
| :--- | :--- | :--- | :--- |
| **Consistency Checker** | Identify contradictions | Draft + Memory Banks | Violation Report |
| **Realtime Editor** | Fix specific text issues | Draft + Violation Report | Modified Prose |
| **Turning Point Tracker** | Maintain narrative evolution | Draft | Updated Memory States |

Sources: `[apps/novelclaw/workflow/executor.py:50-63]()`

---

# Page: MultiAgent Workspace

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

# Page: MultiAgent Portal Backend

# MultiAgent Portal Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.multiagent.example
- apps/multiagent/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/main.py
- scripts/bootstrap-shared-venv.ps1

</details>



The MultiAgent Portal Backend (port 8011) serves as the rapid ideation and multi-agent execution layer of the NovelClaw ecosystem. While it shares core domain logic and agent architectures with the main NovelClaw workspace, it utilizes a distinct process-based execution model and a comprehensive internationalization system to support diverse user workflows.

## Architecture and Shared Patterns

The MultiAgent backend is a FastAPI application that mirrors several architectural patterns from the main NovelClaw service to ensure consistency across the suite. It shares a common virtual environment and dependency set managed by the shared bootstrap script [scripts/bootstrap-shared-venv.ps1:2-94]().

### Route Synchronization
The application implements standard route patterns for job management, provider configuration, and idea refinement, allowing users to transition between services with minimal friction:
*   **`/jobs`**: Management of generation tasks [apps/multiagent/local_web_portal/app/main.py:343-421]().
*   **`/providers`**: Configuration of LLM backends [apps/multiagent/local_web_portal/app/main.py:534-585]().
*   **`/idea-copilot`**: Iterative story refinement [apps/multiagent/local_web_portal/app/main.py:610-756]().

### Data Flow: Natural Language to Code Entities
The following diagram illustrates how user intent in the "Natural Language Space" is transformed into structured "Code Entities" within the MultiAgent backend.

**User Intent to Execution Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Write a Sci-Fi story about Mars'"]
        B["'Add more conflict'"]
        C["'Start generating'"]
    end

    subgraph "Code Entity Space (FastAPI & SQLAlchemy)"
        A --> D["IdeaCopilotSession (db.models)"]
        D --> E["IdeaCopilotAgent (agents.idea_copilot_agent)"]
        B --> E
        E --> F["build_generation_idea()"]
        C --> G["GenerationJob (db.models)"]
        F --> G
        G --> H["start_generation_job_process()"]
    end

    subgraph "Execution Space (Subprocess)"
        H --> I["worker_process.py"]
        I --> J["CompositiveExecutor (workflow.executor)"]
    end
```
Sources: [apps/multiagent/local_web_portal/app/main.py:21-34](), [apps/multiagent/local_web_portal/app/main.py:33-34](), [apps/multiagent/local_web_portal/app/main.py:650-700]()

---

## Process-Based Execution Model

Unlike the threaded worker model used in the main NovelClaw service, MultiAgent utilizes `job_launcher.py` to manage execution via independent OS processes.

### Job Launcher and Startup Recovery
When a job is initiated, `start_generation_job_process` is invoked to spawn a new worker [apps/multiagent/local_web_portal/app/main.py:33](). On application startup, the system performs a recovery check to identify "stale" jobs—those marked as `running` or `queued` that have lost their heartbeat or exceeded timeout limits [apps/multiagent/local_web_portal/app/main.py:99-138]().

**Job Lifecycle and Heartbeat**
```mermaid
sequenceDiagram
    participant Web as FastAPI (main.py)
    participant DB as SQLite (app.db)
    participant Launcher as job_launcher.py
    participant Worker as Subprocess (worker_process.py)

    Web->>DB: Create GenerationJob (status=queued)
    Web->>Launcher: start_generation_job_process(job_id)
    Launcher->>Worker: Popen(["python", "worker_process.py", ...])
    Worker->>DB: Update status=running
    loop Heartbeat
        Worker->>DB: Update updated_at (timestamp)
    end
    Note over Web,DB: Startup recovery checks updated_at
    Worker->>DB: Update status=completed
```
Sources: [apps/multiagent/local_web_portal/app/main.py:99-138](), [apps/multiagent/local_web_portal/app/main.py:33-34]()

---

## Authentication and User Synchronization

MultiAgent relies on `auth_bridge.py` to synchronize user identities from the central `auth-portal` service.

### Auth Bridge
The function `sync_user_from_auth_db` acts as the primary synchronization point. It queries the shared authentication database to ensure that users existing in the portal are correctly reflected in the MultiAgent local database [apps/multiagent/local_web_portal/app/main.py:30](). This bridge allows for a unified session experience across the different ports (8010, 8011, 8012).

*   **`_current_user`**: Extracts the UID from the session and triggers a sync [apps/multiagent/local_web_portal/app/main.py:140-148]().
*   **`_require_user`**: Enforces authentication for protected routes [apps/multiagent/local_web_portal/app/main.py:151-155]().

Sources: [apps/multiagent/local_web_portal/app/main.py:140-155](), [apps/multiagent/local_web_portal/app/main.py:30-31]()

---

## Internationalization (i18n)

The MultiAgent portal features a dedicated internationalization module (`i18n.py`) to support multi-language interfaces, primarily English and Chinese.

### Implementation Details
*   **Middleware/Installation**: The `install_i18n` function attaches translation utilities to the Jinja2 template environment [apps/multiagent/local_web_portal/app/main.py:82]().
*   **Locale Management**: The backend tracks the user's preferred language via `get_locale` and `set_locale` [apps/multiagent/local_web_portal/app/main.py:32]().
*   **Event Labels**: System events are mapped to localized strings using the `EVENT_LABELS` dictionary [apps/multiagent/local_web_portal/app/main.py:49-59]().

Sources: [apps/multiagent/local_web_portal/app/main.py:32](), [apps/multiagent/local_web_portal/app/main.py:49-59](), [apps/multiagent/local_web_portal/app/main.py:81-82]()

---

## MultiAgent Workflow Modules

The backend orchestrates specialized modules to handle the complex logic of collaborative story generation.

### Workflow Components
| Module | Responsibility |
| :--- | :--- |
| **Executor** | Manages the top-level generation loop and coordinates agent sub-rounds. |
| **Organizer** | Structures the narrative assets, ensuring plot points and character arcs are consistent. |
| **Analyzer** | Evaluates the input premise to determine genre, tone, and necessary complexity. |
| **Reward System** | Provides a scoring mechanism for generated drafts based on coherence, length, and style. |

### Memory and State Management
The MultiAgent system tracks various narrative artifacts across execution rounds. These are categorized into specific keys used for status reporting and UI display:
*   **`MEMORY_COUNT_KEYS`**: Includes `texts`, `outlines`, `characters`, `world_settings`, `plot_points`, and `fact_cards` [apps/multiagent/local_web_portal/app/main.py:61-68]().

Sources: [apps/multiagent/local_web_portal/app/main.py:61-68](), [apps/multiagent/local_web_portal/app/main.py:21-34]()

---

# Page: MultiAgent vs NovelClaw: Differences and Shared Patterns

# MultiAgent vs NovelClaw: Differences and Shared Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/multiagent/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/main.py
- apps/novelclaw/workflow/executor.py
- scripts/bootstrap-shared-venv.ps1

</details>



This page provides a technical comparison between the two primary writing workspaces in the system: **MultiAgent** (port 8011) and **NovelClaw** (port 8012). While both services leverage a shared foundation of creative agents and retrieval logic, they diverge significantly in their execution strategies, user interaction models, and internal orchestration.

## Architecture and Execution Strategies

The most fundamental difference between the two workspaces lies in how they manage the lifecycle of a generation job.

### NovelClaw: Threaded Worker
NovelClaw uses a **Threaded Worker** model managed by `job_runner.py` [apps/novelclaw/local_web_portal/app/job_runner.py:40-40](). When a user starts a writing task, the FastAPI application spawns a long-running thread within the same process to execute the `CompositiveExecutor`. This allows for direct memory access to the shared `Config` and `LLMClient` instances.

### MultiAgent: Subprocess Launcher
MultiAgent utilizes a **Process-based Launcher** via `job_launcher.py` [apps/multiagent/local_web_portal/app/job_launcher.py:33-33](). Instead of a thread, it spawns a completely independent OS-level subprocess using `subprocess.Popen`. This provides better isolation and allows the generation task to survive a restart of the main web portal, provided the heartbeat mechanism recovers the state.

| Feature | NovelClaw (Port 8012) | MultiAgent (Port 8011) |
| :--- | :--- | :--- |
| **Execution Entry** | `job_runner.py` | `job_launcher.py` |
| **Runtime** | Python Thread | Independent Subprocess |
| **Orchestrator** | `CompositiveExecutor` | `CompositiveExecutor` (MultiAgent variant) |
| **User Sync** | Internal User DB | `auth_bridge.py` from Auth-Portal |
| **I18n** | Manual Dictionary (`_ZH_FALLBACKS`) | `i18n.py` module |

**Sources:** [apps/novelclaw/local_web_portal/app/main.py:40-41](), [apps/multiagent/local_web_portal/app/main.py:30-34]().

## Shared Patterns: The Creative Foundation

Despite their execution differences, both workspaces share a core set of logic for content generation and model interaction.

### 1. Shared Agent Classes
Both services import and instantiate the same specialized agent classes. These agents inherit from `BaseAgent` and provide the domain-specific logic for plot, characters, and prose.
- `PlotAgent`: Manages story beats and conflict [apps/novelclaw/workflow/executor.py:19-19]().
- `WriterAgent`: Handles the actual prose drafting [apps/novelclaw/workflow/executor.py:23-23]().
- `CharacterAgent`: Maintains consistency in character motives [apps/novelclaw/workflow/executor.py:20-20]().

### 2. Provider Registry
Both workspaces use a standardized `provider_registry.py` to manage LLM configurations. This ensures that whether a user is in MultiAgent or NovelClaw, the available models (OpenAI, Anthropic, DeepSeek, etc.) and their API credential encryption patterns remain identical [apps/novelclaw/local_web_portal/app/main.py:42-49](), [apps/multiagent/local_web_portal/app/main.py:35-42]().

### 3. Idea Copilot
The "Idea Copilot" phase—the iterative dialogue used to refine a story premise before generation—is a shared component. Both services use the `IdeaCopilotAgent` and the same state serialization functions (`dump_state`, `load_state`) to manage the transition from chat to a structured writing brief [apps/novelclaw/local_web_portal/app/main.py:28-38](), [apps/multiagent/local_web_portal/app/main.py:21-29]().

**Sources:** [apps/novelclaw/workflow/executor.py:164-170](), [apps/novelclaw/local_web_portal/app/main.py:42-49]().

## Key Divergences

### The OpenClawManager (NovelClaw Exclusive)
The most significant functional difference is the presence of the `OpenClawManager` in the NovelClaw workspace [apps/novelclaw/workflow/executor.py:16-16](). 
- **NovelClaw:** Supports "Claw Mode," a ReAct-style autonomous loop where the agent can call tools from the `CAPABILITY_REGISTRY` (e.g., `plot_strategy`, `enrich_character`). It uses filesystem IPC (`claw_ask.json` / `claw_reply.json`) to pause execution and wait for human input [apps/novelclaw/workflow/executor.py:74-75]().
- **MultiAgent:** Focuses on a more linear, multi-agent pipeline without the autonomous tool-calling "Claw" loop.

### Internationalization (i18n)
MultiAgent includes a dedicated `i18n.py` module and uses `install_i18n(templates)` to handle localization via standard translation files [apps/multiagent/local_web_portal/app/main.py:32-32](). NovelClaw, by contrast, relies on hardcoded dictionary fallbacks (`_ZH_FALLBACKS`) within its main application file [apps/novelclaw/local_web_portal/app/main.py:82-163]().

### User Identity Propagation
MultiAgent is designed to be a "satellite" service to the Auth-Portal. It uses `auth_bridge.py` to synchronize user records from the central `auth-portal` database [apps/multiagent/local_web_portal/app/main.py:30-30](). NovelClaw maintains its own internal user management logic, although it can be configured to point to the same database engine [apps/novelclaw/local_web_portal/app/main.py:39-41]().

**Sources:** [apps/novelclaw/workflow/executor.py:16-16](), [apps/multiagent/local_web_portal/app/main.py:82-82]().

## Implementation Flow: Task Launching

The following diagram illustrates the difference in how a generation job is initiated in each workspace, bridging the Natural Language Space (User Intent) to the Code Entity Space (Classes and Functions).

### Diagram: Task Initiation Flow
Title: Workspace Execution Models
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserIntent["'Start Writing My Novel'"]
    end

    subgraph "NovelClaw_Code_Space"
        NC_Main["apps/novelclaw/local_web_portal/app/main.py"]
        NC_Runner["apps/novelclaw/local_web_portal/app/job_runner.py"]
        NC_Executor["apps/novelclaw/workflow/executor.py:CompositiveExecutor"]
        
        NC_Main -- "threading.Thread()" --> NC_Runner
        NC_Runner -- "instantiates" --> NC_Executor
    end

    subgraph "MultiAgent_Code_Space"
        MA_Main["apps/multiagent/local_web_portal/app/main.py"]
        MA_Launcher["apps/multiagent/local_web_portal/app/job_launcher.py"]
        MA_Process["subprocess.Popen('python worker_process.py')"]
        
        MA_Main -- "calls start_generation_job_process()" --> MA_Launcher
        MA_Launcher -- "spawns" --> MA_Process
    end

    UserIntent --> NC_Main
    UserIntent --> MA_Main
```
**Sources:** [apps/novelclaw/local_web_portal/app/main.py:40-40](), [apps/multiagent/local_web_portal/app/main.py:33-33]().

## Orchestration Logic Comparison

While both use a `CompositiveExecutor`, the internal logic for assembling the narrative differs based on the presence of the "Claw" loop.

### Diagram: Orchestration Logic
Title: CompositiveExecutor vs OpenClawManager
```mermaid
graph LR
    subgraph "Shared_Foundation"
        Agents["apps/novelclaw/agents/ (PlotAgent, WriterAgent)"]
        LLM["utils/llm_client.py:LLMClient"]
    end

    subgraph "NovelClaw_Logic"
        NC_Exec["workflow/executor.py:CompositiveExecutor"]
        ClawMan["workflow/claw_manager.py:OpenClawManager"]
        CapReg["capability_registry.py:CAPABILITY_REGISTRY"]
        
        NC_Exec -- "if _claw_mode()" --> ClawMan
        ClawMan -- "dispatches to" --> CapReg
    end

    subgraph "MultiAgent_Logic"
        MA_Exec["apps/multiagent/workflow/executor.py"]
        MA_Org["apps/multiagent/workflow/organizer.py"]
        
        MA_Exec -- "sequential pipeline" --> MA_Org
    end

    NC_Exec -.-> Agents
    MA_Exec -.-> Agents
    Agents --> LLM
```
**Sources:** [apps/novelclaw/workflow/executor.py:16-16](), [apps/novelclaw/workflow/executor.py:74-75]().

## Summary: When to Use Each Workspace

| Use Case | Recommended Workspace |
| :--- | :--- |
| **Autonomous Writing** | **NovelClaw**: Required for "Claw Mode" and the capability-based tool-calling loop. |
| **Human-in-the-Loop** | **NovelClaw**: Features the specific `claw_ask.json` IPC for pausing generation to ask the user questions. |
| **High Isolation** | **MultiAgent**: Subprocess execution ensures the generation job is decoupled from the web server's memory space. |
| **Standardized Multi-Agent** | **MultiAgent**: Best for users who prefer a structured, non-autonomous agent pipeline. |
| **Localized Environments** | **MultiAgent**: Better support for i18n through the `install_i18n` mechanism. |

**Sources:** [apps/novelclaw/workflow/executor.py:74-108](), [apps/multiagent/local_web_portal/app/main.py:82-82]().

---

# Page: Infrastructure and Configuration

# Infrastructure and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- DOCKER_DEPLOYMENT.md

</details>



This section provides a high-level overview of the NovelClaw infrastructure layer. The system is designed as a distributed three-service architecture that can be deployed via Docker, systemd, or local scripts. It utilizes a centralized configuration strategy based on environment variables and maintains data persistence through a structured filesystem layout.

## System Topology and Service Orchestration

NovelClaw operates across three primary services, typically coordinated via a reverse proxy or Docker Compose. Each service runs on a dedicated port and manages its own runtime environment while sharing a common configuration philosophy.

| Service | Default Port | Role |
| :--- | :--- | :--- |
| **Auth Portal** | `8010` | Public gateway for mode selection and user authentication. |
| **MultiAgent** | `8011` | Rapid ideation workspace using a subprocess-based execution model. |
| **NovelClaw** | `8012` | Core long-form writing workspace with the OpenClaw ReAct loop. |

### Code-to-Infrastructure Mapping
The following diagram illustrates how infrastructure components map to specific service entry points and configuration files.

**Infrastructure Entity Mapping**
```mermaid
graph TD
    subgraph "Public Space"
        Nginx["Nginx (infra/nginx/novelclaw.current.conf)"]
    end

    subgraph "Service Space (Systemd/Docker)"
        Portal["Auth Portal (:8010)"]
        Multi["MultiAgent (:8011)"]
        NC["NovelClaw (:8012)"]
    end

    subgraph "Config Space (Code Entities)"
        EnvPortal[".env.auth-portal"]
        EnvMulti[".env.multiagent"]
        EnvNC[".env.novelclaw"]
        ConfigClass["apps/novelclaw/config.py:Config"]
    end

    Nginx -->|Proxy Pass| Portal
    Nginx -->|Proxy Pass| Multi
    Nginx -->|Proxy Pass| NC

    Portal -.->|Reads| EnvPortal
    Multi -.->|Reads| EnvMulti
    NC -.->|Reads| EnvNC
    NC -.->|Parses| ConfigClass
```
**Sources:** [DOCKER_DEPLOYMENT.md:35-39](), [DOCKER_DEPLOYMENT.md:111-111]()

---

## Environment Configuration
The system relies heavily on `.env` files for runtime behavior. Each service has a corresponding `.example` file that defines required keys, including API credentials for LLM providers (OpenAI, Anthropic), execution modes, and database URLs. In the `novelclaw` service, these variables are parsed and validated by a central `Config` class.

For details, see [Environment Configuration](#10.1).

**Sources:** [DOCKER_DEPLOYMENT.md:19-28]()

---

## Nginx and Systemd Configuration
For production deployments outside of Docker, NovelClaw provides templates for Nginx and systemd. 
- **Nginx**: Acts as a reverse proxy, routing incoming traffic to the appropriate service port based on the URL path or subdomain.
- **Systemd**: Manages the lifecycle of the three Python processes (`novelclaw.service`, `novelclaw-multiagent.service`, and `novelclaw-portal.service`), ensuring they start on boot and restart upon failure.

For details, see [Nginx and Systemd Configuration](#10.2).

**Sources:** [DOCKER_DEPLOYMENT.md:109-117](), [.dockerignore:56-58]()

---

## Data Persistence and File Artifacts
NovelClaw maintains state across restarts using a combination of SQLite databases and a structured directory for "Runs." 

### Runtime Directory Structure
The system distinguishes between persistent database state and ephemeral (but resumable) execution artifacts.

**Data Flow and Storage Mapping**
```mermaid
graph LR
    subgraph "Database Entities"
        DB_Auth["auth-portal/data/app.db"]
        DB_NC["novelclaw/data/app.db"]
    end

    subgraph "Filesystem Artifacts"
        RunDir["runs/run_id/"]
        Status["status.json"]
        Log["worker.log"]
        ClawIPC["claw_ask.json / claw_reply.json"]
    end

    subgraph "Version Control Strategy"
        Ignore[".dockerignore / .gitignore"]
    end

    NC_Service["novelclaw service"] --> DB_NC
    NC_Service --> RunDir
    RunDir --> Status
    RunDir --> Log
    RunDir --> ClawIPC

    Ignore -.->|Excludes| DB_Auth
    Ignore -.->|Excludes| RunDir
    Ignore -.->|Excludes| Log
```

### GitHub-Safe Bundle Strategy
To prevent sensitive information (API keys, user data, and SQLite journals) from being committed to version control, the project employs a strict `.dockerignore` and `.gitignore` strategy. Only template files (`.env.example`) are tracked, while actual runtime data in `apps/*/local_web_portal/data/` and `runs/` is excluded.

For details, see [Data Persistence and File Artifacts](#10.3).

**Sources:** [DOCKER_DEPLOYMENT.md:73-80](), [.dockerignore:33-45]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.auth-portal.example
- .env.multiagent.example
- .env.novelclaw.example

</details>



The NovelClaw system relies on a distributed configuration strategy across its three primary services: **Auth Portal**, **MultiAgent**, and **NovelClaw Core**. Configuration is managed via service-specific `.env` files and centralized Python `Config` classes that handle defaults, environment overrides, and runtime constants.

## Configuration Architecture

The system utilizes a hierarchical configuration approach where environment variables defined in `.env` files are loaded into memory and accessed through structured configuration objects. This ensures that sensitive information like API keys and database connection strings remain externalized from the codebase.

### Data Flow and Initialization
1.  **Environment Files**: Each service in the `apps/` directory has a corresponding `.env` file (e.g., `apps/novelclaw/.env`).
2.  **Config Class**: The `Config` class in `apps/novelclaw/config.py` (and similar structures in other services) reads these variables using `os.getenv`.
3.  **Application Context**: FastAPI applications and background workers import the `Config` object to resolve paths, database URLs, and execution parameters.

NovelClaw Configuration Flow
```mermaid
graph TD
    subgraph "Environment Space"
        ENV_NC[".env.novelclaw"]
        ENV_MA[".env.multiagent"]
        ENV_AP[".env.auth-portal"]
    end

    subgraph "Code Entity Space"
        NC_CFG["apps/novelclaw/config.py:Config"]
        NC_APP["apps/novelclaw/local_web_portal/app/main.py"]
        MA_APP["apps/multiagent/local_web_portal/app/main.py"]
        AP_APP["apps/auth-portal/main.py"]
    end

    ENV_NC --> NC_CFG
    NC_CFG --> NC_APP
    ENV_MA --> MA_APP
    ENV_AP --> AP_APP
```
Sources: [.env.novelclaw.example:1-18](), [.env.multiagent.example:1-14](), [.env.auth-portal.example:1-13]()

---

## Service-Specific Configurations

### 1. NovelClaw Core (.env.novelclaw)
This service manages the primary writing workspace, the `OpenClawManager` agentic loop, and long-form manuscript generation.

| Variable | Description | Default / Example |
| :--- | :--- | :--- |
| `OPENAI_API_KEY` | Key for OpenAI models (GPT-4o, etc.) | `sk-...` |
| `ANTHROPIC_API_KEY` | Key for Anthropic models (Claude 3.5 Sonnet) | `sk-ant-...` |
| `DATABASE_URL` | SQLAlchemy connection string for the app database | `sqlite:///./local_web_portal/data/app.db` |
| `RUNS_DIR` | Filesystem path for storing generation job artifacts | `./local_web_portal/runs` |
| `DATA_DIR` | Path for persistent data (knowledge bases, etc.) | `./local_web_portal/data` |
| `PORT` | Port for the NovelClaw FastAPI backend | `8012` |

Sources: [.env.novelclaw.example:4-18]()

### 2. MultiAgent Workspace (.env.multiagent)
The MultiAgent service focuses on rapid ideation and multi-agent collaborative drafting.

| Variable | Description | Default / Example |
| :--- | :--- | :--- |
| `DATABASE_URL` | SQLite path for MultiAgent session tracking | `sqlite:///./local_web_portal/data/app.db` |
| `PORT` | Port for the MultiAgent service | `8011` |

Sources: [.env.multiagent.example:8-13]()

### 3. Auth Portal (.env.auth-portal)
The gateway service that routes users between the MultiAgent and NovelClaw workspaces.

| Variable | Description | Default / Example |
| :--- | :--- | :--- |
| `SECRET_KEY` | Used for session signing and security | `your-secret-key-here` |
| `PORT` | Public-facing gateway port | `8010` |

Sources: [.env.auth-portal.example:7-12]()

---

## Execution and Workflow Modes

NovelClaw uses specific environment-driven constants to determine how the `CompositiveExecutor` behaves during the manuscript generation process. These are typically resolved within the `Config` class in `apps/novelclaw/config.py`.

### Execution Modes
The `EXECUTION_MODE` variable (often set via UI but backed by config defaults) determines the agentic strategy:
*   **Claw Mode**: Uses the `OpenClawManager` for autonomous tool use and RAG-based writing.
*   **Workflow Mode**: Follows a structured, linear pipeline of agents (Writer -> Editor -> Evaluator).
*   **Fast Mode**: Minimizes agentic sub-rounds for rapid prototyping.

### Step Limits
`CLAW_MAX_STEPS` defines the safety ceiling for the `OpenClawManager` ReAct loop to prevent infinite agent loops and excessive API consumption.

System Configuration Mapping
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        ST_DIR["Storage Directories"]
        EXEC_STRAT["Execution Strategy"]
        SEC_KEYS["Security & API Keys"]
    end

    subgraph "Code Entity Space (NovelClaw)"
        NC_CFG_RUNS["Config.RUNS_DIR"]
        NC_CFG_DATA["Config.DATA_DIR"]
        NC_CFG_MODE["Config.EXECUTION_MODE"]
        NC_CFG_STEPS["Config.CLAW_MAX_STEPS"]
        NC_CFG_OPENAI["Config.OPENAI_API_KEY"]
    end

    ST_DIR --> NC_CFG_RUNS
    ST_DIR --> NC_CFG_DATA
    EXEC_STRAT --> NC_CFG_MODE
    EXEC_STRAT --> NC_CFG_STEPS
    SEC_KEYS --> NC_CFG_OPENAI
```
Sources: [.env.novelclaw.example:1-18]()

---

## Infrastructure Templates

For production deployments, the `infra/env/` directory contains templates used by the `docker-compose` and `systemd` setups. These templates ensure that sensitive values are not committed to version control while providing a blueprint for the required environment.

### Database URLs
Across all services, the `DATABASE_URL` follows the SQLAlchemy format. In local development, this defaults to SQLite:
`sqlite:///./local_web_portal/data/app.db`

This path is relative to the service root, meaning each service maintains its own `app.db` unless explicitly pointed to a shared instance. In the `auth-portal`, this database stores the `User` model, while in `novelclaw`, it stores `GenerationJob` and `ProviderConfig` records.

Sources: [.env.novelclaw.example:9](), [.env.auth-portal.example:5]()

---

# Page: Nginx and Systemd Configuration

# Nginx and Systemd Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- DOCKER_DEPLOYMENT.md

</details>



This page details the production infrastructure configuration for the NovelClaw system. It covers the Nginx reverse proxy setup for routing traffic across the three-service architecture, the Systemd unit files for service management on Linux environments, and the environment template strategy.

## Infrastructure Architecture Overview

NovelClaw is deployed as a suite of three interconnected services. In a production environment, these are managed by `systemd` and exposed via an `nginx` reverse proxy. The infrastructure configuration is housed in the `infra/` directory, which provides the necessary templates for deployment.

### Service Topology
The system routes traffic based on port assignments:
*   **Auth Portal**: Port 8010 (The entry gateway)
*   **MultiAgent**: Port 8011 (Rapid ideation workspace)
*   **NovelClaw**: Port 8012 (Core writing workspace)

### Infrastructure Components
The deployment relies on three primary components located in the `infra/` directory:
1.  **Nginx Configuration**: Handles external requests and routes them to the appropriate backend service.
2.  **Systemd Unit Files**: Ensures the Python processes are daemonized, auto-restarted on failure, and managed as standard system services.
3.  **Environment Templates**: Provides a safe directory structure for managing secrets and configuration without committing them to version control.

---

## Nginx Reverse Proxy Configuration

The `novelclaw.current.conf` file (located in `infra/nginx/`) acts as the primary routing table for the application. It maps external HTTP requests to the internal FastAPI services.

### Routing Logic
The proxy is typically configured to listen on port 80 (or 443 with SSL) and forward traffic based on the target port or path. In a standard setup, the Auth Portal serves as the primary entry point for users to select their workspace.

| External Port | Internal Port | Service | Role |
| :--- | :--- | :--- | :--- |
| 80 | 8010 | `auth-portal` | User authentication and mode selection |
| 80 | 8011 | `multiagent` | Collaborative agent workspace |
| 80 | 8012 | `novelclaw` | Main writing and RAG workspace |

### Configuration implementation
The Nginx configuration utilizes `proxy_pass` directives to bridge the gap between the public network and the local FastAPI Uvicorn instances. It also handles large request bodies (necessary for manuscript downloads) and sets appropriate headers (`X-Forwarded-For`, `X-Real-IP`) to ensure the FastAPI applications can resolve client identities correctly.

**Sources:**
* [DOCKER_DEPLOYMENT.md:35-38]()
* [DOCKER_DEPLOYMENT.md:111-112]()
* [.dockerignore:57-58]()

---

## Systemd Service Management

For non-containerized production deployments, NovelClaw provides three systemd unit files. These allow the system to treat each workspace as a persistent background service.

### Unit File Structure
Each service follows a standard template:
1.  **`novelclaw-portal.service`**: Manages the `apps/auth-portal` process on port 8010.
2.  **`novelclaw-multiagent.service`**: Manages the `apps/multiagent` process on port 8011.
3.  **`novelclaw.service`**: Manages the core `apps/novelclaw` process on port 8012.

### Lifecycle and Dependencies
The services are designed to start after the network is online. They are configured with `Restart=always` to ensure high availability if a Python process crashes due to memory limits or unhandled exceptions.

### Natural Language to Code Entity Space: Systemd Mapping

The following diagram maps the logical system services to their corresponding codebases and systemd entities.

Title: Systemd Service Mapping
```mermaid
graph TD
    subgraph "Systemd Layer"
        NP["novelclaw-portal.service"]
        NM["novelclaw-multiagent.service"]
        NC["novelclaw.service"]
    end

    subgraph "Code Entity Space"
        NP -->|ExecStart| AP_APP["apps/auth-portal/local_web_portal/app/main.py"]
        NM -->|ExecStart| MA_APP["apps/multiagent/local_web_portal/app/main.py"]
        NC -->|ExecStart| NC_APP["apps/novelclaw/local_web_portal/app/main.py"]
    end

    subgraph "Port Mapping"
        AP_APP --- P8010["Port 8010"]
        MA_APP --- P8011["Port 8011"]
        NC_APP --- P8012["Port 8012"]
    end
```

**Sources:**
* [.dockerignore:58-58]()
* [DOCKER_DEPLOYMENT.md:35-38]()

---

## Environment and Persistence Configuration

The `infra/env/` directory serves as a template repository for production environment variables. This structure ensures that sensitive keys (OpenAI/Anthropic API keys) are managed outside of the core application logic.

### Data Persistence Strategy
In production, data is persisted via SQLite databases and local filesystem directories. The infrastructure configuration ensures these paths are correctly mapped and have the necessary permissions.

| Service | Data Directory | Persistence Type |
| :--- | :--- | :--- |
| **Auth Portal** | `apps/auth-portal/local_web_portal/data` | User database (`app.db`) |
| **MultiAgent** | `apps/multiagent/local_web_portal/data` | Session and job data |
| **NovelClaw** | `apps/novelclaw/local_web_portal/data` | Project settings and configuration |
| **NovelClaw** | `apps/novelclaw/local_web_portal/runs` | Manuscript artifacts and `progress.log` |

### Infrastructure Data Flow

This diagram illustrates how a user request flows through the Nginx proxy, into the systemd-managed services, and finally interacts with the persisted data on the host machine.

Title: Production Request and Data Flow
```mermaid
sequenceDiagram
    participant User as "User Browser"
    participant Nginx as "Nginx (infra/nginx/)"
    participant Service as "Systemd Service (novelclaw.service)"
    participant Filesystem as "Host Filesystem (local_web_portal/runs/)"

    User->>Nginx: Request (Port 80)
    Nginx->>Service: Proxy Pass (Port 8012)
    Service->>Service: Execute Workflow (executor.py)
    Service->>Filesystem: Write progress.log
    Service->>Filesystem: Write chapter_*.txt
    Service-->>Nginx: HTTP Response
    Nginx-->>User: Render Dashboard
```

**Sources:**
* [DOCKER_DEPLOYMENT.md:73-80]()
* [DOCKER_DEPLOYMENT.md:90-95]()
* [.dockerignore:33-40]()

---

## Deployment Best Practices

When utilizing the `infra/` configurations for production, the following requirements must be met:

1.  **Permissions**: The user running the systemd services must have write access to the `data/` and `runs/` directories. This is typically achieved via `chmod -R 755` on the target directories.
2.  **Environment Sync**: Each service requires its own `.env` file. The `infra/env/` templates should be copied to the respective `apps/*/` directories.
3.  **Reverse Proxy Security**: In production, Nginx should be configured with SSL/TLS certificates (e.g., via Certbot) to secure the API keys transmitted between the client and the server.
4.  **Process Isolation**: While the services share a common environment structure, they run as independent processes, preventing a failure in the `multiagent` service from affecting the core `novelclaw` workspace.

**Sources:**
* [DOCKER_DEPLOYMENT.md:107-117]()
* [DOCKER_DEPLOYMENT.md:90-95]()
* [DOCKER_DEPLOYMENT.md:19-23]()

---

# Page: Data Persistence and File Artifacts

# Data Persistence and File Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- README.md
- apps/multiagent/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/main.py
- scripts/bootstrap-shared-venv.ps1

</details>



This page documents the filesystem layout and persistence strategies used by NovelClaw to manage runtime data, user sessions, and generation artifacts. The system uses a combination of relational databases (SQLite) for structured metadata and a hierarchical directory structure for heavy execution artifacts, logs, and human-in-the-loop IPC.

## Filesystem Layout Overview

NovelClaw organizes its data into three primary locations to ensure a clean separation between application state, execution artifacts, and system snapshots.

| Path | Description |
|:---|:---|
| `apps/novelclaw/local_web_portal/data/app.db` | The primary SQLite database for NovelClaw metadata. |
| `apps/novelclaw/local_web_portal/runs/<run_id>/` | Execution-specific artifacts, logs, and IPC files. |
| `state_snapshots/` | Directory for periodic or manual system state backups. |

Sources: [apps/novelclaw/local_web_portal/app/settings.py:51-51](), [.dockerignore:33-40]()

## SQLite Database Schema

The `app.db` file (and its equivalent in the MultiAgent service) stores the relational state of the application. The schema is managed via SQLAlchemy models.

### Key Entities
*   **User**: Stores identity and credentials. In the NovelClaw service, this is often synchronized from the Auth Portal via an internal bridge.
*   **GenerationJob**: Tracks the lifecycle of a writing task (e.g., `queued`, `running`, `completed`, `failed`). It links to the specific `run_id` used in the filesystem.
*   **IdeaCopilotSession**: Persists the multi-turn dialogue state of the refinement phase, including the serialized `state` blob.
*   **ApiCredential & ProviderConfig**: Stores encrypted LLM provider settings and keys.
*   **CapabilityPreference**: Stores user-defined overrides for which agent capabilities (e.g., `draft_chapter`, `enrich_world`) are enabled for a specific session.

Sources: [apps/novelclaw/local_web_portal/app/models.py:41-41](), [apps/novelclaw/local_web_portal/app/main.py:100-138]()

## Run Artifacts Structure

Every generation task creates a dedicated directory under `runs/<run_id>/`. This directory acts as the primary workspace for the `worker_process.py` or `job_runner.py`.

### Directory Contents

| File/Folder | Role | Description |
|:---|:---|:---|
| `status.json` | **Job Metadata** | Contains current status, timestamps, and error messages. |
| `worker.log` | **Technical Log** | Internal stdout/stderr from the worker process and agent logic. |
| `progress.log` | **Event Log** | Structured JSONL events (e.g., `chapter_outline_ready`) used for UI progress bars. |
| `output.txt` | **Raw Output** | The cumulative text generated during the run. |
| `chapters/` | **Artifact Storage** | Individual chapter files (e.g., `chapter_001.txt`) and their JSON metadata. |
| `cancel.flag` | **Control Signal** | If this file exists, the worker process terminates execution. |
| `claw_ask.json` | **Human-in-the-Loop** | Created by `OpenClawManager` when it needs user input/confirmation. |
| `claw_reply.json` | **Human-in-the-Loop** | Created by the web portal when the user submits a response to a "claw ask". |

### Data Flow: Human-in-the-Loop IPC
The following diagram illustrates how the filesystem acts as the bridge between the asynchronous worker process and the web interface.

**Filesystem IPC Bridge**
```mermaid
graph TD
    subgraph "Worker Process Space"
        Executor["CompositiveExecutor"]
        OCM["OpenClawManager"]
    end

    subgraph "Filesystem (Run Directory)"
        AskFile["claw_ask.json"]
        ReplyFile["claw_reply.json"]
        ProgressLog["progress.log"]
    end

    subgraph "Web Portal Space"
        Dashboard["Dashboard API"]
        UserUI["Client Browser"]
    end

    OCM -- "writes request" --> AskFile
    Dashboard -- "polls" --> AskFile
    Dashboard -- "renders" --> UserUI
    UserUI -- "submits response" --> Dashboard
    Dashboard -- "writes response" --> ReplyFile
    OCM -- "watches for" --> ReplyFile
    Executor -- "emits events" --> ProgressLog
    Dashboard -- "streams" --> ProgressLog
```
Sources: [apps/novelclaw/local_web_portal/app/main.py:57-79](), [apps/novelclaw/local_web_portal/app/job_runner.py:40-40]()

## GitHub-Safe Bundle Strategy

NovelClaw implements a "GitHub-Safe" strategy to prevent accidental leakage of secrets (API keys, database files, and session logs) while maintaining ease of deployment.

### Security Mechanisms
1.  **Encryption**: API keys are encrypted using the `Fernet` symmetric encryption algorithm before being stored in `app.db`. The `SESSION_SECRET` is used as the key.
2.  **Environment Isolation**: Sensitive configurations are kept in `.env` files. The repository only includes `*.env.example` templates.
3.  **Strict Ignoring**: The `.dockerignore` and `.gitignore` files explicitly exclude the `data/`, `runs/`, and `state_snapshots/` directories, as well as any `.db` or `.log` files.
4.  **Shared Venv**: A bootstrapping script (`bootstrap-shared-venv.ps1`) sets up a shared virtual environment outside of the source tree to keep the workspace clean of local library artifacts.

**Security Association Diagram**
```mermaid
graph LR
    subgraph "Code Entity Space"
        SEC["security.py"]
        CFG["config.py"]
        MAIN["main.py"]
    end

    subgraph "Persistence Space"
        ENV[".env files"]
        DB["app.db (Encrypted Columns)"]
        RUNS["runs/ (Ignored)"]
    end

    CFG -- "reads" --> ENV
    SEC -- "encrypts/decrypts" --> DB
    MAIN -- "writes logs to" --> RUNS
    
    ENV -. "Excluded by" .-> GIT[".gitignore"]
    DB -. "Excluded by" .-> GIT
    RUNS -. "Excluded by" .-> GIT
```
Sources: [apps/novelclaw/local_web_portal/app/security.py:50-50](), [.dockerignore:33-44](), [scripts/bootstrap-shared-venv.ps1:1-45]()

## Startup Recovery and Stall Detection

Upon service startup, NovelClaw performs a cleanup of the persistence layer to handle jobs that were interrupted by a system crash or restart.

*   **Running Jobs**: Any job marked as `running` in the database with an `updated_at` timestamp older than the `startup_recovery_seconds` threshold is transitioned to `failed`.
*   **Queued Jobs**: Jobs that have sat in the queue longer than `stale_queued_seconds` are also marked as `failed`.
*   **Heartbeats**: Active workers update the `updated_at` field in `GenerationJob` periodically. If this heartbeat stops, the system identifies the job as stale.

Sources: [apps/multiagent/local_web_portal/app/main.py:99-138]()

---

# Page: Glossary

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