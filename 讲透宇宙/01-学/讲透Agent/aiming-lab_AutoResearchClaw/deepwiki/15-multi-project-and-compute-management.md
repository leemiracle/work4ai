<!-- source: DeepWiki mcp.deepwiki.com · repo aiming-lab/AutoResearchClaw · page 15 Multi-Project and Compute Management · fetched 2026-11-13 -->

# Multi-Project and Compute Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [researchclaw/config.py](researchclaw/config.py)
- [researchclaw/llm/anthropic_adapter.py](researchclaw/llm/anthropic_adapter.py)
- [researchclaw/mcp/server.py](researchclaw/mcp/server.py)
- [researchclaw/metaclaw_bridge/prm_gate.py](researchclaw/metaclaw_bridge/prm_gate.py)
- [researchclaw/server/routes/pipeline.py](researchclaw/server/routes/pipeline.py)
- [researchclaw/servers/dispatcher.py](researchclaw/servers/dispatcher.py)

</details>



This section covers the architectural components responsible for managing concurrent research initiatives and the distributed execution of experiment code. AutoResearchClaw is designed to handle multiple independent research projects simultaneously, each with its own configuration, state, and compute requirements.

The system decouples the **Research Logic** (the 23-stage pipeline) from the **Execution Infrastructure** (local or remote servers). This allows researchers to scale from a single local experiment to a fleet of remote GPU servers or Slurm clusters without changing the research topic definitions.

### System Overview

The management layer consists of two primary subsystems:
1.  **Project Management**: Handles the lifecycle of research projects, including metadata persistence, directory structures, and "CoPilot" automation levels.
2.  **Compute Dispatch**: Manages a registry of available compute resources (local, SSH, Slurm, Docker, or Colab) and routes experiment tasks to them based on hardware requirements and availability.

### High-Level Management Architecture

The following diagram illustrates how the `ProjectConfig` and various execution implementations interact to move a project from definition to execution.

**Project and Execution Flow**
```mermaid
graph TD
    subgraph "ProjectSpace"
        PC["ProjectConfig [researchclaw/config.py]"]
        PM["ProjectManager (Logical Entity)"]
    end

    subgraph "ComputeDispatcher"
        TD["TaskDispatcher [researchclaw/servers/dispatcher.py]"]
        SR["ServerRegistry [researchclaw/servers/registry.py]"]
        EM["EXPERIMENT_MODES [researchclaw/config.py]"]
    end

    subgraph "ExecutionBackends"
        SB["SandboxConfig [researchclaw/config.py]"]
        DSB["DockerSandboxConfig [researchclaw/config.py]"]
        RSB["SshRemoteConfig [researchclaw/config.py]"]
        CSB["ColabDriveConfig [researchclaw/config.py]"]
    end

    PC --> PM
    PM --> TD
    TD --> SR
    SR --> EM
    EM --> SB
    EM --> DSB
    EM --> RSB
    EM --> CSB
```
**Sources:** [researchclaw/config.py:133-137](), [researchclaw/config.py:98-108](), [researchclaw/servers/dispatcher.py:18-33](), [researchclaw/servers/registry.py:10-15]()

---

## Project Manager

The Project Manager serves as the interface for research projects, maintaining a registry of all active and archived runs. It ensures that artifacts like literature collections, experiment results, and draft manuscripts are isolated within project-specific directories.

Key responsibilities include:
*   **Registry Persistence**: Tracking project metadata and current stage progress via `checkpoint.json` in the `artifacts/` directory [researchclaw/server/routes/pipeline.py:184-192]().
*   **Active Project Switching**: Allowing the CLI and Web Dashboard to toggle between different research contexts or resume interrupted runs [researchclaw/server/routes/pipeline.py:196-212]().
*   **CoPilot Controller Modes**: Implementing different levels of autonomy as defined in `PROJECT_MODES`: `docs-first`, `semi-auto`, and `full-auto` [researchclaw/config.py:96-96]().
*   **External Integration**: Exposing project control via the MCP server using `run_pipeline` and `get_pipeline_status` tools [researchclaw/mcp/server.py:53-56]().

For details, see [Project Manager](#15.1).

---

## Distributed Compute and Server Dispatch

The Compute Management system abstracts the hardware layer. When the pipeline reaches Stage 12 (Execution), the `TaskDispatcher` routes the task to the most appropriate resource in the `ServerRegistry` [researchclaw/servers/dispatcher.py:48-51]().

The system supports several `EXPERIMENT_MODES` [researchclaw/config.py:98-108](), including specialized domain agents for Physics, Biology, and Statistics [researchclaw/config.py:105-107]().

*   **Local Sandbox**: Execution on the host machine with AST-based safety whitelisting and memory limits [researchclaw/config.py:216-229]().
*   **Docker**: Containerized execution with configurable network policies (`none`, `setup_only`, `pip_only`, `full`) [researchclaw/config.py:262-270]().
*   **SSH Remote**: Dispatching tasks to remote GPU servers via `SSHExecutor` [researchclaw/servers/dispatcher.py:90-98]().
*   **Slurm**: Submitting jobs to HPC clusters via `SlurmExecutor` [researchclaw/servers/dispatcher.py:78-87]().
*   **Colab Drive**: An asynchronous execution model where tasks are synchronized via Google Drive [researchclaw/config.py:252-260]().

### Compute Entity Mapping

The following diagram maps the configuration entities to the specific code classes responsible for task execution and failover.

**Compute Resource Mapping**
```mermaid
graph LR
    subgraph "ConfigurationEntities"
        SRC["SshRemoteConfig [researchclaw/config.py]"]
        SLR["SlurmExecutor [researchclaw/servers/slurm_executor.py]"]
        DSC["DockerSandboxConfig [researchclaw/config.py]"]
    end

    subgraph "DispatchersAndExecutors"
        TD["TaskDispatcher [researchclaw/servers/dispatcher.py]"]
        SE["SSHExecutor [researchclaw/servers/ssh_executor.py]"]
    end

    SRC --> TD
    SLR --> TD
    DSC --> TD
    
    TD -- "dispatches to" --> SE
    TD -- "handles" --> FO["FailoverLogic [researchclaw/servers/dispatcher.py:105-127]"]
    SE -- "executes" --> SSH["RemoteShell"]
```
**Sources:** [researchclaw/config.py:232-249](), [researchclaw/servers/dispatcher.py:35-65](), [researchclaw/servers/dispatcher.py:105-127]()

For details, see [Distributed Compute and Server Dispatch](#15.2).

---

## Summary of Management Components

| Component | Code Reference | Responsibility |
| :--- | :--- | :--- |
| **Project Configuration** | `ProjectConfig` [researchclaw/config.py:133-137]() | Defines project name and automation mode (`PROJECT_MODES`). |
| **Task Dispatcher** | `TaskDispatcher` [researchclaw/servers/dispatcher.py:18]() | Routes tasks to servers and handles execution failover. |
| **Server Registry** | `ServerRegistry` [researchclaw/servers/registry.py:10]() | Maintains a list of available compute nodes and their types. |
| **Runtime Limits** | `RuntimeConfig` [researchclaw/config.py:149-154]() | Controls parallel tasks, timeouts, and retry limits. |
| **Quality Gates** | `ResearchPRMGate` [researchclaw/metaclaw_bridge/prm_gate.py:111]() | Provides automated LLM-as-judge scoring for stage transitions. |
| **MCP Interface** | `ResearchClawMCPServer` [researchclaw/mcp/server.py:29]() | Exposes pipeline status and results to external MCP clients. |

**Sources:** [researchclaw/config.py:133-154](), [researchclaw/servers/dispatcher.py:18-33](), [researchclaw/metaclaw_bridge/prm_gate.py:111-127](), [researchclaw/mcp/server.py:29-43]()

---

