<!-- source: DeepWiki mcp.deepwiki.com · repo rowboatlabs/rowboat · page 5 Code Mode · fetched 2026-11-13 -->

# Code Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/renderer/src/components/code/code-agent-options.ts](apps/x/apps/renderer/src/components/code/code-agent-options.ts)
- [apps/x/apps/renderer/src/components/code/code-agent-status.ts](apps/x/apps/renderer/src/components/code/code-agent-status.ts)
- [apps/x/apps/renderer/src/components/code/code-session-header.tsx](apps/x/apps/renderer/src/components/code/code-session-header.tsx)
- [apps/x/apps/renderer/src/components/code/code-view.tsx](apps/x/apps/renderer/src/components/code/code-view.tsx)
- [apps/x/apps/renderer/src/components/code/session-rail.tsx](apps/x/apps/renderer/src/components/code/session-rail.tsx)
- [apps/x/apps/renderer/src/components/code/use-code-sessions.ts](apps/x/apps/renderer/src/components/code/use-code-sessions.ts)
- [apps/x/packages/core/src/code-mode/git/service.ts](apps/x/packages/core/src/code-mode/git/service.ts)
- [apps/x/packages/core/src/code-mode/sessions/service.ts](apps/x/packages/core/src/code-mode/sessions/service.ts)
- [apps/x/packages/core/src/code-mode/sessions/status-tracker.ts](apps/x/packages/core/src/code-mode/sessions/status-tracker.ts)
- [apps/x/packages/core/src/home/threads.ts](apps/x/packages/core/src/home/threads.ts)
- [apps/x/packages/shared/src/code-sessions.ts](apps/x/packages/shared/src/code-sessions.ts)

</details>



Code Mode in Rowboat provides an integrated environment for parallel coding agents, session management, Git integration, and terminal access. It allows users to interact with AI agents to assist with coding tasks, manage code projects, and track changes within a familiar development workflow. This page offers a high-level overview of these capabilities, with links to child pages for more in-depth technical details.

## Code Mode Overview

Code Mode is designed to bridge the gap between natural language instructions and code execution. It leverages Agent Client Protocol (ACP) adapters to enable communication with various coding agents, allowing them to operate on user-defined code projects. Each coding interaction is encapsulated within a "code session," which is essentially an enhanced chat session with additional metadata and lifecycle management. These sessions track the agent's activity, project context, and Git status, providing a rich, interactive coding experience.

The user interface for Code Mode, primarily found in the `CodeView` component [apps/x/apps/renderer/src/components/code/code-view.tsx:42-55](), presents a session rail for managing multiple coding sessions, a main chat area for agent interaction, and a workspace drawer for viewing code changes, files, and terminals. Git integration is a core aspect, allowing agents to work within Git repositories, manage worktrees, and track file changes.

For details, see [Code Sessions UI and Git](#5.2).

## ACP Adapters and Engines

The Agent Client Protocol (ACP) is fundamental to how Rowboat interacts with coding agents. ACP adapters act as clients that communicate with external coding engines, such as those for Claude Code or Codex. These adapters manage the lifecycle of agents, including their definitions, shell environments, and provisioning.

Rowboat dynamically provisions coding engines into the `~/.rowboat/engines` directory. This on-demand provisioning ensures that the necessary tools and environments for each agent are available when needed. The `CodeModeManager` [apps/x/packages/core/src/code-mode/acp/manager.ts]() (not shown in provided files, but referenced by `CodeSessionService` [apps/x/packages/core/src/code-mode/sessions/service.ts:62]()) is responsible for orchestrating these interactions, including listing available model options and checking agent status.

### Code Agent Status and Options

The status of coding agents (e.g., whether they are installed and signed in) is crucial for the user experience. The `fetchCodeAgentsStatus` function [apps/x/apps/renderer/src/components/code/code-agent-status.ts:14-25]() in the renderer process probes the main process to determine the readiness of agents like 'claude' and 'codex'. This information is then used to guide user actions, such as creating new sessions.

Agent-specific model and effort options are also discovered dynamically from the ACP engine via `fetchCodeAgentOptions` [apps/x/apps/renderer/src/components/code/code-agent-options.ts:12-19](). This ensures that the UI always reflects the latest capabilities offered by the connected agents.

For details, see [ACP Adapters and Engines](#5.1).

### Code Mode Architecture

```mermaid
graph TD
    subgraph "Rowboat Desktop App (Renderer Process)"
        CodeView[CodeView apps/x/apps/renderer/src/components/code/code-view.tsx] --> SessionRail[SessionRail apps/x/apps/renderer/src/components/code/session-rail.tsx]
        CodeView --> CodeSessionHeader[CodeSessionHeader apps/x/apps/renderer/src/components/code/code-session-header.tsx]
        CodeView --> useCodeSessions[useCodeSessions hook apps/x/apps/renderer/src/components/code/use-code-sessions.ts]
        CodeSessionHeader --> fetchCodeAgentOptions[fetchCodeAgentOptions apps/x/apps/renderer/src/components/code/code-agent-options.ts]
        CodeSessionHeader --> fetchCodeAgentsStatus[fetchCodeAgentsStatus apps/x/apps/renderer/src/components/code/code-agent-status.ts]
        useCodeSessions -- "IPC Invoke: codeProject:list" --> MainProcess
        useCodeSessions -- "IPC Invoke: codeSession:list" --> MainProcess
        CodeView -- "IPC Invoke: codeProject:add" --> MainProcess
        CodeView -- "IPC Invoke: codeSession:create" --> MainProcess
        CodeSessionHeader -- "IPC Invoke: codeSession:update" --> MainProcess
        CodeSessionHeader -- "IPC Invoke: codeSession:setDone" --> MainProcess
        fetchCodeAgentOptions -- "IPC Invoke: codeMode:listModelOptions" --> MainProcess
        fetchCodeAgentsStatus -- "IPC Invoke: codeMode:checkAgentStatus" --> MainProcess
    end

    subgraph "Rowboat Desktop App (Main Process)"
        MainProcess -- "IPC Handler" --> CodeSessionService[CodeSessionService @x/core/src/code-mode/sessions/service.ts]
        MainProcess -- "IPC Handler" --> CodeProjectService[CodeProjectService @x/core/src/code-mode/projects/service.ts]
        MainProcess -- "IPC Handler" --> CodeModeManager[CodeModeManager @x/core/src/code-mode/acp/manager.ts]
        CodeSessionService --> ISessions[ISessions @x/core/src/runtime/sessions/api.ts]
        CodeSessionService --> ISessionRepo[ISessionRepo @x/core/src/runtime/sessions/repo.ts]
        CodeSessionService --> ICodeSessionsRepo[ICodeSessionsRepo @x/core/src/code-mode/sessions/repo.ts]
        CodeSessionService --> ICodeProjectsRepo[ICodeProjectsRepo @x/core/src/code-mode/projects/repo.ts]
        CodeSessionService --> EmitterSessionBus[EmitterSessionBus @x/core/src/runtime/sessions/bus.ts]
        CodeSessionService --> gitService[gitService @x/core/src/code-mode/git/service.ts]
        CodeSessionService --> CodeModeManager
        CodeSessionStatusTracker[CodeSessionStatusTracker @x/core/src/code-mode/sessions/status-tracker.ts] --> ITurnEventBus[ITurnEventBus @x/core/src/runtime/turns/event-hub.ts]
        CodeSessionStatusTracker --> ICodeSessionsRepo
        CodeSessionStatusTracker --> EmitterSessionBus
        ITurnEventBus -- "TurnBusEvent" --> CodeSessionStatusTracker
        CodeSessionStatusTracker -- "StatusListener" --> useCodeSessions
        gitService -- "execFile 'git'" --> GitCLI[System Git CLI]
        CodeModeManager -- "ACP Client" --> ACPAdapter[ACP Adapter]
        ACPAdapter -- "ACP Protocol" --> CodingEngine[Coding Engine (e.g., Claude Code, Codex)]
    end

    subgraph "Shared Types"
        CodeSession[CodeSession @x/shared/src/code-sessions.ts]
        CodeProject[CodeProject @x/shared/src/code-sessions.ts]
        GitRepoInfo[GitRepoInfo @x/shared/src/code-sessions.ts]
        CodeSessionStatus[CodeSessionStatus @x/shared/src/code-sessions.ts]
        CodingAgent[CodingAgent @x/shared/src/code-mode.js]
        ApprovalPolicy[ApprovalPolicy @x/shared/src/code-mode.js]
        CodeAgentModelOptions[CodeAgentModelOptions @x/shared/src/code-sessions.ts]
        GitStatusFile[GitStatusFile @x/shared/src/code-sessions.ts]
    end

    CodeSessionService -- "Manages metadata for" --> CodeSession
    CodeSessionService -- "Manages lifecycle of" --> CodeProject
    CodeSessionService -- "Uses" --> GitRepoInfo
    CodeSessionStatusTracker -- "Tracks" --> CodeSessionStatus
    CodeSessionService -- "Configures" --> CodingAgent
    CodeSessionService -- "Applies" --> ApprovalPolicy
    CodeModeManager -- "Provides" --> CodeAgentModelOptions
    gitService -- "Generates" --> GitStatusFile

    style CodeView fill:#f9f,stroke:#333,stroke-width:2px
    style SessionRail fill:#f9f,stroke:#333,stroke-width:2px
    style CodeSessionHeader fill:#f9f,stroke:#333,stroke-width:2px
    style useCodeSessions fill:#f9f,stroke:#333,stroke-width:2px
    style fetchCodeAgentOptions fill:#f9f,stroke:#333,stroke-width:2px
    style fetchCodeAgentsStatus fill:#f9f,stroke:#333,stroke-width:2px

    style CodeSessionService fill:#9cf,stroke:#333,stroke-width:2px
    style CodeProjectService fill:#9cf,stroke:#333,stroke-width:2px
    style CodeModeManager fill:#9cf,stroke:#333,stroke-width:2px
    style CodeSessionStatusTracker fill:#9cf,stroke:#333,stroke-width:2px
    style gitService fill:#9cf,stroke:#333,stroke-width:2px
    style ISessions fill:#9cf,stroke:#333,stroke-width:1px
    style ISessionRepo fill:#9cf,stroke:#333,stroke-width:1px
    style ICodeSessionsRepo fill:#9cf,stroke:#333,stroke-width:1px
    style ICodeProjectsRepo fill:#9cf,stroke:#333,stroke-width:1px
    style EmitterSessionBus fill:#9cf,stroke:#333,stroke-width:1px
    style ITurnEventBus fill:#9cf,stroke:#333,stroke-width:1px

    style CodeSession fill:#ccf,stroke:#333,stroke-width:1px
    style CodeProject fill:#ccf,stroke:#333,stroke-width:1px
    style GitRepoInfo fill:#ccf,stroke:#333,stroke-width:1px
    style CodeSessionStatus fill:#ccf,stroke:#333,stroke-width:1px
    style CodingAgent fill:#ccf,stroke:#333,stroke-width:1px
    style ApprovalPolicy fill:#ccf,stroke:#333,stroke-width:1px
    style CodeAgentModelOptions fill:#ccf,stroke:#333,stroke-width:1px
    style GitStatusFile fill:#ccf,stroke:#333,stroke-width:1px
```
**Code Mode Architecture Diagram**
Sources:
- [apps/x/apps/renderer/src/components/code/code-view.tsx]()
- [apps/x/apps/renderer/src/components/code/session-rail.tsx]()
- [apps/x/apps/renderer/src/components/code/code-session-header.tsx]()
- [apps/x/apps/renderer/src/components/code/use-code-sessions.ts]()
- [apps/x/apps/renderer/src/components/code/code-agent-options.ts]()
- [apps/x/apps/renderer/src/components/code/code-agent-status.ts]()
- [apps/x/packages/core/src/code-mode/sessions/service.ts]()
- [apps/x/packages/core/src/code-mode/sessions/status-tracker.ts]()
- [apps/x/packages/core/src/code-mode/git/service.ts]()
- [apps/x/packages/shared/src/code-sessions.ts]()
- [apps/x/packages/shared/src/code-mode.js]()

## Code Sessions UI and Git Integration

Code sessions are the central interaction point in Code Mode. A `CodeSession` [apps/x/packages/shared/src/code-sessions.ts:49-74]() is a specialized chat session that includes metadata about the project, the coding agent, approval policies, and the working directory.

### Session Management

The `CodeView` [apps/x/apps/renderer/src/components/code/code-view.tsx]() component orchestrates the Code Mode UI. It uses the `useCodeSessions` hook [apps/x/apps/renderer/src/components/code/use-code-sessions.ts]() to manage the list of projects and sessions, their statuses, and refresh mechanisms. Sessions can be created, updated, marked as done, or deleted. The `CodeSessionService` [apps/x/packages/core/src/code-mode/sessions/service.ts]() in the main process handles the persistence and lifecycle of these sessions, including managing worktrees and integrating with the core chat runtime.

The `SessionRail` [apps/x/apps/renderer/src/components/code/session-rail.tsx]() displays a list of active and "done" sessions, allowing users to quickly switch between them. Each session card shows its title, the agent running it, and a status dot indicating its current state (`working`, `needs-you`, or `idle`) [apps/x/apps/renderer/src/components/code/session-rail.tsx:45-55]().

### Git Integration and Worktrees

Rowboat deeply integrates with Git to provide a robust coding environment. When a new code session is created, it can operate either directly within the project's repository (`in-repo`) or in an isolated Git worktree (`worktree`) [apps/x/packages/core/src/code-mode/sessions/service.ts:24](). Worktrees are particularly useful for isolating agent work from the main branch, allowing for experimental changes without affecting the primary codebase.

The `gitService` [apps/x/packages/core/src/code-mode/git/service.ts]() module provides functionalities to interact with the system's Git CLI, including retrieving repository information (`repoInfo`) [apps/x/packages/core/src/code-mode/git/service.ts:32-82]() and checking the status of files (`status`) [apps/x/packages/core/src/code-mode/git/service.ts:116-170](). This allows the UI to display the current Git branch and the number of changed files in the `CodeSessionHeader` [apps/x/apps/renderer/src/components/code/code-session-header.tsx:148-150]().

### Terminals and Workspace Drawer

While not explicitly detailed in the provided snippets, the Code Mode UI includes a workspace drawer that can display terminals and file changes. This drawer provides a comprehensive view of the agent's working environment, allowing users to inspect files, review diffs, and execute commands directly within the context of a code session. The `GitStatusFile` [apps/x/packages/shared/src/code-sessions.ts:98-105]() type defines the structure for representing file changes, which are then rendered in the UI.

For details, see [Code Sessions UI and Git](#5.2).

---

