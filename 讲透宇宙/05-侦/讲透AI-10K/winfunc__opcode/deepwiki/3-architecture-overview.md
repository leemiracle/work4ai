<!-- source: DeepWiki mcp.deepwiki.com · repo winfunc/opcode · page 3 Architecture Overview · fetched 2026-11-19 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/mod.rs](src-tauri/src/commands/mod.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/App.tsx](src/App.tsx)
- [src/components/TabContent.tsx](src/components/TabContent.tsx)
- [src/contexts/ThemeContext.tsx](src/contexts/ThemeContext.tsx)
- [src/lib/api.ts](src/lib/api.ts)

</details>



This document provides a comprehensive overview of the opcode application architecture, explaining the core systems, their interactions, and how they work together to provide a GUI for Claude Code. The architecture follows a hybrid desktop application pattern using Tauri to bridge a React frontend with a Rust backend.

For specific information about individual features and components, see [Core Features](#4), [User Interface](#5), and [Backend Systems](#6). For development-specific architecture details, see [Development](#8).

## System Architecture Pattern

The opcode application is built on a three-tier architecture using the Tauri framework as the central bridge between a modern web frontend and a native Rust backend.

### High-Level System Design

```mermaid
graph TB
    subgraph "Frontend Layer"
        React["React/TypeScript Frontend"]
        TabSystem["TabProvider + useTabState"]
        ThemeProvider["ThemeProvider"]
        API["api.ts - API Client"]
    end
    
    subgraph "Tauri Bridge"
        TauriCore["@tauri-apps/api/core"]
        TauriEvents["Tauri Event System"]
        TauriCommands["invoke() handlers"]
    end
    
    subgraph "Backend Layer"
        MainRs["main.rs"]
        CommandMods["Command Modules"]
        ProcessRegistry["ProcessRegistryState"]
        AgentDb["AgentDb (SQLite)"]
        CheckpointState["CheckpointState"]
    end
    
    subgraph "External Systems"
        ClaudeAPI["Claude API"]
        FileSystem["~/.claude/ directory"]
        PostHog["PostHog Analytics"]
    end
    
    React --> API
    API --> TauriCore
    TauriCore --> TauriCommands
    TauriCommands --> CommandMods
    CommandMods --> MainRs
    
    MainRs --> ProcessRegistry
    MainRs --> AgentDb
    MainRs --> CheckpointState
    
    CommandMods --> ClaudeAPI
    CommandMods --> FileSystem
    React --> PostHog
    
    TauriEvents --> React
```

**Sources**: [src/App.tsx:1-535](), [src-tauri/src/main.rs:1-291](), [src/lib/api.ts:1-450](), [src-tauri/tauri.conf.json:1-104]()

### Core Framework Components

The application uses Tauri 2.x as its foundation, configured with specific security and capability settings:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `tauri.conf.json` | Main Tauri configuration | Window decorations disabled, transparent background, CSP policies |
| `main.rs` | Rust application entry point | Command handlers, state management initialization |
| `App.tsx` | React application root | Provider wrapping, view management, tab system initialization |
| `api.ts` | Frontend-backend bridge | Type-safe API client using `invoke()` calls |

**Sources**: [src-tauri/tauri.conf.json:12-36](), [src-tauri/src/main.rs:54-173](), [src/App.tsx:487-535](), [src/lib/api.ts:450-462]()

## Frontend Architecture

The React frontend is organized around a context-driven architecture with a sophisticated tab management system and real-time state synchronization.

### Component Hierarchy and State Management

```mermaid
graph TB
    App["App Component"]
    
    subgraph "Context Providers"
        ThemeProvider["ThemeProvider"]
        OutputCacheProvider["OutputCacheProvider"] 
        TabProvider["TabProvider"]
    end
    
    subgraph "Core UI Components"
        AppContent["AppContent"]
        CustomTitlebar["CustomTitlebar"]
        TabManager["TabManager"]
        TabContent["TabContent"]
    end
    
    subgraph "Feature Components"
        ClaudeCodeSession["ClaudeCodeSession"]
        AgentExecution["AgentExecution"]
        ProjectList["ProjectList"]
        SessionList["SessionList"]
        Settings["Settings"]
    end
    
    subgraph "State Hooks"
        useTabState["useTabState"]
        useAppLifecycle["useAppLifecycle"]
        useTrackEvent["useTrackEvent"]
    end
    
    App --> ThemeProvider
    ThemeProvider --> OutputCacheProvider
    OutputCacheProvider --> TabProvider
    TabProvider --> AppContent
    
    AppContent --> CustomTitlebar
    AppContent --> TabManager
    AppContent --> TabContent
    
    TabContent --> ClaudeCodeSession
    TabContent --> AgentExecution
    TabContent --> ProjectList
    TabContent --> SessionList
    TabContent --> Settings
    
    TabProvider --> useTabState
    AppContent --> useAppLifecycle
    AppContent --> useTrackEvent
```

**Sources**: [src/App.tsx:523-532](), [src/components/TabContent.tsx:1-536](), [src/contexts/ThemeContext.tsx:60-180]()

### Tab System Architecture

The tab system is the primary navigation paradigm, managing multiple concurrent sessions and views:

```mermaid
graph LR
    subgraph "Tab Types"
        ProjectsTab["'projects'"]
        ChatTab["'chat'"]
        AgentTab["'agent'"]
        AgentsTab["'agents'"]
        SettingsTab["'settings'"]
        UsageTab["'usage'"]
        MCPTab["'mcp'"]
        ClaudeMdTab["'claude-md'"]
    end
    
    subgraph "Tab State Management"
        TabContext["TabContext"]
        useTabState["useTabState Hook"]
        TabManager["TabManager Component"]
        TabContent["TabContent Component"]
    end
    
    subgraph "Tab Data"
        TabId["tab.id"]
        TabType["tab.type"] 
        SessionData["tab.sessionData"]
        AgentData["tab.agentData"]
        ProjectPath["tab.projectPath"]
    end
    
    TabContext --> useTabState
    useTabState --> TabManager
    useTabState --> TabContent
    
    TabManager --> TabId
    TabContent --> TabType
    TabContent --> SessionData
    TabContent --> AgentData
    TabContent --> ProjectPath
    
    ProjectsTab --> TabContent
    ChatTab --> TabContent
    AgentTab --> TabContent
```

**Sources**: [src/components/TabContent.tsx:26-43](), [src/hooks/useTabState.tsx:400-533](), [src/contexts/TabContext.tsx:1-200]()

## Backend Architecture

The Rust backend is organized into distinct command modules, each handling specific domain functionality with shared state management.

### Command Module Structure

```mermaid
graph TB
    subgraph "main.rs"
        TauriBuilder["tauri::Builder"]
        CommandHandlers["invoke_handler![]"]
        StateManagement["app.manage()"]
    end
    
    subgraph "Command Modules"
        AgentsCommands["commands::agents"]
        ClaudeCommands["commands::claude"]
        MCPCommands["commands::mcp"]
        UsageCommands["commands::usage"]
        StorageCommands["commands::storage"]
        ProxyCommands["commands::proxy"]
    end
    
    subgraph "Shared State"
        AgentDb["AgentDb(Mutex<Connection>)"]
        ProcessRegistryState["ProcessRegistryState"]
        CheckpointState["CheckpointState"]
        ClaudeProcessState["ClaudeProcessState"]
    end
    
    subgraph "External Integrations"
        SQLiteDb["SQLite Database"]
        ClaudeDir["~/.claude/ filesystem"]
        ClaudeAPI["Claude API calls"]
    end
    
    TauriBuilder --> CommandHandlers
    CommandHandlers --> AgentsCommands
    CommandHandlers --> ClaudeCommands
    CommandHandlers --> MCPCommands
    CommandHandlers --> UsageCommands
    CommandHandlers --> StorageCommands
    CommandHandlers --> ProxyCommands
    
    StateManagement --> AgentDb
    StateManagement --> ProcessRegistryState
    StateManagement --> CheckpointState
    StateManagement --> ClaudeProcessState
    
    AgentsCommands --> AgentDb
    ClaudeCommands --> CheckpointState
    AgentsCommands --> ProcessRegistryState
    ClaudeCommands --> ClaudeProcessState
    
    AgentsCommands --> SQLiteDb
    ClaudeCommands --> ClaudeDir
    ClaudeCommands --> ClaudeAPI
    AgentsCommands --> ClaudeAPI
```

**Sources**: [src-tauri/src/main.rs:174-287](), [src-tauri/src/commands/mod.rs:1-8](), [src-tauri/src/main.rs:113-141]()

### Process Management System

The backend manages long-running processes for Claude Code sessions and agent executions:

```mermaid
stateDiagram-v2
    [*] --> ProcessSpawn
    ProcessSpawn --> ProcessRunning: "execute_agent() / execute_claude_code()"
    ProcessRunning --> ProcessCompleted: "Natural completion"
    ProcessRunning --> ProcessCancelled: "kill_agent_session() / cancel_claude_execution()"
    ProcessRunning --> ProcessFailed: "Process error"
    
    ProcessCompleted --> [*]
    ProcessCancelled --> [*] 
    ProcessFailed --> [*]
    
    ProcessRunning --> ProcessRunning: "stream_session_output() events"
```

**Sources**: [src-tauri/src/commands/agents.rs:842-850](), [src-tauri/src/commands/claude.rs:574-581](), [src-tauri/src/process.rs:1-200]()

## Data Layer and Persistence

The application uses a multi-layered data persistence strategy combining SQLite, file system storage, and browser local storage.

### Data Storage Architecture

```mermaid
graph TB
    subgraph "SQLite Database"
        AgentsTable["agents table"]
        AgentRunsTable["agent_runs table"] 
        AppSettingsTable["app_settings table"]
        UsageEntriesTable["usage_entries table"]
    end
    
    subgraph "File System Storage"
        ClaudeDir["~/.claude/"]
        ProjectsDir["~/.claude/projects/"]
        SettingsJson["~/.claude/settings.json"]
        ClaudeMdFiles["CLAUDE.md files"]
        SessionJSONL["Session .jsonl files"]
    end
    
    subgraph "Browser Storage"
        ThemeSettings["Theme preferences"]
        TabState["Tab state"]
        AnalyticsConsent["Analytics consent"]
    end
    
    subgraph "External APIs"
        PostHogAPI["PostHog Analytics"]
        ClaudeAPI["Claude API"]
        GitHubAPI["GitHub Agents"]
    end
    
    AgentsTable --> AgentRunsTable
    AppSettingsTable --> UsageEntriesTable
    
    ProjectsDir --> SessionJSONL
    ProjectsDir --> ClaudeMdFiles
    ClaudeDir --> SettingsJson
    
    ThemeSettings --> TabState
    TabState --> AnalyticsConsent
```

**Sources**: [src-tauri/src/commands/agents.rs:1-50](), [src-tauri/src/commands/claude.rs:150-200](), [src/contexts/ThemeContext.tsx:66-100](), [src/lib/api.ts:450-1200]()

### Database Schema and APIs

The SQLite database schema supports the core application entities:

| Table | Purpose | Key Fields |
|-------|---------|------------|
| `agents` | Agent definitions | `id`, `name`, `system_prompt`, `model`, `hooks` |
| `agent_runs` | Agent execution history | `agent_id`, `session_id`, `status`, `project_path` |
| `app_settings` | Application configuration | `key`, `value` |
| `usage_entries` | Usage analytics | `project`, `model`, `input_tokens`, `cost` |

**Sources**: [src/lib/api.ts:114-241](), [src-tauri/src/commands/storage.rs:1-100]()

## Process Management and Real-time Communication

The application manages concurrent processes for Claude Code sessions and agent executions with real-time output streaming.

### Process Lifecycle Management

```mermaid
sequenceDiagram
    participant Frontend as "React Frontend"
    participant TauriAPI as "Tauri API"
    participant ProcessRegistry as "ProcessRegistryState"
    participant ClaudeProcess as "Claude Process"
    participant ClaudeAPI as "Claude API"
    
    Frontend->>TauriAPI: "execute_agent(agentId, projectPath, task)"
    TauriAPI->>ProcessRegistry: "Register new process"
    ProcessRegistry->>ClaudeProcess: "spawn_claude_process()"
    ClaudeProcess->>ClaudeAPI: "Stream requests"
    
    loop Real-time streaming
        ClaudeAPI-->>ClaudeProcess: "Response chunks"
        ClaudeProcess-->>ProcessRegistry: "JSONL output"
        ProcessRegistry-->>TauriAPI: "stream_session_output events"
        TauriAPI-->>Frontend: "Live output updates"
    end
    
    ClaudeProcess->>ProcessRegistry: "Process completed"
    ProcessRegistry->>TauriAPI: "Update agent_runs table"
    TauriAPI->>Frontend: "Final status update"
```

**Sources**: [src-tauri/src/commands/agents.rs:997-1004](), [src-tauri/src/process.rs:1-100](), [src/components/AgentRunOutputViewer.tsx:1-200]()

### Event-Driven Communication

The application uses Tauri's event system for real-time updates:

```mermaid
graph LR
    subgraph "Backend Events"
        SessionOutput["session-output-{runId}"]
        ProcessComplete["process-complete-{runId}"]
        ErrorEvents["error events"]
    end
    
    subgraph "Frontend Events"
        WindowEvents["window.addEventListener()"]
        CustomEvents["CustomEvent dispatch"]
        TabEvents["Tab navigation events"]
    end
    
    subgraph "Event Handlers"
        StreamingOutput["Real-time output display"]
        StatusUpdates["Status indicator updates"]  
        TabSwitching["Tab switching logic"]
        ErrorHandling["Error notification system"]
    end
    
    SessionOutput --> WindowEvents
    ProcessComplete --> WindowEvents
    ErrorEvents --> WindowEvents
    
    WindowEvents --> StreamingOutput
    WindowEvents --> StatusUpdates
    CustomEvents --> TabSwitching
    WindowEvents --> ErrorHandling
```

**Sources**: [src/components/AgentRunOutputViewer.tsx:100-200](), [src/components/TabContent.tsx:404-502](), [src/App.tsx:95-147]()

## Configuration and Settings Management

The application configuration is distributed across multiple layers with different scopes and persistence mechanisms.

### Configuration Hierarchy

```mermaid
graph TB
    subgraph "Application Settings"
        TauriConfig["tauri.conf.json"]
        AppSettings["app_settings table"]
        ProxySettings["proxy_* settings"]
    end
    
    subgraph "User Settings"
        ClaudeSettings["~/.claude/settings.json"]
        ThemeSettings["Browser localStorage"]
        AnalyticsConsent["PostHog consent"]
    end
    
    subgraph "Project Settings"
        MCPConfig[".mcp.json per project"]
        HooksConfig["hooks configuration"]
        CheckpointSettings["checkpoint strategy"]
    end
    
    subgraph "Runtime State"
        TabState["Active tab configuration"]
        ProcessState["Running process registry"]
        SessionState["Active Claude sessions"]
    end
    
    TauriConfig --> AppSettings
    AppSettings --> ProxySettings
    
    ClaudeSettings --> ThemeSettings
    ThemeSettings --> AnalyticsConsent
    
    MCPConfig --> HooksConfig
    HooksConfig --> CheckpointSettings
    
    TabState --> ProcessState
    ProcessState --> SessionState
```

**Sources**: [src-tauri/tauri.conf.json:1-104](), [src/contexts/ThemeContext.tsx:36-58](), [src-tauri/src/commands/proxy.rs:1-50](), [src-tauri/src/commands/mcp.rs:1-100]()

### Settings API Integration

The settings system provides type-safe access across the application layers:

```mermaid
graph LR
    subgraph "Frontend API"
        getSetting["api.getSetting()"]
        saveSetting["api.saveSetting()"]
        getClaudeSettings["api.getClaudeSettings()"]
        saveClaudeSettings["api.saveClaudeSettings()"]
    end
    
    subgraph "Backend Commands"
        get_app_setting["get_app_setting command"]
        save_app_setting["save_app_setting command"]
        get_claude_settings["get_claude_settings command"]
        save_claude_settings["save_claude_settings command"]
    end
    
    subgraph "Storage Layer"
        SQLiteTable["app_settings table"]
        ClaudeJSON["~/.claude/settings.json"]
        BrowserStorage["localStorage"]
    end
    
    getSetting --> get_app_setting
    saveSetting --> save_app_setting
    getClaudeSettings --> get_claude_settings
    saveClaudeSettings --> save_claude_settings
    
    get_app_setting --> SQLiteTable
    save_app_setting --> SQLiteTable
    get_claude_settings --> ClaudeJSON
    save_claude_settings --> ClaudeJSON
    
    getSetting --> BrowserStorage
    saveSetting --> BrowserStorage
```

**Sources**: [src/lib/api.ts:1150-1200](), [src-tauri/src/commands/claude.rs:550-627](), [src/contexts/ThemeContext.tsx:129-165]()

---

