<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/agentscope · page 5 Workspace & Execution Environments · fetched 2026-11-13 -->

# Workspace & Execution Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/workspace/_base.py](src/agentscope/workspace/_base.py)
- [src/agentscope/workspace/_local_workspace.py](src/agentscope/workspace/_local_workspace.py)
- [src/agentscope/workspace/_sandboxed_base.py](src/agentscope/workspace/_sandboxed_base.py)
- [tests/workspace_base_test.py](tests/workspace_base_test.py)
- [tests/workspace_local_test.py](tests/workspace_local_test.py)

</details>



The workspace system in AgentScope provides a managed environment for agents to execute tools, manage skills, and persist session data. It abstracts the underlying execution backend—whether it is a local filesystem or a remote sandboxed container—allowing agents to operate consistently across different infrastructure providers.

For details, see the child pages:
- **[Local Workspace](#5.1)** — LocalWorkspace internals: directory layout, tool provisioning, skill management, MCP lifecycle, context offloading, workspace:// URLs, archive security.
- **[Sandboxed Workspace Providers](#5.2)** — Docker, Kubernetes, E2B, OpenSandbox, Daytona, Bubblewrap, Apple Container. SandboxedBase, gateway client/shim, workspace manager integration.

Sources: [src/agentscope/workspace/_base.py:1-60]()

---

### Core Architecture

The workspace system is built around the `WorkspaceBase` abstract class defined in `src/agentscope/workspace/_base.py`, which establishes the canonical directory layout and lifecycle management for all execution environments [src/agentscope/workspace/_base.py:3-60]().

#### Canonical Directory Layout
Every workspace, regardless of the provider, follows a standardized internal structure relative to its work directory:

| Directory/File | Purpose |
| :--- | :--- |
| `.mcp` | Persisted JSON array of Model Context Protocol (MCP) client configurations. |
| `data/` | Storage for offloaded multimodal payloads. |
| `skills/` | Subdirectories containing reusable agent skills, partitioned per agent under `skills/` alongside `.seed` [src/agentscope/workspace/_base.py:38-42](). |
| `sessions/` | Per-session context and tool-result files [src/agentscope/workspace/_base.py:42-42](). |

#### Entity Mapping: Natural Language to Code
The following diagram illustrates how high-level workspace concepts map to specific code entities within the codebase.

**Workspace Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LocalFilesystem["LocalFilesystem"]
        SandboxedContainer["SandboxedContainer"]
        WorkspaceManager["WorkspaceManager"]
    end

    subgraph "CodeEntitySpace"
        LocalFilesystem --- LW["LocalWorkspace"]
        SandboxedContainer --- SW["SandboxedWorkspaceBase"]
        WorkspaceManager --- WMB["WorkspaceManagerBase"]
    end

    WMB -- "manages" --> LW
    WMB -- "manages" --> SW
    LW -- "inherits" --> WB["WorkspaceBase"]
    SW -- "inherits" --> WB
```
Sources: [src/agentscope/workspace/_base.py:3-60](), [src/agentscope/workspace/_local_workspace.py:65-76](), [src/agentscope/workspace/_sandboxed_base.py:38-51]()

---

### Local Workspace

The `LocalWorkspace` class (defined in `src/agentscope/workspace/_local_workspace.py`) operates directly on the host machine's filesystem [src/agentscope/workspace/_local_workspace.py:65-76](). It is the default environment for local development and testing, automatically selecting between `Bash` or `PowerShell` backends depending on the operating system and managing partitioned skills.

For a deep dive into directory internals, tool provisioning, skill management, MCP lifecycle, context offloading, and archive security shims, see **[Local Workspace](#5.1)**.

Sources: [src/agentscope/workspace/_local_workspace.py:65-163]()

---

### Sandboxed Workspace Providers

For production environments requiring security and isolation, AgentScope supports several sandboxed providers inheriting from `SandboxedWorkspaceBase` (`src/agentscope/workspace/_sandboxed_base.py`). These providers utilize an in-sandbox MCP gateway to communicate between the host and the isolated environment [src/agentscope/workspace/_sandboxed_base.py:38-51]().

**Sandboxed Communication Flow**
```mermaid
sequenceDiagram
    participant H as "HostEnvironment"
    participant G as "GatewayClient"
    participant M as "MCPGatewayApp"

    H->>G: "exec_shell"
    G->>M: "HTTPRequest"
    M-->>G: "JSONResponse"
    G-->>H: "StdoutEnvelope"
```
Sources: [src/agentscope/workspace/_sandboxed_base.py:38-116]()

Supported providers include Docker, Kubernetes, E2B, OpenSandbox, Daytona, Bubblewrap, and Apple Container workspaces [src/agentscope/workspace/_base.py:12-19](). For configuration details, provider-specific setup, and workspace manager integration, see **[Sandboxed Workspace Providers](#5.2)**.

Sources: [src/agentscope/workspace/_base.py:12-19](), [src/agentscope/workspace/_sandboxed_base.py:38-116]()

---

