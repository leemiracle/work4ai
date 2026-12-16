<!-- source: DeepWiki mcp.deepwiki.com · repo zed-industries/zed · page 8 AI Agent System · fetched 2026-11-19 -->

# AI Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/keymaps/linux/cursor.json](assets/keymaps/linux/cursor.json)
- [assets/keymaps/macos/cursor.json](assets/keymaps/macos/cursor.json)
- [crates/acp_thread/src/acp_thread.rs](crates/acp_thread/src/acp_thread.rs)
- [crates/acp_thread/src/connection.rs](crates/acp_thread/src/connection.rs)
- [crates/acp_thread/src/terminal.rs](crates/acp_thread/src/terminal.rs)
- [crates/agent/src/agent.rs](crates/agent/src/agent.rs)
- [crates/agent/src/tests/mod.rs](crates/agent/src/tests/mod.rs)
- [crates/agent/src/thread.rs](crates/agent/src/thread.rs)
- [crates/agent/src/tools/terminal_tool.rs](crates/agent/src/tools/terminal_tool.rs)
- [crates/agent_servers/src/acp.rs](crates/agent_servers/src/acp.rs)
- [crates/agent_servers/src/acp/terminal_updates.rs](crates/agent_servers/src/acp/terminal_updates.rs)
- [crates/agent_ui/src/conversation_view.rs](crates/agent_ui/src/conversation_view.rs)
- [crates/agent_ui/src/conversation_view/subagent_card.rs](crates/agent_ui/src/conversation_view/subagent_card.rs)
- [crates/agent_ui/src/conversation_view/thread_search_bar.rs](crates/agent_ui/src/conversation_view/thread_search_bar.rs)
- [crates/agent_ui/src/conversation_view/thread_view.rs](crates/agent_ui/src/conversation_view/thread_view.rs)
- [crates/agent_ui/src/entry_view_state.rs](crates/agent_ui/src/entry_view_state.rs)
- [crates/agent_ui/src/ui/terminal_tool_header.rs](crates/agent_ui/src/ui/terminal_tool_header.rs)
- [docs/.doc-examples/reference.md](docs/.doc-examples/reference.md)
- [docs/src/ai/agent-panel.md](docs/src/ai/agent-panel.md)
- [docs/src/ai/agent-settings.md](docs/src/ai/agent-settings.md)
- [docs/src/ai/by-company.md](docs/src/ai/by-company.md)
- [docs/src/ai/external-agents.md](docs/src/ai/external-agents.md)
- [docs/src/ai/inline-assistant.md](docs/src/ai/inline-assistant.md)
- [docs/src/ai/mcp.md](docs/src/ai/mcp.md)
- [docs/src/ai/overview.md](docs/src/ai/overview.md)
- [docs/src/ai/rules.md](docs/src/ai/rules.md)
- [docs/src/ai/sandboxing.md](docs/src/ai/sandboxing.md)
- [docs/src/ai/text-threads.md](docs/src/ai/text-threads.md)
- [docs/src/ai/tool-permissions.md](docs/src/ai/tool-permissions.md)
- [docs/src/ai/tools.md](docs/src/ai/tools.md)
- [docs/src/ai/use-a-local-model.md](docs/src/ai/use-a-local-model.md)

</details>



## Purpose and Scope

The AI Agent System provides Zed's AI-powered code assistant capabilities. It manages conversational interactions with language models, executes tools to modify code and run commands, and coordinates multiple agent sessions. The system supports both Zed's native agent implementation and external agents via the Agent Client Protocol (ACP).

For UI components and user interactions, see [Agent Panel and UI](#8.1). For language model integration and provider management, see [Language Model Integration](#9).

Sources:  
`[crates/agent_ui/src/conversation_view.rs:1-181]`, `[crates/agent/src/thread.rs:1-185]()`  

---

## System Architecture Overview

Zed’s AI Agent System employs a layered architecture separating UI, core business logic, protocol communication, and external integrations. This design cleanly isolates concerns and allows extensibility through external agents and custom tooling.

The following diagram maps natural language concepts to key Rust structs and crates in the codebase:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UI["User Interface and Panels"]
        SessionMgmt["Session Management"]
        ProtocolLayer["Protocol Communication"]
    end

    subgraph "CodeEntitySpace"
        ThreadView["ThreadView<br/>crates/agent_ui/src/conversation_view/thread_view.rs"]
        NativeAgentServer["NativeAgentServer<br/>crates/agent/src/agent.rs"]
        AcpThread["AcpThread<br/>crates/acp_thread/src/acp_thread.rs"]
        AcpConnection["AcpConnection<br/>crates/acp_thread/src/connection.rs"]
        ThreadStore["ThreadStore<br/>crates/agent/src/thread_store.rs"]
    end

    UI --> ThreadView
    SessionMgmt --> NativeAgentServer
    SessionMgmt --> ThreadStore
    ProtocolLayer --> AcpThread
    ProtocolLayer --> AcpConnection
    ThreadView --> NativeAgentServer
    NativeAgentServer --> AcpThread
    AcpThread --> AcpConnection
```

**Diagram: Agent Architecture Mapping (Natural Language to Code Entities)**

Key architectural paths:

- **Native Agent Path:** Managed by `NativeAgentServer` for built-in agents running inside Zed or cloud provider backends `[crates/agent/src/agent.rs:1-18]`. This handles orchestration of agent sessions, tool execution, and thread lifecycle.  
- **External Agent Path:** Uses the `AgentConnection` trait implemented by different agent servers communicating over the ACP for interoperability `[crates/acp_thread/src/connection.rs:95-222]`.  
- **Unified Thread Model:** Both native and external agents expose conversations as an `AcpThread` entity `[crates/acp_thread/src/acp_thread.rs:1-29]`. This abstraction enables shared state handling, history tracking, and UI integration independently of the backend implementation.

Sources:  
`[crates/agent/src/agent.rs:1-50]`, `[crates/acp_thread/src/acp_thread.rs:1-30]`, `[crates/acp_thread/src/connection.rs:95-120]()`  

---

## Core Subsystems and Child Pages

The AI Agent System is split into modular components. Each is summarized below and detailed in dedicated child pages.

### Agent Panel and UI

This module handles the user interface for AI agents:

- Manages the main agent workspace UI, including conversation lists and sidebar thread views.
- `ConversationView` and `ThreadView` display agent chat history with message rendering `[crates/agent_ui/src/conversation_view/thread_view.rs:1-50]`.
- `MessageEditor` supports composing messages with inline suggestions and mention (`@`) support `[crates/agent_ui/src/conversation_view.rs:85-110]`.
- Inline assistant integration and an agent diff pane help visualize agent changes.

For details, see [Agent Panel and UI](#8.1).

Sources:  
`[crates/agent_ui/src/conversation_view/thread_view.rs:1-185]`, `[crates/agent_ui/src/conversation_view.rs:1-120]()`  

---

### ACP Protocol and Connection

This covers implementation of the Agent Client Protocol (ACP), enabling external agent communication:

- `AcpThread` encapsulates thread message state, tool calls, and elicitation handling `[crates/acp_thread/src/acp_thread.rs:1-50]`.
- `AcpConnection` abstracts transport and session lifecycle management `[crates/acp_thread/src/connection.rs:95-150]`.
- Includes tools and utilities for debugging ACP sessions `[crates/agent_servers/src/acp.rs:1-20]`.
- Supports integration with external agent servers.

For details, see [ACP Protocol and Connection](#8.2).

Sources:  
`[crates/acp_thread/src/acp_thread.rs:1-60]`, `[crates/acp_thread/src/connection.rs:95-150]`, `[crates/agent_servers/src/acp.rs:1-25]()`  

---

### Agent Server Discovery

Handles discovery and management of available agent servers:

- `AgentServerStore` tracks native, extension, and custom agent server configurations `[crates/agent_servers/src/acp.rs:30-35]`.
- Supports `NativeAgentServer` (built-in Zed agent server) `[crates/agent/src/agent.rs:15-20]`.
- Extensible registry allowing dynamic addition of extension-based or remote agents.
- Includes UI for user configuration.

For details, see [Agent Server Discovery](#8.3).

Sources:  
`[crates/agent_servers/src/acp.rs:25-40]`, `[crates/agent/src/agent.rs:15-25]()`  

---

### Native Agent and Thread Management

Covers the orchestration of Zed’s built-in agents:

- `NativeAgent` coordinates agent logic, conversation thread entities, and tool execution `[crates/agent/src/thread.rs:1-15]`.
- `Thread` represents a conversation with entries, tool calls, and state `[crates/agent/src/thread.rs:140-170]`.
- Evaluation framework and detailed audit logs for tracking tool use and agent decisions.

For details, see [Native Agent and Thread Management](#8.4).

Sources:  
`[crates/agent/src/agent.rs:1-30]`, `[crates/agent/src/thread.rs:1-60]()`  

---

### Agent Tools

Enumerates the built-in AI agent tools that operate on code, project state, or invoke external commands:

- Implements the `AgentTool` trait.
- Examples include `TerminalTool`, `ReadFileTool`, `EditFileTool`, and `WebSearchTool` `[crates/agent/src/thread.rs:1-10]`.
- Permission system controls tool availability based on workspace restrictions and user settings `[crates/agent/src/thread.rs:70-75]`.
- Uses prompt templates and integrates MCP context server tools `[crates/agent/src/templates/system_prompt.hbs:1-81]`.

For details, see [Agent Tools](#8.5).

Sources:  
`[crates/agent/src/thread.rs:1-10]`, `[crates/agent/src/tools/terminal_tool.rs:1-70]`, `[crates/agent/src/templates/system_prompt.hbs:1-81]()`  

---

### Subagent and Thread Hierarchy

Manages spawned subagents and multi-threaded agent hierarchies:

- `SpawnAgentTool` used to create new subagent threads `[crates/agent/src/thread.rs:5-10]`.
- Controls agent spawning depth limits (`MAX_SUBAGENT_DEPTH`) `[crates/agent/src/thread.rs:75-80]`.
- Tracks parent-child thread relationships via `SubagentContext` `[crates/agent/src/thread.rs:140-150]`.
- Supports parallel agent executions for complex workflow orchestration.

For details, see [Subagent and Thread Hierarchy](#8.6).

Sources:  
`[crates/agent/src/thread.rs:5-10]`, `[crates/agent/src/thread.rs:75-80]`, `[crates/agent/src/thread.rs:140-150]()`  

---

### Thread Persistence

Responsible for durable storage of agent conversation threads:

- `ThreadStore` manages in-memory and persistent thread state.
- Backed by SQLite databases (`ThreadsDatabase`) for thread entries and metadata `[crates/agent/src/thread_store.rs:1-50]`.
- Supports worktree archiving and restoration to ensure thread durability across sessions.

For details, see [Thread Persistence](#8.7).

Sources:  
`[crates/agent/src/thread_store.rs:1-50]()`  

---

### Mention System and Context

Manages agent prompting context via mention references:

- Defines `MentionUri` data structures `[crates/acp_thread/src/acp_thread.rs:5-15]`.
- Implements multi-step mention resolution for code locations and project resources.
- Provides context pickers and completion providers to augment agent prompts with relevant code or documentation snippets `[crates/agent_ui/src/conversation_view.rs:85-95]`.

For details, see [Mention System and Context](#8.8).

Sources:  
`[crates/acp_thread/src/acp_thread.rs:5-15]`, `[crates/agent_ui/src/conversation_view.rs:85-95]()`  

---

### Agent Skills System

Introduces a skills framework for declarative AI agent capabilities:

- Authors skills in `SKILL.md` format.
- Auto-discovers skills inside project and global directories `[crates/agent/src/agent.rs:35-45]`.
- Integrates skills as callable agent tools.
- Catalogs skills and applies trust gating based on worktree trust status.

For details, see [Agent Skills System](#8.9).

Sources:  
`[crates/agent/src/agent.rs:35-45]()`  

---

### Agent Sandboxing

Provides security sandboxing for agent-executed terminal processes:

- Wraps subprocesses with OS-level sandboxing like Seatbelt (macOS), Bubblewrap (Linux), or Windows WSL sandboxing `[crates/acp_thread/src/terminal.rs:24-40]`.
- Mitigates TOCTOU vulnerabilities with descriptor-based access controls and verifies write paths `[crates/acp_thread/src/terminal.rs:40-55]`.
- Enforces network and filesystem access per `SandboxPolicy` `[crates/agent_ui/src/conversation_view/thread_view.rs:20-25]`.

For details, see [Agent Sandboxing](#8.10).

Sources:  
`[crates/acp_thread/src/terminal.rs:24-85]`, `[crates/agent_ui/src/conversation_view/thread_view.rs:20-25]()`  

---

## Feature-to-Implementation Bridge

This diagram connects user-facing AI agent system features with the core code entities implementing them:

```mermaid
graph TB
    subgraph "UserFacingCapabilities"
        ToolExecution["Tool Execution"]
        Persistence["Thread Persistence"]
        Sandboxing["Terminal Sandboxing"]
    end

    subgraph "CodeImplementation"
        TerminalTool["TerminalTool<br/>crates/agent/src/tools/terminal_tool.rs"]
        ThreadStore["ThreadStore<br/>crates/agent/src/thread_store.rs"]
        SandboxWrap["SandboxWrap<br/>crates/acp_thread/src/terminal.rs"]
    end

    ToolExecution --> TerminalTool
    Persistence --> ThreadStore
    Sandboxing --> SandboxWrap
```

**Diagram: Mapping AI Agent Features To Code Entities**

Sources:  
`[crates/agent/src/tools/terminal_tool.rs:1-70]`, `[crates/agent/src/thread_store.rs:1-50]`, `[crates/acp_thread/src/terminal.rs:24-75]()`

---

