<!-- source: DeepWiki mcp.deepwiki.com · repo mastra-ai/mastra · page 16 Mastra Code and Software Factory · fetched 2026-11-19 -->

# Mastra Code and Software Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mastracode/README.md](mastracode/README.md)
- [mastracode/factory-ui/AGENTS.md](mastracode/factory-ui/AGENTS.md)
- [mastracode/factory-ui/README.md](mastracode/factory-ui/README.md)
- [mastracode/factory-ui/package.json](mastracode/factory-ui/package.json)
- [mastracode/factory-ui/src/api/keys.ts](mastracode/factory-ui/src/api/keys.ts)
- [mastracode/factory-ui/src/api/types.ts](mastracode/factory-ui/src/api/types.ts)
- [mastracode/factory-ui/src/hooks/__tests__/use-om.msw.test.tsx](mastracode/factory-ui/src/hooks/__tests__/use-om.msw.test.tsx)
- [mastracode/factory-ui/src/hooks/use-om.ts](mastracode/factory-ui/src/hooks/use-om.ts)
- [mastracode/factory-ui/src/ui/__tests__/SettingsScopesPage.msw.test.tsx](mastracode/factory-ui/src/ui/__tests__/SettingsScopesPage.msw.test.tsx)
- [mastracode/factory-ui/src/ui/domains/auth/components/SidebarUserMenu.tsx](mastracode/factory-ui/src/ui/domains/auth/components/SidebarUserMenu.tsx)
- [mastracode/factory-ui/src/ui/domains/auth/components/__tests__/SidebarUserMenu.msw.test.tsx](mastracode/factory-ui/src/ui/domains/auth/components/__tests__/SidebarUserMenu.msw.test.tsx)
- [mastracode/factory-ui/src/ui/domains/chat/components/__tests__/overlay-test-utils.tsx](mastracode/factory-ui/src/ui/domains/chat/components/__tests__/overlay-test-utils.tsx)
- [mastracode/factory-ui/src/ui/domains/chat/context/__tests__/ChatSessionAddressing.msw.test.tsx](mastracode/factory-ui/src/ui/domains/chat/context/__tests__/ChatSessionAddressing.msw.test.tsx)
- [mastracode/factory-ui/src/ui/domains/settings/components/FactoryManagementSection.tsx](mastracode/factory-ui/src/ui/domains/settings/components/FactoryManagementSection.tsx)
- [mastracode/factory-ui/src/ui/domains/settings/components/FactorySkillsSection.tsx](mastracode/factory-ui/src/ui/domains/settings/components/FactorySkillsSection.tsx)
- [mastracode/factory-ui/src/ui/domains/settings/components/MemorySettings.tsx](mastracode/factory-ui/src/ui/domains/settings/components/MemorySettings.tsx)
- [mastracode/factory-ui/src/ui/domains/settings/components/OMSection.tsx](mastracode/factory-ui/src/ui/domains/settings/components/OMSection.tsx)
- [mastracode/factory-ui/src/ui/domains/settings/components/SettingsNavigation.tsx](mastracode/factory-ui/src/ui/domains/settings/components/SettingsNavigation.tsx)
- [mastracode/factory-ui/src/ui/domains/settings/components/SettingsPanel.tsx](mastracode/factory-ui/src/ui/domains/settings/components/SettingsPanel.tsx)
- [mastracode/factory-ui/src/ui/domains/settings/components/__tests__/FactorySkillsSection.msw.test.tsx](mastracode/factory-ui/src/ui/domains/settings/components/__tests__/FactorySkillsSection.msw.test.tsx)
- [mastracode/factory-ui/src/ui/domains/settings/components/__tests__/SettingsNavigation.msw.test.tsx](mastracode/factory-ui/src/ui/domains/settings/components/__tests__/SettingsNavigation.msw.test.tsx)
- [mastracode/factory-ui/src/ui/domains/settings/hooks/useCloseSettings.ts](mastracode/factory-ui/src/ui/domains/settings/hooks/useCloseSettings.ts)
- [mastracode/factory-ui/src/ui/domains/settings/hooks/useSettingsOpen.ts](mastracode/factory-ui/src/ui/domains/settings/hooks/useSettingsOpen.ts)
- [mastracode/factory-ui/src/ui/domains/settings/settingsSections.ts](mastracode/factory-ui/src/ui/domains/settings/settingsSections.ts)
- [mastracode/factory-ui/turbo.json](mastracode/factory-ui/turbo.json)
- [mastracode/factory/CHANGELOG.md](mastracode/factory/CHANGELOG.md)
- [mastracode/factory/package.json](mastracode/factory/package.json)
- [mastracode/factory/src/routes/skills.test.ts](mastracode/factory/src/routes/skills.test.ts)
- [mastracode/factory/src/routes/skills.ts](mastracode/factory/src/routes/skills.ts)
- [mastracode/factory/src/skills/catalog.ts](mastracode/factory/src/skills/catalog.ts)
- [mastracode/mastra-factory/CHANGELOG.md](mastracode/mastra-factory/CHANGELOG.md)
- [mastracode/mastra-factory/package.json](mastracode/mastra-factory/package.json)
- [mastracode/sdk/CHANGELOG.md](mastracode/sdk/CHANGELOG.md)
- [mastracode/sdk/package.json](mastracode/sdk/package.json)
- [mastracode/tui/CHANGELOG.md](mastracode/tui/CHANGELOG.md)
- [mastracode/tui/package.json](mastracode/tui/package.json)

</details>



This page provides a high-level overview of the Mastra Code and Software Factory ecosystem. It encompasses the terminal coding agent, the underlying SDK, the Software Factory server, its web UI, and the scaffolding tools for setting up new Factory projects. These components work together to provide an AI-powered software delivery environment.

Sources:
[mastracode/README.md:1-15]()

## Mastra Code (Terminal Coding Agent)

Mastra Code (`mastracode`) is a terminal-based AI coding agent designed for long-running software development projects. It leverages observational memory and state management to maintain deep project context across persistent conversation threads, avoiding context window limitations. It is built as a specialized implementation of the Mastra framework, utilizing core primitives like `AgentController`, `Agent`, and `Memory`.

The system is primarily composed of two packages:
1.  **`@mastra/code-sdk`**: This package provides the core logic, including the harness orchestrator, state management, and tool definitions. It is UI-agnostic, allowing for the creation of custom interfaces on top of its functionality.
2.  **`mastracode` (TUI)**: This package delivers the interactive terminal user interface, built using the `pi-tui` library, providing the CLI experience.

Sources:
[mastracode/sdk/package.json:2-5]()
[mastracode/tui/package.json:2-6]()
[mastracode/README.md:12-13]()

Mastra Code integrates with a wide array of AI models through a unified provider registry and offers specialized modes (e.g., Plan, Build, Review) to optimize for different development tasks.

Sources:
[mastracode/sdk/package.json:58-64]()
[mastracode/tui/package.json:96-100]()

### Core Architecture

The Mastra Code architecture is designed to manage local filesystem access, shell execution, and multi-agent coordination.

1.  **The Harness**: This is the central orchestrator, responsible for managing mode switching, thread persistence, and the event-driven lifecycle of agent runs. For details, see [Harness Architecture and Agent Modes](#16.1).
2.  **Agent Modes**: These are contextual configurations that determine the available tools and system prompts. For example, `Plan` mode is typically read-only, while `Build` mode allows file modifications. For details, see [Harness Architecture and Agent Modes](#16.1).
3.  **Observational Memory**: A background system that summarizes interactions to prevent context window overflow while retaining critical project details.

Sources:
[mastracode/sdk/CHANGELOG.md:46-61]()

### Mastra Code Entity Mapping

The diagram below illustrates how user-facing TUI elements map to the underlying SDK and Mastra Core entities, bridging Natural Language Space to Code Entity Space.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace (TUI)"
        TUI[""MastraCode TUI (mastracode)""]
        SlashCmds[""Slash Commands (/models, /threads, /factory)""]
        Keyboard[""Keyboard Shortcuts (Ctrl+C, Alt+Z, Ctrl+Y)""]

        TUI --> SlashCmds
        TUI --> Keyboard
    end

    subgraph "CodeEntitySpace (SDK & Core)"
        Harness[""Harness (@mastra/code-sdk)""]
        MastraCodeState[""MastraCodeState (Zod Schema)""]
        AgentController[""AgentController (@mastra/core)""]
        McpManager[""MCPManager (@mastra/mcp)""]
        Memory[""MastraMemory (@mastra/memory)""]
        Workspace[""Workspace (@mastra/core/workspace)""]
        RemoteSession[""RemoteSession (@mastra/code-sdk/factory/remote-session)""]

        Harness --> MastraCodeState
        Harness --> AgentController
        Harness --> McpManager
        AgentController --> Memory
        AgentController --> Workspace
        Harness --> RemoteSession
    end

    TUI -->|updates| Harness
    SlashCmds -->|invokes| McpManager
    Keyboard -->|triggers| AgentController
    TUI -- "Factory mode" --> RemoteSession
```

Sources:
[mastracode/sdk/package.json:58-91]()
[mastracode/tui/package.json:95-133]()

### Key Features

-   **Multi-Model Pack Switching**: Users can switch between various model providers (e.g., Anthropic, OpenAI, Amazon Bedrock) mid-conversation.
-   **Smart Editing**: Utilizes structure-aware code transformations, often powered by `ast-grep`, for more intelligent code modifications than simple string replacement.
-   **MCP Integration**: Enables dynamic tool discovery and execution through the Model Context Protocol.
-   **YOLO Mode**: A mode that allows the agent to execute shell commands and perform file writes without requiring explicit user approval.
-   **Factory Mode**: The TUI can operate as a thin client for a remote Software Factory session, where the agent, tools, models, and credentials are managed by the Factory. For details, see [TUI Interface and Commands](#16.2).

Sources:
[mastracode/sdk/package.json:65-87]()
[mastracode/tui/CHANGELOG.md:7-20]()

### Integration Flow

The sequence of events from a user's input to an agent's code execution involves the TUI state machine and the Harness event stream.

```mermaid
sequenceDiagram
    participant U as "User"
    participant T as "TUI (mastracode)"
    participant H as "Harness (SDK)"
    participant A as "AgentController (Core)"
    participant FS as "Workspace (LocalSandbox)"

    U->>T: "Type command/message"
    T->>H: "sendMessage(text)"
    H->>A: "queueAgentMessage()"
    A->>FS: "Tool Call: read/write_file"
    FS-->>A: "Tool Result"
    A-->>H: "HarnessEvent (agent_end)"
    H-->>T: "Update UI Components"
    T-->>U: "Render Response"
```

Sources:
[mastracode/sdk/package.json:71-82]()
[mastracode/tui/package.json:103-106]()

## Software Factory

The Mastra Software Factory is a backend system (`@mastra/factory`) designed to manage and automate software delivery workflows using AI agents. It provides structured boards and phases for work items, manages sessions and runs, and integrates with various external platforms. For details, see [Software Factory Server (@mastra/factory)](#16.3).

Sources:
[mastracode/factory/package.json:2-5]()
[mastracode/README.md:9]()

### Key Concepts

-   **Boards and Phases**: Organize work items into distinct stages of the software delivery process.
-   **Work Items**: Represent individual tasks or issues, often synchronized with external systems like GitHub or Jira.
-   **Sessions/Runs/Skills**: Manage the execution of agent tasks, including specific `factory-skills` for review, re-review, and triage. Factory user sessions can start sub-sessions and report back from them. For details, see [Software Factory Server (@mastra/factory)](#16.3).
-   **Rules Dispatcher and Transition Service**: Automate the movement of work items between phases based on predefined rules and agent actions.
-   **Workspace Snapshots**: Maintain versions of the codebase for reproducibility and review.
-   **Storage Domains**: Define how Factory data is persisted.
-   **Shared Memory**: Factory sessions share memory under the Factory ID, allowing recall search across threads. For details, see [Software Factory Server (@mastra/factory)](#16.3).
-   **MCP Server**: Factory includes a built-in MCP server at `/web/factory/projects/:projectId/mcp` for clients to interact with Factory tools. For details, see [Software Factory Server (@mastra/factory)](#16.3).

Sources:
[mastracode/factory/package.json:62-77]()
[mastracode/factory/CHANGELOG.md:16-61]()

### Factory Integrations

The Factory integrates with several external platforms to streamline workflows. For details, see [Factory Integrations (GitHub, GitLab, Jira, Slack, Platform)](#16.4).

-   **GitHub**: Manages GitHub App installations, routes for webhooks, and sandboxed environments for agent interactions with repositories. Factory reviews can report test results as checks on pull requests.
-   **GitLab**: Provides similar integration capabilities for GitLab repositories.
-   **Jira**: Allows for intake of issues and synchronization of work item status.
-   **Slack**: Facilitates gateway sessions for agent interaction and notifications. Linked Slack conversations are treated as User Sessions, authorizing interactive tools as the linked sender.
-   **incident.io**: Supports follow-up intake and management.
-   **Platform-mediated credentials**: Securely handles credentials for various integrations.

Sources:
[mastracode/factory/package.json:63-71]()
[mastracode/factory/CHANGELOG.md:16-35]()

### Factory UI and Web Surface

The `mastracode/factory-ui` package provides the user interface for the Software Factory, allowing users to visualize and interact with work items and agent activities (`BoardPage`, work item cards, chat transcripts, and tool cards). The `mastracode/web` package serves as the web surface, handling GitHub App integration, intake routes, and general browser-based access to the Factory. For details, see [Factory UI and Web Surface](#16.5).

Sources:
[mastracode/factory-ui/package.json:6-25]()
[mastracode/factory-ui/src/ui/domains/settings/components/SettingsPanel.tsx:30-83]()
[mastracode/README.md:10-11]()

## `create-factory` Scaffolding

The `create-factory` package (`mastracode/mastra-factory`) is a command-line tool for scaffolding new Mastra Factory projects. It simplifies project setup, template synchronization, and platform provisioning. Production Factory servers enforce security configurations for credential encryption and sandbox providers. For details, see [create-factory Scaffolding and Templates](#16.6).

Sources:
[mastracode/mastra-factory/package.json:2-8]()
[mastracode/mastra-factory/CHANGELOG.md:60-74]()

### Technical Specifications Summary

| Component | Implementation | Source |
| :--- | :--- | :--- |
| **CLI Binary** | `mastracode` | [mastracode/tui/package.json:21-23]() |
| **SDK Core** | `@mastra/code-sdk` | [mastracode/sdk/package.json:2-4]() |
| **Software Factory Core** | `@mastra/factory` | [mastracode/factory/package.json:2-4]() |
| **Project Scaffolding** | `create-factory` | [mastracode/mastra-factory/package.json:2-5]() |
| **Shell Execution** | `execa` | [mastracode/sdk/package.json:82]() |
| **Runtime** | Node.js >= 22.19.0 | [mastracode/sdk/package.json:109-111]() |

Sources:
[mastracode/sdk/package.json:82, 109-111]()
[mastracode/tui/package.json:21-23]()
[mastracode/factory/package.json:2-4]()
[mastracode/mastra-factory/package.json:2-5]()

## Child Pages

### [Harness Architecture and Agent Modes](#16.1)
This page details the `Harness` class, the `MastraCodeState` Zod schema, and the operational modes (Plan, Build, Review). It also covers the plugin system, LSP integration for code intelligence, and how the `MCPManager` handles external tool servers.

Sources:
[mastracode/sdk/package.json:63-88]()

### [TUI Interface and Commands](#16.2)
This page documents the terminal interface components, keyboard shortcuts, and slash commands available in `mastracode`, including Factory mode and OAuth login configurations.

Sources:
[mastracode/tui/package.json:21-23, 95-133]()

### [Software Factory Server (@mastra/factory)](#16.3)
This page provides an in-depth look at the Factory backend, including boards and phases, work items, sessions/runs/skills, the rules dispatcher and transition service, workspace snapshots, storage domains, shared memory, and the built-in MCP server.

Sources:
[mastracode/factory/package.json:2-35]()
[mastracode/factory/CHANGELOG.md:7-50]()

### [Factory Integrations (GitHub, GitLab, Jira, Slack, Platform)](#16.4)
This page covers the Factory's integration layer, detailing the GitHub App (including review test checks), GitLab, Jira, incident.io, and Slack gateway sessions (including linked conversations as User Sessions), as well as `factory-skills`.

Sources:
[mastracode/factory/package.json:63-71]()
[mastracode/factory/CHANGELOG.md:16-35]()

### [Factory UI and Web Surface](#16.5)
This page documents the `mastracode/factory-ui` components, such as `BoardPage`, work item cards, chat transcript rendering, and tool cards. It also covers `mastracode/web` for GitHub App integration, intake routes, and browser-based access.

Sources:
[mastracode/factory-ui/package.json:6-35]()
[mastracode/factory-ui/src/api/keys.ts:28-111]()

### [create-factory Scaffolding and Templates](#16.6)
This page documents the `create-factory` package, including project scaffolding, template synchronization scripts, platform provisioning, end-to-end tests for the software factory, and security requirements for production Factory servers.

Sources:
[mastracode/mastra-factory/package.json:2-9]()
[mastracode/mastra-factory/CHANGELOG.md:60-74]()

---

