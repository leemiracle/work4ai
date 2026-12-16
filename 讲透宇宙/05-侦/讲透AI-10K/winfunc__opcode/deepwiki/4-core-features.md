<!-- source: DeepWiki mcp.deepwiki.com · repo winfunc/opcode · page 4 Core Features · fetched 2026-11-19 -->

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/claude_binary.rs](src-tauri/src/claude_binary.rs)
- [src-tauri/src/commands/agents.rs](src-tauri/src/commands/agents.rs)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src/components/ClaudeCodeSession.tsx](src/components/ClaudeCodeSession.tsx)
- [src/components/FloatingPromptInput.tsx](src/components/FloatingPromptInput.tsx)
- [src/components/Topbar.tsx](src/components/Topbar.tsx)

</details>



This document provides an overview of the main functionality provided by the opcode application. It covers the four primary feature areas: Claude Code Sessions, Agent System, Project Management, and Usage Analytics. For detailed implementation information about specific components, see [User Interface](#5), and for backend architecture details, see [Backend Systems](#6).

## System Feature Architecture

The opcode application is built around four core functional areas that work together to provide a comprehensive Claude Code GUI experience:

```mermaid
graph TB
    subgraph "Core Features"
        Sessions["ClaudeCodeSession<br/>Interactive Claude sessions"]
        Agents["Agent System<br/>Custom AI agents"]
        Projects["Project Management<br/>Workspace organization"]
        Analytics["Usage Analytics<br/>Cost & performance tracking"]
    end
    
    subgraph "Supporting Components"
        FloatingInput["FloatingPromptInput<br/>Unified input interface"]
        StreamMessage["StreamMessage<br/>Real-time response rendering"]
        TimelineNav["TimelineNavigator<br/>Session history navigation"]
        AgentExecution["AgentExecution<br/>Agent runtime management"]
    end
    
    subgraph "Backend Services"
        AgentDb["AgentDb (SQLite)<br/>Agent storage & runs"]
        SessionPersistence["SessionPersistenceService<br/>Session state management"]
        ProcessRegistry["ProcessRegistryState<br/>Active process tracking"]
        ClaudeBinary["claude_binary<br/>Binary detection & execution"]
    end
    
    Sessions --> FloatingInput
    Sessions --> StreamMessage
    Sessions --> TimelineNav
    Sessions --> SessionPersistence
    Sessions --> ProcessRegistry
    
    Agents --> AgentExecution
    Agents --> AgentDb
    Agents --> ClaudeBinary
    
    Projects --> Sessions
    Projects --> Agents
    Projects --> SessionPersistence
    
    Analytics --> Sessions
    Analytics --> Agents
    Analytics --> AgentDb
    
    FloatingInput --> ClaudeBinary
    AgentExecution --> ProcessRegistry
```

Sources: [src/components/ClaudeCodeSession.tsx:1-100](), [src-tauri/src/commands/agents.rs:1-50](), [src/components/FloatingPromptInput.tsx:1-50]()

## Claude Code Sessions

The Claude Code Sessions feature represents the primary interaction mode with Claude, providing real-time streaming conversations with tool execution capabilities.

### Session Architecture

```mermaid
graph LR
    subgraph "Session Flow"
        User["User Input<br/>FloatingPromptInput"]
        Session["ClaudeCodeSession<br/>State management"]
        Stream["StreamMessage<br/>Response rendering"]
        Tools["Tool Widgets<br/>Specialized UI components"]
    end
    
    subgraph "Backend Processing"
        TauriCmd["execute_claude_code<br/>resume_claude_code"]
        ClaudeProcess["Claude Process<br/>External binary execution"]
        EventSystem["Tauri Events<br/>claude-output:sessionId<br/>claude-error:sessionId<br/>claude-complete:sessionId"]
    end
    
    subgraph "Persistence Layer"
        SessionFiles["Session JSONL Files<br/>~/.claude/projects/*/sessionId.jsonl"]
        SessionService["SessionPersistenceService<br/>State restoration"]
        Checkpoints["Checkpoint System<br/>Timeline navigation"]
    end
    
    User --> Session
    Session --> TauriCmd
    TauriCmd --> ClaudeProcess
    ClaudeProcess --> EventSystem
    EventSystem --> Session
    Session --> Stream
    Stream --> Tools
    
    Session --> SessionService
    SessionService --> SessionFiles
    Session --> Checkpoints
    Checkpoints --> SessionFiles
```

### Key Session Components

| Component | Purpose | File Location |
|-----------|---------|---------------|
| `ClaudeCodeSession` | Main session orchestrator | [src/components/ClaudeCodeSession.tsx:71-821]() |
| `FloatingPromptInput` | Unified input interface | [src/components/FloatingPromptInput.tsx:202-213]() |
| `StreamMessage` | Real-time message rendering | Referenced in [src/components/ClaudeCodeSession.tsx:19]() |
| `TimelineNavigator` | Session history navigation | Referenced in [src/components/ClaudeCodeSession.tsx:22]() |

The session system supports:
- **Real-time streaming** with session-scoped event listeners
- **Tool widget rendering** for specialized tool outputs
- **Checkpoint management** for session state snapshots
- **Session persistence** and restoration across app restarts
- **Model selection** between Sonnet and Opus
- **Thinking modes** for controlling Claude's reasoning depth

Sources: [src/components/ClaudeCodeSession.tsx:433-821](), [src/components/FloatingPromptInput.tsx:435-450]()

## Agent System

The Agent System enables users to create, manage, and execute custom AI agents with specialized system prompts and capabilities.

### Agent Architecture

```mermaid
graph TB
    subgraph "Agent Management"
        AgentList["Agent List UI<br/>Browse & select agents"]
        AgentCreation["Agent Creation<br/>Form-based agent builder"]
        AgentExecution["AgentExecution<br/>Runtime execution component"]
    end
    
    subgraph "Agent Storage"
        AgentTable["agents table<br/>SQLite schema"]
        AgentRunsTable["agent_runs table<br/>Execution history"]
        AgentDb["AgentDb<br/>Mutex<Connection>"]
    end
    
    subgraph "Execution Engine"
        ExecuteAgent["execute_agent command<br/>Tauri command handler"]
        SpawnSystem["spawn_agent_system<br/>Process spawning"]
        ProcessMonitor["Process monitoring<br/>Real-time JSONL parsing"]
        MetricsCalc["AgentRunMetrics<br/>Cost & performance calculation"]
    end
    
    subgraph "Agent Configuration"
        SystemPrompt["system_prompt<br/>Agent personality"]
        ModelConfig["model selection<br/>sonnet | opus"]
        Permissions["Permissions<br/>file_read | file_write | network"]
        Hooks["hooks configuration<br/>Project-specific settings"]
    end
    
    AgentList --> AgentDb
    AgentCreation --> AgentDb
    AgentExecution --> ExecuteAgent
    
    ExecuteAgent --> SpawnSystem
    SpawnSystem --> ProcessMonitor
    ProcessMonitor --> MetricsCalc
    ProcessMonitor --> AgentRunsTable
    
    AgentDb --> AgentTable
    AgentDb --> AgentRunsTable
    
    AgentCreation --> SystemPrompt
    AgentCreation --> ModelConfig
    AgentCreation --> Permissions
    AgentCreation --> Hooks
```

### Agent Database Schema

The agent system uses SQLite with the following core tables:

| Table | Key Fields | Purpose |
|-------|------------|---------|
| `agents` | `id`, `name`, `system_prompt`, `model`, `hooks` | Agent definitions |
| `agent_runs` | `id`, `agent_id`, `session_id`, `status`, `pid` | Execution tracking |
| `app_settings` | `key`, `value` | Global configuration |

### Agent Execution Flow

```mermaid
sequenceDiagram
    participant UI as "Agent UI"
    participant Cmd as "execute_agent"
    participant DB as "AgentDb"
    participant Spawn as "spawn_agent_system"
    participant Process as "Claude Process"
    participant Monitor as "JSONL Monitor"
    
    UI->>Cmd: "execute_agent(agent_id, task, project_path)"
    Cmd->>DB: "get_agent(agent_id)"
    DB-->>Cmd: "Agent configuration"
    Cmd->>DB: "INSERT INTO agent_runs"
    Cmd->>Spawn: "spawn_agent_system(args)"
    Spawn->>Process: "Command::new(claude_path).spawn()"
    Process-->>Monitor: "stdout JSONL stream"
    Monitor-->>UI: "Real-time metrics updates"
    Process->>DB: "UPDATE agent_runs SET status = 'completed'"
```

Sources: [src-tauri/src/commands/agents.rs:677-779](), [src-tauri/src/commands/agents.rs:214-344](), [src-tauri/src/commands/agents.rs:99-167]()

## Project Management

Project Management provides workspace organization with session history, checkpoint management, and project-specific configuration.

### Project Structure

```mermaid
graph TB
    subgraph "Project Organization"
        ProjectList["Project selection<br/>File system browser"]
        ProjectPath["project_path<br/>Working directory"]
        ClaudeDir["~/.claude/projects/<br/>Session storage"]
    end
    
    subgraph "Session Management"
        SessionList["Session history<br/>Per-project sessions"]
        SessionFiles["*.jsonl files<br/>JSONL conversation logs"]
        SessionRestore["loadSessionHistory<br/>State restoration"]
    end
    
    subgraph "Configuration"
        SettingsJson["settings.json<br/>Project hooks & config"]
        ClaudeMd["CLAUDE.md<br/>Project documentation"]
        MCPServers["MCP server config<br/>Tool integrations"]
    end
    
    subgraph "Checkpoint System"
        Checkpoints["Checkpoint creation<br/>State snapshots"]
        Timeline["TimelineNavigator<br/>History navigation"]
        AutoCheckpoint["auto_checkpoint_enabled<br/>Automatic snapshots"]
    end
    
    ProjectList --> ProjectPath
    ProjectPath --> ClaudeDir
    ClaudeDir --> SessionFiles
    SessionFiles --> SessionRestore
    SessionRestore --> SessionList
    
    ProjectPath --> SettingsJson
    ProjectPath --> ClaudeMd
    ProjectPath --> MCPServers
    
    SessionFiles --> Checkpoints
    Checkpoints --> Timeline
    Timeline --> AutoCheckpoint
```

### Session Persistence Service

The `SessionPersistenceService` manages session state across app restarts:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `saveSession` | Store session metadata | [src/components/ClaudeCodeSession.tsx:305-312]() |
| `loadSessionHistory` | Restore conversation state | [src/components/ClaudeCodeSession.tsx:295-338]() |
| `checkForActiveSession` | Detect running sessions | [src/components/ClaudeCodeSession.tsx:340-368]() |

Sources: [src/components/ClaudeCodeSession.tsx:295-368](), [src/services/sessionPersistence.ts]()

## Analytics and Monitoring

The analytics system provides comprehensive usage tracking, cost monitoring, and performance metrics across both sessions and agent executions.

### Analytics Architecture

```mermaid
graph TB
    subgraph "Data Collection"
        SessionMetrics["sessionMetrics.current<br/>Real-time session tracking"]
        AgentMetrics["AgentRunMetrics<br/>Agent execution metrics"]
        UsageEntries["usage_entries table<br/>Cost & token tracking"]
        EventTracking["PostHog events<br/>User behavior analytics"]
    end
    
    subgraph "Metrics Processing"
        TokenCalc["Token calculation<br/>input_tokens + output_tokens"]
        CostCalc["Cost calculation<br/>Model-based pricing"]
        DurationCalc["Duration tracking<br/>start_time to end_time"]
        ToolMetrics["Tool execution stats<br/>Success/failure rates"]
    end
    
    subgraph "Analytics Hooks"
        TrackEvent["useTrackEvent<br/>Event tracking hook"]
        ComponentMetrics["useComponentMetrics<br/>Component usage tracking"]
        WorkflowTracking["useWorkflowTracking<br/>User workflow analysis"]
        EnhancedEvents["Enhanced event tracking<br/>Detailed context & metrics"]
    end
    
    subgraph "Real-time Processing"
        JsonlParsing["JSONL stream parsing<br/>Live metric extraction"]
        MetricsUpdate["Real-time UI updates<br/>Token counts & costs"]
        SessionTracking["Session lifecycle events<br/>start/stop/error tracking"]
    end
    
    SessionMetrics --> TokenCalc
    SessionMetrics --> DurationCalc
    AgentMetrics --> CostCalc
    
    JsonlParsing --> SessionMetrics
    JsonlParsing --> AgentMetrics
    JsonlParsing --> MetricsUpdate
    
    TrackEvent --> EventTracking
    ComponentMetrics --> EventTracking
    WorkflowTracking --> SessionTracking
    
    TokenCalc --> UsageEntries
    CostCalc --> UsageEntries
    ToolMetrics --> EnhancedEvents
```

### Enhanced Analytics Features

The system tracks comprehensive metrics including:

- **Session Analytics**: Duration, token usage, model changes, checkpoint count
- **Tool Execution**: Success rates, execution times, file operations
- **Agent Performance**: Cost per execution, completion rates, error frequency
- **User Behavior**: Interaction patterns, feature usage, error recovery

Key analytics components:

| Component | Metrics Tracked | Location |
|-----------|----------------|----------|
| Session metrics | Prompts, tokens, tools, files, errors | [src/components/ClaudeCodeSession.tsx:119-134]() |
| Agent metrics | Duration, cost, tokens, message count | [src-tauri/src/commands/agents.rs:99-167]() |
| Enhanced events | Context-rich tracking with metadata | [src/components/ClaudeCodeSession.tsx:591-602]() |

Sources: [src/components/ClaudeCodeSession.tsx:637-693](), [src-tauri/src/commands/agents.rs:99-167](), [src/hooks/index.ts]()

## Feature Integration Flow

The core features work together through a unified event system and shared state management:

```mermaid
graph LR
    subgraph "User Actions"
        StartSession["Start Session<br/>FloatingPromptInput"]
        ExecuteAgent["Execute Agent<br/>AgentExecution"]
        ManageProject["Manage Project<br/>Project selection"]
    end
    
    subgraph "Shared Infrastructure"
        TauriEvents["Tauri Event System<br/>claude-output, claude-error, claude-complete"]
        ProcessRegistry["ProcessRegistryState<br/>Active process tracking"]
        ClaudeBinary["find_claude_binary<br/>Binary discovery & execution"]
    end
    
    subgraph "Data Persistence"
        SQLiteDB["SQLite Database<br/>agents, agent_runs, app_settings"]
        FileSystem["File System<br/>~/.claude/projects/*/"]
        Analytics["PostHog Analytics<br/>Usage & error tracking"]
    end
    
    StartSession --> TauriEvents
    ExecuteAgent --> TauriEvents
    StartSession --> ProcessRegistry
    ExecuteAgent --> ProcessRegistry
    
    TauriEvents --> ClaudeBinary
    ProcessRegistry --> ClaudeBinary
    
    StartSession --> FileSystem
    ExecuteAgent --> SQLiteDB
    ManageProject --> FileSystem
    
    StartSession --> Analytics
    ExecuteAgent --> Analytics
    ManageProject --> Analytics
```

This integrated architecture ensures that all features share common infrastructure while maintaining clear separation of concerns. The event-driven design enables real-time updates across the application, while the persistence layer ensures data consistency and recovery capabilities.

Sources: [src/components/ClaudeCodeSession.tsx:433-821](), [src-tauri/src/commands/agents.rs:677-779](), [src-tauri/src/process.rs](), [src-tauri/src/claude_binary.rs:35-95]()

---

