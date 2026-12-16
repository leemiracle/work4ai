<!-- source: DeepWiki mcp.deepwiki.com · repo github/copilot-cli · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)
- [container/README.md](container/README.md)
- [install.sh](install.sh)

</details>



This glossary provides technical definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the GitHub Copilot CLI. It is intended to help engineers navigate architectural patterns, internal state management, data persistence, and external protocol integrations that power the terminal-native AI assistant.

---

## Core Protocols and Architecture

### MCP (Model Context Protocol)
The **Model Context Protocol** is the primary standard used by the CLI to provide the AI agent with external tools, prompts, and context [README.md:19-19](). The CLI ships with a built-in GitHub MCP server and allows users to extend capabilities by configuring custom stdio, SSE, or OAuth MCP servers [container/README.md:3-3]().
*   **Auto-loading:** The CLI automatically loads MCP servers defined in workspace configuration files [changelog.md:8-8]().
*   **Policy Enforcement:** MCP servers can be restricted or blocked by enterprise policies [changelog.md:25-25]().

### ACP (Agentic Copilot Protocol)
The internal protocol and communication abstraction layer used when the CLI interacts with the underlying Copilot agentic harness. 
*   **Event Streams:** ACP clients receive real-time updates for subagent IDs, raw event subscriptions, live titles, execution modes, and plan adjustments [changelog.md:57-57]().
*   **Permission Routing:** Adjusting permission settings from an ACP client communicates with the internal permission engine to manage runtime overrides [changelog.md:35-35]().

### LSP (Language Server Protocol)
The CLI integrates **LSP** to provide advanced code intelligence features such as go-to-definition, hover information, and code diagnostics [README.md:141-143](). LSP servers are configured globally or per-repository [README.md:157-163]().

### Compaction
**Compaction** is the automated process of managing and compressing the AI's context window. To optimize UI performance and token utilization, the CLI compacts metadata panels on short terminal screens [changelog.md:43-43]() and prioritizes loading recent conversation history first in large sessions [changelog.md:45-45]().

### Copilot SDK & Headless Server
*   **Copilot SDK:** The programming interface (e.g., `@github/copilot-sdk`) that allows external applications and clients to connect to a running instance of the Copilot CLI over TCP [container/README.md:3-3]().
*   **Headless Server:** A non-interactive containerized runtime mode invoked via `--headless` where the CLI acts as a TCP server for Copilot SDK clients [README.md:126-126]().
*   **Connection Token:** A required secret (`COPILOT_CONNECTION_TOKEN`) that client SDKs must present during the handshake to authenticate against a headless server instance [container/README.md:21-21]().

**Sources:** [README.md:19-19](), [README.md:126-143](), [container/README.md:3-21](), [changelog.md:8-45](), [changelog.md:57-57]()

---

## Agent and Execution Modes

### Autopilot
An experimental agent mode where the agent is encouraged to continue working autonomously across multiple turns until a specified objective is completed [README.md:134-135](). The UI features an Autopilot status panel showing the inferred objective based on the user's prompt [changelog.md:49-49]().

### Fleet
A high-level orchestration mode for managing multiple subagents and complex parallel execution pipelines concurrently.

### Skills and Plugins
*   **Skills:** Modular capabilities provided to an agent, loaded from verified packages or configuration [changelog.md:9-9]().
*   **Plugins:** Extensions that bundle agents, skills, and MCP servers, managed via extension dashboards [changelog.md:9-9]() and updateable upstream [changelog.md:48-48]().

### Custom Agents
User-defined or repository-level agents that can be discovered from local directories or workspace paths added via command flags [changelog.md:53-53]().

### Elicitation
The interactive process by which the CLI or agent queries the user for additional context, clarification, or explicit confirmation before executing sensitive steps.

### BYOK (Bring Your Own Key) / BYOM
A configuration pattern enabling users to supply their own model provider API keys and custom endpoints rather than relying exclusively on default subscription endpoints [changelog.md:47-47]().

### PRU (Premium Request Units)
The internal quota metric consumed each time a prompt is submitted to advanced models or agentic workflows [README.md:137-137]().

**Sources:** [README.md:134-137](), [changelog.md:9-9](), [changelog.md:47-49](), [changelog.md:53-53]()

---

## Terminal and UI Concepts

### Alt-Screen (Alternate Screen Buffer)
A terminal capability that allows the CLI to run in a dedicated alternate screen buffer, preventing long session histories from cluttering the user's native terminal scrollback buffer.

### PTY (Pseudo-Terminal)
The pseudo-terminal instance utilized for executing shell commands securely. Shell commands resolve tools using environment configuration rules mirroring login shells [changelog.md:32-32]().

### Timeline
The primary UI view where conversation history, prompt frames, subagent status, and response blocks are rendered [changelog.md:39-39](). It includes status chips indicating sandbox enforcement and model reasoning effort [changelog.md:55-55]().

### Hooks
Lifecycle callback events (such as session start, pre-tool-use, or completion milestones) registered and triggered during runtime sessions [changelog.md:23-23]().

**Sources:** [changelog.md:23-23](), [changelog.md:32-32](), [changelog.md:39-39](), [changelog.md:55-55]()

---

## Data, Persistence, and Configuration

### JSONL Session Files
Sessions, conversation history, and usage metrics are persisted using the **JSON Lines (JSONL)** format, allowing per-agent metrics to be streamed, logged, or exported efficiently [changelog.md:21-21]().

### RC_FILE
The target shell configuration file (e.g., `.zprofile`, `.bash_profile`, `copilot.fish`) where installation scripts append binary paths to the user's `PATH` [install.sh:153-165]().

### SHA256SUMS
A cryptographic checksum manifest used during installation scripts to verify downloaded binary integrity against published release artifacts [install.sh:50-50](), validated via `sha256sum` or `shasum` [install.sh:99-115]().

### Instruction Files
User-defined or repository-level text files (`.github/copilot-instructions.md`) that supply custom behavioral guidelines and context to the active agent model [changelog.md:58-58]().

### Sandbox
An isolated execution environment enforcing file system and network constraints on shell commands and MCP servers [changelog.md:25-25](), controlled via `--sandbox` flags and network proxy rules.

**Sources:** [install.sh:50-165](), [changelog.md:21-58]()

---

## GitHub and Distribution

### WinGet
The Windows Package Manager used to distribute the CLI on Windows via `GitHub.Copilot` and `GitHub.Copilot.Prerelease` packages [README.md:77-81](). Automated workflows handle release submissions to the WinGet community repository.

### Triage and Stale Labels
*   **triage:** A label used to mark issues for initial review and lifecycle tracking.
*   **stale:** Automatically applied to issues with extended inactivity.
*   **more-info-needed:** Triggers automated closure workflows if user feedback is not provided.
*   **invalid:** Applied to invalid issues to trigger automatic closure.

**Sources:** [README.md:77-81]()

---

## Implementation Diagrams

### Natural Language Space to Code Entity Space: Agent Mode & Planning
This diagram maps high-level user interactions and agent states to underlying code modules and runtime components.

```mermaid
graph TD
    UserPrompt["Natural Language Prompt"] --> AgentMode["AgentMode (README.md:134-135)"]
    AgentMode --> PlanCard["Plan Approval Card"]
    PlanCard --> ExpandAction["Ctrl+E / Expand Plan (changelog.md:4-4)"]
    AgentMode --> ObjectiveInference["Autopilot Objective Inference (changelog.md:49-49)"]
    ObjectiveInference --> TimelineView["Timeline UI Render (changelog.md:39-39)"]

    subgraph "Code Entity Space"
        AgentMode
        PlanCard
        TimelineView
    end
```
**Sources:** [README.md:134-135](), [changelog.md:4-4](), [changelog.md:39-39](), [changelog.md:49-49]()

### Natural Language Space to Code Entity Space: Installation & Shell Persistence
This diagram bridges installation parameters to shell configuration file logic and integrity checks.

```mermaid
graph LR
    InstallCommand["CLI Install Request"] --> ShellDetect["Platform and Shell Detection (install.sh:153-165)"]
    ShellDetect --> RcFile["RC_FILE Path Append (install.sh:167-170)"]
    InstallCommand --> TarballDownload["Download Tarball Package"]
    TarballDownload --> ChecksumCheck["SHA256SUMS Verification (install.sh:50-115)"]

    subgraph "Code Entity Space"
        ShellDetect
        RcFile
        ChecksumCheck
    end
```
**Sources:** [install.sh:50-170]()

---

## Technical Summary Table

| Term | Context | Reference |
| :--- | :--- | :--- |
| `GH_TOKEN` | Environment variable for PAT authentication. | [README.md:116-116]() |
| `SHA256SUMS` | Verification manifest for binary integrity. | [install.sh:50-50]() |
| `RC_FILE` | Shell profile used for `PATH` persistence. | [install.sh:153-165]() |
| `Hook` | Lifecycle callback events recorded in sessions. | [changelog.md:23-23]() |
| `Instruction Files` | User-defined context files for agent prompts. | [changelog.md:58-58]() |
| `WinGet` | Package manager for Windows distribution. | [README.md:77-81]() |
| `JSONL` | Format for session and usage data persistence. | [changelog.md:21-21]() |
| `COPILOT_CONNECTION_TOKEN` | Secret required for headless server connection. | [container/README.md:21-21]() |

**Sources:** [README.md:77-116](), [install.sh:50-165](), [container/README.md:21-21](), [changelog.md:21-58]()