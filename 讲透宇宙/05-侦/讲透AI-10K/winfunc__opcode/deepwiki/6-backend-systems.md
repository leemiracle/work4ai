<!-- source: DeepWiki mcp.deepwiki.com · repo winfunc/opcode · page 6 Backend Systems · fetched 2026-11-19 -->

# Backend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/claude_binary.rs](src-tauri/src/claude_binary.rs)
- [src-tauri/src/commands/agents.rs](src-tauri/src/commands/agents.rs)
- [src-tauri/src/commands/mod.rs](src-tauri/src/commands/mod.rs)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src/components/Topbar.tsx](src/components/Topbar.tsx)
- [src/lib/api.ts](src/lib/api.ts)

</details>



This document covers the Rust backend architecture of the opcode application, including the Tauri command system, data persistence, process management, and core service implementations. For information about the frontend user interface components, see [User Interface](#5). For development workflow and build processes, see [Development](#8).

## Architecture Overview

The opcode backend is built using Tauri, providing a Rust-powered backend that bridges to the React frontend. The architecture is organized around several core systems that handle agent management, Claude Code execution, data persistence, and real-time process monitoring.

### Backend Module Structure

```mermaid
graph TB
    main["main.rs<br/>Application Entry Point"]
    
    subgraph "Command Modules"
        cmd_mod["commands/mod.rs"]
        cmd_agents["commands/agents.rs<br/>Agent Management"]
        cmd_claude["commands/claude.rs<br/>Claude Code Interface"]
        cmd_mcp["commands/mcp.rs<br/>MCP Server Management"]
        cmd_usage["commands/usage.rs<br/>Usage Analytics"]
        cmd_storage["commands/storage.rs<br/>Database Operations"]
        cmd_proxy["commands/proxy.rs<br/>Proxy Settings"]
    end
    
    subgraph "Core Systems"
        claude_binary["claude_binary.rs<br/>Binary Detection"]
        process["process.rs<br/>Process Registry"]
        checkpoint["checkpoint/<br/>Session Checkpoints"]
    end
    
    subgraph "State Management"
        AgentDb["AgentDb<br/>SQLite Connection"]
        ProcessRegistryState["ProcessRegistryState<br/>Running Processes"]
        CheckpointState["CheckpointState<br/>Session Timeline"]
        ClaudeProcessState["ClaudeProcessState<br/>Claude Execution"]
    end
    
    main --> cmd_mod
    cmd_mod --> cmd_agents
    cmd_mod --> cmd_claude
    cmd_mod --> cmd_mcp
    cmd_mod --> cmd_usage
    cmd_mod --> cmd_storage
    cmd_mod --> cmd_proxy
    
    main --> claude_binary
    main --> process
    main --> checkpoint
    
    main --> AgentDb
    main --> ProcessRegistryState
    main --> CheckpointState
    main --> ClaudeProcessState
```

Sources: [src-tauri/src/main.rs:1-290](), [src-tauri/src/commands/mod.rs:1-8](), [src-tauri/src/lib.rs:1-15]()

### Tauri Command System Architecture

The backend exposes functionality through Tauri commands that are invoked from the frontend. Each command module handles a specific domain of functionality.

```mermaid
graph LR
    subgraph "Frontend API Layer"
        api_ts["api.ts<br/>TypeScript Client"]
    end
    
    subgraph "Tauri Bridge"
        invoke["invoke()<br/>Command Dispatcher"]
    end
    
    subgraph "Backend Command Handlers"
        list_agents["list_agents()"]
        execute_agent["execute_agent()"]
        create_agent["create_agent()"]
        list_projects["list_projects()"]
        execute_claude_code["execute_claude_code()"]
        get_usage_stats["get_usage_stats()"]
        mcp_list["mcp_list()"]
    end
    
    subgraph "Backend Services"
        agent_service["Agent Management<br/>Service Layer"]
        claude_service["Claude Code<br/>Service Layer"]
        db_service["Database<br/>Service Layer"]
    end
    
    api_ts --> invoke
    invoke --> list_agents
    invoke --> execute_agent
    invoke --> create_agent
    invoke --> list_projects
    invoke --> execute_claude_code
    invoke --> get_usage_stats
    invoke --> mcp_list
    
    list_agents --> agent_service
    execute_agent --> agent_service
    create_agent --> agent_service
    list_projects --> claude_service
    execute_claude_code --> claude_service
    get_usage_stats --> db_service
    mcp_list --> claude_service
```

Sources: [src/lib/api.ts:1-1200](), [src-tauri/src/main.rs:174-287]()

## Core Backend Systems

### Database System

The backend uses SQLite for data persistence, managed through the `AgentDb` state wrapper. The database stores agents, agent runs, application settings, and usage analytics.

#### Database Schema

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `agents` | Agent definitions | `id`, `name`, `system_prompt`, `model`, `hooks` |
| `agent_runs` | Execution history | `id`, `agent_id`, `session_id`, `status`, `pid` |
| `app_settings` | Application config | `key`, `value` |
| `usage_entries` | Usage analytics | `project`, `model`, `tokens`, `cost` |

```mermaid
graph TB
    subgraph "Database Layer"
        AgentDb["AgentDb<br/>Mutex&lt;Connection&gt;"]
        init_database["init_database()"]
        connection["SQLite Connection"]
    end
    
    subgraph "Data Structures"
        Agent["Agent<br/>id, name, system_prompt, model"]
        AgentRun["AgentRun<br/>agent_id, session_id, status, pid"]
        UsageEntry["UsageEntry<br/>project, tokens, cost"]
    end
    
    subgraph "Database Operations"
        create_agent["create_agent()"]
        list_agents["list_agents()"]
        execute_agent["execute_agent()"]
        list_agent_runs["list_agent_runs()"]
    end
    
    init_database --> AgentDb
    AgentDb --> connection
    
    create_agent --> Agent
    list_agents --> Agent
    execute_agent --> AgentRun
    list_agent_runs --> AgentRun
    
    Agent --> connection
    AgentRun --> connection
    UsageEntry --> connection
```

Sources: [src-tauri/src/commands/agents.rs:214-344](), [src-tauri/src/commands/agents.rs:24-75]()

### Process Management System

The `ProcessRegistryState` manages running processes for both agent execution and Claude Code sessions. It provides real-time tracking and output streaming capabilities.

```mermaid
graph TB
    subgraph "Process Registry"
        ProcessRegistryState["ProcessRegistryState<br/>process_map: Mutex&lt;HashMap&gt;"]
        ProcessInfo["ProcessInfo<br/>run_id, process_type, pid"]
        ProcessType["ProcessType<br/>AgentRun | ClaudeSession"]
    end
    
    subgraph "Process Operations"
        register_process["register_process()"]
        get_session_output["get_session_output()"]
        kill_agent_session["kill_agent_session()"]
        cleanup_finished_processes["cleanup_finished_processes()"]
    end
    
    subgraph "Process Types"
        AgentProcess["Agent Execution<br/>spawn_agent_system()"]
        ClaudeProcess["Claude Code Session<br/>execute_claude_code()"]
    end
    
    ProcessRegistryState --> ProcessInfo
    ProcessInfo --> ProcessType
    
    register_process --> ProcessRegistryState
    get_session_output --> ProcessRegistryState
    kill_agent_session --> ProcessRegistryState
    cleanup_finished_processes --> ProcessRegistryState
    
    AgentProcess --> register_process
    ClaudeProcess --> register_process
```

Sources: [src/lib/api.ts:4-18](), [src-tauri/src/commands/agents.rs:986-999](), [src-tauri/src/main.rs:137-141]()

### Claude Binary Management

The `claude_binary.rs` module handles detection and management of Claude Code installations across different environments (NVM, Homebrew, system paths).

```mermaid
graph TB
    subgraph "Claude Binary Detection"
        find_claude_binary["find_claude_binary()"]
        discover_claude_installations["discover_claude_installations()"]
        ClaudeInstallation["ClaudeInstallation<br/>path, version, source"]
    end
    
    subgraph "Detection Methods"
        try_which_command["try_which_command()"]
        find_nvm_installations["find_nvm_installations()"]
        find_standard_installations["find_standard_installations()"]
    end
    
    subgraph "Execution Support"
        create_command_with_env["create_command_with_env()"]
        spawn_agent_system["spawn_agent_system()"]
    end
    
    find_claude_binary --> discover_claude_installations
    discover_claude_installations --> ClaudeInstallation
    
    discover_claude_installations --> try_which_command
    discover_claude_installations --> find_nvm_installations
    discover_claude_installations --> find_standard_installations
    
    spawn_agent_system --> create_command_with_env
    create_command_with_env --> find_claude_binary
```

Sources: [src-tauri/src/claude_binary.rs:35-95](), [src-tauri/src/claude_binary.rs:146-165](), [src-tauri/src/claude_binary.rs:452-521]()

### Agent Execution Flow

The agent execution system coordinates between database storage, process management, and Claude binary execution to run AI agents.

```mermaid
graph TB
    subgraph "Agent Execution Pipeline"
        execute_agent["execute_agent()<br/>Tauri Command"]
        get_agent["get_agent()<br/>Database Query"]
        create_agent_run["Create AgentRun Record<br/>Database Insert"]
        find_claude_binary["find_claude_binary()<br/>Binary Discovery"]
        spawn_agent_system["spawn_agent_system()<br/>Process Creation"]
        register_process["register_process()<br/>Registry Update"]
    end
    
    subgraph "Real-time Streaming"
        stdout_task["stdout_task<br/>JSONL Processing"]
        stderr_task["stderr_task<br/>Error Handling"]
        emit_events["emit()<br/>Frontend Events"]
    end
    
    subgraph "Session Management"
        session_id_extraction["Extract session_id<br/>from JSONL"]
        update_database["Update AgentRun<br/>with session_id"]
        live_output_buffer["Live Output Buffer<br/>ProcessRegistry"]
    end
    
    execute_agent --> get_agent
    get_agent --> create_agent_run
    create_agent_run --> find_claude_binary
    find_claude_binary --> spawn_agent_system
    spawn_agent_system --> register_process
    
    spawn_agent_system --> stdout_task
    spawn_agent_system --> stderr_task
    
    stdout_task --> session_id_extraction
    stdout_task --> emit_events
    stderr_task --> emit_events
    
    session_id_extraction --> update_database
    stdout_task --> live_output_buffer
```

Sources: [src-tauri/src/commands/agents.rs:677-779](), [src-tauri/src/commands/agents.rs:815-1050](), [src-tauri/src/commands/agents.rs:872-948]()

## Data Flow and Integration

### Frontend-Backend Communication

The system uses Tauri's event system for bi-directional communication, with commands for requests and events for real-time updates.

```mermaid
sequenceDiagram
    participant Frontend as "React Frontend"
    participant TauriBridge as "Tauri Bridge"
    participant Backend as "Rust Backend"
    participant Database as "SQLite Database"
    participant Process as "Claude Process"
    
    Frontend->>TauriBridge: invoke("execute_agent", params)
    TauriBridge->>Backend: execute_agent()
    Backend->>Database: get_agent(id)
    Database-->>Backend: Agent data
    Backend->>Database: INSERT agent_run
    Backend->>Process: spawn Claude process
    Process-->>Backend: stdout/stderr streams
    Backend->>TauriBridge: emit("agent-output", data)
    TauriBridge-->>Frontend: Event received
    Process->>Backend: Process completion
    Backend->>Database: UPDATE agent_run status
```

Sources: [src-tauri/src/commands/agents.rs:677-779](), [src-tauri/src/commands/agents.rs:938-942]()

### State Management Architecture

The backend maintains several state objects that coordinate different aspects of the system:

| State Object | Purpose | Key Methods |
|--------------|---------|-------------|
| `AgentDb` | Database connection | `list_agents()`, `create_agent()` |
| `ProcessRegistryState` | Running processes | `register_process()`, `get_live_output()` |
| `CheckpointState` | Session checkpoints | `create_checkpoint()`, `restore_checkpoint()` |
| `ClaudeProcessState` | Claude execution | `execute_claude_code()`, `cancel_execution()` |

Sources: [src-tauri/src/main.rs:114-141](), [src-tauri/src/commands/agents.rs:96]()

### Error Handling and Resilience

The backend implements comprehensive error handling across all layers:

- **Database Errors**: Connection failures and transaction rollbacks
- **Process Errors**: Binary not found, execution failures, timeout handling
- **Network Errors**: Claude API failures and proxy configuration
- **File System Errors**: Permission issues and path resolution

Sources: [src-tauri/src/commands/agents.rs:743-748](), [src-tauri/src/claude_binary.rs:35-95]()

---

