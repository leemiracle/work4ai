<!-- source: DeepWiki mcp.deepwiki.com · repo OpenHands/OpenHands · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/local-stack-runtime/references/guide.md](.agents/skills/local-stack-runtime/references/guide.md)
- [.agents/skills/verify-openhands/references/feature-map/F02-app-shell.md](.agents/skills/verify-openhands/references/feature-map/F02-app-shell.md)
- [.agents/skills/verify-openhands/references/feature-map/F03-home.md](.agents/skills/verify-openhands/references/feature-map/F03-home.md)
- [.agents/skills/verify-openhands/references/feature-map/F04-conversation-list.md](.agents/skills/verify-openhands/references/feature-map/F04-conversation-list.md)
- [.agents/skills/verify-openhands/references/feature-map/F05-composer.md](.agents/skills/verify-openhands/references/feature-map/F05-composer.md)
- [.agents/skills/verify-openhands/references/feature-map/F06-agent-activity.md](.agents/skills/verify-openhands/references/feature-map/F06-agent-activity.md)
- [.agents/skills/verify-openhands/references/feature-map/F10-llm-profiles.md](.agents/skills/verify-openhands/references/feature-map/F10-llm-profiles.md)
- [.agents/skills/verify-openhands/references/feature-map/F13-agent-profiles.md](.agents/skills/verify-openhands/references/feature-map/F13-agent-profiles.md)
- [.agents/skills/verify-openhands/references/feature-map/F17-mcp-servers.md](.agents/skills/verify-openhands/references/feature-map/F17-mcp-servers.md)
- [.agents/skills/verify-openhands/references/feature-map/F20-canvas-apps.md](.agents/skills/verify-openhands/references/feature-map/F20-canvas-apps.md)
- [.agents/skills/verify-openhands/references/feature-map/F22-automation-creation.md](.agents/skills/verify-openhands/references/feature-map/F22-automation-creation.md)
- [.agents/skills/verify-openhands/references/feature-map/F23-automation-detail.md](.agents/skills/verify-openhands/references/feature-map/F23-automation-detail.md)
- [.agents/skills/verify-openhands/references/feature-map/F25-backends-and-cloud.md](.agents/skills/verify-openhands/references/feature-map/F25-backends-and-cloud.md)
- [config/defaults.json](config/defaults.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/check-sdk-version-sync.mjs](scripts/check-sdk-version-sync.mjs)

</details>



## Purpose and Scope

This document provides a high-level introduction to the **Agent Canvas** (`@openhands/agent-canvas`) codebase. Agent Canvas is the React/TypeScript developer control center for the OpenHands ecosystem [package.json:1-4](). It serves as a unified frontend for managing coding agents (such as OpenHands, Claude Code, Codex, and Gemini) and orchestrating automated engineering workflows across local, remote, and cloud backends [package.json:1-4]().

Agent Canvas turns coding agents into a self-hosted, always-on engineering team capable of generating reports, responding to webhooks, and decomposing tasks.

**Related Child Pages**:
- For detailed system boundaries and the three-service stack, see [Architecture Overview](#1.1).
- For core terminology (Backends, Conversations, Agent Kinds, Workspaces, Skills, Automations, Profiles, MCP Servers, Ingress Proxy), see [Key Concepts](#1.2).
- For npm packaging, CLI usage, standalone app builds, and Helm charts, see [Packaging and Distribution](#1.3).

Sources: [package.json:1-4]()

---

## System Architecture

Agent Canvas operates as part of a multi-service stack. It is responsible for the user interface, routing, and client-side state management, while delegating agent execution and automation logic to specialized backend services.

### The Three-Service Stack

The system typically coordinates three core services:
1.  **Frontend (Agent Canvas)**: The React single-page application (SPA) providing the user control center [package.json:4]().
2.  **Agent Server**: A backend service that executes agents and tool calls in sandboxed environments [package.json:1-4]().
3.  **Automation Backend**: A service responsible for scheduled tasks and event-driven workflows [.agents/skills/verify-openhands/references/feature-map/F23-automation-detail.md:1-10]().

### Natural Language to Code Entity Mapping: Conversation & Backend Lifecycle

The following diagram bridges user-facing natural language actions to the specific code entities that implement them:

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User[""I want to start a chat""]
        UserBackend[""Connect to my local machine""]
        UserAutomation[""Run this automation on a schedule""]
    end

    subgraph "Code_Entity_Space"
        User -->|starts| OHConvSvc[""AgentServerConversationService [src/api/agent-server-conversation-service.ts]""]
        UserBackend -->|stored in| Reg[""BackendRegistry [src/api/backend-registry/storage.ts]""]
        UserAutomation -->|managed by| AutoSvc[""AutomationService [src/api/automation-service/automation-service.api.ts]""]
    end

    OHConvSvc -->|WebSocket| WS[""ConversationWebSocketContext [src/contexts/websocket-context.tsx]""]
    Reg -->|Active State| Active[""ActiveBackendContext [src/contexts/active-backend-context.tsx]""]
```

Sources: [.agents/skills/verify-openhands/references/feature-map/F23-automation-detail.md:1-10](), [package.json:1-4]()

---

## Core System Components

### Frontend Technology Stack

The frontend is a modern React application utilizing Vite for builds, React Router for navigation, and Tailwind CSS for styling [package.json:22-74]().

| Technology | Role | Source Citation |
|------------|------|-----------------|
| **React 19** | UI Library | [package.json:40-41]() |
| **React Router 7** | Routing & Framework | [package.json:18]() |
| **Zustand** | Client State Management | [package.json:63]() |
| **TanStack Query** | Server State & Caching | [package.json:20]() |
| **Tailwind CSS** | Styling | [package.json:29]() |
| **HeroUI** | Component Library | [package.json:13]() |

### Natural Language to Code Entity Mapping: Settings & Configuration

The second mapping illustrates how settings and extension management map to underlying services:

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserConfig[""Configure my LLM profiles and MCP servers""]
        UserSkills[""Discover and run custom skills""]
    end

    subgraph "Code_Entity_Space"
        UserConfig -->|managed by| SettingsSvc[""SettingsService [src/services/settings.ts]""]
        UserSkills -->|managed by| SkillCatalog[""SkillCatalog [src/hooks/query/use-skill-catalog.ts]""]
    end

    SettingsSvc -->|persists to| Storage[""Backend Storage API""]
    SkillCatalog -->|loads via| MCP[""MCP Marketplace [src/utils/mcp-marketplace-utils.ts]""]
```

Sources: [.agents/skills/verify-openhands/references/feature-map/F13-agent-profiles.md:1-15](), [.agents/skills/verify-openhands/references/feature-map/F17-mcp-servers.md:1-13]()

---

## Deployment and Distribution

Agent Canvas is packaged and distributed across multiple targets:

```mermaid
graph LR
    subgraph "Distribution_Formats"
        NPM[""@openhands/agent-canvas (NPM)""]
        Docker[""ghcr.io/openhands/agent-canvas (Docker)""]
        Electron[""Desktop App (macOS/Windows)""]
    end

    NPM -->|npx agent-canvas| Local[""Local Machine""]
    Docker -->|docker run| Container[""Sandboxed Environment""]
    Electron -->|Native App| Desktop[""Developer Workstation""]
```

### Version Information
The current release version of Agent Canvas is `1.34.0` [package.json:3](). For details on CLI binaries, standalone app builds, and Helm charts, see [Packaging and Distribution](#1.3).

Sources: [package.json:1-3]()

---

## Development Workflow

The project provides several script entry points for local development and testing [package.json:75-117]():

*   `npm run dev`: Launches the full stack including automation [package.json:76]().
*   `npm run dev:minimal`: Launches a safe mode without the automation backend [package.json:79]().
*   `npm run dev:mock`: Launches the frontend using mock mode for offline development [package.json:81]().
*   `npm run test:e2e:mock-llm`: Runs Playwright tests against a simulated LLM environment [package.json:88]().

Sources: [package.json:75-117]()

---

