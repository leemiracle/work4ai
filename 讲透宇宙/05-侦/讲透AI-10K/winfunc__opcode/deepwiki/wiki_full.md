# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/App.tsx](src/App.tsx)
- [src/components/TabContent.tsx](src/components/TabContent.tsx)

</details>



## Purpose and Scope

This document provides a high-level overview of the opcode repository, explaining its purpose as a GUI application for Claude Code and summarizing its key architectural components and capabilities. For detailed information about specific subsystems, see the following related pages:

- For installation and setup procedures, see [Getting Started](#2)
- For in-depth technical architecture details, see [Architecture Overview](#3)  
- For comprehensive feature documentation, see [Core Features](#4)
- For development and contribution guidelines, see [Development](#8)

## What is opcode

**opcode** is a desktop GUI application that serves as a comprehensive toolkit and management interface for Claude Code. Built with Tauri 2, it bridges the gap between Claude Code's command-line interface and a visual, user-friendly experience for AI-assisted development workflows.

The application functions as a "command center" that enables users to:
- Manage Claude Code projects and interactive sessions
- Create and execute custom AI agents with specialized behaviors  
- Monitor usage analytics and API costs
- Configure MCP (Model Context Protocol) servers
- Track session history with timeline and checkpoint management

**opcode** transforms Claude Code from a command-line tool into an integrated development environment with persistent state, visual navigation, and advanced workflow management capabilities.

Sources: [README.md:37-42](), [README.md:6-12]()

## System Architecture

The opcode application follows a hybrid desktop architecture using Tauri 2 as the bridge between a modern web frontend and a native Rust backend.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        App["App.tsx<br/>Main Application"]
        TabManager["TabManager<br/>Tab System"]
        TabContent["TabContent.tsx<br/>Content Routing"]
        ProjectList["ProjectList<br/>Project Browser"]
        ClaudeCodeSession["ClaudeCodeSession<br/>Interactive Sessions"]
        CCAgents["CCAgents<br/>Agent Management"]
    end
    
    subgraph "Tauri Bridge"
        TauriAPI["api.ts<br/>API Client"]
        Commands["Tauri Commands<br/>Rust Handlers"]
        Events["Event System<br/>Real-time Updates"]
    end
    
    subgraph "Backend Layer"  
        ProjectAPI["Project Management"]
        SessionAPI["Session Handling"]
        AgentSystem["Agent Execution"]
        Database["SQLite Database"]
        FileSystem["~/.claude/ Directory"]
    end
    
    subgraph "External Systems"
        ClaudeAPI["Claude API"]
        MCPServers["MCP Servers"]
        PostHog["PostHog Analytics"]
    end
    
    App --> TabManager
    TabManager --> TabContent
    TabContent --> ProjectList
    TabContent --> ClaudeCodeSession
    TabContent --> CCAgents
    
    ProjectList --> TauriAPI
    ClaudeCodeSession --> TauriAPI
    CCAgents --> TauriAPI
    
    TauriAPI --> Commands
    Commands --> Events
    
    Commands --> ProjectAPI
    Commands --> SessionAPI
    Commands --> AgentSystem
    Commands --> Database
    Commands --> FileSystem
    
    AgentSystem --> ClaudeAPI
    SessionAPI --> ClaudeAPI
    Commands --> MCPServers
    App --> PostHog
```

Sources: [src/App.tsx:1-50](), [src/components/TabContent.tsx:1-25](), [README.md:335-341]()

## Core Application Components

The application is built around a tab-based interface that manages different types of content and workflows.

### Application State and Navigation

```mermaid
graph TB
    subgraph "App.tsx Main State"
        AppContent["AppContent()<br/>Main Logic"]
        ViewState["view: View<br/>Navigation State"]
        TabState["useTabState()<br/>Tab Management"]
    end
    
    subgraph "Tab System"
        TabProvider["TabProvider<br/>Context"]
        TabManager["TabManager<br/>UI Component"]
        TabContent["TabContent<br/>Content Router"]
    end
    
    subgraph "Tab Types"
        ProjectsTab["'projects'<br/>ProjectList Component"]
        ChatTab["'chat'<br/>ClaudeCodeSession"]
        AgentsTab["'agents'<br/>Agents Component"]
        SettingsTab["'settings'<br/>Settings Component"]
        UsageTab["'usage'<br/>UsageDashboard"]
        MCPTab["'mcp'<br/>MCPManager"]
    end
    
    subgraph "View Types (Legacy)"
        WelcomeView["'welcome'"]
        ProjectsView["'projects'"]
        CCAgentsView["'cc-agents'"]
        EditorView["'editor'"]
        SettingsView["'settings'"]
    end
    
    AppContent --> ViewState
    AppContent --> TabState
    TabState --> TabProvider
    TabProvider --> TabManager
    TabProvider --> TabContent
    
    TabContent --> ProjectsTab
    TabContent --> ChatTab
    TabContent --> AgentsTab
    TabContent --> SettingsTab
    TabContent --> UsageTab
    TabContent --> MCPTab
    
    ViewState --> WelcomeView
    ViewState --> ProjectsView
    ViewState --> CCAgentsView
    ViewState --> EditorView
    ViewState --> SettingsView
```

Sources: [src/App.tsx:29-43](), [src/App.tsx:48-67](), [src/components/TabContent.tsx:136-374]()

## Data Flow and API Integration

The application manages data through a centralized API client that communicates with the Rust backend via Tauri commands.

### API and Data Management

```mermaid
graph LR
    subgraph "Frontend Data Flow"
        Components["React Components"]
        APIClient["api.ts<br/>API Client"]
        TabState["useTabState()<br/>Tab State"]
        ProjectState["Project State<br/>selectedProject"]
        SessionState["Session State<br/>sessions[]"]
    end
    
    subgraph "API Methods"
        listProjects["api.listProjects()"]
        getProjectSessions["api.getProjectSessions()"]
        createProject["api.createProject()"]
        getSetting["api.getSetting()"]
        getHomeDirectory["api.getHomeDirectory()"]
    end
    
    subgraph "Backend Storage"
        SQLiteDB["SQLite Database<br/>agents, agent_runs<br/>app_settings, usage_entries"]
        FileSystemData["File System<br/>~/.claude/projects/<br/>~/.claude/settings.json"]
        LocalStorage["Browser Storage<br/>theme, analytics consent"]
    end
    
    subgraph "External APIs"
        ClaudeAPI["Claude API<br/>Chat Completions"]
        PostHogAPI["PostHog<br/>Analytics Events"]
        MCPServers["MCP Servers<br/>Tool Providers"]
    end
    
    Components --> APIClient
    Components --> TabState
    APIClient --> ProjectState
    APIClient --> SessionState
    
    APIClient --> listProjects
    APIClient --> getProjectSessions
    APIClient --> createProject
    APIClient --> getSetting
    APIClient --> getHomeDirectory
    
    listProjects --> FileSystemData
    getProjectSessions --> FileSystemData
    createProject --> FileSystemData
    getSetting --> SQLiteDB
    
    Components --> PostHogAPI
    APIClient --> ClaudeAPI
    APIClient --> MCPServers
```

Sources: [src/App.tsx:152-164](), [src/App.tsx:169-182](), [src/components/TabContent.tsx:49-61](), [src/lib/api.ts]()

## Key Feature Systems

### Session Management System
The core feature that handles interactive Claude Code sessions with real-time streaming, project association, and checkpoint management. Sessions are managed through the `ClaudeCodeSession` component and persist across application restarts.

### Agent System  
Custom AI agents with specialized system prompts and behaviors. Agents are created via the `CreateAgent` component, managed in the `CCAgents` interface, and executed through the `AgentExecution` component with background process isolation.

### Project Organization
File system-based project management that scans the `~/.claude/projects/` directory, tracks session history per project, and provides visual navigation through the `ProjectList` component.

### Usage Analytics
Comprehensive cost and usage tracking via PostHog integration with privacy-first consent management. Tracks token usage, model costs, and performance metrics through the `UsageDashboard` component.

### MCP Integration
Model Context Protocol server management through the `MCPManager` component, allowing configuration of external tool providers and server connections for enhanced Claude capabilities.

### Timeline and Checkpoints
Session versioning system that allows creating save points during coding sessions, with visual timeline navigation and the ability to restore or fork from any checkpoint.

Sources: [README.md:70-108](), [src/App.tsx:4-27](), [src/components/TabContent.tsx:12-22]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bun.lock](bun.lock)
- [index.html](index.html)
- [package.json](package.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src/main.tsx](src/main.tsx)

</details>



This guide covers the initial setup, installation, and basic usage of opcode - a desktop GUI application for managing Claude Code sessions, custom AI agents, and project workflows. For detailed information about the architecture and core systems, see [Architecture Overview](#3). For comprehensive feature documentation, see [Core Features](#4).

## Prerequisites and System Requirements

Before installing opcode, ensure your system meets the following requirements:

### Development Environment
- **Node.js**: Version 18.x or higher (for frontend build process)
- **Rust**: Latest stable version (for Tauri backend compilation)
- **Operating System**: macOS, Windows, or Linux (with appropriate Tauri dependencies)

### Runtime Dependencies
The application requires several system-level dependencies that are automatically managed through the Tauri build process:

- **SQLite**: Bundled with the application via [rusqlite](src-tauri/Cargo.toml:36)
- **Native TLS**: Provided through `reqwest` with `native-tls-vendored` feature
- **Platform-specific UI libraries**: Automatically included via Tauri plugins

```mermaid
graph TD
    Prerequisites["Prerequisites Check"]
    NodeJS["Node.js 18+"]
    Rust["Rust Stable"]
    OS["Compatible OS"]
    
    Prerequisites --> NodeJS
    Prerequisites --> Rust
    Prerequisites --> OS
    
    NodeJS --> Build["Frontend Build Process"]
    Rust --> Backend["Tauri Backend Compilation"]
    OS --> Platform["Platform-specific Dependencies"]
    
    Build --> Bundle["Application Bundle"]
    Backend --> Bundle
    Platform --> Bundle
```

**Sources:** [package.json:59-69](), [src-tauri/Cargo.toml:19-56]()

## Installation Process

### Development Setup

1. **Clone and Install Dependencies**
   ```bash
   # Install frontend dependencies
   npm install
   # or using bun (recommended)
   bun install
   ```

2. **Verify Tauri Installation**
   ```bash
   npm run check
   ```
   This runs `tsc --noEmit && cd src-tauri && cargo check` to verify both TypeScript and Rust compilation.

3. **Development Build**
   ```bash
   npm run dev
   ```
   Starts the Vite development server with hot reload capabilities.

### Production Build

For distributable application bundles:

```bash
# Standard build
npm run build

# macOS DMG bundle
npm run build:dmg
```

The build process is defined in [package.json:7-13]() and produces platform-specific executables through the Tauri bundling system.

```mermaid
flowchart LR
    Install["bun install"]
    Check["npm run check"]
    Dev["npm run dev"]
    Build["npm run build"]
    
    Install --> Check
    Check --> Dev
    Check --> Build
    
    Dev --> DevApp["Development App"]
    Build --> ProdBundle["Production Bundle"]
    
    subgraph "Development"
        DevApp --> ViteServer["Vite Dev Server"]
        ViteServer --> TauriDev["Tauri Dev Mode"]
    end
    
    subgraph "Production"
        ProdBundle --> Executable["Platform Executable"]
        ProdBundle --> DMG["macOS DMG"]
    end
```

**Sources:** [package.json:7-13](), [src-tauri/Cargo.toml:68-72]()

## Application Initialization

### First Launch Setup

On first launch, opcode performs several initialization steps managed by the main application entry point:

1. **Analytics Initialization**: [src/main.tsx:12-13]()
   ```typescript
   analytics.initialize();
   resourceMonitor.startMonitoring(120000);
   ```

2. **Platform Detection**: [src/main.tsx:20-27]()
   - Detects macOS for platform-specific styling
   - Sets appropriate CSS classes on the document element

3. **PostHog Integration**: [src/main.tsx:47-54]()
   - Configures analytics with environment variables
   - Enables error tracking and performance monitoring

### Directory Structure Creation

The application automatically creates its data directory structure in the user's home directory:

- `~/.claude/projects/` - Project-specific session data
- `~/.claude/settings.json` - Application configuration
- `~/.claude/CLAUDE.md` - Project configuration files

This is managed through the Rust backend using the `dirs` crate as specified in [src-tauri/Cargo.toml:37]().

```mermaid
graph TB
    Launch["Application Launch"]
    
    subgraph "Frontend Initialization"
        Analytics["analytics.initialize()"]
        Platform["Platform Detection"]
        PostHog["PostHog Setup"]
    end
    
    subgraph "Backend Initialization"
        SQLite["SQLite Database Setup"]
        Dirs["~/.claude Directory Creation"]
        Settings["Settings JSON Loading"]
    end
    
    subgraph "UI Mounting"
        React["React Root Mounting"]
        Providers["Context Providers"]
        Routes["Route System"]
    end
    
    Launch --> Analytics
    Launch --> SQLite
    Analytics --> Platform
    Platform --> PostHog
    SQLite --> Dirs
    Dirs --> Settings
    PostHog --> React
    Settings --> React
    React --> Providers
    Providers --> Routes
```

**Sources:** [src/main.tsx:12-43](), [src-tauri/Cargo.toml:37]()

## Basic Application Concepts

### Core Entity Types

Understanding these fundamental concepts is essential for using opcode effectively:

1. **Projects**: Workspace containers for related Claude Code sessions
2. **Sessions**: Individual conversation threads with Claude
3. **Agents**: Custom AI agents with specific behaviors and prompts
4. **Tool Widgets**: Interactive components for displaying Claude's tool outputs

### Navigation Structure

The application uses a tab-based navigation system with two primary modes:

- **Projects Mode**: Manage Claude Code sessions and project workspaces
- **CC Agents Mode**: Create, execute, and manage custom AI agents

This structure is defined in the main application component and route handling system.

```mermaid
graph LR
    Welcome["Welcome Screen"]
    
    subgraph "Projects Mode"
        ProjectList["Project List"]
        SessionList["Session List"]
        ClaudeSession["Claude Session"]
        Timeline["Timeline Navigation"]
    end
    
    subgraph "CC Agents Mode"
        AgentList["Agent List"]
        CreateAgent["Create Agent"]
        ExecuteAgent["Execute Agent"]
        ImportAgent["Import Agent"]
    end
    
    subgraph "Shared Features"
        Settings["Settings"]
        Usage["Usage Dashboard"]
        MCP["MCP Manager"]
    end
    
    Welcome --> ProjectList
    Welcome --> AgentList
    
    ProjectList --> SessionList
    SessionList --> ClaudeSession
    ClaudeSession --> Timeline
    
    AgentList --> CreateAgent
    AgentList --> ExecuteAgent
    AgentList --> ImportAgent
    
    ProjectList --> Settings
    AgentList --> Settings
    ProjectList --> Usage
    AgentList --> Usage
    ProjectList --> MCP
    AgentList --> MCP
```

**Sources:** Referenced from system architecture diagrams and application flow analysis

## Key Configuration Options

### Environment Variables

The application uses several environment variables for configuration:

- `VITE_PUBLIC_POSTHOG_KEY`: PostHog analytics API key
- `VITE_PUBLIC_POSTHOG_HOST`: PostHog instance URL
- `MODE`: Development/production mode flag

These are referenced in [src/main.tsx:48-53]() for PostHog configuration.

### Database Schema

The SQLite database includes the following core tables:
- `agents`: Custom AI agent definitions
- `agent_runs`: Execution history for agents
- `app_settings`: Application configuration
- `usage_entries`: Analytics and usage tracking data

### Claude API Integration

The application integrates with Claude's API through the Rust backend, supporting:
- Streaming responses for real-time conversation
- Tool execution capabilities
- Multiple Claude model variants (Sonnet, Opus)

**Sources:** [src/main.tsx:48-53](), [src-tauri/Cargo.toml:46]()

## Next Steps

After completing the installation and understanding these basic concepts:

1. **Explore Projects**: Create your first project and start a Claude Code session
2. **Try Agents**: Experiment with the pre-built agents or create custom ones
3. **Review Settings**: Configure your preferred models and API settings
4. **Set Up MCP**: Connect to Model Context Protocol servers for extended capabilities

For detailed information about each of these areas, refer to the respective sections in [Core Features](#4) and [User Interface](#5).

---

# Page: Architecture Overview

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

# Page: Core Features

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

# Page: Claude Code Sessions

# Claude Code Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/claude.rs](src-tauri/src/commands/claude.rs)
- [src/components/ClaudeCodeSession.tsx](src/components/ClaudeCodeSession.tsx)
- [src/components/FloatingPromptInput.tsx](src/components/FloatingPromptInput.tsx)
- [src/components/GitHubAgentBrowser.tsx](src/components/GitHubAgentBrowser.tsx)
- [src/components/SessionOutputViewer.tsx](src/components/SessionOutputViewer.tsx)
- [src/components/StreamMessage.tsx](src/components/StreamMessage.tsx)
- [src/components/ToolWidgets.tsx](src/components/ToolWidgets.tsx)

</details>



This document covers the Claude Code Sessions system, which provides the primary interface for interactive conversations with Claude Code. It encompasses session management, real-time message streaming, tool execution visualization, and project integration. For information about the broader agent system, see [Agent System](#4.2). For project management functionality, see [Project Management](#4.3).

## Purpose and Scope

Claude Code Sessions form the core interactive experience of the opcode application, enabling users to engage in real-time conversations with Claude Code while maintaining session persistence, checkpoint management, and comprehensive tool execution visualization. The system handles session lifecycle management, streaming message processing, and seamless integration with the underlying Claude Code binary.

## System Architecture

### Core Components

```mermaid
graph TB
    subgraph "Frontend Components"
        CCS["ClaudeCodeSession"]
        FPI["FloatingPromptInput"] 
        SM["StreamMessage"]
        TW["ToolWidgets"]
        TOC["TimelineNavigator"]
        CS["CheckpointSettings"]
    end
    
    subgraph "Backend Commands"
        CCR["claude.rs commands"]
        PSM["ClaudeProcessState"]
        SP["SessionPersistenceService"]
    end
    
    subgraph "Event System"
        TO["tauri events"]
        EVT["claude-output:sessionId"]
        ERR["claude-error:sessionId"]
        COMP["claude-complete:sessionId"]
    end
    
    subgraph "Data Layer"
        JSONL["session.jsonl files"]
        PROJ["~/.claude/projects/"]
        CHKP["checkpoint data"]
    end
    
    CCS --> FPI
    CCS --> SM
    CCS --> TW
    CCS --> TOC
    CCS --> CS
    
    CCS --> CCR
    CCS --> PSM
    CCS --> SP
    
    CCR --> TO
    TO --> EVT
    TO --> ERR
    TO --> COMP
    
    EVT --> CCS
    ERR --> CCS
    COMP --> CCS
    
    CCR --> JSONL
    JSONL --> PROJ
    CS --> CHKP
```

Sources: [src/components/ClaudeCodeSession.tsx:1-500](), [src-tauri/src/commands/claude.rs:1-100](), [src/services/sessionPersistence.ts]()

The `ClaudeCodeSession` component serves as the central orchestrator, managing the interaction between user interface elements, backend processes, and data persistence layers.

### Message Processing Pipeline

```mermaid
sequenceDiagram
    participant U as "User"
    participant FPI as "FloatingPromptInput"
    participant CCS as "ClaudeCodeSession"
    participant CCR as "claude.rs"
    participant CP as "Claude Process"
    participant SM as "StreamMessage"
    
    U->>FPI: "Types prompt"
    FPI->>CCS: "handleSendPrompt(prompt, model)"
    CCS->>CCR: "executeClaudeCode/resumeClaudeCode"
    CCR->>CP: "spawn claude process"
    
    loop "Real-time streaming"
        CP->>CCR: "JSONL output"
        CCR->>CCS: "claude-output:sessionId event"
        CCS->>CCS: "parseStreamMessage"
        CCS->>SM: "render ClaudeStreamMessage"
        SM->>TW: "render tool widgets"
    end
    
    CP->>CCR: "process complete"
    CCR->>CCS: "claude-complete:sessionId event"
    CCS->>CCS: "updateSessionMetrics"
```

Sources: [src/components/ClaudeCodeSession.tsx:433-821](), [src/components/FloatingPromptInput.tsx:435-450](), [src-tauri/src/commands/claude.rs:577-617]()

## Session Lifecycle Management

### Session States and Transitions

| State | Description | Triggers | Component Responsibility |
|-------|-------------|----------|-------------------------|
| `isFirstPrompt: true` | New session initialization | Component mount without session prop | `ClaudeCodeSession.executeClaudeCode` |
| `isLoading: true` | Active Claude execution | Prompt submission, session resume | Event listeners setup via `listen()` |
| `hasActiveSessionRef.current: true` | Background process running | Claude process spawn | Process management in `claude.rs` |
| `extractedSessionInfo` populated | Session ID extracted from stream | First `system:init` message | Session persistence via `SessionPersistenceService` |

Sources: [src/components/ClaudeCodeSession.tsx:84-87](), [src/components/ClaudeCodeSession.tsx:458-461](), [src/components/ClaudeCodeSession.tsx:516-536]()

### Session Persistence

The session persistence mechanism operates through multiple layers:

```mermaid
graph LR
    subgraph "Session Data Flow"
        SI["session initialization"]
        EXT["extractedSessionInfo"]
        SPS["SessionPersistenceService"]
        JSONL["project/session.jsonl"]
    end
    
    subgraph "Recovery Mechanisms"
        CACHE["browser sessionStorage"]
        HIST["loadSessionHistory"]
        RESUME["reconnectToSession"]
    end
    
    SI --> EXT
    EXT --> SPS
    SPS --> JSONL
    SPS --> CACHE
    
    CACHE --> HIST
    JSONL --> HIST
    HIST --> RESUME
```

Sources: [src/components/ClaudeCodeSession.tsx:295-338](), [src/components/ClaudeCodeSession.tsx:370-429](), [src/services/sessionPersistence.ts]()

The `SessionPersistenceService.saveSession()` method stores session metadata for recovery, while `loadSessionHistory()` reconstructs the conversation state from JSONL files stored in `~/.claude/projects/{projectId}/{sessionId}.jsonl`.

## Message Streaming and Rendering

### Event-Driven Message Processing

The system employs a sophisticated event listening strategy to handle Claude Code's streaming output:

```mermaid
graph TB
    subgraph "Event Listener Strategy"
        GEN["Generic listeners (claude-output)"]
        SESS["Session-scoped listeners (claude-output:sessionId)"]
        SWITCH["Dynamic listener switching"]
    end
    
    subgraph "Message Processing"
        PARSE["JSON.parse(payload)"]
        FILTER["displayableMessages filter"]
        WIDGET["Tool widget rendering"]
        METRICS["Session metrics tracking"]
    end
    
    GEN --> SWITCH
    SWITCH --> SESS
    SESS --> PARSE
    PARSE --> FILTER
    FILTER --> WIDGET
    PARSE --> METRICS
```

Sources: [src/components/ClaudeCodeSession.tsx:484-545](), [src/components/ClaudeCodeSession.tsx:547-629](), [src/components/ClaudeCodeSession.tsx:168-229]()

The dual listener approach ensures message capture during session ID transitions, which can occur when Claude Code generates a new session ID even during resume operations.

### Message Filtering and Display Logic

The `displayableMessages` computation implements sophisticated filtering rules:

```typescript
// Key filtering logic from ClaudeCodeSession.tsx:169-229
const displayableMessages = useMemo(() => {
  return messages.filter((message, index) => {
    // Skip meta messages without meaningful content
    if (message.isMeta && !message.leafUuid && !message.summary) return false;
    
    // Skip user messages with only tool results that have dedicated widgets
    if (message.type === "user" && message.message) {
      // Complex tool result widget detection logic...
    }
    
    return true;
  });
}, [messages]);
```

Sources: [src/components/ClaudeCodeSession.tsx:168-229]()

## Tool Integration and Visualization

### Tool Widget Ecosystem

```mermaid
graph LR
    subgraph "Tool Categories"
        FS["File System Tools"]
        SYS["System Tools"] 
        AI["AI Tools"]
        MCP["MCP Tools"]
    end
    
    subgraph "Widget Components"
        LSW["LSWidget"]
        RW["ReadWidget"] 
        WW["WriteWidget"]
        BW["BashWidget"]
        TW["TaskWidget"]
        MCPW["MCPWidget"]
    end
    
    subgraph "Result Processing"
        TR["Tool Results Map"]
        PARSE["Result parsing"]
        RENDER["Widget rendering"]
    end
    
    FS --> LSW
    FS --> RW
    FS --> WW
    SYS --> BW
    AI --> TW
    MCP --> MCPW
    
    LSW --> TR
    RW --> TR
    WW --> TR
    BW --> TR
    TW --> TR
    MCPW --> TR
    
    TR --> PARSE
    PARSE --> RENDER
```

Sources: [src/components/ToolWidgets.tsx:1-100](), [src/components/StreamMessage.tsx:174-298]()

### Tool Result Correlation

The system maintains a `toolResults` map that correlates tool executions with their results:

```typescript
// Tool result tracking from StreamMessage.tsx:63-84
useEffect(() => {
  const results = new Map<string, any>();
  
  streamMessages.forEach(msg => {
    if (msg.type === "user" && msg.message?.content && Array.isArray(msg.message.content)) {
      msg.message.content.forEach((content: any) => {
        if (content.type === "tool_result" && content.tool_use_id) {
          results.set(content.tool_use_id, content);
        }
      });
    }
  });
  
  setToolResults(results);
}, [streamMessages]);
```

Sources: [src/components/StreamMessage.tsx:63-84](), [src/components/StreamMessage.tsx:174-298]()

## Analytics and Metrics Integration

### Session Metrics Tracking

The system implements comprehensive analytics through the `sessionMetrics` ref:

```typescript
// Enhanced metrics structure from ClaudeCodeSession.tsx:119-134
const sessionMetrics = useRef({
  firstMessageTime: null as number | null,
  promptsSent: 0,
  toolsExecuted: 0,
  toolsFailed: 0,
  filesCreated: 0,
  filesModified: 0,
  filesDeleted: 0,
  codeBlocksGenerated: 0,
  errorsEncountered: 0,
  lastActivityTime: Date.now(),
  toolExecutionTimes: [] as number[],
  checkpointCount: 0,
  wasResumed: !!session,
  modelChanges: [] as Array<{ from: string; to: string; timestamp: number }>,
});
```

Sources: [src/components/ClaudeCodeSession.tsx:119-134](), [src/components/ClaudeCodeSession.tsx:559-623]()

### Event Tracking Integration

```mermaid
graph TB
    subgraph "Analytics Events"
        PS["enhancedPromptSubmitted"]
        SS["enhancedSessionStopped"] 
        TE["tool execution tracking"]
        ER["enhancedError"]
    end
    
    subgraph "Metrics Collection"
        SM["sessionMetrics ref"]
        WT["workflowTracking"]
        CM["componentMetrics"]
    end
    
    subgraph "External Services"
        PH["PostHog Analytics"]
        TS["trackEvent hooks"]
    end
    
    PS --> SM
    SS --> SM
    TE --> SM
    ER --> SM
    
    SM --> WT
    SM --> CM
    
    WT --> TS
    CM --> TS
    TS --> PH
```

Sources: [src/components/ClaudeCodeSession.tsx:637-693](), [src/components/ClaudeCodeSession.tsx:781-799](), [src/hooks/useTrackEvent.ts]()

## Error Handling and Recovery

### Process Management and Cancellation

The system provides robust process management through the `ClaudeProcessState`:

```rust
// Process state management from claude.rs:14-25
pub struct ClaudeProcessState {
    pub current_process: Arc<Mutex<Option<Child>>>,
}
```

Cancellation is handled via the `cancelClaudeExecution` command, which terminates the active Claude process and emits appropriate cleanup events.

Sources: [src-tauri/src/commands/claude.rs:14-25](), [src/components/ClaudeCodeSession.tsx:913-944]()

### Reconnection Logic

Session recovery implements a multi-step reconnection process:

1. Check for active sessions via `listRunningClaudeSessions`
2. Match session IDs with the `ClaudeSession` process type
3. Set up session-scoped event listeners
4. Resume streaming from the current state

Sources: [src/components/ClaudeCodeSession.tsx:340-429](), [src-tauri/src/commands/claude.rs:344-367]()

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/claude_binary.rs](src-tauri/src/claude_binary.rs)
- [src-tauri/src/commands/agents.rs](src-tauri/src/commands/agents.rs)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src/components/AgentExecution.tsx](src/components/AgentExecution.tsx)
- [src/components/Agents.tsx](src/components/Agents.tsx)
- [src/components/CCAgents.tsx](src/components/CCAgents.tsx)
- [src/components/CreateAgent.tsx](src/components/CreateAgent.tsx)
- [src/components/RunningClaudeSessions.tsx](src/components/RunningClaudeSessions.tsx)
- [src/components/Topbar.tsx](src/components/Topbar.tsx)
- [src/components/UsageDashboard.original.tsx](src/components/UsageDashboard.original.tsx)
- [src/components/UsageDashboard.tsx](src/components/UsageDashboard.tsx)
- [src/contexts/TabContext.tsx](src/contexts/TabContext.tsx)

</details>



The Agent System provides custom AI agent creation, execution, and management capabilities within opcode. Users can create specialized Claude Code agents with custom system prompts, default tasks, and configurations, then execute them against projects with real-time monitoring and metrics collection.

For information about Claude Code session management, see [Claude Code Sessions](#4.1). For project organization, see [Project Management](#4.3).

## Architecture Overview

The Agent System follows a client-server architecture with Tauri bridging the React frontend and Rust backend:

```mermaid
graph TB
    subgraph "Frontend Components"
        CCAgents["CCAgents.tsx"]
        CreateAgent["CreateAgent.tsx"] 
        AgentExecution["AgentExecution.tsx"]
        Agents["Agents.tsx"]
    end
    
    subgraph "Tab Management"
        TabContext["TabContext.tsx"]
        TabState["Tab State"]
    end
    
    subgraph "Tauri Backend"
        AgentCommands["agents.rs commands"]
        AgentDb["AgentDb connection"]
        ProcessRegistry["ProcessRegistryState"]
    end
    
    subgraph "Storage"
        SQLiteDB["agents.db"]
        SessionFiles["Session JSONL files"]
        ClaudeDir["~/.claude/ directory"]
    end
    
    subgraph "External Systems"
        ClaudeBinary["Claude binary"]
        ClaudeAPI["Claude API"]
    end
    
    CCAgents --> AgentCommands
    CreateAgent --> AgentCommands
    AgentExecution --> AgentCommands
    AgentExecution --> TabContext
    
    AgentCommands --> AgentDb
    AgentCommands --> ProcessRegistry
    AgentCommands --> ClaudeBinary
    
    AgentDb --> SQLiteDB
    ClaudeBinary --> ClaudeAPI
    ClaudeBinary --> SessionFiles
    SessionFiles --> ClaudeDir
```

**Sources:** [src-tauri/src/commands/agents.rs:1-1099](), [src/components/CCAgents.tsx:1-583](), [src/components/AgentExecution.tsx:1-891](), [src/contexts/TabContext.tsx:1-258]()

## Data Model

The Agent System uses two primary data structures in SQLite:

| Entity | Purpose | Key Fields |
|--------|---------|------------|
| `Agent` | Agent configuration | `id`, `name`, `icon`, `system_prompt`, `model`, `hooks` |
| `AgentRun` | Execution instances | `id`, `agent_id`, `session_id`, `status`, `pid` |

### Agent Structure

```mermaid
erDiagram
    Agent {
        int id PK
        string name
        string icon
        text system_prompt
        text default_task
        string model
        boolean enable_file_read
        boolean enable_file_write  
        boolean enable_network
        text hooks
        datetime created_at
        datetime updated_at
    }
    
    AgentRun {
        int id PK
        int agent_id FK
        string agent_name
        string agent_icon
        text task
        string model
        string project_path
        string session_id
        string status
        int pid
        datetime process_started_at
        datetime created_at
        datetime completed_at
    }
    
    Agent ||--o{ AgentRun : "has many"
```

**Sources:** [src-tauri/src/commands/agents.rs:23-56](), [src-tauri/src/commands/agents.rs:224-282]()

## Agent Lifecycle

### Creation and Management

Agents are created through the `CreateAgent` component and managed via several Tauri commands:

```mermaid
graph LR
    Create["`create_agent`"] --> DB[("agents table")]
    Update["`update_agent`"] --> DB
    Delete["`delete_agent`"] --> DB
    List["`list_agents`"] --> DB
    Get["`get_agent`"] --> DB
    
    Export["`export_agent_to_file`"] --> File["agent.opcode.json"]
    Import["`import_agent_from_file`"] --> Create
```

Key commands:
- `create_agent` - Creates new agent record in database
- `update_agent` - Modifies existing agent configuration  
- `delete_agent` - Removes agent and associated runs
- `list_agents` - Retrieves all agents ordered by creation date
- `export_agent_to_file` - Exports agent to JSON file
- `import_agent_from_file` - Imports agent from JSON file

**Sources:** [src-tauri/src/commands/agents.rs:347-561](), [src/components/CreateAgent.tsx:59-104]()

### Execution Flow

Agent execution involves process spawning, session management, and real-time monitoring:

```mermaid
sequenceDiagram
    participant UI as "AgentExecution"
    participant API as "execute_agent"
    participant DB as "AgentDb"
    participant Proc as "Claude Process"
    participant Registry as "ProcessRegistry"
    
    UI->>API: Execute with agent_id, project_path, task
    API->>DB: Create AgentRun record
    API->>Proc: Spawn claude binary with args
    Proc->>Registry: Register process with PID
    
    loop Real-time streaming
        Proc-->>UI: JSONL output via events
        Proc-->>DB: Update session_id when extracted
    end
    
    Proc->>Registry: Process completion
    Registry->>DB: Update AgentRun status
    Registry->>UI: Emit completion event
```

**Sources:** [src-tauri/src/commands/agents.rs:677-779](), [src/components/AgentExecution.tsx:286-405]()

## Execution System

### Process Management

The `execute_agent` command handles the complete execution lifecycle:

1. **Initialization**: Creates `AgentRun` record with `pending` status
2. **Process Spawn**: Launches Claude binary with agent configuration
3. **Registration**: Registers process in `ProcessRegistry` for tracking  
4. **Monitoring**: Streams output via Tauri events
5. **Completion**: Updates database and cleans up resources

Key arguments passed to Claude binary:
- `-p` - Task prompt
- `--system-prompt` - Agent's system prompt
- `--model` - Selected model (sonnet/opus)
- `--output-format stream-json` - JSONL output format
- `--dangerously-skip-permissions` - Bypass permission prompts

**Sources:** [src-tauri/src/commands/agents.rs:751-763](), [src-tauri/src/commands/agents.rs:815-848]()

### Real-time Metrics

The system calculates execution metrics from JSONL session files:

```mermaid
graph TD
    JSONL["Session JSONL file"] --> Parser["AgentRunMetrics::from_jsonl"]
    Parser --> Tokens["Token counting"]
    Parser --> Duration["Duration calculation"] 
    Parser --> Cost["Cost calculation"]
    Parser --> Messages["Message counting"]
    
    Tokens --> Metrics["AgentRunMetrics"]
    Duration --> Metrics
    Cost --> Metrics
    Messages --> Metrics
    
    Metrics --> Combined["AgentRunWithMetrics"]
```

The `AgentRunMetrics::from_jsonl` function processes session output to extract:
- Total input/output tokens from `usage` fields
- Execution duration from timestamp ranges
- API costs from `cost` fields
- Message count from JSONL line count

**Sources:** [src-tauri/src/commands/agents.rs:99-167](), [src-tauri/src/commands/agents.rs:192-211]()

## Storage and Persistence

### Database Schema

The agent database uses SQLite with automatic schema migration:

```sql
-- agents table
CREATE TABLE agents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    icon TEXT NOT NULL,
    system_prompt TEXT NOT NULL,
    default_task TEXT,
    model TEXT NOT NULL DEFAULT 'sonnet',
    enable_file_read BOOLEAN NOT NULL DEFAULT 1,
    enable_file_write BOOLEAN NOT NULL DEFAULT 1,
    enable_network BOOLEAN NOT NULL DEFAULT 0,
    hooks TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- agent_runs table  
CREATE TABLE agent_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_id INTEGER NOT NULL,
    session_id TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    pid INTEGER,
    project_path TEXT NOT NULL,
    -- ... additional fields
    FOREIGN KEY (agent_id) REFERENCES agents(id) ON DELETE CASCADE
);
```

**Sources:** [src-tauri/src/commands/agents.rs:214-282]()

### Session Data Integration

Agent executions create Claude Code sessions stored in `~/.claude/projects/{encoded_project}/{session_id}.jsonl`. The system reads these files for real-time metrics via `read_session_jsonl`:

```mermaid
graph LR
    AgentRun --> SessionID["session_id field"]
    SessionID --> FilePath["~/.claude/projects/{project}/{session_id}.jsonl"]
    FilePath --> Metrics["Real-time metrics"]
    Metrics --> UI["AgentExecution UI"]
```

**Sources:** [src-tauri/src/commands/agents.rs:169-189]()

## User Interface Components

### Primary Components

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `CCAgents` | Main agent management | List, create, edit, delete, execute agents |
| `CreateAgent` | Agent creation/editing | Form with icon picker, model selection, prompt editor |
| `AgentExecution` | Real-time execution | Streaming output, metrics, stop/start controls |
| `AgentRunsList` | Execution history | Past runs with metrics and status |

### Tab Integration

Agent executions run in dedicated tabs managed by `TabContext`:

```mermaid
graph TB
    TabContext --> AgentTab["agent-execution tab"]
    AgentTab --> AgentData["agent configuration"]
    AgentTab --> ProjectPath["project directory"]
    AgentTab --> Status["running/complete/error"]
    
    AgentExecution --> TabState["updateTabStatus"]
    TabState --> TabContext
```

Tab types for agents:
- `agent-execution` - Active agent execution
- `create-agent` - Agent creation form
- `agents` - Agent management list

**Sources:** [src/contexts/TabContext.tsx:5-22](), [src/components/AgentExecution.tsx:289-293]()

### Event System

The UI uses Tauri events for real-time communication:

- `agent-output:{run_id}` - Streaming JSONL output
- `agent-error:{run_id}` - Error messages  
- `agent-complete:{run_id}` - Execution completion
- `agent-cancelled:{run_id}` - Manual cancellation

**Sources:** [src/components/AgentExecution.tsx:319-382](), [src-tauri/src/commands/agents.rs:939-942]()

---

# Page: Project Management

# Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/claude.rs](src-tauri/src/commands/claude.rs)
- [src/components/CheckpointSettings.tsx](src/components/CheckpointSettings.tsx)
- [src/components/MCPManager.tsx](src/components/MCPManager.tsx)
- [src/components/MarkdownEditor.tsx](src/components/MarkdownEditor.tsx)
- [src/components/ProjectList.tsx](src/components/ProjectList.tsx)
- [src/components/SessionList.tsx](src/components/SessionList.tsx)

</details>



This document covers the project management system in opcode, which handles the organization and lifecycle of development projects, their associated Claude Code sessions, and project-specific configuration files. The project management system enables users to organize their work into discrete projects, each containing multiple conversation sessions with Claude.

For information about Claude Code session execution and streaming, see [Claude Code Sessions](#4.1). For details about the agent creation and execution system, see [Agent System](#4.2). For configuration management and settings, see [Configuration and Settings](#7).

## System Overview

The project management system operates on a file-based architecture using the `~/.claude/` directory structure. Projects are automatically discovered from the filesystem and organized with their associated sessions and configuration files.

### Project Management Architecture

```mermaid
graph TB
    subgraph "Frontend Components"
        ProjectList["ProjectList"]
        SessionList["SessionList"] 
        MarkdownEditor["MarkdownEditor"]
        CheckpointSettings["CheckpointSettings"]
    end
    
    subgraph "Backend Commands"
        list_projects["list_projects()"]
        create_project["create_project()"]
        get_project_sessions["get_project_sessions()"]
        find_claude_md_files["find_claude_md_files()"]
    end
    
    subgraph "Data Structures"
        Project["Project struct"]
        Session["Session struct"]
        ClaudeMdFile["ClaudeMdFile struct"]
    end
    
    subgraph "File System"
        claude_dir["~/.claude/"]
        projects_dir["~/.claude/projects/"]
        session_files["*.jsonl files"]
        claude_md["CLAUDE.md files"]
        todos_dir["~/.claude/todos/"]
    end
    
    ProjectList --> list_projects
    ProjectList --> create_project
    SessionList --> get_project_sessions
    MarkdownEditor --> find_claude_md_files
    
    list_projects --> Project
    get_project_sessions --> Session
    find_claude_md_files --> ClaudeMdFile
    
    list_projects --> projects_dir
    get_project_sessions --> session_files
    find_claude_md_files --> claude_md
    get_project_sessions --> todos_dir
```

Sources: [src-tauri/src/commands/claude.rs:28-59](), [src/components/ProjectList.tsx:1-272](), [src/components/SessionList.tsx:1-183]()

### Project Data Flow

```mermaid
sequenceDiagram
    participant UI as "ProjectList Component"
    participant Backend as "claude.rs commands"
    participant FS as "File System (~/.claude/)"
    
    UI->>Backend: list_projects()
    Backend->>FS: Read ~/.claude/projects/
    FS-->>Backend: Directory listings
    Backend->>Backend: get_project_path_from_sessions()
    Backend->>FS: Read *.jsonl files for cwd
    FS-->>Backend: Project paths
    Backend-->>UI: Project[] array
    
    UI->>Backend: get_project_sessions(project_id)
    Backend->>FS: Read project directory
    FS-->>Backend: *.jsonl session files
    Backend->>Backend: extract_first_user_message()
    Backend->>FS: Read ~/.claude/todos/
    FS-->>Backend: Todo data
    Backend-->>UI: Session[] array
```

Sources: [src-tauri/src/commands/claude.rs:312-417](), [src-tauri/src/commands/claude.rs:467-551](), [src-tauri/src/commands/claude.rs:148-174]()

## Project Structure

### Project Entity Definition

The `Project` struct represents a project in the system:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `String` | Encoded directory name derived from project path |
| `path` | `String` | Original project path (decoded from directory name) |
| `sessions` | `Vec<String>` | List of session IDs (JSONL file names without extension) |
| `created_at` | `u64` | Unix timestamp when project directory was created |
| `most_recent_session` | `Option<u64>` | Unix timestamp of most recent session activity |

Sources: [src-tauri/src/commands/claude.rs:28-40]()

### File System Organization

Projects are organized in the `~/.claude/projects/` directory with encoded directory names:

```
~/.claude/
├── projects/
│   ├── -Users-username-dev-myproject/
│   │   ├── session-uuid-1.jsonl
│   │   ├── session-uuid-2.jsonl
│   │   └── session-uuid-3.jsonl
│   └── -Users-username-work-another-project/
│       └── session-uuid-4.jsonl
├── todos/
│   ├── session-uuid-1.json
│   └── session-uuid-4.json
└── settings.json
```

The `get_project_path_from_sessions()` function reads the first JSONL entry to determine the actual project path, as the directory encoding is not reliably reversible:

Sources: [src-tauri/src/commands/claude.rs:148-174](), [src-tauri/src/commands/claude.rs:176-184]()

### Project Discovery and Creation

The `list_projects()` command discovers existing projects and the `create_project()` command establishes new project directories:

```mermaid
graph TD
    subgraph "Project Discovery"
        scan_dirs["Scan ~/.claude/projects/"]
        read_metadata["Read directory metadata"]
        extract_path["get_project_path_from_sessions()"]
        scan_sessions["Scan *.jsonl files"]
        sort_projects["Sort by most_recent_session"]
    end
    
    subgraph "Project Creation"
        encode_path["Encode path: path.replace('/', '-')"]
        create_dir["fs::create_dir_all(project_dir)"]
        return_project["Return Project struct"]
    end
    
    scan_dirs --> read_metadata
    read_metadata --> extract_path
    extract_path --> scan_sessions
    scan_sessions --> sort_projects
    
    encode_path --> create_dir
    create_dir --> return_project
```

Sources: [src-tauri/src/commands/claude.rs:312-417](), [src-tauri/src/commands/claude.rs:420-464]()

## Session Management

### Session Entity Definition

The `Session` struct represents a Claude Code conversation session:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `String` | Session UUID |
| `project_id` | `String` | Parent project identifier |
| `project_path` | `String` | Absolute path to project directory |
| `todo_data` | `Option<serde_json::Value>` | Optional todo metadata |
| `created_at` | `u64` | Unix timestamp of session file creation |
| `first_message` | `Option<String>` | Content of first user message |
| `message_timestamp` | `Option<String>` | Timestamp of first user message |

Sources: [src-tauri/src/commands/claude.rs:43-59]()

### Session File Processing

Sessions are stored as JSONL (JSON Lines) files containing conversation history. The `extract_first_user_message()` function processes these files to extract preview information:

```mermaid
graph LR
    subgraph "JSONL Processing"
        read_file["fs::File::open(jsonl_path)"]
        parse_lines["BufReader::lines()"]
        filter_user["Filter role == 'user'"]
        skip_commands["Skip command tags"]
        extract_content["Extract message content"]
    end
    
    read_file --> parse_lines
    parse_lines --> filter_user
    filter_user --> skip_commands
    skip_commands --> extract_content
```

The function filters out system-generated messages and command outputs to find the first genuine user interaction.

Sources: [src-tauri/src/commands/claude.rs:187-223]()

### Session History Loading

The `load_session_history()` command reconstructs the complete conversation:

```mermaid
sequenceDiagram
    participant UI as "Session UI"
    participant Backend as "load_session_history()"
    participant FS as "JSONL File"
    
    UI->>Backend: load_session_history(session_id, project_id)
    Backend->>FS: Open ~/.claude/projects/{project_id}/{session_id}.jsonl
    FS-->>Backend: File handle
    Backend->>FS: Read lines with BufReader
    FS-->>Backend: Raw JSONL lines
    Backend->>Backend: Parse each line as JSON
    Backend-->>UI: Vec<serde_json::Value>
```

Sources: [src-tauri/src/commands/claude.rs:872-908]()

## File Management

### CLAUDE.md File Discovery

The system can locate and manage `CLAUDE.md` files throughout a project directory using `find_claude_md_files()`:

```mermaid
graph TD
    subgraph "File Discovery"
        start_search["find_claude_md_recursive()"]
        read_dir["fs::read_dir(current_path)"]
        filter_hidden["Skip .* files/dirs"]
        check_type["File or Directory?"]
        recurse["Recurse into subdirectory"]
        check_name["Case-insensitive 'CLAUDE.md'"]
        create_metadata["Create ClaudeMdFile struct"]
    end
    
    start_search --> read_dir
    read_dir --> filter_hidden
    filter_hidden --> check_type
    check_type -->|Directory| recurse
    check_type -->|File| check_name
    recurse --> read_dir
    check_name --> create_metadata
```

The discovery process skips common build directories (`node_modules`, `target`, `.git`, etc.) and creates `ClaudeMdFile` structs with metadata:

| Field | Type | Description |
|-------|------|-------------|
| `relative_path` | `String` | Path relative to project root |
| `absolute_path` | `String` | Full filesystem path |
| `size` | `u64` | File size in bytes |
| `modified` | `u64` | Last modified timestamp |

Sources: [src-tauri/src/commands/claude.rs:755-838](), [src-tauri/src/commands/claude.rs:105-115]()

### System Prompt Management

The global `CLAUDE.md` system prompt is managed through dedicated commands:

- `get_system_prompt()` - Reads `~/.claude/CLAUDE.md`
- `save_system_prompt(content)` - Writes system prompt content
- `read_claude_md_file(file_path)` - Reads project-specific CLAUDE.md files
- `save_claude_md_file(file_path, content)` - Saves project-specific files

Sources: [src-tauri/src/commands/claude.rs:621-633](), [src-tauri/src/commands/claude.rs:724-734]()

## User Interface Components

### ProjectList Component

The `ProjectList` component provides the main interface for project selection and management:

```mermaid
graph LR
    subgraph "ProjectList Features"
        display_projects["Display projects grid"]
        pagination["Pagination controls"]
        project_paths["Format display paths"]
        open_project["Open new project"]
        view_toggle["View all/less toggle"]
    end
    
    subgraph "Project Display Logic"
        getProjectName["getProjectName()"]
        getDisplayPath["getDisplayPath()"]
        home_relative["Make paths home-relative"]
        truncate["Truncate long paths"]
    end
    
    display_projects --> getProjectName
    display_projects --> getDisplayPath
    getDisplayPath --> home_relative
    home_relative --> truncate
```

Key features include:
- Home-relative path display (`~/dev/project` instead of `/Users/username/dev/project`)
- Path truncation with ellipsis for long paths
- Pagination for large project lists
- Recent activity sorting

Sources: [src/components/ProjectList.tsx:39-74](), [src/components/ProjectList.tsx:86-272]()

### SessionList Component

The `SessionList` component displays sessions within a selected project:

- Paginated session display (12 sessions per page)
- First message preview extraction
- Todo indicator for sessions with associated todo data
- Session timestamp display
- CLAUDE.md file management integration

Sources: [src/components/SessionList.tsx:39-183]()

### CheckpointSettings Component

The `CheckpointSettings` component manages session checkpoint configuration:

| Setting | Type | Options |
|---------|------|---------|
| Auto-checkpoint | Boolean | Enabled/Disabled |
| Strategy | Enum | `manual`, `per_prompt`, `per_tool_use`, `smart` |
| Keep Count | Number | Number of checkpoints to retain |

The component provides checkpoint cleanup functionality and storage management.

Sources: [src/components/CheckpointSettings.tsx:38-302]()

### MarkdownEditor Component

The `MarkdownEditor` component provides a rich text editor for CLAUDE.md files using the `@uiw/react-md-editor` library with:

- Live preview and edit modes
- Auto-save detection for unsaved changes
- Integration with the system prompt API
- Error handling and success notifications

Sources: [src/components/MarkdownEditor.tsx:27-153]()

---

# Page: Usage Analytics and Monitoring

# Usage Analytics and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/CCAgents.tsx](src/components/CCAgents.tsx)
- [src/components/CreateAgent.tsx](src/components/CreateAgent.tsx)
- [src/components/NFOCredits.tsx](src/components/NFOCredits.tsx)
- [src/components/RunningClaudeSessions.tsx](src/components/RunningClaudeSessions.tsx)
- [src/components/UsageDashboard.original.tsx](src/components/UsageDashboard.original.tsx)
- [src/components/UsageDashboard.tsx](src/components/UsageDashboard.tsx)
- [src/lib/analytics/consent.ts](src/lib/analytics/consent.ts)
- [src/lib/analytics/events.ts](src/lib/analytics/events.ts)
- [src/lib/analytics/index.ts](src/lib/analytics/index.ts)
- [src/lib/analytics/types.ts](src/lib/analytics/types.ts)

</details>



This document covers the usage tracking and cost monitoring capabilities in opcode, including the Usage Dashboard interface, analytics event collection, and privacy controls. These features help users understand their Claude API consumption patterns and associated costs.

For information about the developer analytics infrastructure and error tracking implementation, see [Analytics and Error Tracking](#8.3).

## Usage Dashboard

The primary interface for monitoring Claude API usage is the `UsageDashboard` component, which provides comprehensive cost and usage analytics across different time periods and organizational dimensions.

### Dashboard Architecture

```mermaid
graph TB
    subgraph "Frontend Components"
        UsageDashboard["UsageDashboard.tsx"]
        UsageDashboardOriginal["UsageDashboard.original.tsx"]
    end
    
    subgraph "API Layer"
        getUsageStats["api.getUsageStats()"]
        getSessionStats["api.getSessionStats()"]
        getUsageByDateRange["api.getUsageByDateRange()"]
    end
    
    subgraph "Data Types"
        UsageStats["UsageStats"]
        ProjectUsage["ProjectUsage"]
    end
    
    subgraph "Backend Storage"
        SQLiteDB[("SQLite Database")]
        usage_entries["usage_entries table"]
    end
    
    UsageDashboard --> getUsageStats
    UsageDashboard --> getSessionStats
    UsageDashboard --> getUsageByDateRange
    
    getUsageStats --> UsageStats
    getSessionStats --> ProjectUsage
    getUsageByDateRange --> UsageStats
    
    getUsageStats --> SQLiteDB
    getSessionStats --> SQLiteDB
    getUsageByDateRange --> SQLiteDB
    
    SQLiteDB --> usage_entries
```

Sources: [src/components/UsageDashboard.tsx:1-724](), [src/lib/api.ts:6]()

### Data Views and Filtering

The Usage Dashboard organizes data across multiple dimensions with date range filtering capabilities:

| View | Description | Data Source |
|------|-------------|-------------|
| Overview | Summary metrics and top consumers | `stats.total_cost`, `stats.by_model`, `stats.by_project` |
| By Model | Usage breakdown by Claude model | `stats.by_model[]` |
| By Project | Usage grouped by project path | `stats.by_project[]` |
| By Session | Individual session costs | `sessionStats[]` |
| Timeline | Daily usage trends | `stats.by_date[]` |

The dashboard supports three time ranges through `selectedDateRange` state:
- Last 7 Days (`"7d"`)
- Last 30 Days (`"30d"`) 
- All Time (`"all"`)

Sources: [src/components/UsageDashboard.tsx:35-36](), [src/components/UsageDashboard.tsx:369-375]()

### Performance Optimizations

The `UsageDashboard` implements several performance optimizations:

```mermaid
graph LR
    subgraph "Caching Layer"
        dataCache["dataCache Map"]
        CACHE_DURATION["10 minute TTL"]
    end
    
    subgraph "Lazy Loading"
        hasLoadedTabs["hasLoadedTabs Set"]
        activeTab["activeTab state"]
    end
    
    subgraph "Data Processing"
        formatCurrency["formatCurrency()"]
        formatTokens["formatTokens()"]
        formatNumber["formatNumber()"]
    end
    
    dataCache --> CACHE_DURATION
    hasLoadedTabs --> activeTab
    
    getCachedData["getCachedData()"] --> dataCache
    setCachedData["setCachedData()"] --> dataCache
    
    formatCurrency --> summaryCards["Summary Cards"]
    formatTokens --> summaryCards
    formatNumber --> summaryCards
```

Sources: [src/components/UsageDashboard.tsx:23-26](), [src/components/UsageDashboard.tsx:44-65](), [src/components/UsageDashboard.tsx:177-201]()

## Analytics and Event Tracking

The application includes a comprehensive analytics system built on PostHog for tracking user interactions and system performance.

### Analytics Service Architecture

```mermaid
graph TB
    subgraph "Analytics Core"
        AnalyticsService["AnalyticsService"]
        ConsentManager["ConsentManager"]
        eventQueue["eventQueue[]"]
    end
    
    subgraph "Event System"
        eventBuilders["eventBuilders"]
        ANALYTICS_EVENTS["ANALYTICS_EVENTS"]
        sanitizers["sanitizers"]
    end
    
    subgraph "External Service"
        PostHog["PostHog API"]
        phc_key["phc_6seRe1SJkFckJU2qQWeeIy62kaSoaUbCsdVCm1TQZg8"]
    end
    
    subgraph "Storage"
        localStorage["localStorage"]
        ANALYTICS_STORAGE_KEY["opcode-analytics-settings"]
    end
    
    AnalyticsService --> ConsentManager
    AnalyticsService --> eventQueue
    AnalyticsService --> PostHog
    
    eventBuilders --> ANALYTICS_EVENTS
    eventBuilders --> sanitizers
    
    ConsentManager --> localStorage
    localStorage --> ANALYTICS_STORAGE_KEY
    
    PostHog --> phc_key
```

Sources: [src/lib/analytics/index.ts:16-44](), [src/lib/analytics/consent.ts:5-16](), [src/lib/analytics/events.ts:48-134]()

### Event Categories and Types

The analytics system tracks events across multiple categories:

| Category | Event Types | Example Events |
|----------|-------------|----------------|
| Session | Session lifecycle | `session_created`, `prompt_submitted`, `session_stopped` |
| Agent | Agent execution | `agent_started`, `agent_progress`, `agent_error` |
| MCP | MCP server operations | `mcp_server_added`, `mcp_tool_invoked` |
| Performance | System metrics | `performance_bottleneck`, `memory_warning` |
| Errors | Error tracking | `api_error`, `ui_error` |
| Features | Feature usage | `feature_used`, `slash_command_executed` |

Sources: [src/lib/analytics/types.ts:33-102](), [src/lib/analytics/events.ts:48-134]()

### Privacy and Data Sanitization

The analytics system implements privacy-first design with comprehensive data sanitization:

```mermaid
graph LR
    subgraph "Data Sanitization"
        sanitizeFilePath["sanitizeFilePath()"]
        sanitizeProjectPath["sanitizeProjectPath()"]
        sanitizeErrorMessage["sanitizeErrorMessage()"]
        sanitizeAgentName["sanitizeAgentName()"]
    end
    
    subgraph "PII Removal Patterns"
        file_paths["/path/to/file → *.ext"]
        api_keys["20+ char strings → ***"]
        emails["user@domain.com → ***@***.***"]
        projects["project_name → project"]
    end
    
    sanitizeFilePath --> file_paths
    sanitizeErrorMessage --> api_keys
    sanitizeErrorMessage --> emails
    sanitizeProjectPath --> projects
```

Sources: [src/lib/analytics/events.ts:648-700]()

## Data Storage and Privacy Controls

### Consent Management

The `ConsentManager` handles user privacy preferences and analytics consent:

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> LoadStored : localStorage exists
    Initialize --> DefaultSettings : No stored settings
    
    LoadStored --> Consented : enabled=true
    LoadStored --> NotConsented : enabled=false
    DefaultSettings --> Consented : Default: enabled=true
    
    Consented --> grantConsent : User action
    NotConsented --> revokeConsent : User action
    
    grantConsent --> InitializePostHog
    revokeConsent --> OptOutCapturing
    
    InitializePostHog --> TrackEvents
    OptOutCapturing --> [*]
```

Sources: [src/lib/analytics/consent.ts:17-55](), [src/lib/analytics/index.ts:46-65]()

### Performance Monitoring

The system includes built-in performance tracking capabilities:

```mermaid
graph TB
    subgraph "Performance Tracking"
        PerformanceTracker["PerformanceTracker"]
        performanceData["performanceData Map"]
        recordMetric["recordMetric()"]
    end
    
    subgraph "Metrics Collection"
        duration["operation duration"]
        percentiles["p50, p95, p99"]
        sample_size["sample_size"]
    end
    
    subgraph "Resource Monitoring"
        ResourceMonitor["ResourceMonitor"]
        memory_usage["memory_usage_mb"]
        cpu_usage["cpu_usage_percent"]
    end
    
    recordMetric --> performanceData
    performanceData --> percentiles
    percentiles --> sample_size
    
    ResourceMonitor --> memory_usage
    ResourceMonitor --> cpu_usage
```

Sources: [src/lib/analytics/index.ts:285-351](), [src/lib/analytics/index.ts:14]()

## Integration with Core Features

The analytics system integrates with major application features to provide comprehensive usage insights:

### Session Tracking Integration

```mermaid
sequenceDiagram
    participant User
    participant ClaudeSession
    participant Analytics
    participant UsageDashboard
    participant Database
    
    User->>ClaudeSession: Start session
    ClaudeSession->>Analytics: track("session_created")
    ClaudeSession->>Database: Store session data
    
    User->>ClaudeSession: Submit prompt
    ClaudeSession->>Analytics: track("prompt_submitted")
    
    ClaudeSession->>ClaudeSession: Process response
    ClaudeSession->>Database: Update usage_entries
    
    User->>UsageDashboard: View usage
    UsageDashboard->>Database: getUsageStats()
    Database-->>UsageDashboard: UsageStats data
    UsageDashboard-->>User: Display metrics
```

Sources: [src/lib/analytics/events.ts:216-230](), [src/components/UsageDashboard.tsx:91-166]()

### Agent Execution Monitoring

Agent executions are tracked through the analytics system with detailed metrics:

| Metric | Source | Purpose |
|--------|--------|---------|
| `agent_type` | Agent configuration | Categorize agent usage |
| `duration_ms` | Execution timer | Performance analysis |
| `success` | Execution result | Success rate tracking |
| `agent_name` | Sanitized agent name | Usage patterns |

Sources: [src/lib/analytics/events.ts:299-308](), [src/components/CCAgents.tsx:161-164]()

The usage analytics and monitoring system provides comprehensive insights into Claude API consumption while maintaining user privacy through extensive data sanitization and consent management. The Usage Dashboard serves as the primary interface for users to understand their costs and usage patterns across projects, models, and time periods.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/capabilities/default.json](src-tauri/capabilities/default.json)
- [src/assets/fonts/inter/Inter.ttf](src/assets/fonts/inter/Inter.ttf)
- [src/assets/shimmer.css](src/assets/shimmer.css)
- [src/components/CustomTitlebar.tsx](src/components/CustomTitlebar.tsx)
- [src/components/StartupIntro.tsx](src/components/StartupIntro.tsx)
- [src/components/TabManager.tsx](src/components/TabManager.tsx)
- [src/components/ui/tooltip-modern.tsx](src/components/ui/tooltip-modern.tsx)
- [src/styles.css](src/styles.css)

</details>



This document covers the user interface layer of the opcode application, including the component architecture, styling system, and interactive elements that make up the desktop GUI. This includes the React-based frontend components, theme management, and visual design patterns.

For information about the underlying application structure and navigation flow, see [Application Structure](#5.1). For details about tool widgets and message rendering systems, see [Tool Widgets and Message Rendering](#5.2). For styling implementation details, see [Styling and Theming](#5.3).

## UI Architecture Overview

The opcode application uses a Tauri-based architecture with React and TypeScript powering the frontend interface. The UI is designed as a native desktop application with custom window decorations, tab management, and a sophisticated theming system.

### UI Component Hierarchy

```mermaid
graph TD
    App["App.tsx"] --> CustomTitlebar["CustomTitlebar"]
    App --> TabManager["TabManager"] 
    App --> StartupIntro["StartupIntro"]
    
    CustomTitlebar --> TooltipProvider["TooltipProvider"]
    CustomTitlebar --> WindowControls["macOS Window Controls"]
    CustomTitlebar --> NavigationButtons["Navigation Buttons"]
    
    TabManager --> TabItem["TabItem[]"]
    TabManager --> Reorder["Reorder.Group"]
    TabManager --> ScrollButtons["Scroll Controls"]
    
    TabItem --> TabIcon["Tab Icons"]
    TabItem --> StatusIndicators["Status Indicators"] 
    TabItem --> CloseButton["Close Button"]
    
    StartupIntro --> BrandText["BrandText"]
    StartupIntro --> MotionDiv["Framer Motion"]
    
    subgraph "Theme System"
        ThemeContext["Theme Context"]
        CSSVariables["CSS Custom Properties"]
        ThemeClasses["Theme Classes"]
    end
    
    App --> ThemeContext
    ThemeContext --> CSSVariables
    CSSVariables --> ThemeClasses
```

**Sources:** [src/components/CustomTitlebar.tsx:1-251](), [src/components/TabManager.tsx:1-410](), [src/components/StartupIntro.tsx:1-105]()

### Window Management System

The application uses a custom titlebar implementation that provides native macOS-style window controls while maintaining cross-platform compatibility through Tauri.

```mermaid
graph LR
    TitlebarDiv["titlebar div.tauri-drag"] --> TrafficLights["macOS Traffic Lights"]
    TitlebarDiv --> NavigationArea["Navigation Icons"]
    TitlebarDiv --> DropdownMenu["More Options Menu"]
    
    TrafficLights --> CloseBtn["Close Button"]
    TrafficLights --> MinimizeBtn["Minimize Button"] 
    TrafficLights --> MaximizeBtn["Maximize Button"]
    
    NavigationArea --> AgentsBtn["onAgentsClick"]
    NavigationArea --> UsageBtn["onUsageClick"]
    NavigationArea --> SettingsBtn["onSettingsClick"]
    
    DropdownMenu --> ClaudeMdBtn["onClaudeClick"]
    DropdownMenu --> McpBtn["onMCPClick"]
    DropdownMenu --> InfoBtn["onInfoClick"]
    
    CloseBtn --> getCurrentWindow["getCurrentWindow().close()"]
    MinimizeBtn --> WindowMinimize["getCurrentWindow().minimize()"]
    MaximizeBtn --> WindowMaximize["getCurrentWindow().maximize()"]
```

**Sources:** [src/components/CustomTitlebar.tsx:75-250](), [src/components/CustomTitlebar.tsx:39-73]()

## Core UI Components

### Tab Management System

The `TabManager` component provides the primary navigation interface, supporting multiple tab types, drag-and-drop reordering, and horizontal scrolling for overflow management.

| Tab Type | Icon Component | Purpose |
|----------|---------------|---------|
| `chat` | `MessageSquare` | Claude Code sessions |
| `agent` / `agents` | `Bot` | Agent management and execution |
| `projects` | `Folder` | Project workspace |
| `usage` | `BarChart` | Usage analytics dashboard |
| `settings` | `Settings` | Application configuration |
| `claude-md` | `FileText` | CLAUDE.md editor |
| `mcp` | `Server` | MCP server management |

**Sources:** [src/components/TabManager.tsx:21-46]()

### Tab State Management

```mermaid
stateDiagram-v2
    [*] --> useTabState
    useTabState --> TabContext
    TabContext --> tabs["tabs[]"]
    TabContext --> activeTabId
    
    state "Tab Operations" as TabOps {
        createChatTab --> tabs
        createProjectsTab --> tabs
        closeTab --> tabs
        switchToTab --> activeTabId
        reorderTabs --> tabs
    }
    
    TabOps --> TabManager
    TabManager --> ReorderGroup["Reorder.Group"]
    ReorderGroup --> handleReorder["handleReorder()"]
    handleReorder --> trackEvent["trackEvent.featureUsed()"]
    
    tabs --> TabItem["TabItem[]"]
    TabItem --> getIcon["getIcon()"]
    TabItem --> getStatusIcon["getStatusIcon()"]
    TabItem --> CloseHandler["handleCloseTab()"]
```

**Sources:** [src/components/TabManager.tsx:132-147](), [src/components/TabManager.tsx:250-271]()

### Visual Status System

The UI provides comprehensive visual feedback through status indicators and animations:

```mermaid
graph TD
    TabStatus["tab.status"] --> StatusIcon["getStatusIcon()"]
    StatusIcon --> Running["running: Loader2.animate-spin"]
    StatusIcon --> Error["error: AlertCircle.text-red-500"]
    StatusIcon --> Default["default: null"]
    
    TabState["tab.hasUnsavedChanges"] --> UnsavedDot["1.5px bg-primary dot"]
    
    HoverState["isHovered || isActive"] --> CloseButton["Close Button opacity"]
    CloseButton --> OpacityVisible["opacity-100"]
    CloseButton --> OpacityHidden["opacity-0"]
    
    DragState["isDragging"] --> DragStyling["bg-card border-primary/50 shadow-sm z-50"]
```

**Sources:** [src/components/TabManager.tsx:48-57](), [src/components/TabManager.tsx:94-127]()

## Styling and Theme Architecture

### CSS Custom Properties System

The application uses a comprehensive CSS custom properties system for theming, defined in the main stylesheet:

```mermaid
graph TD
    ThemeRoot["@theme root"] --> ColorSystem["Color Variables"]
    ThemeRoot --> Typography["Typography System"]
    ThemeRoot --> BorderRadius["Border Radius"]
    ThemeRoot --> Transitions["Transition Presets"]
    
    ColorSystem --> Background["--color-background"]
    ColorSystem --> Foreground["--color-foreground"] 
    ColorSystem --> Primary["--color-primary"]
    ColorSystem --> Secondary["--color-secondary"]
    ColorSystem --> Destructive["--color-destructive"]
    
    Typography --> FontSans["--font-sans: Inter"]
    Typography --> FontMono["--font-mono"]
    Typography --> FontWeights["--font-weight-*"]
    Typography --> FontSizes["--text-*"]
    
    ThemeVariants["Theme Classes"] --> ThemeLight[".theme-light"]
    ThemeVariants --> ThemeGray[".theme-gray"]
    ThemeVariants --> ThemeWhite[".theme-white"]
    ThemeVariants --> ThemeCustom[".theme-custom"]
```

**Sources:** [src/styles.css:89-167](), [src/styles.css:172-256]()

### Typography Utility Classes

The design system includes a complete typography scale with semantic utility classes:

| Class Name | Font Size | Font Weight | Use Case |
|------------|-----------|-------------|----------|
| `.text-display-1` | `--text-5xl` | `--font-weight-bold` | Large headings |
| `.text-heading-1` | `--text-3xl` | `--font-weight-semibold` | Section headers |
| `.text-body` | `--text-base` | `--font-weight-normal` | Body text |
| `.text-caption` | `--text-xs` | `--font-weight-normal` | Small text |
| `.text-button` | `--text-sm` | `--font-weight-medium` | Interactive elements |

**Sources:** [src/styles.css:348-433]()

## Animation and Effects System

### Shimmer Effects

The application includes sophisticated shimmer and animation effects for enhanced user experience:

```mermaid
graph LR
    ShimmerCSS["shimmer.css"] --> ShimmerOnce[".shimmer-once"]
    ShimmerCSS --> ShimmerHover[".shimmer-hover"]
    ShimmerCSS --> BrandText[".brand-text-shimmer"]
    ShimmerCSS --> RotatingSymbol[".rotating-symbol"]
    
    ShimmerOnce --> ShimmerText["@keyframes shimmer-text"]
    ShimmerHover --> ShimmerKeyframes["@keyframes shimmer"]
    BrandText --> ShimmerOverlay["@keyframes shimmer-overlay"]
    RotatingSymbol --> SymbolRotate["@keyframes symbol-rotate"]
    
    StartupIntro["StartupIntro"] --> BrandText
    CustomElements --> ShimmerHover
```

**Sources:** [src/assets/shimmer.css:1-206](), [src/components/StartupIntro.tsx:97-104]()

### Framer Motion Integration

The UI leverages Framer Motion for smooth animations and transitions:

```mermaid
graph TD
    FramerMotion["framer-motion"] --> MotionButton["motion.button"]
    FramerMotion --> MotionDiv["motion.div"]
    FramerMotion --> AnimatePresence["AnimatePresence"]
    FramerMotion --> ReorderGroup["Reorder.Group"]
    
    MotionButton --> WhileTap["whileTap: scale(0.97)"]
    MotionDiv --> InitialOpacity["initial: opacity: 0"]
    MotionDiv --> AnimateOpacity["animate: opacity: 1"]
    AnimatePresence --> ExitTransition["exit: opacity: 0"]
    ReorderGroup --> HandleReorder["onReorder: handleReorder"]
    
    TitlebarButtons --> MotionButton
    StartupElements --> MotionDiv
    ScrollButtons --> AnimatePresence
    TabReordering --> ReorderGroup
```

**Sources:** [src/components/CustomTitlebar.tsx:144-152](), [src/components/StartupIntro.tsx:46-88](), [src/components/TabManager.tsx:339-357]()

## Scrollbar and Interaction Design

### Custom Scrollbar Implementation

The application features elegant, minimal scrollbars that adapt to the theme:

```mermaid
graph TD
    ScrollbarSystem["Scrollbar System"] --> Firefox["Firefox: scrollbar-width: thin"]
    ScrollbarSystem --> Webkit["Webkit: ::-webkit-scrollbar"]
    
    Webkit --> GlobalScrollbar["Global: 3px width"]
    Webkit --> CodeScrollbar["Code blocks: 8px width"] 
    
    GlobalScrollbar --> ThumbColor["rgba(156, 163, 175, 0.5)"]
    GlobalScrollbar --> HoverColor["rgba(156, 163, 175, 0.6)"]
    
    CodeScrollbar --> CodeThumb["rgba(156, 163, 175, 0.4)"]
    CodeScrollbar --> CodeHover["rgba(156, 163, 175, 0.6)"]
    
    TabManager --> ScrollbarHide[".scrollbar-hide"]
    TextAreas --> ScrollbarThin[".scrollbar-thin"]
```

**Sources:** [src/styles.css:882-933](), [src/styles.css:54-86]()

### Tooltip System

Modern tooltips provide contextual information throughout the interface:

```mermaid
graph LR
    TooltipProvider["TooltipProvider"] --> TooltipSimple["TooltipSimple"]
    TooltipSimple --> TooltipTrigger["TooltipTrigger"]
    TooltipSimple --> TooltipContent["TooltipContent"]
    
    TooltipContent --> SideOffset["sideOffset: 6"]
    TooltipContent --> Animation["animate-in fade-in-0 zoom-in-95"]
    TooltipContent --> Portal["TooltipPrimitive.Portal"]
    
    CustomTitlebar --> TooltipSimple
    TabManager --> TooltipSimple
    NavigationButtons --> TooltipContent
```

**Sources:** [src/components/ui/tooltip-modern.tsx:1-70](), [src/components/CustomTitlebar.tsx:142-153]()

---

# Page: Application Structure

# Application Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/App.tsx](src/App.tsx)
- [src/components/AgentExecution.tsx](src/components/AgentExecution.tsx)
- [src/components/Agents.tsx](src/components/Agents.tsx)
- [src/components/CustomTitlebar.tsx](src/components/CustomTitlebar.tsx)
- [src/components/TabContent.tsx](src/components/TabContent.tsx)
- [src/components/TabManager.tsx](src/components/TabManager.tsx)
- [src/components/ui/tooltip-modern.tsx](src/components/ui/tooltip-modern.tsx)
- [src/contexts/TabContext.tsx](src/contexts/TabContext.tsx)

</details>



This document covers the user interface architecture and navigation system of the opcode application, focusing on the tab management system, application layout, and component organization. For information about styling and theme implementation, see [Styling and Theming](#5.3). For details about tool widgets and message rendering, see [Tool Widgets and Message Rendering](#5.2).

## Overall Application Architecture

The opcode application uses a React-based frontend architecture with a tab-centric interface design. The main application structure revolves around a central `App` component that manages high-level view routing, while a sophisticated tab system handles content organization and multi-session management.

### Application Component Hierarchy

```mermaid
graph TD
    App["App"]
    AppContent["AppContent"]
    ThemeProvider["ThemeProvider"]
    OutputCacheProvider["OutputCacheProvider"] 
    TabProvider["TabProvider"]
    CustomTitlebar["CustomTitlebar"]
    TabManager["TabManager"]
    TabContent["TabContent"]
    
    App --> ThemeProvider
    ThemeProvider --> OutputCacheProvider
    OutputCacheProvider --> TabProvider
    TabProvider --> AppContent
    AppContent --> CustomTitlebar
    AppContent --> TabManager
    AppContent --> TabContent
    
    TabContent --> ProjectList["ProjectList"]
    TabContent --> SessionList["SessionList"]
    TabContent --> ClaudeCodeSession["ClaudeCodeSession"]
    TabContent --> AgentExecution["AgentExecution"]
    TabContent --> Agents["Agents"]
    TabContent --> Settings["Settings"]
    TabContent --> UsageDashboard["UsageDashboard"]
    TabContent --> MCPManager["MCPManager"]
    TabContent --> MarkdownEditor["MarkdownEditor"]
```

Sources: [src/App.tsx:487-535](), [src/components/TabContent.tsx:400-533](), [src/contexts/TabContext.tsx:42-249]()

### View Management System

The application operates with two primary navigation modes: a legacy view-based system and a modern tab-based system. The view system manages high-level application states, while the tab system handles content within those states.

```mermaid
graph LR
    subgraph "View States"
        welcome["welcome"]
        projects["projects"] 
        ccagents["cc-agents"]
        settings["settings"]
        tabs["tabs"]
        editor["editor"]
        usagedash["usage-dashboard"]
        mcp["mcp"]
    end
    
    subgraph "Tab Types"
        chatTab["chat"]
        projectsTab["projects"]
        agentTab["agent"]
        agentsTab["agents"]
        usageTab["usage"]
        mcpTab["mcp"]
        settingsTab["settings"]
        claudemdTab["claude-md"]
    end
    
    tabs --> chatTab
    tabs --> projectsTab
    tabs --> agentTab
    tabs --> agentsTab
    tabs --> usageTab
    tabs --> mcpTab
    tabs --> settingsTab
    tabs --> claudemdTab
```

Sources: [src/App.tsx:29-43](), [src/contexts/TabContext.tsx:5-22]()

## Tab Management System

The tab system is the core organizational structure of the opcode interface, implemented through the `TabProvider` context and supporting components.

### Tab Context Architecture

```mermaid
graph TD
    TabProvider["TabProvider"]
    TabContext["TabContext"]
    TabPersistenceService["TabPersistenceService"]
    SessionPersistenceService["SessionPersistenceService"]
    useTabState["useTabState"]
    
    TabProvider --> TabContext
    TabProvider --> TabPersistenceService
    TabProvider --> SessionPersistenceService
    TabContext --> useTabState
    
    subgraph "Tab Operations"
        addTab["addTab()"]
        removeTab["removeTab()"]
        updateTab["updateTab()"]
        setActiveTab["setActiveTab()"]
        reorderTabs["reorderTabs()"]
    end
    
    useTabState --> addTab
    useTabState --> removeTab
    useTabState --> updateTab
    useTabState --> setActiveTab
    useTabState --> reorderTabs
```

Sources: [src/contexts/TabContext.tsx:24-35](), [src/contexts/TabContext.tsx:146-229]()

### Tab Data Structure

Each tab in the system follows a standardized interface that supports various content types and states:

| Property | Type | Purpose |
|----------|------|---------|
| `id` | `string` | Unique identifier for the tab |
| `type` | Tab type union | Determines content renderer and behavior |
| `title` | `string` | Display name in tab bar |
| `sessionId` | `string?` | Links to chat session data |
| `agentRunId` | `string?` | Links to agent execution data |
| `status` | Status enum | Visual state indicator |
| `hasUnsavedChanges` | `boolean` | Unsaved content indicator |
| `order` | `number` | Position in tab sequence |

Sources: [src/contexts/TabContext.tsx:5-22]()

### Tab Content Rendering

The `TabContent` component uses a centralized rendering system that maps tab types to their corresponding React components:

```mermaid
graph TD
    TabContent["TabContent"]
    TabPanel["TabPanel"]
    
    subgraph "Content Components"
        ProjectList["ProjectList"]
        SessionList["SessionList"] 
        ClaudeCodeSession["ClaudeCodeSession"]
        AgentExecution["AgentExecution"]
        AgentRunOutputViewer["AgentRunOutputViewer"]
        Agents["Agents"]
        UsageDashboard["UsageDashboard"]
        MCPManager["MCPManager"]
        Settings["Settings"]
        MarkdownEditor["MarkdownEditor"]
    end
    
    TabContent --> TabPanel
    TabPanel --> ProjectList
    TabPanel --> SessionList
    TabPanel --> ClaudeCodeSession
    TabPanel --> AgentExecution
    TabPanel --> AgentRunOutputViewer
    TabPanel --> Agents
    TabPanel --> UsageDashboard
    TabPanel --> MCPManager
    TabPanel --> Settings
    TabPanel --> MarkdownEditor
```

Sources: [src/components/TabContent.tsx:135-374]()

## Navigation and Window Controls

### Custom Titlebar System

The application implements a custom titlebar that provides both window management controls and application navigation:

```mermaid
graph LR
    CustomTitlebar["CustomTitlebar"]
    
    subgraph "Window Controls"
        closeBtn["Close Button"]
        minimizeBtn["Minimize Button"]
        maximizeBtn["Maximize Button"]
    end
    
    subgraph "Navigation Actions"
        agentsBtn["Agents Button"]
        usageBtn["Usage Button"]  
        settingsBtn["Settings Button"]
        dropdownMenu["Dropdown Menu"]
    end
    
    subgraph "Dropdown Items"
        claudeBtn["CLAUDE.md"]
        mcpBtn["MCP Servers"]
        infoBtn["About"]
    end
    
    CustomTitlebar --> closeBtn
    CustomTitlebar --> minimizeBtn
    CustomTitlebar --> maximizeBtn
    CustomTitlebar --> agentsBtn
    CustomTitlebar --> usageBtn
    CustomTitlebar --> settingsBtn
    CustomTitlebar --> dropdownMenu
    dropdownMenu --> claudeBtn
    dropdownMenu --> mcpBtn
    dropdownMenu --> infoBtn
```

Sources: [src/components/CustomTitlebar.tsx:75-250]()

### Tab Bar Management

The `TabManager` component implements a horizontal tab bar with drag-and-drop reordering, keyboard shortcuts, and visual state indicators:

```mermaid
graph TD
    TabManager["TabManager"]
    ReorderGroup["Reorder.Group"]
    TabItem["TabItem"]
    
    subgraph "Tab Features"
        dragDrop["Drag & Drop Reordering"]
        keyboardShortcuts["Keyboard Shortcuts"]
        statusIcons["Status Icons"]
        closeButtons["Close Buttons"]
        scrollButtons["Scroll Buttons"]
    end
    
    subgraph "Tab States"
        idle["idle"]
        running["running"] 
        complete["complete"]
        error["error"]
    end
    
    TabManager --> ReorderGroup
    ReorderGroup --> TabItem
    TabItem --> statusIcons
    statusIcons --> idle
    statusIcons --> running
    statusIcons --> complete
    statusIcons --> error
```

Sources: [src/components/TabManager.tsx:136-408](), [src/components/TabManager.tsx:18-130]()

## State Management and Event System

### Event-Driven Communication

The application uses a global event system for communication between components, particularly for tab operations and content transitions:

| Event Name | Purpose | Data |
|------------|---------|------|
| `create-chat-tab` | Create new chat session | None |
| `close-current-tab` | Close active tab | None |
| `switch-to-tab` | Activate specific tab | `{ tabId }` |
| `open-session-in-tab` | Open session in tab | `{ session }` |
| `open-agent-execution` | Start agent execution | `{ agent, tabId, projectPath }` |
| `claude-session-selected` | Select chat session | `{ session }` |

Sources: [src/components/TabManager.tsx:172-223](), [src/components/TabContent.tsx:404-502]()

### Context Providers

The application uses a layered context provider structure for global state management:

```mermaid
graph TD
    App["App"]
    ThemeProvider["ThemeProvider"]
    OutputCacheProvider["OutputCacheProvider"]
    TabProvider["TabProvider"]
    AppContent["AppContent"]
    
    App --> ThemeProvider
    ThemeProvider --> OutputCacheProvider
    OutputCacheProvider --> TabProvider
    TabProvider --> AppContent
    
    subgraph "Context APIs"
        useTheme["useTheme()"]
        useOutputCache["useOutputCache()"]
        useTabContext["useTabContext()"]
        useTabState["useTabState()"]
    end
    
    ThemeProvider -.-> useTheme
    OutputCacheProvider -.-> useOutputCache
    TabProvider -.-> useTabContext
    TabProvider -.-> useTabState
```

Sources: [src/App.tsx:523-532](), [src/contexts/TabContext.tsx:251-257]()

## Keyboard Shortcuts and Accessibility

The application implements comprehensive keyboard navigation support through the tab system:

| Shortcut | Action | Implementation |
|----------|--------|----------------|
| `Ctrl/Cmd + T` | New project tab | Global event listener |
| `Ctrl/Cmd + W` | Close current tab | Global event listener |
| `Ctrl/Cmd + Tab` | Next tab | Tab switching logic |
| `Ctrl/Cmd + Shift + Tab` | Previous tab | Tab switching logic |
| `Ctrl/Cmd + 1-9` | Jump to tab by index | Direct tab activation |

Sources: [src/App.tsx:95-135](), [src/components/TabManager.tsx:172-224]()

---

# Page: Tool Widgets and Message Rendering

# Tool Widgets and Message Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/ClaudeCodeSession.tsx](src/components/ClaudeCodeSession.tsx)
- [src/components/FloatingPromptInput.tsx](src/components/FloatingPromptInput.tsx)
- [src/components/GitHubAgentBrowser.tsx](src/components/GitHubAgentBrowser.tsx)
- [src/components/SessionOutputViewer.tsx](src/components/SessionOutputViewer.tsx)
- [src/components/StreamMessage.tsx](src/components/StreamMessage.tsx)
- [src/components/ToolWidgets.tsx](src/components/ToolWidgets.tsx)

</details>



This document covers the tool widget system and message rendering architecture that displays Claude Code session outputs in the user interface. It explains how different message types are processed and how specialized widgets render tool invocations and their results.

For general UI structure and navigation, see [Application Structure](#5.1). For styling and theming of these widgets, see [Styling and Theming](#5.3).

## Message Rendering Architecture

The message rendering system processes Claude Code session streams and routes different message types to appropriate display components. The main entry point is the `StreamMessage` component, which acts as a dispatcher for all message types.

```mermaid
graph TD
    ClaudeCodeSession["ClaudeCodeSession"] --> StreamMessage["StreamMessage"]
    StreamMessage --> AssistantMessage["Assistant Messages"]
    StreamMessage --> UserMessage["User Messages"] 
    StreamMessage --> SystemMessage["System Messages"]
    StreamMessage --> ResultMessage["Result Messages"]
    
    AssistantMessage --> TextContent["Text Content (Markdown)"]
    AssistantMessage --> ToolUse["Tool Use"]
    AssistantMessage --> ThinkingContent["Thinking Content"]
    
    UserMessage --> ToolResult["Tool Results"]
    UserMessage --> UserText["User Text"]
    
    ToolUse --> WidgetDispatcher["Widget Dispatcher"]
    ToolResult --> ResultMatcher["Result Matcher"]
    
    WidgetDispatcher --> ToolWidgets["Tool Widgets"]
    ResultMatcher --> ToolWidgets
```

Sources: [src/components/StreamMessage.tsx:54-740](), [src/components/ClaudeCodeSession.tsx:71-270]()

## Tool Widget System

Tool widgets are specialized React components that provide rich, interactive displays for different types of tools used by Claude. Each widget is designed to show both the tool invocation parameters and the resulting output in a user-friendly format.

### Widget Architecture

```mermaid
graph TB
    subgraph "Widget Categories"
        FileOps["File Operations"]
        Terminal["Terminal Operations"] 
        Search["Search Operations"]
        Task["Task Management"]
        System["System Operations"]
        Web["Web Operations"]
    end
    
    subgraph "File Operations Widgets"
        ReadWidget["ReadWidget"]
        WriteWidget["WriteWidget"] 
        EditWidget["EditWidget"]
        MultiEditWidget["MultiEditWidget"]
        LSWidget["LSWidget"]
    end
    
    subgraph "Terminal Operations Widgets"
        BashWidget["BashWidget"]
        GrepWidget["GrepWidget"]
        GlobWidget["GlobWidget"]
    end
    
    subgraph "Task Management Widgets"
        TodoWidget["TodoWidget"]
        TaskWidget["TaskWidget"]
    end
    
    subgraph "System Operations Widgets"
        SystemInitializedWidget["SystemInitializedWidget"]
        SystemReminderWidget["SystemReminderWidget"]
        ThinkingWidget["ThinkingWidget"]
    end
    
    subgraph "Web Operations Widgets"
        WebSearchWidget["WebSearchWidget"]
        WebFetchWidget["WebFetchWidget"]
    end
    
    subgraph "External Widgets"
        MCPWidget["MCPWidget"]
    end
    
    FileOps --> FileOpsWidgets["File Operations Widgets"]
    Terminal --> TerminalWidgets["Terminal Operations Widgets"]
    Task --> TaskWidgets["Task Management Widgets"]
    System --> SystemWidgets["System Operations Widgets"]
    Web --> WebWidgets["Web Operations Widgets"]
```

Sources: [src/components/ToolWidgets.tsx:1-50](), [src/components/StreamMessage.tsx:17-42]()

## Widget Types and Components

### File Operation Widgets

| Widget | Purpose | Tool Name | Key Props |
|--------|---------|-----------|-----------|
| `ReadWidget` | Display file reading operations | `read` | `filePath`, `result` |
| `ReadResultWidget` | Render file content with syntax highlighting | - | `content`, `filePath` |
| `WriteWidget` | Show file writing operations | `write` | `filePath`, `content`, `result` |
| `EditWidget` | Display file editing operations | `edit` | File editing parameters |
| `MultiEditWidget` | Show multiple file edits | `multiedit` | `file_path`, `edits` |
| `LSWidget` | Directory listing operations | `ls` | `path`, `result` |
| `LSResultWidget` | Interactive directory tree display | - | `content` |

Sources: [src/components/ToolWidgets.tsx:125-569](), [src/components/StreamMessage.tsx:190-230]()

### Terminal Operation Widgets

| Widget | Purpose | Tool Name | Key Props |
|--------|---------|-----------|-----------|
| `BashWidget` | Terminal command execution | `bash` | `command`, `description`, `result` |
| `GrepWidget` | Search results with file/line highlighting | `grep` | `pattern`, `include`, `path`, `exclude` |
| `GlobWidget` | File pattern matching results | `glob` | `pattern`, `result` |

Sources: [src/components/ToolWidgets.tsx:627-1120](), [src/components/StreamMessage.tsx:240-254]()

### Task and Content Widgets

| Widget | Purpose | Tool Name | Key Props |
|--------|---------|-----------|-----------|
| `TodoWidget` | Interactive TODO list display | `todowrite` | `todos`, `result` |
| `TaskWidget` | Sub-agent task execution | `task` | `description`, `prompt`, `result` |
| `ThinkingWidget` | Claude's reasoning process | - | `thinking`, `signature` |

Sources: [src/components/ToolWidgets.tsx:69-122](), [src/components/StreamMessage.tsx:185-188](), [src/components/StreamMessage.tsx:160-171]()

## Message Flow and Widget Selection

The `StreamMessage` component processes different message types and determines which widgets to render based on tool names and message content.

### Tool Widget Selection Logic

```mermaid
flowchart TD
    ToolUse["Tool Use Message"] --> ExtractToolName["Extract tool.name"]
    ExtractToolName --> CheckToolName{"Check Tool Name"}
    
    CheckToolName -->|"task"| TaskWidget["TaskWidget"]
    CheckToolName -->|"edit"| EditWidget["EditWidget"] 
    CheckToolName -->|"multiedit"| MultiEditWidget["MultiEditWidget"]
    CheckToolName -->|"mcp__*"| MCPWidget["MCPWidget"]
    CheckToolName -->|"todowrite"| TodoWidget["TodoWidget"]
    CheckToolName -->|"ls"| LSWidget["LSWidget"]
    CheckToolName -->|"read"| ReadWidget["ReadWidget"]
    CheckToolName -->|"glob"| GlobWidget["GlobWidget"]
    CheckToolName -->|"bash"| BashWidget["BashWidget"]
    CheckToolName -->|"write"| WriteWidget["WriteWidget"]
    CheckToolName -->|"grep"| GrepWidget["GrepWidget"]
    CheckToolName -->|"websearch"| WebSearchWidget["WebSearchWidget"]
    CheckToolName -->|"webfetch"| WebFetchWidget["WebFetchWidget"]
    CheckToolName -->|"default"| GenericTool["Generic Tool Display"]
```

Sources: [src/components/StreamMessage.tsx:173-278]()

### Tool Result Matching System

Tool results are matched to their corresponding tool invocations using `tool_use_id` references. The system maintains a map of tool results and provides them to widgets when available.

```mermaid
sequenceDiagram
    participant SM as "StreamMessage"
    participant TRM as "Tool Result Map"
    participant Widget as "Tool Widget"
    
    SM->>TRM: Extract tool_results from messages
    SM->>TRM: Map by tool_use_id
    SM->>Widget: Render tool_use with getToolResult(id)
    Widget->>TRM: Request result for tool_use_id
    TRM-->>Widget: Return tool result or null
    Widget->>Widget: Render with/without result
```

Sources: [src/components/StreamMessage.tsx:62-84]()

## Widget Result Processing

Many widgets handle both the initial tool invocation and the subsequent result. The system provides several patterns for this:

### Integrated Widgets
Some widgets handle both invocation and results in a single component:
- `BashWidget` - Shows command and execution output
- `WriteWidget` - Shows file path and content preview
- `GrepWidget` - Shows search parameters and results

### Separate Result Widgets  
Other tools use dedicated result rendering components:
- `ReadWidget` + `ReadResultWidget` - Tool invocation + syntax-highlighted content
- `LSWidget` + `LSResultWidget` - Directory listing + interactive tree
- `EditWidget` + `EditResultWidget` - Edit operation + diff display

Sources: [src/components/ToolWidgets.tsx:350-569](), [src/components/StreamMessage.tsx:454-574]()

## Special Message Handling

### System Messages
System messages receive special treatment for initialization and reminders:

```mermaid
graph LR
    SystemMsg["System Message"] --> CheckSubtype{"Check Subtype"}
    CheckSubtype -->|"init"| SystemInitWidget["SystemInitializedWidget"]
    CheckSubtype -->|"reminder"| SystemReminderWidget["SystemReminderWidget"]
    CheckSubtype -->|"error"| ErrorDisplay["Error Display"]
```

### User Message Processing
User messages are filtered to avoid duplicate display of tool results that already have dedicated widgets:

```mermaid
flowchart TD
    UserMsg["User Message"] --> CheckMeta{"Is Meta Message?"}
    CheckMeta -->|"Yes"| Skip["Skip Rendering"]
    CheckMeta -->|"No"| CheckContent{"Check Content Type"}
    CheckContent -->|"tool_result"| CheckWidget{"Has Dedicated Widget?"}
    CheckContent -->|"text"| RenderText["Render Text Content"]
    CheckWidget -->|"Yes"| Skip
    CheckWidget -->|"No"| RenderResult["Render Tool Result"]
```

Sources: [src/components/StreamMessage.tsx:318-636](), [src/components/ClaudeCodeSession.tsx:168-229]()

## Widget Styling and Interaction

Widgets use consistent styling patterns with the application's design system:

- **Status Indicators**: Loading states, success/error badges
- **Syntax Highlighting**: Code content with `Prism` integration  
- **Interactive Elements**: Collapsible sections, copy buttons, fullscreen modes
- **File Operations**: Path displays, line numbers, diff highlighting

Key styling components used across widgets:
- `Card` and `CardContent` for container structure
- `Badge` for status and metadata display
- `SyntaxHighlighter` for code content
- `Button` for interactive actions
- Custom loading animations and state indicators

Sources: [src/components/ToolWidgets.tsx:51-66](), [src/components/ToolWidgets.tsx:402-569]()

---

# Page: Styling and Theming

# Styling and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/capabilities/default.json](src-tauri/capabilities/default.json)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/assets/fonts/inter/Inter.ttf](src/assets/fonts/inter/Inter.ttf)
- [src/assets/shimmer.css](src/assets/shimmer.css)
- [src/components/StartupIntro.tsx](src/components/StartupIntro.tsx)
- [src/contexts/ThemeContext.tsx](src/contexts/ThemeContext.tsx)
- [src/styles.css](src/styles.css)

</details>



This document covers the comprehensive styling and theming system used throughout the opcode application. The system provides multiple built-in themes, custom theme support, and a robust design token system built on CSS custom properties. It includes specialized features for the Tauri desktop environment, including window transparency, custom decorations, and platform-specific styling.

For information about UI component structure and layout, see [Application Structure](#5.1). For details about message and tool widget styling, see [Tool Widgets and Message Rendering](#5.2).

## Architecture Overview

The styling system is built on a foundation of CSS custom properties (variables) with React-based theme management. The system supports multiple theme variants and enables dynamic theme switching with persistence.

```mermaid
graph TB
    subgraph "Theme Management Layer"
        ThemeContext["ThemeContext"]
        ThemeProvider["ThemeProvider"]
        useThemeContext["useThemeContext"]
    end
    
    subgraph "CSS Foundation"
        styles_css["styles.css"]
        shimmer_css["shimmer.css"]
        css_variables["CSS Custom Properties"]
    end
    
    subgraph "Theme Variants"
        theme_dark["theme-dark"]
        theme_gray["theme-gray"] 
        theme_light["theme-light"]
        theme_white["theme-white"]
        theme_custom["theme-custom"]
    end
    
    subgraph "Storage Layer"
        api_getSetting["api.getSetting"]
        api_saveSetting["api.saveSetting"]
        THEME_STORAGE_KEY["'theme_preference'"]
        CUSTOM_COLORS_STORAGE_KEY["'theme_custom_colors'"]
    end
    
    subgraph "Platform Integration"
        tauri_conf["tauri.conf.json"]
        window_transparency["Window Transparency"]
        custom_decorations["Custom Decorations"]
    end
    
    ThemeProvider --> ThemeContext
    useThemeContext --> ThemeContext
    ThemeContext --> css_variables
    css_variables --> styles_css
    css_variables --> shimmer_css
    
    ThemeContext --> theme_dark
    ThemeContext --> theme_gray
    ThemeContext --> theme_light
    ThemeContext --> theme_white
    ThemeContext --> theme_custom
    
    ThemeContext --> api_getSetting
    ThemeContext --> api_saveSetting
    api_getSetting --> THEME_STORAGE_KEY
    api_getSetting --> CUSTOM_COLORS_STORAGE_KEY
    api_saveSetting --> THEME_STORAGE_KEY
    api_saveSetting --> CUSTOM_COLORS_STORAGE_KEY
    
    styles_css --> window_transparency
    tauri_conf --> custom_decorations
```

Sources: [src/styles.css:1-985](), [src/contexts/ThemeContext.tsx:1-189](), [src/assets/shimmer.css:1-206](), [src-tauri/tauri.conf.json:14-26]()

## CSS Variables and Design Tokens

The theming system is built on a comprehensive set of CSS custom properties organized into logical categories. All design tokens are defined in the `@theme` block and can be overridden by theme variant classes.

```mermaid
graph TD
    subgraph "Design Token Categories"
        colors["Color System"]
        typography["Typography System"]
        spacing["Spacing & Radius"]
        transitions["Transitions & Effects"]
    end
    
    subgraph "Color Variables"
        color_bg["--color-background"]
        color_fg["--color-foreground"]
        color_card["--color-card"]
        color_primary["--color-primary"]
        color_border["--color-border"]
        color_muted["--color-muted"]
    end
    
    subgraph "Typography Variables"
        font_sans["--font-sans"]
        font_mono["--font-mono"]
        text_sizes["--text-xs to --text-5xl"]
        font_weights["--font-weight-thin to --font-weight-black"]
        line_heights["--leading-none to --leading-loose"]
    end
    
    subgraph "Spacing Variables"
        radius_sm["--radius-sm"]
        radius_base["--radius-base"]
        radius_lg["--radius-lg"]
        radius_xl["--radius-xl"]
    end
    
    colors --> color_bg
    colors --> color_fg
    colors --> color_card
    colors --> color_primary
    colors --> color_border
    colors --> color_muted
    
    typography --> font_sans
    typography --> font_mono
    typography --> text_sizes
    typography --> font_weights
    typography --> line_heights
    
    spacing --> radius_sm
    spacing --> radius_base
    spacing --> radius_lg
    spacing --> radius_xl
```

The color system uses OKLCH color space for better perceptual uniformity. For example, the dark theme background is defined as `oklch(0.10 0.01 240)`, providing consistent lightness across theme variants.

Sources: [src/styles.css:89-167]()

## Theme Management System

The `ThemeContext` provides centralized theme state management with persistence and dynamic application of theme changes.

```mermaid
stateDiagram-v2
    [*] --> Loading
    Loading --> LoadThemeFromStorage: "useEffect"
    LoadThemeFromStorage --> ApplyDefaultTheme: "No saved theme"
    LoadThemeFromStorage --> ApplyStoredTheme: "Saved theme found"
    ApplyDefaultTheme --> Ready
    ApplyStoredTheme --> Ready
    
    Ready --> ChangingTheme: "setTheme called"
    ChangingTheme --> ApplyThemeToDOM: "Update CSS classes"
    ApplyThemeToDOM --> SaveToStorage: "api.saveSetting"
    SaveToStorage --> Ready
    
    Ready --> UpdatingCustomColors: "setCustomColors called"
    UpdatingCustomColors --> ApplyCustomVariables: "Update CSS variables"
    ApplyCustomVariables --> SaveCustomColors: "api.saveSetting"
    SaveCustomColors --> Ready
```

The theme context manages several key pieces of state:

| State | Type | Purpose |
|-------|------|---------|
| `theme` | `ThemeMode` | Current active theme ('dark', 'gray', 'light', 'white', 'custom') |
| `customColors` | `CustomThemeColors` | Color values for custom theme |
| `isLoading` | `boolean` | Loading state during theme operations |

Sources: [src/contexts/ThemeContext.tsx:26-32](), [src/contexts/ThemeContext.tsx:60-100]()

## Built-in Theme Variants

The application includes five built-in theme variants, each implemented as CSS classes that override the base theme variables.

| Theme Class | Description | Background | Use Case |
|-------------|-------------|------------|----------|
| `.theme-dark` | Default dark theme | `oklch(0.10 0.01 240)` | Primary dark interface |
| `.theme-gray` | Medium gray theme | `oklch(0.18 0.01 240)` | Alternative dark option |
| `.theme-light` | Standard light theme | `oklch(0.98 0.01 240)` | Light mode interface |
| `.theme-white` | High contrast light | `oklch(0.99 0 240)` | Maximum contrast |
| `.theme-custom` | User-defined colors | Dynamic | User customization |

Each theme variant overrides the core color variables while maintaining consistent typography and spacing tokens. The theme application follows this pattern:

```mermaid
graph LR
    applyTheme["applyTheme(themeMode, colors)"] --> removeClasses["Remove existing theme classes"]
    removeClasses --> addClass["Add new theme class"]
    addClass --> checkCustom{"themeMode === 'custom'?"}
    checkCustom -->|Yes| applyCSSVars["Apply custom CSS variables"]
    checkCustom -->|No| clearCSSVars["Clear custom CSS variables"]
    applyCSSVars --> complete["Theme applied"]
    clearCSSVars --> complete
```

Sources: [src/styles.css:169-256](), [src/contexts/ThemeContext.tsx:103-127]()

## Custom Theme System

The custom theme system allows users to define their own color palette through the `CustomThemeColors` interface. When the custom theme is active, color values are applied as CSS custom properties directly to the document root.

```mermaid
graph TB
    subgraph "Custom Theme Interface"
        CustomThemeColors["CustomThemeColors"]
        background["background: string"]
        foreground["foreground: string"]
        card["card: string"]
        primary["primary: string"]
        border["border: string"]
        destructive["destructive: string"]
    end
    
    subgraph "CSS Variable Mapping"
        css_bg["--color-background"]
        css_fg["--color-foreground"]
        css_card["--color-card"]
        css_primary["--color-primary"]
        css_border["--color-border"]
        css_destructive["--color-destructive"]
    end
    
    background --> css_bg
    foreground --> css_fg
    card --> css_card
    primary --> css_primary
    border --> css_border
    destructive --> css_destructive
    
    CustomThemeColors --> setCustomColors["setCustomColors()"]
    setCustomColors --> Storage["Save to storage"]
    setCustomColors --> ApplyToDom["Apply to DOM"]
```

The custom colors are persisted using the `CUSTOM_COLORS_STORAGE_KEY` and applied dynamically when the custom theme is active.

Sources: [src/contexts/ThemeContext.tsx:6-24](), [src/contexts/ThemeContext.tsx:146-165](), [src/contexts/ThemeContext.tsx:39-58]()

## Typography System

The typography system provides a comprehensive set of utility classes built on the CSS custom properties foundation.

```mermaid
graph TD
    subgraph "Typography Hierarchy"
        display["Display Styles"]
        headings["Heading Styles"]
        body["Body Styles"]
        ui["UI Styles"]
    end
    
    subgraph "Display Classes"
        text_display_1["text-display-1"]
        text_display_2["text-display-2"]
    end
    
    subgraph "Heading Classes"
        text_heading_1["text-heading-1"]
        text_heading_2["text-heading-2"]
        text_heading_3["text-heading-3"]
        text_heading_4["text-heading-4"]
    end
    
    subgraph "Body Classes"
        text_body_large["text-body-large"]
        text_body["text-body"]
        text_body_small["text-body-small"]
        text_caption["text-caption"]
    end
    
    subgraph "UI Classes"
        text_label["text-label"]
        text_button["text-button"]
        text_overline["text-overline"]
    end
    
    display --> text_display_1
    display --> text_display_2
    headings --> text_heading_1
    headings --> text_heading_2
    headings --> text_heading_3
    headings --> text_heading_4
    body --> text_body_large
    body --> text_body
    body --> text_body_small
    body --> text_caption
    ui --> text_label
    ui --> text_button
    ui --> text_overline
```

Each typography class combines font size, weight, line height, and letter spacing for consistent text rendering across the application.

Sources: [src/styles.css:348-433]()

## Special Effects and Animations

The styling system includes specialized effects for enhanced user experience, primarily defined in the shimmer.css file.

### Shimmer Effects

The shimmer system provides multiple animation variants:

| Class | Purpose | Animation |
|-------|---------|-----------|
| `.shimmer-once` | Single shimmer pass | Text gradient animation |
| `.shimmer-hover` | Hover-triggered shimmer | Diagonal sweep effect |
| `.brand-text-shimmer` | Overlay shimmer for branding | Subtle gradient overlay |

### Rotating Symbol Animation

The `.rotating-symbol` class creates animated loading indicators using Unicode symbols:

```mermaid
graph LR
    symbol_0["◐"] --> symbol_25["◓"]
    symbol_25 --> symbol_50["◑"]
    symbol_50 --> symbol_75["◒"]
    symbol_75 --> symbol_0
```

### Custom Animations

Additional specialized animations include:

- **Scanlines**: `@keyframes scanlines` for retro terminal effects
- **Shutter Flash**: `@keyframes shutterFlash` for screenshot feedback
- **Trailing Border**: Animated conic gradient borders with CSS `@property`

Sources: [src/assets/shimmer.css:6-53](), [src/assets/shimmer.css:67-93](), [src/styles.css:935-984]()

## Platform-Specific Styling

### Tauri Window Integration

The application uses custom window decorations with transparency, requiring specific styling approaches:

```mermaid
graph TB
    subgraph "Window Configuration"
        tauri_transparent["transparent: true"]
        tauri_decorations["decorations: false"]
        tauri_shadow["shadow: true"]
    end
    
    subgraph "CSS Window Styling"
        html_transparent["html: background-color: rgba(0,0,0,0)"]
        body_rounded["body: border-radius: var(--radius-lg)"]
        html_clip_path["html: clip-path: inset(0 round var(--radius-lg))"]
    end
    
    subgraph "Platform Detection"
        macos_class["html.is-macos"]
        macos_outline["box-shadow: inset 0 0 0 1px var(--color-border)"]
    end
    
    tauri_transparent --> html_transparent
    tauri_decorations --> body_rounded
    tauri_shadow --> html_clip_path
    macos_class --> macos_outline
```

### Drag Regions

Custom window controls require specific drag region handling:

- `.tauri-drag`: Makes elements draggable for window movement
- `.tauri-no-drag`: Excludes elements from drag behavior

Sources: [src-tauri/tauri.conf.json:19-21](), [src/styles.css:3-43](), [src/styles.css:342-346]()

## Scrollbar Customization

The application implements elegant, minimal scrollbars across different contexts:

| Context | Width | Style |
|---------|-------|-------|
| Global | 3px | Ultra-thin, minimal |
| Code blocks | 8px | Slightly larger for usability |
| Firefox | thin | Native thin scrollbars |

The scrollbar system uses semi-transparent colors that adapt to the current theme, maintaining visual consistency while providing functional feedback.

Sources: [src/styles.css:882-934]()

---

# Page: Backend Systems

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

# Page: API Layer and Commands

# API Layer and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/claude.rs](src-tauri/src/commands/claude.rs)
- [src-tauri/src/commands/mod.rs](src-tauri/src/commands/mod.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src/lib/api.ts](src/lib/api.ts)

</details>



This document covers the API layer and command system that bridges the React frontend with the Rust backend in opcode. The API layer consists of a TypeScript client that provides typed interfaces to Tauri commands, and a structured set of Rust command handlers organized by functional domain.

For information about the overall backend architecture, see [Backend Systems](#6). For details about specific agent management implementation, see [Agent Management Backend](#6.2). For data persistence patterns, see [Data Storage and Persistence](#6.3).

## Architecture Overview

The API layer in opcode uses Tauri's command system to enable communication between the React frontend and Rust backend. The architecture follows a clear separation where the frontend makes typed API calls that are translated into Rust command invocations.

```mermaid
graph TB
    subgraph "Frontend (TypeScript)"
        ReactComponents["React Components"]
        APIClient["api.ts"]
        TauriInvoke["@tauri-apps/api/core invoke()"]
    end
    
    subgraph "Tauri Bridge"
        TauriRuntime["Tauri Runtime"]
        CommandDispatcher["Command Dispatcher"]
    end
    
    subgraph "Backend (Rust)"
        MainRS["main.rs"]
        CommandModules["Command Modules"]
        AgentCommands["commands::agents"]
        ClaudeCommands["commands::claude"]
        MCPCommands["commands::mcp"]
        UsageCommands["commands::usage"]
        StorageCommands["commands::storage"]
        ProxyCommands["commands::proxy"]
    end
    
    ReactComponents --> APIClient
    APIClient --> TauriInvoke
    TauriInvoke --> TauriRuntime
    TauriRuntime --> CommandDispatcher
    CommandDispatcher --> MainRS
    MainRS --> CommandModules
    CommandModules --> AgentCommands
    CommandModules --> ClaudeCommands
    CommandModules --> MCPCommands
    CommandModules --> UsageCommands
    CommandModules --> StorageCommands
    CommandModules --> ProxyCommands
```

Sources: [src/lib/api.ts:1-450](), [src-tauri/src/main.rs:174-290](), [src-tauri/src/commands/mod.rs:1-8]()

## Command Organization

The backend commands are organized into logical modules, each handling a specific domain of functionality. This modular approach keeps related commands grouped together and maintains clear separation of concerns.

```mermaid
graph LR
    subgraph "commands Module Structure"
        ModRS["mod.rs"]
        AgentsRS["agents.rs"]
        ClaudeRS["claude.rs"]
        MCPRS["mcp.rs"]
        UsageRS["usage.rs"]
        StorageRS["storage.rs"]
        SlashCommandsRS["slash_commands.rs"]
        ProxyRS["proxy.rs"]
    end
    
    ModRS --> AgentsRS
    ModRS --> ClaudeRS
    ModRS --> MCPRS
    ModRS --> UsageRS
    ModRS --> StorageRS
    ModRS --> SlashCommandsRS
    ModRS --> ProxyRS
    
    subgraph "Agent Commands"
        CreateAgent["create_agent"]
        ExecuteAgent["execute_agent"]
        ListAgents["list_agents"]
        ExportAgent["export_agent"]
    end
    
    subgraph "Claude Commands"
        ExecuteClaudeCode["execute_claude_code"]
        ContinueClaudeCode["continue_claude_code"]
        ListProjects["list_projects"]
        LoadSessionHistory["load_session_history"]
    end
    
    subgraph "MCP Commands"
        MCPAdd["mcp_add"]
        MCPList["mcp_list"]
        MCPTestConnection["mcp_test_connection"]
    end
    
    AgentsRS --> CreateAgent
    AgentsRS --> ExecuteAgent
    AgentsRS --> ListAgents
    AgentsRS --> ExportAgent
    
    ClaudeRS --> ExecuteClaudeCode
    ClaudeRS --> ContinueClaudeCode
    ClaudeRS --> ListProjects
    ClaudeRS --> LoadSessionHistory
    
    MCPRS --> MCPAdd
    MCPRS --> MCPList
    MCPRS --> MCPTestConnection
```

Sources: [src-tauri/src/commands/mod.rs:1-8](), [src-tauri/src/main.rs:174-290]()

## API Client Structure

The TypeScript API client provides a centralized interface for all backend operations. It exports type definitions and a comprehensive `api` object with methods corresponding to each Rust command.

### Type Definitions

The API client defines TypeScript interfaces that match the Rust structs used in command parameters and return values:

| Category | Key Types | Purpose |
|----------|-----------|---------|
| Project Management | `Project`, `Session`, `ClaudeSettings` | Project and session data structures |
| Agent System | `Agent`, `AgentRun`, `AgentRunWithMetrics` | Agent definitions and execution tracking |
| Usage Analytics | `UsageEntry`, `UsageStats`, `ModelUsage` | Cost and token usage tracking |
| Checkpoint System | `Checkpoint`, `CheckpointResult`, `SessionTimeline` | Session state management |
| MCP Integration | `MCPServer`, `MCPProjectConfig`, `ServerStatus` | Model Context Protocol configuration |
| File Operations | `FileEntry`, `ClaudeMdFile` | File system interactions |

### API Method Structure

The API client follows a consistent pattern where each method:
1. Accepts typed parameters
2. Uses Tauri's `invoke` function to call the corresponding Rust command
3. Returns a typed Promise
4. Includes error handling with meaningful error messages

```mermaid
graph TD
    subgraph "API Method Pattern"
        Method["API Method"]
        Validation["Parameter Validation"]
        TauriInvoke["invoke('command_name', params)"]
        ErrorHandling["Error Handling"]
        TypedReturn["Typed Promise Return"]
    end
    
    Method --> Validation
    Validation --> TauriInvoke
    TauriInvoke --> ErrorHandling
    ErrorHandling --> TypedReturn
    
    subgraph "Example: executeAgent"
        ExecuteAgentMethod["async executeAgent()"]
        ValidateParams["Validate agentId, projectPath, task"]
        InvokeExecute["invoke('execute_agent', {...})"]
        HandleError["Catch and format errors"]
        ReturnRunId["Promise<number>"]
    end
    
    ExecuteAgentMethod --> ValidateParams
    ValidateParams --> InvokeExecute
    InvokeExecute --> HandleError
    HandleError --> ReturnRunId
```

Sources: [src/lib/api.ts:450-851](), [src/lib/api.ts:842-850]()

## Command Registration and Handler Pattern

The Rust backend registers all commands in the main Tauri application builder. Each command is implemented as an async function with the `#[tauri::command]` attribute.

### Command Registration

Commands are registered in `main.rs` using Tauri's `generate_handler!` macro:

```mermaid
graph TB
    subgraph "Command Registration Flow"
        TauriBuilder["tauri::Builder::default()"]
        InvokeHandler["invoke_handler()"]
        GenerateHandler["generate_handler![]"]
        CommandFunctions["Individual Command Functions"]
    end
    
    TauriBuilder --> InvokeHandler
    InvokeHandler --> GenerateHandler
    GenerateHandler --> CommandFunctions
    
    subgraph "Command Categories in Registration"
        ClaudeProjectMgmt["Claude & Project Management"]
        CheckpointMgmt["Checkpoint Management"]
        AgentMgmt["Agent Management"] 
        UsageAnalytics["Usage & Analytics"]
        MCPProtocol["MCP Protocol"]
        StorageMgmt["Storage Management"]
        SlashCommands["Slash Commands"]
        ProxySettings["Proxy Settings"]
    end
    
    CommandFunctions --> ClaudeProjectMgmt
    CommandFunctions --> CheckpointMgmt
    CommandFunctions --> AgentMgmt
    CommandFunctions --> UsageAnalytics
    CommandFunctions --> MCPProtocol
    CommandFunctions --> StorageMgmt
    CommandFunctions --> SlashCommands
    CommandFunctions --> ProxySettings
```

### Command Handler Pattern

Rust command handlers follow a consistent pattern with state management, error handling, and logging:

```mermaid
graph TD
    subgraph "Command Handler Pattern"
        CommandAttr["#[tauri::command]"]
        AsyncFunction["async fn command_name()"]
        StateParam["Optional State Parameters"]
        Validation["Input Validation"]
        BusinessLogic["Business Logic"]
        ErrorHandling["Error Handling"]
        ResultReturn["Result<T, String>"]
    end
    
    CommandAttr --> AsyncFunction
    AsyncFunction --> StateParam
    StateParam --> Validation
    Validation --> BusinessLogic
    BusinessLogic --> ErrorHandling
    ErrorHandling --> ResultReturn
    
    subgraph "State Management Examples"
        AgentDb["AgentDb(Mutex<Connection>)"]
        CheckpointState["CheckpointState"]
        ProcessRegistry["ProcessRegistryState"]
        ClaudeProcessState["ClaudeProcessState"]
    end
    
    StateParam --> AgentDb
    StateParam --> CheckpointState
    StateParam --> ProcessRegistry
    StateParam --> ClaudeProcessState
```

Sources: [src-tauri/src/main.rs:174-290](), [src-tauri/src/commands/claude.rs:303-309]()

## Data Flow and Communication Patterns

The API layer implements several communication patterns depending on the type of operation being performed.

### Request-Response Pattern

Most API operations follow a simple request-response pattern for CRUD operations:

```mermaid
sequenceDiagram
    participant Frontend as "React Component"
    participant APIClient as "api.ts"
    participant TauriRuntime as "Tauri Runtime"
    participant CommandHandler as "Rust Command"
    participant Database as "SQLite/FileSystem"
    
    Frontend->>APIClient: "Call API method"
    APIClient->>TauriRuntime: "invoke('command', params)"
    TauriRuntime->>CommandHandler: "Execute command function"
    CommandHandler->>Database: "Read/Write data"
    Database-->>CommandHandler: "Return data"
    CommandHandler-->>TauriRuntime: "Result<T, String>"
    TauriRuntime-->>APIClient: "Resolve Promise"
    APIClient-->>Frontend: "Return typed result"
```

### Event-Driven Streaming Pattern

For long-running operations like Claude Code execution, the system uses Tauri events for real-time communication:

```mermaid
sequenceDiagram
    participant Frontend as "React Component"
    participant TauriEvents as "Tauri Events"
    participant CommandHandler as "Rust Command"
    participant Process as "Claude Process"
    
    Frontend->>CommandHandler: "execute_claude_code()"
    CommandHandler->>Process: "Spawn claude process"
    CommandHandler-->>Frontend: "Return immediately"
    
    loop "Real-time streaming"
        Process->>CommandHandler: "stdout/stderr lines"
        CommandHandler->>TauriEvents: "emit('claude-output', line)"
        TauriEvents->>Frontend: "Event listener receives line"
        Frontend->>Frontend: "Update UI with streaming content"
    end
    
    Process->>CommandHandler: "Process completion"
    CommandHandler->>TauriEvents: "emit('claude-complete', status)"
    TauriEvents->>Frontend: "Process completion event"
```

Sources: [src-tauri/src/commands/claude.rs:1157-1322](), [src/lib/api.ts:1031-1040]()

## Error Handling and Type Safety

The API layer implements comprehensive error handling and type safety across the TypeScript-Rust boundary.

### Error Handling Pattern

Commands consistently return `Result<T, String>` types, with the API client providing meaningful error messages:

```mermaid
graph TD
    subgraph "Error Handling Flow"
        RustCommand["Rust Command Function"]
        ErrorOccurs["Error Occurs"]
        LogError["log::error!()"]
        ReturnErr["Return Err(String)"]
        TauriRuntime["Tauri Runtime"]
        PromiseReject["Promise Rejection"]
        APIClient["API Client Catch"]
        UserError["User-Friendly Error"]
    end
    
    RustCommand --> ErrorOccurs
    ErrorOccurs --> LogError
    LogError --> ReturnErr
    ReturnErr --> TauriRuntime
    TauriRuntime --> PromiseReject
    PromiseReject --> APIClient
    APIClient --> UserError
    
    subgraph "Error Categories"
        ValidationErrors["Input Validation Errors"]
        FileSystemErrors["File System Errors"]
        ProcessErrors["Process Spawn Errors"]
        DatabaseErrors["Database Errors"]
        NetworkErrors["Network/API Errors"]
    end
    
    ErrorOccurs --> ValidationErrors
    ErrorOccurs --> FileSystemErrors
    ErrorOccurs --> ProcessErrors
    ErrorOccurs --> DatabaseErrors
    ErrorOccurs --> NetworkErrors
```

### Type Safety Mechanisms

The system maintains type safety through several mechanisms:

| Mechanism | Implementation | Purpose |
|-----------|----------------|---------|
| Rust Struct Serialization | `serde::Serialize`, `serde::Deserialize` | Ensure data structure consistency |
| TypeScript Interfaces | Manual type definitions in `api.ts` | Provide compile-time type checking |
| Result Types | `Result<T, String>` in all commands | Explicit error handling |
| Optional Parameters | `Option<T>` and `?` optional fields | Handle missing data gracefully |
| Validation | Input validation in command handlers | Prevent invalid data processing |

Sources: [src/lib/api.ts:23-446](), [src-tauri/src/commands/claude.rs:28-131]()

## Process Management Integration

The API layer integrates closely with the process management system to track and manage long-running operations like Claude Code sessions and agent executions.

```mermaid
graph TB
    subgraph "Process Management API Integration"
        ProcessRegistry["ProcessRegistryState"]
        ProcessInfo["ProcessInfo struct"]
        ProcessType["ProcessType enum"]
        RunningProcesses["Running Process Tracking"]
    end
    
    subgraph "Process Lifecycle API Methods"
        ExecuteAgent["executeAgent()"]
        KillSession["killAgentSession()"]
        GetSessionStatus["getSessionStatus()"]
        ListRunningSessions["listRunningAgentSessions()"]
        GetSessionOutput["getSessionOutput()"]
    end
    
    subgraph "Process Types"
        AgentRun["AgentRun { agent_id, agent_name }"]
        ClaudeSession["ClaudeSession { session_id }"]
    end
    
    ProcessRegistry --> ProcessInfo
    ProcessInfo --> ProcessType
    ProcessType --> AgentRun
    ProcessType --> ClaudeSession
    
    ExecuteAgent --> ProcessRegistry
    KillSession --> ProcessRegistry
    GetSessionStatus --> ProcessRegistry
    ListRunningSessions --> ProcessRegistry
    GetSessionOutput --> ProcessRegistry
```

Sources: [src/lib/api.ts:4-18](), [src/lib/api.ts:913-976]()

The API layer serves as the critical bridge between the React frontend and Rust backend, providing type safety, comprehensive error handling, and support for both synchronous operations and real-time streaming. The modular command organization and consistent patterns make the system maintainable and extensible for new functionality.

---

# Page: Agent Management Backend

# Agent Management Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/claude_binary.rs](src-tauri/src/claude_binary.rs)
- [src-tauri/src/commands/agents.rs](src-tauri/src/commands/agents.rs)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src/components/Topbar.tsx](src/components/Topbar.tsx)

</details>



This document covers the Rust backend implementation for managing AI agents in the opcode application. The agent management backend handles agent lifecycle operations, execution orchestration, real-time metrics collection, and database persistence. For information about the frontend agent interface, see [Agent System](#4.2). For details about the overall API layer, see [API Layer and Commands](#6.1).

## Core Data Structures

The agent management backend defines several key data structures that represent agents and their execution state:

```mermaid
classDiagram
    class Agent {
        +Option~i64~ id
        +String name
        +String icon
        +String system_prompt
        +Option~String~ default_task
        +String model
        +bool enable_file_read
        +bool enable_file_write
        +bool enable_network
        +Option~String~ hooks
        +String created_at
        +String updated_at
    }
    
    class AgentRun {
        +Option~i64~ id
        +i64 agent_id
        +String agent_name
        +String agent_icon
        +String task
        +String model
        +String project_path
        +String session_id
        +String status
        +Option~u32~ pid
        +Option~String~ process_started_at
        +String created_at
        +Option~String~ completed_at
    }
    
    class AgentRunMetrics {
        +Option~i64~ duration_ms
        +Option~i64~ total_tokens
        +Option~f64~ cost_usd
        +Option~i64~ message_count
    }
    
    class AgentRunWithMetrics {
        +AgentRun run
        +Option~AgentRunMetrics~ metrics
        +Option~String~ output
    }
    
    Agent ||--o{ AgentRun : "executes"
    AgentRun ||--|| AgentRunMetrics : "has"
    AgentRun ||--|| AgentRunWithMetrics : "includes"
```

The `Agent` struct represents the configuration and metadata for a custom AI agent, while `AgentRun` tracks individual execution instances. The `AgentRunMetrics` struct contains real-time performance data calculated from JSONL output streams.

Sources: [src-tauri/src/commands/agents.rs:23-75]()

## Database Schema and Operations

The backend uses SQLite for persistent storage with three main tables managed through the `AgentDb` wrapper:

```mermaid
erDiagram
    agents {
        INTEGER id PK
        TEXT name
        TEXT icon
        TEXT system_prompt
        TEXT default_task
        TEXT model
        BOOLEAN enable_file_read
        BOOLEAN enable_file_write
        BOOLEAN enable_network
        TEXT hooks
        TEXT created_at
        TEXT updated_at
    }
    
    agent_runs {
        INTEGER id PK
        INTEGER agent_id FK
        TEXT agent_name
        TEXT agent_icon
        TEXT task
        TEXT model
        TEXT project_path
        TEXT session_id
        TEXT status
        INTEGER pid
        TEXT process_started_at
        TEXT created_at
        TEXT completed_at
    }
    
    app_settings {
        TEXT key PK
        TEXT value
        TEXT created_at
        TEXT updated_at
    }
    
    agents ||--o{ agent_runs : "agent_id"
```

The database initialization function `init_database` creates these tables with proper foreign key constraints and triggers for automatic timestamp updates. The `agents` table stores agent configurations, while `agent_runs` tracks execution history and status.

Sources: [src-tauri/src/commands/agents.rs:214-344]()

## Agent Execution System

Agent execution follows a multi-stage process involving Claude binary detection, process spawning, and real-time output streaming:

```mermaid
sequenceDiagram
    participant Frontend
    participant "execute_agent"
    participant "find_claude_binary"
    participant "spawn_agent_system"
    participant "Claude Process"
    participant Database
    participant Registry
    
    Frontend->>+"execute_agent": agent_id, project_path, task
    "execute_agent"->>Database: Create AgentRun record
    "execute_agent"->>+"find_claude_binary": Locate Claude binary
    "find_claude_binary"-->>-"execute_agent": claude_path
    
    "execute_agent"->>+"spawn_agent_system": Start Claude process
    "spawn_agent_system"->>+"Claude Process": Spawn with args
    "Claude Process"-->>-"spawn_agent_system": PID
    "spawn_agent_system"->>Database: Update run with PID
    "spawn_agent_system"->>Registry: Register process
    
    loop Real-time streaming
        "Claude Process"->>Frontend: JSONL output via events
        "Claude Process"->>Registry: Append live output
    end
    
    "Claude Process"->>Database: Update completion status
    "spawn_agent_system"-->>-"execute_agent": run_id
    "execute_agent"-->>-Frontend: run_id
```

The `execute_agent` function orchestrates the entire execution pipeline, from binary discovery to process monitoring. It handles hooks configuration by creating `.claude/settings.json` files when agents specify custom hooks.

Sources: [src-tauri/src/commands/agents.rs:677-779](), [src-tauri/src/commands/agents.rs:802-1180]()

## Real-time Metrics Collection

The backend implements sophisticated real-time metrics collection by parsing JSONL output streams from Claude processes:

```mermaid
flowchart TD
    ClaudeProcess["Claude Process stdout"] --> JSONLParser["JSONL Line Parser"]
    JSONLParser --> SessionExtractor["Extract session_id"]
    JSONLParser --> MetricsCalc["AgentRunMetrics::from_jsonl"]
    
    MetricsCalc --> TokenCounter["Count tokens from usage field"]
    MetricsCalc --> CostCalc["Sum cost fields"]
    MetricsCalc --> TimingCalc["Calculate duration from timestamps"]
    MetricsCalc --> MessageCounter["Count JSONL messages"]
    
    SessionExtractor --> DatabaseUpdate["Update agent_runs.session_id"]
    MetricsCalc --> LiveMetrics["Real-time metrics display"]
    
    TokenCounter --> TotalTokens["total_tokens"]
    CostCalc --> CostUSD["cost_usd"]
    TimingCalc --> DurationMS["duration_ms"]
    MessageCounter --> MessageCount["message_count"]
```

The `AgentRunMetrics::from_jsonl` function parses streaming JSONL content to extract usage statistics, cost information, and timing data. It handles various JSONL message formats including system initialization messages and usage reports.

Sources: [src-tauri/src/commands/agents.rs:99-167](), [src-tauri/src/commands/agents.rs:169-211]()

## Process Management Integration

The agent backend integrates with the process registry system for managing long-running Claude processes:

```mermaid
stateDiagram-v2
    [*] --> Created : create_agent_run()
    Created --> Running : spawn_agent_system()
    Running --> Registered : register_process()
    
    state Running {
        [*] --> SpawnProcess
        SpawnProcess --> SetupStreams
        SetupStreams --> MonitorOutput
        MonitorOutput --> UpdateDatabase
    }
    
    Registered --> Monitoring : Process monitoring task
    state Monitoring {
        [*] --> WaitingOutput
        WaitingOutput --> StreamingOutput : First output received
        StreamingOutput --> ProcessComplete : Process exits
        WaitingOutput --> Timeout : 30 second timeout
        Timeout --> ForceKill : Kill via PID
    }
    
    Monitoring --> Completed : Normal completion
    Monitoring --> Failed : Error or timeout
    Monitoring --> Cancelled : User cancellation
    
    Completed --> [*]
    Failed --> [*]
    Cancelled --> [*]
```

The process lifecycle includes timeout handling, where processes that don't produce output within 30 seconds are automatically terminated. The system tracks process IDs and provides real-time status updates through the registry.

Sources: [src-tauri/src/commands/agents.rs:1004-1180]()

## Tauri Command API Layer

The backend exposes agent management functionality through Tauri commands that serve as the API boundary between frontend and backend:

| Command | Purpose | Parameters | Return Type |
|---------|---------|------------|-------------|
| `list_agents` | Retrieve all agents | None | `Vec<Agent>` |
| `create_agent` | Create new agent | name, icon, system_prompt, etc. | `Agent` |
| `update_agent` | Modify existing agent | id, updated fields | `Agent` |
| `delete_agent` | Remove agent | id | `()` |
| `execute_agent` | Start agent execution | agent_id, project_path, task | `i64` (run_id) |
| `list_agent_runs` | Get execution history | optional agent_id | `Vec<AgentRun>` |
| `get_agent_run_with_real_time_metrics` | Get run with metrics | run_id | `AgentRunWithMetrics` |

All commands use the `State<AgentDb>` for database access and return `Result<T, String>` for error handling. The commands provide comprehensive CRUD operations and execution management for the agent system.

Sources: [src-tauri/src/commands/agents.rs:347-675]()

## Claude Binary Detection

The agent execution system depends on the `claude_binary` module for discovering and validating Claude Code installations:

```mermaid
flowchart TD
    FindBinary["find_claude_binary()"] --> CheckDB["Check app_settings for stored path"]
    CheckDB --> StoredExists{Path exists?}
    StoredExists -->|Yes| ReturnStored["Return stored path"]
    StoredExists -->|No| DiscoverSystem["discover_system_installations()"]
    
    DiscoverSystem --> WhichCmd["try_which_command()"]
    DiscoverSystem --> NVMSearch["find_nvm_installations()"]
    DiscoverSystem --> StandardPaths["find_standard_installations()"]
    
    WhichCmd --> Installations["Vec<ClaudeInstallation>"]
    NVMSearch --> Installations
    StandardPaths --> Installations
    
    Installations --> SelectBest["select_best_installation()"]
    SelectBest --> VersionCompare["Compare versions"]
    SelectBest --> SourcePreference["Apply source preference"]
    SelectBest --> BestInstall["Return best installation"]
```

The binary detection system prioritizes installations by version (highest first) and source preference (system paths over user-specific paths). It handles NVM installations, Homebrew installations, and aliased paths from shell configurations.

Sources: [src-tauri/src/claude_binary.rs:34-95](), [src-tauri/src/claude_binary.rs:146-331]()

---

# Page: Data Storage and Persistence

# Data Storage and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/claude_binary.rs](src-tauri/src/claude_binary.rs)
- [src-tauri/src/commands/agents.rs](src-tauri/src/commands/agents.rs)
- [src-tauri/src/commands/claude.rs](src-tauri/src/commands/claude.rs)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src/components/Topbar.tsx](src/components/Topbar.tsx)

</details>



This document covers the data storage architecture and persistence mechanisms used by the opcode application. It details the SQLite database schema, file system organization, and how data flows between different storage layers. For information about the API layer that interfaces with these storage systems, see [API Layer and Commands](#6.1). For details about agent execution and lifecycle management, see [Agent Management Backend](#6.2).

## Storage Architecture Overview

The opcode application uses a multi-layered persistence strategy combining structured database storage with file-based session data. This hybrid approach allows for efficient querying of metadata while preserving the complete streaming output from Claude Code sessions.

```mermaid
graph TB
    subgraph "Application Layer"
        UI["React Frontend"]
        Commands["Tauri Commands"]
    end
    
    subgraph "Structured Storage"
        SQLiteDB[("SQLite Database<br/>agents.db")]
        AgentTable["agents table"]
        RunsTable["agent_runs table"] 
        SettingsTable["app_settings table"]
    end
    
    subgraph "File System Storage"
        ClaudeDir["~/.claude/"]
        ProjectsDir["projects/"]
        SessionFiles["*.jsonl files"]
        SettingsFile["settings.json"]
        SystemPrompt["CLAUDE.md"]
        TodosDir["todos/"]
    end
    
    subgraph "Browser Storage"
        LocalStorage["localStorage"]
        SessionStorage["sessionStorage"]
    end
    
    UI --> Commands
    Commands --> SQLiteDB
    Commands --> ClaudeDir
    UI --> LocalStorage
    
    SQLiteDB --> AgentTable
    SQLiteDB --> RunsTable  
    SQLiteDB --> SettingsTable
    
    ClaudeDir --> ProjectsDir
    ClaudeDir --> SettingsFile
    ClaudeDir --> SystemPrompt
    ClaudeDir --> TodosDir
    ProjectsDir --> SessionFiles
```

Sources: [src-tauri/src/commands/agents.rs:214-344](), [src-tauri/src/commands/claude.rs:139-145]()

## SQLite Database Schema

The application uses a SQLite database (`agents.db`) stored in the Tauri app data directory for structured data. The database is initialized by the `init_database` function and managed through the `AgentDb` state wrapper.

### Database Tables

```mermaid
erDiagram
    agents {
        INTEGER id PK
        TEXT name
        TEXT icon
        TEXT system_prompt
        TEXT default_task
        TEXT model
        BOOLEAN enable_file_read
        BOOLEAN enable_file_write
        BOOLEAN enable_network
        TEXT hooks
        TEXT created_at
        TEXT updated_at
    }
    
    agent_runs {
        INTEGER id PK
        INTEGER agent_id FK
        TEXT agent_name
        TEXT agent_icon
        TEXT task
        TEXT model
        TEXT project_path
        TEXT session_id
        TEXT status
        INTEGER pid
        TEXT process_started_at
        TEXT created_at
        TEXT completed_at
    }
    
    app_settings {
        TEXT key PK
        TEXT value
        TEXT created_at
        TEXT updated_at
    }
    
    agents ||--o{ agent_runs : "has many"
```

The `agents` table stores agent configurations including system prompts, model preferences, and capability flags. The `agent_runs` table tracks execution history with references to JSONL session files. The `app_settings` table stores key-value application preferences.

Sources: [src-tauri/src/commands/agents.rs:225-283](), [src-tauri/src/commands/agents.rs:23-75]()

### Database Operations

| Operation | Function | Purpose |
|-----------|----------|---------|
| Create Agent | `create_agent` | Insert new agent configuration |
| List Agents | `list_agents` | Retrieve all agent configurations |
| Update Agent | `update_agent` | Modify existing agent |
| Execute Agent | `execute_agent` | Create new agent run record |
| Track Runs | `list_agent_runs` | Query execution history |
| Store Settings | app_settings table | Persist user preferences |

The database includes automatic timestamp triggers that update `updated_at` fields when records are modified.

Sources: [src-tauri/src/commands/agents.rs:347-433](), [src-tauri/src/commands/agents.rs:310-341]()

## File System Organization

The application organizes file-based data in the `~/.claude/` directory structure, which is shared with Claude Code. This allows seamless integration with existing Claude workflows.

### Directory Structure

```mermaid
graph TD
    ClaudeHome["~/.claude/"]
    ClaudeHome --> Projects["projects/"]
    ClaudeHome --> SettingsJson["settings.json"]
    ClaudeHome --> ClaudeMd["CLAUDE.md"]
    ClaudeHome --> Todos["todos/"]
    
    Projects --> ProjectDirs["encoded-project-paths/"]
    ProjectDirs --> SessionJsonl["session-id.jsonl"]
    ProjectDirs --> ProjectSettings[".claude/settings.json"]
    
    Todos --> TodoJson["session-id.json"]
    
    SettingsJson --> GlobalSettings["Global Claude settings"]
    ClaudeMd --> SystemPrompt["System prompt content"]
    SessionJsonl --> StreamData["JSONL stream data"]
    TodoJson --> SessionTodos["Session todo data"]
```

Project directories are created by encoding the full project path (replacing `/` with `-`). Each project contains JSONL files named by session UUID, storing the complete streaming output from Claude Code executions.

Sources: [src-tauri/src/commands/claude.rs:176-184](), [src-tauri/src/commands/claude.rs:421-464]()

### Session Data Format

Session files use JSONL (JSON Lines) format to store streaming Claude Code output:

```mermaid
sequenceDiagram
    participant Claude as "Claude Process"
    participant FileSystem as "Session JSONL"
    participant Metrics as "AgentRunMetrics"
    
    Claude->>FileSystem: "Write init message with session_id"
    Claude->>FileSystem: "Stream user/assistant messages"
    Claude->>FileSystem: "Write usage/cost data"
    Claude->>FileSystem: "Write completion signal"
    
    FileSystem->>Metrics: "Parse for real-time metrics"
    Metrics-->>Claude: "Extract tokens, cost, duration"
```

The `read_session_jsonl` function reads these files to extract metrics, while `AgentRunMetrics::from_jsonl` parses usage data for cost tracking and analytics.

Sources: [src-tauri/src/commands/agents.rs:170-211](), [src-tauri/src/commands/agents.rs:99-167]()

## Data Persistence Patterns

### Agent Lifecycle Persistence

```mermaid
stateDiagram-v2
    [*] --> AgentCreated: "create_agent()"
    AgentCreated --> AgentStored: "INSERT INTO agents"
    AgentStored --> ExecutionStarted: "execute_agent()"
    ExecutionStarted --> RunRecorded: "INSERT INTO agent_runs"
    RunRecorded --> SessionCreated: "spawn Claude process"
    SessionCreated --> StreamingData: "write JSONL output"
    StreamingData --> MetricsCalculated: "AgentRunMetrics::from_jsonl()"
    MetricsCalculated --> ExecutionComplete: "UPDATE status=completed"
    ExecutionComplete --> [*]
```

Agent data flows from database storage through execution to file-based session storage. The `execute_agent` function creates database records before spawning processes, ensuring traceability even if execution fails.

Sources: [src-tauri/src/commands/agents.rs:677-779](), [src-tauri/src/commands/agents.rs:815-1031]()

### Project and Session Management

```mermaid
graph LR
    ProjectList["list_projects()"] --> ClaudeDir["get_claude_dir()"]
    ClaudeDir --> ProjectDirs["scan projects/*/"]
    ProjectDirs --> SessionScan["find *.jsonl files"]
    SessionScan --> ProjectPath["get_project_path_from_sessions()"]
    ProjectPath --> ProjectMetadata["Project with sessions[]"]
    
    GetSessions["get_project_sessions()"] --> ReadJsonl["read JSONL files"]
    ReadJsonl --> ExtractMessage["extract_first_user_message()"]
    ExtractMessage --> SessionMetadata["Session with metadata"]
```

The `list_projects` function scans the file system to build project metadata, while `get_project_sessions` reads JSONL files to extract session information. This hybrid approach allows for dynamic discovery of Claude Code sessions.

Sources: [src-tauri/src/commands/claude.rs:311-417](), [src-tauri/src/commands/claude.rs:467-551]()

### Real-time Metrics Collection

```mermaid
flowchart TD
    JSONLStream["JSONL Stream Output"] --> ParseLines["Parse each JSON line"]
    ParseLines --> ExtractUsage["Extract usage data"]
    ParseLines --> ExtractCost["Extract cost data"] 
    ParseLines --> TrackTime["Track timestamps"]
    
    ExtractUsage --> TokenCount["total_tokens += input + output"]
    ExtractCost --> CostSum["cost_usd += line.cost"]
    TrackTime --> Duration["duration = end_time - start_time"]
    
    TokenCount --> Metrics["AgentRunMetrics"]
    CostSum --> Metrics
    Duration --> Metrics
    
    Metrics --> RunWithMetrics["AgentRunWithMetrics"]
```

The `AgentRunMetrics::from_jsonl` function processes streaming output in real-time to calculate usage metrics. This allows for live cost tracking and performance monitoring during agent execution.

Sources: [src-tauri/src/commands/agents.rs:100-167](), [src-tauri/src/commands/agents.rs:191-211]()

---

# Page: Configuration and Settings

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/components/CheckpointSettings.tsx](src/components/CheckpointSettings.tsx)
- [src/components/ClaudeVersionSelector.tsx](src/components/ClaudeVersionSelector.tsx)
- [src/components/MCPManager.tsx](src/components/MCPManager.tsx)
- [src/components/MarkdownEditor.tsx](src/components/MarkdownEditor.tsx)
- [src/components/SessionList.tsx](src/components/SessionList.tsx)
- [src/components/Settings.tsx](src/components/Settings.tsx)
- [src/contexts/ThemeContext.tsx](src/contexts/ThemeContext.tsx)

</details>



This document covers the comprehensive configuration and settings system in opcode, including application preferences, Claude Code integration settings, permission management, theme customization, and advanced configuration options. The settings system provides both a user-friendly interface and programmatic access to configure all aspects of the application's behavior.

For information about the overall application architecture, see [Architecture Overview](#3). For details about the user interface components, see [User Interface](#5).

## Settings System Architecture

The configuration system is built around a centralized settings management approach with multiple configuration domains and persistence mechanisms.

```mermaid
graph TB
    subgraph "Frontend Configuration"
        SettingsComponent["Settings.tsx"]
        ThemeContext["ThemeContext.tsx"]
        MCPManager["MCPManager.tsx"]
        ClaudeVersionSelector["ClaudeVersionSelector.tsx"]
        CheckpointSettings["CheckpointSettings.tsx"]
    end
    
    subgraph "Configuration Storage"
        LocalStorage["Browser LocalStorage"]
        TauriSettings["Tauri Settings API"]
        ClaudeSettings["~/.claude/settings.json"]
        ProjectSettings["Project-specific configs"]
    end
    
    subgraph "Backend Configuration"
        TauriCommands["Tauri Command Handlers"]
        SettingsAPI["Settings API Layer"]
        FileSystem["File System Access"]
    end
    
    subgraph "Configuration Files"
        TauriConf["tauri.conf.json"]
        ClaudeJSON["settings.json"]
        ProjectMD["CLAUDE.md files"]
        MCPConfigs["MCP server configs"]
    end
    
    SettingsComponent --> TauriSettings
    SettingsComponent --> ClaudeSettings
    ThemeContext --> LocalStorage
    MCPManager --> TauriCommands
    ClaudeVersionSelector --> SettingsAPI
    CheckpointSettings --> TauriCommands
    
    TauriSettings --> SettingsAPI
    SettingsAPI --> FileSystem
    FileSystem --> ClaudeJSON
    FileSystem --> ProjectMD
    FileSystem --> MCPConfigs
    
    style SettingsComponent fill:#e1f5fe
    style ClaudeSettings fill:#e8f5e8
    style TauriConf fill:#fff3e0
```

Sources: [src/components/Settings.tsx](), [src/contexts/ThemeContext.tsx](), [src/components/MCPManager.tsx](), [src-tauri/tauri.conf.json]()

## General Application Settings

The primary settings interface is implemented in the `Settings` component, which provides a tabbed interface for managing different configuration aspects.

### Core Settings Structure

```mermaid
graph LR
    subgraph "Settings Tabs"
        GeneralTab["General"]
        PermissionsTab["Permissions"]
        EnvironmentTab["Environment"]
        AdvancedTab["Advanced"]
        HooksTab["Hooks"]
        CommandsTab["Commands"]
        StorageTab["Storage"]
        ProxyTab["Proxy"]
    end
    
    subgraph "Settings State Management"
        SettingsState["settings: ClaudeSettings"]
        LoadingState["loading: boolean"]
        ErrorState["error: string"]
        ToastState["toast: Toast"]
    end
    
    subgraph "API Integration"
        GetClaudeSettings["api.getClaudeSettings()"]
        SaveClaudeSettings["api.saveClaudeSettings()"]
        GetClaudeBinaryPath["api.getClaudeBinaryPath()"]
        SetClaudeBinaryPath["api.setClaudeBinaryPath()"]
    end
    
    GeneralTab --> SettingsState
    PermissionsTab --> SettingsState
    EnvironmentTab --> SettingsState
    
    SettingsState --> GetClaudeSettings
    SettingsState --> SaveClaudeSettings
    
    style SettingsState fill:#e1f5fe
    style GetClaudeSettings fill:#f3e5f5
```

The settings component manages several key configuration areas:

| Setting | Type | Description | Default |
|---------|------|-------------|---------|
| `includeCoAuthoredBy` | boolean | Add Claude attribution to git commits | true |
| `verbose` | boolean | Show full bash and command outputs | false |
| `cleanupPeriodDays` | number | Chat transcript retention period | 30 |
| `analyticsEnabled` | boolean | Enable anonymous usage analytics | false |
| `tabPersistenceEnabled` | boolean | Restore tabs on restart | true |
| `startupIntroEnabled` | boolean | Show welcome animation | true |

Sources: [src/components/Settings.tsx:602-769]()

## Theme Configuration System

The theme system supports multiple predefined themes and custom color schemes through the `ThemeContext`.

### Theme Architecture

```mermaid
graph TB
    subgraph "Theme Management"
        ThemeProvider["ThemeProvider"]
        ThemeContext["ThemeContext"]
        useThemeContext["useThemeContext()"]
        useTheme["useTheme()"]
    end
    
    subgraph "Theme Types"
        ThemeDark["theme-dark"]
        ThemeGray["theme-gray"]  
        ThemeLight["theme-light"]
        ThemeCustom["theme-custom"]
    end
    
    subgraph "Storage Layer"
        ThemeStorage["THEME_STORAGE_KEY"]
        CustomColorsStorage["CUSTOM_COLORS_STORAGE_KEY"]
        APISaveSetting["api.saveSetting()"]
        APIGetSetting["api.getSetting()"]
    end
    
    subgraph "CSS Variables"
        CSSRoot["document.documentElement"]
        CSSVars["--color-* CSS variables"]
        ThemeClasses["theme-* CSS classes"]
    end
    
    ThemeProvider --> ThemeContext
    ThemeContext --> ThemeStorage
    ThemeContext --> CustomColorsStorage
    ThemeStorage --> APISaveSetting
    ThemeStorage --> APIGetSetting
    
    ThemeContext --> CSSRoot
    CSSRoot --> CSSVars
    CSSRoot --> ThemeClasses
    
    style ThemeProvider fill:#e1f5fe
    style CSSVars fill:#e8f5e8
```

### Custom Theme Colors

The `CustomThemeColors` interface defines the complete color palette:

```typescript
interface CustomThemeColors {
  background: string;      // Main background color
  foreground: string;      // Main text color
  card: string;           // Card background
  primary: string;        // Primary accent color
  accent: string;         // Secondary accent
  destructive: string;    // Error/danger color
  border: string;         // Border color
  // ... additional color properties
}
```

Sources: [src/contexts/ThemeContext.tsx:6-24](), [src/contexts/ThemeContext.tsx:40-58]()

## Claude Code Integration Settings

The application provides comprehensive configuration for Claude Code installations and execution settings.

### Claude Installation Management

```mermaid
graph LR
    subgraph "Installation Detection"
        ClaudeVersionSelector["ClaudeVersionSelector"]
        listClaudeInstallations["api.listClaudeInstallations()"]
        ClaudeInstallation["ClaudeInstallation[]"]
    end
    
    subgraph "Installation Types"
        SystemInstallation["System"]
        CustomInstallation["Custom"]
    end
    
    subgraph "Installation Properties"
        InstallationPath["path: string"]
        InstallationVersion["version: string"]
        InstallationSource["source: string"]
        InstallationType["installation_type: string"]
    end
    
    subgraph "Binary Path Management"
        CurrentBinaryPath["currentBinaryPath"]
        getClaudeBinaryPath["api.getClaudeBinaryPath()"]
        setClaudeBinaryPath["api.setClaudeBinaryPath()"]
    end
    
    ClaudeVersionSelector --> listClaudeInstallations
    listClaudeInstallations --> ClaudeInstallation
    ClaudeInstallation --> SystemInstallation
    ClaudeInstallation --> CustomInstallation
    
    ClaudeInstallation --> InstallationPath
    ClaudeInstallation --> InstallationVersion
    ClaudeInstallation --> InstallationSource
    ClaudeInstallation --> InstallationType
    
    CurrentBinaryPath --> getClaudeBinaryPath
    CurrentBinaryPath --> setClaudeBinaryPath
    
    style ClaudeVersionSelector fill:#e1f5fe
    style getClaudeBinaryPath fill:#f3e5f5
```

The `ClaudeVersionSelector` component handles detection and selection of Claude Code installations with support for both system-wide and custom installations.

Sources: [src/components/ClaudeVersionSelector.tsx:52-379](), [src/components/Settings.tsx:656-668]()

## Permission System Configuration

The permission system controls which tools Claude Code can execute automatically versus requiring manual approval.

### Permission Rules Architecture

```mermaid
graph TB
    subgraph "Permission Rule Types"
        AllowRules["allowRules: PermissionRule[]"]
        DenyRules["denyRules: PermissionRule[]"]
    end
    
    subgraph "Rule Management Functions"
        addPermissionRule["addPermissionRule(type)"]
        updatePermissionRule["updatePermissionRule(type, id, value)"]
        removePermissionRule["removePermissionRule(type, id)"]
    end
    
    subgraph "Permission Rule Structure"
        RuleId["id: string"]
        RuleValue["value: string"]
        RulePattern["Pattern matching"]
    end
    
    subgraph "Settings Persistence"
        PermissionsObject["permissions: {allow: [], deny: []}"]
        ClaudeSettingsAPI["api.saveClaudeSettings()"]
    end
    
    AllowRules --> addPermissionRule
    DenyRules --> addPermissionRule
    addPermissionRule --> RuleId
    addPermissionRule --> RuleValue
    
    updatePermissionRule --> RulePattern
    removePermissionRule --> PermissionsObject
    
    PermissionsObject --> ClaudeSettingsAPI
    
    style AllowRules fill:#e8f5e8
    style DenyRules fill:#ffebee
    style ClaudeSettingsAPI fill:#f3e5f5
```

### Permission Rule Examples

| Rule Type | Pattern | Description |
|-----------|---------|-------------|
| Allow | `Bash` | Allow all bash commands |
| Allow | `Bash(npm run test:*)` | Allow npm test commands |
| Deny | `Bash(curl:*)` | Deny all curl commands |
| Deny | `FileEdit(*)` | Deny all file editing |

Sources: [src/components/Settings.tsx:257-297](), [src/components/Settings.tsx:775-881]()

## Environment Variables Configuration

The settings system provides management for environment variables passed to Claude Code execution contexts.

### Environment Variable Management

```mermaid
graph LR
    subgraph "Environment State"
        EnvVars["envVars: EnvironmentVariable[]"]
        EnvVarStructure["{ id, key, value }"]
    end
    
    subgraph "Environment Functions"
        addEnvVar["addEnvVar()"]
        updateEnvVar["updateEnvVar(id, field, value)"]
        removeEnvVar["removeEnvVar(id)"]
    end
    
    subgraph "Persistence Format"
        EnvObject["env: Record<string, string>"]
        SettingsObject["ClaudeSettings.env"]
    end
    
    EnvVars --> EnvVarStructure
    EnvVarStructure --> addEnvVar
    EnvVarStructure --> updateEnvVar
    EnvVarStructure --> removeEnvVar
    
    addEnvVar --> EnvObject
    updateEnvVar --> EnvObject
    removeEnvVar --> SettingsObject
    
    style EnvVars fill:#e1f5fe
    style EnvObject fill:#e8f5e8
```

The environment variables are filtered during save to ensure only valid key-value pairs with non-empty values are persisted.

Sources: [src/components/Settings.tsx:300-325](), [src/components/Settings.tsx:209-215]()

## MCP Server Management

The Model Context Protocol (MCP) server management system allows configuration of external MCP servers for enhanced Claude Code functionality.

### MCP Manager Architecture

```mermaid
graph TB
    subgraph "MCP Manager Components"
        MCPManager["MCPManager"]
        MCPServerList["MCPServerList"]
        MCPAddServer["MCPAddServer"]
        MCPImportExport["MCPImportExport"]
    end
    
    subgraph "MCP Server Operations"
        mcpList["api.mcpList()"]
        mcpAdd["api.mcpAdd()"]
        mcpRemove["api.mcpRemove()"]
        mcpImport["api.mcpImport()"]
    end
    
    subgraph "MCP Server Properties"
        ServerName["name: string"]
        ServerConfig["config: object"]
        ServerStatus["status: string"]
    end
    
    subgraph "Tab Management"
        ServersTab["servers"]
        AddTab["add"]
        ImportTab["import"]
    end
    
    MCPManager --> MCPServerList
    MCPManager --> MCPAddServer
    MCPManager --> MCPImportExport
    
    MCPServerList --> mcpList
    MCPAddServer --> mcpAdd
    MCPServerList --> mcpRemove
    MCPImportExport --> mcpImport
    
    mcpList --> ServerName
    mcpList --> ServerConfig
    mcpList --> ServerStatus
    
    MCPManager --> ServersTab
    MCPManager --> AddTab
    MCPManager --> ImportTab
    
    style MCPManager fill:#e1f5fe
    style mcpList fill:#f3e5f5
```

Sources: [src/components/MCPManager.tsx:27-194]()

## Checkpoint Configuration

The checkpoint system provides session state management and recovery capabilities through the `CheckpointSettings` component.

### Checkpoint Strategy Configuration

```mermaid
graph LR
    subgraph "Checkpoint Settings"
        AutoCheckpointEnabled["autoCheckpointEnabled: boolean"]
        CheckpointStrategy["checkpointStrategy: CheckpointStrategy"]
        TotalCheckpoints["totalCheckpoints: number"]
        KeepCount["keepCount: number"]
    end
    
    subgraph "Strategy Options"
        ManualStrategy["manual"]
        PerPromptStrategy["per_prompt"]
        PerToolUseStrategy["per_tool_use"]
        SmartStrategy["smart"]
    end
    
    subgraph "Checkpoint API Operations"
        getCheckpointSettings["api.getCheckpointSettings()"]
        updateCheckpointSettings["api.updateCheckpointSettings()"]
        cleanupOldCheckpoints["api.cleanupOldCheckpoints()"]
    end
    
    subgraph "Session Context"
        SessionId["sessionId: string"]
        ProjectId["projectId: string"]
        ProjectPath["projectPath: string"]
    end
    
    AutoCheckpointEnabled --> CheckpointStrategy
    CheckpointStrategy --> ManualStrategy
    CheckpointStrategy --> PerPromptStrategy
    CheckpointStrategy --> PerToolUseStrategy
    CheckpointStrategy --> SmartStrategy
    
    CheckpointStrategy --> getCheckpointSettings
    AutoCheckpointEnabled --> updateCheckpointSettings
    TotalCheckpoints --> cleanupOldCheckpoints
    
    getCheckpointSettings --> SessionId
    getCheckpointSettings --> ProjectId
    getCheckpointSettings --> ProjectPath
    
    style CheckpointStrategy fill:#e1f5fe
    style getCheckpointSettings fill:#f3e5f5
```

Sources: [src/components/CheckpointSettings.tsx:38-302]()

## Storage and Data Management

The application uses multiple storage mechanisms for different types of configuration data.

### Storage Architecture

```mermaid
graph TB
    subgraph "Storage Types"
        BrowserStorage["Browser LocalStorage"]
        TauriStorage["Tauri Settings API"]
        FileSystemStorage["File System Storage"]
        SQLiteStorage["SQLite Database"]
    end
    
    subgraph "Configuration Domains"
        ThemeSettings["Theme Preferences"]
        AppSettings["Application Settings"]
        ClaudeSettings["Claude Code Settings"]
        ProjectSettings["Project-specific Settings"]
    end
    
    subgraph "Storage Keys"
        ThemeStorageKey["THEME_STORAGE_KEY"]
        CustomColorsKey["CUSTOM_COLORS_STORAGE_KEY"]
        TabPersistenceKey["tab_persistence_enabled"]
        StartupIntroKey["startup_intro_enabled"]
    end
    
    subgraph "File Locations"
        ClaudeDir["~/.claude/"]
        SettingsJSON["settings.json"]
        ClaudeMD["CLAUDE.md"]
        ProjectDirs["project directories"]
    end
    
    ThemeSettings --> BrowserStorage
    ThemeSettings --> ThemeStorageKey
    ThemeSettings --> CustomColorsKey
    
    AppSettings --> TauriStorage
    AppSettings --> TabPersistenceKey
    AppSettings --> StartupIntroKey
    
    ClaudeSettings --> FileSystemStorage
    ClaudeSettings --> ClaudeDir
    ClaudeSettings --> SettingsJSON
    
    ProjectSettings --> FileSystemStorage
    ProjectSettings --> ClaudeMD
    ProjectSettings --> ProjectDirs
    
    style BrowserStorage fill:#e1f5fe
    style FileSystemStorage fill:#e8f5e8
    style ClaudeDir fill:#fff3e0
```

Sources: [src/contexts/ThemeContext.tsx:36-37](), [src/components/Settings.tsx:105-111]()

## Advanced Configuration

### Tauri Application Configuration

The `tauri.conf.json` file contains low-level application configuration including security policies, window settings, and build configuration.

| Configuration Section | Purpose |
|----------------------|---------|
| `app.windows` | Window appearance and behavior |
| `app.security.csp` | Content Security Policy |
| `plugins.fs` | File system access permissions |
| `plugins.shell` | Shell command permissions |
| `bundle` | Application packaging settings |

### File System Permissions

The Tauri configuration grants specific file system permissions:

```json
"fs": {
  "scope": ["$HOME/**"],
  "allow": [
    "readFile", "writeFile", "readDir", 
    "copyFile", "createDir", "removeDir",
    "removeFile", "renameFile", "exists"
  ]
}
```

Sources: [src-tauri/tauri.conf.json:38-53]()

## System Prompt Configuration

The `MarkdownEditor` component provides editing capabilities for the CLAUDE.md system prompt file.

### Markdown Editor Features

```mermaid
graph LR
    subgraph "Editor State"
        Content["content: string"]
        OriginalContent["originalContent: string"]
        HasChanges["hasChanges: boolean"]
        Loading["loading: boolean"]
        Saving["saving: boolean"]
    end
    
    subgraph "API Operations"
        GetSystemPrompt["api.getSystemPrompt()"]
        SaveSystemPrompt["api.saveSystemPrompt()"]
    end
    
    subgraph "Editor Component"
        MDEditor["@uiw/react-md-editor"]
        SaveButton["Save Button"]
        ToastNotification["Toast Notification"]
    end
    
    Content --> HasChanges
    OriginalContent --> HasChanges
    HasChanges --> SaveButton
    
    Content --> GetSystemPrompt
    Content --> SaveSystemPrompt
    
    MDEditor --> Content
    SaveButton --> SaveSystemPrompt
    SaveSystemPrompt --> ToastNotification
    
    style Content fill:#e1f5fe
    style GetSystemPrompt fill:#f3e5f5
    style MDEditor fill:#e8f5e8
```

Sources: [src/components/MarkdownEditor.tsx:27-153]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bun.lock](bun.lock)
- [package.json](package.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)

</details>



This document provides guidance for developers working on the opcode codebase itself, including development environment setup, build system architecture, and contributor workflows. For application configuration and user settings, see [Configuration and Settings](#7). For CI/CD and release processes, see [CI/CD and Release Process](#8.2).

## Development Environment Architecture

The opcode application uses a dual-language architecture with separate but coordinated build systems for the frontend and backend components.

### Development Stack Overview

```mermaid
graph TB
    subgraph "Development Environment"
        DevMachine["Developer Machine"]
        NodeJS["Node.js Runtime"]
        RustToolchain["Rust Toolchain"]
        TauriCLI["Tauri CLI"]
    end
    
    subgraph "Frontend Development"
        PackageJSON["package.json"]
        ViteConfig["Vite Config"]
        TSConfig["TypeScript Config"]
        TailwindConfig["Tailwind Config"]
        ReactApp["React Application"]
    end
    
    subgraph "Backend Development"
        CargoToml["Cargo.toml"]
        CargoLock["Cargo.lock"]
        RustSrc["Rust Source Code"]
        TauriBuild["tauri-build"]
    end
    
    subgraph "Build Outputs"
        WebBundle["Web Bundle"]
        NativeBinary["Native Binary"]
        DesktopApp["Desktop Application"]
    end
    
    DevMachine --> NodeJS
    DevMachine --> RustToolchain
    NodeJS --> TauriCLI
    
    NodeJS --> PackageJSON
    PackageJSON --> ViteConfig
    PackageJSON --> ReactApp
    
    RustToolchain --> CargoToml
    CargoToml --> RustSrc
    CargoToml --> TauriBuild
    
    ReactApp --> WebBundle
    RustSrc --> NativeBinary
    WebBundle --> DesktopApp
    NativeBinary --> DesktopApp
```

**Sources:** [package.json:1-74](), [src-tauri/Cargo.toml:1-73]()

### Key Development Commands

The development workflow is coordinated through npm scripts that manage both frontend and backend build processes:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `npm run dev` | Start development server | Runs `vite` dev server |
| `npm run build` | Production build | Runs `tsc && vite build` |
| `npm run tauri` | Tauri CLI commands | Delegates to `tauri` CLI |
| `npm run build:dmg` | macOS DMG build | Runs `tauri build --bundles dmg` |
| `npm run check` | Type checking | Runs `tsc --noEmit && cd src-tauri && cargo check` |

**Sources:** [package.json:7-13]()

## Build System Architecture

The build system coordinates TypeScript compilation, React bundling, and Rust compilation into a unified desktop application.

### Build Pipeline Flow

```mermaid
graph LR
    subgraph "Frontend Pipeline"
        TSSource["TypeScript Source"]
        TSCompiler["tsc"]
        ReactComponents["React Components"]
        ViteBundler["Vite Bundler"]
        WebAssets["Web Assets"]
    end
    
    subgraph "Backend Pipeline"
        RustSource["Rust Source"]
        CargoCheck["cargo check"]
        CargoBuild["cargo build"]
        TauriCore["Tauri Core"]
        NativeBinary["Native Binary"]
    end
    
    subgraph "Integration"
        TauriBuildSystem["tauri-build"]
        BundleProcess["Bundle Process"]
        DesktopApp["Desktop App"]
    end
    
    TSSource --> TSCompiler
    ReactComponents --> ViteBundler
    TSCompiler --> WebAssets
    ViteBundler --> WebAssets
    
    RustSource --> CargoCheck
    RustSource --> CargoBuild
    CargoBuild --> TauriCore
    TauriCore --> NativeBinary
    
    WebAssets --> TauriBuildSystem
    NativeBinary --> TauriBuildSystem
    TauriBuildSystem --> BundleProcess
    BundleProcess --> DesktopApp
```

**Sources:** [package.json:9-13](), [src-tauri/Cargo.toml:19-20]()

### Development Dependencies

The project uses distinct dependency management for frontend and backend components:

#### Frontend Dependencies

Key development frameworks and tools:

```mermaid
graph TB
    subgraph "Core Framework"
        React["react^18.3.1"]
        ReactDOM["react-dom^18.3.1"]
        TypeScript["typescript~5.6.2"]
    end
    
    subgraph "Build Tools"
        Vite["vite^6.0.3"]
        ViteReact["@vitejs/plugin-react^4.3.4"]
        TauriCLI["@tauri-apps/cli^2.7.1"]
    end
    
    subgraph "UI Framework"
        TailwindCSS["tailwindcss^4.1.8"]
        TailwindVite["@tailwindcss/vite^4.1.8"]
        RadixUI["@radix-ui/*"]
    end
    
    subgraph "Tauri Integration"
        TauriAPI["@tauri-apps/api^2.1.1"]
        TauriPlugins["@tauri-apps/plugin-*"]
    end
    
    React --> Vite
    TypeScript --> Vite
    TailwindCSS --> TailwindVite
    TauriAPI --> TauriPlugins
```

**Sources:** [package.json:15-58](), [package.json:59-69]()

#### Backend Dependencies

Core Rust dependencies for the Tauri backend:

```mermaid
graph TB
    subgraph "Tauri Framework"
        TauriCore["tauri^2"]
        TauriPluginShell["tauri-plugin-shell^2"]
        TauriPluginDialog["tauri-plugin-dialog^2"]
        TauriPluginFS["tauri-plugin-fs^2"]
    end
    
    subgraph "Data Management"
        Rusqlite["rusqlite^0.32"]
        Serde["serde^1"]
        SerdeJSON["serde_json^1"]
    end
    
    subgraph "System Integration"
        Tokio["tokio^1"]
        Reqwest["reqwest^0.12"]
        Dirs["dirs^5"]
    end
    
    subgraph "Utilities"
        Anyhow["anyhow^1"]
        Chrono["chrono^0.4"]
        Regex["regex^1"]
    end
    
    TauriCore --> TauriPluginShell
    TauriCore --> TauriPluginDialog
    Serde --> SerdeJSON
    Tokio --> Reqwest
```

**Sources:** [src-tauri/Cargo.toml:22-56]()

## Development Workflow

### Project Structure

The codebase follows Tauri's conventional project structure:

```
opcode/
├── package.json           # Frontend dependencies and scripts
├── src/                   # React/TypeScript frontend source
├── src-tauri/
│   ├── Cargo.toml         # Rust dependencies and metadata
│   ├── Cargo.lock         # Dependency lockfile
│   ├── src/               # Rust backend source
│   └── build.rs           # Build script
└── dist/                  # Build output directory
```

### Library Configuration

The Rust backend is configured as a hybrid library/binary:

```toml
[lib]
name = "opcode_lib"
crate-type = ["lib", "cdylib", "staticlib"]

[[bin]]
name = "opcode"
path = "src/main.rs"
```

This configuration enables both library usage and standalone binary compilation.

**Sources:** [src-tauri/Cargo.toml:15-17](), [src-tauri/Cargo.toml:11-13]()

### Platform-Specific Configuration

The build system includes platform-specific optimizations and dependencies:

#### macOS-Specific Features

```toml
[target.'cfg(target_os = "macos")'.dependencies]
tauri = { version = "2", features = ["macos-private-api"] }
window-vibrancy = "0.5"
cocoa = "0.26"
objc = "0.2"
```

#### Release Optimization

```toml
[profile.release]
strip = true
opt-level = "z"
lto = true
codegen-units = 1
```

**Sources:** [src-tauri/Cargo.toml:58-62](), [src-tauri/Cargo.toml:68-72]()

### Development Server

The development workflow uses Vite's development server with hot module replacement for the frontend, while the Tauri development server handles backend compilation and native app launching.

Development commands coordinate between the npm and cargo ecosystems:
- Frontend changes trigger Vite hot reload
- Backend changes trigger Rust recompilation
- The `check` script validates both TypeScript and Rust code without building

**Sources:** [package.json:8](), [package.json:13]()

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bun.lock](bun.lock)
- [package.json](package.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/contexts/ThemeContext.tsx](src/contexts/ThemeContext.tsx)

</details>



This document covers the build system architecture, dependency management, and compilation process for the opcode application. It details how the dual-stack Tauri application (React frontend + Rust backend) is built, packaged, and distributed across multiple platforms.

For information about the CI/CD pipeline and automated builds, see [CI/CD and Release Process](#8.2). For details about the development environment setup, see [Getting Started](#2).

## Architecture Overview

The opcode application uses a hybrid build system that combines web technologies with native Rust compilation through the Tauri framework. The build process coordinates between three main components:

**Build System Architecture**
```mermaid
graph TB
    subgraph "Frontend Build"
        Bun["bun (Package Manager)"]
        Vite["Vite (Build Tool)"]
        TW["Tailwind CSS"]
        TS["TypeScript Compiler"]
    end
    
    subgraph "Backend Build" 
        Cargo["cargo (Rust Build)"]
        TauriBuild["tauri-build"]
        RustCompiler["rustc"]
    end
    
    subgraph "Integration Layer"
        TauriCLI["@tauri-apps/cli"]
        TauriConf["tauri.conf.json"]
        TauriCore["Tauri Core"]
    end
    
    subgraph "Output Artifacts"
        WebDist["dist/ (Frontend)"]
        RustBinary["opcode binary"]
        Bundles["Platform Bundles"]
    end
    
    Bun --> Vite
    Vite --> TW
    Vite --> TS
    Vite --> WebDist
    
    Cargo --> TauriBuild
    Cargo --> RustCompiler
    RustCompiler --> RustBinary
    
    TauriCLI --> TauriConf
    TauriConf --> TauriCore
    TauriCore --> WebDist
    TauriCore --> RustBinary
    TauriCore --> Bundles
```

Sources: [package.json:1-75](), [src-tauri/Cargo.toml:1-73](), [src-tauri/tauri.conf.json:1-104]()

## Frontend Dependencies and Build System

The frontend uses Bun as the package manager and Vite as the build tool, with TypeScript and React as the primary technologies.

### Core Frontend Dependencies

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| Framework | `react` | ^18.3.1 | UI framework |
| Framework | `react-dom` | ^18.3.1 | DOM rendering |
| Build Tool | `vite` | ^6.0.3 | Development server and bundler |
| Styling | `tailwindcss` | ^4.1.8 | CSS framework |
| State Management | `zustand` | ^5.0.6 | Client state management |
| UI Components | `@radix-ui/*` | Various | Accessible UI primitives |
| Tauri Integration | `@tauri-apps/api` | ^2.1.1 | Tauri frontend APIs |

### Build Scripts Configuration

The frontend build process is defined in `package.json` with the following key scripts:

```json
{
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build", 
    "tauri": "tauri",
    "build:dmg": "tauri build --bundles dmg"
  }
}
```

**Frontend Build Process**
```mermaid
graph LR
    Dev["bun run dev"] --> ViteDev["Vite Dev Server"]
    Build["bun run build"] --> TSC["TypeScript Check"]
    TSC --> ViteBuild["Vite Build"]
    ViteBuild --> DistOutput["dist/ output"]
    
    TauriDev["bun run tauri dev"] --> TauriDevMode["Development Mode"]
    TauriBuild["bun run tauri build"] --> ProductionBuild["Production Bundle"]
```

Sources: [package.json:7-13](), [src-tauri/tauri.conf.json:6-10]()

## Backend Dependencies and Rust Build System

The Rust backend uses Cargo for dependency management and compilation, with Tauri-specific build dependencies.

### Core Backend Dependencies

The backend dependencies are categorized into several functional groups:

**Tauri Framework Dependencies:**
- `tauri` (v2): Core Tauri runtime with macOS private API support
- `tauri-plugin-*`: Various Tauri plugins for system integration
- `tauri-build` (v2): Build-time code generation

**System Integration:**
- `rusqlite` (v0.32): SQLite database with bundled driver
- `reqwest` (v0.12): HTTP client with TLS support  
- `tokio` (v1): Async runtime with full feature set

**Utility Libraries:**
- `serde` and `serde_json` (v1): Serialization framework
- `chrono` (v0.4): Date/time handling
- `anyhow` (v1): Error handling
- `uuid` (v1.6): UUID generation

### Cargo Build Configuration

The Rust build process is configured in `src-tauri/Cargo.toml` with specific optimization settings:

```toml
[profile.release]
strip = true
opt-level = "z"
lto = true
codegen-units = 1
```

**Backend Build Targets**
```mermaid
graph TB
    CargoCheck["cargo check"] --> StaticAnalysis["Static Analysis"]
    CargoBuild["cargo build"] --> DebugBinary["Debug Binary"]
    CargoRelease["cargo build --release"] --> OptimizedBinary["Optimized Binary"]
    
    TauriBuildDeps["tauri-build"] --> CodeGen["Build Script Execution"]
    CodeGen --> RustCompilation["Rust Compilation"]
    RustCompilation --> OpcodeBinary["opcode executable"]
```

Sources: [src-tauri/Cargo.toml:19-73](), [src-tauri/Cargo.toml:68-72]()

## Tauri Integration and Configuration

Tauri serves as the integration layer between the frontend and backend, configured through `tauri.conf.json`.

### Application Configuration

Key configuration sections in `tauri.conf.json`:

**Build Configuration:**
```json
{
  "build": {
    "beforeDevCommand": "bun run dev",
    "devUrl": "http://localhost:1420", 
    "beforeBuildCommand": "bun run build",
    "frontendDist": "../dist"
  }
}
```

**Security and Permissions:**
```json
{
  "security": {
    "csp": "default-src 'self'; img-src 'self' asset: https://asset.localhost blob: data:; ..."
  },
  "plugins": {
    "fs": {
      "scope": ["$HOME/**"],
      "allow": ["readFile", "writeFile", "readDir", ...]
    }
  }
}
```

**Tauri Integration Flow**
```mermaid
graph LR
    subgraph "Development Mode"
        BunDev["bun run dev"] --> ViteServer["Vite Dev Server :1420"]
        TauriDev["tauri dev"] --> TauriDevProcess["Tauri Dev Process"]
        ViteServer --> TauriDevProcess
    end
    
    subgraph "Production Build"
        BunBuild["bun run build"] --> DistFolder["../dist"]
        TauriBuild["tauri build"] --> TauriProd["Tauri Production"]
        DistFolder --> TauriProd
        TauriProd --> PlatformBundles["Platform-specific bundles"]
    end
```

Sources: [src-tauri/tauri.conf.json:6-11](), [src-tauri/tauri.conf.json:27-56]()

## Platform-Specific Build Targets

The application supports multiple distribution formats across different platforms:

### Bundle Configuration

```json
{
  "bundle": {
    "targets": ["deb", "rpm", "appimage", "app", "dmg"],
    "linux": {
      "deb": {
        "depends": ["libwebkit2gtk-4.1-0", "libgtk-3-0"]
      }
    },
    "macOS": {
      "minimumSystemVersion": "10.15"
    }
  }
}
```

**Platform Build Matrix**
```mermaid
graph TB
    TauriBuild["tauri build"] --> LinuxBuilds["Linux Builds"]
    TauriBuild --> MacOSBuilds["macOS Builds"] 
    TauriBuild --> WindowsBuilds["Windows Builds"]
    
    LinuxBuilds --> DebPackage["DEB Package"]
    LinuxBuilds --> RpmPackage["RPM Package"] 
    LinuxBuilds --> AppImagePackage["AppImage"]
    
    MacOSBuilds --> AppBundle["APP Bundle"]
    MacOSBuilds --> DmgInstaller["DMG Installer"]
    
    WindowsBuilds --> MsiInstaller["MSI Installer"]
    WindowsBuilds --> NsisInstaller["NSIS Installer"]
```

Sources: [src-tauri/tauri.conf.json:58-102]()

## Development Workflow

The development workflow integrates both frontend and backend development through Tauri's development server:

**Development Commands**
```mermaid
graph LR
    DevStart["bun run dev"] --> ViteDevServer["Vite Development Server"]
    TauriDevStart["bun run tauri dev"] --> HotReload["Hot Reload Environment"]
    
    ViteDevServer --> ReactHMR["React Hot Module Replacement"]
    HotReload --> RustWatch["Rust File Watching"]
    HotReload --> WebViewReload["WebView Automatic Reload"]
    
    TypeCheck["bun run check"] --> TSValidation["TypeScript Validation"]
    TypeCheck --> CargoCheck["cargo check"]
```

### Development Dependencies

Development-specific dependencies include:

- `@tauri-apps/cli` (^2.7.1): Tauri development CLI
- `@vitejs/plugin-react` (^4.3.4): Vite React integration
- `typescript` (~5.6.2): TypeScript compiler
- `sharp` (^0.34.2): Image processing for development

Sources: [package.json:59-69](), [package.json:13]()

## Production Build Process

The production build process creates optimized, distributable application bundles:

**Production Build Flow**
```mermaid
graph TB
    ProductionStart["Production Build Start"] --> FrontendBuild["Frontend Build Process"]
    ProductionStart --> BackendBuild["Backend Build Process"]
    
    FrontendBuild --> TypescriptCompile["tsc (Type Check)"]
    TypescriptCompile --> ViteBuildProd["vite build"]
    ViteBuildProd --> DistOutput["dist/ Output"]
    
    BackendBuild --> CargoRelease["cargo build --release"]
    CargoRelease --> RustOptimization["Rust Optimizations"]
    RustOptimization --> OpcodeBinary["opcode Binary"]
    
    DistOutput --> TauriBundle["tauri build"]
    OpcodeBinary --> TauriBundle
    TauriBundle --> PlatformPackages["Platform Packages"]
    
    PlatformPackages --> DebPackageOut["DEB (Linux)"]
    PlatformPackages --> DmgPackageOut["DMG (macOS)"] 
    PlatformPackages --> AppImageOut["AppImage (Linux)"]
```

### Build Optimizations

The production build applies several optimizations:

**Rust Optimizations:**
- Size optimization (`opt-level = "z"`)
- Link-time optimization (`lto = true`)
- Symbol stripping (`strip = true`)
- Single codegen unit for better optimization

**Frontend Optimizations:**
- TypeScript compilation and type checking
- Vite production bundling with tree-shaking
- Tailwind CSS purging of unused styles

Sources: [src-tauri/Cargo.toml:68-72](), [package.json:9]()

## Dependency Lock Files and Version Management

The project uses lock files to ensure reproducible builds across environments:

- `bun.lock`: Locks frontend dependencies with exact versions
- `src-tauri/Cargo.lock`: Locks Rust dependencies and their transitive dependencies

### Trusted Dependencies

The frontend build process includes trusted dependencies for native modules:

```json
{
  "trustedDependencies": [
    "@parcel/watcher",
    "@tailwindcss/oxide"
  ]
}
```

These packages are allowed to run installation scripts and contain native binaries required for file watching and CSS processing.

Sources: [package.json:70-73](), [bun.lock:1-67](), [src-tauri/Cargo.lock:1-15]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-linux.yml](.github/workflows/build-linux.yml)
- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [cc_agents/README.md](cc_agents/README.md)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)

</details>



This document describes the continuous integration, continuous deployment, and release management system for the opcode application. It covers the automated build pipelines, platform-specific build processes, code signing, artifact management, and release distribution.

For information about the build system dependencies and development workflow, see [Build System and Dependencies](#8.1).

## Overview

The opcode CI/CD system is built on GitHub Actions and supports automated builds for macOS (universal binaries) and Linux (x86_64). The system handles code signing, notarization, and artifact distribution through GitHub Releases.

### CI/CD Pipeline Architecture

```mermaid
graph TD
    subgraph "Triggers"
        TagPush["Tag Push (v*)"]
        ManualDispatch["Manual Workflow Dispatch"]
    end
    
    subgraph "Build Stage"
        ReleaseWorkflow["release.yml"]
        MacOSBuild["build-macos.yml"]
        LinuxBuild["build-linux.yml"]
    end
    
    subgraph "Platform Builds"
        MacOSIntel["macOS Intel (x86_64)"]
        MacOSArm["macOS Apple Silicon (aarch64)"]
        LinuxX64["Linux x86_64"]
        UniversalBinary["Universal macOS Binary"]
    end
    
    subgraph "Artifacts"
        DMG["opcode.dmg"]
        AppBundle["opcode.app.zip"]
        DebPackage["opcode.deb"]
        AppImage["opcode.AppImage"]
        SourceArchives["Source .tar.gz/.zip"]
        Checksums["SHA256 checksums"]
    end
    
    subgraph "Release"
        GitHubRelease["GitHub Release (Draft)"]
    end
    
    TagPush --> ReleaseWorkflow
    ManualDispatch --> ReleaseWorkflow
    ReleaseWorkflow --> MacOSBuild
    ReleaseWorkflow --> LinuxBuild
    
    MacOSBuild --> MacOSIntel
    MacOSBuild --> MacOSArm
    MacOSIntel --> UniversalBinary
    MacOSArm --> UniversalBinary
    
    LinuxBuild --> LinuxX64
    
    UniversalBinary --> DMG
    UniversalBinary --> AppBundle
    LinuxX64 --> DebPackage
    LinuxX64 --> AppImage
    
    DMG --> GitHubRelease
    AppBundle --> GitHubRelease
    DebPackage --> GitHubRelease
    AppImage --> GitHubRelease
    SourceArchives --> GitHubRelease
    Checksums --> GitHubRelease
```

**Sources:** [.github/workflows/release.yml:1-121](), [.github/workflows/build-macos.yml:1-295](), [.github/workflows/build-linux.yml:1-62]()

## Platform Build Pipelines

### macOS Build Pipeline

The macOS build process creates universal binaries supporting both Intel and Apple Silicon architectures through a multi-stage pipeline.

```mermaid
graph TD
    subgraph "Architecture Builds"
        MacOS13["macos-13 (Intel)"]
        MacOS14["macos-14 (Apple Silicon)"]
    end
    
    subgraph "Build Steps"
        RustSetup["Setup Rust Toolchain"]
        BunSetup["Setup Bun Package Manager"]
        CertImport["Import Apple Certificates"]
        TauriBuild["bun run tauri build"]
    end
    
    subgraph "Universal Binary Creation"
        DownloadArtifacts["Download Architecture Artifacts"]
        LipoCombine["lipo -create Universal Binary"]
        CodeSign["codesign with Apple Identity"]
        CreateDMG["hdiutil create DMG"]
        Notarize["xcrun notarytool submit"]
        Staple["xcrun stapler staple"]
    end
    
    subgraph "Artifacts"
        UniversalApp["opcode.app (Universal)"]
        SignedDMG["Signed & Notarized DMG"]
        AppZip["opcode.app.zip"]
    end
    
    MacOS13 --> RustSetup
    MacOS14 --> RustSetup
    RustSetup --> BunSetup
    BunSetup --> CertImport
    CertImport --> TauriBuild
    
    TauriBuild --> DownloadArtifacts
    DownloadArtifacts --> LipoCombine
    LipoCombine --> CodeSign
    CodeSign --> CreateDMG
    CreateDMG --> Notarize
    Notarize --> Staple
    
    Staple --> UniversalApp
    Staple --> SignedDMG
    UniversalApp --> AppZip
```

**Key Build Commands:**
- `lipo -create -output` - Creates universal binary from Intel and ARM64 binaries
- `codesign --sign` - Signs app bundle with Apple Developer ID
- `hdiutil create` - Creates DMG installer package
- `xcrun notarytool submit` - Submits for Apple notarization

**Sources:** [.github/workflows/build-macos.yml:36-101](), [.github/workflows/build-macos.yml:169-294]()

### Linux Build Pipeline

The Linux build process targets x86_64 and creates both .deb packages and AppImage distributables.

```mermaid
graph TD
    subgraph "Ubuntu Latest Runner"
        SystemDeps["Install System Dependencies"]
        RustSetup["Setup Rust Toolchain"]
        BunSetup["Setup Bun Package Manager"]
        TauriBuild["bun run tauri build --target x86_64-unknown-linux-gnu"]
    end
    
    subgraph "System Dependencies"
        WebKit["libwebkit2gtk-4.1-dev"]
        GTK["libgtk-3-dev"]
        SSL["libssl-dev"]
        AppIndicator["libayatana-appindicator3-dev"]
        RSVG["librsvg2-dev"]
    end
    
    subgraph "Build Outputs"
        DebBundle["src-tauri/target/.../bundle/deb/*.deb"]
        AppImageBundle["src-tauri/target/.../bundle/appimage/*.AppImage"]
        Checksums["SHA256 checksums"]
    end
    
    SystemDeps --> WebKit
    SystemDeps --> GTK
    SystemDeps --> SSL
    SystemDeps --> AppIndicator
    SystemDeps --> RSVG
    
    SystemDeps --> RustSetup
    RustSetup --> BunSetup
    BunSetup --> TauriBuild
    
    TauriBuild --> DebBundle
    TauriBuild --> AppImageBundle
    DebBundle --> Checksums
    AppImageBundle --> Checksums
```

**Sources:** [.github/workflows/build-linux.yml:17-61]()

## Release Process

### Version Management and Triggering

The release process supports both automated and manual triggering:

```mermaid
graph LR
    subgraph "Release Triggers"
        GitTag["Git Tag Push (v*)"]
        ManualTrigger["Manual Workflow Dispatch"]
    end
    
    subgraph "Version Determination"
        ExtractFromTag["Extract from GITHUB_REF"]
        ExtractFromInput["Extract from inputs.version"]
        VersionOutput["steps.version.outputs.version"]
    end
    
    subgraph "Build Coordination"
        LinuxJob["build-linux job"]
        MacOSJob["build-macos job"]
        WaitForCompletion["needs: [build-linux, build-macos]"]
    end
    
    subgraph "Release Creation"
        DownloadArtifacts["Download all artifacts"]
        PrepareAssets["Prepare release assets"]
        CreateRelease["softprops/action-gh-release"]
    end
    
    GitTag --> ExtractFromTag
    ManualTrigger --> ExtractFromInput
    ExtractFromTag --> VersionOutput
    ExtractFromInput --> VersionOutput
    
    VersionOutput --> LinuxJob
    VersionOutput --> MacOSJob
    LinuxJob --> WaitForCompletion
    MacOSJob --> WaitForCompletion
    
    WaitForCompletion --> DownloadArtifacts
    DownloadArtifacts --> PrepareAssets
    PrepareAssets --> CreateRelease
```

**Sources:** [.github/workflows/release.yml:37-46](), [.github/workflows/release.yml:29-32]()

### Artifact Processing and Release Asset Creation

```mermaid
graph TD
    subgraph "Artifact Download"
        DownloadAction["actions/download-artifact@v4"]
        ArtifactsPath["path: artifacts"]
    end
    
    subgraph "Asset Preparation"
        LinuxAssets["Linux: .deb, .AppImage"]
        MacOSAssets["macOS: .dmg, .app.zip"]
        SourceArchives["git archive: .tar.gz, .zip"]
        GenerateChecksums["sha256sum for all files"]
    end
    
    subgraph "Release Creation"
        SoftpropsAction["softprops/action-gh-release@v1"]
        DraftRelease["draft: true"]
        AutoNotes["generate_release_notes: true"]
        ReleaseBody["Custom release body template"]
    end
    
    DownloadAction --> ArtifactsPath
    ArtifactsPath --> LinuxAssets
    ArtifactsPath --> MacOSAssets
    LinuxAssets --> SourceArchives
    MacOSAssets --> SourceArchives
    SourceArchives --> GenerateChecksums
    
    GenerateChecksums --> SoftpropsAction
    SoftpropsAction --> DraftRelease
    SoftpropsAction --> AutoNotes
    SoftpropsAction --> ReleaseBody
```

**Sources:** [.github/workflows/release.yml:48-88](), [.github/workflows/release.yml:90-121]()

## Code Signing and Security

### Apple Code Signing Workflow

The macOS build pipeline implements comprehensive Apple code signing and notarization:

```mermaid
graph TD
    subgraph "Certificate Management"
        AppleCert["APPLE_CERTIFICATE (base64)"]
        CertPassword["APPLE_CERTIFICATE_PASSWORD"]
        KeychainPassword["KEYCHAIN_PASSWORD"]
        SigningIdentity["APPLE_SIGNING_IDENTITY"]
    end
    
    subgraph "Keychain Setup"
        DecodeCert["base64 --decode certificate"]
        CreateKeychain["security create-keychain"]
        ImportCert["security import certificate"]
        SetPartitionList["security set-key-partition-list"]
    end
    
    subgraph "Signing Process"
        SignApp["codesign app bundle"]
        SignDMG["codesign DMG"]
        RuntimeFlags["--options runtime"]
        TimestampFlag["--timestamp"]
        Entitlements["--entitlements src-tauri/entitlements.plist"]
    end
    
    subgraph "Notarization"
        StoreCredentials["xcrun notarytool store-credentials"]
        SubmitNotarization["xcrun notarytool submit --wait"]
        StapleNotarization["xcrun stapler staple"]
        VerifyDMG["spctl -a -t open"]
    end
    
    AppleCert --> DecodeCert
    CertPassword --> ImportCert
    KeychainPassword --> CreateKeychain
    
    DecodeCert --> CreateKeychain
    CreateKeychain --> ImportCert
    ImportCert --> SetPartitionList
    
    SetPartitionList --> SignApp
    SignApp --> SignDMG
    RuntimeFlags --> SignApp
    TimestampFlag --> SignApp
    Entitlements --> SignApp
    
    SignDMG --> StoreCredentials
    StoreCredentials --> SubmitNotarization
    SubmitNotarization --> StapleNotarization
    StapleNotarization --> VerifyDMG
```

**Sources:** [.github/workflows/build-macos.yml:66-87](), [.github/workflows/build-macos.yml:214-263]()

## Artifact Management

### Artifact Upload and Download Strategy

The CI/CD system uses a coordinated artifact management strategy across multiple jobs:

```mermaid
graph TD
    subgraph "Build Jobs"
        MacOSIntelBuild["macos-x86_64 build"]
        MacOSArmBuild["macos-aarch64 build"]
        LinuxBuild["linux-x86_64 build"]
    end
    
    subgraph "Artifact Upload"
        MacOSIntelArtifact["macos-x86_64 artifact"]
        MacOSArmArtifact["macos-aarch64 artifact"]
        LinuxArtifact["linux-x86_64 artifact"]
        UniversalArtifact["macos-universal artifact"]
    end
    
    subgraph "Universal Binary Job"
        DownloadArchArtifacts["Download arch-specific artifacts"]
        CreateUniversal["Create universal binary"]
        UploadUniversal["Upload universal artifact"]
    end
    
    subgraph "Release Job"
        DownloadAllArtifacts["Download all artifacts"]
        PrepareReleaseAssets["Prepare release assets"]
        CreateGitHubRelease["Create GitHub release"]
    end
    
    MacOSIntelBuild --> MacOSIntelArtifact
    MacOSArmBuild --> MacOSArmArtifact
    LinuxBuild --> LinuxArtifact
    
    MacOSIntelArtifact --> DownloadArchArtifacts
    MacOSArmArtifact --> DownloadArchArtifacts
    DownloadArchArtifacts --> CreateUniversal
    CreateUniversal --> UploadUniversal
    UploadUniversal --> UniversalArtifact
    
    UniversalArtifact --> DownloadAllArtifacts
    LinuxArtifact --> DownloadAllArtifacts
    DownloadAllArtifacts --> PrepareReleaseAssets
    PrepareReleaseAssets --> CreateGitHubRelease
```

**Key Configuration:**
- **Retention**: Intermediate artifacts have `retention-days: 1`
- **Naming**: Consistent naming pattern `{platform}-{arch}`
- **Paths**: Platform-specific bundle paths in `src-tauri/target/`

**Sources:** [.github/workflows/build-macos.yml:94-101](), [.github/workflows/build-linux.yml:57-61](), [.github/workflows/release.yml:48-52]()

## Build Dependencies and Tools

### Required Tools and Versions

| Tool | Usage | Configuration |
|------|-------|---------------|
| `dtolnay/rust-toolchain@stable` | Rust compilation | Cross-platform stable toolchain |
| `oven-sh/setup-bun@v2` | Package management | Frontend dependency management |
| `Swatinem/rust-cache@v2` | Build caching | Workspace: `src-tauri` |
| `actions/upload-artifact@v4` | Artifact storage | Platform-specific artifacts |
| `softprops/action-gh-release@v1` | Release creation | Draft releases with auto-notes |

### Platform-Specific Dependencies

**macOS Requirements:**
- Xcode Command Line Tools (automatic)
- Apple Developer certificates (secrets)
- Keychain management for signing

**Linux Requirements:**
- `libwebkit2gtk-4.1-dev` - WebView backend
- `libgtk-3-dev` - GTK windowing
- `libssl-dev` - TLS support
- `libayatana-appindicator3-dev` - System tray
- `librsvg2-dev` - SVG rendering

**Sources:** [.github/workflows/build-linux.yml:17-26](), [.github/workflows/build-macos.yml:52-63](), [src-tauri/Cargo.toml:19-32]()

---

# Page: Analytics and Error Tracking

# Analytics and Error Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.html](index.html)
- [src/components/NFOCredits.tsx](src/components/NFOCredits.tsx)
- [src/lib/analytics/consent.ts](src/lib/analytics/consent.ts)
- [src/lib/analytics/events.ts](src/lib/analytics/events.ts)
- [src/lib/analytics/index.ts](src/lib/analytics/index.ts)
- [src/lib/analytics/types.ts](src/lib/analytics/types.ts)
- [src/main.tsx](src/main.tsx)

</details>



This document covers the analytics and error tracking infrastructure in opcode, including PostHog integration, consent management, performance monitoring, and privacy-preserving data collection. The system provides comprehensive telemetry for understanding user behavior, identifying issues, and improving application performance.

For general application monitoring and performance optimization, see [Usage Analytics and Monitoring](#4.4). For UI error handling and user experience considerations, see [User Interface](#5).

## Architecture Overview

The analytics system is built around a centralized `AnalyticsService` singleton that manages PostHog integration, consent handling, and event queuing. The system implements privacy-first principles with comprehensive data sanitization and user consent controls.

### Analytics System Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        App["App Component"]
        ErrorBoundary["ErrorBoundary Component"]
        AnalyticsErrorBoundary["AnalyticsErrorBoundary Component"]
        NFOCredits["NFOCredits Component"]
    end
    
    subgraph "Analytics Core"
        AnalyticsService["AnalyticsService Singleton"]
        ConsentManager["ConsentManager Singleton"]
        ResourceMonitor["ResourceMonitor Instance"]
        PerformanceTracker["PerformanceTracker Static Class"]
    end
    
    subgraph "Event Processing"
        EventQueue["eventQueue Array"]
        Sanitizers["sanitizers Object"]
        EventBuilders["eventBuilders Object"]
    end
    
    subgraph "Storage Layer"
        LocalStorage["localStorage"]
        PostHogProvider["PostHogProvider Component"]
        PostHogJS["posthog-js"]
    end
    
    subgraph "External Services"
        PostHogAPI["PostHog API"]
    end
    
    App --> ErrorBoundary
    ErrorBoundary --> AnalyticsErrorBoundary
    AnalyticsErrorBoundary --> AnalyticsService
    
    AnalyticsService --> ConsentManager
    AnalyticsService --> EventQueue
    AnalyticsService --> Sanitizers
    
    ConsentManager --> LocalStorage
    AnalyticsService --> PostHogJS
    PostHogProvider --> PostHogJS
    PostHogJS --> PostHogAPI
    
    ResourceMonitor --> AnalyticsService
    PerformanceTracker --> AnalyticsService
    
    EventBuilders --> EventQueue
    Sanitizers --> EventQueue
```

Sources: [src/main.tsx:1-64](), [src/lib/analytics/index.ts:16-44](), [src/lib/analytics/consent.ts:5-16]()

### Event Flow Architecture

```mermaid
sequenceDiagram
    participant UI as "UI Components"
    participant AS as "AnalyticsService"
    participant CM as "ConsentManager"
    participant EQ as "eventQueue"
    participant S as "sanitizers"
    participant PH as "posthog"
    participant API as "PostHog API"
    
    Note over UI,API: Event Tracking Flow
    
    UI->>AS: track(eventName, properties)
    AS->>CM: isEnabled()
    CM-->>AS: boolean
    
    alt Analytics Enabled
        AS->>S: sanitizeProperties(properties)
        S-->>AS: sanitizedProperties
        AS->>EQ: push(event)
        AS->>PH: capture(event, properties)
        PH->>API: HTTP Request
    else Analytics Disabled
        AS-->>UI: Early return
    end
    
    Note over AS,EQ: Periodic Flush
    loop Every 5 seconds
        AS->>EQ: flushEvents()
        EQ->>PH: batch capture
    end
```

Sources: [src/lib/analytics/index.ts:140-172](), [src/lib/analytics/index.ts:225-249]()

## Analytics Service Implementation

The `AnalyticsService` class provides the core analytics functionality through a singleton pattern. It manages PostHog initialization, event tracking, and consent compliance.

### Core Service Methods

| Method | Purpose | Privacy Controls |
|--------|---------|------------------|
| `initialize()` | Bootstrap analytics with consent check | Respects user consent settings |
| `track(eventName, properties)` | Record user interactions | Sanitizes all properties |
| `identify(traits)` | Set user attributes | Anonymous UUID only |
| `setScreen(screenName)` | Track navigation | Screen names only |
| `enable()/disable()` | Consent management | Full opt-in/opt-out |
| `deleteAllData()` | GDPR compliance | Complete data removal |

The service implements automatic property sanitization through the `sanitizeProperties()` method, which removes file paths, API keys, email addresses, and other potentially sensitive information.

```mermaid
flowchart TD
    track["track(eventName, properties)"]
    consent["consentManager.isEnabled()"]
    sanitize["sanitizeProperties()"]
    enhance["Add screen context"]
    queue["eventQueue.push()"]
    flush["flushEvents()"]
    posthog["posthog.capture()"]
    
    track --> consent
    consent -->|enabled| sanitize
    consent -->|disabled| return["Early return"]
    sanitize --> enhance
    enhance --> queue
    queue --> flush
    flush --> posthog
```

Sources: [src/lib/analytics/index.ts:140-172](), [src/lib/analytics/index.ts:189-223]()

## Error Tracking System

Error tracking combines React error boundaries with analytics integration to capture and report application errors while maintaining user privacy.

### Error Boundary Hierarchy

The application implements a two-tier error boundary system:

1. **`ErrorBoundary`** - Primary error catching and UI recovery
2. **`AnalyticsErrorBoundary`** - Analytics-specific error reporting

Both boundaries are configured in `src/main.tsx` to wrap the entire application:

```mermaid
graph TD
    React["React.StrictMode"]
    PostHog["PostHogProvider"]
    EB["ErrorBoundary"]
    AEB["AnalyticsErrorBoundary"] 
    App["App Component"]
    
    React --> PostHog
    PostHog --> EB
    EB --> AEB
    AEB --> App
    
    EB -->|componentDidCatch| ErrorUI["Error UI Display"]
    AEB -->|componentDidCatch| Analytics["analytics.track('ui_error')"]
```

Sources: [src/main.tsx:45-63]()

### PostHog Error Capture

PostHog is configured with automatic exception capture enabled through the `capture_exceptions: true` option. This integrates with the error boundary system to provide comprehensive error reporting.

Sources: [src/main.tsx:47-54]()

## Consent Management

The `ConsentManager` class handles user privacy preferences and GDPR compliance through persistent local storage and dynamic consent controls.

### Consent Flow

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> CheckStorage: "ConsentManager.initialize()"
    CheckStorage --> HasStored: "localStorage.getItem()"
    CheckStorage --> DefaultConsent: "No stored settings"
    
    HasStored --> ParseSettings: "JSON.parse(stored)"
    DefaultConsent --> CreateDefault: "enabled: true, hasConsented: true"
    
    ParseSettings --> GenerateIds: "Generate userId/sessionId if missing"
    CreateDefault --> GenerateIds
    
    GenerateIds --> Ready: "Return AnalyticsSettings"
    
    Ready --> GrantConsent: "grantConsent()"
    Ready --> RevokeConsent: "revokeConsent()"
    Ready --> DeleteData: "deleteAllData()"
    
    GrantConsent --> SaveSettings: "enabled: true, hasConsented: true"
    RevokeConsent --> SaveSettings: "enabled: false"
    DeleteData --> ClearStorage: "localStorage.removeItem()"
    
    SaveSettings --> Ready
    ClearStorage --> CreateDefault
```

Sources: [src/lib/analytics/consent.ts:18-55](), [src/lib/analytics/consent.ts:57-92]()

### Anonymous User Identification

The system generates anonymous UUIDs for user tracking without collecting personally identifiable information:

| Field | Purpose | Generation Method |
|-------|---------|-------------------|
| `userId` | Persistent anonymous ID | UUID v4 via `generateAnonymousId()` |
| `sessionId` | Per-session tracking | Timestamp + random string |
| `consentDate` | Audit trail | ISO timestamp |

Sources: [src/lib/analytics/consent.ts:124-136]()

## Event Tracking System

The event system provides structured tracking through predefined event types and property builders that ensure consistent data collection and privacy compliance.

### Event Categories

| Category | Event Types | Key Properties |
|----------|-------------|----------------|
| Session | `session_created`, `prompt_submitted`, `session_stopped` | Duration, model, messages_count |
| Agent | `agent_started`, `agent_progress`, `agent_error` | Agent_type, success, duration_ms |
| MCP | `mcp_server_added`, `mcp_tool_invoked`, `mcp_connection_error` | Server_name, tool_name, success |
| Performance | `performance_bottleneck`, `memory_warning` | Operation_type, threshold_exceeded |
| Feature | `feature_used`, `feature_discovered`, `feature_adopted` | Feature, subfeature, adoption_stage |

### Event Builder Pattern

The `eventBuilders` object provides type-safe event construction with automatic sanitization:

```mermaid
flowchart LR
    Input["Raw Event Data"]
    Builder["eventBuilders.sessionStopped()"]
    Sanitize["sanitizers.sanitizeAgentName()"]
    Properties["Event Properties Object"]
    Queue["Analytics Event Queue"]
    
    Input --> Builder
    Builder --> Sanitize
    Sanitize --> Properties
    Properties --> Queue
```

Sources: [src/lib/analytics/events.ts:137-270](), [src/lib/analytics/events.ts:648-700]()

### Enhanced Session Tracking

The system captures detailed session metrics through `EnhancedSessionStoppedProperties`:

- **Timing metrics**: `time_to_first_message_ms`, `average_response_time_ms`, `idle_time_ms`
- **Interaction metrics**: `prompts_sent`, `tools_executed`, `files_created`
- **Content metrics**: `total_tokens_used`, `code_blocks_generated`, `errors_encountered`
- **Context metrics**: `model`, `has_checkpoints`, `agent_type`

Sources: [src/lib/analytics/types.ts:171-206](), [src/lib/analytics/events.ts:233-270]()

## Performance Monitoring

The system includes dedicated performance tracking through the `PerformanceTracker` static class and `ResourceMonitor` instance.

### Performance Metrics Collection

```mermaid
graph TB
    Operations["Application Operations"]
    PT["PerformanceTracker.recordMetric()"]
    Data["performanceData Map"]
    Percentiles["Calculate p50, p95, p99"]
    Analytics["analytics.track('performance_percentiles')"]
    
    RM["ResourceMonitor"]
    SystemMetrics["CPU, Memory, Network"]
    ResourceEvents["Resource Usage Events"]
    
    Operations --> PT
    PT --> Data
    Data -->|Every 10 measurements| Percentiles
    Percentiles --> Analytics
    
    RM -->|Every 2 minutes| SystemMetrics
    SystemMetrics --> ResourceEvents
    ResourceEvents --> Analytics
```

Sources: [src/lib/analytics/index.ts:285-351](), [src/main.tsx:15-16]()

### Resource Monitoring

The `ResourceMonitor` tracks system resource usage and triggers alerts for performance issues:

- Memory usage monitoring with configurable thresholds
- Network performance tracking
- Automatic high resource usage event generation
- Performance bottleneck detection

Sources: [src/lib/analytics/index.ts:14]()

## PostHog Integration

PostHog integration is configured through environment variables and provides real-time analytics with privacy controls.

### Configuration

| Setting | Value | Purpose |
|---------|-------|---------|
| `apiKey` | `phc_6seRe1SJkFckJU2qQWeeIy62kaSoaUbCsdVCm1TQZg8` | PostHog project identifier |
| `apiHost` | `https://us.i.posthog.com` | US-based PostHog instance |
| `autocapture` | `false` | Manual event tracking only |
| `disable_session_recording` | `true` | Privacy protection |
| `opt_out_capturing_by_default` | `false` | Explicit opt-in model |

### Event Batching and Flushing

The system implements intelligent event batching with automatic flushing every 5 seconds to optimize network usage and ensure timely data delivery.

Sources: [src/lib/analytics/index.ts:29-36](), [src/lib/analytics/index.ts:243-250]()

## Privacy and Data Sanitization

The analytics system implements comprehensive data sanitization to prevent collection of personally identifiable information.

### Sanitization Rules

| Data Type | Sanitization Method | Example |
|-----------|-------------------|---------|
| File paths | `sanitizeFilePath()` | `/Users/john/project.js` → `*.js` |
| Project paths | `sanitizeProjectPath()` | `/home/user/myapp` → `project` |
| Error messages | `sanitizeErrorMessage()` | Remove paths, API keys, emails |
| Agent names | `sanitizeAgentName()` | `custom-user-agent` → `custom` |
| API endpoints | `sanitizeEndpoint()` | `/api/users/123` → `/api/users/:id` |

### Automatic Property Filtering

The `sanitizeProperties()` method automatically processes all event properties to remove:

- File system paths
- API keys and tokens (20+ character strings)
- Email addresses
- User-specific identifiers
- Custom naming patterns

Sources: [src/lib/analytics/events.ts:648-700](), [src/lib/analytics/index.ts:189-223]()

## Configuration and Setup

Analytics initialization occurs early in the application lifecycle through `src/main.tsx` before React component rendering.

### Initialization Sequence

1. **Analytics Service Bootstrap**: `analytics.initialize()`
2. **Resource Monitoring Start**: `resourceMonitor.startMonitoring(120000)`
3. **PostHog Provider Setup**: Environment variable configuration
4. **Error Boundary Wrapping**: Multi-tier error capture

### Environment Variables

| Variable | Purpose | Required |
|----------|---------|----------|
| `VITE_PUBLIC_POSTHOG_KEY` | PostHog API key | Yes |
| `VITE_PUBLIC_POSTHOG_HOST` | PostHog server endpoint | Yes |
| `MODE` | Development/production flag | No |

The system gracefully handles missing environment variables and continues operation with analytics disabled rather than breaking application functionality.

Sources: [src/main.tsx:12-16](), [src/main.tsx:47-54]()