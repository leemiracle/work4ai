<!-- source: DeepWiki mcp.deepwiki.com · repo winfunc/opcode · page 2 Getting Started · fetched 2026-11-19 -->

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

