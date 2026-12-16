<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/LongHorizon-Harness · page 1 LongHorizon-Harness Overview · fetched 2026-11-13 -->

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

