<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/LongHorizon-Harness · page 2 Core Architecture · fetched 2026-11-13 -->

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

