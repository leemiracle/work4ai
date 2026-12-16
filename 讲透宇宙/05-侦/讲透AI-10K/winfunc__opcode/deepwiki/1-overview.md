<!-- source: DeepWiki mcp.deepwiki.com · repo winfunc/opcode · page 1 Overview · fetched 2026-11-19 -->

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

