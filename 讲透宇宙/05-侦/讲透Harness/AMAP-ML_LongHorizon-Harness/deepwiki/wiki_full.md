# Page: LongHorizon-Harness Overview

# LongHorizon-Harness Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/harness_perf.png](assets/harness_perf.png)
- [assets/mea_main.png](assets/mea_main.png)

</details>



LongHorizon-Harness is an execution, state-management, and result-verification system designed for **long-horizon tasks** [README.md:35-36](). It allows AI agents to operate autonomously in real computer environments—spanning both desktop applications (GUI) and command-line interfaces (CLI)—for extended periods while maintaining a verifiable task state [README.md:7-9]().

The project is designed to sit on top of existing agent backends like **Claude Code**, **Codex**, and **OpenClaw**, coordinating their actions to prevent "state drift" and ensure that complex goals are carried through to completion [README.md:31-36]().

## Key Design Philosophy: Role-Based Orchestration

The core innovation of LongHorizon-Harness is the separation of planning, execution, and verification into three distinct roles [README.md:43-45](). This design ensures that a single growing context window is not responsible for all aspects of a task, which reduces errors in long-running sessions.

| Role | Responsibility |
| :--- | :--- |
| 🧭 **Manager** | Maintains the original goal, verified progress, and determines the next step [README.md:49](). |
| ⚡ **Executor** | Focuses on a single defined sub-task with a fresh context each round [README.md:50](). |
| 🔍 **Auditor** | Independently inspects the environment (files, logs, screenshots) to verify progress [README.md:51](). |

Only results that pass the **Auditor's** independent verification are committed to the persistent task state [README.md:53]().

### Sources:
- [README.md:7-9]()
- [README.md:31-36]()
- [README.md:43-53]()

---

## System Architecture and Code Mapping

The following diagram bridges the high-level "Natural Language Space" of the harness roles to the "Code Entity Space" where these roles are implemented.

### Role to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Roles"
        ManagerRole["Manager"]
        ExecutorRole["Executor"]
        AuditorRole["Auditor"]
    end

    subgraph "Code Entity Space (src/lh_harness/)"
        ManagerClass["Manager (manager.py)"]
        RolePrompts["role_prompts.py"]
        AgentAdapter["AgentAdapter (adapters/base.py)"]
        AuditReport["AuditReport (types.py)"]
    end

    ManagerRole -->|Uses| RolePrompts
    ManagerRole -->|Implemented in| ManagerClass
    ExecutorRole -->|Uses| AgentAdapter
    AuditorRole -->|Generates| AuditReport
    ManagerClass -->|Orchestrates| ExecutorRole
    ManagerClass -->|Validates with| AuditorRole
```
**Sources:**
- [README.md:47-52]()
- [src/lh_harness/manager.py]() (Conceptual)
- [src/lh_harness/role_prompts.py]() (Conceptual)
- [src/lh_harness/adapters/base.py]() (Conceptual)
- [src/lh_harness/types.py]() (Conceptual)

---

## Major Subsystems

The harness is composed of several modular subsystems that handle everything from agent communication to environment isolation.

### 1. Orchestration Loop (MEA)
The harness operates on a **Manage-Execute-Audit (MEA)** cycle. The `Manager` determines the next step, an `Executor` (CLI or GUI) performs the action, and an `Auditor` verifies the outcome. For a deep dive into this lifecycle, see [The MEA Orchestration Loop](#2.1).

### 2. Agent Adapters
The harness is backend-agnostic. It communicates with different AI agents via the `AgentAdapter` protocol. Supported backends include Claude Code, Codex, and OpenClaw [README.md:84-95](). For details on specific adapters, see [Agent Adapters](#3).

### 3. Execution Environments
Agents can run in various environments, including local machines, remote servers via SSH, or isolated Docker containers [README.md:93](). For configuration details, see [Execution Environments](#4).

### 4. Human-in-the-Loop Dashboard
A web-based dashboard provides live monitoring of the MEA loop and allows humans to intervene when the agent is stuck or requires approval [README.md:183-190](). For usage, see [Dashboard and Human-in-the-Loop](#5).

### 5. Evaluation Suites
The project includes specialized harnesses for benchmarks like **WeaveBench** and **OSWorld-V2** to measure performance on long-horizon tasks [README.md:99-104](). See [Evaluation Suites](#6) for more information.

### Subsystem Interaction Diagram
```mermaid
graph LR
    subgraph "User Interface"
        CLI["lh-harness CLI"]
        Dash["Dashboard (dashboard/server.py)"]
    end

    subgraph "Core Logic"
        MEA["Manager (manager.py)"]
        State["Task State (types.py)"]
    end

    subgraph "External"
        Adapter["AgentAdapter (adapters/)"]
        Env["Environment (environment/)"]
    end

    CLI --> MEA
    Dash <--> State
    MEA --> State
    MEA --> Adapter
    Adapter --> Env
```
**Sources:**
- [README.md:84-95]()
- [README.md:183-190]()
- [src/lh_harness/manager.py]() (Conceptual)
- [src/lh_harness/dashboard/server.py]() (Conceptual)

---

## Next Steps

To begin using or developing for LongHorizon-Harness, refer to the following child pages:

*   **[Getting Started](#1.1)**: Installation and running your first task.
*   **[CLI Reference](#1.2)**: Detailed guide to `lh-harness` commands and flags.
*   **[Core Architecture](#2)**: Deep dive into the MEA loop and role-based prompts.
*   **[Agent Adapters](#3)**: How to connect different agent backends.
*   **[Execution Environments](#4)**: Configuring Local, SSH, and Docker backends.
*   **[Dashboard and Human-in-the-Loop](#5)**: Monitoring and manual intervention.
*   **[Evaluation Suites](#6)**: Running WeaveBench and OSWorld-V2 benchmarks.
*   **[Infrastructure and Release](#7)**: CI/CD and development environment setup.
*   **[Glossary](#8)**: Definitions for project-specific terminology.

### Sources:
- [README.md:24]()
- [README.md:166-188]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/quickstart.gif](assets/quickstart.gif)

</details>



LongHorizon-Harness is a state-management and orchestration system designed to help LLM agents complete complex, long-horizon tasks across GUI and CLI environments without state drift. It functions as a wrapper around existing agent backends like Claude Code, Codex, and OpenClaw, enforcing a structured Manage-Execute-Audit (MEA) loop.

## Installation and Prerequisites

The harness requires **Python 3.10 or higher** [README.md:20-20](). It is recommended to use a tool like `uv` for isolated installation, though standard `pip` is supported.

### Core Installation
```bash
# Recommended installation via uv
uv tool install lh-harness

# Standard pip installation
pip install lh-harness
```
[README.md:170-172](), [README.md:209-213]()

### Environment Prerequisites
To perform actual work, the harness requires at least one supported agent backend and an execution environment:
1.  **Agent Backends**: Ensure you have access to `claude` (Claude Code), `codex`, or `openclaw` [README.md:174-174]().
2.  **Execution Targets**: The harness can execute tasks on the `local` machine, via `ssh://`, or inside a `docker://` container [README.md:93-93]().
3.  **GUI Tasks**: If your task requires desktop interaction, you must provide a compatible computer-use MCP server via the `--mcp-config` flag [README.md:74-78]().

## Running Your First Task

The primary entry point is the `lh-harness run` command. You can provide a task description directly as a string or reference a file using the `@` prefix.

### Basic CLI Commands
| Command | Description |
| :--- | :--- |
| `lh-harness run --task "Summarize this folder"` | Runs a simple text-based task on the local machine. |
| `lh-harness run --task @task.md --dashboard` | Loads task from `task.md` and starts the web dashboard. |
| `lh-harness run --agent claude_code --env docker://my-container` | Runs the task using Claude Code inside a Docker container. |

[README.md:179-188](), [README.md:222-230]()

### The Orchestration Lifecycle
When you execute `lh-harness run`, the system initiates the **MEA (Manage-Execute-Audit)** loop. This process separates planning from action to prevent the "growing context" problem where an agent loses track of the original goal.

**The MEA Loop Data Flow**
```mermaid
graph TD
    subgraph "Orchestration Loop (manager.py)"
        M["Manager Role"] -- "Determines Next Step" --> E["Executor Role"]
        E -- "Performs Actions (CLI/GUI)" --> A["Auditor Role"]
        A -- "Verifies Evidence" --> M
    end

    subgraph "Code Entities"
        M_Class["Manager (role_prompts.py)"]
        E_Class["Executor (role_prompts.py)"]
        A_Class["Auditor (role_prompts.py)"]
        H_Config["HarnessConfig (types.py)"]
    end

    M -.-> M_Class
    E -.-> E_Class
    A -.-> A_Class
```
Sources: [README.md:47-53](), [README.zh-CN.md:47-53]()

## Understanding the Run Directory

Every execution of `lh-harness run` generates a unique `<run-id>` (usually a timestamped string) and stores all artifacts in the `runs/` directory [README.md:195-195](). This directory is excluded from version control by default [.gitignore:21-21]().

### Layout of `runs/<run-id>/`

| Path | Description |
| :--- | :--- |
| `workspace/` | The actual environment where the agent works. Contains files created or modified during the task [README.md:203-203](). |
| `logs/` | Contains the event stream and detailed logs of agent interactions [README.md:200-200](). |
| `state.json` | The persistent task state, including verified progress and remaining work [README.md:199-199](). |
| `audit_reports/` | Individual reports from the Auditor role for every round, containing evidence of completion [README.md:201-201](). |
| `trajectories/` | Full input/output history for the Manager, Executor, and Auditor roles [README.md:202-202](). |
| `final_report.json` | The validated result of the task after completion [README.md:204-204](). |

### Run Directory Mapping
The following diagram bridges the logical "Run Result" to the physical file system entities managed by the harness.

```mermaid
graph LR
    subgraph "Logical Run Result"
        Progress["Verified Progress"]
        Evidence["Audit Evidence"]
        Output["Workspace Artifacts"]
    end

    subgraph "File System (runs/<run-id>/)"
        StateFile["state.json"]
        AuditDir["audit_reports/"]
        WorkDir["workspace/"]
        LogFile["logs/event_stream.jsonl"]
    end

    Progress --> StateFile
    Evidence --> AuditDir
    Output --> WorkDir
    LogFile -- "Captures" --> LogicalRun["Harness Execution"]
```
Sources: [README.md:197-205](), [README.zh-CN.md:197-205]()

## The Dashboard
By using the `--dashboard` flag, you start a local web server (defaulting to `http://localhost:8000`) that provides real-time visibility into the agent's thoughts and actions [README.md:186-189]().

The dashboard allows you to:
*   **Monitor Rounds**: See exactly what the Manager planned and what the Auditor verified.
*   **Human-in-the-Loop**: Approve or reject steps if the agent becomes "blocked" or "needs input" [README.md:189-191]().
*   **Debug Failures**: View raw trajectories and console output to understand why a task failed to pass audit.

To view previous runs without starting a new task, use:
```bash
lh-harness dashboard --runs-root ./runs
```
[README.zh-CN.md:219-219]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



The `lh-harness` command-line interface is the primary entry point for orchestrating long-horizon tasks. It manages the lifecycle of the Manage-Execute-Audit (MEA) loop, handles environment configuration, and provides real-time monitoring via a web dashboard.

## The `run` Subcommand

The `run` subcommand initializes a new task execution. It configures the three core roles—**Manager**, **Executor**, and **Auditor**—and establishes the connection to the execution environment.

### Core Configuration
| Flag | Description | Default |
| :--- | :--- | :--- |
| `--task` | The task description string or a path to a file prefixed with `@` (e.g., `--task @my_task.md`). | Required |
| `--env` | The execution environment URL. Supports `local`, `ssh://user@host:port`, or `docker://container_name`. | `local` |
| `--agent` | The default agent adapter for all roles (`claude_code`, `codex`, or `openclaw`). | `claude_code` |
| `--max-rounds` | The maximum number of MEA rounds to execute before stopping. | `30` |
| `--dashboard` | If set, automatically starts the monitoring dashboard server. | `False` |

### Role-Specific Overrides
You can assign different agents to specific roles to optimize for cost or performance.
*   `--manager-agent`: Overrides the agent for the Manager role.
*   `--executor-agent`: Overrides the agent for the Executor role.
*   `--auditor-agent`: Overrides the agent for the Auditor role.

### Budget and Constraint Flags
The harness enforces budgets at the episode level to prevent runaway costs or infinite loops.
*   `--max-turns`: Maximum turns allowed within a single agent's execution episode [src/lh_harness/adapters/base.py:16-18]().
*   `--timeout`: Maximum time (seconds) for an agent's episode [src/lh_harness/adapters/base.py:16-18]().

### Claude Code Specific Flags
When using the `claude_code` adapter, additional flags control Model Context Protocol (MCP) integration:
*   `--mcp-config`: Path to an MCP settings JSON file [src/lh_harness/adapters/claude_code.py:38-40]().
*   `--mcp-add-dir`: Directories to allow Claude Code to access [src/lh_harness/adapters/claude_code.py:41-43]().

**Sources:** [src/lh_harness/main.py:12-85](), [src/lh_harness/adapters/base.py:11-25](), [src/lh_harness/adapters/claude_code.py:30-55]()

---

## The `dashboard` Subcommand

The `dashboard` subcommand starts a standalone web server to browse and inspect previous or ongoing runs.

```bash
lh-harness dashboard --runs-root ./runs --port 8000
```

| Flag | Description | Default |
| :--- | :--- | :--- |
| `--runs-root` | Directory containing the `run-<timestamp>` folders. | `./runs` |
| `--host` | Host address to bind the server to. | `127.0.0.1` |
| `--port` | Port to run the dashboard on. | `8000` |

**Sources:** [src/lh_harness/main.py:88-105](), [src/lh_harness/dashboard/server.py:164-185]()

---

## Environment Variable Overrides

The harness supports several environment variables to provide defaults or sensitive configuration without exposing them in the CLI history.

| Variable | Description |
| :--- | :--- |
| `LH_HARNESS_CLAUDECODE_MCP_CONFIG` | Default path for the Claude Code MCP configuration file. |
| `LH_HARNESS_CLAUDECODE_ADD_DIRS` | Default directories to add to the Claude Code environment. |
| `ANTHROPIC_API_KEY` | Used by Claude Code for authentication. |
| `CODEX_API_KEY` | Used by the Codex adapter. |

**Sources:** [src/lh_harness/adapters/claude_code.py:46-52](), [README.md:70-82]()

---

## Data Flow and Implementation

The CLI parses arguments into a `HarnessConfig` dataclass [src/lh_harness/types.py:72-83](), which is then passed to the `Manager` class [src/lh_harness/manager.py:48-55]().

### Execution Lifecycle Diagram
This diagram illustrates how CLI flags translate into the internal `Manager` orchestration loop and how the `AgentAdapter` handles the execution.

**Title: CLI to Execution Engine Mapping**
```mermaid
graph TD
    subgraph "CLI Entry Point [main.py]"
        A["lh-harness run"] --> B["ArgumentParser"]
        B --> C["HarnessConfig [types.py]"]
    end

    subgraph "Orchestration [manager.py]"
        C --> D["Manager.run_task()"]
        D --> E["Manage-Execute-Audit Loop"]
        E --> F["_run_round()"]
    end

    subgraph "Agent Execution [adapters/]"
        F --> G["AgentAdapter.run_episode()"]
        G --> H["CommandAgentAdapter [base.py]"]
        H --> I["Subprocess Execution"]
    end

    subgraph "Environment [environment/]"
        I --> J["Environment.exec()"]
        J --> K["Local / SSH / Docker"]
    end

    C -.->|"role_agent_overrides"| G
    C -.->|"env (URL)"| K
```
**Sources:** [src/lh_harness/main.py:45-120](), [src/lh_harness/manager.py:58-105](), [src/lh_harness/adapters/base.py:55-80](), [src/lh_harness/environment/base.py:15-35]()

### Dashboard State Synchronization
The dashboard operates by polling the filesystem for updates written by the `Manager`.

**Title: Dashboard Data Retrieval**
```mermaid
graph LR
    subgraph "Harness Process"
        M["Manager [manager.py]"] -->|"writes logs/events"| FS[("./runs/run-ID/")]
    end

    subgraph "Dashboard Process [server.py]"
        S["DashboardServer"] -->|"GET /api/state"| DS["DashboardState [state.py]"]
        DS -->|"reads"| FS
        DS -->|"snapshot()"| JSON["State JSON"]
    end

    subgraph "Browser"
        UI["React UI"] -->|"Polls"| S
    end
```
**Sources:** [src/lh_harness/dashboard/server.py:50-90](), [src/lh_harness/dashboard/state.py:35-120](), [src/lh_harness/manager.py:110-140]()

## Key Implementation Details

### Secret Redaction
The CLI ensures that sensitive information like API keys is not leaked into the logs. The `CommandAgentAdapter` uses a `redact_secrets` method to mask strings defined in environment variables before they are written to the `tee_path` or trajectory logs [src/lh_harness/adapters/base.py:116-125]().

### Signal Handling
The harness monitors the output of agent processes for specific "crash patterns" (e.g., `AGENT_EXIT`, `Traceback`, `Connection error`). These are defined in `runtime_signals.py` and used to trigger failures or retries in the MEA loop [src/lh_harness/runtime_signals.py:1-15]().

**Sources:** [src/lh_harness/adapters/base.py:110-130](), [src/lh_harness/runtime_signals.py:1-20]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/mea_main.png](assets/mea_main.png)

</details>



The LongHorizon-Harness is designed to facilitate autonomous agent operations in complex, real-world computer environments over extended periods. To prevent the "state drift" and context pollution common in long-running LLM tasks, the harness employs a **Manage-Execute-Audit (MEA)** orchestration loop. This architecture separates high-level planning from specific tool execution and independent verification.

## The MEA Loop

The core of the harness is a round-based lifecycle managed by the `Manager` class. Each round consists of three distinct phases that isolate responsibilities and ensure that only verified progress is persisted.

### 1. Manage Phase
The **Manager** acts as the "brain" and memory of the system. It receives the global task goal, the history of verified progress, and the current environment state. It then decides the next immediate objective and selects the appropriate role (GUI Executor or CLI Executor) to perform it.

### 2. Execute Phase
The **Executor** (either `GUIExecutor` or `CLIExecutor`) receives a narrow, specific instruction from the Manager. It operates with a fresh context to avoid interference from previous rounds. The Executor interacts with the environment (Local, SSH, or Docker) using an `AgentAdapter`.

### 3. Audit Phase
The **Auditor** independently inspects the environment to verify if the Executor's claimed progress is real. It checks file contents, process logs, or UI states. The Manager only updates the "Verified Progress" state if the Auditor provides a positive report.

```mermaid
graph TD
    subgraph "Orchestration Loop (manager.py)"
        M["🧭 Manager Agent"] -- "RoleNextStep" --> E["⚡ Executor (GUI/CLI)"]
        E -- "Execution Result" --> A["🔍 Auditor Agent"]
        A -- "AuditReport" --> M
    end

    subgraph "Environment Interaction"
        E -- "exec / screenshot" --> ENV["🖥️ Target Environment"]
        A -- "read / verify" --> ENV
    end

    subgraph "Persistence"
        M -- "Save State" --> DB["📂 Task State (JSONL)"]
    end

    style M stroke-width:2px
    style E stroke-width:2px
    style A stroke-width:2px
```

**Sources:**
- `src/lh_harness/manager.py:28-60` (Manager loop definition)
- `src/lh_harness/types.py:101-140` (Data structures for steps and reports)
- `README.md:43-54` (Three roles overview)

---

## System Components

The harness is composed of several specialized modules in `src/lh_harness/` that handle specific aspects of the lifecycle.

| Module | Responsibility | Key Entities |
| :--- | :--- | :--- |
| `manager.py` | Orchestrates the MEA loop and state transitions. | `Manager`, `_GateContext` |
| `role_prompts.py` | Defines system instructions and output schemas for all roles. | `MANAGER_SYSTEM_PROMPT`, `EXECUTOR_PROMPT` |
| `types.py` | Core data structures and type definitions. | `ManagedRound`, `EpisodeResult`, `AuditReport` |
| `auditor_agent.py` | Logic for parsing and validating auditor feedback. | `AuditorAgent`, `parse_audit_report` |
| `runtime_signals.py` | Monitors execution for crashes or specific patterns. | `CRASH_PATTERNS`, `SecretRedactor` |

For a deep dive into the round-by-round lifecycle and validation logic, see **[The MEA Orchestration Loop](#2.1)**.

**Sources:**
- `src/lh_harness/manager.py:1-20`
- `src/lh_harness/role_prompts.py:1-50`
- `src/lh_harness/types.py:1-50`

---

## State Persistence and Data Flow

The harness maintains a strict separation between the "Natural Language Space" (agent reasoning) and the "Code Entity Space" (structured data used for orchestration).

```mermaid
graph LR
    subgraph "Natural Language Space (role_prompts.py)"
        direction TB
        P1["下一步: GUI任务"]
        P2["当前任务状态"]
        P3["依赖判断"]
    end

    subgraph "Code Entity Space (types.py & manager.py)"
        direction TB
        C1["RoleNextStep (Enum)"]
        C2["ManagedRound (Dataclass)"]
        C3["AuditReport (Dataclass)"]
    end

    P1 -.-> C1
    P2 -.-> C2
    P3 -.-> C3
```

- **Task State:** The `Manager` maintains the `ManagedRound` history, which includes the instructions given, the actions taken, and the auditor's findings. This is saved to `episodes.jsonl` in the run directory.
- **Role Prompts:** The system uses structured Chinese prompts to ensure high-fidelity reasoning from models like Claude 3.5 Sonnet. For details on these instructions, see **[Role Prompts and Task State](#2.2)**.
- **Data Types:** All internal communication is strictly typed using Python dataclasses to prevent parsing errors during long-horizon tasks. For a full reference, see **[Data Types and Audit Reports](#2.3)**.

**Sources:**
- `src/lh_harness/role_prompts.py:54-120` (Prompt structure)
- `src/lh_harness/types.py:143-180` (ManagedRound and history tracking)

---

## Safety and Monitoring

The harness includes infrastructure to handle the risks of long-horizon execution:
- **Crash Detection:** `runtime_signals.py` monitors for agent exits or connection errors to trigger automatic retries or human intervention.
- **Secret Redaction:** The `cli_agent.py` uses logic from `runtime_signals.py` to mask API keys and sensitive tokens before they are written to public logs.
- **Human-in-the-Loop:** When a task is "blocked" or requires clarification, the harness can pause and request input via the Dashboard.

For details on signal handling and security, see **[Runtime Signals and Secret Redaction](#2.4)**.

**Sources:**
- `src/lh_harness/runtime_signals.py:10-45` (Crash patterns and redaction)
- `src/lh_harness/adapters/cli_agent.py:80-100` (Redaction call site)

---

# Page: The MEA Orchestration Loop

# The MEA Orchestration Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/mea_main.png](assets/mea_main.png)

</details>



The **Manage-Execute-Audit (MEA)** loop is the central orchestration logic of the LongHorizon-Harness. It provides a structured, multi-role framework to prevent state drift and ensure verifiable progress during long-horizon autonomous tasks. By separating planning, execution, and verification into distinct roles, the harness ensures that only verified results enter the persistent task state.

## Loop Architecture Overview

The orchestration loop is primarily implemented in `src/lh_harness/manager.py`. It coordinates three primary roles:
1.  **Manager**: Maintains the global task state, identifies dependencies, and plans the next step.
2.  **Executor**: Performs the actual work in the environment (CLI or GUI).
3.  **Auditor**: Independently verifies the work performed by the Executor.

### Data Flow and Role Transitions

The loop operates in rounds. Each round transitions through a series of states represented by the `_GateContext` dataclass, which tracks the current round's artifacts, role outputs, and audit results.

```mermaid
graph TD
    Start["Start Episode"] --> M["Manager (🧭)"]
    M -->|"RoleNextStep: GUI/CLI Task"| E["Executor (⚡)"]
    E -->|"Trajectory & Artifacts"| A["Auditor (🔍)"]
    A -->|"AuditReport (Pass/Fail)"| V{"Verified?"}
    V -->|No| M
    V -->|Yes| P["Update Persistent State"]
    P --> M
    M -->|"RoleNextStep: Complete"| End["End Episode"]

    subgraph "manager.py: run_episode"
        M
        E
        A
        V
        P
    end
```
**Sources:** `[src/lh_harness/manager.py:126-267]()`, `[src/lh_harness/manager.py:46-56]()`

---

## The Orchestration Logic

### The `_GateContext` Dataclass
The `_GateContext` is an internal container used during a single round to pass data between the manager, executors, and the dashboard hooks.

| Field | Description |
| :--- | :--- |
| `round_idx` | The current round number. |
| `manager_output` | The `RoleNextStep` parsed from the Manager's response. |
| `executor_output` | The result from the CLI or GUI agent (logs, trajectory). |
| `audit_report` | The structured report from the Auditor. |
| `error` | Any exception encountered during the round. |

**Sources:** `[src/lh_harness/manager.py:46-56]()`

### Manager Planning
At the start of each round, the Manager receives the current `task_state`, which includes the original goal, verified progress, and the history of previous audit reports. The Manager must output a structured response containing:
*   **当前任务状态 (Current Task Status)**: A summary of what has been achieved.
*   **下一步 (Next Step)**: A specific instruction categorized as `GUI任务`, `CLI任务`, `完成` (Complete), `阻塞` (Blocked), or `请示用户` (Ask User).

**Sources:** `[src/lh_harness/manager.py:151-170]()`, `[src/lh_harness/role_prompts.py:35-56]()`

### Executor Routing
The `Manager` routes the task to the appropriate `AgentAdapter` based on the Manager's `下一步` classification:
*   **GUI Tasks**: Handled by the `gui_agent`.
*   **CLI Tasks**: Handled by the `cli_agent`.

The `Manager` class manages these transitions in the `run_episode` loop, ensuring that the environment (Local, Docker, or SSH) is prepared for the specific agent type.

**Sources:** `[src/lh_harness/manager.py:180-211]()`

---

## The Auditor and Format Repair

A critical component of the loop is the **Auditor**, which prevents "hallucinated progress." The Auditor is provided with the Executor's trajectory and the Manager's instructions to verify if the work was actually completed in the real environment.

### Completion Validation
A task is only considered finished if:
1.  The Manager returns `下一步: 完成`.
2.  The Auditor provides a "Clean" report (status: Pass).

If the Auditor finds discrepancies, the Manager is forced to plan a rework round.

### Format Repair Mechanism
The Auditor is instructed to provide a structured report with specific control lines (e.g., `状态: 通过/失败`). If the Auditor's output is malformed, the `AuditorAgent` uses a regex-based parsing and repair logic to extract the `AuditReport` dataclass.

```mermaid
sequenceDiagram
    participant M as Manager
    participant E as Executor
    participant A as Auditor
    participant R as AuditorAgent (Repair)

    M->>E: Assign Task
    E->>A: Provide Trajectory
    A->>R: Raw Text Output
    Note over R: Parse status & evidence<br/>[src/lh_harness/auditor_agent.py:48-75]
    R->>M: Structured AuditReport
```
**Sources:** `[src/lh_harness/auditor_agent.py:11-40]()`, `[src/lh_harness/manager.py:220-238]()`

---

## Final Report and Schema

At the conclusion of the episode, the `Manager` generates an `EpisodeResult`. This object contains the entire history of the run, allowing for deep inspection of the long-horizon trajectory.

### EpisodeResult Schema
The final result (serialized to `result.json`) includes:
*   **rounds**: A list of `ManagedRound` objects, each containing the Manager's plan, the Executor's actions, and the Auditor's verdict.
*   **final_report**: The final summary produced by the Manager upon completion.
*   **exit_status**: Whether the task was `completed`, `max_rounds_reached`, or `error`.
*   **budget_consumed**: Total tokens and time used across all roles.

**Sources:** `[src/lh_harness/types.py:108-124]()`, `[src/lh_harness/manager.py:288-305]()`

---

## Implementation Details: `manager.py`

| Function | Role |
| :--- | :--- |
| `run_episode` | The main `async` loop that iterates until completion or budget exhaustion. |
| `_run_manager_round` | Handles the Manager's prompt generation and response parsing. |
| `_run_executor_round` | Selects the CLI or GUI adapter and executes the task. |
| `_run_auditor_round` | Invokes the Auditor to verify the Executor's work. |

**Sources:** `[src/lh_harness/manager.py:126-149]()`, `[src/lh_harness/manager.py:308-340]()`

---

# Page: Role Prompts and Task State

# Role Prompts and Task State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



The `role_prompts.py` module defines the core intelligence and structured communication protocol of the LongHorizon-Harness. It contains the system instructions for the three primary roles—**Manager**, **Executor**, and **Auditor**—and defines the state-tracking format used to prevent context drift over long-duration tasks.

## Role System Instructions

The harness uses a role-separation strategy where each role has a distinct responsibility defined in Chinese to ensure high instruction-following performance with supported models.

### 1. The Manager (项目经理)
The Manager is the "brain" of the operation. It maintains the global task state and determines the next atomic step. It does not execute actions directly but routes work to specialized Executors.

*   **Key Responsibility**: Maintain the original goal, verified progress, and decide the next step [src/lh_harness/role_prompts.py:34-37]().
*   **Decision Logic**: It must evaluate the current state and the previous Audit Report to decide if the task is `完成` (Complete), `阻塞` (Blocked), or needs a `GUI任务` (GUI Task) or `CLI任务` (CLI Task) [src/lh_harness/role_prompts.py:53-58]().

### 2. The Executor (执行者)
Executors are divided into GUI and CLI roles. They operate with a fresh context each round to prevent the accumulation of irrelevant history.

*   **GUI Executor**: Focuses on desktop interaction (browser, apps, UI) [src/lh_harness/role_prompts.py:126-129]().
*   **CLI Executor**: Focuses on terminal-based work (coding, scripts, system config) [src/lh_harness/role_prompts.py:155-158]().

### 3. The Auditor (独立验收员)
The Auditor provides independent verification of the Executor's work. It is forbidden from trusting the Executor's claims; it must verify results through environmental evidence (files, logs, screenshots) [src/lh_harness/role_prompts.py:186-191]().

| Role | Instruction Variable | Purpose |
| :--- | :--- | :--- |
| **Manager** | `MANAGER_SYSTEM_PROMPT` | Orchestrates the MEA loop and manages state. |
| **GUI Executor** | `GUI_EXECUTOR_SYSTEM_PROMPT` | Instructions for UI-based task execution. |
| **CLI Executor** | `CLI_EXECUTOR_SYSTEM_PROMPT` | Instructions for terminal-based task execution. |
| **GUI Auditor** | `GUI_AUDITOR_SYSTEM_PROMPT` | Verification via visual and UI inspection. |
| **CLI Auditor** | `CLI_AUDITOR_SYSTEM_PROMPT` | Verification via file system and command output. |

**Sources:** [src/lh_harness/role_prompts.py:32-231]()

---

## Structured Task State

The Manager maintains a structured state block that is passed between rounds. This ensures that even if an agent's context is refreshed, the "source of truth" regarding progress remains intact.

### State Components
The state is formatted using specific headers that the Manager must update in every response [src/lh_harness/role_prompts.py:64-77]():

1.  **当前任务状态 (Current Task State)**: A summary of what has been achieved so far.
2.  **依赖判断 (Dependency Judgment)**: An analysis of what prerequisites are met or missing.
3.  **下一步 (Next Step)**: A specific directive chosen from a fixed set of types:
    *   `GUI任务`: Route to GUI Executor.
    *   `CLI任务`: Route to CLI Executor.
    *   `完成`: Task successfully finished.
    *   `阻塞`: Task cannot proceed due to environment/tool issues.
    *   `请示用户`: Human intervention required.

### Data Flow: From Prompt to Action
The following diagram illustrates how the `MANAGER_SYSTEM_PROMPT` drives the selection of the next agent role based on the structured state.

**Manager Decision and Routing Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        MP["MANAGER_SYSTEM_PROMPT"]
        State["Structured Task State"]
    end

    subgraph "Code Entity Space"
        M["manager.py: ManagerRole"]
        RS["types.py: RoleNextStep"]
        GE["adapters/base.py: GUI Executor"]
        CE["adapters/base.py: CLI Executor"]
    end

    MP --> M
    State --> M
    M -- "Parses '下一步'" --> RS
    RS -- "GUI任务" --> GE
    RS -- "CLI任务" --> CE
    RS -- "完成/阻塞" --> Exit["Task End"]
```
**Sources:** [src/lh_harness/role_prompts.py:53-77](), [src/lh_harness/manager.py:180-210](), [src/lh_harness/types.py:100-115]()

---

## Prompt Building Helper Functions

The module provides utility functions to assemble the final prompts sent to the LLM by combining system instructions, task history, and current environmental context.

### Key Functions

*   **`build_manager_prompt(...)`**: Constructs the Manager's input. It injects the `MANAGER_SYSTEM_PROMPT`, the original task description, the cumulative state, and the latest `AuditReport` [src/lh_harness/role_prompts.py:234-260]().
*   **`build_executor_prompt(...)`**: Prepares the Executor's instructions. It includes the specific sub-task assigned by the Manager and any relevant background from the state [src/lh_harness/role_prompts.py:263-275]().
*   **`build_auditor_prompt(...)`**: Sets up the Auditor. It provides the Auditor with the original sub-task and the Executor's trajectory, then demands an independent verification report [src/lh_harness/role_prompts.py:278-295]().

### Prompt Assembly Architecture
This diagram shows how `role_prompts.py` functions bridge the configuration data and the actual agent execution.

**Prompt Construction Flow**
```mermaid
graph LR
    subgraph "Input Data"
        Task["Task Goal"]
        Report["AuditReport"]
        State["Task State"]
    end

    subgraph "role_prompts.py Helpers"
        BMP["build_manager_prompt()"]
        BEP["build_executor_prompt()"]
        BAP["build_auditor_prompt()"]
    end

    subgraph "Agent Execution"
        AA["AgentAdapter.run_episode()"]
    end

    Task & Report & State --> BMP
    BMP --> AA
    AA -- "Manager Output" --> BEP
    BEP --> AA
    AA -- "Executor Trajectory" --> BAP
    BAP --> AA
```
**Sources:** [src/lh_harness/role_prompts.py:234-295](), [src/lh_harness/adapters/base.py:25-40]()

---

## Output Format Constraints

To ensure the harness can parse agent responses programmatically, `role_prompts.py` defines strict output formats for each role.

| Role | Required Format Elements | Code Reference |
| :--- | :--- | :--- |
| **Manager** | Must include `下一步: [Type]` and updated state sections. | [src/lh_harness/role_prompts.py:53-77]() |
| **Auditor** | Must include `结论: [通过/不通过]` (Conclusion: Pass/Fail). | [src/lh_harness/role_prompts.py:215-225]() |
| **Executor** | Native agent output (e.g., Claude Code commands). | [src/lh_harness/role_prompts.py:126-160]() |

The Auditor's output is particularly critical; if the conclusion is `不通过` (Fail), the Manager is instructed to treat the round's work as invalid and re-plan the step, preventing the "state drift" common in single-agent systems [src/lh_harness/role_prompts.py:48-51]().

**Sources:** [src/lh_harness/role_prompts.py:45-80](), [src/lh_harness/role_prompts.py:210-231]()

---

# Page: Data Types and Audit Reports

# Data Types and Audit Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a technical reference for the core data structures and auditing mechanisms used in LongHorizon-Harness. It details the schema for configuration, execution results, and the structured audit reports that drive the Manage-Execute-Audit (MEA) loop.

## Core Data Structures

The harness utilizes a set of Python dataclasses to maintain strict type safety across the orchestration layer. These are primarily defined in `src/lh_harness/types.py`.

### Configuration and Budgeting
The `HarnessConfig` serves as the central configuration object, while `EpisodeBudget` tracks resource consumption across a multi-round execution.

| Class | Purpose | Key Fields |
| :--- | :--- | :--- |
| `HarnessConfig` | Global execution settings. | `task_path`, `agent_type`, `env_url`, `max_rounds`, `dashboard_port` |
| `EpisodeBudget` | Resource constraints. | `max_rounds`, `max_turns`, `max_seconds` |

Sources: [src/lh_harness/types.py:11-45]()

### Execution Results
Results are captured at both the individual round level (`ManagedRound`) and the final episode level (`EpisodeResult`).

*   **`ManagedRound`**: Captures the state of a single MEA iteration, including the Manager's plan, the Executor's trajectory, and the Auditor's report. [src/lh_harness/types.py:75-86]()
*   **`EpisodeResult`**: The final summary of the task, containing all rounds, the final status (Success/Failure/Blocked), and total cost metrics. [src/lh_harness/types.py:89-106]()

### Role Transitions
The `RoleNextStep` Enum defines the routing logic determined by the Manager after reviewing the current task state.

*   `GUI_TASK`: Route to GUI Executor.
*   `CLI_TASK`: Route to CLI Executor.
*   `COMPLETED`: Task finished successfully.
*   `BLOCKED`: Task cannot proceed due to external constraints.
*   `REQUEST_USER`: Human intervention required.

Sources: [src/lh_harness/types.py:48-55]()

## Audit Report System

The Auditor role independently inspects the environment to verify progress. The results are parsed into an `AuditReport` object, which determines if the Executor's work is committed to the persistent state.

### Audit Report Schema
The `AuditReport` dataclass tracks the integrity of the environment and the validity of the current step.

| Field | Type | Description |
| :--- | :--- | :--- |
| `is_integrity_ok` | `bool` | True if the environment is in a stable state (no crashes/leaked secrets). |
| `is_step_valid` | `bool` | True if the Executor successfully completed the assigned sub-task. |
| `summary` | `str` | A natural language explanation of the audit findings. |
| `deletion_ledger` | `List[str]` | Files or artifacts that failed inspection and were removed. |

Sources: [src/lh_harness/types.py:58-72]()

### Report Parsing Logic
The `auditor_agent.py` module contains the logic for extracting structured data from the Auditor's raw text output using control lines.

**Diagram: Audit Report Extraction Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Auditor Text Output"]
    end

    subgraph "Code Entity Space"
        B["auditor_agent.py:parse_audit_report()"]
        C["types.py:AuditReport"]
    end

    A -->|Regex Search| B
    B -->|Control Line: '状态: 合格/不合格'| C
    B -->|Control Line: '环境完整性: 正常/损坏'| C
    B -->|Artifact Extraction| D["Deletion Ledger"]
    D --> C
```
Sources: [src/lh_harness/auditor_agent.py:10-55]()

## State and Serialization Helpers

To facilitate logging and dashboard updates, the harness includes serialization utilities.

### JSON Serialization
The `to_dict` and `from_dict` patterns are used to transform dataclasses into JSON-compatible formats for the `logs/` directory and the Dashboard API.

*   **`EpisodeResult.to_dict()`**: Recursively serializes all `ManagedRound` objects and `AuditReport` instances. [src/lh_harness/types.py:102-106]()

### Artifact Management
The `deletion_ledger` within an `AuditReport` is used by the `Manager` to clean up the environment if an Executor produces invalid artifacts. This prevents "state drift" where failed attempts clutter the workspace for future rounds.

**Diagram: State Persistence vs. Artifact Deletion**
```mermaid
graph LR
    subgraph "Executor Action"
        E["executor_agent.py"] -->|Writes| F["File: output.csv"]
    end

    subgraph "Audit & Cleanup"
        A["auditor_agent.py"] -->|Inspects| F
        A -->|Identifies Failure| L["deletion_ledger: ['output.csv']"]
        L --> M["manager.py:_run_round()"]
        M -->|Calls| ENV["environment/base.py:exec('rm output.csv')"]
    end
```
Sources: [src/lh_harness/manager.py:150-180](), [src/lh_harness/types.py:69-72]()

## Summary Table of Data Flow

| Stage | Input Entity | Processing Function | Output Entity |
| :--- | :--- | :--- | :--- |
| **Planning** | `HarnessConfig` | `manager.py:ManagerAgent.plan()` | `RoleNextStep` |
| **Execution** | `ManagedRound` | `adapters/base.py:AgentAdapter.run_episode()` | Trajectory Logs |
| **Auditing** | Trajectory Logs | `auditor_agent.py:parse_audit_report()` | `AuditReport` |
| **Finalization** | List[`ManagedRound`] | `EpisodeResult` | `result.json` |

Sources: [src/lh_harness/manager.py:80-120](), [src/lh_harness/types.py:89-106]()

---

# Page: Runtime Signals and Secret Redaction

# Runtime Signals and Secret Redaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details the mechanisms used by LongHorizon-Harness to monitor agent health, detect execution failures, and protect sensitive information during the logging process. These systems ensure that the orchestration loop can respond to crashes while maintaining security compliance in multi-user or logged environments.

## Runtime Signals and Crash Detection

The harness monitors the execution of agent adapters for specific "signals" that indicate a failure state. This logic is primarily encapsulated in `runtime_signals.py`, which defines patterns used to scan agent output and logs for common error conditions.

### Signal Types and Patterns
The system identifies three primary categories of runtime failures:

| Signal Name | Description | Detection Pattern |
| :--- | :--- | :--- |
| `AGENT_EXIT` | The agent process terminated unexpectedly. | Matches strings like `Exited with code` or `Terminated`. |
| `TRACEBACK` | A Python or system traceback was detected in the output. | Standard Python `Traceback (most recent call last):` patterns. |
| `CONNECTION_ERROR` | Network or API connection failures (e.g., Anthropic/OpenAI API timeouts). | Matches `Connection error`, `Timeout`, or `Connection refused`. |

These signals are defined as constants and mapped to regex patterns in `src/lh_harness/runtime_signals.py` [src/lh_harness/runtime_signals.py:1-25]().

### The OpenClaw JSONL Log View
For agents using the OpenClaw backend, the harness provides specialized log parsing. Since OpenClaw emits structured JSONL logs, `runtime_signals.py` includes logic to extract a human-readable "view" of the agent's internal thought process and tool usage [src/lh_harness/runtime_signals.py:27-45]().

1. **Log Ingestion**: The system reads the `.jsonl` files generated by the OpenClaw adapter.
2. **Filtering**: It extracts `content` from `message` objects and `tool_calls`.
3. **Formatting**: It reconstructs a chronological narrative of the agent's actions, which is then used by the Manager and Auditor to understand what occurred during a failed round.

Sources: [src/lh_harness/runtime_signals.py:1-45]()

---

## Secret Redaction

To prevent API keys, tokens, and other sensitive credentials from being persisted in the run logs (which are often used for evaluation or debugging), the `CommandAgentAdapter` implements a redaction layer.

### Implementation in `cli_agent.py`
The redaction logic is integrated into the `CommandAgentAdapter.run_episode` method. Before any output from the agent is written to the `tee_path` (the live trajectory log) or the final report, it passes through a masking filter [src/lh_harness/adapters/cli_agent.py:45-60]().

### Redaction Flow
The following diagram illustrates how secrets are identified and masked before hitting the disk:

**Secret Masking Data Flow**
```mermaid
graph TD
    subgraph "Execution Environment"
        ENV_VARS["Environment Variables (ANTHROPIC_API_KEY, etc.)"]
        AGENT_PROC["Agent Process (Claude Code/Codex)"]
    end

    subgraph "CommandAgentAdapter"
        RAW_OUT["Raw Process Output (Stdout/Stderr)"]
        REDACTOR["Secret Redactor (Regex Matcher)"]
        CLEAN_OUT["Redacted Output"]
    end

    subgraph "Storage"
        TEE_LOG["trajectory.log"]
        JSON_REPORT["episode_result.json"]
    end

    AGENT_PROC -->|Emits Output| RAW_OUT
    ENV_VARS -.->|Used as Keys| REDACTOR
    RAW_OUT --> REDACTOR
    REDACTOR -->|Masks Matches| CLEAN_OUT
    CLEAN_OUT --> TEE_LOG
    CLEAN_OUT --> JSON_REPORT
```
Sources: [src/lh_harness/adapters/cli_agent.py:30-75]()

### Key Functions and Logic
- **`redact_secrets(text, secrets)`**: A utility function that iterates through a list of known sensitive strings (retrieved from the environment) and replaces occurrences in the `text` with `[REDACTED]` [src/lh_harness/adapters/cli_agent.py:80-92]().
- **Automatic Discovery**: The adapter automatically pulls keys from `os.environ` that match common patterns (e.g., `*_API_KEY`, `*_TOKEN`) to populate the redaction list [src/lh_harness/adapters/cli_agent.py:35-42]().

---

## System Integration: Signal to Code Entity Mapping

The following diagram bridges the conceptual "Runtime Signals" and "Redaction" to the specific classes and methods in the codebase.

**Runtime Monitoring and Redaction Architecture**
```mermaid
classDiagram
    class Manager {
        +run_round()
        +handle_failure(signal)
    }
    
    class CommandAgentAdapter {
        +run_episode()
        -_redact_output(text)
    }
    
    class RuntimeSignals {
        <<module>>
        +SCAN_PATTERNS: dict
        +identify_signal(output)
        +parse_openclaw_logs(path)
    }

    Manager --> CommandAgentAdapter : "Invokes"
    CommandAgentAdapter ..> RuntimeSignals : "Uses patterns for health check"
    CommandAgentAdapter --> Manager : "Returns EpisodeResult with signals"
```

### Data Flow for Failure Handling
1. **Execution**: The `Manager` calls `AgentAdapter.run_episode()` [src/lh_harness/manager.py:150-165]().
2. **Monitoring**: While the agent runs, `CommandAgentAdapter` monitors the output stream [src/lh_harness/adapters/cli_agent.py:100-110]().
3. **Detection**: If a pattern from `runtime_signals.py` matches, the adapter flags the `EpisodeResult` with the corresponding signal (e.g., `CONNECTION_ERROR`) [src/lh_harness/runtime_signals.py:10-20]().
4. **Redaction**: Simultaneously, any output captured is passed through the redaction filter to ensure no keys are leaked into the `ManagedRound` history [src/lh_harness/adapters/cli_agent.py:85-90]().
5. **Recovery**: The `Manager` receives the signal and may trigger a retry or a "Human-in-the-loop" approval gate via `dashboard/gate.py` [src/lh_harness/manager.py:200-215]().

Sources: [src/lh_harness/manager.py:150-215](), [src/lh_harness/adapters/cli_agent.py:30-110](), [src/lh_harness/runtime_signals.py:1-45]()

---

# Page: Agent Adapters

# Agent Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



The `adapters/` subsystem provides a unified interface for the LongHorizon-Harness to interact with diverse agent backends. By abstracting agent-specific execution loops, the harness can orchestrate high-level roles (Manager, Executor, Auditor) across different models and tools without modifying their internal logic.

### Architecture Overview

The subsystem is built on a hierarchy starting from a strict Python Protocol, moving to a base class for command-line tools, and finally to concrete implementations for specific agents.

#### The Adapter Hierarchy
*   **`AgentAdapter` (Protocol)**: Defines the structural requirement for any agent backend. Every adapter must implement `run_episode` to execute a single task within a specific environment.
*   **`CommandAgentAdapter` (Base Class)**: A common implementation for agents that are invoked via CLI commands. It handles prompt delivery, trajectory mirroring, and environment variable injection.
*   **Concrete Adapters**: Specialized implementations for **Claude Code**, **Codex**, and **OpenClaw**.

The following diagram illustrates how the harness components map to code entities within the `adapters/` directory:

**Agent Adapter Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Interface"]
        B["CLI Wrapper"]
        C["Agent Instances"]
    end

    subgraph "Code Entity Space"
        A --- Prot["AgentAdapter (Protocol)"]
        B --- Base["CommandAgentAdapter (Base Class)"]
        
        subgraph "Concrete Implementations"
            C --- CC["ClaudeCodeAdapter"]
            C --- CX["CodexAdapter"]
            C --- OC["OpenClawAdapter"]
        end
    end

    Prot -->|defines| run_episode["run_episode()"]
    Base -->|inherits| Prot
    CC -->|inherits| Base
    CX -->|inherits| Base
    OC -->|inherits| Base
```
Sources: [src/lh_harness/adapters/base.py:10-31](), [src/lh_harness/adapters/cli_agent.py:17-100](), [src/lh_harness/adapters/claude_code.py:12-15](), [src/lh_harness/adapters/codex.py:10-13](), [src/lh_harness/adapters/openclaw.py:10-13]()

---

### Core Components

#### [AgentAdapter Protocol and CommandAgentAdapter Base](#3.1)
The `AgentAdapter` protocol ensures that the `Manager` can trigger an agent episode regardless of the underlying backend [src/lh_harness/adapters/base.py:10-23](). The `CommandAgentAdapter` simplifies this for CLI-based agents by managing:
*   **Prompt Upload**: Using `remote_io` to place the system and user prompts into the execution environment [src/lh_harness/adapters/cli_agent.py:126-135]().
*   **Live Mirroring**: Utilizing a `tee_path` to stream the agent's stdout/stderr to the harness logs in real-time [src/lh_harness/adapters/cli_agent.py:145-155]().
*   **Secret Redaction**: Automatically masking sensitive keys (e.g., `ANTHROPIC_API_KEY`) before they are written to persistent logs [src/lh_harness/adapters/cli_agent.py:65-75]().

For details, see [AgentAdapter Protocol and CommandAgentAdapter Base](#3.1).

#### [Claude Code Adapter](#3.2)
The `ClaudeCodeAdapter` wraps the `claude` CLI. It is highly configurable, supporting:
*   **MCP Integration**: Injecting Model Context Protocol (MCP) configurations via `--mcp-config` and `--add-dir` [src/lh_harness/adapters/claude_code.py:60-80]().
*   **Headless Execution**: Using `--print` and `--output-format stream-json` to capture structured output without interactive prompts [src/lh_harness/adapters/claude_code.py:50-55]().

For details, see [Claude Code Adapter](#3.2).

#### [Codex and OpenClaw Adapters](#3.3)
These adapters support the `codex` and `openclaw` agents respectively:
*   **Codex**: Configured for full automation using `--approval-mode full-auto` [src/lh_harness/adapters/codex.py:35-45]().
*   **OpenClaw**: Enforces specific turn budgets and timeouts, and is marked with `enforces_turn_budget=True` to signal its native support for round limits [src/lh_harness/adapters/openclaw.py:30-50]().

For details, see [Codex and OpenClaw Adapters](#3.3).

---

### Adapter Interaction Flow

The diagram below shows how a role (e.g., CLI Executor) uses an adapter to run a task on a remote environment.

**Adapter Execution Sequence**
```mermaid
sequenceDiagram
    participant M as Manager/Role
    participant A as AgentAdapter
    participant E as Environment (Local/SSH/Docker)
    participant T as Tool (claude/codex/openclaw)

    M->>A: run_episode(env, task_desc, budget)
    A->>E: upload(prompt.md)
    A->>E: exec(command_template)
    E->>T: Start Process
    T-->>E: stdout/stderr
    E-->>A: Stream to tee_path (logs)
    T->>E: Exit
    E-->>A: Process Result
    A-->>M: EpisodeSummary
```
Sources: [src/lh_harness/adapters/base.py:10-23](), [src/lh_harness/adapters/cli_agent.py:115-165](), [src/lh_harness/environment/base.py:15-40]()

### Summary Table of Adapters

| Adapter | Backend Tool | Key Feature | Budget Enforcement |
| :--- | :--- | :--- | :--- |
| `ClaudeCodeAdapter` | `claude` | MCP Config, Stream JSON | No (External) |
| `CodexAdapter` | `codex` | Full-Auto Approval | No (External) |
| `OpenClawAdapter` | `openclaw` | Turn/Timeout Limits | Yes (Native) |

Sources: [src/lh_harness/adapters/claude_code.py:12-15](), [src/lh_harness/adapters/codex.py:10-13](), [src/lh_harness/adapters/openclaw.py:10-13]()

---

# Page: AgentAdapter Protocol and CommandAgentAdapter Base

# AgentAdapter Protocol and CommandAgentAdapter Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `AgentAdapter` system provides a standardized interface for the LongHorizon-Harness to interact with diverse agent backends (such as Claude Code, Codex, or OpenClaw). By decoupling the orchestration logic from the specific agent implementation, the harness can manage long-horizon tasks across different models and execution environments while maintaining a unified state-management loop.

## The AgentAdapter Protocol

The `AgentAdapter` is a Python `Protocol` that defines the minimal interface any agent backend must implement to be compatible with the harness. This protocol ensures that the `Manager` can dispatch tasks to different roles (Manager, Executor, Auditor) regardless of the underlying agent technology.

### Interface Definition
The core of the protocol is the `run_episode` method. This method is responsible for taking a prompt and a budget, executing the agent's internal logic, and returning the results of that episode.

| Attribute / Method | Type | Description |
| :--- | :--- | :--- |
| `enforces_turn_budget` | `bool` | Indicates if the adapter natively supports limiting the number of turns/actions. |
| `run_episode(...)` | `Callable` | The primary execution entry point. |

### Data Flow: run_episode
The `run_episode` function follows a specific signature to handle environment interaction and budget constraints:

[src/lh_harness/adapters/base.py:11-23]()

1.  **Environment Interaction**: The adapter receives an `Environment` instance, allowing it to execute commands or capture screenshots on the target system (Local, SSH, or Docker).
2.  **Prompting**: The `prompt` string contains the instructions generated by the `Manager` or the role-specific system prompts.
3.  **Budgeting**: The `EpisodeBudget` object specifies limits on `max_turns` and `max_seconds`.
4.  **Live Mirroring**: If `tee_path` is provided, the adapter is expected to mirror the agent's live trajectory (logs, thoughts, actions) to that file for real-time monitoring.

**Sources:**
- [src/lh_harness/adapters/base.py:6-23]()

---

## CommandAgentAdapter Base Class

The `CommandAgentAdapter` is the primary base implementation for agents that operate via a Command Line Interface (CLI). It handles the complexities of remote execution, secret redaction, and output mirroring, allowing specific adapters (like Claude Code) to focus on command construction.

### Architecture and Data Flow
The following diagram illustrates how the `CommandAgentAdapter` bridges the "Natural Language Space" (the prompt) to the "Code Entity Space" (the execution environment).

**CommandAgentAdapter Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        P["Task Prompt (Markdown/Text)"]
    end

    subgraph "Code Entity Space: CommandAgentAdapter"
        CA["CommandAgentAdapter.run_episode"]
        RIO["remote_io.write_remote_text"]
        ENV["Environment.exec"]
        RED["_redact_secrets"]
    end

    P --> CA
    CA -->|"Upload Prompt"| RIO
    RIO -->|"Write to /tmp/..."| ENV
    CA -->|"Generate Command"| CMD["command_template.format()"]
    CMD --> ENV
    ENV -->|"Raw Output"| RED
    RED -->|"Cleaned Output"| CA
    CA -->|"Tee Output"| TEE["tee_path (File)"]
```
**Sources:**
- [src/lh_harness/adapters/cli_agent.py:20-103]()
- [src/lh_harness/environment/remote_io.py:8-16]()

### Key Implementation Details

#### 1. Remote Prompt Upload
Instead of passing massive prompts directly through shell arguments (which can hit `ARG_MAX` limits), `CommandAgentAdapter` uses `write_remote_text` to upload the prompt to a temporary file in the execution environment. The path to this file is then injected into the agent's startup command.

[src/lh_harness/adapters/cli_agent.py:68-73]()

#### 2. Secret Redaction
To prevent sensitive information (like `ANTHROPIC_API_KEY` or `OPENAI_API_KEY`) from leaking into logs or the dashboard, the adapter implements a redaction mechanism. It identifies environment variables that look like secrets and masks them in the output stream.

[src/lh_harness/adapters/cli_agent.py:105-117]()

#### 3. Live Trajectory Mirroring (Tee)
The `run_episode` method supports a `tee_path`. As the agent executes, its `stdout` and `stderr` are captured in real-time and written to this path. This allows the `DashboardState` to provide live updates to the web UI while the agent is still running.

[src/lh_harness/adapters/cli_agent.py:78-95]()

### Configuration Parameters
Classes inheriting from `CommandAgentAdapter` must define how the CLI tool is invoked.

| Parameter | Role |
| :--- | :--- |
| `command_template` | A string template (e.g., `claude --prompt-file {prompt_path}`) used to build the execution command. |
| `enforces_turn_budget` | Set to `True` if the underlying CLI tool accepts a flag to limit turns (e.g., OpenClaw's `--max-turns`). |
| `secrets_to_redact` | A list of environment variable names whose values should be masked in logs. |

**Sources:**
- [src/lh_harness/adapters/cli_agent.py:20-37]()
- [src/lh_harness/adapters/cli_agent.py:105-110]()

---

## Class Relationships

The relationship between the abstract protocol, the CLI base class, and concrete implementations is structured to minimize code duplication for new agent backends.

**Adapter Hierarchy**
```mermaid
classDiagram
    class AgentAdapter {
        <<Protocol>>
        +enforces_turn_budget: bool
        +run_episode(env, prompt, budget, tee_path)
    }

    class CommandAgentAdapter {
        <<Abstract>>
        +command_template: str
        +secrets_to_redact: List[str]
        -_redact_secrets(text)
    }

    class ClaudeCodeAdapter {
        +command_template: "claude --prompt-file {prompt_path} ..."
    }

    class OpenClawAdapter {
        +command_template: "openclaw run --prompt-file {prompt_path} ..."
    }

    AgentAdapter <|.. CommandAgentAdapter : implements
    CommandAgentAdapter <|-- ClaudeCodeAdapter : extends
    CommandAgentAdapter <|-- OpenClawAdapter : extends
```

**Sources:**
- [src/lh_harness/adapters/base.py:6-23]()
- [src/lh_harness/adapters/cli_agent.py:20-25]()
- [src/lh_harness/adapters/claude_code.py:14-20]()
- [src/lh_harness/adapters/openclaw.py:11-15]()

---

# Page: Claude Code Adapter

# Claude Code Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



The `ClaudeCodeAdapter` is a concrete implementation of the `AgentAdapter` protocol designed to interface with the [Claude Code](https://github.com/anthropic-ai/claude-code) CLI agent. It orchestrates the execution of tasks within the LongHorizon-Harness by wrapping the `claude` command-line tool, managing its lifecycle, and injecting necessary configurations for Model Context Protocol (MCP) servers and environment overrides.

## Implementation Overview

The adapter is defined in `src/lh_harness/adapters/claude_code.py` and inherits from `CommandAgentAdapter` [src/lh_harness/adapters/claude_code.py:10-10](). It translates the high-level task requirements from the `Manager` into a specific CLI invocation of Claude Code, ensuring that the agent operates in a non-interactive, streamable, and permission-skipping mode suitable for automated evaluation.

### Key Class: ClaudeCodeAdapter

The `ClaudeCodeAdapter` handles the transformation of a task prompt into a structured execution round. It specifically targets the `claude` binary and applies several critical flags to ensure compatibility with the harness's auditing and logging systems.

| Feature | Implementation Detail |
| :--- | :--- |
| **Base Command** | `claude` [src/lh_harness/adapters/claude_code.py:12-12]() |
| **Output Format** | `--print --output-format stream-json` [src/lh_harness/adapters/claude_code.py:14-14]() |
| **Automation Flags** | `--dangerously-skip-permissions` [src/lh_harness/adapters/claude_code.py:15-15]() |
| **Turn Budget** | Enforced by the adapter (`enforces_turn_budget = True`) [src/lh_harness/adapters/claude_code.py:11-11]() |

### Data Flow and Command Construction

The following diagram illustrates how the `ClaudeCodeAdapter` constructs the execution command by merging configuration from the `HarnessConfig`, environment variables, and the specific `task_prompt`.

**Claude Code Command Construction Flow**
```mermaid
graph TD
    subgraph "Input Space"
        A["task_prompt (String)"]
        B["HarnessConfig"]
        C["Env Vars"]
    end

    subgraph "ClaudeCodeAdapter (adapters/claude_code.py)"
        D["_get_mcp_args()"]
        E["_get_model_args()"]
        F["Command Template Construction"]
    end

    subgraph "Execution Space"
        G["claude --print --output-format stream-json ..."]
    end

    A --> F
    B --> D
    B --> E
    C --> D
    D --> F
    E --> F
    F --> G
```
**Sources:** [src/lh_harness/adapters/claude_code.py:18-70](), [src/lh_harness/adapters/base.py:27-50]()

## Configuration Injection

The adapter provides robust support for MCP servers, which are essential for GUI operations and extended tool use.

### MCP Configuration
The adapter looks for MCP configurations in the following order of precedence:
1.  **CLI Flags**: `--mcp-config` and `--mcp-add-dir` passed to `lh-harness run` [src/lh_harness/adapters/claude_code.py:44-50]().
2.  **Environment Variables**: `LH_HARNESS_CLAUDECODE_MCP_CONFIG` and `LH_HARNESS_MCP_ADD_DIRS` [src/lh_harness/adapters/claude_code.py:44-50]().

When detected, these are appended to the command as `--mcp-config <path>` and multiple `--add-dir <path>` arguments [src/lh_harness/adapters/claude_code.py:53-56]().

### Model Selection
If a specific model is requested via the `HarnessConfig` (e.g., `claude-3-7-sonnet-20250219`), the adapter injects the `--model` flag [src/lh_harness/adapters/claude_code.py:61-63]().

**Entity Mapping: Adapter Logic to Code**
```mermaid
classDiagram
    class AgentAdapter {
        <<interface>>
        +run_episode(task_prompt, config, environment)
    }
    class CommandAgentAdapter {
        +get_command(task_prompt, config)
    }
    class ClaudeCodeAdapter {
        +get_command(task_prompt, config)
        -_get_mcp_args(config)
        -_get_model_args(config)
    }

    AgentAdapter <|-- CommandAgentAdapter
    CommandAgentAdapter <|-- ClaudeCodeAdapter

    ClaudeCodeAdapter ..> HarnessConfig : "reads model/mcp_config"
    ClaudeCodeAdapter ..> Environment : "executes via"
```
**Sources:** [src/lh_harness/adapters/claude_code.py:10-70](), [src/lh_harness/adapters/base.py:27-50]()

## Execution Details

### Command Template
The final command is generated by the `get_command` method [src/lh_harness/adapters/claude_code.py:18-35](). It combines:
1.  The base `claude` command with automation flags.
2.  The model selection flags.
3.  The MCP configuration flags.
4.  The `task_prompt`, which is passed as the final positional argument.

### Environment Variable Overrides
The adapter uses `os.environ.get` to allow system-wide defaults for MCP paths, which is particularly useful in containerized or remote SSH environments where paths might be fixed.

| Variable | Usage |
| :--- | :--- |
| `LH_HARNESS_CLAUDECODE_MCP_CONFIG` | Path to the JSON configuration file for MCP servers [src/lh_harness/adapters/claude_code.py:45-45](). |
| `LH_HARNESS_MCP_ADD_DIRS` | Colon-separated list of directories to be added via `--add-dir` [src/lh_harness/adapters/claude_code.py:46-46](). |

### Stream Processing
By using `--output-format stream-json` [src/lh_harness/adapters/claude_code.py:14-14](), the adapter allows the harness to capture structured logs. These logs are often mirrored to a `tee_path` for live viewing in the Dashboard or CLI [src/lh_harness/adapters/base.py:44-46]().

**Sources:** [src/lh_harness/adapters/claude_code.py:10-70](), [src/lh_harness/adapters/base.py:27-50](), [README.md:75-80]()

---

# Page: Codex and OpenClaw Adapters

# 3.3 Codex and OpenClaw Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/agents/openai.yaml](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/agents/openai.yaml)

</details>



The `LongHorizon-Harness` integrates specialized agent backends through a modular adapter system. While `ClaudeCodeAdapter` handles Anthropic's Claude Code, the `CodexAdapter` and `OpenClawAdapter` provide support for the Codex CLI and the OpenClaw execution engine, respectively. These adapters wrap the underlying agent binaries, managing their lifecycle, injecting environment-specific configurations (API keys, base URLs), and enforcing execution constraints such as turn budgets and timeouts.

## Codex Adapter (`CodexAdapter`)

The `CodexAdapter` implements the `AgentAdapter` protocol to interface with the `codex` command-line tool. It is designed for fully autonomous operation within the harness's Manage-Execute-Audit (MEA) loop.

### Implementation and Data Flow
The adapter constructs a subprocess command targeting the `codex` binary. It specifically utilizes the `--approval-mode full-auto` flag to ensure the agent does not pause for human confirmation during execution, allowing the harness to maintain control over the orchestration flow [src/lh_harness/adapters/codex.py:12-45]().

**Key Functions:**
- `__init__`: Configures the adapter with a specific `model_name` and optional `api_key`/`base_url`. If these are provided, they are injected into the agent's environment as `OPENAI_API_KEY` and `OPENAI_BASE_URL` [src/lh_harness/adapters/codex.py:15-26]().
- `run_episode`: The primary entry point. It prepares the remote environment by uploading the prompt via `remote_io.write_remote_text`, then executes the `codex` command [src/lh_harness/adapters/codex.py:30-45]().

### Command Construction
The adapter generates the following command structure:
```bash
codex --approval-mode full-auto --model <model_name> <prompt_path>
```
[src/lh_harness/adapters/codex.py:37-41]()

### System Mapping: Codex Integration
The following diagram illustrates how the `CodexAdapter` bridges the Harness's request to the external `codex` binary.

**Codex Execution Flow**
```mermaid
graph LR
    subgraph "Harness Space (Python)"
        A["Manager/Executor Role"] -- "run_episode()" --> B["CodexAdapter"]
        B -- "write_remote_text()" --> C["Environment (Local/SSH/Docker)"]
    end

    subgraph "External Process Space"
        B -- "subprocess.run(codex)" --> D["codex binary"]
        D -- "Reads" --> C
        D -- "API Calls" --> E["LLM Provider (OpenAI/Compatible)"]
    end

    subgraph "Environment Injection"
        B -- "env['OPENAI_API_KEY']" --> D
        B -- "env['OPENAI_BASE_URL']" --> D
    end
```
**Sources:** [src/lh_harness/adapters/codex.py:12-45](), [src/lh_harness/environment/base.py:1-20]()

---

## OpenClaw Adapter (`OpenClawAdapter`)

The `OpenClawAdapter` facilitates the use of the OpenClaw agent. Unlike the Codex adapter, it explicitly signals to the harness that it enforces its own turn budget, which affects how the orchestrator calculates remaining resources.

### Turn Budget and Timeout Enforcement
The `OpenClawAdapter` sets `enforces_turn_budget = True` [src/lh_harness/adapters/openclaw.py:16](). This informs the `Manager` that the agent will respect the `--max-turns` limit internally. The adapter translates the `EpisodeBudget` provided by the harness into specific OpenClaw CLI arguments.

**Key Implementation Details:**
- **Turn Management**: It maps `budget.max_turns` to the `--max-turns` flag [src/lh_harness/adapters/openclaw.py:46]().
- **Time Constraints**: It maps `budget.max_seconds` to the `--timeout` flag [src/lh_harness/adapters/openclaw.py:47]().
- **Environment Injection**: Similar to Codex, it injects `OPENAI_API_KEY` and `OPENAI_BASE_URL` if configured [src/lh_harness/adapters/openclaw.py:20-31]().

### Command Construction
The adapter invokes the agent using the `run` subcommand:
```bash
openclaw run --model <model_name> --max-turns <n> --timeout <sec> <prompt_path>
```
[src/lh_harness/adapters/openclaw.py:42-49]()

### System Mapping: OpenClaw Resource Handling
This diagram shows the relationship between the Harness `EpisodeBudget` and the `OpenClawAdapter` command parameters.

**OpenClaw Budget Mapping**
```mermaid
graph TD
    subgraph "Harness Logic"
        A["types.EpisodeBudget"] --> B["OpenClawAdapter.run_episode()"]
    end

    subgraph "CLI Argument Mapping"
        B --> C["--max-turns"]
        B --> D["--timeout"]
        B --> E["--model"]
    end

    subgraph "Agent Execution"
        C -- "budget.max_turns" --> F["openclaw run"]
        D -- "budget.max_seconds" --> F
        E -- "self.model_name" --> F
    end

    subgraph "Status Reporting"
        F -- "JSONL Logs" --> G["runtime_signals.py"]
    end
```
**Sources:** [src/lh_harness/adapters/openclaw.py:12-53](), [src/lh_harness/types.py:1-50](), [src/lh_harness/runtime_signals.py:1-30]()

---

## Comparison of Adapter Features

| Feature | `CodexAdapter` | `OpenClawAdapter` |
| :--- | :--- | :--- |
| **Binary Command** | `codex` | `openclaw run` |
| **Approval Mode** | `full-auto` | N/A |
| **Budget Enforcement** | Managed by Harness | `enforces_turn_budget = True` |
| **Primary Flags** | `--model` | `--model`, `--max-turns`, `--timeout` |
| **Environment Keys** | `OPENAI_API_KEY`, `OPENAI_BASE_URL` | `OPENAI_API_KEY`, `OPENAI_BASE_URL` |
| **Prompt Delivery** | Remote file path | Remote file path |

**Sources:** [src/lh_harness/adapters/codex.py:12-45](), [src/lh_harness/adapters/openclaw.py:12-53]()

## API and Base URL Injection Logic

Both adapters share a common pattern for credential injection. When the `lh-harness run` command is executed, the `HarnessConfig` passes model-specific settings to the adapters. If a `base_url` is provided (e.g., for a local vLLM instance or a proxy), the adapters override the standard OpenAI endpoint [src/lh_harness/adapters/codex.py:23-26](), [src/lh_harness/adapters/openclaw.py:28-31]().

This injection happens at the process level using the `env` dictionary passed to `subprocess.run` (or the environment's `exec` method), ensuring that credentials never leak into the global system environment and are scoped only to the agent's execution lifecycle [src/lh_harness/adapters/base.py:40-60]().

**Sources:** [src/lh_harness/adapters/codex.py:12-45](), [src/lh_harness/adapters/openclaw.py:12-53](), [src/lh_harness/adapters/cli_agent.py:1-100]()

---

# Page: Execution Environments

# Execution Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



The **Execution Environment** subsystem provides a unified abstraction for interacting with various computing environments where agents perform tasks. By decoupling the harness logic from the specific transport or runtime (Local, SSH, or Docker), the system ensures that agents can operate across diverse infrastructures—from a local development machine to remote servers or isolated containers—using a consistent interface.

## The Environment Protocol

At the core of this subsystem is the `Environment` protocol. This protocol defines the standard set of operations that any backend must implement to support the LongHorizon-Harness orchestration loop.

### Core Capabilities
The protocol requires four primary capabilities to enable the Manage-Execute-Audit (MEA) cycle:
1.  **Command Execution**: Running shell commands and capturing output.
2.  **File I/O**: Uploading and downloading files to/from the environment.
3.  **Visual Inspection**: Capturing screenshots of the current desktop state (for GUI tasks).
4.  **Directory Management**: Ensuring paths exist and managing workspaces.

The harness also utilizes a specialized `remote_io.py` utility to handle complex file operations, such as writing large prompt blocks via temporary files and subsequent uploads, ensuring that communication with the environment remains robust even for large context windows.

For a deep dive into the protocol definitions and I/O utilities, see **[Environment Protocol and Remote I/O](#4.1)**.

### Natural Language to Code Mapping: Protocol
The following diagram illustrates how the abstract concept of an "Environment" is realized through specific code entities and their interactions with the I/O utilities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Task Environment"]
        B["File Transfer"]
        C["Visual Evidence"]
    end

    subgraph "Code Entity Space"
        direction TB
        Protocol["Environment Protocol<br/>(environment/base.py)"]
        RemoteIO["remote_io.py"]
        
        Protocol -->|defines| Exec["exec()"]
        Protocol -->|defines| Screenshot["screenshot()"]
        Protocol -->|defines| Transfer["upload() / download()"]
        
        RemoteIO -->|uses| Transfer
        RemoteIO -->|implements| WriteRemote["write_remote_text()"]
        RemoteIO -->|implements| EnsureDir["ensure_remote_dir()"]
    end

    A --- Protocol
    B --- WriteRemote
    C --- Screenshot
```
**Sources:** [src/lh_harness/environment/base.py:1-50](), [src/lh_harness/environment/remote_io.py:1-60]()

---

## Concrete Backends

LongHorizon-Harness provides three concrete implementations of the `Environment` protocol. These backends are selected via the `--env` CLI flag using a URL-style scheme.

| Scheme | Backend | Use Case |
| :--- | :--- | :--- |
| `local` | `LocalEnvironment` | Running directly on the host machine. |
| `ssh://` | `SSHEnvironment` | Operating on a remote server via `asyncssh`. |
| `docker://` | `DockerEnvironment` | Running inside a container for isolation and reproducibility. |

### Environment Characteristics
*   **Local**: Provides the lowest latency and supports live mirroring of agent trajectories to a `tee_path` for real-time monitoring.
*   **SSH**: Uses asynchronous SSH connections. It parses URLs in the format `ssh://user@host:port` to establish persistent sessions.
*   **Docker**: Interacts with the Docker daemon to execute commands inside containers and uses `docker cp` for file transfers. It supports visual capture via standard Linux screenshot tools if a display is present in the container.

For implementation details on each backend and URL parsing logic, see **[Local, SSH, and Docker Environments](#4.2)**.

### Natural Language to Code Mapping: Backends
This diagram maps the physical execution targets to their respective Python classes and initialization logic.

```mermaid
graph LR
    subgraph "Physical Target"
        Host["Host Machine"]
        Remote["Remote Server"]
        Cont["Container"]
    end

    subgraph "Code Implementation"
        LocalEnv["LocalEnvironment<br/>(environment/local.py)"]
        SSHEnv["SSHEnvironment<br/>(environment/ssh.py)"]
        DockerEnv["DockerEnvironment<br/>(environment/docker.py)"]
        
        Factory["Environment Factory / Parser"]
    end

    Host --- LocalEnv
    Remote --- SSHEnv
    Cont --- DockerEnv

    Factory -->|"--env local"| LocalEnv
    Factory -->|"ssh://..."| SSHEnv
    Factory -->|"docker://..."| DockerEnv
```
**Sources:** [src/lh_harness/environment/local.py:1-40](), [src/lh_harness/environment/ssh.py:1-55](), [src/lh_harness/environment/docker.py:1-45]()

---

## Sub-Pages

*   **[Environment Protocol and Remote I/O](#4.1)**: Detailed documentation of `environment/base.py` and `remote_io.py`. Covers the methods required for the MEA loop and the mechanics of remote text writing.
*   **[Local, SSH, and Docker Environments](#4.2)**: Detailed documentation of the concrete backend classes. Covers `LocalEnvironment` mirroring, `SSHEnvironment` connection management, and `DockerEnvironment` command execution.

**Sources:** [README.md:93-93](), [README.zh-CN.md:93-93]()

---

# Page: Environment Protocol and Remote I/O

# Environment Protocol and Remote I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Environment subsystem provides a standardized interface for interacting with various computing environments, whether they are local, containerized, or remote. By abstracting execution, file transfers, and visual capture into a unified protocol, the harness can orchestrate long-horizon tasks across different infrastructure backends without modifying agent logic.

## The Environment Protocol

The `Environment` class is an abstract base class (Protocol) that defines the essential capabilities required by the harness to manage an agent's workspace. Every environment backend (Local, SSH, Docker) must implement these methods to ensure compatibility with the Manage-Execute-Audit (MEA) loop.

### Core Capabilities
*   **Command Execution**: Running shell commands and capturing stdout/stderr.
*   **Visual Feedback**: Capturing screenshots of the current desktop state (essential for GUI-based tasks).
*   **File Transfer**: Uploading prompts/scripts to the environment and downloading results/logs from it.

### Environment Protocol Interface
[src/lh_harness/environment/base.py:7-40]()

| Method | Description |
| :--- | :--- |
| `exec(command, timeout, check)` | Executes a shell command in the environment. |
| `screenshot(path)` | Captures the current screen and saves it to the specified local path. |
| `upload(local_path, remote_path)` | Transfers a file from the host machine to the environment. |
| `download(remote_path, local_path)` | Transfers a file from the environment to the host machine. |

### Data Flow: Host to Environment
The following diagram illustrates how the harness uses the `Environment` protocol to bridge the gap between the Python orchestration layer and the actual target system.

**Environment Interaction Entity Map**
```mermaid
graph LR
    subgraph "Host Machine (Python Space)"
        Manager["Manager (manager.py)"]
        Agent["AgentAdapter (adapters/base.py)"]
        RemoteIO["remote_io.py"]
    end

    subgraph "Environment Protocol (Code Entities)"
        EnvBase["Environment (environment/base.py)"]
        subgraph "Concrete Implementations"
            Local["LocalEnvironment"]
            SSH["SSHEnvironment"]
            Docker["DockerEnvironment"]
        end
    end

    subgraph "Target System"
        Shell["Target Shell / OS"]
        Filesystem["Target Filesystem"]
        Display["Target Display (X11/Wayland)"]
    end

    Manager --> RemoteIO
    RemoteIO --> EnvBase
    Agent --> EnvBase
    
    EnvBase --> Local
    EnvBase --> SSH
    EnvBase --> Docker

    Local -.->|"subprocess.run"| Shell
    SSH -.->|"asyncssh"| Shell
    Docker -.->|"docker exec"| Shell
    
    EnvBase -- "screenshot()" --> Display
    EnvBase -- "upload()/download()" --> Filesystem
```
**Sources:** [src/lh_harness/environment/base.py:7-40](), [src/lh_harness/remote_io.py:1-45]()

---

## Remote I/O Utilities

While the `Environment` protocol provides raw primitives, `remote_io.py` provides high-level utility functions used throughout the harness to manage task state and agent communication.

### Writing Remote Text
The `write_remote_text` function is the primary mechanism for injecting prompts or configuration files into an environment. It follows a "tempfile-then-upload" pattern to ensure atomicity and handle permission issues.

1.  It creates a temporary file on the host machine.
2.  It writes the provided string content to this temporary file.
3.  It calls `env.upload()` to move the file to the `remote_path`.
4.  It cleans up the local temporary file.

[src/lh_harness/remote_io.py:10-23]()

### Directory Management
The `ensure_remote_dir` function ensures that a specific path exists in the target environment before the harness attempts to write logs or artifacts there. It uses `env.exec` to run `mkdir -p`.

[src/lh_harness/remote_io.py:26-31]()

### Data Flow: Writing Prompts to Remote Environments
This diagram shows the sequence of events when a `CommandAgentAdapter` prepares a prompt for an agent running in a remote environment.

**Prompt Injection Sequence**
```mermaid
sequenceDiagram
    participant A as CommandAgentAdapter
    participant R as remote_io.py
    participant E as Environment Implementation
    participant T as Target Filesystem

    A->>R: write_remote_text(env, text, remote_path)
    activate R
    Note over R: Create local temp file
    R->>E: upload(temp_file, remote_path)
    activate E
    E->>T: Transfer bytes
    deactivate E
    Note over R: Delete local temp file
    R-->>A: Success
    deactivate R
    A->>E: exec(agent_cmd --prompt remote_path)
```
**Sources:** [src/lh_harness/remote_io.py:10-23](), [src/lh_harness/adapters/cli_agent.py:80-95]()

---

## Implementation Details

### Path Handling
The harness distinguishes between host paths (where the harness is running) and remote paths (inside the environment). 
*   **LocalEnvironment**: Host paths and remote paths are identical.
*   **SSH/Docker**: Remote paths are relative to the user's home or the container's root.

### Screenshot Logic
The protocol requires a `screenshot` method. In GUI-heavy benchmarks like OSWorld-V2 or WeaveBench, this is called at the start of every round to provide the "Current Task State" to the Manager and Executor.
*   In `LocalEnvironment`, this typically uses tools like `gnome-screenshot` or `import` (ImageMagick).
*   In `DockerEnvironment`, the harness executes the screenshot command *inside* the container and then `download`s the resulting image to the host's `run_dir`.

### Error Handling in Exec
The `exec` method in the protocol includes a `check` parameter. When `True`, the implementation must raise an exception if the return code is non-zero. This is used by `ensure_remote_dir` to verify that the environment is writable.

[src/lh_harness/environment/base.py:14-22]()

| Function | File Pointer | Key Responsibility |
| :--- | :--- | :--- |
| `Environment.exec` | [src/lh_harness/environment/base.py:14-22]() | Low-level command execution. |
| `Environment.upload` | [src/lh_harness/environment/base.py:32-35]() | Moving files to target. |
| `write_remote_text` | [src/lh_harness/remote_io.py:10-23]() | Atomic text-to-remote-file utility. |
| `ensure_remote_dir` | [src/lh_harness/remote_io.py:26-31]() | Idempotent directory creation. |

**Sources:** [src/lh_harness/environment/base.py:1-40](), [src/lh_harness/remote_io.py:1-45]()

---

# Page: Local, SSH, and Docker Environments

# Local, SSH, and Docker Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-aws.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-aws.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-docker.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-docker.md)

</details>



LongHorizon-Harness abstracts the underlying execution environment through a unified interface, allowing agents to operate seamlessly across local machines, remote servers via SSH, or isolated Docker containers. The system uses a URL-based scheme to determine which environment backend to instantiate.

### Environment Protocol and URL Parsing

All execution environments implement the `Environment` protocol defined in `src/lh_harness/environment/base.py`. This protocol ensures that regardless of the backend, the harness can execute commands, upload/download files, and capture screenshots.

The harness parses the `--env` CLI argument using a scheme-based approach:
*   **Local**: `local` (default)
*   **SSH**: `ssh://user@host:port`
*   **Docker**: `docker://container_name_or_id`

#### Key Environment Methods
| Method | Description |
| :--- | :--- |
| `exec(cmd, ...)` | Executes a shell command and returns `(stdout, stderr, exit_code)`. |
| `upload(local_path, remote_path)` | Transfers a file from the host to the environment. |
| `download(remote_path, local_path)` | Transfers a file from the environment to the host. |
| `screenshot()` | Captures the current screen state as a PIL Image. |

Sources: [src/lh_harness/environment/base.py:1-50](), [README.md:93-93]()

---

### LocalEnvironment

The `LocalEnvironment` operates directly on the host machine where the harness is running. It is the default environment for tasks that do not require isolation.

#### Implementation Details
*   **Execution**: Uses Python's `subprocess.Popen` to run commands.
*   **Tee Path Support**: It supports a `tee_path` feature, which live-mirrors the command output to a file for real-time monitoring by the harness [src/lh_harness/environment/local.py:10-40]().
*   **Screenshot**: Utilizes the `pyautogui` library to capture the host's primary display.

#### Data Flow: Local Execution
```mermaid
graph LR
    subgraph "LocalHost"
        A["LocalEnvironment"] -- "subprocess.Popen" --> B["Shell Process"]
        B -- "stdout/stderr" --> C["tee_path (Log File)"]
        B -- "stdout/stderr" --> D["Memory Buffer"]
        A -- "pyautogui" --> E["Screen Buffer"]
    end
```
Sources: [src/lh_harness/environment/local.py:1-60]()

---

### SSHEnvironment

The `SSHEnvironment` enables remote execution using the `asyncssh` library. It is designed for tasks running on remote servers or virtual machines (VMs).

#### Connection and Parsing
The class includes a `from_url` factory method that parses the connection string. It handles optional ports and usernames, defaulting to the current system user if not specified [src/lh_harness/environment/ssh.py:15-35]().

#### Implementation Details
*   **Async Bridge**: Since the harness orchestration loop is synchronous, the `SSHEnvironment` manages an internal `asyncio` event loop to bridge synchronous calls to the asynchronous `asyncssh` functions.
*   **File Transfer**: Uses SFTP (via `asyncssh`) for `upload` and `download` operations.
*   **Screenshot**: Typically relies on the remote system having a utility like `gnome-screenshot` or `import` (ImageMagick) available in the `$PATH`.

Sources: [src/lh_harness/environment/ssh.py:1-80]()

---

### DockerEnvironment

The `DockerEnvironment` provides isolation by running tasks inside a specified container. It interacts with the Docker daemon via the `docker` Python SDK.

#### Key Functions
*   **`exec`**: Uses `container.exec_run` to execute commands inside the namespace of the running container [src/lh_harness/environment/docker.py:45-60]().
*   **`upload`/`download`**: Implements file transfers by wrapping `docker cp` logic. It uses `tar` streams to move files into and out of the container volume without requiring SSH or specialized agents inside the container.
*   **`screenshot`**: Executes screenshot commands inside the container (e.g., `gnome-screenshot -f /tmp/screen.png`) and then `download`s the resulting file to the host [src/lh_harness/environment/docker.py:70-85]().

#### Infrastructure Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["'Run in Docker container'"]
        Target["'Container: osworld-v2'"]
    end

    subgraph "Code Entity Space"
        C["DockerEnvironment"] -- "uses" --> D["docker.models.containers.Container"]
        C -- "exec_run()" --> E["Container Shell"]
        C -- "get_archive() / put_archive()" --> F["File System (docker cp)"]
        C -- "from_url()" --> G["URL Parser (docker://...)"]
    end

    Task -.-> C
    Target -.-> G
```
Sources: [src/lh_harness/environment/docker.py:1-100](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-docker.md:1-40]()

---

### Remote I/O Helpers

To maintain a consistent experience across different environments, the harness uses `remote_io.py` utility functions. These functions abstract complex operations into simple primitives:

1.  **`write_remote_text`**: Creates a local temporary file, writes the provided string, `upload`s it to the environment, and then deletes the local temp file [src/lh_harness/environment/remote_io.py:10-25](). This is frequently used to inject prompts into the environment for agents like `ClaudeCodeAdapter`.
2.  **`ensure_remote_dir`**: Executes a `mkdir -p` command in the environment to ensure a path exists before file operations.

#### System Interaction Diagram
```mermaid
sequenceDiagram
    participant M as Manager
    participant RIO as remote_io
    participant ENV as Environment (Local/SSH/Docker)
    participant AG as Agent (e.g., Claude Code)

    M->>RIO: write_remote_text(prompt, path)
    RIO->>ENV: upload(temp_file, path)
    M->>ENV: exec("claude-code --input path")
    ENV->>AG: Start Process
    AG-->>ENV: Output
    ENV-->>M: Return (stdout, exit_code)
```
Sources: [src/lh_harness/environment/remote_io.py:1-40](), [src/lh_harness/adapters/claude_code.py:40-60]()

---

# Page: Dashboard and Human-in-the-Loop

# Dashboard and Human-in-the-Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



The Dashboard and Human-in-the-Loop (HITL) subsystem provides a web-based interface for live monitoring and interactive control of the LongHorizon-Harness orchestration process. It bridges the gap between autonomous agent execution and human oversight by providing real-time visualization of the Manage-Execute-Audit (MEA) loop and establishing formal "gates" where human operators can approve progress, resolve failures, or inject new instructions.

### System Interaction Overview

The dashboard functions by asynchronously observing the `log_dir` of active or completed runs [src/lh_harness/dashboard/state.py:73-77](). It exposes this state via a REST API, allowing the frontend to render the multi-role trajectories, audit reports, and task status.

The following diagram illustrates how the dashboard components interact with the core orchestration logic:

**Dashboard and Orchestration Interaction**
```mermaid
graph TD
    subgraph "Orchestration Space (Python)"
        Manager["manager.py:Manager"]
        Gate["gate.py:make_human_hook"]
        Rules["rules.py:ApprovalRules"]
    end

    subgraph "Dashboard Subsystem (Code Entities)"
        Server["server.py:ThreadingHTTPServer"]
        DState["state.py:DashboardState"]
        Handle["server.py:DashboardHandle"]
    end

    subgraph "Human Interface"
        WebUI["Browser: /api/state"]
        Operator["Human Operator"]
    end

    Manager -- "calls hook" --> Gate
    Gate -- "checks" --> Rules
    Gate -- "blocks & waits" --> DState
    DState -- "reads logs" --> Manager
    
    WebUI -- "GET /api/state" --> Handle
    Handle -- "accesses" --> DState
    WebUI -- "POST /api/approvals/{id}/resolve" --> Handle
    Handle -- "updates" --> DState
    DState -- "releases lock" --> Gate
    
    Operator -- "Approves/Rejects/Injects" --> WebUI
```
Sources: [src/lh_harness/dashboard/server.py:17-45](), [src/lh_harness/dashboard/state.py:33-55](), [src/lh_harness/dashboard/gate.py:98-115]()

---

### Dashboard HTTP Server
The dashboard is served by a `ThreadingHTTPServer` [src/lh_harness/dashboard/server.py:176-180]() that hosts both a REST API and static assets. It provides endpoints for retrieving the current task state, inspecting specific round artifacts, and resolving human-in-the-loop approvals. The server is typically initialized via `start_dashboard()` [src/lh_harness/dashboard/server.py:183-196]().

Key capabilities include:
*   **Live Monitoring**: Fetching the global state of the harness, including active runs and episode budgets.
*   **Trajectory Inspection**: Accessing the raw input/output logs for Manager, Executor, and Auditor roles.
*   **Action Injection**: Sending `carryover_instructions` to the Manager to steer the agent's next round.

For implementation details on API routes and static serving, see [Dashboard HTTP Server](#5.1).

Sources: [src/lh_harness/dashboard/server.py:183-207](), [src/lh_harness/dashboard/server.py:47-95]()

---

### State Management and Approval Records
The `DashboardState` class acts as the central synchronization point [src/lh_harness/dashboard/state.py:33-35](). It maintains a thread-safe registry of `Approval` records [src/lh_harness/dashboard/state.py:19-30](), which represent blocking requests for human intervention.

**State Entity Mapping**
```mermaid
graph LR
    subgraph "Data Entities (types.py / state.py)"
        AppReq["Approval (Dataclass)"]
        AppOpt["ApprovalOption (Dataclass)"]
        DState["DashboardState (Class)"]
    end

    subgraph "Filesystem (log_dir)"
        EventLog["events.jsonl"]
        RoundLog["round_n/manager.log"]
    end

    DState -- "holds" --> AppReq
    AppReq -- "contains" --> AppOpt
    DState -- "watches" --> EventLog
    DState -- "reads" --> RoundLog
```
Sources: [src/lh_harness/dashboard/state.py:19-55](), [src/lh_harness/types.py:105-120]()

The state system allows the UI to:
1.  List all historical and pending approvals.
2.  Switch between different run directories using `select_run()` [src/lh_harness/dashboard/state.py:80-86]().
3.  Generate a `snapshot()` of the current system status for the frontend [src/lh_harness/dashboard/state.py:88-105]().

For details on thread safety and log parsing, see [Dashboard State and Approval System](#5.2).

---

### Human Gate Logic and Rules
Human-in-the-loop triggers are managed by `gate.py` and `rules.py`. The harness uses a "Hook" pattern where the Manager calls `make_human_hook` at the end of each round [src/lh_harness/dashboard/gate.py:98-100](). This hook evaluates `ApprovalRules` to determine if the system should pause for human input.

Triggers include:
*   **Repeated Failure**: Detection of the same error occurring across multiple rounds [src/lh_harness/dashboard/rules.py:18-25]().
*   **Task Completion/Blockage**: When the Manager reports `完成` (Complete) or `阻塞` (Blocked) [src/lh_harness/dashboard/gate.py:53-65]().
*   **Max Rounds Reached**: Preventing infinite loops by gating at the budget limit.

When a gate is triggered, the execution thread enters an `asyncio.Event` wait loop until an operator resolves the `Approval` via the Dashboard UI [src/lh_harness/dashboard/gate.py:117-130]().

For details on trigger templates and instruction injection, see [Human Gate Logic and Approval Rules](#5.3).

Sources: [src/lh_harness/dashboard/gate.py:15-40](), [src/lh_harness/dashboard/rules.py:7-15]()

---

# Page: Dashboard HTTP Server

# 5.1 Dashboard HTTP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Dashboard HTTP Server provides a web-based interface for real-time monitoring and human-in-the-loop interaction during long-horizon task execution. It serves a Single Page Application (SPA) and exposes a REST API that allows operators to inspect the current state of the Manage-Execute-Audit (MEA) loop, review trajectories, and resolve human-approval gates.

## Architecture and Implementation

The server is implemented in `src/lh_harness/dashboard/server.py` using Python's standard `http.server` module. It utilizes a `ThreadingHTTPServer` to handle concurrent API requests without blocking the main orchestration thread.

### Key Components

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Server Factory** | `start_dashboard()` | Initializes the server on a background thread and returns the server instance. [src/lh_harness/dashboard/server.py:166-184]() |
| **Request Handler** | `DashboardHandler` | Routes incoming HTTP requests to API endpoints or static file serving logic. [src/lh_harness/dashboard/server.py:17-163]() |
| **State Provider** | `DashboardState` | A shared object containing the live run data, logs, and pending approvals. [src/lh_harness/dashboard/state.py:22-30]() |

### Data Flow: System to Code Mapping

The following diagram illustrates how an HTTP request is routed through the server components to interact with the harness state.

**Diagram: Dashboard Request Lifecycle**
```mermaid
sequenceDiagram
    participant Browser as "Web Browser (Dashboard UI)"
    participant Server as "ThreadingHTTPServer (server.py)"
    participant Handler as "DashboardHandler (server.py)"
    participant State as "DashboardState (state.py)"
    
    Browser->>Server: GET /api/state
    Server->>Handler: do_GET()
    Handler->>State: snapshot()
    State-->>Handler: Current State JSON
    Handler-->>Browser: 200 OK (JSON Payload)
    
    Browser->>Server: POST /api/approvals/{id}/resolve
    Server->>Handler: do_POST()
    Handler->>State: resolve_approval(id, choice)
    State-->>Handler: Success
    Handler-->>Browser: 200 OK
```
Sources: [src/lh_harness/dashboard/server.py:17-163](), [src/lh_harness/dashboard/state.py:22-110]()

## REST API Endpoints

The `DashboardHandler` implements a variety of endpoints to expose the internal state of the `Manager`.

### GET Endpoints (State & Inspection)

*   **`GET /api/state`**: Returns a full snapshot of the current dashboard state, including the run ID, status, and a list of pending/resolved approvals. [src/lh_harness/dashboard/server.py:65-68]()
*   **`GET /api/round/{n}`**: Retrieves the structured data for a specific round `n`. [src/lh_harness/dashboard/server.py:70-74]()
*   **`GET /api/round/{n}/{name}`**: Retrieves a specific artifact or log file associated with round `n`. [src/lh_harness/dashboard/server.py:76-80]()
*   **`GET /api/round/{n}/trajectory/{role}`**: Returns the full text trajectory (prompt and completion) for a specific role (e.g., `manager`, `gui_executor`) in round `n`. [src/lh_harness/dashboard/server.py:82-88]()

### POST Endpoints (Interaction)

*   **`POST /api/approvals/{id}/resolve`**: Submits a human decision for a pending gate. The request body must contain the `choice` (option ID). [src/lh_harness/dashboard/server.py:126-140]()
*   **`POST /api/inject`**: Allows the operator to inject "carryover instructions" that will be prepended to the Manager's next round. [src/lh_harness/dashboard/server.py:142-149]()
*   **`POST /api/select-run`**: Switches the dashboard's view to a different run directory within the log storage. [src/lh_harness/dashboard/server.py:151-158]()

Sources: [src/lh_harness/dashboard/server.py:63-163]()

## Static File Serving

The server serves the frontend dashboard assets from the `dashboard/static/` directory.

*   **Root Access**: Requests to `/` are automatically redirected to `/index.html`. [src/lh_harness/dashboard/server.py:37-40]()
*   **Resource Mapping**: The `DashboardHandler` looks up files relative to the `static` directory. If a file is not found, it defaults to serving `index.html` to support client-side routing in the SPA. [src/lh_harness/dashboard/server.py:42-61]()

**Diagram: Static Resource Resolution**
```mermaid
graph TD
    Request["HTTP GET /ui/path"] --> IsAPI{"Starts with /api/?"}
    IsAPI -- "Yes" --> API["Route to API Handlers"]
    IsAPI -- "No" --> FileExists{"File exists in static/?"}
    FileExists -- "Yes" --> ServeFile["Serve Static File"]
    FileExists -- "No" --> ServeIndex["Serve static/index.html (SPA Fallback)"]
```
Sources: [src/lh_harness/dashboard/server.py:28-61]()

## Threading and Lifecycle

The dashboard is started via `start_dashboard(state, host, port)`. It initializes a `ThreadingHTTPServer`, which spawns a new thread for each incoming connection. The server itself runs in a dedicated background daemon thread so that it does not prevent the main Python process from exiting, yet remains responsive throughout the duration of the task execution. [src/lh_harness/dashboard/server.py:166-184]()

The `state` object passed to the server is a shared instance of `DashboardState`, which uses internal locks to ensure thread-safe access when the harness updates logs while the dashboard is reading them. [src/lh_harness/dashboard/state.py:22-30]()

Sources: [src/lh_harness/dashboard/server.py:166-184](), [src/lh_harness/dashboard/state.py:22-30]()

---

# Page: Dashboard State and Approval System

# Dashboard State and Approval System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The **Dashboard State and Approval System** manages the live runtime data for the LongHorizon-Harness web interface. It acts as the central repository for execution logs, round-by-round artifacts, and human-in-the-loop (HITL) approval requests. The system is designed to handle multi-run browsing, allowing users to switch between different execution logs while maintaining a consistent state for the current active run.

## Core Data Structures

The system relies on two primary dataclasses to manage human intervention requests: `Approval` and `ApprovalOption`.

### Approval and ApprovalOption
The `Approval` class represents a blocking request sent from the orchestration loop to the dashboard. It contains the context of why the agent stopped and what choices the human operator has.

| Class | Description | Key Fields |
|:---|:---|:---|
| `ApprovalOption` | A single choice presented to the user. | `id`, `text`, `style` (e.g., primary, danger) |
| `Approval` | A complete request for intervention. | `id`, `title`, `message`, `options`, `created_at` |

Sources: [src/lh_harness/dashboard/state.py:11-29]()

## DashboardState Implementation

The `DashboardState` class is the primary state container. It provides thread-safe access to the run data using a `threading.Lock` to prevent race conditions between the HTTP server threads and the orchestration logic.

### State Management and Threading
The state is initialized with a `log_dir`, which it monitors for run directories. It maintains an in-memory map of `Approval` objects and tracks the currently selected run ID.

*   **Locking Strategy**: Every method that accesses or modifies `self.approvals` or `self.selected_run_id` uses `with self._lock:` to ensure data integrity [src/lh_harness/dashboard/state.py:40-42]().
*   **Run Selection**: The `select_run` method allows the UI to pivot between different historical or active runs stored in the filesystem [src/lh_harness/dashboard/state.py:61-66]().

### Data Flow: Natural Language to Code Entity Space

The following diagram illustrates how human-readable concepts (Approvals, Trajectories) map to the internal Python entities within `DashboardState`.

**Figure 1: State Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Human Approval Request'"]
        B["'Execution History'"]
        C["'Agent Thoughts/Logs'"]
    end

    subgraph "Code Entity Space (dashboard/state.py)"
        direction TB
        A1["class Approval"]
        A2["self.approvals: dict[str, Approval]"]
        B1["self.log_dir: Path"]
        B2["select_run(run_id: str)"]
        C1["read_trajectory(round_idx, role)"]
        C2["read_round_artifact(round_idx, filename)"]
    end

    A --- A1
    A1 --- A2
    B --- B1
    B1 --- B2
    C --- C1
    C1 --- C2
```
Sources: [src/lh_harness/dashboard/state.py:18-100]()

## Key Functions

### UI Snapshots
The `snapshot()` method generates a dictionary representation of the current state for the `GET /api/state` endpoint. It includes:
1.  **Runs**: A list of all available run IDs found in the `log_dir` [src/lh_harness/dashboard/state.py:46-51]().
2.  **Active Run**: Details of the currently selected run (status, rounds, task metadata) parsed from `episode_result.json` [src/lh_harness/dashboard/state.py:53-56]().
3.  **Approvals**: A list of all pending `Approval` objects [src/lh_harness/dashboard/state.py:58-59]().

### Artifact Retrieval
The state system provides methods to read specific files from the run directory:
*   **`read_trajectory`**: Fetches the `.jsonl` or `.txt` logs for a specific role (Manager, Executor, Auditor) in a given round [src/lh_harness/dashboard/state.py:82-94]().
*   **`read_round_artifact`**: Reads arbitrary files (like screenshots or generated code) from the `round_{n}` subdirectory [src/lh_harness/dashboard/state.py:96-106]().

### Approval Resolution
When a user clicks a button in the dashboard, the `resolve_approval` method is called. It removes the `Approval` from the internal dictionary and returns the selected `ApprovalOption`. This return value is typically used by `dashboard/gate.py` to resume the orchestration loop.

Sources: [src/lh_harness/dashboard/state.py:75-80]()

## Interaction Logic

The `DashboardState` acts as the bridge between the filesystem (where the harness writes logs) and the web client.

**Figure 2: Data Retrieval and Resolution Flow**
```mermaid
sequenceDiagram
    participant UI as "Web Dashboard (JS)"
    participant DS as "DashboardState (Python)"
    participant FS as "Filesystem (log_dir)"
    participant Gate as "Human Gate (gate.py)"

    Note over UI, FS: State Retrieval
    UI->>DS: snapshot()
    DS->>FS: list directories in log_dir
    DS->>FS: read episode_result.json
    DS-->>UI: return JSON state

    Note over UI, FS: Approval Resolution
    Gate->>DS: add_approval(Approval)
    UI->>DS: resolve_approval(id, option_id)
    DS-->>Gate: return Option
    DS->>DS: remove from self.approvals
```
Sources: [src/lh_harness/dashboard/state.py:44-80](), [src/lh_harness/dashboard/gate.py:76-85]()

## Summary of State Methods

| Method | Purpose | Source |
|:---|:---|:---|
| `add_approval(approval)` | Registers a new blocking request. | [state.py:68-73]() |
| `resolve_approval(id, opt_id)` | Marks an approval as completed and returns the choice. | [state.py:75-80]() |
| `select_run(run_id)` | Switches the dashboard view to a different run directory. | [state.py:61-66]() |
| `read_trajectory(idx, role)` | Reads specific agent logs (e.g., `gui_executor.jsonl`). | [state.py:82-94]() |
| `snapshot()` | Compiles the full UI state for the frontend. | [state.py:44-59]() |

Sources: [src/lh_harness/dashboard/state.py:31-106]()

---

# Page: Human Gate Logic and Approval Rules

# Human Gate Logic and Approval Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This page documents the human-in-the-loop (HITL) intervention system within LongHorizon-Harness. It covers the logic for triggering approval gates, the asynchronous wait loops for human feedback, and the rules governing automated failure detection.

## 1. Overview of the Human Gate System

LongHorizon-Harness uses a "Human Gate" to prevent agents from wasting budget on repetitive failures or to request missing information from a human operator. The gate acts as a synchronization point between the autonomous MEA (Manage-Execute-Audit) loop and the web-based dashboard.

### Key Components
- **`make_human_hook`**: The primary entry point for the orchestration loop to request human intervention [src/lh_harness/dashboard/gate.py:108-111]().
- **`ApprovalRules`**: Logic for determining if a round's outcome necessitates a human gate (e.g., too many failures) [src/lh_harness/dashboard/rules.py:11-12]().
- **Wait Loop**: An asynchronous polling mechanism that pauses the manager until a human provides a resolution via the dashboard [src/lh_harness/dashboard/gate.py:136-153]().

---

## 2. Trigger Classification and Templates

The system classifies triggers into four primary categories, each with a specific UI template and purpose. These templates are defined in `src/lh_harness/dashboard/gate.py`.

| Trigger Type | Code Symbol | Logic / Purpose |
| :--- | :--- | :--- |
| **Completed** | `_Trigger.COMPLETED` | Triggered when the Auditor reports the task is finished. Allows human verification before closing. [src/lh_harness/dashboard/gate.py:17-27]() |
| **Max Rounds** | `_Trigger.MAX_ROUNDS` | Triggered when the `max_rounds` budget is exhausted. [src/lh_harness/dashboard/gate.py:29-39]() |
| **Needs Input** | `_Trigger.NEEDS_INPUT` | Triggered when the Manager explicitly requests user assistance (`请示用户`). [src/lh_harness/dashboard/gate.py:41-52]() |
| **Repeated Failure** | `_Trigger.REPEATED_FAILURE` | Triggered when the same error or lack of progress is detected across multiple rounds. [src/lh_harness/dashboard/gate.py:54-65]() |

### Implementation Detail: Trigger Logic
The `ApprovalRules.check` method evaluates the current `ManagedRound` and `HarnessConfig` to decide if a gate should open.

- **Repeated Failure Detection**: The system maintains a history of round outcomes. If the same failure pattern repeats (determined by `repeated-failure` logic in `rules.py`), it flags the round [src/lh_harness/dashboard/rules.py:38-55]().
- **Classification**: Based on the `RoleNextStep` returned by the Manager, the rule engine classifies the trigger as `needs_input`, `completed`, or `repeated_failure` [src/lh_harness/dashboard/rules.py:14-36]().

Sources: `[src/lh_harness/dashboard/gate.py:15-65]()`, `[src/lh_harness/dashboard/rules.py:11-55]()`

---

## 3. Data Flow: From Trigger to Injection

When a gate is triggered, the orchestrator pauses and waits for a human response. The response can include "Carryover Instructions" which are injected into the next Manager round to guide the agent.

### System Sequence Diagram
The following diagram illustrates the interaction between the `Manager`, the `DashboardState`, and the `Human Gate`.

**Human Gate Approval Flow**
```mermaid
sequenceDiagram
    participant M as manager.py (MEA Loop)
    participant G as dashboard/gate.py
    participant S as dashboard/state.py
    participant U as Web Dashboard (User)

    M->>G: make_human_hook(round_data, config)
    G->>G: check ApprovalRules
    alt Gate Triggered
        G->>S: add_approval(ApprovalRecord)
        S-->>U: GET /api/state (polling)
        U->>U: User views trigger & evidence
        U->>S: POST /api/approvals/{id}/resolve
        S->>G: Set resolution (Action + Instructions)
        G-->>M: Return carryover_instructions
    else No Trigger
        G-->>M: Return None
    end
    M->>M: Inject instructions into next round context
```
Sources: `[src/lh_harness/dashboard/gate.py:108-153]()`, `[src/lh_harness/dashboard/state.py:110-135]()`, `[src/lh_harness/dashboard/server.py:126-141]()`

---

## 4. Implementation Details

### The Approval Wait Loop
The core of the gate is an `async` loop that polls the `DashboardState` for a resolution. This prevents the harness from exiting while waiting for a human.

- **Polling**: The loop checks `state.get_approval(approval_id)` every 1 second [src/lh_harness/dashboard/gate.py:141-143]().
- **Resolution**: Once the user clicks an option in the UI (e.g., "Continue with instructions"), the `Approval` object is updated with a `resolution` [src/lh_harness/dashboard/gate.py:145-152]().

### Carryover Instructions Injection
One of the most critical features of the gate is the ability to provide manual guidance.
- If the user provides text in the dashboard's resolution box, it is captured in `approval.resolution.text` [src/lh_harness/dashboard/state.py:36-40]().
- This text is returned by `make_human_hook` and passed back to the `Manager` [src/lh_harness/dashboard/gate.py:152-153]().
- The `Manager` then includes this text in its next system prompt to ensure the agent follows the human's advice [src/lh_harness/manager.py:220-235]().

### Repeated Failure Detection
The `ApprovalRules` class uses a simple but effective heuristic to detect loops:
- It tracks the last $N$ audit reports.
- If the auditor repeatedly flags the same issue (e.g., "File not found") without the executor fixing it, the `REPEATED_FAILURE` trigger is activated [src/lh_harness/dashboard/rules.py:45-55]().

**Entity Mapping: Logic to Code**
```mermaid
graph TD
    subgraph "Logic Space"
        A["Failure Detection"]
        B["User Intervention"]
        C["Context Injection"]
    end

    subgraph "Code Space"
        A1["ApprovalRules.check()"]
        A2["dashboard/rules.py"]
        B1["make_human_hook()"]
        B2["dashboard/gate.py"]
        C1["carryover_instructions"]
        C2["manager.py"]
    end

    A --- A1
    A1 --- A2
    B --- B1
    B1 --- B2
    C --- C1
    C1 --- C2
```

Sources: `[src/lh_harness/dashboard/gate.py:108-153]()`, `[src/lh_harness/dashboard/rules.py:11-55]()`, `[src/lh_harness/dashboard/state.py:25-50]()`

---

# Page: Evaluation Suites

# Evaluation Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [eval/OSWorldv2-harness/.gitignore](eval/OSWorldv2-harness/.gitignore)

</details>



The `eval/` directory contains specialized benchmark evaluation harnesses designed to measure the performance of long-horizon agents. These suites leverage the core `lh-harness` orchestration to execute complex tasks across desktop and terminal environments.

The project provides two primary evaluation suites: **WeaveBench-harness** and **OSWorldv2-harness**. Both suites utilize a shared compatibility package, `cua-harness`, which provides a unified interface for agent interaction and environment management during benchmark runs.

### Directory Structure

```mermaid
graph TD
    "eval/" --> "WeaveBench-harness/"
    "eval/" --> "OSWorldv2-harness/"
    "eval/" --> "cua-harness/"
    
    subgraph "Benchmark Suites"
        "WeaveBench-harness/"
        "OSWorldv2-harness/"
    end
    
    subgraph "Shared Utilities"
        "cua-harness/"
    end
    
    "WeaveBench-harness/" -.-> "uses" .-> "cua-harness/"
    "OSWorldv2-harness/" -.-> "uses" .-> "cua-harness/"
```
**Sources:** [README.md:152-160](), [README.zh-CN.md:152-160]()

---

### WeaveBench Harness

The **WeaveBench-harness** is used to evaluate agents on the WeaveBench benchmark, which consists of 114 long-horizon hybrid tasks [README.md:154-155](). These tasks span 8 distinct domains, including Web Frontend, Data Analysis, and Operations [README.md:105-115]().

Key features include:
*   **Hybrid Workflows:** Tasks require seamless switching between GUI (browser/desktop) and CLI (terminal) operations.
*   **Agent-as-Judge Scoring:** Utilizes automated evaluation logic to determine task success.
*   **Reproduction Scripts:** Includes specialized scripts for both smoke tests and full benchmark runs.
*   **Environment Requirements:** Requires a robust setup including KVM, Docker, QEMU, and Node.js for full environment emulation.

For details, see [WeaveBench Harness](#6.1).

**Sources:** [README.md:105-115](), [README.md:154-155]()

---

### OSWorld-V2 Harness

The **OSWorldv2-harness** integrates the pinned `osworld-v2-2026.06.24` release, featuring 108 tasks focused on desktop operating system interactions [README.md:156-157](). It uses a hybrid runner (`osworld_v2_hybrid`) to coordinate between the benchmark's requirements and the `lh-harness` orchestration loop.

Key features include:
*   **Flexible Infrastructure:** Supports multiple VM providers including Docker (with KVM), VMware, and AWS.
*   **Task Class System:** Organizes benchmarks into structured classes for consistent execution and measurement.
*   **Analysis Skills:** Provides specialized `.claude` and `.codex` skills for automated task analysis and trajectory auditing.
*   **Service Integration:** Includes support for GitLab-backed tasks and mocked web environments to simulate real-world service dependencies.

For details, see [OSWorld-V2 Harness](#6.2).

**Sources:** [README.md:156-157](), [eval/OSWorldv2-harness/.gitignore:40-46]()

---

### Performance Overview

The following table summarizes the performance gains achieved by applying the LongHorizon-Harness orchestration to standard agent backends (e.g., Claude Code with Qwen 3.7-Plus) across these suites.

| Benchmark | Metric | Baseline (Agent Only) | **With LH-Harness** | Improvement |
| :--- | :--- | :---: | :---: | :---: |
| **WeaveBench** | Pass Rate | 51.8% | **80.7%** | **+28.9%** |
| **OSWorld 2.0** | Binary Success | 2.8% | **8.3%** | **3.0x** |
| **Terminal-Bench 2.1** | Success Rate | 69.7% | **77.2%** | **+7.5%** |

**Sources:** [README.md:152-160](), [README.zh-CN.md:125-143]()

---

# Page: WeaveBench Harness

# WeaveBench Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/harness_perf.png](assets/harness_perf.png)

</details>



The WeaveBench harness is a comprehensive evaluation suite designed to benchmark long-horizon agents across complex, hybrid computer tasks. It comprises 114 tasks spanning 8 distinct domains, requiring agents to seamlessly transition between Graphical User Interface (GUI) and Command Line Interface (CLI) operations. The harness utilizes an **Agent-as-Judge** scoring mechanism to verify task completion in real-world environments.

## Overview and Task Domains

WeaveBench evaluates the ability of agents to operate a computer like a human, performing tasks that may span dozens of hours without state drift [README.md:7-9](). The tasks are categorized into the following domains:

| Domain | Scope of Tasks |
| :--- | :--- |
| **Web Frontend** | Developing, fixing, and validating websites via browsers and code [README.md:107](). |
| **Data Analysis** | Processing data, producing charts, and checking visual deliverables [README.md:108](). |
| **Operations** | Investigating logs, network performance, and repairing systems [README.md:109](). |
| **Design** | Editing visual assets and verifying visual quality [README.md:110](). |
| **Games** | Building and debugging interactive applications [README.md:111](). |
| **Documents** | Editing slide decks and documents (formatting, layout, content) [README.md:112](). |
| **Spatial Reasoning** | Geometry, precise placement, and 3D operations [README.md:113](). |
| **Desktop/System** | Multi-application workflows involving system settings and files [README.md:114](). |

**Sources:** [README.md:7-114]()

## System Architecture

The WeaveBench harness is built upon the **CUA-Harness** runner, which implements a role-based orchestration logic to prevent state drift during long-horizon execution.

### Logic Flow: Natural Language to Execution

The following diagram illustrates how a natural language task description is transformed into executable actions and verified within the WeaveBench environment.

**Diagram: Task Execution and Verification Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        TaskDesc["Task Description (@task.md)"]
        Goal["Original Goal"]
    end

    subgraph "CUA-Harness Logic (Code Entity Space)"
        Manager["manager.py: Manager Role"]
        Executor["adapters/base.py: Executor Role"]
        Auditor["auditor_agent.py: Auditor Role"]
        State["types.py: EpisodeResult / TaskState"]
    end

    subgraph "Execution Environment"
        Env["environment/base.py: Environment"]
        GUI["GUI Interaction (MCP Server)"]
        CLI["CLI Interaction (Terminal)"]
    end

    TaskDesc --> Manager
    Manager -- "Maintains" --> Goal
    Manager -- "Determines Next Step" --> Executor
    Executor -- "exec()" --> Env
    Env -- "Computer Use" --> GUI
    Env -- "Shell Commands" --> CLI
    
    GUI & CLI -- "Artifacts/Logs" --> Auditor
    Auditor -- "AuditReport" --> Manager
    Manager -- "Update State" --> State
```
**Sources:** [README.md:43-53](), [README.md:88-95]()

## Environment Requirements

WeaveBench requires a robust infrastructure to support hybrid GUI+CLI tasks. The environment setup is handled via the `skills/` directory for agent initialization.

*   **Virtualization:** Supports KVM (Kernel-based Virtual Machine) and QEMU for isolated OS execution.
*   **Containerization:** Supports Docker for CLI-heavy tasks and reproducible environments [README.md:93]().
*   **Runtime:** Node.js is required for certain MCP (Model Context Protocol) server interactions.
*   **Remote Access:** Supports `ssh://` and `docker://` connection schemes for executing tasks on remote or containerized hosts [README.md:93]().

**Sources:** [README.md:72-80](), [README.md:93]()

## Reproduction and Scripts

The harness includes scripts for both quick validation and full-scale benchmarking.

### Run Modes
1.  **Smoke Test:** A minimal run to verify that the environment, agent adapters (e.g., `claude_code`, `codex`), and MCP servers are correctly configured.
2.  **Full Benchmark:** Executes the complete set of 114 tasks. Results are stored in a structured directory format: `runs/<run-id>/`.

### Data Flow for Results
The system generates a persistent record of the agent's trajectory to ensure auditability.

| Entity | Description |
| :--- | :--- |
| **Task State** | Initial goal, requirements, and verified progress [README.md:199](). |
| **Event Stream** | A chronological log of all events during the run [README.md:200](). |
| **Audit Reports** | Evidence and conclusions from the Auditor role for every round [README.md:201](). |
| **Workspace** | The actual files and artifacts produced during execution [README.md:203](). |

**Sources:** [README.md:195-204]()

## Agent-as-Judge Scoring

WeaveBench moves beyond simple binary success metrics by employing an **Auditor** role that acts as an independent judge.

**Diagram: Auditor Verification Logic**
```mermaid
sequenceDiagram
    participant E as Executor (Agent)
    participant Env as Environment (Real OS)
    participant A as Auditor (Judge)
    participant M as Manager (State)

    E->>Env: Performs actions (GUI/CLI)
    Env-->>A: Provides Files, Logs, Screenshots
    A->>A: Inspects evidence against requirements
    A->>M: Returns AuditReport (Success/Failure/Rework)
    Note over M: Only verified progress enters long-term state
```

This mechanism ensures that even if an agent's context is refreshed or an action fails, the system retains previously verified progress [README.md:53]().

**Sources:** [README.md:45-53](), [README.md:191-193]()

---

# Page: OSWorld-V2 Harness

# OSWorld-V2 Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/OSWorldv2-harness/.gitignore](eval/OSWorldv2-harness/.gitignore)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/SKILL.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/SKILL.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/SKILL.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/SKILL.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/migrate-osworld-agent/SKILL.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/migrate-osworld-agent/SKILL.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/SKILL.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/SKILL.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-task/SKILL.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-task/SKILL.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-traj/SKILL.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-traj/SKILL.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/migrate-osworld-agent/SKILL.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/migrate-osworld-agent/SKILL.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/SKILL.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/SKILL.md)
- [eval/OSWorldv2-harness/OSWorld-V2/README.md](eval/OSWorldv2-harness/OSWorld-V2/README.md)
- [eval/OSWorldv2-harness/OSWorld-V2/benchmark_releases/osworld-v2-2026.06.24.json](eval/OSWorldv2-harness/OSWorld-V2/benchmark_releases/osworld-v2-2026.06.24.json)
- [eval/OSWorldv2-harness/OSWorld-V2/desktop_env/__init__.py](eval/OSWorldv2-harness/OSWorld-V2/desktop_env/__init__.py)

</details>



The OSWorld-V2 Harness integration provides a high-fidelity desktop evaluation environment for agents within the LongHorizon-Harness. It is based on a pinned release of the [OSWorld-V2 benchmark](https://github.com/xlang-ai/OSWorld-V2) (version `osworld-v2-2026.06.24`), which includes 108 tasks across diverse domains. This harness allows agents to interact with a full Linux desktop environment using both GUI and CLI modalities.

### Component Relationship Overview

The following diagram illustrates how the OSWorld-V2 benchmark entities map to the execution infrastructure and the harness's management skills.

**OSWorld-V2 Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Task Definition)"
        T1["Task Instruction"]
        T2["Evaluation Logic"]
    end

    subgraph "Code Entity Space (Execution & Analysis)"
        TC["task_class/task_*.py"]
        DE["DesktopEnv (desktop_env/__init__.py)"]
        SK["setup-osworld skill"]
        AT["analyze-task skill"]
        ATR["analyze-traj skill"]
    end

    subgraph "Infrastructure Providers"
        PV_D["Docker (KVM)"]
        PV_A["AWS (AMI)"]
        PV_V["VMware/Other"]
    end

    T1 --> TC
    T2 --> TC
    TC --> DE
    DE --> PV_D
    DE --> PV_A
    DE --> PV_V
    SK --> PV_D
    SK --> PV_A
    AT --> TC
    ATR --> DE
```
Sources: [eval/OSWorldv2-harness/OSWorld-V2/README.md:71-76](), [eval/OSWorldv2-harness/OSWorld-V2/benchmark_releases/osworld-v2-2026.06.24.json:25-48](), [eval/OSWorldv2-harness/OSWorld-V2/desktop_env/__init__.py:1-2]()

### Key Features

*   **Pinned Benchmark Release**: Uses the `osworld-v2-2026.06.24` release, ensuring reproducibility across 108 tasks [eval/OSWorldv2-harness/OSWorld-V2/benchmark_releases/osworld-v2-2026.06.24.json:1-26]().
*   **Hybrid Runner**: Implements the `osworld_v2_hybrid` experiment, which combines GUI actions with the MEA (Manage-Execute-Audit) loop [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/SKILL.md:38-39]().
*   **Multi-Provider Support**: Supports local execution via **Docker** (using KVM) and large-scale evaluation via **AWS** (using AMIs) [eval/OSWorldv2-harness/OSWorld-V2/README.md:71-76]().
*   **Integrated Services**: Includes support for self-hosted **GitLab** and mocked **OSWorld-web** servers to support complex web-based tasks [eval/OSWorldv2-harness/OSWorld-V2/README.md:80-97]().
*   **AI-Assisted Management**: Provides specialized skills for Claude and Codex agents to automate environment setup, task analysis, and trajectory review [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/SKILL.md:2-4]().

### Workflow and Skills

The harness utilizes a set of `.claude` and `.codex` skills to bridge the gap between high-level evaluation goals and low-level system commands.

**Skill Interaction Diagram**
```mermaid
flowchart LR
    subgraph "Management Skills"
        S1["setup-osworld"]
        S2["migrate-osworld-agent"]
    end

    subgraph "Evaluation Skills"
        E1["analyze-task"]
        E2["analyze-traj"]
    end

    S1 -->|"Provision VM"| E1
    E1 -->|"Run Task"| E2
    S2 -->|"New Agent"| E1
```
Sources: [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/SKILL.md:2-4](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/SKILL.md:2-4](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/SKILL.md:2-4]()

#### OSWorld-V2 Setup and Providers
This component handles the provisioning of the virtualized environments. It manages Docker/KVM configurations, AWS network resources (VPC, subnets), and the deployment of supporting services like GitLab and mocked websites.
For details, see [OSWorld-V2 Setup and Providers](#6.2.1).

#### OSWorld-V2 Task Analysis and Trajectory Skills
These skills allow for deep inspection of benchmark tasks and agent performance. `analyze-task` validates task feasibility and evaluation functions, while `analyze-traj` processes logs to identify error patterns and strategy differences (e.g., GUI vs. CLI efficiency).
For details, see [OSWorld-V2 Task Analysis and Trajectory Skills](#6.2.2).

### Benchmark Manifest
The harness relies on a structured JSON manifest to pin all dependencies.

| Field | Description | Source |
| :--- | :--- | :--- |
| `osworld_code` | Repository and tag for the core OSWorld-V2 logic | [osworld-v2-2026.06.24.json:6-9]() |
| `website_code` | Repository for the mocked website services | [osworld-v2-2026.06.24.json:10-13]() |
| `tasks` | Gated Hugging Face dataset for task classes | [osworld-v2-2026.06.24.json:14-18]() |
| `provider_images` | Specific AMI IDs (AWS) and QCOW2 artifacts (Docker) | [osworld-v2-2026.06.24.json:27-48]() |

Sources: [eval/OSWorldv2-harness/OSWorld-V2/benchmark_releases/osworld-v2-2026.06.24.json:1-50]()

---

# Page: OSWorld-V2 Setup and Providers

# OSWorld-V2 Setup and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/common.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/common.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/gitlab.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/gitlab.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-aws.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-aws.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-docker.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-docker.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/proxy.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/proxy.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/unsupported-providers.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/unsupported-providers.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/verify.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/verify.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/website.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/website.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/common.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/common.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/gitlab.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/gitlab.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/provider-aws.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/provider-aws.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/provider-docker.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/provider-docker.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/proxy.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/proxy.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/unsupported-providers.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/unsupported-providers.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/verify.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/verify.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/website.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/website.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.envrc](eval/OSWorldv2-harness/OSWorld-V2/.envrc)
- [eval/OSWorldv2-harness/OSWorld-V2/.mise.toml](eval/OSWorldv2-harness/OSWorld-V2/.mise.toml)
- [eval/OSWorldv2-harness/OSWorld-V2/.python-version](eval/OSWorldv2-harness/OSWorld-V2/.python-version)

</details>



This page details the environment configuration and infrastructure requirements for the OSWorld-V2 evaluation suite within the LongHorizon-Harness. It covers the multi-provider architecture (Docker, AWS, VMware), proxy management, and the auxiliary services (GitLab, Mocked Websites) required for hybrid GUI+CLI tasks.

## Toolchain and Repository Configuration

The OSWorld-V2 environment utilizes a modern Python toolchain centered around `uv` for dependency management and `mise` or `direnv` for environment orchestration.

### Environment Management
- **Python Version**: Managed via `.python-version` [eval/OSWorldv2-harness/OSWorld-V2/.python-version:1-1]().
- **Tool Activation**: `.mise.toml` and `.envrc` are used to automate the loading of `uv` environments and environment variables [eval/OSWorldv2-harness/OSWorld-V2/.mise.toml:1-5](), [eval/OSWorldv2-harness/OSWorld-V2/.envrc:1-3]().
- **Dependency Sync**: Base setup is performed via `uv sync`, with an optional `--extra full` flag for heavy OCR or v1 compatibility stacks [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/common.md:39-49]().

### The `setup-osworld` Skill
Automated setup is handled by the `setup-osworld` skill (available for Claude and Codex agents). This skill performs repository integrity checks, verifies local tools (`git`, `uv`, `ssh`, `curl`), and generates a `.osworld-setup-exports.sh` file containing environment variables for the current session [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/common.md:10-35](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/common.md:58-63]().

**Sources:** [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/common.md:1-80](), [eval/OSWorldv2-harness/OSWorld-V2/.python-version:1-1](), [eval/OSWorldv2-harness/OSWorld-V2/.mise.toml:1-5]().

## VM Providers

OSWorld-V2 supports multiple backends for hosting the desktop environment. The harness interacts with these through provider-specific managers.

### Docker Provider
The Docker provider is the preferred local execution method. It requires a Linux host with KVM support [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-docker.md:17-17]().

- **KVM Verification**: Checked via `/proc/cpuinfo` (looking for `vmx` or `svm` flags) and existence of `/dev/kvm` [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-docker.md:33-38]().
- **Image Management**: Images are pulled from Hugging Face. Mirroring can be configured via `HF_ENDPOINT` [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-docker.md:54-61]().
- **Implementation**: Managed by `desktop_env.providers.docker.manager` [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-docker.md:11-11]().

### AWS Provider
Used for cloud-scale evaluation. It requires an authenticated AWS CLI and specific network infrastructure [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-aws.md:27-35]().

- **Network Stack**: Requires a VPC, Public Subnet, and Internet Gateway. Security groups must allow SSH (22), HTTP (80), NoVNC (5910), and OSWorld services (5000, 8006, 8080) [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-aws.md:72-122](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-aws.md:170-180]().
- **Logic**: Handled by `desktop_env.providers.aws.manager.py` and `provider.py` [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-aws.md:11-12]().

### VMware and Other Providers
While `vmware` and `virtualbox` are supported by the underlying OSWorld-V2 code, the `setup-osworld` automation skill currently marks them as "unsupported" for automated provisioning, requiring manual configuration following `docs/PROVIDER_SETUP.md` [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/unsupported-providers.md:1-14]().

**Sources:** [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-docker.md:1-82](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-aws.md:1-180](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/unsupported-providers.md:1-18]().

## Auxiliary Services

Many OSWorld-V2 tasks require external web services to simulate real-world workflows (e.g., managing a GitLab repo or booking travel).

### GitLab Service
Used for software development and DevOps tasks.
- **Deployment**: Typically deployed via `docker compose` using the `Task-Web/gitlab` repository [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/gitlab.md:6-10]().
- **Authentication**: Requires a `GITLAB_PRIVATE_TOKEN` and `GITLAB_URL`. The setup skill can auto-generate these and verify connectivity via the `/api/v4/user` endpoint [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/gitlab.md:27-31](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/gitlab.md:162-167]().

### Mocked Websites (OSWorld-Web)
A collection of mocked sites (e.g., `mailhub`, `travelhubpro`) used for browser-based tasks.
- **Host Suffix**: Managed via `WEBSITE_HOST_SUFFIX`. This can point to a hosted team server (e.g., `web.hku.icu`) or a local/self-hosted instance using `nip.io` [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/website.md:21-25](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/website.md:142-147]().
- **Stack**: Built with Caddy and Docker Compose [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/website.md:47-50]().

### Proxy Configuration
OSWorld-V2 supports task-scoped proxies to handle external traffic requirements.
- **Task-Scoped Proxy**: Configured via a JSON array (e.g., `dataimpulse.json`) containing host, port, and credentials [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/proxy.md:23-45]().
- **Implementation**: The `ProxyPool` class in `desktop_env.providers.aws.proxy_pool` loads these settings [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/proxy.md:61-66]().

**Sources:** [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/gitlab.md:1-180](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/website.md:1-181](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/proxy.md:1-108]().

## Implementation Diagrams

### Provider and Service Orchestration
The following diagram illustrates how the setup skill coordinates the provisioning of infrastructure and auxiliary services.

**Infrastructure Setup Data Flow**
```mermaid
graph TD
    subgraph "Setup Skill (setup-osworld)"
        A["Common Setup (common.md)"] --> B{"Provider Selection"}
        B -- "docker" --> C["Docker Provider (provider-docker.md)"]
        B -- "aws" --> D["AWS Provider (provider-aws.md)"]
        
        C --> E["KVM & Docker Info Check"]
        D --> F["AWS CLI & VPC/SG Creation"]
        
        E --> G["Auxiliary Services"]
        F --> G
        
        subgraph "Services Provisioning"
            G --> H["GitLab (gitlab.md)"]
            G --> I["Mocked Sites (website.md)"]
            G --> J["Proxy (proxy.md)"]
        end
        
        H --> K["Verification (verify.md)"]
        I --> K
        J --> K
        K --> L[".osworld-setup-exports.sh"]
    end
```
**Sources:** [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/common.md:58-63](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/verify.md:69-91]().

### Code Entity Association: Provider Management
This diagram bridges the setup documentation to the specific Python classes and files responsible for execution.

**Provider Logic Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concept"
        N1["Docker Backend"]
        N2["AWS Cloud Backend"]
        N3["Proxy Management"]
        N4["Environment Initialization"]
    end

    subgraph "Code Entity Space"
        E1["desktop_env.providers.docker.provider.DockerProvider"]
        E2["desktop_env.providers.aws.provider.AWSProvider"]
        E3["desktop_env.providers.aws.proxy_pool.ProxyPool"]
        E4["desktop_env.desktop_env.DesktopEnv"]
    end

    N1 --- E1
    N2 --- E2
    N3 --- E3
    N4 --- E4

    E1 --- F1["desktop_env/providers/docker/manager.py"]
    E2 --- F2["desktop_env/providers/aws/manager.py"]
    E3 --- F3["evaluation_examples/settings/proxy/dataimpulse.json"]
```
**Sources:** [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-docker.md:75-75](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-aws.md:11-12](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/proxy.md:61-66](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/verify.md:8-9]().

## Verification Procedures

After setup, the following checks are performed to ensure the environment is ready for evaluation:

| Component | Verification Command | Expected Result |
| :--- | :--- | :--- |
| **Core Lib** | `import desktop_env` | Success [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/verify.md:8-9]() |
| **Docker** | `docker info` | Container runtime active [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/verify.md:26-26]() |
| **AWS** | `aws sts get-caller-identity` | Valid IAM credentials [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/verify.md:17-17]() |
| **GitLab** | `curl ... /api/v4/user` | 200 OK with valid token [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/verify.md:49-51]() |
| **Websites** | `curl ... mailhub.$WEBSITE_HOST_SUFFIX` | Reachable mocked site [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/verify.md:38-39]() |

**Sources:** [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/verify.md:1-106]().

---

# Page: OSWorld-V2 Task Analysis and Trajectory Skills

# OSWorld-V2 Task Analysis and Trajectory Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/SKILL.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/SKILL.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/prompts/analyze-single-task.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/prompts/analyze-single-task.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/task-check-report.schema.json](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/task-check-report.schema.json)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/SKILL.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/SKILL.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-full-run.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-full-run.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-single-traj.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-single-traj.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/cua-harness.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/cua-harness.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-task/SKILL.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-task/SKILL.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-task/prompts/analyze-single-task.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-task/prompts/analyze-single-task.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-task/task-check-report.schema.json](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-task/task-check-report.schema.json)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-traj/SKILL.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-traj/SKILL.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-traj/prompts/analyze-full-run.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-traj/prompts/analyze-full-run.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-traj/prompts/analyze-single-traj.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-traj/prompts/analyze-single-traj.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/cua-harness.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/cua-harness.md)

</details>



This section documents the specialized skill sets integrated into the `OSWorldv2-harness` for both **Claude Code** and **Codex** agents. These skills facilitate automated validation of benchmark tasks and deep-dive analysis of agent trajectories to identify failure modes and strategy patterns.

## Overview of Skills Architecture

The harness provides two primary skill categories located in the `.claude/skills/` and `.codex/skills/` directories of the `OSWorld-V2` evaluation suite. These skills are designed to be used by LLM-based agents to perform meta-analysis on the benchmark itself or on the results of an evaluation run.

### Task Analysis Workflow (analyze-task)

The `analyze-task` skill is responsible for verifying the integrity of OSWorld tasks before or after execution. It focuses on feasibility (can the task be solved?) and evaluator correctness (does the scoring function work?).

**Natural Language to Code Entity Space: Task Analysis**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["'Is this task solvable?'"]
        Eval["'Is the evaluator buggy?'"]
    end

    subgraph "Code Entity Space"
        SKILL[".claude/skills/analyze-task/SKILL.md"]
        Prompt["prompts/analyze-single-task.md"]
        Schema["task-check-report.schema.json"]
        TaskClass["evaluation_examples/task_class/task_ID.py"]
        
        SKILL -->|Orchestrates| Prompt
        Prompt -->|Inspects| TaskClass
        Prompt -->|Validates Against| Schema
    end

    Task -.-> SKILL
    Eval -.-> SKILL
```

**Key Components:**
*   **Parallel Execution**: If multiple tasks are provided, the skill instructs the agent to use subagents to analyze them in parallel, saving reports under `check/<task_id>/` [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/SKILL.md:8-10]().
*   **Feasibility Check**: Agents must reconstruct the "Agent-Visible Context," including downloaded files, launched apps, and environment modifications, to judge if the instruction is solvable [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/prompts/analyze-single-task.md:21-39]().
*   **Evaluator Validation**: Agents are required to generate test cases for the `evaluate` function, ensuring at least one case gets a full score and "doing nothing" results in zero [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/prompts/analyze-single-task.md:44-55]().
*   **Structured Reporting**: The skill enforces a strict JSON schema for machine readability and a Markdown format for human review [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/task-check-report.schema.json:1-11]().

**Sources:** [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/SKILL.md:1-11](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/prompts/analyze-single-task.md:1-93](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/task-check-report.schema.json:1-268]()

---

## Trajectory Analysis (analyze-traj)

The `analyze-traj` skill processes the artifacts produced during a harness run to derive actionable insights into agent performance.

### Data Flow: From Trajectory to Insight

```mermaid
graph LR
    subgraph "Artifact Space"
        TRAJ["traj.jsonl"]
        LOGS["eval.log / setup.log"]
        IMG["step_*.png"]
        RES["result.json"]
    end

    subgraph "Skill Processing"
        Single["analyze-single-traj.md"]
        Full["analyze-full-run.md"]
    end

    subgraph "Output Space"
        TaskRep["analysis_task_ID.md"]
        RunRep["analysis_report.md"]
    end

    TRAJ & LOGS & IMG & RES --> Single
    Single --> TaskRep
    TaskRep --> Full
    Full --> RunRep
```

### Single Trajectory Analysis
The `analyze-single-traj.md` prompt guides the agent to:
1.  **Reconstruct Strategy**: Group `traj.jsonl` steps into logical phases rather than listing every click [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-single-traj.md:77-80]().
2.  **Identify Failure Modes**: Distinguish between strategy errors, implementation bugs, and environment mismatches [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-single-traj.md:86-90]().
3.  **Partial Reward Analysis**: Extract partial reward definitions from the task's Python class and map agent progress against them [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-single-traj.md:94-97]().

### Full Run Synthesis
The `analyze-full-run.md` prompt aggregates individual task reports into a comprehensive `analysis_report.md`. It generates:
*   **Error Taxonomy**: Categories derived from actual task failures rather than generic labels [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-full-run.md:36-42]().
*   **Code vs GUI Comparison**: Analysis of which strategy (CLI tools vs. GUI interaction) proved more effective for specific task domains [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-full-run.md:49-53]().

**Sources:** [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/SKILL.md:1-13](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-single-traj.md:1-112](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-full-run.md:1-73]()

---

## CUA-Harness Reference Integration

The `cua-harness.md` reference provides the technical constraints and setup procedures required for the hybrid GUI+CLI experiments. This document is used by agents during the `setup-osworld` skill to ensure environment parity.

### Environment Constraints
*   **Release Alignment**: Must use release `osworld-v2-2026.06.24` for all core components [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/cua-harness.md:18-23]().
*   **Disk Configuration**: Requires a 120GB resized Docker QCOW2 image (`osworld-v2-ubuntu-x86-120G.qcow2`) to accommodate heavy runtime assets like Claude Code [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/cua-harness.md:49-59]().
*   **Runtime Assets**: Specifically checks for the presence of the `computer_mcp` server and `claudecode_patches` [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/cua-harness.md:24-31]().

### Required Environment Variables
The reference document specifies mandatory variables that the agent must request from the user, including `AIHUB_ANTHROPIC_BASE_URL`, `LITELLM_API_KEY`, and image proxy templates [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/cua-harness.md:71-81]().

**Sources:** [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/cua-harness.md:1-115]()

---

# Page: Infrastructure and Release

# Infrastructure and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)

</details>



This section covers the lifecycle management of the **LongHorizon-Harness** codebase, including its packaging configuration, automated CI/CD pipelines, and local development environment setup. The project utilizes modern Python standards (PEP 639, PEP 621) and GitHub Actions to ensure reproducible builds and secure releases to PyPI.

## Infrastructure Overview

The project infrastructure is designed to support both rapid local iteration and stable versioned releases. It bridges the gap between the "Natural Language Space" (where task instructions and role prompts reside) and the "Code Entity Space" (where agents and environments are orchestrated) by providing a consistent toolchain for building, testing, and deploying the harness.

### Codebase Infrastructure Components

The following diagram illustrates how the infrastructure components interact with the source code and external registries.

**Infrastructure Component Interaction**
```mermaid
graph TD
    subgraph "Local Development"
        A[".gitignore"] --> B["Local Workspace"]
        C["pyproject.toml"] --> B
        D["*.mcp.json"] --> B
    end

    subgraph "CI/CD Pipeline (GitHub Actions)"
        E[".github/workflows/release.yml"]
        F["build job"]
        G["pypi job"]
        H["github-release job"]
        
        E --> F
        F -- "Artifacts (dist/)" --> G
        G -- "OIDC Trusted Publishing" --> I["PyPI (lh-harness)"]
        G --> H
        H -- "Release Notes" --> J["GitHub Releases"]
    end

    B -- "git push tag v*" --> E
```
**Sources:** [.github/workflows/release.yml:1-93](), [.gitignore:1-37]()

---

## [Release Pipeline](#7.1)

The release process is fully automated via GitHub Actions, triggered by version tags (e.g., `v1.2.3`). The pipeline ensures that the package version defined in `pyproject.toml` strictly matches the git tag before proceeding with publication.

### Key Pipeline Features
*   **Automated Validation**: Uses `tomllib` to extract the project version and compare it against the `GITHUB_REF_NAME` to prevent version mismatch [ .github/workflows/release.yml:37-46 ]().
*   **Strict Metadata Checks**: Employs `twine >= 7` to validate PEP 639 license metadata and ensure descriptions render correctly on PyPI [ .github/workflows/release.yml:28-35 ]().
*   **Trusted Publishing**: Utilizes OpenID Connect (OIDC) for PyPI publication, eliminating the need for long-lived API tokens [ .github/workflows/release.yml:62-73 ]().
*   **Release Synchronization**: A concurrency group `release-${{ github.ref }}` prevents duplicate or overlapping release runs [ .github/workflows/release.yml:12-14 ]().

For detailed documentation on the build jobs, security permissions, and versioning logic, see **[Release Pipeline](#7.1)**.

**Sources:** [.github/workflows/release.yml:1-93]()

---

## [Development Environment and Tooling](#7.2)

The development environment is optimized for AI-assisted coding and robust local testing. It includes specific configurations for ignoring transient run data and managing secrets.

### Tooling Highlights
*   **Packaging**: Managed via `pyproject.toml` (PEP 621), specifying dependencies and entry points for the `lh-harness` CLI.
*   **Artifact Management**: The `.gitignore` is configured to exclude local run outputs (`runs/`, `logs/`, `results/`) and temporary directories while preserving the core harness logic [ .gitignore:20-24 ]().
*   **Secret Protection**: Strict patterns for `.env` files and local shell scripts ensure API keys and credentials are not committed to version control [ .gitignore:26-30 ]().
*   **AI-Assisted Development**: Support for Model Context Protocol (MCP) via `*.mcp.json` files, allowing agents like Claude Code to interface with the harness's specialized tools [ .gitignore:31-31 ]().

For instructions on setting up the environment, configuring Python 3.12, and using the MCP integration, see **[Development Environment and Tooling](#7.2)**.

**Sources:** [.gitignore:1-37]()

---

### Infrastructure Mapping

This table maps infrastructure requirements to the specific files and entities responsible for their implementation.

| Requirement | Code Entity / File | Implementation Detail |
| :--- | :--- | :--- |
| **Version Control** | `pyproject.toml` | `[project] version` metadata |
| **Dependency Management** | `pyproject.toml` | `dependencies` and `optional-dependencies` |
| **CI/CD Orchestration** | `.github/workflows/release.yml` | Three-job workflow: `build`, `pypi`, `github-release` |
| **Output Isolation** | `.gitignore` | Ignores `runs/`, `logs/`, and `results/` |
| **OIDC Auth** | `.github/workflows/release.yml` | `permissions: id-token: write` |
| **Local AI Config** | `*.mcp.json` | Local MCP server configurations for AI tools |

**Sources:** [.github/workflows/release.yml:62-63](), [.gitignore:20-31]()

---

# Page: Release Pipeline

# Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



The `LongHorizon-Harness` release pipeline is an automated CI/CD workflow designed to build, validate, and distribute the package to PyPI and GitHub. It ensures that every release version tagged in the repository matches the metadata defined in the project configuration and adheres to modern Python packaging standards (PEP 639).

The pipeline is defined in [.github/workflows/release.yml:1-93]().

## Pipeline Overview

The workflow is triggered by the push of a version tag (matching the pattern `v*`) or via manual `workflow_dispatch` [.github/workflows/release.yml:3-7](). It utilizes a concurrency group based on the git reference to prevent multiple simultaneous release attempts for the same tag, with `cancel-in-progress` set to `false` to ensure a started release completes its lifecycle [.github/workflows/release.yml:12-14]().

### Workflow Logic Flow

The following diagram illustrates the transition from a Git tag to a live release on PyPI and GitHub.

**Release Execution Flow**
```mermaid
graph TD
    Trigger["Git Tag (v*) / Manual Dispatch"] --> BuildJob["Job: build (Build distributions)"]
    
    subgraph BuildJob_Logic ["build"]
        Setup["setup-python (3.12)"] --> Install["Install build & twine>=7"]
        Install --> RunBuild["python -m build"]
        RunBuild --> TwineCheck["twine check --strict"]
        TwineCheck --> Verifier["tomllib Version Verification"]
        Verifier --> UploadArtifact["upload-artifact (dist/)"]
    end

    BuildJob --> PyPIJob["Job: pypi (Publish to PyPI)"]
    
    subgraph PyPIJob_Logic ["pypi"]
        DownloadDist1["download-artifact (dist/)"] --> OIDC["OIDC Trusted Publishing"]
        OIDC --> PyPIPublish["gh-action-pypi-publish"]
    end

    PyPIJob --> GitHubReleaseJob["Job: github-release (Create Release)"]
    
    subgraph GitHubReleaseJob_Logic ["github-release"]
        DownloadDist2["download-artifact (dist/)"] --> GHRelease["softprops/action-gh-release"]
        GHRelease --> ReleaseNotes["Auto-generate Release Notes"]
    end
```
**Sources:** [.github/workflows/release.yml:16-93]()

---

## Job Details

### 1. Build and Validation (`build`)
The `build` job is responsible for creating the source distribution (`sdist`) and the binary wheel.

*   **PEP 639 Compliance**: The pipeline installs `twine>=7` to support the validation of PEP 639 license metadata [.github/workflows/release.yml:28-29]().
*   **Strict Metadata Check**: It executes `python -m twine check --strict dist/*` to ensure the `README` and other metadata will render correctly on PyPI [.github/workflows/release.yml:35]().
*   **Version Integrity**: A critical validation step uses `tomllib` to compare the Git tag version against the `project.version` defined in `pyproject.toml` [.github/workflows/release.yml:37-46]().

**Version Validation Logic**
```mermaid
sequenceDiagram
    participant GH as GitHub Actions Runner
    participant PY as pyproject.toml
    participant ENV as GITHUB_REF_NAME
    
    GH->>PY: Read file via pathlib
    GH->>GH: Parse via tomllib.loads()
    GH->>GH: Extract ["project"]["version"]
    GH->>ENV: Strip 'v' prefix from tag
    alt Version Match
        GH->>GH: Continue to Upload
    else Version Mismatch
        GH->>GH: exit 1 (Fail Build)
    end
```
**Sources:** [.github/workflows/release.yml:37-46]()

### 2. PyPI Publication (`pypi`)
This job publishes the validated artifacts to PyPI. It requires the `build` job to complete successfully [.github/workflows/release.yml:57]().

*   **Trusted Publishing**: The job uses OpenID Connect (OIDC) to authenticate with PyPI, eliminating the need for long-lived API tokens. This is configured via `permissions: id-token: write` [.github/workflows/release.yml:62-63]().
*   **Environment Locking**: It targets the `pypi` environment, pointing to the project URL at `https://pypi.org/p/lh-harness` [.github/workflows/release.yml:59-61]().

### 3. GitHub Release (`github-release`)
The final stage creates a formal GitHub Release after the package is live on PyPI [.github/workflows/release.yml:74-77]().

*   **Automated Notes**: It uses `generate_release_notes: true` to automatically compile the list of commits and contributors since the last release [.github/workflows/release.yml:92]().
*   **Asset Attachment**: The same `sdist` and `wheel` files uploaded to PyPI are attached as release assets [.github/workflows/release.yml:91]().

---

## Security and Permissions

The pipeline follows the principle of least privilege by defining specific permissions for each job:

| Job | Permission | Purpose |
| :--- | :--- | :--- |
| `build` | `contents: read` | Checkout code and read `pyproject.toml` [.github/workflows/release.yml:10]() |
| `pypi` | `id-token: write` | Required for OIDC authentication with PyPI [.github/workflows/release.yml:63]() |
| `github-release` | `contents: write` | Required to create the release and upload assets [.github/workflows/release.yml:80]() |

**Sources:** [.github/workflows/release.yml:9-10](), [.github/workflows/release.yml:62-63](), [.github/workflows/release.yml:79-80]()

---

# Page: Development Environment and Tooling

# Development Environment and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [assets/promotional_video_1440p.mp4](assets/promotional_video_1440p.mp4)

</details>



This page details the development infrastructure of the `LongHorizon-Harness` project, covering packaging metadata, environment configuration, and specialized tooling for AI-assisted development. The harness is designed to be a robust, reproducible platform for long-horizon agent evaluation, necessitating strict versioning and clean environment boundaries.

## Packaging and Requirements

The project uses `pyproject.toml` as the single source of truth for packaging metadata and dependency management. It is configured as a PEP 621-compliant project using the `setuptools` build backend.

### Python Version and Dependencies
The harness requires **Python >= 3.10** [pyproject.toml:13-13](). This requirement is driven by the use of advanced type hinting features and `asyncio` improvements. Key dependencies include:
*   **Core Orchestration**: `pydantic` for data validation and `jinja2` for prompt templating [pyproject.toml:15-16]().
*   **Infrastructure**: `docker` and `asyncssh` for managing remote execution environments [pyproject.toml:18-19]().
*   **Dashboard**: `flask` for the monitoring web UI [pyproject.toml:21-21]().

### Metadata and Entry Points
The package is distributed under the `MIT` license [LICENSE:1-21](). It defines a console script entry point, allowing users to run the harness via the `lh-harness` command [pyproject.toml:26-26]().

**Sources:** [pyproject.toml:1-26](), [LICENSE:1-21]()

---

## Environment Hygiene (.gitignore)

The `.gitignore` configuration is structured to prevent state leakage between evaluation runs and to protect sensitive credentials. It categorizes ignored paths into five functional areas:

| Category | Patterns | Purpose |
| :--- | :--- | :--- |
| **Python Internals** | `__pycache__`, `*.pyc`, `.pytest_cache`, `.mypy_cache`, `.ruff_cache` | Prevents binary artifacts and linter/tester caches from being committed [.gitignore:1-8](). |
| **Virtual Envs** | `.venv/`, `venv/`, `env/` | Ensures local dependencies remain isolated [.gitignore:10-13](). |
| **Output Directories** | `runs/`, `logs/`, `results/`, `tmp/` | These directories contain voluminous trajectory data and screenshots from agent runs [.gitignore:20-24](). |
| **Secrets** | `.env`, `*.env`, `*.local.sh` | Prevents accidental exposure of API keys (OpenAI, Anthropic, etc.) [.gitignore:26-30](). |
| **AI Tooling** | `*.mcp.json` | Local Model Context Protocol (MCP) configurations for development [.gitignore:31-31](). |

**Sources:** [.gitignore:1-37]()

---

## AI-Assisted Development with MCP

The project supports the **Model Context Protocol (MCP)** to facilitate development using AI coding assistants (like Claude Code). This allows the AI to interact directly with the harness's specialized environment.

### MCP Configuration Pattern
Developers typically use `*.mcp.json` files to define toolsets for the AI. Because these files often contain absolute paths or local-only configurations, they are explicitly ignored by git [.gitignore:31-31]().

The harness supports dynamic MCP injection for agents like `ClaudeCodeAdapter`. This is managed via environment variables and CLI flags:
1.  **`LH_HARNESS_CLAUDECODE_MCP_CONFIG`**: Points to a local JSON configuration for the MCP server.
2.  **`LH_HARNESS_MCP_ADD_DIRS`**: Allows adding specific directories to the AI's context during a run.

### Data Flow: AI Tooling to Code Entity
The following diagram illustrates how the local development environment connects the developer's AI tools to the harness's execution logic.

**Development Tooling Integration**
```mermaid
graph TD
    subgraph "Natural Language Space (AI Assistant)"
        A["Claude Code / AI Dev Tool"] -- "Uses" --> B["MCP Tools"]
    end

    subgraph "Code Entity Space (Local Environment)"
        B -- "Reads" --> C[".mcp.json config"]
        C -- "Configures" --> D["ClaudeCodeAdapter"]
        D -- "Wraps" --> E["adapters/claude_code.py"]
        
        subgraph "Ignored Output Dirs"
            F["runs/"]
            G["logs/"]
        end
        
        E -- "Writes Trajectories" --> G
        E -- "Executes in" --> H["environment/local.py"]
    end

    style C stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
```

**Sources:** [.gitignore:21-31](), [pyproject.toml:26-26]()

---

## Workspace Layout and Data Flow

When a developer initiates a task, the harness creates a structured workspace within the ignored `runs/` directory. This structure ensures that even if the development environment is shared, individual task states do not collide.

**Task Execution Data Flow**
```mermaid
graph LR
    subgraph "Input Space"
        P[".env / Secrets"] --> H["HarnessConfig"]
        T["Task Definition"] --> M["Manager"]
    end

    subgraph "Execution Space (src/lh_harness/)"
        M -- "Orchestrates" --> A["AgentAdapter"]
        A -- "Commands" --> E["Environment"]
    end

    subgraph "Output Space (Ignored by Git)"
        E -- "Artifacts" --> R["runs/<run_id>/workspace/"]
        A -- "Traces" --> L["logs/<run_id>/"]
        M -- "Final Metrics" --> RES["results/"]
    end

    H --> A
```

### Key Directory Roles
*   **`runs/`**: Contains the active working directory for the agent. For `LocalEnvironment`, this is where the agent's shell is spawned.
*   **`logs/`**: Contains the `OpenClaw` format JSONL logs, which include the full conversation history between the Manager, Executors, and Auditors.
*   **`results/`**: Stores the final `EpisodeResult` JSON files, which are used for benchmark scoring.

**Sources:** [.gitignore:21-23](), [pyproject.toml:1-26]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/harness_perf.png](assets/harness_perf.png)
- [assets/mea_main.png](assets/mea_main.png)
- [eval/OSWorldv2-harness/.gitignore](eval/OSWorldv2-harness/.gitignore)

</details>



This page provides definitions for codebase-specific terminology, architectural roles, and domain concepts used throughout the LongHorizon-Harness project. It serves as a technical reference for engineers to understand the mapping between conceptual design and code implementation.

## Core Harness Terminology

The harness operates using a role-based orchestration model designed to prevent state drift in long-running autonomous tasks [README.md:43-45]().

### MEA (Manage-Execute-Audit) Loop
The primary orchestration cycle where the **Manager** plans, the **Executor** acts, and the **Auditor** verifies [README.md:47-52](). This loop ensures that only verified progress is persisted into the long-term task state.

### Round
A single iteration of the MEA loop. Each round results in a `ManagedRound` object containing the planning, execution trajectory, and audit report [src/lh_harness/types.py:126-140]().

### Episode
The complete sequence of rounds from task initiation to termination (success, failure, or budget exhaustion). An episode's configuration is defined by `HarnessConfig` [src/lh_harness/types.py:101-118]().

### Task State
A structured representation of the current progress, including the original goal, verified achievements, and remaining dependencies. It is maintained by the Manager and updated only after successful Audit verification [README.md:53-54]().

---

## Role Definitions

LongHorizon-Harness separates responsibilities into three distinct roles to ensure high-fidelity execution and verification [README.md:47-52]().

| Role | Code Entity / Prompt Symbol | Responsibility |
| :--- | :--- | :--- |
| **Manager** | `manager_prompt` | Maintains the global goal and determines the "Next Step" based on verified progress [src/lh_harness/role_prompts.py:34-36](). |
| **Executor** | `gui_executor_prompt` / `cli_executor_prompt` | Performs the actual work (GUI or CLI) in a fresh context each round to avoid context pollution [src/lh_harness/role_prompts.py:107-110](). |
| **Auditor** | `gui_auditor_prompt` / `cli_auditor_prompt` | Independently inspects the environment (files, screenshots, logs) to verify if the Executor's task was completed [src/lh_harness/role_prompts.py:175-178](). |

### System Logic Flow: Roles to Code
The following diagram illustrates how the conceptual roles map to the execution flow within `manager.py`.

**Orchestration Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        ManagerRole["Manager (🧭)"]
        ExecutorRole["Executor (⚡)"]
        AuditorRole["Auditor (🔍)"]
    end

    subgraph "Code Entity Space (src/lh_harness/manager.py)"
        RunEpisode["Manager.run_episode()"]
        GetNextStep["Manager._get_next_step()"]
        RunAgent["AgentAdapter.run_episode()"]
        RunAudit["AuditorAgent.audit()"]
        State["EpisodeResult.task_state"]
    end

    ManagerRole --> GetNextStep
    GetNextStep --> ExecutorRole
    ExecutorRole --> RunAgent
    RunAgent --> AuditorRole
    AuditorRole --> RunAudit
    RunAudit -- "Verified Progress" --> State
    State -- "Update" --> RunEpisode
```
**Sources:** [src/lh_harness/manager.py:48-95](), [src/lh_harness/types.py:143-156]()

---

## Data Structures and Signals

### EpisodeResult
The final output of a harness run, containing the success status, total rounds, budget consumption, and the final verified report [src/lh_harness/types.py:143-156]().

### AuditReport
A structured object generated by the `AuditorAgent`. It contains:
* `status`: Success, Failure, or Partial.
* `summary`: A natural language explanation of what was verified.
* `evidence`: Pointers to files, screenshots, or logs that prove completion.
[src/lh_harness/types.py:82-93]()

### Runtime Signals
Specific patterns detected in agent output or environment logs that trigger harness actions (e.g., `AGENT_EXIT`, `Connection error`). These are managed in `runtime_signals.py` to handle crashes gracefully.

---

## Environment and Adapters

### AgentAdapter
A protocol defining how the harness interacts with different LLM agent backends like Claude Code, Codex, or OpenClaw [src/lh_harness/adapters/base.py:11-20]().
* **ClaudeCodeAdapter**: Handles MCP (Model Context Protocol) configuration and terminal-based interaction [src/lh_harness/adapters/claude_code.py:16-30]().
* **OpenClawAdapter**: Interfaces with the OpenClaw execution loop [src/lh_harness/adapters/openclaw.py:12-25]().

### Execution Environment
The abstraction layer for where commands are run.
* **LocalEnvironment**: Runs commands on the host machine [src/lh_harness/environment/local.py:14-25]().
* **SSHEnvironment**: Executes commands on a remote host via `ssh://` [src/lh_harness/environment/ssh.py:18-35]().
* **DockerEnvironment**: Executes inside a container via `docker://` [src/lh_harness/environment/docker.py:15-30]().

**Adapter and Environment Mapping**
```mermaid
graph LR
    subgraph "Adapters (src/lh_harness/adapters/)"
        CC["ClaudeCodeAdapter"]
        CDX["CodexAdapter"]
        OC["OpenClawAdapter"]
    end

    subgraph "Environments (src/lh_harness/environment/)"
        LE["LocalEnvironment"]
        SE["SSHEnvironment"]
        DE["DockerEnvironment"]
    end

    CC & CDX & OC --> LE
    CC & CDX & OC --> SE
    CC & CDX & OC --> DE
```
**Sources:** [src/lh_harness/adapters/base.py:11-20](), [src/lh_harness/environment/base.py:14-35]()

---

## CLI and Configuration Flags

| Flag | Purpose | Code Reference |
| :--- | :--- | :--- |
| `--task` | The natural language goal or a path to a task file (prefixed with `@`). | [src/lh_harness/types.py:102]() |
| `--agent` | Selects the `AgentAdapter` (e.g., `claude_code`, `codex`). | [src/lh_harness/types.py:103]() |
| `--env` | The environment URL (local, ssh://, docker://). | [src/lh_harness/types.py:104]() |
| `--max-rounds` | The hard limit on MEA cycles before termination. | [src/lh_harness/types.py:113]() |
| `--dashboard` | Enables the `ThreadingHTTPServer` for live monitoring. | [src/lh_harness/dashboard/server.py:107-120]() |

---

## Benchmark Vocabulary

### WeaveBench
A benchmark consisting of 114 long-horizon hybrid tasks. It uses "Agent-as-Judge" for final scoring [README.md:154-155]().

### OSWorld-V2
A benchmark for desktop environment tasks (108 tasks). The harness uses a specialized `osworld_v2_hybrid` runner to manage GUI interactions and VM state [README.md:156-157]().

### State Drift
A phenomenon in long-horizon tasks where the agent's internal plan diverges from the actual state of the environment. The harness mitigates this via the **Auditor** role and round-based context refreshing [README.md:9-31]().

**Sources:**
* `README.md`
* `src/lh_harness/manager.py`
* `src/lh_harness/types.py`
* `src/lh_harness/role_prompts.py`
* `src/lh_harness/adapters/base.py`
* `src/lh_harness/environment/base.py`
* `src/lh_harness/dashboard/server.py`