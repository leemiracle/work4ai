<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/LongHorizon-Harness · page 3 Agent Adapters · fetched 2026-11-13 -->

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

