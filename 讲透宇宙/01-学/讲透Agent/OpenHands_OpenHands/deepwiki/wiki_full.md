# Page: Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/verify-openhands/references/feature-map/F07-conversation-page.md](.agents/skills/verify-openhands/references/feature-map/F07-conversation-page.md)
- [.agents/skills/verify-openhands/references/feature-map/F08-workspace-files-and-changes.md](.agents/skills/verify-openhands/references/feature-map/F08-workspace-files-and-changes.md)
- [.agents/skills/verify-openhands/references/feature-map/F09-settings-shell.md](.agents/skills/verify-openhands/references/feature-map/F09-settings-shell.md)
- [.agents/skills/verify-openhands/references/feature-map/F24-git-sync.md](.agents/skills/verify-openhands/references/feature-map/F24-git-sync.md)
- [.agents/skills/verify-openhands/references/feature-map/F27-workspace-tools.md](.agents/skills/verify-openhands/references/feature-map/F27-workspace-tools.md)
- [.agents/skills/verify-openhands/references/feature-map/README.md](.agents/skills/verify-openhands/references/feature-map/README.md)
- [__tests__/scripts/dev-safe.test.ts](__tests__/scripts/dev-safe.test.ts)
- [__tests__/scripts/dev-static.test.ts](__tests__/scripts/dev-static.test.ts)
- [__tests__/scripts/dev-with-automation.test.ts](__tests__/scripts/dev-with-automation.test.ts)
- [scripts/dev-safe.mjs](scripts/dev-safe.mjs)
- [scripts/dev-static.mjs](scripts/dev-static.mjs)
- [scripts/dev-with-automation.mjs](scripts/dev-with-automation.mjs)

</details>



## Purpose and Scope

Agent Canvas (`@openhands/agent-canvas`) is the React/TypeScript frontend and developer control center for managing coding agents and automated workflows [README.md:5-7](), [package.json:2-4](). 

The system is responsible for:
*   **UI Rendering**: Providing a visual interface for chat, file editing, terminal operations, and settings management [package.json:4-5]().
*   **State Management**: Orchestrating frontend application state via Zustand and TanStack Query [package.json:31,73]().
*   **API Translation**: Converting user actions into standardized client calls targeting the Agent Server and Automation backends through `@openhands/typescript-client` [package.json:27](), [AGENTS.md:28-33]().
*   **Distribution**: Packaging the application as an npm library, a standalone CLI binary, a Docker container image, and an Electron desktop app [package.json:16-18,106-112]().

Agent Canvas is **not** responsible for:
*   **Agent Execution**: The core agent logic, reasoning loops, and tool execution reside in the `software-agent-sdk` [AGENTS.md:33]().
*   **Sandboxing**: Providing isolated container or process execution environments (handled by the agent-server's workspace/Docker sandbox architecture) [README.md:82-100]().
*   **Credential Hosting**: LLM API keys and secrets are managed securely by the backend services, while the UI merely renders configuration forms.

Sources: [README.md:5-7](), [package.json:2-4,27,31,73,106-112](), [AGENTS.md:28-33]()

---

## System Boundaries

Agent Canvas sits between the user browser interface and the multi-service backend execution layer. It abstracts communication with local, remote, or cloud agent instances [README.md:35]().

Sources: [README.md:35]()

---

## The Three-Service Stack

The Agent Canvas local and self-hosted environments operate as a three-service stack orchestrated by an ingress proxy [scripts/dev-with-automation.mjs:9-15]().

**Diagram: System Service Stack**

```mermaid
graph TD
    subgraph "ClientLayer"
        Browser["BrowserOrElectron\n(src/routes.ts)"]
    end

    subgraph "RoutingLayer"
        Ingress["IngressProxy\n(scripts/ingress.mjs)"]
    end

    subgraph "ServiceLayer"
        Frontend["ViteDevServerOrStatic\n(scripts/dev-with-automation.mjs)"]
        AgentServer["AgentServer\n(openhands-agent-server)\n(Port 18000)"]
        Automation["AutomationBackend\n(openhands-automation)\n(Port 18001)"]
    end

    Browser <-->|":8000"| Ingress
    Ingress -->|"/*"| Frontend
    Ingress -->|"/api/*"| AgentServer
    Ingress -->|"/sockets/*"| AgentServer
    Ingress -->|"/api/automation/*"| Automation
```

Sources: [scripts/dev-with-automation.mjs:9-22](), [config/defaults.json:15-21]()

### 1. Frontend (`agent-canvas`)
The React Single Page Application built with Vite and React Router [package.json:56,69](). It consumes `@openhands/typescript-client` to communicate with backends [package.json:27]().

### 2. Agent Server (`openhands-agent-server`)
A Python-based service responsible for managing agent sessions, conversation history, and tool execution [config/defaults.json:4,12]().

### 3. Automation Backend (`openhands-automation`)
A specialized service for running long-lived, event-driven workflows, webhooks, and scheduled triggers, sharing the session authentication model [scripts/dev-with-automation.mjs:38-45](), [config/defaults.json:6,17]().

Sources: [package.json:27,56,69](), [config/defaults.json:4,6,12,17](), [scripts/dev-with-automation.mjs:38-45]()

---

## Ingress Proxy and Routing Model

The `scripts/ingress.mjs` script acts as the single entry point, routing traffic across multiple underlying ports to provide a unified origin. This avoids CORS complexity during development and production self-hosting.

**Routing Rules:**
*   **`/api/automation/*`**: Routed to the Automation Backend [scripts/dev-with-automation.mjs:12]().
*   **`/api/*` & `/sockets`**: Routed to the Agent Server [scripts/dev-with-automation.mjs:13]().
*   **`/*`**: Default route for the Vite dev server or static file server [scripts/dev-with-automation.mjs:14]().

Additionally, the proxy injects runtime configuration (`window.__AGENT_CANVAS_RUNTIME_SERVICES`) into the HTML response via `buildRuntimeServicesInfo` [scripts/dev-safe.mjs:28](), [scripts/runtime-services-info.mjs:1-10]().

Sources: [scripts/ingress.mjs:1-50](), [scripts/dev-safe.mjs:28](), [scripts/dev-with-automation.mjs:9-15]()

---

## Runtime Modes

Agent Canvas supports multiple execution modes defined in package scripts:

| Mode | Command | Orchestrator Script | Description |
| :--- | :--- | :--- | :--- |
| **Dev (Full)** | `npm run dev` | `scripts/dev-with-automation.mjs` | Runs Vite, Agent Server (`uvx`), and Automation (`uvx`) behind ingress [package.json:76]() |
| **Dev (Minimal)** | `npm run dev:minimal` | `scripts/dev-safe.mjs` | Runs Vite and Agent Server only; skips automation [package.json:79]() |
| **Dev (Static)** | `npm run dev:static` | `scripts/dev-static.mjs` | Runs a production build of the frontend with live backends [package.json:77]() |
| **Production (Docker)** | `docker run ...` | `docker/entrypoint.sh` | Bundles all three services into a single container image [README.md:95-100](), [docker/entrypoint.sh:1-20]() |
| **Desktop** | `npm run desktop` | `electron/main.mjs` | Wraps the full stack in an Electron shell, bundling `uv` [package.json:111]() |

Sources: [package.json:76-79,111](), [README.md:95-100](), [docker/entrypoint.sh:1-20]()

---

## Data Flow: Natural Language to Code Entity

This sequence diagram illustrates how a user message flows from UI components down to the Agent Server API client.

**Diagram: Message Data Flow**

```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "CustomChatInput\n(src/components/chat/chat-input.tsx)"
    participant Service as "AgentServerConversationService\n(src/api/agent-server-conversation-service.ts)"
    participant Client as "@openhands/typescript-client"
    participant API as "AgentServerAPI\n(/api/v1/conversations/{id}/events)"

    User->>UI: Types message prompt
    UI->>Service: sendMessage(text)
    Service->>Client: conversationsSendMessage(...)
    Client->>API: POST Event (Action: Message)
    API-->>Client: HTTP 201 Created
    Client-->>Service: Event Response Object
```

Sources: [package.json:27](), [AGENTS.md:9]()

---

## Authentication and Security Boundaries

Communication between the ingress proxy and backend services is secured using `LOCAL_BACKEND_API_KEY` (passed via the `X-Session-API-Key` header) [scripts/dev-with-automation.mjs:38-42]().

1.  **Key Generation**: Dev scripts generate a cryptographically secure 256-bit hex key via `generateRandomApiKey` [scripts/dev-safe.mjs:68-70]() and persist it to `~/.openhands/agent-canvas/api-key.txt` via `getOrCreatePersistedApiKey` [scripts/dev-safe.mjs:80-85,144-176]().
2.  **Injection**: The key is injected into the frontend via `VITE_SESSION_API_KEY` and provided to backend processes as an environment variable [scripts/dev-with-automation.mjs:39-41]().
3.  **Validation**: Ingress and backend endpoints validate this header on requests to guard filesystem and LLM credential access.

Sources: [scripts/dev-safe.mjs:68-85,144-176](), [scripts/dev-with-automation.mjs:38-45]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [.agents/skills/verify-openhands/references/mapping.md](.agents/skills/verify-openhands/references/mapping.md)

</details>



This document defines the core terminology and technical concepts for the **Agent Canvas** codebase. It bridges the gap between high-level product features and the underlying React/TypeScript implementation.

---

## Backend Infrastructure & Ingress Proxy

Agent Canvas follows a "bring your own backend" model. It distinguishes between where the UI is served and where the agent logic executes.

### Backends (Local vs. Cloud)
A **Backend** is an instance of the `agent-server` (and optionally the `automation` backend). 
*   **Local Backend**: Typically runs on `localhost:18000` (managed via `config/defaults.json` [config/defaults.json:15-17]()). It is managed via the `BackendRegistry` and stored in `localStorage` [src/api/backend-registry/active-store.ts:1-25]().
*   **Cloud Backend**: A managed OpenHands environment. Authentication is handled via a **Device Authorization Grant** (OAuth 2.0).

### Ingress Proxy
The ingress routing model acts as the unified entry point (default port `8000` [config/defaults.json:15-18]()). It routes traffic based on path prefixes:
*   `/api/automation/*` → Automation Backend (port `18001` [config/defaults.json:15-17]()).
*   `/api/*` → Agent Server (port `18000` [config/defaults.json:15-17]()).
*   `/*` → Frontend (Vite dev server or static files).

### Session API Keys
To secure local backends without complex OAuth, Agent Canvas uses a **Session API Key**. This key is passed via request headers [src/api/backend-registry/auth.ts:1-18](). In development, it is generated or loaded via `getOrCreatePersistedApiKey` [scripts/dev-safe.mjs:119-146]() and persisted in `.openhands/agent-canvas/api-key.txt` [scripts/dev-safe.mjs:80-85]().

### Runtime Services Info
The `RuntimeServicesInfo` block is a JSON metadata object served by backends [src/api/agent-server-adapter.ts:176-182](). It informs the agent what URLs are reachable from *inside* its sandbox. The block is parsed by `parseRuntimeServicesInfo` [src/api/agent-server-adapter.ts:1-25]() and consumed by the agent's system prompt.

Sources: [config/defaults.json:15-46](), [src/api/backend-registry/active-store.ts:1-25](), [scripts/dev-safe.mjs:68-146](), [src/api/agent-server-adapter.ts:176-182]()

---

## Agent Architecture & Profiles

Agent Canvas supports multiple agent "kinds" and specialized configuration profiles.

### Agent Kinds
*   **OpenHands**: The native agent (e.g., `CodeActAgent`) running directly in the Python `agent-server` [src/api/agent-server-adapter.ts:1-50]().
*   **ACP (Agent Client Protocol)**: Third-party agents like Claude Code, Codex, or Gemini CLI. These run as subprocesses managed by the agent-server, identified via the `kind` discriminator in `DirectConversationInfo` [src/api/agent-server-adapter.ts:112-130]().

### Profiles (LLM and Agent)
*   **LLM Profile**: A named configuration containing a specific model, API key, and base URL managed via settings services [src/api/settings-service/settings-service.api.ts:1-30]().
*   **Agent Profile**: Combines an Agent Kind with specific LLM profiles and tool configurations [src/api/agent-server-adapter.ts:146-150]().

### MCP Servers
The **Model Context Protocol (MCP)** allows agents to connect to external tools and data sources. MCP configurations are managed in settings and utilized by the agent-server to extend model capabilities.

Sources: [src/api/agent-server-adapter.ts:1-150](), [src/api/settings-service/settings-service.api.ts:1-30]()

---

## Conversation Lifecycle & Workspaces

A **Conversation** tracks the state of an interaction between a user and an agent, encapsulated in the `AppConversation` type [src/api/conversation-service/agent-server-conversation-service.types.ts:1-40]().

### Workspaces
A **Workspace** defines the filesystem boundary for the agent. In local mode, this is derived from the project path configuration [README.md:92-98](). The `working_dir` is sent in the `workspace` block of conversation start requests [src/api/agent-server-adapter.ts:134-136]().

Sources: [src/api/conversation-service/agent-server-conversation-service.types.ts:1-40](), [src/api/agent-server-adapter.ts:134-136](), [README.md:92-98]()

---

## Extensions, Skills, and Automations

### Skills
**Skills** are reusable agent capabilities bundled from `@openhands/extensions` [src/api/agent-server-adapter.ts:1-15](). They are injected into agent context during conversation startup so the SDK can perform trigger matching.

### Automations
**Automations** are background workflows and scheduled tasks managed by the automation backend [package.json:75-77](). They integrate with webhook events, GitHub issues, and messaging services.

Sources: [src/api/agent-server-adapter.ts:1-15](), [package.json:75-77]()

---

## Bridge: Code Entity Space to Natural Language Space

These diagrams map product concepts to specific TypeScript classes and API structures, bridging natural language spaces to code entities.

### Diagram: UI Concepts to Frontend Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Backend["Backend Local/Cloud"]
        NL_Conv["Conversation Lifecycle"]
        NL_Settings["LLM/Agent Profiles"]
        NL_Auth["Session API Key"]
    end

    subgraph "Code Entity Space"
        CE_Registry["BackendRegistry src/api/backend-registry/active-store.ts"]
        CE_ConvService["AgentServerConversationService src/api/conversation-service/agent-server-conversation-service.api.ts"]
        CE_Adapter["agent-server-adapter.ts"]
        CE_Auth["buildAuthHeaders src/api/backend-registry/auth.ts"]
    end

    NL_Backend --- CE_Registry
    NL_Conv --- CE_ConvService
    NL_Settings --- CE_Adapter
    NL_Auth --- CE_Auth
```
Sources: [src/api/backend-registry/active-store.ts:1-25](), [src/api/conversation-service/agent-server-conversation-service.api.ts:1-50](), [src/api/agent-server-adapter.ts:1-50]()

### Diagram: Request Payload Construction Flow
```mermaid
graph LR
    subgraph "Frontend Logic Space"
        FE_Adapter["agent-server-adapter.ts"]
        FE_StartReq["buildStartConversationRequest"]
        FE_ToApp["toAppConversation"]
    end

    subgraph "API / Wire Format Space"
        Wire_Payload["AppConversationStartRequest"]
        Wire_Direct["DirectConversationInfo"]
        Wire_Tags["Conversation Tags acpserver, source"]
    end

    FE_StartReq -->|"creates"| Wire_Payload
    Wire_Direct -->|"normalized by"| FE_ToApp
    FE_Adapter -->|"injects tags into"| Wire_Payload
```
Sources: [src/api/agent-server-adapter.ts:54-150](), [__tests__/api/agent-server-adapter.test.ts:143-200]()

---

## Data Flow: Backend Selection and Health

The `ActiveBackendContext` provides connection details across the application, while `toAppConversation` normalizes raw backend data for the UI.

```mermaid
sequenceDiagram
    participant UI as "BackendSelector"
    participant Registry as "BackendRegistry active-store.ts"
    participant Adapter as "agent-server-adapter.ts"
    participant API as "AgentServer"

    UI->>Registry: "setActiveSelection(id)"
    Registry->>Registry: "Update Active Store State"
    loop Health Check Polling
        Registry->>API: "GET /server_info"
        API-->>Registry: "200 OK + runtime_services"
    end
    API->>Adapter: "DirectConversationInfo"
    Adapter->>UI: "toAppConversation() Normalized"
```
Sources: [src/api/backend-registry/active-store.ts:1-30](), [src/api/agent-server-adapter.ts:54-150](), [src/api/conversation-service/agent-server-conversation-service.api.ts:1-50]()

---

# Page: Packaging and Distribution

# Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [README.md](README.md)
- [README.windows.md](README.windows.md)
- [__tests__/bin/agent-canvas.test.ts](__tests__/bin/agent-canvas.test.ts)
- [__tests__/scripts/runtime-services-info.test.ts](__tests__/scripts/runtime-services-info.test.ts)
- [bin/agent-canvas.mjs](bin/agent-canvas.mjs)
- [helm/agent-canvas/Chart.yaml](helm/agent-canvas/Chart.yaml)
- [scripts/runtime-services-info.mjs](scripts/runtime-services-info.mjs)

</details>



## Purpose and Scope

Agent Canvas (`@openhands/agent-canvas`) is the React/TypeScript frontend and unified client for the OpenHands ecosystem. It is distributed as a multi-purpose package functioning as a standalone web application, a command-line tool via `bin/agent-canvas.mjs`, a reusable component library through `src/lib/index.ts`, a containerized service, and an enterprise Helm chart (`helm/agent-canvas/`). This document details the packaging implementation, CLI runtime orchestration, runtime services discovery (`scripts/runtime-services-info.mjs`), library entrypoints, and release synchronization.

Sources: [bin/agent-canvas.mjs:1-12](), [scripts/runtime-services-info.mjs:1-22](), [helm/agent-canvas/Chart.yaml:1-17]()

---

## Distribution Channels

Agent Canvas packages its artifacts into several consumption formats:

1. **NPM Package (`@openhands/agent-canvas`)**: The primary registry distribution containing pre-built frontend static assets and the CLI binary [bin/agent-canvas.mjs:1-12]().
2. **CLI Binary (`agent-canvas`)**: Node-based executable script (`bin/agent-canvas.mjs`) that orchestrates the local stack via Python `uvx` runtimes [bin/agent-canvas.mjs:1-12]().
3. **Library Entrypoints**: Exposes core React components, hooks, stores, and utilities via `src/lib/index.ts`.
4. **Helm Chart & Containers**: Packaging for cloud-native deployment via `helm/agent-canvas/Chart.yaml` [helm/agent-canvas/Chart.yaml:1-17]().

Sources: [bin/agent-canvas.mjs:1-12](), [helm/agent-canvas/Chart.yaml:1-17]()

---

## The Agent Canvas CLI Binary (`bin/agent-canvas.mjs`)

The CLI entrypoint (`bin/agent-canvas.mjs`) provides an out-of-the-box local execution environment. It validates environment state, parses CLI flags (`--public`, `--frontend-only`, `--backend-only`, `--info`), and launches the underlying stack orchestrator (`scripts/dev-with-automation.mjs`) [bin/agent-canvas.mjs:26-179]().

### CLI Execution and Process Orchestration

Title: "CLI Stack Orchestration and Execution Flow"
```mermaid
graph TD
    CLI["bin/agent-canvas.mjs"] --> Parse["parseCliArgs()"]
    Parse --> CheckFlags{"checkFlags()"}
    CheckFlags -- "--version/-v" --> PrintVer["printVersionAndExit() [bin/agent-canvas.mjs:27]"]
    CheckFlags -- "--info" --> PrintInfo["printDefaultStackInfo() [bin/agent-canvas.mjs:32]"]
    CheckFlags -- "--help/-h" --> PrintHelp["printHelpAndExit() [bin/agent-canvas.mjs:58]"]
    CheckFlags -- "Standard Run" --> VerifyBuild{"existsSync(BUILD_DIR)"}
    VerifyBuild -- "Missing Build" --> ErrBuild["Exit 1: No build found [bin/agent-canvas.mjs:144]"]
    VerifyBuild -- "Valid Build" --> ImportMain["import('scripts/dev-with-automation.mjs')"]
    ImportMain --> RunMain["main({ staticMode: true, mode: 'agent-canvas', isPublic }) [bin/agent-canvas.mjs:167]"]
```
Sources: [bin/agent-canvas.mjs:26-179]()

### Authentication and Security Models
* **Local Mode (Default)**: Automatically provisions or uses `LOCAL_BACKEND_API_KEY`, injecting the session API key into the frontend HTML headers for zero-login local usage [bin/agent-canvas.mjs:69-72]().
* **Public Mode (`--public`)**: Omits automatic session key injection. The server requires an explicit `LOCAL_BACKEND_API_KEY` environment variable, and users must input the key directly in the web UI [bin/agent-canvas.mjs:72-74]().

Sources: [bin/agent-canvas.mjs:68-75]()

---

## Runtime Services Discovery (`scripts/runtime-services-info.mjs`)

To enable agents running inside sandboxes to interact with host services without hardcoding ports, `scripts/runtime-services-info.mjs` acts as the single source of truth for the `<RUNTIME_SERVICES>` block [scripts/runtime-services-info.mjs:1-22](). 

The `buildRuntimeServicesInfo(options)` function constructs a structured JSON descriptor exposing the `agent_server`, `ingress`, `frontend`, and `automation` endpoints from the agent's point of view [scripts/runtime-services-info.mjs:60-149]().

### Runtime Services Data Flow

Title: "Runtime Services Information Generation Flow"
```mermaid
graph LR
    Opts["buildRuntimeServicesInfo(options) [scripts/runtime-services-info.mjs:60]"] --> ResolveAgent["Resolve agentServerUrlResolved [scripts/runtime-services-info.mjs:78]"]
    ResolveAgent --> BuildObj["Construct services object [scripts/runtime-services-info.mjs:90]"]
    BuildObj --> CheckIngress["ingressPort defined? [scripts/runtime-services-info.mjs:99]"]
    BuildObj --> CheckFrontend["frontendPort defined? [scripts/runtime-services-info.mjs:109]"]
    BuildObj --> CheckAutomation["automation.url or port defined? [scripts/runtime-services-info.mjs:123]"]
    CheckAutomation --> OutJSON["Return JSON-serializable runtime_services info [scripts/runtime-services-info.mjs:144]"]
```
Sources: [scripts/runtime-services-info.mjs:60-149]()

---

## Library Entrypoints (`src/lib/index.ts`)

For consumers embedding Agent Canvas into custom React shells, the package exposes components, hooks, providers, and stores through `src/lib/index.ts`.

| Subsystem | Key Exported Symbols | Role / Target |
| :--- | :--- | :--- |
| **Providers** | `AgentServerUIProviders`, `AgentServerUIRoot`, `CloudOrganizationBoundary` | Root React context providers for agent connectivity and theme scoping |
| **Query Client** | `createAgentServerQueryClient`, `getDefaultQueryClient`, `queryClient` | TanStack Query client configuration for API caching and sync |
| **Internationalization** | `createAgentServerI18n`, `AvailableLanguages`, `translationResources` | Multi-language translation setup |
| **Theming** | `AGENT_SERVER_UI_DEFAULT_THEME`, `AGENT_SERVER_UI_SCOPE_ATTRIBUTE` | Styling tokens and DOM scoping attributes |
| **Extensions** | `CANVAS_EXTENSION_HOST_API_VERSION`, extension runtime types | Canvas extension hosting infrastructure |

Sources: [src/lib/index.ts:1-75]()

---

## Helm Chart and Kubernetes Deployment (`helm/agent-canvas/Chart.yaml`)

The Helm chart located at `helm/agent-canvas/` packages Agent Canvas for enterprise Kubernetes deployments [helm/agent-canvas/Chart.yaml:1-17]().

* **Deployment Structure**: Deploys the application as a `StatefulSet` with persistent volume claims to preserve conversation histories, user settings, and local workspace data across pod rescheduling [helm/agent-canvas/Chart.yaml:3-6]().
* **Version Alignment**: The chart's `appVersion` matches the published agent-canvas image version (`config/defaults.json`), enabling predictable upgrades via `--set image.tag=...` [helm/agent-canvas/Chart.yaml:10-16]().

Sources: [helm/agent-canvas/Chart.yaml:1-28]()

---

## Release Management and Version Synchronization

Release processes rely on manifest-driven versioning via `.release-please-manifest.json` and `package.json`.

* **Version Manifest**: Pinpoints package and chart versions to ensure synchrony across npm, Docker images (`ghcr.io/openhands/agent-canvas`), and Helm charts [.release-please-manifest.json:1-3]().
* **Quickstart Pinning**: Documentation and quickstart scripts (`README.md`, `README.windows.md`) reference explicit version tags synchronized during release preparation [README.md:99-100](), [README.windows.md:15-25]().

Sources: [.release-please-manifest.json:1-3](), [README.md:99-100](), [README.windows.md:15-25]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/local-stack-runtime/references/guide.md](.agents/skills/local-stack-runtime/references/guide.md)
- [config/defaults.json](config/defaults.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/check-sdk-version-sync.mjs](scripts/check-sdk-version-sync.mjs)

</details>



This guide walks through setting up and running **Agent Canvas** for the first time. It covers system prerequisites, installation paths, initial configuration, runtime modes, and agent onboarding. Agent Canvas serves as the React/TypeScript developer control center for OpenHands agents and automations [package.json:2-4]().

For detailed installation instructions across npm, Docker, Electron, and Helm, see [Installation](#2.1). For configuration files and authentication models, see [Configuration Basics](#2.2). For running scripts and runtime modes, see [Running Agent Canvas](#2.3). For configuring external ACP-compatible agents, see [.agents/skills/local-stack-runtime/references/guide.md]().

Sources: [package.json:2-4](), [config/defaults.json:1-7]()

## System Prerequisites and Overview

Agent Canvas requires specific runtime environments depending on the chosen distribution method. Node.js `>=24` is required for running the npm package or building from source [package.json:119-121](), while the Python `uv` utility manages the underlying `agent-server` and automation backends [config/defaults.json:11-14](). For sandboxed container execution, Docker or Docker Desktop is required [config/defaults.json:15-18]().

The following diagram maps the high-level system components to their respective code entities and entrypoints:

```mermaid
graph TD
    User["User Interaction"] --> CLI["bin/agent-canvas.mjs"]
    CLI --> Orchestrator["scripts/dev-safe.mjs"]
    
    subgraph "Backend Services"
        Orchestrator --> AgentServer["openhands-agent-server"]
        Orchestrator --> Automation["openhands-automation"]
    end

    subgraph "Proxy and Frontend"
        Orchestrator --> Ingress["scripts/ingress.mjs"]
        Orchestrator --> ViteServer["vite (react-router dev)"]
    end

    Ingress -- "Proxy Port 8000" --> Browser["Browser UI"]
    AgentServer -- "Port 18000" --> Ingress
    Automation -- "Port 18001" --> Ingress
    ViteServer -- "Port 3001" --> Ingress
```
Sources: [package.json:16-18](), [config/defaults.json:19-25]()

## Installation Summary

Agent Canvas can be installed via multiple channels depending on whether you want a local bare-metal setup, a secure Docker container, a native desktop application, or a Kubernetes deployment [package.json:75-116](). 

- **npm Package**: Installs globally via `npm install -g @openhands/agent-canvas` and runs via the `agent-canvas` CLI binary [package.json:65-67]().
- **Docker Image**: Runs inside an isolated container using `ghcr.io/openhands/agent-canvas` with mounted projects directories [config/defaults.json:15-18]().
- **Electron Desktop App**: Provides a native desktop application wrapper built around the frontend and bundled binaries [package.json:110-116]().
- **Helm Chart**: Deploys the stack onto Kubernetes clusters using the `helm/agent-canvas` chart [helm/agent-canvas/Chart.yaml]().

For detailed instructions, see [Installation](#2.1).

Sources: [package.json:65-67](), [package.json:110-116](), [config/defaults.json:15-18]()

## Configuration Basics

The system relies on centralized configuration defaults and environment variables to manage security tokens, encryption keys, and service ports [config/defaults.json:1-50](). 

- **Version Synchronization**: The single source of truth for version pins (`agentServer`, `agentCanvas`, and `automation`) is maintained in `config/defaults.json` [config/defaults.json:3-7]().
- **Session API Keys**: Session authentication is handled via `LOCAL_BACKEND_API_KEY` or persisted automatically in configuration paths [config/defaults.json:26-30]().
- **Encryption**: Sensitive settings and secrets are secured using configuration management parameters defined in the core workspace [config/defaults.json:35-40]().

For comprehensive configuration options, build-time `VITE_*` variables, and authentication models, see [Configuration Basics](#2.2).

Sources: [config/defaults.json:1-50]()

## Running Agent Canvas

Runtime execution is governed by specific script targets defined in `package.json` [package.json:75-96]() and orchestrated by process managers [.agents/skills/local-stack-runtime/references/guide.md](). 

The execution routing and process orchestration flow can be visualized as follows:

```mermaid
graph LR
    subgraph "Process Entrypoints"
        DevScript["package.json: scripts.dev"]
        StaticScript["package.json: scripts.dev:static"]
    end

    subgraph "Orchestration & Routing Layer"
        DevWithAuto["scripts/dev-with-automation.mjs"]
        DevSafe["scripts/dev-safe.mjs"]
        IngressProxy["scripts/ingress.mjs"]
    end

    subgraph "Runtime Backends"
        AgentSrv["openhands-agent-server"]
        AutoSrv["openhands-automation"]
    end

    DevScript --> DevWithAuto
    DevWithAuto --> DevSafe
    DevSafe --> IngressProxy
    DevSafe --> AgentSrv
    DevSafe --> AutoSrv
    StaticScript --> IngressProxy
```

- **Runtime Modes**: Supports full development (`npm run dev`), minimal bare-metal (`npm run dev:minimal`), static distribution (`npm run dev:static`), and mock data mode (`npm run dev:mock`) [package.json:75-81]().
- **Port Management**: Default ports are allocated for the ingress proxy (`8000`), agent server (`18000`), and automation backend (`18001`) [config/defaults.json:19-25]().

For detailed script workflows and environment variables, see [Running Agent Canvas](#2.3).

Sources: [package.json:75-96](), [config/defaults.json:19-25]()

## ACP Agent Setup

Agent Canvas natively supports the open-source OpenHands agent but extends its architecture to any third-party coding agent that conforms to the **Agent-Client Protocol (ACP)** [.agents/skills/local-stack-runtime/references/guide.md](). 

- **Protocol Integration**: Configures client tool mapping and authentication parameters through the agent server adapter layer [scripts/check-sdk-version-sync.mjs:103-114]().
- **Authentication Modes**: Supports provider-specific API keys, environment injections, and onboarding workflows for external containerized ACP agents [scripts/check-sdk-version-sync.mjs:76-80]().

For step-by-step onboarding, provider configuration, and Docker-based ACP examples, see [ACP Agent Setup](#2.4).

Sources: [scripts/check-sdk-version-sync.mjs:76-114](), [.agents/skills/local-stack-runtime/references/guide.md]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/local-stack-runtime/references/guide.md](.agents/skills/local-stack-runtime/references/guide.md)
- [.release-please-manifest.json](.release-please-manifest.json)
- [README.md](README.md)
- [README.windows.md](README.windows.md)
- [config/defaults.json](config/defaults.json)
- [helm/agent-canvas/Chart.yaml](helm/agent-canvas/Chart.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/check-sdk-version-sync.mjs](scripts/check-sdk-version-sync.mjs)

</details>



## Purpose and Scope
This page covers the technical setup and installation methods for Agent Canvas across multiple deployment targets: global npm CLI, Docker sandboxed environments, Electron desktop applications, and Kubernetes clusters via Helm. It details the runtime requirements, including Node.js version constraints and Python `uv`/`uvx` package management dependencies.

Sources: [package.json:19-21](), [config/defaults.json:3-14](), [README.md:50-57]()

---

## Prerequisites

*   **Node.js**: Version `24` or later is strictly required for running the frontend orchestration scripts and the local stack [package.json:19-21]().
*   **Python Package Manager (`uv`)**: The Python backend (`openhands-agent-server`) is managed via `uv`. Launch scripts utilize `uvx` to execute the server without requiring manual virtual environment configuration [README.md:67]().
*   **Docker**: Required for local or production containerized deployments to protect the host filesystem inside an isolated sandbox [README.md:83-88]().

Sources: [package.json:19-21](), [README.md:67-88]()

---

## Installation Methods

### Method 1: NPM (Global CLI)
The quickest local setup method installs Agent Canvas globally from the npm registry, exposing the `agent-canvas` binary.

```sh
npm install -g @openhands/agent-canvas
agent-canvas
```

**Implementation Details:**
The CLI binary entry point maps to `bin/agent-canvas.mjs` [package.json:16-18](). When executed, it bootstraps the multi-service local stack:
1.  **Ingress Proxy**: Routes incoming HTTP and WebSocket traffic [scripts/ingress.mjs]().
2.  **Agent Server**: Downloads and launches `openhands-agent-server` [config/defaults.json:4]() dynamically via `uvx`.
3.  **Automation Backend**: Starts the background worker service `openhands-automation` [config/defaults.json:6]().
4.  **Frontend**: Serves the built React application using `sirv-cli` [package.json:84]().

Sources: [package.json:16-18](), [package.json:84](), [README.md:70-80](), [config/defaults.json:3-7]()

### Method 2: Docker (Sandboxed)
For secure isolation, the unified Docker image bundles the frontend, ingress proxy, agent-server, and automation backend into a single container [helm/agent-canvas/Chart.yaml:3-6]().

```sh
export PROJECTS_PATH="$HOME/projects"
mkdir -p "$PROJECTS_PATH" "$HOME/.openhands"

docker run -it --rm \
  -p 127.0.0.1:8000:8000 \
  -e AGENT_CANVAS_ALLOW_LAN_SESSION_KEY=true \
  -v "$HOME/.openhands:/home/openhands/.openhands" \
  -v "${PROJECTS_PATH}:/projects" \
  ghcr.io/openhands/agent-canvas:1.34.0
```

Windows PowerShell instructions are detailed separately in [README.windows.md:14-26]().

Title: Stack Component Routing Architecture
```mermaid
graph TD
    subgraph "Docker_Container [ghcr.io/openhands/agent-canvas]"
        IngressProxy["Ingress Proxy (scripts/ingress.mjs)"]
        StaticServer["Static Server (sirv-cli)"]
        AgentServer["Agent Server (openhands-agent-server)"]
        AutomationBackend["Automation Backend (openhands-automation)"]
        
        IngressProxy -- "/api/*" --> AgentServer
        IngressProxy -- "/api/automation/*" --> AutomationBackend
        IngressProxy -- "/*" --> StaticServer
    end
    
    HostBrowser["Host Browser"] -- "Port 8000" --> IngressProxy
    VolumeOH["~/.openhands"] -.-> AgentServer
    VolumeProj["/projects"] -.-> AgentServer
```
Sources: [README.md:89-101](), [config/defaults.json:15-21](), [README.windows.md:14-26](), [helm/agent-canvas/Chart.yaml:3-6]()

### Method 3: Electron Desktop App
Agent Canvas compiles into a native desktop wrapper for macOS and Windows.

**Build and Packaging Flow:**
1.  **Frontend Compile**: `npm run build:app` generates production static assets [package.json:106]().
2.  **Runtime Fetching**: `scripts/download-uv.mjs` and `scripts/download-node.mjs` pull platform-specific binaries into resources [package.json:114-115]().
3.  **Electron Builder**: `electron-builder` packages the application bundle using `electron-builder.config.mjs` [package.json:112]().

The desktop shell executes `electron/main.mjs`, presenting loading screens while the local agent server process spins up.

Sources: [package.json:106-115](), [package.json:112]()

### Method 4: Helm Chart (Kubernetes)
For multi-user or enterprise setups, the Helm chart located under `helm/agent-canvas/` deploys the stack to Kubernetes [helm/agent-canvas/Chart.yaml:1-6]().

*   **StatefulSet**: Manages persistent storage claims for conversation histories and workspace volumes [helm/agent-canvas/Chart.yaml:1-6]().
*   **Ingress**: Exposes the unified proxy service to external networks.
*   **RBAC**: Grants scoped permissions if agents interact directly with the Kubernetes API.

Sources: [helm/agent-canvas/Chart.yaml:1-28]()

---

## Service Orchestration & Dependencies

### Version Matrix
The version pins and dependency specifications are centrally managed in `config/defaults.json`:

| Component | Default Version | Package Identifier |
|-----------|-----------------|--------------------|
| Agent Server | `1.59.0` | `openhands-agent-server` [config/defaults.json:4](), [config/defaults.json:36]() |
| Automation | `1.26.1` | `openhands-automation` [config/defaults.json:6](), [config/defaults.json:37]() |
| Agent Canvas | `1.34.0` | `@openhands/agent-canvas` [config/defaults.json:5]() |

Sources: [config/defaults.json:3-50]()

### Python Execution via `uvx`
The CLI orchestration scripts construct `uvx` execution commands to spin up the Python backend safely without polluting global Python environments [.agents/skills/local-stack-runtime/references/guide.md:93]().

Title: CLI Startup Sequence
```mermaid
sequenceDiagram
    participant User
    participant CLI as "agent-canvas (bin/agent-canvas.mjs)"
    participant Orchestrator as "scripts/dev-safe.mjs"
    participant UV as "uvx"
    participant AgentServer as "openhands-agent-server"

    User->>CLI: Run agent-canvas
    CLI->>Orchestrator: spawnProcess()
    Orchestrator->>UV: uvx --with ... openhands-agent-server==1.59.0
    UV->>AgentServer: Start Python Process
    AgentServer-->>CLI: API Ready on Port 18000
```
Sources: [config/defaults.json:3-14](), [.agents/skills/local-stack-runtime/references/guide.md:93]()

---

# Page: Configuration Basics

# Configuration Basics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/local-stack-runtime/references/guide.md](.agents/skills/local-stack-runtime/references/guide.md)
- [__tests__/scripts/dev-safe.test.ts](__tests__/scripts/dev-safe.test.ts)
- [__tests__/scripts/dev-static.test.ts](__tests__/scripts/dev-static.test.ts)
- [__tests__/scripts/dev-with-automation.test.ts](__tests__/scripts/dev-with-automation.test.ts)
- [config/defaults.json](config/defaults.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/check-sdk-version-sync.mjs](scripts/check-sdk-version-sync.mjs)
- [scripts/dev-safe.mjs](scripts/dev-safe.mjs)
- [scripts/dev-static.mjs](scripts/dev-static.mjs)
- [scripts/dev-with-automation.mjs](scripts/dev-with-automation.mjs)

</details>



This page documents the configuration system for Agent Canvas, covering environment variables (`.env.sample`), centralized defaults (`config/defaults.json`), build-time `VITE_*` variables, agent-server configuration parameters, and the `LOCAL_BACKEND_API_KEY` / public mode authentication model.

## Configuration Architecture

Agent Canvas employs a multi-layered configuration strategy spanning build-time compilation (Vite), orchestration scripts (`scripts/dev-safe.mjs`, `scripts/dev-with-automation.mjs`), and runtime environment parameters.

```mermaid
graph TD
    DEFAULTS["config/defaults.json"] -->|Read by| DEV_SAFE["scripts/dev-safe.mjs"]
    DEFAULTS -->|Read by| DEV_AUTO["scripts/dev-with-automation.mjs"]
    ENV_SAMPLE[".env.sample"] -->|Copied to| DOT_ENV[".env file"]
    DOT_ENV -->|Loaded via --env-file| DEV_AUTO
    
    DEV_SAFE -->|Persists key via getOrCreatePersistedApiKey| API_KEY_FILE["~/.openhands/agent-canvas/api-key.txt"]
    DEV_SAFE -->|Injects var| VITE_ENV["VITE_SESSION_API_KEY"]
    
    INGRESS["scripts/ingress.mjs"] -->|Injects Globals| HTML["index.html"]
    VITE_ENV -->|Consumed by| VITE_CONFIG["vite.config.ts"]
```
*Figure 1: Configuration flow linking centralized defaults, environment templates, and orchestration scripts.*

Sources: [config/defaults.json:1-50](), [scripts/dev-safe.mjs:32-106]()

## Centralized Defaults (`config/defaults.json`)

The `config/defaults.json` file acts as the single source of truth for version pins, port mappings, and state directory paths across npm, Docker, and Helm installations [config/defaults.json:1-2]().

| Category | Key | Value | Description |
| :--- | :--- | :--- | :--- |
| **Versions** | `agentServer` | `1.59.0` | Pinned version of the Python backend service [config/defaults.json:4-4]() |
| | `agentCanvas` | `1.34.0` | Pinned version of Agent Canvas frontend [config/defaults.json:5-5]() |
| | `automation` | `1.26.1` | Pinned version of the automation backend [config/defaults.json:6-6]() |
| **Ports** | `proxy` | `8000` | Ingress proxy port serving the unified stack [config/defaults.json:22-22]() |
| | `agentServer` | `18000` | Internal default port for `agent-server` [config/defaults.json:20-20]() |
| | `automation` | `18001` | Internal default port for the automation service [config/defaults.json:21-21]() |
| | `vscode` | `8001` | Internal port for the bundled code server [config/defaults.json:23-24]() |
| **Paths** | `stateSubdir` | `agent-canvas` | Subdirectory under `~/.openhands` for local state [config/defaults.json:27-27]() |
| | `vscodeBasePath`| `/vscode` | Path prefix for the embedded VS Code editor [config/defaults.json:31-33]() |

Sources: [config/defaults.json:1-50]()

## Environment Variables and `.env.sample`

Environment configurations are templated in `.env.sample` and loaded during development scripts using Node's built-in `--env-file-if-exists` option [package.json:76-79]().

### Backend and Proxy Connection
*   `VITE_BACKEND_HOST`: Host and port used by the Vite dev proxy.
*   `VITE_BACKEND_BASE_URL`: Agent Server base URL [.agents/skills/local-stack-runtime/references/guide.md:5-5]().
*   `VITE_SESSION_API_KEY`: Optional session authentication key [.agents/skills/local-stack-runtime/references/guide.md:6-6]().
*   `VITE_WORKING_DIR`: Default workspace path sent when starting conversations [.agents/skills/local-stack-runtime/references/guide.md:7-7]().
*   `VITE_ENABLE_BROWSER_TOOLS`: Controls whether the agent-server launches with the browser tool set enabled [.agents/skills/local-stack-runtime/references/guide.md:8-8]().

### Build-Time Variables (`VITE_*`)
Variables prefixed with `VITE_` are baked into the frontend bundle at build time:
*   `VITE_SESSION_API_KEY`: Authentication key matched against the backend session key.
*   `VITE_WORKING_DIR`: Base directory for per-conversation working directories.
*   `VITE_MOCK_API`: Enables API mocking via MSW.

Sources: [.agents/skills/local-stack-runtime/references/guide.md:1-11](), [package.json:76-79]()

## Authentication Model: `LOCAL_BACKEND_API_KEY` & Public Mode

Agent Canvas secures communication between the frontend, ingress proxy, and backend agent servers using session API keys passed via headers or query tokens.

### Key Generation and Persistence
The orchestration layer manages session keys using utility functions defined in `scripts/dev-safe.mjs`:
*   `generateRandomApiKey()`: Generates a cryptographically secure 256-bit hex string (64 characters) via `crypto.randomBytes` [scripts/dev-safe.mjs:72-74]().
*   `getOrCreatePersistedApiKey()`: Reads or generates a fallback API key stored at `~/.openhands/agent-canvas/api-key.txt` with restricted file permissions (`0o600`) [scripts/dev-safe.mjs:148-180]().
*   `DEFAULT_SECRET_KEY_PATH`: Defines the path for `OH_SECRET_KEY` persistence under `~/.openhands/agent-canvas/secret-key.txt` to share encryption keys between local dev and Docker sandboxes [scripts/dev-safe.mjs:101-106]().

```mermaid
sequenceDiagram
    participant FE as "Browser (Frontend)"
    participant IN as "Ingress Proxy (scripts/ingress.mjs)"
    participant AS as "Agent Server (openhands-agent-server)"

    Note over FE: VITE_SESSION_API_KEY injected via vite.config.ts
    FE->>IN: HTTP Request + X-Session-API-Key: [LOCAL_BACKEND_API_KEY]
    IN->>AS: Proxied Request + X-Session-API-Key: [LOCAL_BACKEND_API_KEY]
    Note over AS: Validates against OPENHANDS_AUTOMATION_API_KEY
    AS-->>FE: HTTP 200 OK / Event Stream
```
*Figure 2: Authentication flow mapping frontend requests through the ingress proxy to the agent server.*

Sources: [scripts/dev-safe.mjs:72-180]()

---

# Page: Running Agent Canvas

# Running Agent Canvas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/bin/agent-canvas.test.ts](__tests__/bin/agent-canvas.test.ts)
- [__tests__/scripts/dev-safe.test.ts](__tests__/scripts/dev-safe.test.ts)
- [__tests__/scripts/dev-static.test.ts](__tests__/scripts/dev-static.test.ts)
- [__tests__/scripts/dev-with-automation.test.ts](__tests__/scripts/dev-with-automation.test.ts)
- [__tests__/scripts/runtime-services-info.test.ts](__tests__/scripts/runtime-services-info.test.ts)
- [bin/agent-canvas.mjs](bin/agent-canvas.mjs)
- [scripts/dev-safe.mjs](scripts/dev-safe.mjs)
- [scripts/dev-static.mjs](scripts/dev-static.mjs)
- [scripts/dev-with-automation.mjs](scripts/dev-with-automation.mjs)
- [scripts/runtime-services-info.mjs](scripts/runtime-services-info.mjs)

</details>



## Purpose and Scope
This page documents all runtime modes and execution environments for Agent Canvas (`@openhands/agent-canvas`), covering local development (`dev`, `dev:minimal`, `dev:static`, `dev:mock`), desktop packaging (`desktop`), containerized deployments (`Docker`), port allocations, ingress proxy routing, session API keys, and UI access patterns.

Sources: [bin/agent-canvas.mjs:3-12](), [scripts/dev-safe.mjs:1-30](), [scripts/dev-with-automation.mjs:1-25]()

---

## Runtime Modes Overview

Agent Canvas provides multiple execution modes tailored for different development workflows, resource constraints, and deployment topologies. All local and production runtimes rely on an ingress proxy to consolidate services under a single port.

| Runtime Mode | NPM Script / Command | Target Use Case | Orchestration Script / Binary |
|---|---|---|---|
| **Full Dev** | `npm run dev` | Local development with automation backend | `scripts/dev-with-automation.mjs` [scripts/dev-with-automation.mjs:1-15]() |
| **Minimal Dev** | `npm run dev:minimal` | Resource-constrained or agent-server-only work | `scripts/dev-safe.mjs` [scripts/dev-safe.mjs:1-25]() |
| **Static Dev** | `npm run dev:static` | Production build testing with live backend | `scripts/dev-static.mjs` [scripts/dev-static.mjs:1-17]() |
| **CLI Production** | `npx @openhands/agent-canvas` | Standalone local execution via npm package | `bin/agent-canvas.mjs` [bin/agent-canvas.mjs:1-13]() |
| **Docker** | `docker run ...` | Isolated self-hosted production deployment | `scripts/runtime-services-info.mjs` [scripts/runtime-services-info.mjs:1-18]() |

Sources: [bin/agent-canvas.mjs:1-12](), [scripts/dev-safe.mjs:1-25](), [scripts/dev-static.mjs:1-17](), [scripts/dev-with-automation.mjs:1-15]()

---

## Development Stack Orchestration & Code Entities

The development runtimes are coordinated by Node.js orchestration scripts that perform port discovery, cryptographic session key generation, process tree supervision, and environment injection.

```mermaid
flowchart TD
    CLI["CLIEntry bin/agent-canvas.mjs"] -->|Spawns| DevAutomation["DevAutomation scripts/dev-with-automation.mjs"]
    DevAutomation -->|Allocates Ports via| FindFreePort["findFreePort scripts/dev-safe.mjs"]
    DevAutomation -->|Persists API Key via| GetApiKey["getOrCreatePersistedApiKeyFile scripts/dev-safe.mjs"]
    DevAutomation -->|Spawns Backend via| BuildCommand["buildAgentServerCommand scripts/dev-safe.mjs"]
    DevAutomation -->|Builds Runtime Info via| BuildInfo["buildRuntimeServicesInfo scripts/runtime-services-info.mjs"]

    subgraph "Code Entity Space"
        CLIEntry["bin/agent-canvas.mjs"]
        DevSafe["scripts/dev-safe.mjs"]
        DevAuto["scripts/dev-with-automation.mjs"]
        RuntimeInfo["scripts/runtime-services-info.mjs"]
    end

    DevAuto -.-> DevSafe
    DevAuto -.-> RuntimeInfo
```

### Key Functions and Lifecycle Management
- **Port Discovery**: `findFreePort` and `findFreePorts` verify availability on preferred ports (defined in `config/defaults.json`), automatically falling back to OS-assigned ephemeral ports if collisions occur [__tests__/scripts/dev-safe.test.ts:56-96]().
- **Authentication Seeding**: `getOrCreatePersistedApiKeyFile` generates a 256-bit hex string stored in `~/.openhands/agent-canvas/api-key.txt` with `0o600` permissions, ensuring stable session tokens across restarts [scripts/dev-safe.mjs:72-180]().
- **Process Supervision**: Shutdown hook registries and process utilities monitor child process lifecycles (`signalProcessTree`), ensuring Python backends spawned via `uvx` or `uv run` are cleanly terminated when the Node.js parent exits [scripts/dev-safe.mjs:21-25](), [scripts/dev-with-automation.mjs:87-94]().

Sources: [scripts/dev-safe.mjs:21-180](), [scripts/dev-with-automation.mjs:87-94](), [__tests__/scripts/dev-safe.test.ts:56-96]()

---

## Ingress Proxy and Port Assignments

Agent Canvas centralizes ingress through a single port (default `8000`), routing requests to underlying services based on URL path prefixes.

```mermaid
flowchart TD
    Client["BrowserClient Browser"] -->|HTTP/WS requests| Ingress["IngressProxy scripts/ingress.mjs"]
    
    Ingress -->|"/api/automation/*"| Automation["AutomationBackend scripts/dev-with-automation.mjs"]
    Ingress -->|"/api/* & /sockets/*"| AgentServer["AgentServer scripts/dev-safe.mjs"]
    Ingress -->|"/*"| Frontend["ViteOrStaticServer scripts/static-server.mjs"]

    subgraph "Code Entity Space"
        IngressScript["scripts/ingress.mjs"]
        DevSafeScript["scripts/dev-safe.mjs"]
        DevAutoScript["scripts/dev-with-automation.mjs"]
        StaticServerScript["scripts/static-server.mjs"]
    end

    Ingress -.-> IngressScript
    AgentServer -.-> DevSafeScript
    Automation -.-> DevAutoScript
    Frontend -.-> StaticServerScript
```

### Port Assignments and Configuration
Port assignments and default versions are centralized in `config/defaults.json` and parsed by orchestration scripts [scripts/dev-safe.mjs:32-39]():

| Service Name | Default Port | Module / Script | Description |
|---|---|---|---|
| **Ingress Proxy** | `8000` | `scripts/ingress.mjs` [scripts/dev-with-automation.mjs:9-15]() | Unified entry point for UI, APIs, and WebSockets. |
| **Agent Server** | `18000` | `scripts/dev-safe.mjs` [scripts/dev-safe.mjs:41]() | Python backend managing agent execution and LLM interactions. |
| **Automation Backend** | `18001` | `scripts/dev-with-automation.mjs` [scripts/dev-with-automation.mjs:115]() | Python backend handling scheduled tasks and webhook triggers. |
| **Frontend Server** | `3001` | `scripts/static-server.mjs` / Vite [scripts/dev-safe.mjs:47]() | Static build hosting or Vite dev server instance. |

Sources: [scripts/dev-safe.mjs:32-49](), [scripts/dev-with-automation.mjs:9-15](), [scripts/dev-with-automation.mjs:110-117]()

---

## Authentication and Security Models

Agent Canvas supports multiple authentication and scoping models depending on deployment requirements:
- **Local Auto-Generated Mode**: By default, `getOrCreatePersistedApiKeyFile` provisions a session token that is automatically injected into the frontend HTML templates, eliminating manual login prompts during local development [scripts/dev-safe.mjs:72-106](), [bin/agent-canvas.mjs:68-71]().
- **Public Mode (`--public`)**: Enabled via the `--public` flag in `bin/agent-canvas.mjs`, requiring `LOCAL_BACKEND_API_KEY` to be exported. The session key is withheld from the frontend bundle, forcing users to authenticate explicitly in the UI modal [bin/agent-canvas.mjs:72-75]().
- **LAN Session Key Policy**: Non-loopback binding (`--host 0.0.0.0` or `::`) disables automatic credential injection unless explicitly opted in via `--allow-lan-session-key` [bin/agent-canvas.mjs:78-84](), [__tests__/scripts/dev-static.test.ts:12-17]().

Sources: [bin/agent-canvas.mjs:68-84](), [scripts/dev-safe.mjs:72-106](), [__tests__/scripts/dev-static.test.ts:12-17]()

---

## Production Runtimes: CLI, Docker, and Desktop

### CLI Distribution (`bin/agent-canvas.mjs`)
The `@openhands/agent-canvas` npm package exposes a binary entry point (`bin/agent-canvas.mjs`) that executes the static production stack [bin/agent-canvas.mjs:1-12](). It supports parameters such as `--frontend-only`, `--backend-only`, `--public`, and `--port`, validating build artifacts before spawning the backend processes [bin/agent-canvas.mjs:54-155]().

### Runtime Services Metadata (`scripts/runtime-services-info.mjs`)
To allow agents running inside sandboxes to discover host endpoints, `buildRuntimeServicesInfo` constructs a JSON structure describing reachable services (`agent_server`, `ingress`, `frontend`, `automation`) [scripts/runtime-services-info.mjs:1-60](). This is injected into `/server_info` and exposed to agent sessions [scripts/runtime-services-info.mjs:1-15]().

Sources: [bin/agent-canvas.mjs:1-155](), [scripts/runtime-services-info.mjs:1-60]()

---

# Page: ACP Agent Setup

# ACP Agent Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md](.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md)
- [__tests__/api/agent-server-adapter.test.ts](__tests__/api/agent-server-adapter.test.ts)
- [__tests__/api/agent-server-conversation-service.test.ts](__tests__/api/agent-server-conversation-service.test.ts)
- [__tests__/hooks/mutation/use-create-conversation.test.tsx](__tests__/hooks/mutation/use-create-conversation.test.tsx)
- [__tests__/hooks/mutation/use-switch-acp-model.test.tsx](__tests__/hooks/mutation/use-switch-acp-model.test.tsx)
- [__tests__/hooks/mutation/use-switch-llm-profile.test.tsx](__tests__/hooks/mutation/use-switch-llm-profile.test.tsx)
- [__tests__/hooks/use-chat-input-llm-profile-state.test.tsx](__tests__/hooks/use-chat-input-llm-profile-state.test.tsx)
- [src/api/agent-server-adapter.ts](src/api/agent-server-adapter.ts)
- [src/api/conversation-service/agent-server-conversation-service.api.ts](src/api/conversation-service/agent-server-conversation-service.api.ts)
- [src/components/features/chat/components/chat-input-model.tsx](src/components/features/chat/components/chat-input-model.tsx)
- [src/hooks/mutation/use-create-conversation.ts](src/hooks/mutation/use-create-conversation.ts)
- [src/types/settings.ts](src/types/settings.ts)

</details>



## Purpose and Scope
The purpose of this section is to explain the Agent Client Protocol (ACP), supported providers, authentication modes, onboarding workflows for ACP agents, Docker-based deployments, and container examples within the Agent Canvas codebase. ACP agents run as external subprocesses (such as Claude Code, Codex, Gemini CLI, Pi, or OpenCode) rather than using OpenHands' built-in LLM-driven agent [docs/ACP_AGENTS.md:3-5]().

Sources: [docs/ACP_AGENTS.md:3-5]()

## System Architecture and Data Flow

In an ACP configuration, the Agent Server acts as a proxy, managing the lifecycle of the ACP subprocess and handling credential injection into the subprocess environment [docs/ACP_AGENTS.md:29-32](). The communication flow is handled via JSON-RPC over stdio.

### ACP Communication Flow
```mermaid
flowchart LR
    subgraph Browser ["Browser Space"]
        UI["ChooseAgentStep<br/>(src/components/features/onboarding/steps/choose-agent-step.tsx)"]
        SecStep["SetupAcpSecretsStep<br/>(src/components/features/onboarding/steps/setup-acp-secrets-step.tsx)"]
    end

    subgraph Server ["Server Space"]
        AS["Agent Server Process"]
        AcpSvc["AcpService<br/>(src/api/acp-service/acp-service.api.ts)"]
        BashCl["BashClient<br/>(@openhands/typescript-client)"]
        AcpCl["ACPClient<br/>(@openhands/typescript-client)"]
        
        subgraph Subprocess ["Subprocess Execution"]
            AGENT["ACP Subprocess<br/>(stdio JSON-RPC)"]
        end
    end

    subgraph LLM ["LLM Space"]
        PROV["Anthropic / OpenAI / Google"]
    end

    UI -- "PATCH /api/settings" --> AS
    SecStep -- "AcpService.getAuthStatus" --> AcpSvc
    AcpSvc -- "BashClient.executeCommand" --> BashCl
    BashCl -- "probe command" --> AGENT
    AS -- "ACPClient.discoverModels" --> AcpCl
    AcpCl -- "spawn + JSON-RPC" --> AGENT
    AGENT -- "HTTPS API calls" --> PROV
```
Sources: [docs/ACP_AGENTS.md:17-27](), [src/api/acp-service/acp-service.api.ts:110-134](), [src/components/features/onboarding/steps/choose-agent-step.tsx:103-146]()

## Supported Providers

Provider configurations are defined in the Python SDK registry (`openhands.sdk.settings.acp_providers`, mirrored into `@openhands/typescript-client`) and enriched with UI metadata in `src/constants/acp-providers.ts` [docs/ACP_AGENTS.md:35-39](). 

| Provider | Key | Default Command | Local Only |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `claude-code` | `npx -y @agentclientprotocol/claude-agent-acp` | No |
| **Codex** | `codex` | `npx -y @agentclientprotocol/codex-acp` | No |
| **Gemini CLI** | `gemini-cli` | `npx -y @google/gemini-cli --acp` | No |
| **Pi** | `pi` | `npx -y --package=pi-acp --package=@earendil-works/pi-coding-agent pi-acp` | Yes |
| **OpenCode** | `opencode` | `npx -y opencode-ai acp` | Yes |

Pi and OpenCode are offered on **local** backends only; OpenHands Cloud runs only Claude Code, Codex, and Gemini CLI [docs/ACP_AGENTS.md:49-51]().

Sources: [src/constants/acp-providers.ts:133-155](), [docs/ACP_AGENTS.md:41-48]()

## Authentication Modes

ACP agents support two primary authentication paths. The Agent Server prioritizes existing sessions on the host machine over provided API keys [docs/ACP_AGENTS.md:60-66]().

1. **Subscription Login (Priority):** Reuses credentials from the provider's native CLI (e.g., `~/.claude/.credentials.json`, macOS Keychain, or `~/.codex/auth.json`) [docs/ACP_AGENTS.md:68-82](). When the Agent Server runs on the same machine, `AcpService.getAuthStatus` detects these automatically [src/api/acp-service/acp-service.api.ts:110-118]().
2. **API Key / Secrets:** Used when no host login is found (common in Docker/Cloud). Secrets are stored as global secrets in the Agent Server and exported as environment variables to the ACP subprocess [docs/ACP_AGENTS.md:72-74]().

### Credential Requirements per Provider
The frontend collects specific credentials required for containerized environments via `useAcpCredentialForm` [__tests__/constants/acp-providers.test.ts:88-132]().

| Provider | Primary Secret (Env Var) | Secondary / Container Secrets |
| :--- | :--- | :--- |
| **Claude Code** | `ANTHROPIC_API_KEY` | `CLAUDE_CODE_OAUTH_TOKEN`, `ANTHROPIC_BASE_URL` |
| **Codex** | `OPENAI_API_KEY` | `CODEX_AUTH_JSON`, `OPENAI_BASE_URL` |
| **Gemini CLI** | `GEMINI_API_KEY` | `GOOGLE_APPLICATION_CREDENTIALS_JSON`, `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION` |
| **Pi** | `ANTHROPIC_API_KEY` | `PI_AUTH_JSON` |
| **OpenCode** | `OPENCODE_API_KEY` | `OPENCODE_AUTH_CONTENT` |

Sources: [src/constants/acp-providers.ts:129-155](), [__tests__/constants/acp-providers.test.ts:93-131]()

## Onboarding Flow

The onboarding modal guides users through ACP setup via a multi-step wizard [src/components/features/onboarding/steps/choose-agent-step.tsx:103-146]().

### ACP Onboarding State Machine
```mermaid
stateDiagram-v2
    [*] --> ChooseAgentStep: "User selects agent kind"
    
    state ChooseAgentStep {
        ChooseAgentStep --> SaveSettings: "buildAcpAgentSettingsDiff"
    }

    ChooseAgentStep --> SetupAcpSecretsStep: "If ACP provider chosen"
    
    state SetupAcpSecretsStep {
        direction TB
        Probe: "AcpService.getAuthStatus<br/>(src/api/acp-service/acp-service.api.ts)"
        Form: "useAcpCredentialForm<br/>(src/hooks/use-acp-credential-form.ts)"
        Gate: "backendRequiresAcpCredentials<br/>(src/components/features/onboarding/steps/setup-acp-secrets-step.tsx)"
        Probe --> Gate
        Form --> Gate
    }

    SetupAcpSecretsStep --> SayHelloStep: "Secrets saved via SecretsService"
    SayHelloStep --> [*]: "Conversation initialized"
```
Sources: [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md:24-25](), [src/components/features/onboarding/steps/choose-agent-step.tsx:121-146](), [src/components/features/onboarding/steps/setup-acp-secrets-step.tsx:58-135](), [src/api/acp-service/acp-service.api.ts:110-118]()

### Key Components
* **`ChooseAgentStep`**: Renders agent options derived from the registry and persists selection using `buildAcpAgentSettingsDiff` [src/components/features/onboarding/steps/choose-agent-step.tsx:81-124]().
* **`SetupAcpSecretsStep`**: Uses `useAcpAuthStatus` to probe the backend for existing logins [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md:24](). If `backendRequiresAcpCredentials` returns true, the "Next" button is blocked until credentials are provided [src/components/features/onboarding/steps/setup-acp-secrets-step.tsx:94-117]().
* **`useAcpCredentialForm`**: Manages credential input states and coordinates saving them to the `SecretsService` [src/components/features/onboarding/steps/setup-acp-secrets-step.tsx:73-84]().

Sources: [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md:24-25](), [src/components/features/onboarding/steps/choose-agent-step.tsx:81-124](), [src/components/features/onboarding/steps/setup-acp-secrets-step.tsx:73-117]()

## Docker-based ACP Agents

For containerized environments where host logins are unavailable, users must provide multiline file-content blobs (e.g., Service Account JSONs or `auth.json`) during onboarding [src/components/features/onboarding/steps/setup-acp-secrets-step.tsx:37-45]().

### Implementation Details
* **Credential Injection**: Multiline secrets are rendered as textareas and flagged as `multiline` in the registry configuration [__tests__/constants/acp-providers.test.ts:133-145]().
* **File Credentials**: Backends that cannot materialize file secrets warn the user that credentials might be orphaned [src/components/features/onboarding/steps/setup-acp-secrets-step.tsx:101-103]().
* **Docker Templates**: The `examples/acp-docker/` directory contains reference configurations and compose files for running ACP agents in isolated container environments [docs/README.md:1-12]().

Sources: [src/components/features/onboarding/steps/setup-acp-secrets-step.tsx:37-57](), [__tests__/constants/acp-providers.test.ts:133-146]()

## Configuration and Overrides

Advanced users can customize ACP behavior through settings and preferences:
* **Custom Commands**: Users can select custom parameters or scripts where supported [__tests__/constants/acp-providers.test.ts:23-28]().
* **Model Selection**: `resolveEffectiveAcpModel` determines the active model, prioritizing runtime fields from the SDK over user-configured settings [src/constants/acp-providers.ts:54-71]().
* **Vertex AI for Gemini**: Gemini CLI uses `ACP_VERTEX_SAFE_MODEL` by default to ensure compatibility with Vertex AI environments [__tests__/constants/acp-providers.test.ts:6-12]().
* **Conflict Warnings**: The UI warns users if conflicting credentials are set (e.g., both a subscription token and incompatible base URLs) [src/components/features/settings/acp-credentials-section.tsx:76-76]().

Sources: [src/constants/acp-providers.ts:54-71](), [src/components/features/settings/acp-credentials-section.tsx:19-78]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/local-stack-runtime/references/guide.md](.agents/skills/local-stack-runtime/references/guide.md)
- [config/defaults.json](config/defaults.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/check-sdk-version-sync.mjs](scripts/check-sdk-version-sync.mjs)

</details>



This page serves as a high-level overview of the build, packaging, and deployment architecture for **Agent Canvas** (`@openhands/agent-canvas`). It covers how the React frontend, Python agent-server, and automation backend are unified into distributable artifacts including npm packages, container images, desktop binaries, and Kubernetes Helm charts.

For details on setting up a local development environment, see [Getting Started](#2). For details on the stack orchestration scripts, see [Stack Orchestration](#4).

## Overview

Agent Canvas uses a multi-layered build and packaging strategy to support diverse runtime environments, transitioning from source code to production-ready artifacts through automated pipelines.

### Build Artifact Mapping
The following diagram bridges natural language system components to their concrete implementation code entities and distribution channels.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UI["ReactFrontend"]
        SRV["AgentServerPython"]
        AUTO["AutomationBackend"]
        CLI["CLIUnifierScript"]
    end

    subgraph "CodeEntitySpace"
        VITE_CFG["viteConfig"]
        DOCKER_FILE["dockerfile"]
        PKG_JSON["packageJson"]
        BIN_MJS["binScript"]
        HELM_CHART["helmChart"]
    end

    subgraph "DistributionArtifacts"
        NPM_PKG["npmPackage"]
        DOCKER_IMG["dockerImage"]
        HELM_DIST["helmRepo"]
    end

    UI --> VITE_CFG
    VITE_CFG --> NPM_PKG
    SRV --> DOCKER_FILE
    AUTO --> DOCKER_FILE
    DOCKER_FILE --> DOCKER_IMG
    BIN_MJS --> NPM_PKG
    HELM_CHART --> HELM_DIST
    PKG_JSON --> NPM_PKG
```
Sources: [package.json:2-18](), [docker/Dockerfile:1-20](), [config/defaults.json:1-18](), [helm/agent-canvas/Chart.yaml:1-16]()

---

## Docker Image Building

Agent Canvas is distributed as an all-in-one Docker image combining the Frontend React SPA, the Agent Server Python SDK, and the Automation Backend. 

The build pipeline leverages multi-stage compilation in `docker/Dockerfile`, extracting version pins and default values directly from `config/defaults.json` to generate runtime environments [config/defaults.json:1-18](), [docker/Dockerfile:1-155](). Local container builds are orchestrated via `scripts/docker-build.mjs` [package.json:108-108]().

For deep technical details on multi-stage layers, build arguments, and entrypoint configuration, see [Docker Image Building](#3.1).

Sources: [docker/Dockerfile:1-155](), [config/defaults.json:1-18](), [package.json:108-108]()

---

## CI/CD Pipeline

The project uses GitHub Actions workflows to automate quality checks, testing, and artifact distribution across registries.

### Key Workflows
* **CI (`ci.yml`)**: Executes linting, unit tests, and builds on pull requests [package.json:75-117]()
* **Docker (`docker.yml`)**: Builds multi-arch container images (`linux/amd64` and `linux/arm64`) and pushes them to GHCR.
* **npm Publish (`npm-publish.yml`)**: Publishes `@openhands/agent-canvas` to the npm registry with provenance.
* **Mock-LLM E2E (`mock-llm-e2e.yml`)**: Validates integration using Playwright against a Python mock LLM server.

For detailed pipeline stages, tagging strategies, and multi-arch manifest merging, see [CI/CD Pipeline](#3.2).

Sources: [package.json:75-117](), [config/defaults.json:1-18]()

---

## Release Orchestration

Agent Canvas follows a version-pinned release cycle governed by `package.json` and `config/defaults.json` [package.json:3-3](), [config/defaults.json:3-7]().

### Release Pipeline Flow
```mermaid
sequenceDiagram
    participant Main as "GitHubMainBranch"
    participant CI as "CIWorkflow"
    participant Pub as "NpmPublishWorkflow"
    participant Dkr as "DockerWorkflow"
    
    Main->>CI: "PushTagV1.34.0"
    CI->>CI: "npmRunBuildApp"
    CI->>CI: "npmRunBuildLib"
    Main->>Pub: "TriggerOnTag"
    Pub->>Pub: "VerifyVersionMatchesTag"
    Pub->>npm: "npmPublishProvenance"
    Main->>Dkr: "TriggerOnTag"
    Dkr->>GHCR: "PushMultiArchManifest"
```
Sources: [package.json:3-3](), [config/defaults.json:3-7]()

---

## Electron Desktop App

The Electron desktop application provides a native standalone experience for macOS and Windows by bundling the service stack, UI, and required Python `uv` / Node runtimes [package.json:110-116]().

* **Main Process**: Managed via `electron/main.mjs` for lifecycle and window control.
* **Packaging**: Configured via `electron-builder.config.mjs` for native binary generation.

For complete documentation on path resolution, loading screens, and bundled binaries, see [Electron Desktop App](#3.3).

Sources: [package.json:110-116]()

---

## Helm Chart and Kubernetes Deployment

For cloud-native orchestrations, the `helm/agent-canvas` chart packages Agent Canvas for enterprise Kubernetes deployments [helm/agent-canvas/Chart.yaml:1-16]().

* **Architecture**: Deploys the unified stack as a `StatefulSet` with persistent storage for conversations and workspace state.
* **Access**: Exposes the unified proxy port via configurable Ingress objects and RBAC policies.

For deployment templates, security configurations, and multi-user notes, see [Helm Chart and Kubernetes Deployment](#3.4).

Sources: [config/defaults.json:1-34]()

---

## Self-Hosting Guide

Agent Canvas supports self-hosting on private virtual machines or physical servers using either Docker images or the `agent-canvas` CLI binary [package.json:17-17]().

* **Security**: Enforces API authentication via environment variables such as `LOCAL_BACKEND_API_KEY` [playwright.mock-llm.config.ts:42-46]().
* **Proxying**: Relies on `scripts/ingress.mjs` for path-based routing under a single port.

For server provisioning guides, TLS setup, and `--public` mode instructions, see [Self-Hosting Guide](#3.5).

Sources: [package.json:17-17](), [config/defaults.json:1-34]()

---

# Page: Docker Image Building

# Docker Image Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/local-stack-runtime/references/guide.md](.agents/skills/local-stack-runtime/references/guide.md)
- [config/defaults.json](config/defaults.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/check-sdk-version-sync.mjs](scripts/check-sdk-version-sync.mjs)

</details>



This page documents the multi-stage Docker build process for the OpenHands Agent Canvas application image (`docker/Dockerfile`). It explains how the frontend, agent-server, and automation components are bundled into a single, production-ready container, along with the build orchestration (`scripts/docker-build.mjs`) and container entrypoint orchestration (`docker/entrypoint.sh`).

## Image Architecture

The OpenHands Docker image uses a multi-stage build defined in `docker/Dockerfile` to bundle three primary services and an ingress proxy into a unified runtime environment.

### Service Stack and Code Entities

```mermaid
graph TB
    subgraph "StageFrontendBuild [docker/Dockerfile]"
        FE_Base["node:24-slim"]
        FE_Deps["npm ci"]
        FE_Build["npm run build"]
        FE_Base --> FE_Deps --> FE_Build
    end

    subgraph "StageConfigGen [docker/Dockerfile]"
        CG_Base["node:24-slim"]
        CG_Script["node -e (config/defaults.json)"]
        CG_Base --> CG_Script
    end

    subgraph "StageFinal [docker/Dockerfile]"
        Final_Base["AGENT_SERVER_IMAGE"]
        Final_Auto["uv pip install openhands-automation"]
        Final_FE["COPY --from=frontend-build"]
        Final_Conf["COPY --from=config-gen"]
        Final_Proxy["COPY scripts/static-server.mjs"]
        Final_Entry["ENTRYPOINT entrypoint.sh"]

        Final_Base --> Final_Auto
        Final_Auto --> Final_FE
        Final_FE --> Final_Conf
        Final_Conf --> Final_Proxy
        Final_Proxy --> Final_Entry
    end

    FE_Build -- "Static Assets" --> Final_FE
    CG_Script -- "defaults.env" --> Final_Conf
```
Sources: [docker/Dockerfile:26-143]()

## Build Configuration and Orchestration

The build process is parameterized to allow versioning and customization without hardcoding values in the Dockerfile. Version pins and ports are centrally maintained in `config/defaults.json`.

### Build Arguments
| Argument | Description | Source |
| :--- | :--- | :--- |
| `AGENT_SERVER_IMAGE` | The base image containing the Python SDK environment. | `config/defaults.json` |
| `AUTOMATION_VERSION` | Version of `openhands-automation` to install via pip. | `config/defaults.json` |
| `VITE_POSTHOG_API_KEY` | Public client key for frontend telemetry. | GitHub Vars / CI |
| `VITE_BASE_PATH` | URL subpath where Canvas is served (default: `/canvas`). | `config/defaults.json` |
| `AGENT_CANVAS_VERSION` | The version string for the image label. | `package.json` |

Sources: [docker/Dockerfile:23-24](), [docker/Dockerfile:73-80](), [config/defaults.json:3-18](), [.github/workflows/docker.yml:86-99]()

### Build Script (`scripts/docker-build.mjs`)
While `docker build` can be called directly, the project provides `scripts/docker-build.mjs` to automate the extraction of versions from `config/defaults.json` and pass them as `--build-arg` flags to the Docker daemon.
Sources: [scripts/docker-build.mjs:1-50]()

## Multi-Stage Build Pipeline

### 1. Frontend Build
The `frontend-build` stage compiles the React application into static assets.
- **Base Image:** `node:24-slim` [docker/Dockerfile:27]()
- **Operations:**
    - Installs dependencies using `npm ci` [docker/Dockerfile:33]().
    - Bakes `VITE_POSTHOG_API_KEY` and `VITE_BASE_PATH` into the bundle via environment variables [docker/Dockerfile:43-47]().
    - Generates the production build in `/build/build` [docker/Dockerfile:47]().
Sources: [docker/Dockerfile:27-47]()

### 2. Configuration Generation (`config-gen`)
To avoid requiring heavy JSON parsers like `jq` or `python` at container runtime, this stage converts `config/defaults.json` into a shell-sourceable `.env` file.
- **Output:** `/opt/agent-canvas/defaults.env` [docker/Dockerfile:67]().
- **Keys Mapped:** Includes `CONFIG_AGENT_SERVER_PORT`, `CONFIG_AUTOMATION_PORT`, `CONFIG_PROXY_PORT`, and telemetry settings [docker/Dockerfile:54-67]().
Sources: [docker/Dockerfile:51-68]()

### 3. Final Image Assembly
The final stage uses the `AGENT_SERVER_IMAGE` as a base, which already contains the `openhands-sdk` and its Python dependencies.
- **Automation Installation:** Installs `openhands-automation` using `uv pip install --system` [docker/Dockerfile:106]().
- **Static Server:** Copies `scripts/static-server.mjs` and its minimal runtime dependencies (`httpxy`, `sirv`, `@polka`) to serve as the ingress proxy [docker/Dockerfile:122-128]().
- **Persistence Setup:** Pre-creates directories for `conversations`, `bash_events`, and `automation` DBs under `/home/openhands/.openhands` with correct ownership [docker/Dockerfile:149-153]().
Sources: [docker/Dockerfile:71-155]()

## Runtime Configuration (`docker/entrypoint.sh`)

The container entrypoint script `docker/entrypoint.sh` orchestrates the startup of the multi-service stack upon container boot.

### Runtime Flow and Code Entities

```mermaid
graph TD
    Start["EntryPoint [docker/entrypoint.sh]"] --> LoadEnv["Source defaults.env"]
    LoadEnv --> GenKeys["Generate & Persist API Keys"]
    GenKeys --> ExportEnv["Export Auth & Telemetry Variables"]
    ExportEnv --> StartServices["Launch Parallel Services"]

    subgraph "ParallelExecution"
        S1["AgentServer (:18000)"]
        S2["AutomationBackend (:18001)"]
        S3["StaticServer [scripts/static-server.mjs]"]
    end

    StartServices --> S1
    StartServices --> S2
    StartServices --> S3
```
Sources: [docker/entrypoint.sh:44-180]()

### Key Behaviors:
- **Key Generation:** If `LOCAL_BACKEND_API_KEY` or `OH_SECRET_KEY` are not provided, the script generates random hex strings and persists them to `/home/openhands/.openhands/agent-canvas/*.txt` to ensure security across restarts [docker/entrypoint.sh:73-103]().
- **Auth Synchronization:** The script ensures that both the Agent Server and Automation backend share the same `X-Session-API-Key` by exporting `OPENHANDS_AUTOMATION_API_KEY` and `OH_SESSION_API_KEYS_0` from the same effective key [docker/entrypoint.sh:108-115]().
- **Unified Ingress:** The `scripts/static-server.mjs` is started on the primary `PORT` (default 8000). It routes:
    - `/api/automation/*` to the Automation service [docker/entrypoint.sh:176]().
    - `/api/*` and `/sockets` to the Agent Server [docker/entrypoint.sh:177-179]().
    - All other requests to the static frontend [docker/entrypoint.sh:180]().
Sources: [docker/entrypoint.sh:1-180](), [scripts/static-server.mjs:21-28]()

## CI/CD Pipeline Integration

The `.github/workflows/docker.yml` workflow automates the building and publishing of these container images to the GitHub Container Registry (GHCR).

- **Multi-Arch Support:** Builds for both `linux/amd64` and `linux/arm64` using native runners [.github/workflows/docker.yml:53-63]().
- **Tagging Strategy:**
    - `sha-<short-sha>-<arch>` for every commit [.github/workflows/docker.yml:133]().
    - Branch names (e.g., `main-amd64`) [.github/workflows/docker.yml:141]().
    - SemVer tags (e.g., `1.2.3`, `1.2`, `1`, `latest`) for releases [.github/workflows/docker.yml:149-168]().
- **Manifest Merging:** A final `merge-manifests` job creates the multi-arch manifest, allowing users to `docker pull ghcr.io/openhands/agent-canvas:latest` regardless of their CPU architecture [.github/workflows/docker.yml:256-310]().

Sources: [.github/workflows/docker.yml:1-310]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.release-please-manifest.json](.release-please-manifest.json)
- [README.md](README.md)
- [README.windows.md](README.windows.md)
- [__tests__/components/conversation-events/chat/group-events.test.ts](__tests__/components/conversation-events/chat/group-events.test.ts)
- [__tests__/components/conversation-events/chat/messages-confirmation.test.tsx](__tests__/components/conversation-events/chat/messages-confirmation.test.tsx)
- [__tests__/components/conversation-events/chat/messages-step-disclosure.test.tsx](__tests__/components/conversation-events/chat/messages-step-disclosure.test.tsx)
- [helm/agent-canvas/Chart.yaml](helm/agent-canvas/Chart.yaml)
- [src/components/conversation-events/chat/group-events.ts](src/components/conversation-events/chat/group-events.ts)

</details>



This page documents the continuous integration and continuous deployment (CI/CD) infrastructure for OpenHands. It covers GitHub Actions workflows (`ci`, `docker`, `npm-publish`, `mock-llm e2e`, `sdk-version-sync`, `pr-artifacts`), the tagging strategy, multi-arch manifest merging, and automated publishing pipelines.

## Overview and Scope

The OpenHands CI/CD pipeline automates code validation, testing, container packaging, and library distribution across the React frontend and Python backend components.

1.  **Workflows**: Automated orchestration via GitHub Actions (`.github/workflows/ci.yml`, `.github/workflows/docker.yml`, `.github/workflows/npm-publish.yml`, `.github/workflows/mock-llm-e2e.yml`, `.github/workflows/mock-llm-docker-e2e.yml`, `.github/workflows/sdk-version-sync.yml`, `.github/workflows/pr-artifacts.yml`) [.github/workflows/ci.yml:1-15](), [.github/workflows/docker.yml:1-25](), [.github/workflows/npm-publish.yml:1-13](), [.github/workflows/mock-llm-e2e.yml:1-7](), [.github/workflows/mock-llm-docker-e2e.yml:1-22]().
2.  **Testing**: Matrix testing on `ubuntu-24.04` and `windows-latest` via `.github/workflows/ci.yml`, alongside mock-LLM E2E suites running via Playwright (`playwright.mock-llm.config.ts`, `playwright.mock-llm-docker.config.ts`) [.github/workflows/ci.yml:37-46](), [playwright.mock-llm.config.ts:88-115](), [playwright.mock-llm-docker.config.ts:142-160]().
3.  **Docker Packaging**: Multi-arch builds (`linux/amd64`, `linux/arm64`) using native runners and manifest merging via `.github/workflows/docker.yml` [.github/workflows/docker.yml:45-64]().
4.  **Publishing**: OIDC trusted publishing to npm (`npm-publish.yml`) and container publishing to GHCR (`docker.yml`) [.github/workflows/npm-publish.yml:18-21](), [.github/workflows/docker.yml:31-34]().

Sources: [.github/workflows/ci.yml:1-46](), [.github/workflows/docker.yml:1-64](), [.github/workflows/npm-publish.yml:1-21](), [.github/workflows/mock-llm-e2e.yml:1-7](), [playwright.mock-llm.config.ts:88-115](), [playwright.mock-llm-docker.config.ts:142-160]()

## GitHub Actions Workflows

### Workflow Orchestration and Code Entity Mapping

The following diagram bridges natural language workflow names to their underlying GitHub Actions workflow files and execution scripts.

```mermaid
graph TD
    Trigger["Trigger Event (push, pull_request, workflow_dispatch)"] --> CI[".github/workflows/ci.yml"]
    Trigger --> Docker[".github/workflows/docker.yml"]
    Trigger --> NpmPub[".github/workflows/npm-publish.yml"]
    Trigger --> MockE2E[".github/workflows/mock-llm-e2e.yml"]
    Trigger --> MockDocker[".github/workflows/mock-llm-docker-e2e.yml"]
    Trigger --> Sync[".github/workflows/sdk-version-sync.yml"]

    CI --> Lint["npm run lint [.github/workflows/ci.yml:64-67]"]
    CI --> Test["npm test [.github/workflows/ci.yml:68-71]"]
    CI --> Build["npm run build [.github/workflows/ci.yml:72-74]"]

    Docker --> DockerBuildX["docker/setup-buildx-action [.github/workflows/docker.yml:76-78]"]
    Docker --> Dockerfile["docker/Dockerfile [.docker/Dockerfile:1-190]"]

    NpmPub --> TrustedPub["npm publish --provenance [.github/workflows/npm-publish.yml:147-148]"]

    MockE2E --> PlaywrightNpm["npm run test:e2e:mock-llm [.github/workflows/mock-llm-e2e.yml:129-130]"]
    MockDocker --> PlaywrightDocker["playwright.mock-llm-docker.config.ts [playwright.mock-llm-docker.config.ts:1-160]"]

    Sync --> SyncScript["scripts/check-sdk-version-sync.mjs"]
```

Sources: [.github/workflows/ci.yml:64-74](), [.github/workflows/docker.yml:76-78](), [.github/workflows/npm-publish.yml:147-148](), [.github/workflows/mock-llm-e2e.yml:129-130](), [.docker/Dockerfile:1-190](), [playwright.mock-llm-docker.config.ts:1-160]()

### CI Workflow (`ci.yml`)
The `.github/workflows/ci.yml` file defines the primary validation pipeline for pull requests and pushes to `main` [.github/workflows/ci.yml:1-10]().
*   **Concurrency**: Uses a conditional concurrency group that isolates push runs per commit (preventing cancellation of release-please checkpoints) while cancelling outdated PR runs [.github/workflows/ci.yml:16-23]().
*   **Matrix Testing**: Dynamically generates a test matrix via `prepare-test-matrix` covering `ubuntu-24.04` (full checks) and `windows-latest` (basic build checks) [.github/workflows/ci.yml:28-46]().
*   **Execution Steps**: Installs dependencies via `npm ci` using Node.js `24.15`, runs linter checks, executes Vitest unit tests, and compiles both the app bundle and library entrypoints [.github/workflows/ci.yml:52-78]().

Sources: [.github/workflows/ci.yml:1-78]()

### Mock-LLM E2E Workflows (`mock-llm-e2e.yml` and `mock-llm-docker-e2e.yml`)
End-to-end testing against agent-server and automation backends is driven by mock-LLM workflows:
*   **`mock-llm-e2e.yml`**: Spawns a Python mock LLM server (`tests/e2e/mock-llm/scripts/mock-llm-server.py`), pre-warms the `uvx` automation cache, and runs Playwright tests against the local build path (`bin/agent-canvas.mjs`) [.github/workflows/mock-llm-e2e.yml:80-130]().
*   **`mock-llm-docker-e2e.yml`**: Triggers automatically on `workflow_run` completion from the Docker build pipeline or via `workflow_dispatch`, pulling the pre-built GHCR image and executing E2E tests inside containerized environments (`playwright.mock-llm-docker.config.ts`) [.github/workflows/mock-llm-docker-e2e.yml:12-21](), [.github/workflows/mock-llm-docker-e2e.yml:104-110]().

Sources: [.github/workflows/mock-llm-e2e.yml:80-130](), [.github/workflows/mock-llm-docker-e2e.yml:12-21](), [.github/workflows/mock-llm-docker-e2e.yml:104-110]()

### SDK Version Synchronization (`sdk-version-sync.yml`)
The `.github/workflows/sdk-version-sync.yml` workflow ensures that package declarations and Python SDK version constraints in `config/defaults.json` remain synchronized across repository updates.

Sources: [.github/workflows/sdk-version-sync.yml:1-39]()

### PR Artifacts Management (`pr-artifacts.yml`)
The `.github/workflows/pr-artifacts.yml` workflow manages test reports and build outputs uploaded during pull request verification, applying retention limits (`LIVE_E2E_PR_ARTIFACT_KEEP_RUNS`) [.github/workflows/ci.yml:103]().

Sources: [.github/workflows/ci.yml:103]()

## Docker Build Pipeline and Tagging Strategy

The `.github/workflows/docker.yml` workflow handles multi-architecture image construction for `linux/amd64` (on `ubuntu-24.04`) and `linux/arm64` (on `ubuntu-24.04-arm`) [.github/workflows/docker.yml:45-64]().

### Tagging Strategy
The metadata preparation step (`prep` job) computes tags based on git refs, commit SHAs, and release tags [.github/workflows/docker.yml:101-172]().
*   **SHA Tags**: Always constructs architecture-suffixed short SHA tags (e.g., `ghcr.io/openhands/agent-canvas:sha-abc1234-amd64`) [.github/workflows/docker.yml:128-133]().
*   **Branch Tags**: Sanitizes branch names for Docker compatibility (e.g., `main`) [.github/workflows/docker.yml:136-142]().
*   **PR Tags**: Assigns `pr-<number>` tags for pull requests [.github/workflows/docker.yml:144-146]().
*   **Release Tags**: Parses `refs/tags/v*` triggers to publish semantic version tags, major/minor abbreviations (`major.minor`, `major`), and `latest` for stable releases [.github/workflows/docker.yml:148-170]().

Sources: [.github/workflows/docker.yml:45-172]()

### Multi-Arch Manifest Merging
To combine architecture-specific images into a unified multi-arch manifest:
1.  Individual runner jobs build and push `arch`-suffixed images (`amd64` and `arm64`) to GHCR [.github/workflows/docker.yml:45-64]().
2.  A subsequent manifest merge step executes Docker manifest commands or buildx multi-arch annotation tools to bind them under the primary unsuffixed tag.

Sources: [.github/workflows/docker.yml:45-64]()

### Dockerfile Architecture
The all-in-one container image (`docker/Dockerfile`) combines three services:
1.  **Frontend**: Static React build served via Node.js static scripts (`scripts/static-server.mjs`) [.docker/Dockerfile:27-48](), [.docker/Dockerfile:137-149]().
2.  **Agent Server**: Upstream Python SDK container (`ghcr.io/openhands/agent-server`) [.docker/Dockerfile:73-74]().
3.  **Automation Backend**: Installed via `uv pip` / `pip` from `openhands-automation` and `openhands-tools` matching `config/defaults.json` version pins [.docker/Dockerfile:123-128]().

Sources: [.docker/Dockerfile:1-150]()

## Release Strategy and Automated Versioning

Releases are trunk-based and managed by `release-please` via conventional commits (`feat`, `fix`, `chore`, etc.) [.agents/skills/release.md:16-25]().

*   **Version Surfaces**: `release-please-config.json` coordinates version bumps across `package.json`, `config/defaults.json` (`versions.agentCanvas`), and Helm chart metadata (`helm/agent-canvas/Chart.yaml`) [release-please-config.json:6-25]().
*   **Trusted Publishing (`npm-publish.yml`)**: Publishes `@openhands/agent-canvas` to the public npm registry using OIDC token exchange (`id-token: write`) with cryptographic provenance (`--provenance`) and dynamic `dist-tag` resolution (`latest`, `alpha`, `beta`, `rc`) [.github/workflows/npm-publish.yml:18-21](), [.github/workflows/npm-publish.yml:123-148]().

Sources: [.agents/skills/release.md:12-30](), [release-please-config.json:1-27](), [.github/workflows/npm-publish.yml:1-148]()

---

# Page: Electron Desktop App

# Electron Desktop App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/bin/agent-canvas.test.ts](__tests__/bin/agent-canvas.test.ts)
- [__tests__/scripts/runtime-services-info.test.ts](__tests__/scripts/runtime-services-info.test.ts)
- [bin/agent-canvas.mjs](bin/agent-canvas.mjs)
- [scripts/runtime-services-info.mjs](scripts/runtime-services-info.mjs)

</details>



The Electron desktop application provides a native, single-window wrapper for the OpenHands Agent Canvas stack. It orchestrates the full three-service architecture—frontend, agent-server, and automation backend—within a local environment, managing process lifecycles, path resolution, bundled runtimes, and packaging configurations for both development and production modes [electron/main.mjs:1-39]().

## 1. Architecture and Process Lifecycle

The desktop app follows a launcher model where the Electron **Main Process** (`electron/main.mjs`) is responsible for spawning backend services, managing environment variables, and coordinating the startup sequence before rendering the main UI window [electron/main.mjs:1-39]().

### Startup Sequence and Two-Stage Wait
To prevent race conditions where the frontend attempts to communicate with an agent-server that is still downloading or cold-starting via `uvx`, the startup logic utilizes a robust two-stage wait procedure [.agents/skills/desktop-electron/references/guide.md:3-3]():
1. **Stage 1 (`waitForUrl`)**: Confirms that the ingress proxy service (orchestrated via `scripts/dev-with-automation.mjs`) is up and responding on its port [electron/main.mjs:324-345]().
2. **Stage 2 (`waitForAgentServer`)**: Hits `${ingress}/server_info` and accepts only `200` (or `401`, which verifies the proxy has successfully routed to a live agent-server instance) before allowing the `BrowserWindow` to load [.agents/skills/desktop-electron/references/guide.md:3-3]().

The following diagram maps the natural language architecture to precise code entities in the Electron main process and script modules:

**Desktop Architecture to Code Entities**
```mermaid
graph TD
    subgraph "Main Process Entry"
        Main["electron/main.mjs"]
    end

    subgraph "Launcher & Orchestrator"
        Orchestrator["scripts/dev-with-automation.mjs"]
        Ingress["scripts/ingress.mjs"]
        StaticServer["scripts/static-server.mjs"]
    end

    subgraph "Runtimes & Binaries"
        UvBin["bundled uv/uvx<br/>(resources/bin)"]
        NodeBin["bundled Node.js<br/>(resources/node)"]
    end

    subgraph "UI Views"
        Splash["electron/loading.html"]
        MainWindow["BrowserWindow (React UI)"]
    end

    Main -->|"injectBundledUv()"| UvBin
    Main -->|"injectBundledNode()"| NodeBin
    Main -->|"spawns stack"| Orchestrator
    Orchestrator -->|"spawns proxy"| Ingress
    Orchestrator -->|"spawns static"| StaticServer
    Main -->|"loads splash"| Splash
    Main -->|"two-stage wait / server_info"| MainWindow
```
Sources: [electron/main.mjs:1-39](), [electron/main.mjs:104-143](), [.agents/skills/desktop-electron/references/guide.md:3-3]()

---

## 2. Path Resolution and Bundling

Path resolution dynamically adapts depending on whether the app runs in development mode (`npm run desktop`) or inside a packaged `.app` / installer bundle [electron/main.mjs:63-74]().

| Entity | Development Path | Packaged Production Path |
| :--- | :--- | :--- |
| **Project Root (`projectRoot`)** | `<repo>/` (one level up from `electron/`) | `Contents/Resources/app/` (sibling of `main.mjs`) |
| **Frontend Build (`buildDir`)** | `<repo>/build` | `Resources/app/build` |
| **Backend Scripts (`scriptsDir`)** | `<repo>/scripts` | `Resources/app/scripts` |
| **Bundled Runtimes** | System `PATH` (`uvx`, `node`) | `Contents/Resources/bin/` and `Contents/Resources/node/` |

Sources: [electron/main.mjs:63-74](), [electron/main.mjs:100-143]()

### Bundled Binaries and Runtime Directories
* **`uv` / `uvx`**: Bundled via `scripts/download-uv.mjs` into `resources/bin/` (or arch-tagged directories for universal macOS builds) [electron/main.mjs:104-143](), [scripts/download-uv.mjs:3-16](). `injectBundledUv()` prepends this directory to `process.env.PATH` so that Python environment provisioning succeeds without host prerequisites [electron/main.mjs:104-143]().
* **Node.js**: A standalone Node distribution is bundled via `scripts/download-node.mjs` to ensure `npx` is available for stdio-based MCP servers (e.g., Slack, GitHub) which otherwise fail in GUI-launched macOS bundles due to restricted minimal default paths [electron/main.mjs:159-162](), [scripts/download-node.mjs:3-16]().
* **Multi-Arch Resolution**: `electron/lib/bundled-runtime-dir.mjs` resolves arch-tagged directories (`bin-arm64`, `bin-x64`) matching `process.arch` under universal builds, falling back to legacy flat directories [.agents/skills/desktop-electron/references/guide.md:9-9]().

Sources: [electron/main.mjs:104-162](), [scripts/download-uv.mjs:3-16](), [scripts/download-node.mjs:3-16](), [.agents/skills/desktop-electron/references/guide.md:9-9]()

---

## 3. Build and Packaging Configuration

Packaging is configured through `electron-builder.config.mjs` and managed by `electron-builder` [electron-builder.config.mjs:1-62]().

### The `afterPack` Optimization Hook
Because `electron-builder` automatically walks the workspace and hoists node modules (copying ~600MB of development dependencies like Vite and Monaco into `Resources/app/node_modules/`), a custom `afterPack` hook (`stripBundledNodeModules`) is executed [electron-builder.config.mjs:16-35](). 

This hook removes the bulky directory and restores only the minimal dependency closure defined in `RUNTIME_PACKAGES` (`sirv`, `httpxy`, `ws`), reducing the runtime application footprint down to ~7MB [electron-builder.config.mjs:31-34](), [electron-builder.config.mjs:88-88]().

**Packaging and Optimization Pipeline**
```mermaid
graph LR
    BuildSource["Static Assets /build"] --> EB["electron-builder"]
    UvDownload["scripts/download-uv.mjs"] --> EB
    NodeDownload["scripts/download-node.mjs"] --> EB
    
    EB --> Unpacked["Unpacked App (~600MB node_modules)"]
    Unpacked --> AfterPack["afterPack(): stripBundledNodeModules()"]
    AfterPack --> Restore["Restore RUNTIME_PACKAGES (sirv, httpxy, ws)"]
    Restore --> Final["Final Artifact (.dmg / .exe / .AppImage)"]
```
Sources: [electron-builder.config.mjs:30-88](), [electron-builder.config.mjs:121-145]()

---

## 4. Loading Screen and Diagnostics

The loading window (`electron/loading.html`) provides immediate user feedback and diagnostic logging during startup [electron/loading.html:1-35]().

* **Status Updates**: The main process injects status updates into the loading view via `window.__setLoadingStatus()` [electron/main.mjs:628-634]().
* **Startup Console**: Backend stdout/stderr streams are captured and funneled through IPC channels to populate an interactive console log drawer in `electron/loading.html` [electron/loading.html:157-198]().
* **Error Handling**: If a timeout or fatal initialization failure occurs, the splash window displays diagnostic error banners and exposes a quit action [electron/loading.html:211-230]().

Sources: [electron/loading.html:1-230](), [electron/main.mjs:605-634]()

---

## 5. Desktop Build Workflows and CI/CD

Automated builds for desktop platforms are defined under GitHub Actions workflows:
* **macOS (`.github/workflows/desktop-macos.yml`)**: Builds native arm64 and Intel x64 DMGs on pull requests, and produces a unified universal binary (`ELECTRON_ARCH=universal`) upon release publication [.github/workflows/desktop-macos.yml:1-50]().
* **Windows (`.github/workflows/desktop-windows.yml`)**: Builds the Windows NSIS installer (`.exe`) via `windows-latest` runners [.github/workflows/desktop-windows.yml:1-40]().
* **Linux (`.github/workflows/desktop-linux.yml`)**: Produces both AppImage and `.deb` distribution packages on Ubuntu runners [.github/workflows/desktop-linux.yml:1-45]().

Sources: [.github/workflows/desktop-macos.yml:1-50](), [.github/workflows/desktop-windows.yml:1-40](), [.github/workflows/desktop-linux.yml:1-45]()

---

# Page: Helm Chart and Kubernetes Deployment

# Helm Chart and Kubernetes Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [README.md](README.md)
- [README.windows.md](README.windows.md)
- [helm/agent-canvas/Chart.yaml](helm/agent-canvas/Chart.yaml)

</details>



## Purpose and Scope

This page documents the deployment of Agent Canvas on Kubernetes using the provided Helm chart located in `helm/agent-canvas/`. Agent Canvas is packaged as an all-in-one container image (`ghcr.io/openhands/agent-canvas`) comprising the React frontend, the Python `agent-server`, and the automation backend [helm/agent-canvas/Chart.yaml:3-6](). The Helm chart facilitates deploying this stack as a `StatefulSet` to ensure stable network identifiers and persistent storage for agent workspaces, conversation history, and automation databases [helm/agent-canvas/Chart.yaml:3-6]().

For details on the container build process, see [Docker Image Building](3.1). For information on the multi-service orchestration logic, see [Stack Orchestration](4).

Sources: [helm/agent5-canvas/Chart.yaml:1-6](), [.release-please-manifest.json:1-3]()

## Helm Chart Architecture

The `agent-canvas` Helm chart is designed to turn a Kubernetes cluster into a shared, always-on Agent Canvas backend [helm/agent-canvas/Chart.yaml:3-6](). It is optimized for single-tenant or experimental cluster deployments [helm/agent-canvas/Chart.yaml:3-6]().

### Component Mapping

The following diagram illustrates how the logical services defined in the codebase map to Kubernetes resources deployed by the Helm chart, bridging the natural language architecture to code and manifest entities.

Title: Component Mapping Architecture

```mermaid
graph TD
    subgraph "AgentCanvasStack"
        Frontend["FrontendReactSPA"]
        AgentServer["AgentServerPython"]
        Automation["AutomationBackend"]
        IngressProxy["IngressProxyScriptsIngressMjs"]
    end

    subgraph "KubernetesResources"
        K8sService["K8sServiceClusterIP"]
        K8sStatefulSet["K8sStatefulSetAgentCanvas"]
        K8sPVC["PersistentVolumeClaimSubPath"]
        K8sIngress["K8sIngressRoute"]
        K8sSA["ServiceAccountIdentity"]
    end

    Frontend -->|"ProxiedBy"| IngressProxy
    AgentServer -->|"ProxiedBy"| IngressProxy
    Automation -->|"ProxiedBy"| IngressProxy

    IngressProxy -.->|"ContainerEntrypoint"| K8sStatefulSet
    K8sStatefulSet -->|"MountsState"| K8sPVC
    K8sIngress -->|"RoutesTo"| K8sService
    K8sService -->|"TargetsPod"| K8sStatefulSet
    K8sStatefulSet -->|"BindsTo"| K8sSA
```

Sources: [helm/agent-canvas/Chart.yaml:1-28](), [.release-please-manifest.json:1-3]()

### StatefulSet and Persistence
Agent Canvas requires persistent storage to maintain state across pod restarts and image upgrades. The Helm chart utilizes a `StatefulSet` and a single `PersistentVolumeClaim` (PVC) per pod [helm/agent-canvas/Chart.yaml:3-6]().

The chart mounts the PVC at well-known subdirectories of the user's HOME (`/home/openhands`) via `subPath` [helm/agent-canvas/Chart.yaml:3-6]():
*   **`~/.openhands`**: Stores agent-server settings, encrypted secrets, conversation history, the session API key, and the automation SQLite database [helm/agent-canvas/Chart.yaml:3-6]().
*   **`~/workspace`**: The default working directory for agent execution, including cloned repositories and worktrees [helm/agent-canvas/Chart.yaml:3-6]().

Sources: [helm/agent-canvas/Chart.yaml:1-28]()

## Configuration and Versions

The Helm chart versioning is synchronized with the application release cycle. The `appVersion` in `Chart.yaml` pins the specific container image tag published to GHCR, which is kept in sync by `release-please` [helm/agent-canvas/Chart.yaml:10-16]().

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `appVersion` | `1.34.0` | The version of `ghcr.io/openhands/agent-canvas` image [helm/agent-canvas/Chart.yaml:16]() |
| `chartVersion` | `0.1.0` | The Helm chart version in `Chart.yaml` [helm/agent-canvas/Chart.yaml:9]() |
| `kubeVersion` | `>=1.24.0-0` | Minimum Kubernetes version requirement [helm/agent-canvas/Chart.yaml:17]() |

Sources: [helm/agent-canvas/Chart.yaml:1-28](), [.release-please-manifest.json:1-3]()

## Ingress and Routing

The deployment relies on an internal Ingress Proxy (`scripts/ingress.mjs`) that handles path-based routing within the pod [helm/agent-canvas/Chart.yaml:3-6](). The Kubernetes `Ingress` resource should point to the service port (default `8000`) and handle WebSocket traffic on `/sockets` [helm/agent-canvas/Chart.yaml:3-6]().

### Path-Based Routing Logic
The proxy service within the container routes traffic as follows:
*   `/api/automation/*` → Automation Backend [helm/agent-canvas/Chart.yaml:3-6]()
*   `/api/*` → Agent Server [helm/agent-canvas/Chart.yaml:3-6]()
*   `/vscode` → Bundled Editor [helm/agent-canvas/Chart.yaml:3-6]()
*   `/*` → Static Frontend Assets [helm/agent-canvas/Chart.yaml:3-6]()

Sources: [helm/agent-canvas/Chart.yaml:1-28]()

## Security Considerations

### RBAC and Cluster Access
RBAC is disabled by default in the chart configuration [helm/agent-canvas/Chart.yaml:1-6](). If enabled, the chart creates `RoleBinding` resources referencing built-in cluster roles to allow agents to manage resources directly from the UI when necessary [helm/agent-canvas/Chart.yaml:1-6]().

### Authentication and Ingress
Agent Canvas operates as an unauthenticated single-tenant application at the container layer [helm/agent-canvas/Chart.yaml:3-6](). It is strongly recommended to place the deployment behind an authenticated ingress controller (such as OIDC or HTTP Basic Auth) before exposing it externally [helm/agent-canvas/Chart.yaml:3-6]().

Sources: [helm/agent-canvas/Chart.yaml:1-28]()

## Relationship to OpenHands Enterprise

The Helm chart provides a self-hosted, single-tenant setup where all agents share the same pod filesystem and PVC [helm/agent-canvas/Chart.yaml:3-6](). 

For multi-user requirements, **OpenHands Enterprise (OHE)** provides the productized upgrade path featuring:
*   **Authentication**: Native SSO/SAML/OIDC integration [helm/agent-canvas/Chart.yaml:3-6]().
*   **Multi-tenancy**: Isolated user spaces and organizational boundaries [helm/agent-canvas/Chart.yaml:3-6]().
*   **Isolated Sandboxes**: Dedicated ephemeral containers per agent run instead of shared pod file systems [helm/agent-canvas/Chart.yaml:3-6]().

Sources: [helm/agent-canvas/Chart.yaml:1-28]()

---

# Page: Self-Hosting Guide

# Self-Hosting Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [README.md](README.md)
- [README.windows.md](README.windows.md)
- [__tests__/scripts/dev-safe.test.ts](__tests__/scripts/dev-safe.test.ts)
- [__tests__/scripts/dev-static.test.ts](__tests__/scripts/dev-static.test.ts)
- [__tests__/scripts/dev-with-automation.test.ts](__tests__/scripts/dev-with-automation.test.ts)
- [helm/agent-canvas/Chart.yaml](helm/agent-canvas/Chart.yaml)
- [scripts/dev-safe.mjs](scripts/dev-safe.mjs)
- [scripts/dev-static.mjs](scripts/dev-static.mjs)
- [scripts/dev-with-automation.mjs](scripts/dev-with-automation.mjs)

</details>



## Purpose and Scope

This guide documents the technical implementation and operational requirements for self-hosting **Agent Canvas** on a Virtual Machine (VM). Self-hosting allows users to expose the Agent Canvas stack—comprising the React frontend, Python Agent Server, and Automation backend—via a public URL while maintaining a secure security posture.

This document covers provisioning, machine hardening, the `--public` runtime mode, and the ingress proxy architecture. For details on Docker-based deployments, see Docker Image Building. For external agent configuration, see ACP Agent Setup. Reference documentation is also available in `docs/SELF_HOSTING.md`.

Sources: [scripts/dev-static.mjs:1-37](), [scripts/dev-with-automation.mjs:1-46]()

## Deployment Architecture

The self-hosting model relies on a single-host multi-service stack orchestrated by an ingress proxy. The `npx @openhands/agent-canvas --public` command manages the lifecycle of primary backends routed through path-based rules.

### System Data Flow

The following diagram illustrates request routing from a remote user through host networking layers to code entities, bridging natural language concepts with code components.

**Self-Hosted Request Routing**

```mermaid
flowchart TD
    subgraph "PublicInternet"
        User(["🧑 Remote User"])
    end

    subgraph "VMHost"
        subgraph "SecurityLayer"
            FW["Cloud Firewall<br/>(Drop all except 22, 443)"]
            Nginx["Nginx Reverse Proxy<br/>(TLS Termination)"]
        end

        subgraph "AgentCanvasStack"
            Ingress["scripts/ingress.mjs<br/>createRouter()"]
            Static["scripts/static-server.mjs<br/>startStaticServer()"]
            AgentServer["openhands.sdk.server:app<br/>(Port 18000)"]
            Automation["openhands.automation.app:app<br/>(Port 18001)"]
        end
    end

    User -- "HTTPS (443)" --> FW
    FW --> Nginx
    Nginx -- "Proxy Pass" --> Ingress
    
    Ingress -- "/* (Frontend)" --> Static
    Ingress -- "/api/* (Agent API)" --> AgentServer
    Ingress -- "/api/automation/*" --> Automation
```

Sources: [scripts/dev-static.mjs:11-25](), [scripts/dev-with-automation.mjs:9-23]()

## Security Posture and Public Mode

When self-hosting, the application transitions from "Local Mode" (where keys are auto-injected) to **Public Mode**, enforcing UI-level authentication.

### LOCAL_BACKEND_API_KEY Implementation

The security model centers on a shared secret defined by the `LOCAL_BACKEND_API_KEY` environment variable [scripts/dev-safe.mjs:72-89]().

1. **Key Generation**: A cryptographically random 256-bit key is generated via `generateRandomApiKey()` in `scripts/dev-safe.mjs` [scripts/dev-safe.mjs:72-74]().
2. **Authentication Header**: Every request to backends must carry the `X-Session-API-Key` header [scripts/dev-with-automation.mjs:38-42]().
3. **Public Flag**: The `--public` flag instructs `scripts/static-server.mjs` to inject an `authRequired` indicator into `index.html`.
4. **UI Enforcement**: The frontend detects the `authRequired` state and requires users to manually provide the `LOCAL_BACKEND_API_KEY` before interacting with agents.

### Security Layers Table

| Layer | Implementation | Purpose |
| :--- | :--- | :--- |
| **Network Firewall** | Cloud Security Groups / UFW | Restrict inbound traffic to SSH (22) and HTTPS (443) only. |
| **Transport Security** | Nginx + Let's Encrypt | Provide TLS termination and domain-based routing. |
| **API Authentication** | `LOCAL_BACKEND_API_KEY` | Validate `X-Session-API-Key` at the Agent Server and Automation boundaries [scripts/dev-with-automation.mjs:38-42](). |
| **Workspace Scoping** | Filesystem Permissions | Confine agent file operations to specific persistent directories. |

Sources: [scripts/dev-safe.mjs:72-106](), [scripts/dev-with-automation.mjs:38-46]()

## Service Orchestration

Self-hosting leverages orchestration logic configured for production stability. The stack can be launched directly using Node.js or wrapped in a process manager like `tmux` or `systemd`.

### Component Interaction Diagram

This diagram maps service names to specific implementation files and classes, bridging natural language system components to code entities.

**Code Entity Orchestration**

```mermaid
graph TB
    subgraph "Orchestrator"
        CLI["bin/agent-canvas.mjs"]
        Config["scripts/dev-safe.mjs<br/>buildSafeDevConfig()"]
    end

    subgraph "BackendServices"
        AS["Agent Server<br/>(uvx openhands-agent-server)"]
        AUTO["Automation Backend<br/>(uvx openhands-automation)"]
    end

    subgraph "FrontendDelivery"
        Proxy["scripts/ingress.mjs<br/>createRouter()"]
        Server["scripts/static-server.mjs<br/>startStaticServer()"]
    end

    CLI --> Config
    Config --> AS
    Config --> AUTO
    CLI --> Proxy
    Proxy --> Server
```

Sources: [scripts/dev-safe.mjs:1-50](), [scripts/dev-with-automation.mjs:48-90]()

### Provisioning Steps

1. **Machine Preparation**: Install `uv` and `Node.js` on an always-on Linux or macOS host [README.md:67-72]().
2. **Environment Setup**: Export `LOCAL_BACKEND_API_KEY` securely [scripts/dev-safe.mjs:72-89]().
3. **Process Management**: Configure a `systemd` unit file at `/etc/systemd/system/agent-canvas.service` to ensure automatic restarts on failure.
4. **Version Pins**: Rely on `config/defaults.json` for pinned server and automation dependencies [scripts/dev-safe.mjs:34-39]().

Sources: [README.md:67-72](), [scripts/dev-safe.mjs:34-49]()

---

# Page: Stack Orchestration

# Stack Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/scripts/dev-safe.test.ts](__tests__/scripts/dev-safe.test.ts)
- [__tests__/scripts/dev-static.test.ts](__tests__/scripts/dev-static.test.ts)
- [__tests__/scripts/dev-with-automation.test.ts](__tests__/scripts/dev-with-automation.test.ts)
- [scripts/dev-safe.mjs](scripts/dev-safe.mjs)
- [scripts/dev-static.mjs](scripts/dev-static.mjs)
- [scripts/dev-with-automation.mjs](scripts/dev-with-automation.mjs)

</details>



The Agent Canvas stack is a multi-service architecture comprising the React frontend, a Python-based agent-server, and an automation backend. Orchestration is handled by a suite of Node.js scripts that manage process lifecycles, port discovery, and secure communication between services via an ingress proxy.

For detailed documentation on the individual orchestration scripts and process utilities, see [Dev Stack Scripts](#4.1).

## System Architecture

The stack uses a "sidecar" model where the frontend communicates with multiple backends through a centralized ingress proxy. This allows for path-based routing and seamless injection of runtime metadata.

### Stack Architecture and Routing Flow
```mermaid
graph TD
    subgraph IngressLayer ["Ingress Layer [:8000]"]
        Proxy["scripts/ingress.mjs"]
    end

    subgraph FrontendServices ["Frontend Services"]
        Vite["Vite Dev Server [:3001]"]
        Static["scripts/static-server.mjs"]
    end

    subgraph BackendServices ["Backend Services"]
        AgentServer["Agent Server [:18000]"]
        Automation["Automation Backend [:18001]"]
    end

    Proxy -->|"/*"| Vite
    Proxy -->|"/api/automation/*"| Automation
    Proxy -->|"/api/*, /sockets"| AgentServer
```
Sources: [scripts/dev-with-automation.mjs:9-22](), [scripts/dev-safe.mjs:39-45]()

## Key Orchestration Components

| Component | Code Entity | Responsibility |
|-----------|-------------|----------------|
| **Dev Orchestrator** | `scripts/dev-with-automation.mjs` | Primary entry point for local development; spawns all services. [scripts/dev-with-automation.mjs:1-46]() |
| **Safe Launcher** | `scripts/dev-safe.mjs` | Handles port discovery and agent-server lifecycle via `uvx`. [scripts/dev-safe.mjs:1-31]() |
| **Ingress Proxy** | `scripts/ingress.mjs` | Routes traffic and injects `runtime_services` into `/server_info`. [scripts/dev-safe.mjs:29-30]() |
| **Process Manager** | `scripts/dev-process-utils.mjs` | Manages cross-platform process trees and graceful shutdowns. [scripts/dev-safe.mjs:21-25]() |
| **Static Server** | `scripts/static-server.mjs` | Serves production builds with runtime global injection. [scripts/static-server.mjs:1-17]() |
| **Runtime Info** | `scripts/runtime-services-info.mjs` | Generates the `runtime_services` JSON block for UI capability discovery. [scripts/dev-safe.mjs:26-30]() |

Sources: [scripts/dev-with-automation.mjs:47-72](), [scripts/dev-safe.mjs:19-28](), [scripts/static-server.mjs:37-43](), [scripts/dev-process-utils.mjs:1-10]()

## Service Connectivity and Security

Orchestration scripts ensure secure local communication by generating and synchronizing session keys. The `getOrCreatePersistedApiKey` function persists keys in `~/.openhands/agent-canvas/api-key.txt` to ensure stability across restarts [scripts/dev-safe.mjs:72-89]().

### Session Key Synchronization Flow
```mermaid
sequenceDiagram
    participant Orchestrator as "dev-with-automation.mjs"
    participant Utils as "dev-safe.mjs"
    participant AgentServer as "Agent Server"
    participant Ingress as "scripts/ingress.mjs"

    Orchestrator->>Utils: "getOrCreatePersistedApiKey(DEFAULT_API_KEY_PATH)"
    Utils-->>Orchestrator: "Session API Key (hex)"
    Orchestrator->>AgentServer: "Spawn with OPENHANDS_AUTOMATION_API_KEY"
    Orchestrator->>Ingress: "Start with --session-api-key"
```
Sources: [scripts/dev-safe.mjs:72-89](), [scripts/dev-safe.mjs:148-180](), [scripts/dev-with-automation.mjs:38-45]()

### Port Management
The stack defaults to port `8000` for the ingress proxy, `18000` for the agent-server, and `18001` for automations. The `findFreePorts` utility in `dev-safe.mjs` (tested in `__tests__/scripts/dev-safe.test.ts`) prevents collisions by scanning for available ports if defaults are occupied [scripts/dev-safe.mjs:39-45](), [__tests__/scripts/dev-safe.test.ts:181-207]().

Sources: [scripts/dev-safe.mjs:39-45](), [__tests__/scripts/dev-safe.test.ts:181-207]()

### Runtime Metadata Injection
The orchestration layer injects a `runtime_services` block into the frontend. This JSON block informs the UI which features (like automations or specific agent capabilities) are active in the current environment. 

In development, `scripts/dev-with-automation.mjs` builds this info using `buildRuntimeServicesInfo` and passes it to the ingress proxy [scripts/dev-safe.mjs:26-30](). In production and Docker environments, container entrypoints invoke the same logic to inject globals into `index.html`.

For details on how this is injected into HTML and API responses, see [Ingress Proxy and Static Server](#4.2).

Sources: [scripts/dev-safe.mjs:24-27](), [scripts/dev-with-automation.mjs:61-65]()

## Build and Environment Configuration

The orchestration scripts rely on `config/defaults.json` as the single source of truth for version pins and service names [scripts/dev-safe.mjs:32-39](). During development, Vite handles frontend hot-reloading, while `uvx` ensures the Python backends align with the versions specified in the project configuration [scripts/dev-safe.mjs:63-65]().

For details on Vite-specific proxying, dependency pre-bundling, and library entrypoint builds, see [Vite Build Configuration](#4.3).

Sources: [scripts/dev-safe.mjs:30-65]()

## Child Pages
- [Dev Stack Scripts](#4.1) — Detailed documentation of `dev-with-automation.mjs`, `dev-safe.mjs`, and process lifecycle management.
- [Ingress Proxy and Static Server](#4.2) — Technical details on `scripts/ingress.mjs` routing, `/server_info` interception, and production serving.
- [Vite Build Configuration](#4.3) — Documentation of `vite.config.ts` including WebSocket proxying and library build modes.

---

# Page: Dev Stack Scripts

# Dev Stack Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/scripts/dev-safe.test.ts](__tests__/scripts/dev-safe.test.ts)
- [__tests__/scripts/dev-static.test.ts](__tests__/scripts/dev-static.test.ts)
- [__tests__/scripts/dev-with-automation.test.ts](__tests__/scripts/dev-with-automation.test.ts)
- [scripts/dev-safe.mjs](scripts/dev-safe.mjs)
- [scripts/dev-static.mjs](scripts/dev-static.mjs)
- [scripts/dev-with-automation.mjs](scripts/dev-with-automation.mjs)

</details>



The Agent Canvas development stack is orchestrated by a set of Node.js scripts that manage the lifecycle of the frontend (`Vite` or static build), the agent-server (`Python SDK`), the automation backend, and an ingress proxy. These scripts automate port discovery, dependency validation, and environment configuration to provide a seamless "one-command" development experience.

---

## 1. Orchestration Overview

The development environment consists of three primary entry points:
1. **`dev-with-automation.mjs`**: The standard development script that launches the full stack, including the automation backend [scripts/dev-with-automation.mjs:4-7]().
2. **`dev-safe.mjs`**: A "minimal" version that skips the automation backend, focusing only on the frontend and agent-server [scripts/dev-safe.mjs:79]().
3. **`dev-static.mjs`**: Serves a production build of the frontend while still orchestrating the live backends [scripts/dev-static.mjs:1-5]().

### System Architecture and Code Mapping

The stack uses a path-based routing model managed by an ingress proxy to consolidate multiple services under a single origin (`localhost:8000`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Ingress[""Ingress Proxy Service""]
        Frontend[""Vite Dev / Static Frontend""]
        AgentBackend[""Agent Server Backend""]
        AutomationBackend[""Automation Backend""]
    end

    subgraph "CodeEntitySpace"
        ProxyScript[""scripts/ingress.mjs""]
        DevSafe[""scripts/dev-safe.mjs""]
        DevAuto[""scripts/dev-with-automation.mjs""]
        ProcessUtils[""scripts/dev-process-utils.mjs""]
    end

    Ingress --> ProxyScript
    Frontend --> DevSafe
    AgentBackend --> DevAuto
    AutomationBackend --> DevAuto
    DevAuto --> ProcessUtils
    DevSafe --> ProcessUtils
```
Sources: [scripts/dev-with-automation.mjs:4-22](), [scripts/dev-safe.mjs:78-80](), [scripts/dev-static.mjs:1-5]()

---

## 2. Configuration and Port Discovery (`buildConfig` & Ports)

The orchestration scripts rely on `config/defaults.json` as the single source of truth for version pins, default ports, and package names [scripts/dev-safe.mjs:31-38](). Configuration building utilities consolidate CLI options, environment variables, and fallback defaults.

### Key Functions and Data Flow
- **`buildConfig`**: Synthesizes runtime parameters across services, merging command-line flags with environment variables [__tests__/scripts/dev-with-automation.test.ts:31-32]().
- **`buildSafeDevConfigAsync`**: Orchestrates the initial setup by finding free ports and generating session keys [__tests__/scripts/dev-safe.test.ts:20-21]().
- **`findFreePorts`**: Scans the host system to find available ports, preferring the defaults defined in `SHARED_DEFAULTS` [__tests__/scripts/dev-safe.test.ts:34-34]().
- **`assertPortsFree`**: Validates that required ports are not already occupied by lingering processes [scripts/dev-safe.mjs:56-65](), [__tests__/scripts/dev-safe.test.ts:18-18]().

| Service | Default Port | Config Key |
| :--- | :--- | :--- |
| Ingress Proxy | 8000 | `ports.proxy` |
| Agent Server | 18000 | `ports.agentServer` |
| Automation | 18001 | `ports.automation` |
| Vite Dev | 3001 | `DEFAULT_VITE_PORT` |

Sources: [scripts/dev-safe.mjs:31-47](), [__tests__/scripts/dev-safe.test.ts:18-39](), [__tests__/scripts/dev-with-automation.test.ts:31-32]()

---

## 3. Session API Keys and Security Model

To ensure secure communication between the frontend, agent-server, and automation backends without manual credential entry during local development, the stack generates and persists session API keys.

### Key Management Functions
- **`getOrCreatePersistedApiKey`**: Ensures a stable `X-Session-API-Key` is generated and stored in `~/.openhands/agent-canvas/api-key.txt` [scripts/dev-safe.mjs:148-180]().
- **`DEFAULT_API_KEY_PATH`**: Points to `path.join(homedir(), ".openhands", "agent-canvas", "api-key.txt")` [scripts/dev-safe.mjs:84-89]().
- **`DEFAULT_SECRET_KEY_PATH`**: Points to `path.join(homedir(), ".openhands", "agent-canvas", "secret-key.txt")` for `OH_SECRET_KEY` encryption shared across dev and Docker modes [scripts/dev-safe.mjs:101-106]().

Sources: [scripts/dev-safe.mjs:68-106](), [scripts/dev-safe.mjs:148-180]()

---

## 4. Process Lifecycle and Subprocess Management

Stack orchestration requires managing multiple long-running subprocesses safely. The logic in `scripts/dev-process-utils.mjs` provides robust handling for process trees.

### Process Management Flow

```mermaid
sequenceDiagram
    participant Main as ""dev-with-automation.mjs""
    participant Utils as ""dev-process-utils.mjs""
    participant Proc as ""Subprocess (uvx/npm)""

    Main->>Utils: "spawnService(name, command, args)"
    Utils->>Proc: "spawn(command, args, getProcessTreeSpawnOptions())"
    Note over Utils: "Track PID in ShutdownHookRegistry"
    
    loop Monitoring
        Main->>Utils: "isProcessRunning(pid)"
    end

    Main->>Utils: "signalProcessTree(pid, 'SIGTERM')"
    Utils->>Proc: "Kill entire process group"
```
Sources: [scripts/dev-with-automation.mjs:88-93]()

### Key Code Entities
- **`createShutdownHookRegistry`**: A registry that ensures all spawned backends are killed when the main Node process exits (e.g., via `Ctrl+C`) [scripts/dev-with-automation.mjs:88-88]().
- **`signalProcessTree`**: Sends signals to an entire process group, preventing orphaned Python processes when `uvx` is interrupted [scripts/dev-safe.mjs:24-24]().
- **`getProcessTreeSpawnOptions`**: Configures platform-specific spawn options (such as detached process groups on POSIX) to enable clean child process termination [scripts/dev-safe.mjs:22-22]().

Sources: [scripts/dev-safe.mjs:21-25](), [scripts/dev-with-automation.mjs:87-93]()

---

# Page: Ingress Proxy and Static Server

# Ingress Proxy and Static Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/bin/agent-canvas.test.ts](__tests__/bin/agent-canvas.test.ts)
- [__tests__/scripts/dev-safe.test.ts](__tests__/scripts/dev-safe.test.ts)
- [__tests__/scripts/dev-static.test.ts](__tests__/scripts/dev-static.test.ts)
- [__tests__/scripts/dev-with-automation.test.ts](__tests__/scripts/dev-with-automation.test.ts)
- [__tests__/scripts/runtime-services-info.test.ts](__tests__/scripts/runtime-services-info.test.ts)
- [bin/agent-canvas.mjs](bin/agent-canvas.mjs)
- [scripts/dev-safe.mjs](scripts/dev-safe.mjs)
- [scripts/dev-static.mjs](scripts/dev-static.mjs)
- [scripts/dev-with-automation.mjs](scripts/dev-with-automation.mjs)
- [scripts/runtime-services-info.mjs](scripts/runtime-services-info.mjs)

</details>



The Agent Canvas stack uses a path-based routing model to orchestrate traffic between the frontend and multiple backend services. This is implemented via two primary scripts: `scripts/ingress.mjs`, used in development to proxy multiple live services, and `scripts/static-server.mjs`, used in production and Docker environments to serve the pre-built frontend while proxying backend requests and injecting runtime window globals.

Sources: [scripts/ingress.mjs:1-38](), [scripts/static-server.mjs:1-28]()

## Routing Architecture

The system uses a single entry point (typically port `8000`) that routes traffic based on URL path prefixes using helper functions defined in `scripts/proxy-utils.mjs`. This allows the frontend to communicate with both the OpenHands Agent Server and the Automation Backend through the same origin, simplifying authentication and avoiding Cross-Origin Resource Sharing (CORS) complexities.

Title: Path-based Routing Architecture and Code Mapping
```mermaid
graph TD
    subgraph "Ingress_Layer"
        Proxy["ingressServer(req, res)<br/>scripts/ingress.mjs"]
        StaticProxy["staticServer(req, res)<br/>scripts/static-server.mjs"]
    end

    subgraph "Routing_Logic"
        Router["createRouter(routes)<br/>scripts/proxy-utils.mjs:22"]
        Matcher["matchesPathPrefix(url, prefix)<br/>scripts/proxy-utils.mjs:14"]
    end

    subgraph "Backends"
        Frontend["Vite / Static Files<br/>/*"]
        AgentServer["Agent Server<br/>/api/*, /sockets, /server_info"]
        Automation["Automation Backend<br/>/api/automation/*"]
        VSCode["OpenVSCode Server<br/>/vscode/*"]
    end

    Proxy --> Router
    StaticProxy --> Router
    Router --> Matcher
    Matcher --> Frontend
    Matcher --> AgentServer
    Matcher --> Automation
    Matcher --> VSCode
```
**Figure 1: Path-based Routing Architecture and Code Mapping**

The routing priority is determined by sorting route prefixes by length in descending order, ensuring that more specific routes take precedence [scripts/proxy-utils.mjs:22-25](). For example, `/api/automation` matches before `/api`.

Sources: [scripts/proxy-utils.mjs:14-35](), [scripts/ingress.mjs:174-195](), [scripts/static-server.mjs:15-28]()

## Ingress Proxy (`ingress.mjs`)

The `scripts/ingress.mjs` script is a standalone Node.js HTTP reverse proxy. It is used by the development launchers (`scripts/dev-with-automation.mjs`) to unify the multi-service development stack.

### Key Functions and Lifecycle
*   `parseArgs()`: Parses command-line options such as `--port`, `--host`, `--route`, `--default`, and `--runtime-services-info` [scripts/ingress.mjs:43-95]().
*   `buildConfig(args, env)`: Merges command-line configuration with environment variables (`INGRESS_PORT`, `INGRESS_ROUTES`, `INGRESS_DEFAULT`, `INGRESS_RUNTIME_SERVICES_INFO`) [scripts/ingress.mjs:146-168]().
*   `startIngress(config)`: Binds the HTTP server, initializes `createRouter` and `createProxyHandlers`, and registers WebSocket upgrade handlers [scripts/ingress.mjs:174-322]().

Sources: [scripts/ingress.mjs:43-168](), [scripts/ingress.mjs:174-322](), [scripts/proxy-utils.mjs:22-35]()

## Static Server (`static-server.mjs`)

In production or Docker environments, `scripts/static-server.mjs` replaces the Vite dev server. It serves pre-built assets from the designated directory (default `build/`) using `sirv` while maintaining identical proxy routing logic [scripts/static-server.mjs:4-36]().

### Single Page Application (SPA) Support
The server handles SPA navigation by falling back to `index.html` for requests that do not match a static file extension (e.g., `.js`, `.css`, `.png`) and are not caught by a backend proxy route [scripts/static-server.mjs:51-76]().

### HTML Injection of Window Globals
A critical capability of `static-server.mjs` is intercepting requests for `index.html` and injecting runtime configuration directly into window globals before rendering. This permits dynamic configuration of pre-built frontend bundles.

| Injected Global Property | CLI Flag / Source | Purpose |
| :--- | :--- | :--- |
| `window.__AGENT_CANVAS_SESSION_API_KEY__` | `--session-api-key` | Auto-authenticates the UI to the backend in local mode [scripts/static-server.mjs:137-139](). |
| `window.__AGENT_CANVAS_AUTH_REQUIRED__` | `--auth-required` | Forces the API key entry screen in public/multi-user mode [scripts/static-server.mjs:161-163](). |
| `window.__AGENT_CANVAS_RUNTIME_SERVICES_INFO__` | `--runtime-services-info` | Injects metadata about available sandbox services [scripts/static-server.mjs:140-142](). |
| `window.__AGENT_CANVAS_VSCODE_BASE_PATH__` | `--vscode-base-path` | Configures the path prefix for the embedded editor [scripts/static-server.mjs:149-158](). |

Sources: [scripts/static-server.mjs:30-46](), [scripts/static-server.mjs:88-196]()

## Runtime Services and `/server_info` Injection

Both ingress and static servers implement a mechanism to intercept and augment the Agent Server's `/server_info` response via `proxyServerInfoRequest` [scripts/proxy-utils.mjs:70-186]().

### Data Flow and Code Execution
When a client requests `/server_info`, the proxy fetches the response from the Agent Server, parses the JSON payload, and merges in a `runtime_services` block generated by `buildRuntimeServicesInfo` [scripts/runtime-services-info.mjs:60-149]().

Title: Server Info and Runtime Services Injection Flow
```mermaid
sequenceDiagram
    participant Browser as BrowserClient
    participant Proxy as proxyServerInfoRequest<br/>scripts/proxy-utils.mjs:70
    participant AS as AgentServer<br/>/server_info

    Browser->>Proxy: GET /server_info
    Proxy->>AS: GET /server_info
    AS-->>Proxy: HttpResponse (JSON body)
    Note over Proxy: JSON.parse(originalBody)<br/>Merge runtime_services
    Proxy-->>Browser: HttpResponse (Augmented JSON with runtime_services)
```
**Figure 2: Server Info and Runtime Services Injection Flow**

This `runtime_services` metadata block informs the agent about reachable internal URLs (such as the automation service and agent server API endpoints) without requiring runtime probing [scripts/runtime-services-info.mjs:1-22]().

Sources: [scripts/proxy-utils.mjs:70-186](), [scripts/runtime-services-info.mjs:60-149]()

## Docker Entrypoint Orchestration

In the official Docker image, `docker/entrypoint.sh` coordinates the startup of the multi-service stack using `static-server.mjs` as the outer ingress layer.

*   It generates and persists a session API key if not explicitly supplied [docker/entrypoint.sh:35-42]().
*   It invokes `static-server.mjs` with `--session-api-key`, `--route` mappings for the agent server and automation backend, and `--runtime-services-info` [docker/entrypoint.sh:3-56]().
*   It performs base path normalization to prevent path collisions between `AGENT_CANVAS_BASE_PATH` and `VSCODE_BASE_PATH` [docker/entrypoint.sh:98-115]().

Sources: [docker/entrypoint.sh:1-118]()

---

# Page: Vite Build Configuration

# Vite Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/context-menu/tools-context-menu.test.tsx](__tests__/components/context-menu/tools-context-menu.test.tsx)
- [__tests__/vite-config.test.ts](__tests__/vite-config.test.ts)
- [src/components/features/controls/tools-context-menu.tsx](src/components/features/controls/tools-context-menu.tsx)
- [src/components/features/conversation-panel/conversation-card/conversation-card-context-menu.tsx](src/components/features/conversation-panel/conversation-card/conversation-card-context-menu.tsx)
- [src/components/features/conversation-panel/conversation-card/conversation-tag-chips.tsx](src/components/features/conversation-panel/conversation-card/conversation-tag-chips.tsx)
- [src/components/features/conversation/conversation-overview-context-menu.tsx](src/components/features/conversation/conversation-overview-context-menu.tsx)
- [src/components/features/conversation/conversation-tabs/conversation-tabs-context-menu.tsx](src/components/features/conversation/conversation-tabs/conversation-tabs-context-menu.tsx)
- [src/components/features/skills/skill-card-pill-row.tsx](src/components/features/skills/skill-card-pill-row.tsx)
- [src/components/shared/buttons/styled-tooltip.tsx](src/components/shared/buttons/styled-tooltip.tsx)

</details>



This page documents the Vite build configuration (`vite.config.ts`) for Agent Canvas, detailing development server proxy settings, browser compatibility dependency pre-bundling strategies, Rolldown-based code splitting for production application builds, and library entrypoints for npm package distribution.

---

## Proxy Configuration and Development Server

During local development, the Vite development server functions as a reverse proxy that intercepts HTTP API requests and WebSocket streams, routing them upstream to the active backend services.

### Routing Model and Data Flow

The following diagram bridges the natural language space of user operations to the code entities within Vite configuration and upstream agent servers:

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UI["Agent Canvas UI Client"]
    end

    subgraph "Code_Entity_Space"
        VP["vite.config.ts (defineConfig)"]
        VA["Vite Dev Server (server.middlewares)"]
    end

    subgraph "Backend_Entity_Space"
        AS["agent-server (VITE_BACKEND_HOST)"]
    end

    UI -- "HTTP /api/*" --> VP
    UI -- "WS /sockets" --> VP
    UI -- "HTTP /" --> VA
    
    VP -- "target: PROTOCOL + VITE_BACKEND_HOST" --> AS
    VP -- "ws: true" --> AS
```
**Sources:** [__tests__/vite-config.test.ts:9-30](), [vite.config.ts:103-120]()

### Implementation Details

Environment configuration is parsed using Vite's `loadEnv` mechanism to determine upstream connection properties:
- **`VITE_BACKEND_HOST`**: Directs proxy requests to the designated backend address (defaulting to `127.0.0.1:8000`) [vite.config.ts:105]().
- **TLS and Verification**: `VITE_USE_TLS` and `VITE_INSECURE_SKIP_VERIFY` govern secure socket layers and certificate validation for upstream connections [vite.config.ts:106-109]().
- **Runtime Services Injection**: Metadata defined via `VITE_RUNTIME_SERVICES_INFO` is merged directly into proxied `/server_info` responses [vite.config.ts:113-118]().

**Sources:** [vite.config.ts:103-120](), [__tests__/vite-config.test.ts:9-30]()

---

## Dependency Pre-bundling Strategy

To prevent browser connection throttling, circular import deadlocks, and "504 Gateway Timeout" errors during initial client bootstrapping (particularly in environments like Safari), Vite's dependency optimization engine is explicitly tuned.

### Optimization Configuration

- **`optimizeDeps.include`**: Pre-bundles core UI framework and routing packages, ensuring they are resolved as pre-compiled common chunks:
  - `react` [__tests__/vite-config.test.ts:23]()
  - `react/jsx-runtime` [__tests__/vite-config.test.ts:24]()
  - `react-dom/client` [__tests__/vite-config.test.ts:25]()
  - `react-router/dom` [__tests__/vite-config.test.ts:26]()
- **Path Resolution**: Relies on Vite's native `tsconfigPaths` feature rather than external plugins to resolve workspace path aliases [__tests__/vite-config.test.ts:83-92]().

**Sources:** [__tests__/vite-config.test.ts:9-93]()

---

## Build Targets and Library Entrypoints

Agent Canvas builds diverge based on environment control flags, supporting both a production application build and an npm library package build.

### App Build (Rolldown & Code Splitting)

Production bundles utilize Rolldown output groups to isolate heavy vendor chunks, mitigating circular dependency evaluation errors (such as runtime failures in HeroUI or markdown rendering engines) [__tests__/vite-config.test.ts:95-126]().

| Group Name | Chunk Matcher / Contents | Purpose |
|------------|--------------------------|---------|
| `vendor-styling` | `@heroui`, `tailwind-variants`, `tailwind-merge`, `clsx` | Isolates core styling initialization into an immutable vendor chunk [__tests__/vite-config.test.ts:95-126](). |
| `vendor` | General `node_modules` | Sliced with `maxSize` capped at `450KB` and entries awareness [__tests__/vite-config.test.ts:114-124](). |

**Sources:** [__tests__/vite-config.test.ts:95-126]()

### Library Build (`build:lib`)

When `BUILD_LIB=true` is activated, Vite switches into library mode to compile the distribution package [__tests__/vite-config.test.ts:128-153]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Pkg["npm Package Distribution"]
    end

    subgraph "Code_Entity_Space"
        LibConfig["vite.config.ts (BUILD_LIB=true)"]
        EntryPoint["src/lib/index.ts"]
        RollupOut["rollupOptions.output (ES & CJS)"]
    end

    subgraph "Output_Artifacts"
        ESM["ES Modules (preserveModules: true)"]
        CJS["CommonJS (preserveModules: true)"]
        CSS["Scoped Stylesheet (styles.css)"]
    end

    Pkg --> LibConfig
    LibConfig --> EntryPoint
    EntryPoint --> RollupOut
    RollupOut --> ESM
    RollupOut --> CJS
    RollupOut --> CSS
```
Usage of preserved modules ensures downstream consumers can tree-shake individual components cleanly:
- **Formats**: Emits dual ES and CJS formats with `preserveModules: true` and `preserveModulesRoot: "src"` [__tests__/vite-config.test.ts:135-152]().
- **Copy Public Directory**: Disabled (`copyPublicDir: false`) during library packaging to avoid polluting npm tarballs with web server assets [__tests__/vite-config.test.ts:134]().

**Sources:** [__tests__/vite-config.test.ts:128-201]()

---

## Static Server and Ingress Proxy Integration

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Proxy["scripts/ingress.mjs"]
    end

    subgraph "Code_Entity_Space"
        RouteAuto["/api/automation/*"]
        RouteApi["/api/*"]
        RouteWs["/sockets"]
        RouteDefault["/* (Static UI)"]
    end

    subgraph "Backend_Entity_Space"
        AutoSrv["automation-backend (:18001)"]
        AgentSrv["agent-server (:18000)"]
        StaticSrv["static-server.mjs"]
    end

    Proxy -- "Forward" --> RouteAuto --> AutoSrv
    Proxy -- "Forward" --> RouteApi --> AgentSrv
    Proxy -- "Forward" --> RouteWs --> AgentSrv
    Proxy -- "Fallback" --> RouteDefault --> StaticSrv
```
**Sources:** [__tests__/vite-config.test.ts:9-30](), [vite.config.ts:103-120]()

- **`scripts/static-server.mjs`**: Manages SPA routing fallbacks and injects required runtime window globals (`window.__AGENT_CANVAS_SESSION_API_KEY__`, etc.) directly into compiled HTML assets.
- **`scripts/ingress.mjs`**: Orchestrates path-based routing across the automation backend, agent server, and static frontend server.

**Sources:** [__tests__/vite-config.test.ts:9-30](), [vite.config.ts:103-120]()

---

# Page: Backend Registry and Connection Management

# Backend Registry and Connection Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/routes/conversation-backend-switch.test.tsx](__tests__/routes/conversation-backend-switch.test.tsx)
- [__tests__/stores/optimistic-user-message-store.test.ts](__tests__/stores/optimistic-user-message-store.test.ts)
- [src/hooks/mutation/use-cloud-sandbox-auto-resume.ts](src/hooks/mutation/use-cloud-sandbox-auto-resume.ts)
- [src/stores/optimistic-user-message-store.ts](src/stores/optimistic-user-message-store.ts)

</details>



The Backend Registry system manages the lifecycle of connections between the Agent Canvas frontend and multiple agent-server instances. It handles URL resolution, persistent storage of backend configurations, authentication header injection, and real-time health monitoring for both Local and Cloud environments.

For details on the core architecture and storage mechanisms, see [Backend Registry Architecture](#5.1).

## System Overview

The backend registry bridges the "Natural Language Space" of user-defined environments (e.g., "Local Dev", "Production Cloud") to the "Code Entity Space" of API clients and connection state.

### Backend Connection Flow

```mermaid
graph TD
    subgraph "Registry Persistence"
        Storage["storage.ts"]
        ActiveStore["active-store.ts"]
        HealthStorage["health-storage.ts"]
    end

    subgraph "Connection Management"
        Registry["ActiveBackendContext"]
        Health["useBackendsHealth"]
        Auth["auth.ts"]
    end

    subgraph "External Targets"
        LocalOH["LocalAgentServer<br/>(http://localhost:8001)"]
        CloudOH["OpenHandsCloud<br/>(https://app.all-hands.dev)"]
    end

    Storage --> Registry
    ActiveStore --> Registry
    Registry --> Health
    Registry --> Auth
    HealthStorage -.-> Health
    
    Health -- "probeBackendWithQuickRetry" --> LocalOH
    Health -- "probeBackendWithQuickRetry" --> CloudOH
    Auth -- "X-Session-API-Key" --> LocalOH
    Auth -- "Bearer / Cookie" --> CloudOH
```

Sources: [src/contexts/active-backend-context.tsx:1-40](), [src/hooks/query/use-backends-health.ts:150-173](), [src/api/backend-registry/health-storage.ts:1-15]()

### Core Entities and Symbols

The registry distinguishes between different `BackendKind` types and manages their unique authentication requirements and version compatibility.

```mermaid
classDiagram
    class Backend {
        +string id
        +string name
        +string host
        +string apiKey
        +BackendKind kind
        +string authMode
    }

    class BackendHealth {
        +boolean isConnected
        +number consecutiveFailures
        +string lastError
        +boolean disabled
    }

    class ActiveBackendContext {
        +Backend[] backends
        +ActiveBackendState active
        +setActive(id)
        +updateBackend(id, partial)
        +removeBackend(id)
    }

    class AgentServerCompatibility {
        +MINIMUM_COMPATIBLE_AGENT_SERVER_VERSION
        +validateLocalBackend(backend)
        +isAgentServerAuthError(error)
    }

    Backend -- BackendHealth : "monitored by"
    ActiveBackendContext *-- Backend : "manages"
    AgentServerCompatibility ..> Backend : "validates"
```

Sources: [src/api/backend-registry/types.ts:1-23](), [src/hooks/query/use-backends-health.ts:175-185](), [src/contexts/active-backend-context.tsx:15-35](), [src/api/agent-server-compatibility.ts:20-25]()

## Connection Subsystems

### Backend Registry Architecture
The registry uses persistence layers to manage known backends in `localStorage` [src/api/backend-registry/storage.ts:1-15](). The `ActiveBackendContext` provides a unified provider for the application to consume the currently selected backend, handling default backend initialization and managing `ActiveBackendState` which includes cloud organization scopes [src/api/backend-registry/types.ts:15-30]().

For details, see [Backend Registry Architecture](#5.1).

Sources: [src/api/backend-registry/storage.ts:1-15](), [src/api/backend-registry/types.ts:15-30](), [src/contexts/active-backend-context.tsx:1-40]()

### Backend Health Monitoring
Connectivity is maintained via the `useBackendsHealth` hook, which performs polling at regular intervals to track state [src/hooks/query/use-backends-health.ts:28-36](). It utilizes a `probeBackendWithQuickRetry` strategy with retry limits to absorb transient network blips [src/hooks/query/use-backends-health.ts:160-173](). The system tracks consecutive failures and manages circuit breaking thresholds [src/api/backend-registry/health-storage.ts:1-15]().

For details, see [Backend Health Monitoring](#5.2).

Sources: [src/hooks/query/use-backends-health.ts:28-36](), [src/hooks/query/use-backends-health.ts:160-173](), [src/api/backend-registry/health-storage.ts:1-15]()

### Backend UI and Authentication
The user interface for connection management includes the `BackendSelector` for switching environments and the `ManageBackendsModal` for CRUD operations [src/components/features/backends/manage-backends-modal.tsx:72-115](). Authentication for Cloud backends is handled via `DeviceFlowAuth`, implementing the OAuth 2.0 Device Authorization Grant [src/components/features/backends/device-flow-auth.tsx:1-25](). The `BackendFormModal` provides URL normalization, such as prepending schemes for local and remote hosts [src/components/features/backends/backend-form-modal.tsx:112-130]().

For details, see [Backend UI: Selector, Forms, and Auth](#5.3).

Sources: [src/components/features/backends/manage-backends-modal.tsx:72-115](), [src/components/features/backends/device-flow-auth.tsx:1-25](), [src/components/features/backends/backend-form-modal.tsx:112-130]()

## Bootstrapping and Recovery

When the application starts, the `root.tsx` layout acts as a guard. If the active backend is unreachable, requires authentication, or is running an incompatible version, the app renders specialized recovery screens instead of the main dashboard [src/root.tsx:138-164]().

| Component | Trigger | Role |
| :--- | :--- | :--- |
| `OnboardingModal` | No backends configured | Guided first-run setup [src/root.tsx:78-85]() |
| `ManageBackendsModal` | Active backend offline | Recovery interface to switch/fix hosts [src/root.tsx:138-164]() |
| `ApiKeyEntryScreen` | HTTP 401 (Public Mode) | Prompt for `X-Session-API-Key` [src/root.tsx:74-76]() |
| `BackendFormModal` | Locked-to-Cloud first run | Direct Cloud login gate [src/root.tsx:182-195]() |

Sources: [src/root.tsx:65-95](), [src/api/agent-server-compatibility.ts:44-62](), [src/api/agent-server-compatibility.ts:75-87]()

---

# Page: Backend Registry Architecture

# Backend Registry Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/routes/conversation-backend-switch.test.tsx](__tests__/routes/conversation-backend-switch.test.tsx)
- [__tests__/stores/optimistic-user-message-store.test.ts](__tests__/stores/optimistic-user-message-store.test.ts)
- [src/components/features/backends/backend-row.tsx](src/components/features/backends/backend-row.tsx)
- [src/hooks/mutation/use-cloud-sandbox-auto-resume.ts](src/hooks/mutation/use-cloud-sandbox-auto-resume.ts)
- [src/stores/optimistic-user-message-store.ts](src/stores/optimistic-user-message-store.ts)

</details>



The Backend Registry system (`src/api/backend-registry/`) manages the lifecycle, persistence, health-aware fallback, and connection configuration for multiple agent-server instances. It allows Agent Canvas to transparently switch between local development servers, cloud-hosted production instances, and managed tunnels while maintaining isolated state, authentication, and query caches per environment.

Sources: [src/api/backend-registry/active-store.ts:1-20](), [src/contexts/active-backend-context.tsx:1-40]()

---

## 1. Backend Types and Data Models

The registry models all endpoints as `Backend` objects, supporting two primary operational kinds: `local` (direct agent-server protocol or local port forwards) and `cloud` (multi-tenant SaaS infrastructure) [src/api/backend-registry/types.ts:1-23]().

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique identifier (e.g., UUID generated via `generateId()` or `SEEDED_DEFAULT_BACKEND_ID`) [src/api/backend-registry/types.ts:5](), [src/contexts/active-backend-context.tsx:44-52]() |
| `name` | `string` | Human-readable label displayed in `BackendSelector` [src/api/backend-registry/types.ts:6]() |
| `host` | `string` | Base URL of the target agent-server or cloud tenant origin [src/api/backend-registry/types.ts:7]() |
| `apiKey` | `string` | Session token or bearer credential for the backend [src/api/backend-registry/types.ts:8]() |
| `kind` | `"local" \| "cloud"` | Operational tier controlling API protocol capabilities and UI affordances [src/api/backend-registry/types.ts:9]() |
| `authMode` | `"api-key" \| "cookie"` | Mechanism used for request authorization (`api-key` header vs HTTP-only cookies) [src/api/backend-registry/types.ts:10]() |
| `connectionRevision` | `number` | Increments whenever host or credentials change, invalidating dependent React Query caches [src/api/backend-registry/types.ts:11-12]() |
| `marsSessionId` | `string` | Optional DigitalOcean MARS tunnel identifier for managed agent sessions [src/api/backend-registry/types.ts:13-19]() |

Title: Code Entity Space for Backend Types
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        Backend["Backend Interface<br/>id, name, host, apiKey, kind, authMode"]
        BackendSelection["BackendSelection<br/>backendId, orgId"]
        ResolvedActiveBackend["ResolvedActiveBackend<br/>backend, orgId"]
    end

    subgraph "OperationalKinds"
        Local["kind: local<br/>(Agent Server Protocol)"]
        Cloud["kind: cloud<br/>(SaaS / Cookie or Bearer)"]
    end

    Backend --> Local
    Backend --> Cloud
    BackendSelection --> ResolvedActiveBackend
    Backend --> ResolvedActiveBackend
```

Sources: [src/api/backend-registry/types.ts:1-32]()

---

## 2. Storage and Automatic Seeding

Persistence is handled by `src/api/backend-registry/storage.ts`, which serializes the registered backend array to `localStorage` under `BACKENDS_STORAGE_KEY` (`openhands-backends`) and active selection state to `sessionStorage` under `ACTIVE_BACKEND_STORAGE_KEY` (`openhands-active-backend`) [src/api/backend-registry/storage.ts:13-14]().

### Seeding Strategies (`default-backend.ts`)
When storage is empty or uninitialized, the registry consults `src/api/backend-registry/default-backend.ts` to provision initial backends:
- **Default Local Seed**: If `VITE_BACKEND_BASE_URL` and `VITE_SESSION_API_KEY` are provided at build/runtime, `makeDefaultLocalBackend()` seeds a local backend with ID `default-local` (`SEEDED_DEFAULT_BACKEND_ID`) [src/api/backend-registry/storage.ts:122-128]().
- **Locked Cloud Seed**: If `window.__AGENT_CANVAS_LOCK_TO_CLOUD__` is set, `makeLockedCloudBackend()` forces the registry into a single cookie-auth cloud mode (`LOCKED_CLOUD_BACKEND_ID`), overriding local entries [src/api/backend-registry/storage.ts:108-116]().

Title: Storage and Seeding Architecture
```mermaid
graph TD
    subgraph "StorageLayer"
        LocalStorage["window.localStorage<br/>openhands-backends"]
        SessionStorage["window.sessionStorage<br/>openhands-active-backend"]
    end

    subgraph "ModuleSpace"
        ReadBackends["readStoredBackends()"]
        WriteBackends["writeStoredBackends()"]
        MakeDefault["makeDefaultLocalBackend()<br/>makeLockedCloudBackend()"]
    end

    LocalStorage <--> ReadBackends
    LocalStorage <--> WriteBackends
    MakeDefault --> ReadBackends
    SessionStorage --> ReadBackends
```

Sources: [src/api/backend-registry/storage.ts:13-14](), [src/api/backend-registry/storage.ts:104-149]()

---

## 3. Active Store and Resolution Logic (`active-store.ts`)

The `src/api/backend-registry/active-store.ts` module manages the synchronous in-memory `Snapshot` containing the registered backends, active selection, and resolved active backend [src/api/backend-registry/active-store.ts:18-22]().

### Fallback Selection on Removal
When an active backend is deleted or removed from the registry, `computeSnapshot()` invokes `pickFallbackBackend()` [src/api/backend-registry/active-store.ts:54-95](). This algorithm prioritizes **healthy local backends** (consulting the health store via `getBackendHealthEntry()`) over cloud or dead local backends, ensuring that the user does not land on an unreachable instance [src/api/backend-registry/active-store.ts:54-64]().

### Effective Local Backend
Services implementing the local agent-server protocol (such as conversation CRUD, MCP configuration, and secrets management) invoke `getEffectiveLocalBackend()` [src/api/backend-registry/active-store.ts:148-152](). This function returns the active backend *only* if its `kind` is `"local"` and it is not the `NO_BACKEND` sentinel, returning `null` when a cloud backend is active [src/api/backend-registry/active-store.ts:31-41](), [src/api/backend-registry/active-store.ts:148-152]().

Title: Selection Resolution Flow
```mermaid
graph TD
    subgraph "ActiveStoreModule"
        GetActive["getActiveBackend()"]
        Compute["computeSnapshot()"]
        PickFallback["pickFallbackBackend()"]
        EffLocal["getEffectiveLocalBackend()"]
    end

    subgraph "HealthStoreModule"
        HealthCheck["getBackendHealthEntry(id)"]
    end

    GetActive --> Compute
    Compute --> |"Selection Missing / Removed"| PickFallback
    PickFallback --> HealthCheck
    Compute --> EffLocal
```

Sources: [src/api/backend-registry/active-store.ts:31-95](), [src/api/backend-registry/active-store.ts:148-152]()

---

## 4. React Integration via `ActiveBackendContext`

The React component layer interacts with the store through `ActiveBackendProvider` and the `useActiveBackendContext` hook defined in `src/contexts/active-backend-context.tsx` [src/contexts/active-backend-context.tsx:32-42](). It uses `React.useSyncExternalStore` to subscribe to store mutations without triggering unnecessary React re-renders [src/contexts/active-backend-context.tsx:77-81]().

### Context Operations
- **`setActive(backendId, orgId)`**: Updates active storage, clears cached compatibility info via `clearCachedAgentServerInfo()`, and updates telemetry context [src/contexts/active-backend-context.tsx:83-122]().
- **`addBackend(backend)`**: Generates a unique UUID, appends the entry to registered backends, and automatically switches the active selection to the new backend (`BM-001`) [src/contexts/active-backend-context.tsx:44-52](), [src/contexts/active-backend-context.tsx:124-140]().
- **`updateBackend(id, patch)`**: Updates metadata and increments `connectionRevision` when hosts or API keys change, triggering health reprobing [src/contexts/active-backend-context.tsx:142-183]().
- **`removeBackend(id)`**: Deletes a backend entry and safely tears down associated MARS tunnel sessions if applicable [src/contexts/active-backend-context.tsx:185-201]().

Sources: [src/contexts/active-backend-context.tsx:72-205]()

---

## 5. URL Selection and Cross-Tab Context

To ensure links opened in new tabs (via middle-click or `Ctrl`/`Cmd`-click) resolve against the correct backend rather than falling back to `localStorage`'s last-used global, `src/api/backend-registry/url-selection.ts` injects query parameters [src/api/backend-registry/url-selection.ts:7-17]().

### Query Parameters
- `backend`: Pins the target `backend.id` [src/api/backend-registry/url-selection.ts:18]().
- `org`: Pins the active organization ID for cloud backends [src/api/backend-registry/url-selection.ts:19]().

Functions like `withBackendSelectionParams()` decorate outgoing paths, while `readBackendSelectionFromUrl()` inspects search parameters upon tab boot to seed `sessionStorage` [src/api/backend-registry/url-selection.ts:26-78]().

Title: URL Pinning and Navigation
```mermaid
graph LR
    subgraph "UrlSelectionModule"
        WBSP["withBackendSelectionParams()"]
        RBS["readBackendSelectionFromUrl()"]
    end

    subgraph "ActiveStoreModule"
        ReadInit["readInitialSelection()"]
    end

    WBSP -- "Appends ?backend=ID&org=ORG" --> Link["Navigation Link"]
    Link --> RBS
    RBS --> ReadInit
```

Sources: [src/api/backend-registry/url-selection.ts:26-78]()

---

## 6. Authentication Header Injection

The `src/api/backend-registry/auth.ts` module bridges backend records to HTTP client requests. Depending on the backend `kind` and `authMode`, it injects appropriate headers:
- For `local` or `api-key` authentication, it injects `X-Session-API-Key` using the backend's `apiKey`.
- For `cloud` or `cookie` authentication, authorization relies on cookies or `Authorization: Bearer` headers managed by proxy layers.

Sources: [src/api/backend-registry/auth.ts:1-18](), [src/api/backend-registry/types.ts:1-10]()

---

# Page: Backend Health Monitoring

# Backend Health Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/hooks/query/use-task-polling.test.tsx](__tests__/hooks/query/use-task-polling.test.tsx)
- [__tests__/query-client-config.behavior.test.ts](__tests__/query-client-config.behavior.test.ts)
- [__tests__/utils/status.test.ts](__tests__/utils/status.test.ts)
- [__tests__/utils/transient-error-retry.test.ts](__tests__/utils/transient-error-retry.test.ts)
- [src/components/features/backends/backend-version.tsx](src/components/features/backends/backend-version.tsx)
- [src/hooks/query/use-shared-conversation.ts](src/hooks/query/use-shared-conversation.ts)
- [src/hooks/query/use-task-polling.ts](src/hooks/query/use-task-polling.ts)
- [src/hooks/use-connection-error-grace-period.ts](src/hooks/use-connection-error-grace-period.ts)
- [src/query-client-config.ts](src/query-client-config.ts)
- [src/utils/transient-error-retry.ts](src/utils/transient-error-retry.ts)

</details>



This page documents the `useBackendsHealth` polling architecture, `probeBackendWithQuickRetry`, circuit breaking mechanisms, health statuses, agent-server compatibility checks, and the status dot UI.

## Overview

Backend health monitoring is responsible for verifying that the frontend can communicate with its configured agent-server instances. It tracks three primary connectivity states across registered backends:
- **Connected**: The backend is reachable, authorized, and running a compatible version.
- **Disconnected**: The backend is reachable but has an authentication or configuration issue (e.g., an invalid API key or a version mismatch).
- **Unavailable**: The backend is network-unreachable or has exceeded its consecutive failure threshold.

Sources: [src/hooks/query/use-backends-health.ts:175-190](), [src/components/features/backends/backend-status-dot.tsx:1-15]()

## Implementation Details

### The `useBackendsHealth` Polling Hook
The core monitoring logic is driven by the `useBackendsHealth` hook, which manages a TanStack Query-based polling loop using `useQueries`. It accepts an array of `Backend` objects and returns a mapping of backend IDs to their active `BackendHealth` status.

- **Polling Intervals**: Health probes execute every 30 seconds for local backends (`REFRESH_INTERVAL_MS`), while cloud instances utilize a 5-minute interval (`CLOUD_REFRESH_INTERVAL_MS`) [src/hooks/query/use-backends-health.ts:31-35]().
- **Quick Retry Strategy**: Upon encountering a probe failure, the system delegates to `probeBackendWithQuickRetry` to execute rapid, immediate retries (up to 2 times with a 300ms delay) to differentiate transient network blips from hard transport failures [src/hooks/query/use-backends-health.ts:126-127](), [src/hooks/query/use-backends-health.ts:160-173]().
- **Circuit Breaking**: Consecutive failures are tracked inside `health-store.ts`. If a backend exceeds `MAX_CONSECUTIVE_FAILURES` (default 3), it is marked as disabled to prevent UI rendering thrashing during unstable network conditions [src/api/backend-registry/health-storage.ts:10-15](), [src/api/backend-registry/health-store.ts:1-25]().

Sources: [src/hooks/query/use-backends-health.ts:1-180](), [src/api/backend-registry/health-store.ts:1-25]()

### Health Probe Sequence
The probe logic branches depending on whether the backend is local or cloud-hosted:
1. **Local agent-server**: Invokes `validateLocalBackend`, which performs timeout-guarded HTTP requests against `/api/settings` (validating the session API key) and `/server_info` (validating version compatibility) [src/hooks/query/use-backends-health.ts:118](), [src/api/agent-server-compatibility.ts:1-40]().
2. **Cloud**: Calls `getCloudOrganizations` (using cookie-based auth) or `getCurrentCloudApiKey` (using API key auth) directly against the cloud endpoint [src/hooks/query/use-backends-health.ts:98-102]().

```mermaid
sequenceDiagram
    participant "useBackendsHealth" as Hook
    participant "probeBackendWithQuickRetry" as Probe
    participant "Agent Server API" as API
    participant "health-store.ts" as Store

    Hook->>Probe: "Start Probe (Interval: 30s)"
    Probe->>API: "GET /server_info (via validateLocalBackend)"
    alt "Success"
        Probe->>API: "GET /api/settings (Auth Check)"
        API-->>Probe: "200 OK"
        Probe->>Store: "recordBackendSuccess()"
        Probe-->>Hook: "{ isConnected: true }"
    else "401 Unauthorized"
        Probe->>Store: "recordBackendSuccess() (Auth is reachable)"
        Probe-->>Hook: "{ isConnected: false, error: 'Invalid API key' }"
    else "Network Failure"
        Probe->>Probe: "Retry (2x, 300ms delay)"
        alt "All Retries Fail"
            Probe->>Store: "recordBackendFailure()"
            alt "Count >= 3"
                Probe-->>Hook: "{ isConnected: false, disabled: true }"
            end
        end
    end
```
Sources: [src/hooks/query/use-backends-health.ts:91-120](), [src/api/agent-server-compatibility.ts:1-40](), [src/api/backend-registry/health-store.ts:1-25]()

## UI Components

### BackendStatusDot
The `BackendStatusDot` is a lightweight visual indicator displayed in the sidebar and backend management lists to reflect backend connectivity status.

| `isConnected` | Dot State | Description |
| :--- | :--- | :--- |
| `true` | Connected | Green: Backend is reachable, authorized, and compatible. |
| `false` | Disconnected | Amber: Reachable, but encountering an authentication or configuration error. |
| `unavailable` | Unavailable | Red: Network unreachable or request timed out. |
| `null` | Loading | Gray: Initial health probe currently in flight. |

Sources: [src/components/features/backends/backend-status-dot.tsx:1-45](), [src/components/features/backends/backend-status-label.ts:1-40]()

### Backend Selector Integration
Management modals and environment switchers consume health store data to annotate backend options. Cloud environments aggregate health verdicts per host and cascade the status across linked organization metadata [src/components/features/backends/manage-backends-modal.tsx:55-70](). 

Switching active backends triggers router cleanup helpers to ensure session state and query caches re-evaluate correctly [src/components/features/backends/manage-backends-modal.tsx:119-131]().

Sources: [src/components/features/backends/manage-backends-modal.tsx:55-146](), [src/hooks/query/use-backends-health.ts:175-210]()

## Data Flow: Code Entity Space

The following diagram maps high-level health monitoring concepts to their underlying code components and functions:

```mermaid
graph TD
    Poll[""30s Polling Loop""] --> UBH[""useBackendsHealth""]
    Retry[""Quick Retry Logic""] --> PBQR[""probeBackendWithQuickRetry""]
    Circuit[""Circuit Breaking""] --> HS[""health-store.ts""]
    Status[""Health Status State""] --> BSD[""BackendStatusDot""]
    UBH --> PBQR
    PBQR --> ASC[""validateLocalBackend""]
    ASC --> API[""ServerClient.getServerInfo""]
    ASC --> SETTINGS[""SettingsClient.getSettings""]
```
Sources: [src/hooks/query/use-backends-health.ts:1-180](), [src/api/backend-registry/health-store.ts:1-25](), [src/api/agent-server-compatibility.ts:1-40]()

## Error Handling and Recovery

### Recovery Mode
When the active backend drops offline, the root component (`root.tsx`) intercepts transport failures and renders the `MissingAgentServerScreen` [src/root.tsx:138-164](). This forces the `ManageBackendsModal` into `recoveryMode`, requiring the user to resolve connectivity issues or switch backends.

- **Manual Probing**: Selecting a backend within recovery triggers `clearCachedAgentServerInfo()` and invalidates the `WEB_CLIENT_CONFIG` query cache to force an immediate re-probe [src/root.tsx:145-152]().
- **Version Compatibility Floors**: If a connected backend reports a version lower than `MINIMUM_COMPATIBLE_AGENT_SERVER_VERSION`, a warning banner directs the user to upgrade [src/api/agent-server-compatibility.ts:20-25](), [__tests__/hooks/query/use-backends-health.test.tsx:102-120]().

Sources: [src/root.tsx:138-164](), [src/api/agent-server-compatibility.ts:20-105](), [src/components/features/backends/manage-backends-modal.tsx:30-40]()

---

# Page: Backend UI: Selector, Forms, and Auth

# Backend UI: Selector, Forms, and Auth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/backends/add-backend-modal.test.tsx](__tests__/components/backends/add-backend-modal.test.tsx)
- [__tests__/components/backends/backend-form-modal.test.tsx](__tests__/components/backends/backend-form-modal.test.tsx)
- [__tests__/components/backends/backend-selector.test.tsx](__tests__/components/backends/backend-selector.test.tsx)
- [__tests__/components/backends/device-flow-login.test.tsx](__tests__/components/backends/device-flow-login.test.tsx)
- [__tests__/components/ui/dropdown.test.tsx](__tests__/components/ui/dropdown.test.tsx)
- [src/components/features/backends/backend-form-modal.tsx](src/components/features/backends/backend-form-modal.tsx)
- [src/components/features/backends/backend-selector.tsx](src/components/features/backends/backend-selector.tsx)
- [src/components/features/backends/device-flow-auth.tsx](src/components/features/backends/device-flow-auth.tsx)
- [src/components/features/backends/managed-agents/digitalocean-connect-panel.tsx](src/components/features/backends/managed-agents/digitalocean-connect-panel.tsx)
- [src/components/features/backends/managed-agents/managed-agents-session-row.tsx](src/components/features/backends/managed-agents/managed-agents-session-row.tsx)
- [src/components/features/sidebar/sidebar-rail-body.tsx](src/components/features/sidebar/sidebar-rail-body.tsx)
- [src/ui/dropdown/dropdown-menu.tsx](src/ui/dropdown/dropdown-menu.tsx)
- [src/ui/dropdown/dropdown.tsx](src/ui/dropdown/dropdown.tsx)
- [src/ui/dropdown/types.ts](src/ui/dropdown/types.ts)

</details>



## Purpose and Scope

This document details the user interface components, validation logic, and state orchestration responsible for managing connections to OpenHands backend instances (`agent-server`). It covers the `BackendSelector` component and environment switch lifecycle [src/components/features/backends/backend-selector.tsx:150-161](), the `BackendFormModal` connection testing and URL normalization engine [src/components/features/backends/backend-form-modal.tsx](), the `ManageBackendsModal` registry CRUD operations [src/components/features/backends/manage-backends-modal.tsx](), OAuth 2.0 Device Flow authentication (`DeviceFlowAuth`) [src/components/features/backends/device-flow-auth.tsx:53-60](), and the `CloudOrganizationBoundary` scoping layer.

---

## 1. BackendSelector and Environment Switching

The `BackendSelector` [src/components/features/backends/backend-selector.tsx:150-161]() serves as the primary navigation dropdown for switching between registered backend instances and organization workspaces. It is embedded within the sidebar component [src/components/features/sidebar/sidebar-rail-body.tsx:27]() and supports both expanded and collapsed rail viewports.

### Dropdown Construction and Organization Scoping

The component aggregates local backends and cloud backends using `useActiveBackendContext()` [src/components/features/backends/backend-selector.tsx:161]() and `useAllCloudOrganizations()` [src/components/features/backends/backend-selector.tsx:162](). For cloud backends, it generates distinct entries per organization workspace, designating personal workspaces via `useCloudCurrentUserId()` [src/components/features/backends/backend-selector.tsx:11-11]().

- **Option Value Serialization**: Options encode both backend IDs and organization scopes using a delimiter (`::`) [src/components/features/backends/backend-selector.tsx:40-52]().
- **Health Indicators**: Each row is prefixed with a `BackendStatusDot` reflecting live health telemetry [src/components/features/backends/backend-selector.tsx:54-60]().

### Environment Switch Lifecycle

When a user selects an alternate backend or workspace, the system executes an asynchronous transition guard to prevent race conditions and layout jitter:

1. **Trigger**: Selecting an option invokes `triggerEnvironmentSwitch()` from the environment switch store [src/components/features/backends/backend-selector.tsx:24-25]().
2. **Overlay Activation**: This sets an attribute on `document.body`, mounting a full-screen transition overlay (`EnvironmentSwitchOverlay`).
3. **Delay and Mutation**: After a short delay, `setActive(backendId, orgId)` updates the active state in `ActiveBackendContext` [src/components/features/backends/backend-selector.tsx:161]().
4. **Navigation Reset**: The application navigates to the base route (`/`) or preserves context according to policy, re-running health probes and bootstrap data queries.

**Diagram: Backend Selection to Code Entities**
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        UI["Backend Dropdown Selector"]
        Store["Environment Switch Trigger"]
        Context["Active Backend Provider"]
    end

    subgraph CodeSpace["Code Entity Space"]
        BS["BackendSelector<br/>(backend-selector.tsx)"]
        ETS["triggerEnvironmentSwitch<br/>(environment-switch-store.ts)"]
        ABC["useActiveBackendContext<br/>(active-backend-context.tsx)"]
        EOS["EnvironmentSwitchOverlay<br/>(environment-switch-overlay.tsx)"]
    end

    UI --> BS
    BS -- "onSelectOption" --> ETS
    ETS -- "activates overlay" --> EOS
    ETS -- "after delay" --> ABC
```
Sources: [src/components/features/backends/backend-selector.tsx:1-161](), [src/components/features/backends/environment-switch-store.ts]()

---

## 2. BackendFormModal: URL Normalization and Validation

The `BackendFormModal` [src/components/features/backends/backend-form-modal.tsx]() provides the interface for adding new agent-server connections or editing existing parameters.

### URL Normalization and Validation

User-supplied host entries are validated and sanitized before saving to the backend registry, ensuring valid `http://` or `https://` schemes without malicious script injections or trailing slash formatting errors.

### Connection Probing and Version Compatibility

Upon submission, the form tests connectivity by instantiating `ServerClient` and querying `getServerInfo()` [__tests__/components/backends/backend-form-modal.tsx:30-34](). It validates compatibility against minimum required agent-server version floors, throwing errors if the remote agent-server lags behind frontend build constraints.

Sources: [src/components/features/backends/backend-form-modal.tsx](), [__tests__/components/backends/backend-form-modal.tsx:1-52]()

---

## 3. ManageBackendsModal and CRUD Management

The `ManageBackendsModal` acts as the central hub for registry management, allowing users to inspect, edit, test, or remove registered backends.

### Component Architecture and State

- **Backend List**: Renders registered entries, displaying their respective health statuses via `useBackendsHealth()`.
- **Recovery Mode**: When activated during missing or unreachable backend states during application bootstrap, close buttons and backdrop dismissals are disabled to mandate recovery.

**Diagram: Backend Management Data Flow**
```mermaid
graph LR
    subgraph UI["UI Components"]
        MBM["ManageBackendsModal<br/>(manage-backends-modal.tsx)"]
        BFM["BackendFormModal<br/>(backend-form-modal.tsx)"]
    end

    subgraph StateAndHooks["Hooks & Context"]
        ABC["useActiveBackendContext<br/>(active-backend-context.tsx)"]
        UBH["useBackendsHealth<br/>(use-backends-health.ts)"]
    end

    MBM -- "opens" --> BFM
    MBM -- "queries health" --> UBH
    MBM -- "mutates registry" --> ABC
```
Sources: [src/components/features/backends/manage-backends-modal.tsx](), [src/hooks/query/use-backends-health.ts]()

---

## 4. DeviceFlowAuth and Cloud Authentication

For Cloud backends, OpenHands utilizes the OAuth 2.0 Device Authorization Grant workflow (`DeviceFlowAuth`) [src/components/features/backends/device-flow-auth.tsx:53-60](), enabling secure authentication without handling raw user passwords in the browser client.

### Authentication Lifecycle

1. **Initialization**: The component invokes `deviceFlow.start(fullHost, analyticsSource)` to request a verification URI and user code [src/components/features/backends/device-flow-auth.tsx:193]().
2. **User Authorization**: Renders an authentication popup or manual link using validated verification URLs (`isValidVerificationUrl`) [src/components/features/backends/device-flow-auth.tsx:64-71]().
3. **Completion**: Upon receiving an access token (`deviceFlow.apiKey`), `onSuccess` is called and the authentication flow resets [src/components/features/backends/device-flow-auth.tsx:151-161]().

Sources: [src/components/features/backends/device-flow-auth.tsx:1-200](), [__tests__/components/backends/device-flow-login.test.tsx:1-112]()

---

## 5. Cloud Organization Boundary and Root Layout Integration

Cloud deployments rely on organization scoping boundaries (`CloudOrganizationBoundary`) mounted at the root router level to ensure that API requests carry proper tenant headers (`X-Org-Id`) and organization membership stores are synchronized before rendering application subroutes.

Sources: [src/components/features/backends/cloud-organization-boundary.tsx]()

---

# Page: Settings System

# Settings System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/manifest/manifest-setup-dialog.test.tsx](__tests__/components/manifest/manifest-setup-dialog.test.tsx)
- [__tests__/manifests/manifest-validation.test.ts](__tests__/manifests/manifest-validation.test.ts)
- [__tests__/utils/automation-catalog.test.ts](__tests__/utils/automation-catalog.test.ts)
- [__tests__/utils/recommended-automation-rail.test.ts](__tests__/utils/recommended-automation-rail.test.ts)
- [src/api/cloud/settings-service.api.ts](src/api/cloud/settings-service.api.ts)
- [src/components/features/automations/recommended-automations-launcher.tsx](src/components/features/automations/recommended-automations-launcher.tsx)
- [src/components/features/automations/recommended-automations-rail.tsx](src/components/features/automations/recommended-automations-rail.tsx)
- [src/components/features/automations/unlikely-integration-notice-modal.tsx](src/components/features/automations/unlikely-integration-notice-modal.tsx)
- [src/hooks/query/use-native-git-integrations.ts](src/hooks/query/use-native-git-integrations.ts)

</details>



The Settings System manages the configuration of the OpenHands environment, ranging from user-facing application preferences and LLM profiles to technical agent-server parameters and Model Context Protocol (MCP) servers. It provides a unified interface for both local and cloud backends, ensuring that sensitive credentials (secrets) are handled securely through encryption and redaction.

For details, see the child pages linked below.

---

## 6.1 Settings Architecture

The system is centered around the `SettingsService`, which orchestrates data retrieval and persistence [src/api/settings-service/settings-service.api.ts:4-16](). It handles the complexity of merging incremental updates (PATCH) and manages caching mechanisms to distinguish between UI-safe (redacted) data and conversation-ready (encrypted) data [src/api/settings-service/settings-service.api.ts:187-203]().

*   **Normalization:** The frontend treats settings as a flat structure, while the backend may store them in nested blocks like `agent_settings`, `conversation_settings`, and `misc_settings` [src/api/settings-service/settings-service.api.ts:66-76]().
*   **App Preferences:** A subset of settings designated as app preferences (e.g., `language`, `git_user_name`, `disabled_skills`) are routed specifically into configuration containers [src/api/settings-service/settings-service.api.ts:33-49]().

**Entity Mapping: Settings Data Flow**

```mermaid
graph LR
    subgraph "Frontend UI Space"
        UI["SettingsLayout src/routes/settings.tsx"]
        Hook["useSettings src/hooks/query/use-settings.ts"]
    end

    subgraph "Code Entity Space"
        SS["SettingsService src/api/settings-service/settings-service.api.ts"]
        Patch["SettingsUpdateRequest"]
    end

    subgraph "Backend Space"
        AS["Agent Server /api/settings"]
    end

    UI --> Hook
    Hook --> SS
    SS -- "PATCH" --> Patch
    Patch --> AS
```
Sources: [src/api/settings-service/settings-service.api.ts:33-97](), [src/routes/settings.tsx:33-53]()

For details, see [Settings Architecture](#6.1).

---

## 6.2 LLM Profiles and Model Management

LLM Profiles are named configurations that bundle a specific model, API key, and base URL. This allows users to quickly switch between different model providers or configurations without re-entering credentials.

*   **Profiles Service:** Manages CRUD operations for profiles, saving configurations, and handling profile switching [src/api/settings-service/settings-service.api.ts:3-16]().
*   **Onboarding Defaults:** The system enforces default model selections during initial setup to ensure a functional baseline [src/services/settings.ts:6-6]().

Sources: [src/api/settings-service/settings-service.api.ts:3-16](), [src/services/settings.ts:6-57]()

For details, see [LLM Profiles and Model Management](#6.2).

---

## 6.3 Agent Profiles and Settings

Agent Profiles define the personality and capability set of the AI, including the `agent_kind` (OpenHands vs. ACP), tool configurations, and sub-agent delegation.

*   **Agent Server Schema:** The UI for agent settings is driven by a schema returned by the server (`agent_settings_schema`), allowing for dynamic form generation for configuration options [src/mocks/settings-handlers.ts:67-92]().
*   **Agent Kind:** Supports both `openhands` (default) and `acp` (external protocol) agent types, determining which configuration blocks are active [src/types/settings.ts:113]().

Sources: [src/services/settings.ts:35-52](), [src/types/settings.ts:111-112](), [src/mocks/settings-handlers.ts:67-92]()

For details, see [Agent Profiles and Settings](#6.3).

---

## 6.4 MCP Server Management

The Model Context Protocol (MCP) allows OpenHands to connect to external tools and data sources. The settings system manages the installation and configuration of these servers through a dedicated management interface and API.

*   **Configuration:** MCP settings are stored within configuration blocks under `mcp_config` and managed via dedicated routes [src/routes/mcp.tsx:42-58]().
*   **Normalization:** The system uses utilities to parse and flatten MCP configurations, ensuring stable identities for servers across transport types [src/routes/mcp.tsx:55-58]().

Sources: [src/routes/mcp.tsx:42-95](), [src/api/settings-service/settings-service.api.ts:1-13]()

For details, see [MCP Server Management](#6.4).

---

## 6.5 Secrets Management

Secrets are sensitive strings (API keys, tokens) that require special handling. The system uses a dedicated service to ensure these values are encrypted when sent to the backend and never displayed in plaintext in the UI.

*   **Expose Secrets Mode:** Controls whether the backend returns redacted placeholders, cipher-encrypted values for round-tripping, or plaintext [src/api/settings-service/settings-service.api.ts:131-135]().
*   **Encrypted Payloads:** When starting a conversation, the system retrieves settings with encrypted secrets, allowing the frontend to securely pass credentials to the agent-server [src/api/settings-service/settings-service.api.ts:140-148]().

**Entity Mapping: Secret Resolution Lifecycle**

```mermaid
sequenceDiagram
    participant UI as SecretForm UI
    participant SS as SettingsService src/api/settings-service/settings-service.api.ts
    participant AS as Agent Server /api/settings
    participant Enc as Encryption Layer

    UI->>SS: saveSettings
    SS->>AS: PATCH /api/settings (Plaintext)
    Note over AS: Backend encrypts & stores
    
    SS->>AS: GET /api/settings
    AS->>Enc: Fetch Ciphertext
    Enc-->>SS: "Encrypted Token"
    SS->>UI: Provide Redacted Display Value
```
Sources: [src/api/settings-service/settings-service.api.ts:131-148](), [src/api/settings-service/settings-service.api.ts:100-117]()

For details, see [Secrets Management](#6.5).

---

## 6.6 Meta LLM Profiles and Routing

The Meta LLM Profile system enables advanced model routing and management per task, allowing users to configure multi-model setups where different tasks leverage distinct specialized profiles.

*   **Configuration:** Relies on profile editors and views (`title_llm_profile`) to assign fallback or task-specific models [src/services/settings.ts:34-34]().
*   **Router Execution:** Controls router execution behaviors via flags like `run_router_at_conversation_start`, determining whether incoming prompts pass through the model router before execution [src/services/settings.ts:24-24]().

Sources: [src/services/settings.ts:24-34](), [src/types/settings.ts:146-146]()

For details, see [Meta LLM Profiles and Routing](#6.6).

---

# Page: Settings Architecture

# Settings Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pr-assets/acp-enabled-skills-01-before.png](.github/pr-assets/acp-enabled-skills-01-before.png)
- [.github/pr-assets/acp-enabled-skills-02-after.png](.github/pr-assets/acp-enabled-skills-02-after.png)
- [__tests__/api/mock-settings-catalog.test.ts](__tests__/api/mock-settings-catalog.test.ts)
- [__tests__/components/manifest/manifest-setup-dialog.test.tsx](__tests__/components/manifest/manifest-setup-dialog.test.tsx)
- [__tests__/manifests/manifest-validation.test.ts](__tests__/manifests/manifest-validation.test.ts)
- [__tests__/utils/automation-catalog.test.ts](__tests__/utils/automation-catalog.test.ts)
- [__tests__/utils/recommended-automation-rail.test.ts](__tests__/utils/recommended-automation-rail.test.ts)
- [src/api/cloud/settings-service.api.ts](src/api/cloud/settings-service.api.ts)
- [src/components/features/automations/recommended-automations-launcher.tsx](src/components/features/automations/recommended-automations-launcher.tsx)
- [src/components/features/automations/recommended-automations-rail.tsx](src/components/features/automations/recommended-automations-rail.tsx)
- [src/components/features/automations/unlikely-integration-notice-modal.tsx](src/components/features/automations/unlikely-integration-notice-modal.tsx)
- [src/hooks/query/use-native-git-integrations.ts](src/hooks/query/use-native-git-integrations.ts)

</details>



## Purpose and Scope

The Settings Architecture provides a unified system for managing user preferences, LLM configurations, agent selection, integration tokens, and security settings across OpenHands. It abstracts the differences between local agent-server instances (using a nested structure with `misc_settings.app_preferences`) and cloud backends (using flat top-level keys). The architecture leverages `SettingsService` for incremental `PATCH` updates, a two-tier cache scoped by backend connection revisions and exposure modes, and robust route layouts.

**Sources:**
*   [src/api/cloud/settings-service.api.ts:1-177]()

---

## SettingsService API and Data Flow

The `SettingsService` static class acts as the primary interface for fetching, caching, and updating user and system settings.

### Key Functions

*   **`getSettings()`**: Fetches user settings for UI display. By default, it requests redacted secrets via the `X-Expose-Secrets` header being omitted (`undefined`), returning masked values such as `"**********"` for sensitive fields.
*   **`getSettingsForConversation()`**: Fetches settings specifically for starting a conversation session. It specifies `ExposeSecretsMode = "encrypted"`, instructing the backend to return cipher-encrypted secrets that the frontend can safely forward without exposing them in plaintext.
*   **`saveSettings(diff)`**: Performs incremental updates by splitting incoming keys via `extractAppPreferences` and sending structured diffs (`agent_settings_diff`, `conversation_settings_diff`, and `misc_settings_diff`) to the backend via `PATCH /api/settings`.

```mermaid
graph TD
    subgraph "Natural Language Space"
    UI["UIComponentsAndOnboarding"]
    end

    subgraph "Code Entity Space"
    SS["SettingsService"]
    GetSet["SettingsService.getSettings"]
    GetConv["SettingsService.getSettingsForConversation"]
    SaveSet["SettingsService.saveSettings"]
    Cache["settingsCacheMap"]
    Extract["extractAppPreferences"]
    end

    subgraph "Backend Communication Space"
    LocalAPI["LocalAgentServerEndpoint"]
    CloudAPI["CloudApiProxyEndpoint"]
    end

    UI -->|"DisplayRequest"| GetSet
    UI -->|"ConversationLaunch"| GetConv
    UI -->|"SettingsMutation"| SaveSet

    GetSet -->|"CheckCache"| Cache
    GetConv -->|"CheckCacheEncrypted"| Cache
    SaveSet -->|"SplitPayload"| Extract

    Extract -->|"PATCH agent_settings_diff"| LocalAPI
    Extract -->|"PATCH flat keys"| CloudAPI
```

**Sources:**
*   [src/api/cloud/settings-service.api.ts:135-168]()

---

## Two-Tier Cache and ExposeSecretsMode

To eliminate redundant HTTP roundtrips, `SettingsService` maintains an in-memory cache (`settingsCache`) with a 5-minute TTL.

### Cache Scoping and Security Modes

Cache keys are constructed via backend ID, connection revision, and exposure mode, ensuring that:
1.  **Backend Isolation**: Switching between local and cloud backends never cross-contaminates cached settings.
2.  **Exposure Mode Separation**: Redacted UI settings are never conflated with encrypted conversation settings.

| Exposure Mode (`ExposeSecretsMode`) | Value Behavior | Primary Use Case |
| :--- | :--- | :--- |
| `undefined` | Returns masked secrets (`"**********"`) | General UI rendering, settings screens |
| `"encrypted"` | Returns cipher-encrypted credentials | Starting conversations (`getSettingsForConversation`) |
| `"plaintext"` | Returns raw secret values | Internal backend routines only |

**Sources:**
*   [src/api/cloud/settings-service.api.ts:135-151]()

---

## Local vs. Cloud Normalization and AppPreferences

The frontend standardizes configuration around a flat `Settings` interface, while underlying backends differ in structure.

### AppPreferences

Frontend-owned properties that the agent kernel does not interpret are grouped under `AppPreferences` [src/api/cloud/settings-service.api.ts:7-7](). These include:
*   `language` [src/api/cloud/settings-service.api.ts:39]()
*   `user_consents_to_analytics` [src/api/cloud/settings-service.api.ts:45]()
*   `enable_sound_notifications` [src/api/cloud/settings-service.api.ts:38]()
*   `git_user_name` and `git_user_email` [src/api/cloud/settings-service.api.ts:42-43]()
*   `disabled_skills` [src/api/cloud/settings-service.api.ts:51]()

On local backends, these fields reside inside `misc_settings.app_preferences`. Cloud backends accept them as top-level keys, with `fetchCloudSettings` and `saveCloudSettings` automatically mapping shapes during fetch and save operations [src/api/cloud/settings-service.api.ts:135-168](). `deriveAgentSettings` and `deriveConversationSettings` handle mapping flat cloud keys back into the nested shapes expected by local-mode UI components [src/api/cloud/settings-service.api.ts:72-124]().

**Sources:**
*   [src/api/cloud/settings-service.api.ts:24-124]()
*   [src/api/cloud/settings-service.api.ts:135-168]()

---

## Settings Routes and Layouts

Settings screens are orchestrated by React Router under the `/settings` path hierarchy.

### Route Loader and Feature Flag Guard

Before rendering, route loaders query the client configuration to validate feature flags. If a user attempts to access a restricted or hidden settings sub-route, the loader redirects them to the first available permitted path.

```mermaid
graph TD
    subgraph "Natural Language Space"
    UserReq["UserNavigatestoSettings"]
    end

    subgraph "Code Entity Space"
    Loader["clientLoaderFunction"]
    OptService["OptionServiceGetConfig"]
    CheckHidden["isSettingsPageHiddenCheck"]
    Redirect["redirectFallbackPath"]
    Layout["SettingsScreenComponent"]
    end

    UserReq --> Loader
    Loader --> OptService
    OptService --> CheckHidden
    CheckHidden -->|"Hidden"| Redirect
    CheckHidden -->|"Permitted"| Layout
```

### Settings Screen Layout

`SettingsScreen` wraps child pages inside a settings layout, supplying a centralized header provider and handling responsive mobile drawer versus desktop sidebar navigation.

**Sources:**
*   [src/api/cloud/settings-service.api.ts:135-168]()

---

# Page: LLM Profiles and Model Management

# LLM Profiles and Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/settings/llm-profiles/delete-profile-modal.test.tsx](__tests__/components/settings/llm-profiles/delete-profile-modal.test.tsx)
- [__tests__/hooks/use-user-providers.test.tsx](__tests__/hooks/use-user-providers.test.tsx)
- [__tests__/utils/convert-raw-providers-to-list.test.ts](__tests__/utils/convert-raw-providers-to-list.test.ts)
- [src/components/features/settings/llm-profiles/delete-profile-modal.tsx](src/components/features/settings/llm-profiles/delete-profile-modal.tsx)
- [src/stores/model-store.ts](src/stores/model-store.ts)
- [src/utils/convert-raw-providers-to-list.ts](src/utils/convert-raw-providers-to-list.ts)

</details>



This page documents the configuration system for Large Language Models (LLMs) in OpenHands. It covers LLM profiles, the `ProfilesService` API, frontend management components (`LlmProfilesManager`, `DeleteProfileModal`), model selection and discovery (`ModelSelector`), provider connections, free models, and the in-conversation model switching mechanism powered by `useModelStore` and the model interceptor.

Sources: [src/stores/model-store.ts:1-35](), [src/components/features/settings/llm-profiles/delete-profile-modal.tsx:1-25]()

---

## Overview

OpenHands uses a multi-layered configuration system to manage LLM interactions. While the backend defines technical parameters, the frontend provides a robust management layer for **LLM Profiles**—named configurations encompassing model selections, API keys, base URLs, and provider connections that users can save, duplicate, rename, delete, and switch between dynamically.

The system supports standard providers via LiteLLM proxies as well as DB-driven free models routed through the OpenHands proxy. These configurations are coordinated via `ProfilesService` and tracked in real-time during conversations using `useModelStore`.

Sources: [src/stores/model-store.ts:35-94](), [src/components/features/settings/llm-profiles/delete-profile-modal.tsx:20-47]()

---

## LLM Profiles Architecture and ProfilesService

LLM profiles are managed through API services and state management hooks. The `ProfilesService` acts as the primary API client interfacing with agent-server endpoints (`/api/v1/profiles`). Frontend views such as `DeleteProfileModal` rely on mutation hooks like `useDeleteLlmProfile` to perform profile deletions, handling conflict states (such as when a profile is still referenced by an agent profile) gracefully by exposing detailed server error messages.

```mermaid
graph TD
    subgraph "Code Entity Space: UI Components"
        Manager["LlmProfilesManager"]
        DeleteModal["DeleteProfileModal"]
    end
    
    subgraph "Code Entity Space: Hooks & Mutations"
        UseDelete["useDeleteLlmProfile"]
        UseSave["useSaveLlmProfile"]
    end
    
    subgraph "Code Entity Space: Services & API"
        PS["ProfilesService"]
        Backend["Agent Server (/api/v1/profiles)"]
    end

    Manager --> UseSave
    DeleteModal --> UseDelete
    UseDelete --> PS
    UseSave --> PS
    PS --> Backend
```
Sources: [src/components/features/settings/llm-profiles/delete-profile-modal.tsx:20-47](), [__tests__/components/settings/llm-profiles/delete-profile-modal.test.tsx:116-186]()

---

## Model Selection, Discovery, and Free Models

The `ModelSelector` component provides a unified autocomplete interface for selecting LLM providers and models across settings and configuration dialogs. 

### Verified vs. Unverified Models
The system categorizes providers and models into verified and unverified pools. Utility helpers and discovery hooks group these items into selectable autocomplete sections.

### DB-Driven Free Models
Free models are determined dynamically via the backend model list carrying a `free` flag per item, rather than hardcoded client-side logic. Qualifying models trigger specialized free model badges and informational notices within the UI.

Sources: [src/utils/convert-raw-providers-to-list.ts:1-19](), [__tests__/utils/convert-raw-providers-to-list.test.ts:32-44]()

---

## Provider Connections and Raw Provider Parsing

Provider tokens and authentication settings are managed via provider connection services. The utility function `convertRawProvidersToList` ensures that raw provider token dictionaries (which may include login-only entries such as `enterprise_sso` alongside git providers) are filtered correctly into valid provider arrays for UI rendering and connection management.

Sources: [src/utils/convert-raw-providers-to-list.ts:1-19](), [__tests__/utils/convert-raw-providers-to-list.test.ts:1-44]()

---

## In-Conversation Model Switching and Model Interceptor (`useModelStore`)

OpenHands supports switching LLM profiles mid-conversation without altering global personal settings. The `useModelStore` Zustand store manages conversation-specific model entries (`ModelListEntry`) and active profile mappings (`activeProfileByConversation`), recording switches initiated by users, agents, or routers.

```mermaid
graph LR
    subgraph "Code Entity Space: State Store"
        Store["useModelStore"]
        State["ModelState: entriesByConversation, activeProfileByConversation"]
    end
    
    subgraph "Code Entity Space: Store Actions"
        Record["recordSwitch(conversationId, anchorEventId, profileName, details)"]
        Seed["seedSwitches(conversationId, switches)"]
        Show["show(conversationId, anchorEventId, profiles)"]
    end
    
    subgraph "Code Entity Space: Consumers"
        Chat["ChatInterface / Slash Commands"]
        Mut["useSwitchLlmProfile"]
    end

    Chat --> Mut
    Mut --> Record
    Store --> State
    Record --> State
    Seed --> State
    Show --> State
```
Sources: [src/stores/model-store.ts:1-108]()

---

# Page: Agent Profiles and Settings

# Agent Profiles and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/verify-openhands/SKILL.md](.agents/skills/verify-openhands/SKILL.md)
- [.agents/skills/verify-openhands/references/feature-map/F11-provider-connections.md](.agents/skills/verify-openhands/references/feature-map/F11-provider-connections.md)
- [.agents/skills/verify-openhands/references/feature-map/F15-agent-behavior-settings.md](.agents/skills/verify-openhands/references/feature-map/F15-agent-behavior-settings.md)
- [__tests__/api/agent-server-adapter.test.ts](__tests__/api/agent-server-adapter.test.ts)
- [__tests__/api/agent-server-conversation-service.test.ts](__tests__/api/agent-server-conversation-service.test.ts)
- [__tests__/hooks/mutation/use-create-conversation.test.tsx](__tests__/hooks/mutation/use-create-conversation.test.tsx)
- [__tests__/hooks/mutation/use-switch-acp-model.test.tsx](__tests__/hooks/mutation/use-switch-acp-model.test.tsx)
- [__tests__/hooks/mutation/use-switch-llm-profile.test.tsx](__tests__/hooks/mutation/use-switch-llm-profile.test.tsx)
- [__tests__/hooks/use-chat-input-llm-profile-state.test.tsx](__tests__/hooks/use-chat-input-llm-profile-state.test.tsx)
- [src/api/agent-server-adapter.ts](src/api/agent-server-adapter.ts)
- [src/api/conversation-service/agent-server-conversation-service.api.ts](src/api/conversation-service/agent-server-conversation-service.api.ts)
- [src/components/features/chat/components/chat-input-model.tsx](src/components/features/chat/components/chat-input-model.tsx)
- [src/hooks/mutation/use-create-conversation.ts](src/hooks/mutation/use-create-conversation.ts)
- [src/types/settings.ts](src/types/settings.ts)

</details>



This page documents the agent configuration system in OpenHands, covering Agent Profiles, the Agent Client Protocol (ACP), credential forms, and the SDK-driven settings architecture implemented across `src/routes/agent-settings.tsx` and `src/components/features/settings/sdk-settings/sdk-section-page.tsx`.

---

## Agent Profiles and Kinds

OpenHands supports two primary agent architectures governed by the `agent_kind` setting: **OpenHands Native** (e.g., `CodeActAgent`) and **ACP Agents** (Agent Client Protocol). The configuration is managed via `AgentSettingsScreen`.

### OpenHands Native
Native agents run within the OpenHands runtime infrastructure and support fine-grained execution options:
- `tool_concurrency_limit`: Integer defining the maximum parallel tool execution count.
- `mcp_server_refs`: List of Model Context Protocol server references.
- `secret_refs`: Associated global secrets for execution.
- `tools`: Specialized profile tool specifications.
- `persona` / `system_message_suffix`: Custom prompt overrides.

### ACP Agents (Agent Client Protocol)
ACP allows OpenHands to host external agent CLIs (such as Claude Code, Codex, or Gemini CLI) [src/types/settings.ts:102-114]().
- **Presets & Commands**: Preset detection is handled by comparing command line tokens against registered providers.
- **Payload Generation**: Pure functions convert UI form state into variant-specific `AgentProfileFieldsDraft` payloads.

**Diagram: Agent Kind Resolution and UI Branching**

```mermaid
graph TD
    "AgentSettingsScreen"["AgentSettingsScreen"] --> "useAgentSettingsSchema"["useAgentSettingsSchema"]
    "AgentSettingsScreen" --> "AgentTypeSelector"["Agent Type Selector"]
    "AgentTypeSelector" -- "openhands" --> "OHBranch"["OpenHands UI Branch"]
    "AgentTypeSelector" -- "acp" --> "ACPBranch"["ACP UI Branch"]
    
    subgraph "OHBranch"
        "Concurrency"["SchemaField: tool_concurrency_limit"]
        "Tools"["ProfileScopeList: mcp_server_refs"]
        "Persona"["SettingsInput: persona"]
    end
    
    subgraph "ACPBranch"
        "PresetSelect"["SettingsDropdownInput: ACP Presets"]
        "CommandInput"["SettingsInput: acp_command"]
        "Credentials"["AcpCredentialsSection: Secrets"]
    end
```

Sources: [src/types/settings.ts:102-114](), [src/api/agent-server-adapter.ts:19-23]()

---

## SDK-Driven Settings Architecture

Dynamic settings pages are powered by `SdkSectionPage`, which renders fields from backend schemas with automatic type coercion and validation [src/types/settings.ts:46-70]().

### Schema Field Rendering and Prominence Tiers
`SdkSectionPage` fetches metadata using settings hooks and filters fields based on prominence levels (`critical`, `major`, `minor`) [src/types/settings.ts:44-59]().
- **Coercion**: Normalization helpers ensure values match their declared schema types (`string`, `integer`, `boolean`, `array`, `object`) before transmission [src/types/settings.ts:36-42]().
- **Dirty State Tracking**: The component tracks modifications and exposes save control interfaces for parent integration.

**Diagram: SDK Settings Payload Construction and Code Mapping**

```mermaid
graph LR
    "SdkSectionPage"["SdkSectionPage"] --> "buildInitialSettingsFormValues"["buildInitialSettingsFormValues"]
    "SdkSectionPage" --> "coerceFieldValue"["coerceFieldValue"]
    "SdkSectionPage" --> "SdkSectionSaveControl"["SdkSectionSaveControl"]
    "SdkSectionSaveControl" --> "buildSdkSettingsPayload"["buildSdkSettingsPayload"]
    "buildSdkSettingsPayload" --> "SettingsService"["SettingsService.saveSettings"]
```

Sources: [src/types/settings.ts:46-76]()

---

## Agent Profile Management and Actions Menu

Local backends support creating, editing, and deleting named agent profiles via specialized local views (`AgentProfilesLocalView`) and action menus (`AgentProfileActionsMenu`).

### CRUD Operations and Mapping
- **View Modes**: Manages `list`, `create`, and `edit` states dynamically.
- **Override Transformation**: Transforms stored `AgentProfile` records into form-compatible values, parsing shell command strings into token arrays for ACP agents.
- **Profile Persistence**: Saves mutations through dedicated persistence hooks [__tests__/hooks/mutation/use-create-conversation.test.tsx:82-93]().

Sources: [__tests__/hooks/mutation/use-create-conversation.test.tsx:82-93]()

---

## ACP Credentials and Authentication Forms

ACP providers often require secure tokens or configuration files. These are handled via `AcpCredentialsSection` and onboarding credential step components.

### Credential Forms and Secret Persistence
- **Secret Mapping**: Fields map directly to global secrets managed by `SecretsService` (e.g., API keys for provider backends).
- **Authentication Probing**: Subprocess authentication statuses are checked to determine if explicit credentials are required or if host login fallbacks are available.
- **Deduplication**: Existing secrets display masked placeholders and are skipped during saves unless explicitly updated by the user.

Sources: [__tests__/api/agent-server-adapter.test.ts:23-25]()

---

# Page: MCP Server Management

# MCP Server Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



## Purpose and Scope

The MCP (Model Context Protocol) server management system provides a comprehensive interface for discovering, installing, configuring, and monitoring external tools and services. It bridges the gap between the frontend UI, the local `agent-server` runtime, and persistent storage. The system supports three core transport layers: `stdio` (local subprocesses), `sse` (Server-Sent Events), and `shttp` (stateless HTTP).

A key architectural constraint is that MCP connectivity probes are executed by the local `agent-server` rather than directly by the browser. This ensures that environment variables, local paths, and network contexts correctly match the agent's runtime environment. The `agent_settings.mcp_config` configuration object is forwarded to both built-in OpenHands agents and external ACP (Agent Client Protocol) subprocesses.

Sources: [src/components/features/mcp-page/install-server-modal.tsx:159-162](), [src/api/mcp-service/mcp-service.api.ts:198-205](), [src/hooks/mutation/use-add-mcp-server.ts:17-41]()

---

## Data Architecture and Utilities

### Canonical Configuration and Redaction
OpenHands utilizes name-keyed configuration maps (`MCPConfig`) as the stable identity for servers. Frontend utilities normalize diverse backend payloads into this canonical form.

| Code Entity | Role | Source Pointer |
|:---|:---|:---|
| `MCPServerConfig` | Frontend UI-specific representation including a unique `id` for tracking edits. | [src/components/features/mcp-page/install-server-modal.tsx:18-18]() |
| `parseMcpConfig` | Normalizes incoming API payloads into a consistent map of transport-specific definitions. | [src/hooks/mutation/use-add-mcp-server.ts:29-31]() |
| `toCanonicalMcpServer` | Converts a UI `MCPServerConfig` back into the SDK-standard format for backend persistence. | [src/hooks/mutation/use-add-mcp-server.ts:37-40]() |
| `substituteRedactedMcpCredentials` | Merges user input with stored secrets, ensuring `**********` redaction markers are never written back unmodified. | [src/api/mcp-service/mcp-service.api.ts:61-63]() |
| `buildMcpServerPatch` | Generates a sparse diff that omits unchanged redacted fields but correctly clears them if authentication changes. | [src/hooks/mutation/use-update-mcp-server.ts:70-73]() |

Sources: [src/components/features/mcp-page/install-server-modal.tsx:18-18](), [src/hooks/mutation/use-add-mcp-server.ts:29-40](), [src/api/mcp-service/mcp-service.api.ts:61-63](), [src/hooks/mutation/use-update-mcp-server.ts:70-73]()

---

## UI Components: InstallServerModal, CustomServerEditor, and InstalledServerCard

### Marketplace Installation and Custom Editors
The management interface exposes dedicated modal workflows and card elements for adding and modifying servers:

1. **`InstallServerModal`**: Used for marketplace and catalog integrations. It constructs template-specific initial field states via helper functions [src/components/features/mcp-page/install-server-modal.tsx:124-153](), parses markdown documentation within descriptions [src/components/features/mcp-page/install-server-modal.tsx:47-72](), and executes pre-save connection tests before calling `useAddMcpServer` [src/hooks/mutation/use-add-mcp-server.ts:17-54]().
2. **`CustomServerEditor`**: A container wrapping `mcp-server-form` supporting both creation (`server.id === ""`) and editing of arbitrary `stdio`, `sse`, or `shttp` servers [src/components/features/mcp-page/custom-server-editor.tsx:36-45](). It handles OAuth authorization flows via `McpService.authorizeOAuth` and seeds server health status upon successful test verification [src/components/features/mcp-page/custom-server-editor.tsx:106-117]().
3. **`InstalledServerCard`**: Renders the health status indicator, summary metrics, action buttons for manual polling (`testServer`), and triggers for the edit modal or configuration deletion.

Sources: [src/components/features/mcp-page/install-server-modal.tsx:47-153](), [src/components/features/mcp-page/custom-server-editor.tsx:36-117](), [src/hooks/mutation/use-add-mcp-server.ts:17-54]()

---

## Form Validation and Field Management

The configuration forms enforce strict validation rules to prevent runtime agent failures:
- **Server Name Validation**: Server names must be unique within the `mcp_config` map and conform to canonical naming rules via `toMcpServerName` [src/hooks/mutation/use-update-mcp-server.ts:59-67]().
- **Credential Optionality**: `isCredentialOptional` and `optionNeedsCredentialField` inspect transport options to determine if environment variables or API keys are required or optional [src/components/features/mcp-page/install-server-modal.tsx:93-113]().
- **Sparse Mutations**: `useAddMcpServer` and `useUpdateMcpServer` ensure that mutations apply sparse updates (`SettingsService.createMcpServer` and `SettingsService.patchMcpServer`), preserving sibling servers and properly invalidating TanStack Query caches for personal settings [src/hooks/mutation/use-add-mcp-server.ts:42-53](), [src/hooks/mutation/use-update-mcp-server.ts:76-86]().

Sources: [src/components/features/mcp-page/install-server-modal.tsx:93-113](), [src/hooks/mutation/use-add-mcp-server.ts:42-53](), [src/hooks/mutation/use-update-mcp-server.ts:59-86]()

---

## Connectivity Testing, Health Checks, and McpService API

The `McpService` class manages interactions with the agent-server MCP testing and health check routes [src/api/mcp-service/mcp-service.api.ts:198-205]().

### Sequence Diagram: Install and Test Pipeline

```mermaid
sequenceDiagram
    participant UI as "CustomServerEditor"
    participant Svc as "McpService"
    participant AS as "Agent-Server"
    participant Store as "SettingsService"

    UI->>Svc: "testServer(serverConfig)"
    Svc->>Svc: "substituteRedactedMcpCredentials(serverConfig)"
    Svc->>AS: "POST /api/mcp/test"
    AS-->>Svc: "ExtendedMCPTestResponse"
    Svc->>Svc: "finalizeMcpTestResponse()"
    Svc-->>UI: "Test Verdict (ok / tools / error)"
    alt Test Passes
        UI->>Store: "useAddMcpServer() / useUpdateMcpServer()"
        Store-->>UI: "Mutation Success & Health Seeded"
    end
```

Sources: [src/api/mcp-service/mcp-service.api.ts:198-205](), [src/components/features/mcp-page/custom-server-editor.tsx:106-117]()

### Health Monitoring Integration
The health store coordinates status badges (`unchecked`, `checking`, `healthy`, `failed`) across installed server cards:
- `seedMcpServerHealth` injects pre-save test results directly into the health store to prevent redundant network probes right after installation [src/components/features/mcp-page/custom-server-editor.tsx:106-117]().
- `clearMcpServerHealth` invalidates old verdicts whenever a server configuration or identifier is updated [src/hooks/mutation/use-update-mcp-server.ts:77-81]().

Sources: [src/components/features/mcp-page/custom-server-editor.tsx:106-117](), [src/hooks/mutation/use-update-mcp-server.ts:77-81]()

---

## Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        MarketplaceModal["Install Server Modal"]
        CustomEditor["Custom Server Editor"]
        HealthProbe["Server Health Polling"]
        OAuthFlow["OAuth Authorization"]
    end

    subgraph "Code Entity Space"
        MarketplaceModal --> InstallServerModal["InstallServerModal (install-server-modal.tsx)"]
        CustomEditor --> CustomServerEditor["CustomServerEditor (custom-server-editor.tsx)"]
        HealthProbe --> InstalledServerCard["InstalledServerCard (installed-server-card.tsx)"]
        OAuthFlow --> McpServiceAuth["McpService.authorizeOAuth()"]

        InstallServerModal --> AddMutation["useAddMcpServer()"]
        CustomEditor --> UpdateMutation["useUpdateMcpServer()"]
        
        AddMutation --> SettingsSvc["SettingsService (settings-service.api.ts)"]
        UpdateMutation --> PatchMcp["buildMcpServerPatch()"]
        
        CustomEditor --> McpTest["McpService.testServer()"]
        McpTest --> SubsituteCreds["substituteRedactedMcpCredentials()"]
    end
```

Sources: [src/components/features/mcp-page/install-server-modal.tsx:161-167](), [src/components/features/mcp-page/custom-server-editor.tsx:41-45](), [src/hooks/mutation/use-add-mcp-server.ts:17-41](), [src/hooks/mutation/use-update-mcp-server.ts:16-75](), [src/api/mcp-service/mcp-service.api.ts:61-63]()

---

# Page: Secrets Management

# Secrets Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/api/agent-server-adapter.test.ts](__tests__/api/agent-server-adapter.test.ts)
- [__tests__/api/agent-server-conversation-service.test.ts](__tests__/api/agent-server-conversation-service.test.ts)
- [__tests__/components/manifest/manifest-setup-dialog.test.tsx](__tests__/components/manifest/manifest-setup-dialog.test.tsx)
- [__tests__/hooks/mutation/use-create-conversation.test.tsx](__tests__/hooks/mutation/use-create-conversation.test.tsx)
- [__tests__/hooks/mutation/use-switch-acp-model.test.tsx](__tests__/hooks/mutation/use-switch-acp-model.test.tsx)
- [__tests__/hooks/mutation/use-switch-llm-profile.test.tsx](__tests__/hooks/mutation/use-switch-llm-profile.test.tsx)
- [__tests__/hooks/use-chat-input-llm-profile-state.test.tsx](__tests__/hooks/use-chat-input-llm-profile-state.test.tsx)
- [__tests__/manifests/manifest-validation.test.ts](__tests__/manifests/manifest-validation.test.ts)
- [__tests__/utils/automation-catalog.test.ts](__tests__/utils/automation-catalog.test.ts)
- [__tests__/utils/recommended-automation-rail.test.ts](__tests__/utils/recommended-automation-rail.test.ts)
- [src/api/agent-server-adapter.ts](src/api/agent-server-adapter.ts)
- [src/api/cloud/settings-service.api.ts](src/api/cloud/settings-service.api.ts)
- [src/api/conversation-service/agent-server-conversation-service.api.ts](src/api/conversation-service/agent-server-conversation-service.api.ts)
- [src/components/features/automations/recommended-automations-launcher.tsx](src/components/features/automations/recommended-automations-launcher.tsx)
- [src/components/features/automations/recommended-automations-rail.tsx](src/components/features/automations/recommended-automations-rail.tsx)
- [src/components/features/automations/unlikely-integration-notice-modal.tsx](src/components/features/automations/unlikely-integration-notice-modal.tsx)
- [src/components/features/chat/components/chat-input-model.tsx](src/components/features/chat/components/chat-input-model.tsx)
- [src/hooks/mutation/use-create-conversation.ts](src/hooks/mutation/use-create-conversation.ts)
- [src/hooks/query/use-native-git-integrations.ts](src/hooks/query/use-native-git-integrations.ts)
- [src/types/settings.ts](src/types/settings.ts)

</details>



## Purpose and Scope

The secrets management system in OpenHands handles the storage, validation, and retrieval of sensitive credentials, including Git provider tokens, Model Context Protocol (MCP) server environment variables, and custom user-defined secrets (e.g., API keys for external services). The system supports both **Local** (OpenHands Agent Server) and **Cloud** (OpenHands Cloud API) backends, providing a unified interface for the frontend to manage these sensitive values securely.

This document covers the `SecretsService` implementation, the `SecretForm` UI, mutation hooks like `useUpdateSecret`, the `SaveAsSecretToggle` component used during MCP server onboarding, and how secrets are referenced as `LookupSecrets` during conversation initialization.

Sources: [src/api/secrets-service.ts:3-10](), [src/components/features/settings/secrets-settings/secret-form.tsx:5-6](), [src/components/features/mcp-page/save-as-secret-toggle.tsx:13-17]()

## Architecture Overview

The system bridges the React frontend to backend storage through the `SecretsService` class and TanStack Query mutations. It detects the active backend type and routes requests accordingly.

### Secrets System Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UI_FORM["SecretForm"]
        UI_TOGGLE["SaveAsSecretToggle"]
        UI_SCREEN["SecretsSettingsScreen"]
    end

    subgraph "CodeEntitySpace"
        SF["SecretFormComponent"]
        SAST["SaveAsSecretToggleComponent"]
        RSS["SecretsSettingsRoute"]
        
        UUS["useUpdateSecretMutation"]
        UCS["useCreateSecretMutation"]
        
        SS["SecretsServiceClass"]
        SC["SettingsClientSDK"]
        CSA["cloudSecretsServiceApi"]
    end

    UI_FORM --> SF
    UI_TOGGLE --> SAST
    UI_SCREEN --> RSS

    SF --> UUS
    SF --> UCS
    SAST --> UUS
    
    UUS --> SS
    UCS --> SS
    
    SS --> SC
    SS --> CSA
```

Sources: [src/api/secrets-service.ts:3-15](), [src/components/features/settings/secrets-settings/secret-form.tsx:23-34](), [src/components/features/mcp-page/save-as-secret-toggle.tsx:13-17]()

### Secrets Data Flow

```mermaid
sequenceDiagram
    participant UI as "SecretForm"
    participant Hook as "useUpdateSecret"
    participant Svc as "SecretsService"
    participant Local as "AgentServerLocal"
    participant Cloud as "CloudAPI"

    UI->>Hook: "mutate({ secretToEdit, name, value, description })"
    Hook->>Svc: "updateSecret(...)"
    
    alt isLocalBackend
        Svc->>Local: "getSecret(secretToEdit)"
        Local-->>Svc: "existingValue"
        Svc->>Local: "upsertSecret({ name, value: nextValue, description })"
        opt nameChanged
            Svc->>Local: "deleteSecret(oldName)"
        end
    else isCloudBackend
        Svc->>Cloud: "saveCloudSecret({ name, value, description, previousName })"
    end
    
    Svc-->>Hook: "void"
    Hook-->>UI: "onSuccess (InvalidateQueries)"
```

Sources: [src/api/secrets-service.ts:90-121](), [src/components/features/settings/secrets-settings/secret-form.tsx:81-94](), [src/api/cloud/secrets-service.api.ts:88-108]()

## Secrets Service and Mutation Hooks

The `SecretsService` class provides static methods for CRUD operations on secrets, managing the differences between Local and Cloud storage formats.

### Key Functions and Hooks
*   **`getSecrets()`**: Fetches secret metadata (`CustomSecretWithoutValue`) while excluding actual secret values [src/api/secrets-service.ts:20-23]().
*   **`useCreateSecret` & `useUpdateSecret`**: TanStack Query mutation hooks that handle optimistic updates, error states, and cache invalidation for `secrets-search` and `secrets` query keys [__tests__/components/features/settings/secrets-settings/secret-form-behavior.test.tsx:28-34](), [src/components/features/settings/secrets-settings/secret-form.tsx:58-65]().
*   **`updateSecret(secretToEdit, name, description, value)`**: Handles complex updates. If a value is omitted during an edit, it fetches the existing value first to prevent accidental clearing [src/api/secrets-service.ts:107-116]().

Sources: [src/api/secrets-service.ts:26-121](), [src/components/features/settings/secrets-settings/secret-form.tsx:31-34]()

## Secret Form UI and Save-As-Secret Toggle

### Secret Form
The `SecretForm` component manages inputs for adding or editing custom secrets.
*   **Validation**: Enforces strict naming conventions using a regex pattern `^[a-zA-Z][a-zA-Z0-9_]{0,63}$` [src/components/features/settings/secrets-settings/secret-form.tsx:164]().
*   **Edit Mode**: Exposes an optional value field that starts blank; leaving it blank preserves the current secret value [src/components/features/settings/secrets-settings/secret-form.tsx:173]().

### Save-As-Secret Toggle
The `SaveAsSecretToggle` component allows users to instantly store environment variables or credentials specified during MCP server installation into the secure secrets vault [src/components/features/mcp-page/save-as-secret-toggle.tsx:13-71]().
*   **Accessibility**: Implements a visually hidden checkbox (`sr-only`) paired with a custom `ToggleSwitchVisual` track while maintaining keyboard accessibility and isolated help tooltips [__tests__/components/features/mcp-page/save-as-secret-toggle.test.tsx:68-80](), [src/components/features/mcp-page/save-as-secret-toggle.tsx:34-40]().

Sources: [src/components/features/settings/secrets-settings/secret-form.tsx:149-219](), [src/components/features/mcp-page/save-as-secret-toggle.tsx:13-71](), [specs/mcp-secret-selection.md:3-11]()

## Usage in Conversations

When an agent conversation initializes, secrets are referenced via `LookupSecrets` rather than passing raw plain-text values in the payload.

1.  **Reference Mapping**: The frontend identifies which custom secret names are required by the active agent profile or MCP workspace bindings.
2.  **Payload Bundling**: Secret identifiers are bundled into the conversation start request.
3.  **Secure Injection**: The backend runtime retrieves the secret values from the encrypted store and injects them into the agent container environment.

Sources: [src/api/secrets-service.ts:20-23](), [src/components/features/settings/secrets-settings/secret-form.tsx:81-94]()

---

# Page: Meta LLM Profiles and Routing

# Meta LLM Profiles and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/verify-openhands/references/feature-map/F12-model-router.md](.agents/skills/verify-openhands/references/feature-map/F12-model-router.md)

</details>



### Purpose and Scope
This document details the meta LLM profile system in Agent Canvas (`@openhands/agent-canvas`), which enables dynamic, task-based model selection via routers (meta-profiles). It covers the configuration architecture, UI views (`meta-llm-settings-view.tsx`, `meta-profile-editor.tsx`, `meta-profile-row.tsx`), built-in router templates (`default-meta-profile.ts`), and the execution lifecycle where router prompts evaluate tasks to select optimal models per invocation via the `route_task_to_model` tool.

---

### 1. Meta LLM Profiles Architecture and Components
The meta LLM profile subsystem allows users to configure "meta-profiles" — profiles that use a classifier model and a structured prompt template with a model table to dynamically route conversation/task inputs to specific underlying LLM profiles.

Key components:
- `MetaLlmSettingsView` (`[src/components/features/settings/meta-llm-profiles/meta-llm-settings-view.tsx:55-453]()`): Main settings view rendering active and available meta-profiles, handling template selection, profile activation, editing, and connection provisioning.
- `MetaProfileRow` (`[src/components/features/settings/meta-llm-profiles/meta-profile-row.tsx:23-91]()`): Individual list item rendering a meta-profile's name, classification summary, active status badge, and actions menu.
- `MetaProfileEditor` (`[src/components/features/settings/meta-llm-profiles/meta-profile-editor.tsx:77-375]()`): Form component for creating or editing meta-profile configurations, including classifier model selection, prompt templates, model tables, and provider connection mapping.
- `MetaProfilesService` (`[src/api/meta-profiles-service/meta-profiles-service.api.ts:1-50]()`): API client handling persistence and retrieval of meta-profile resources.

Sources:
- `[src/components/features/settings/meta-llm-profiles/meta-llm-settings-view.tsx]()`
- `[src/components/features/settings/meta-llm-profiles/meta-profile-row.tsx]()`
- `[src/components/features/settings/meta-llm-profiles/meta-profile-editor.tsx]()`
- `[src/api/meta-profiles-service/meta-profiles-service.api.ts]()`

---

### 2. Built-in Router Templates and Default Profiles
The system provides built-in router templates defined in `[src/components/features/settings/meta-llm-profiles/default-meta-profile.ts]()`.

#### Router Pro vs Router Flash
- **Router Pro (`openhands-router-pro`)**: Uses `minimax-m3` as the default classifier (`[src/components/features/settings/meta-llm-profiles/default-meta-profile.ts:75-80]()`), paired with an exhaustive model evaluation table (`[src/components/features/settings/meta-llm-profiles/default-meta-profile.ts:6-16]()`) and structured instructions classifying tasks into categories across difficulty tiers.
- **Router Flash (`openhands-router-flash`)**: Optimized for lower cost and higher speed classification and task execution.

#### Table: Meta Profile Configuration Structure
| Field | Type | Description |
|---|---|---|
| `classifier_model` | `string` | The LLM profile name used to execute the router classification prompt. |
| `classes` | `string[]` | Optional predefined classification classes (empty for prompt-driven JSON output). |
| `prompt_template` | `string` | Must contain `{{ instance_text }}` and `{{ model_table }}` placeholders. |
| `model_table` | `string` | Markdown or text table of available target models with benchmark and cost metadata. |

Sources:
- `[src/components/features/settings/meta-llm-profiles/default-meta-profile.ts]()`

---

### 3. Task-Based Model Routing and Router Execution Flow
When a conversation or task starts, if a meta-profile is active, the router template evaluates the task prompt via the classifier model. The classifier returns a JSON payload specifying the target model and reasoning, triggering the `route_task_to_model` action.

```mermaid
graph TD
    TaskInput["TaskInput"] --> MetaProfilesService["MetaProfilesService"]
    MetaProfilesService --> ClassifierModel["ClassifierModel"]
    ClassifierModel --> PromptTemplate["PromptTemplate"]
    PromptTemplate --> JSONResponse["JSONResponse"]
    JSONResponse --> TargetModel["TargetModel"]

    classDef default stroke:#000,fill:#fff,color:#000;
```
*Figure 1: Meta Profile Router Execution Data Flow bridging runtime invocation.*

Sources:
- `[src/components/features/settings/meta-llm-profiles/meta-llm-settings-view.tsx]()`
- `[src/api/meta-profiles-service/meta-profiles-service.api.ts]()`
- `[src/api/agent-server-adapter.ts]()`

---

### 4. Natural Language Space to Code Entity Space Mapping
To bridge natural language routing policies with backend code entities, the following diagram maps conceptual routing rules to specific modules and functions in the OpenHands codebase.

```mermaid
graph TD
    NLTaskSpace["NLTaskSpace"] --> RouterPrompt["RouterPrompt"]
    RouterPrompt --> EditorValidation["EditorValidation"]
    EditorValidation --> SettingsView["SettingsView"]
    SettingsView --> MetaProfilesAPI["MetaProfilesAPI"]
    MetaProfilesAPI --> BackendRouting["BackendRouting"]

    classDef default stroke:#000,fill:#fff,color:#000;
```
*Figure 2: Bridging Natural Language Routing Configuration to Code Entities (`meta-profile-editor.tsx`, `meta-llm-settings-view.tsx`, `meta-profiles-service.api.ts`).*

Sources:
- `[src/components/features/settings/meta-llm-profiles/meta-llm-settings-view.tsx]()`
- `[src/components/features/settings/meta-llm-profiles/meta-profile-editor.tsx]()`
- `[src/components/features/settings/meta-llm-profiles/default-meta-profile.ts]()`
- `[src/api/meta-profiles-service/meta-profiles-service.api.ts]()`

---

### 5. API Integration and State Management
Meta profiles interact with backend persistence through `MetaProfilesService` and custom React Query hooks:
- `useMetaProfiles`: Fetches available meta-profiles and active profile state.
- `useSaveMetaProfile`: Saves or updates a meta-profile configuration (`[__tests__/components/settings/meta-llm-profiles/meta-llm-settings-view.tsx:126-128]()`).
- `useActivateMetaProfile`: Switches the active meta-profile (`[__tests__/components/settings/meta-llm-profiles/meta-llm-settings-view.tsx:130-131]()`).
- `useDeleteMetaProfile`: Removes a meta-profile (`[src/hooks/mutation/use-delete-meta-profile.ts:1-40]()`).

Sources:
- `[__tests__/components/settings/meta-llm-profiles/meta-llm-settings-view.tsx]()`
- `[src/components/features/settings/meta-llm-profiles/meta-llm-settings-view.tsx]()`
- `[src/hooks/mutation/use-delete-meta-profile.ts]()`

---

# Page: Conversation System

# Conversation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/terminal/terminal-empty-state.test.tsx](__tests__/components/terminal/terminal-empty-state.test.tsx)
- [__tests__/contexts/conversation-websocket-context.test.tsx](__tests__/contexts/conversation-websocket-context.test.tsx)
- [__tests__/contexts/conversation-websocket-provider.behavior.test.tsx](__tests__/contexts/conversation-websocket-provider.behavior.test.tsx)
- [__tests__/hooks/use-terminal.test.tsx](__tests__/hooks/use-terminal.test.tsx)
- [src/components/features/terminal/terminal.tsx](src/components/features/terminal/terminal.tsx)
- [src/contexts/conversation-websocket-context.tsx](src/contexts/conversation-websocket-context.tsx)
- [src/hooks/use-terminal.ts](src/hooks/use-terminal.ts)
- [src/routes/conversation.tsx](src/routes/conversation.tsx)
- [src/utils/terminal-commands.ts](src/utils/terminal-commands.ts)

</details>



The Conversation System manages the end-to-end lifecycle of agent interactions, encompassing state persistence, real-time event streaming via WebSockets, and the complex UI orchestration of the conversation panel and main view. It serves as the primary bridge between the user's intent and the Agent Server's execution via `AgentServerConversationService`.

For details on specific subsystems, see the child pages:
- [Conversation Service and Lifecycle](#7.1) — Document `AgentServerConversationService`: `createConversation` pipeline, `sendMessage`, search, fork, switchProfile, `conversation-metadata-store`, child conversation launch, stop/pause mutations.
- [WebSocket and Event Streaming](#7.2) — Document `ConversationWebSocketContext`, `useWebSocket`, `useEventStore`, `streaming-delta-batcher`, status utilities, page-visibility reconnect, and event-service for older events.
- [Conversation Panel and List](#7.3) — Document the `ConversationPanel` sidebar: pagination, filtering, sorting, grouping, tags, pinned/archived conversations, `ConversationCard` and its context menu, preferences store.
- [Conversation Tabs and Main View](#7.4) — Document `ConversationTabs` (chat, files, commits, browser, terminal, planner, usage), tab content containers, context menu, `ConversationName` inline editing, mobile panel pages, right-panel toggle, `canvas-ui` service.
- [Conversation Modals: Skills, Hooks, and System Message](#7.5) — Document the conversation-panel modals: `skills-modal` and sections, `hooks-modal` and `hook-matcher-content`, `plugins-modal`, `system-message-modal`, and conversation workspace boundaries.

---

## System Architecture

The system operates across three primary layers: the REST API Service Layer, the WebSocket Streaming Layer (`ConversationWebSocketContext`), and the State Management Layer (`useEventStore`, `useConversationStore`).

```mermaid
graph TD
    UIComponents["ConversationMain"] -->|"triggers"| UseCreateConversation["useCreateConversation"]
    UseCreateConversation -->|"calls"| AgentServerConversationService["AgentServerConversationService"]
    AgentServerConversationService -->|"REST HTTP"| ASClient["ConversationClient"]
    
    ASWSContext["ConversationWebSocketContext"] -->|"receives frame"| StreamingDeltaBatcher["StreamingDeltaBatcher"]
    StreamingDeltaBatcher -->|"coalesced updates"| UseEventStore["useEventStore"]
    UseEventStore -->|"reactive sync"| UIComponents
```

Sources:
- [src/contexts/conversation-websocket-context.tsx:1-177]()
- [src/routes/conversation.tsx:1-152]()

---

## Conversation Lifecycle and Service

The `AgentServerConversationService` manages the creation, searching, and modification of conversations. It normalizes data from the Agent Server into `AppConversation` objects, handling differences between Local and Cloud backends.

For details, see [Conversation Service and Lifecycle](#7.1).

Sources:
- [src/contexts/conversation-websocket-context.tsx:65-95]()

---

## WebSocket and Event Streaming

Real-time interaction is powered by `ConversationWebSocketContext` and `useWebSocket`. It maintains primary connections for standard agent events and task orchestration, routing incoming frames via `StreamingDeltaBatcher` to update `useEventStore`.

```mermaid
graph LR
    WS["useWebSocket"] -->|"raw message"| Router["routeSessionFrame"]
    Router -->|"delta frame"| Batcher["StreamingDeltaBatcher"]
    Batcher -->|"batch flush"| Store["useEventStore"]
    Store -->|"render"| TerminalView["Terminal / ChatInterface"]
```

For details, see [WebSocket and Event Streaming](#7.2).

Sources:
- [src/contexts/conversation-websocket-context.tsx:1-177]()
- [src/hooks/use-terminal.ts:91-207]()

---

## Conversation Panel and List

The `ConversationPanel` sidebar handles organizational aspects such as pagination, filtering, sorting, grouping, and management of pinned or archived conversations via custom preference stores and card previews.

For details, see [Conversation Panel and List](#7.3).

Sources:
- [src/routes/conversation.tsx:1-43]()

---

## Conversation Tabs and Main View

The main view provides a multi-tab environment (`ConversationTabs`) supporting chat, file management, git commits, browser views, terminals, and planners. The terminal integration relies on `useTerminal` and xterm.js to render command histories and output streams.

For details, see [Conversation Tabs and Main View](#7.4).

Sources:
- [src/components/features/terminal/terminal.tsx:1-35]()
- [src/hooks/use-terminal.ts:91-207]()
- [src/utils/terminal-commands.ts:1-27]()

---

## Conversation Modals: Skills, Hooks, and System Message

Modal dialogs support advanced configurations including the skills modal, hooks modal with matcher content, plugins modal, advanced runtime options, system message edits, and transcript export features.

For details, see [Conversation Modals: Skills, Hooks, and System Message](#7.5).

Sources:
- [src/contexts/conversation-websocket-context.tsx:40-60]()

---

# Page: Conversation Service and Lifecycle

# Conversation Service and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/api/agent-server-adapter.test.ts](__tests__/api/agent-server-adapter.test.ts)
- [__tests__/api/agent-server-conversation-service.test.ts](__tests__/api/agent-server-conversation-service.test.ts)
- [__tests__/components/features/chat/conversation-launch-view.test.tsx](__tests__/components/features/chat/conversation-launch-view.test.tsx)
- [__tests__/hooks/mutation/use-create-conversation.test.tsx](__tests__/hooks/mutation/use-create-conversation.test.tsx)
- [__tests__/hooks/mutation/use-switch-acp-model.test.tsx](__tests__/hooks/mutation/use-switch-acp-model.test.tsx)
- [__tests__/hooks/mutation/use-switch-llm-profile.test.tsx](__tests__/hooks/mutation/use-switch-llm-profile.test.tsx)
- [__tests__/hooks/query/use-bash-command-logs-enabled.test.tsx](__tests__/hooks/query/use-bash-command-logs-enabled.test.tsx)
- [__tests__/hooks/query/use-start-tasks.test.tsx](__tests__/hooks/query/use-start-tasks.test.tsx)
- [__tests__/hooks/query/use-task-polling.test.tsx](__tests__/hooks/query/use-task-polling.test.tsx)
- [__tests__/hooks/query/use-user-conversation.test.tsx](__tests__/hooks/query/use-user-conversation.test.tsx)
- [__tests__/hooks/use-chat-input-llm-profile-state.test.tsx](__tests__/hooks/use-chat-input-llm-profile-state.test.tsx)
- [__tests__/query-client-config.behavior.test.ts](__tests__/query-client-config.behavior.test.ts)
- [__tests__/routes/conversation-backend-switch.test.tsx](__tests__/routes/conversation-backend-switch.test.tsx)
- [__tests__/stores/optimistic-user-message-store.test.ts](__tests__/stores/optimistic-user-message-store.test.ts)
- [__tests__/utils/status.test.ts](__tests__/utils/status.test.ts)
- [__tests__/utils/transient-error-retry.test.ts](__tests__/utils/transient-error-retry.test.ts)
- [src/api/agent-server-adapter.ts](src/api/agent-server-adapter.ts)
- [src/api/conversation-service/agent-server-conversation-service.api.ts](src/api/conversation-service/agent-server-conversation-service.api.ts)
- [src/components/features/chat/components/chat-input-model.tsx](src/components/features/chat/components/chat-input-model.tsx)
- [src/components/features/chat/conversation-launch-view.tsx](src/components/features/chat/conversation-launch-view.tsx)
- [src/components/features/conversation-panel/start-task-card/start-task-card.tsx](src/components/features/conversation-panel/start-task-card/start-task-card.tsx)
- [src/hooks/mutation/use-cloud-sandbox-auto-resume.ts](src/hooks/mutation/use-cloud-sandbox-auto-resume.ts)
- [src/hooks/mutation/use-create-conversation.ts](src/hooks/mutation/use-create-conversation.ts)
- [src/hooks/mutation/use-update-conversation.ts](src/hooks/mutation/use-update-conversation.ts)
- [src/hooks/query/use-active-conversation.ts](src/hooks/query/use-active-conversation.ts)
- [src/hooks/query/use-shared-conversation.ts](src/hooks/query/use-shared-conversation.ts)
- [src/hooks/query/use-start-tasks.ts](src/hooks/query/use-start-tasks.ts)
- [src/hooks/query/use-task-polling.ts](src/hooks/query/use-task-polling.ts)
- [src/hooks/query/use-user-conversation.ts](src/hooks/query/use-user-conversation.ts)
- [src/hooks/use-connection-error-grace-period.ts](src/hooks/use-connection-error-grace-period.ts)
- [src/query-client-config.ts](src/query-client-config.ts)
- [src/stores/conversation-launch-store.ts](src/stores/conversation-launch-store.ts)
- [src/stores/optimistic-user-message-store.ts](src/stores/optimistic-user-message-store.ts)
- [src/types/settings.ts](src/types/settings.ts)
- [src/utils/transient-error-retry.ts](src/utils/transient-error-retry.ts)

</details>



## Purpose and Scope

The **AgentServerConversationService** [`src/api/conversation-service/agent-server-conversation-service.api.ts:1-75`]() serves as the primary frontend orchestration layer for managing OpenHands conversations. It coordinates the complete conversation lifecycle—from initial creation via `useCreateConversation` [`src/hooks/mutation/use-create-conversation.ts:74-120`](), payload building via `buildStartConversationRequest` [`src/api/agent-server-adapter.ts:13-21`](), real-time task polling via `useTaskPolling` [`src/hooks/query/use-task-polling.ts:76-130`](), launch management via `useConversationLaunchStore` [`src/stores/conversation-launch-store.ts:40-105`](), optimistic messaging via `useOptimisticUserMessageStore` [`src/stores/optimistic-user-message-store.ts:156-176`](), searching, forking, profile switching, and local metadata persistence.

Sources: [`src/api/conversation-service/agent-server-conversation-service.api.ts:1-75`](), [`src/hooks/mutation/use-create-conversation.ts:74-120`](), [`src/api/agent-server-adapter.ts:13-21`](), [`src/hooks/query/use-task-polling.ts:76-130`](), [`src/stores/conversation-launch-store.ts:40-105`](), [`src/stores/optimistic-user-message-store.ts:156-176`]()

---

## Service Architecture & Core Entities

The conversation system bridges UI components with the `agent-server` through specialized abstraction layers, state stores, and adapter modules.

| Entity / Module | Role & Responsibilities |
| :--- | :--- |
| `AgentServerConversationService` [`src/api/conversation-service/agent-server-conversation-service.api.ts:1-75`]() | Core API client providing methods for conversation CRUD, forking, searching, and profile actions. |
| `agent-server-adapter.ts` [`src/api/agent-server-adapter.ts:1-52`]() | Assembles complex `AppConversationStartRequest` payloads and normalizes backend responses via `toAppConversation`. |
| `conversation-metadata-store.ts` [`src/api/conversation-metadata-store.ts:1-77`]() | Local browser persistence for UI-specific context (e.g., workspace modes, repository attachments). |
| `useConversationLaunchStore` [`src/stores/conversation-launch-store.ts:40-105`]() | Zustand store managing provisional client-side launch states (`launch-{uuid}`) prior to server task assignment. |
| `useTaskPolling` [`src/hooks/query/use-task-polling.ts:76-130`]() | TanStack Query hook managing fast-to-slow polling intervals for V1 conversation start tasks (`task-{uuid}`). |
| `useOptimisticUserMessageStore` [`src/stores/optimistic-user-message-store.ts:156-176`]() | Zustand store enqueuing optimistic user messages (`"sending"`) and matching them against server echoes. |

Sources: [`src/api/conversation-service/agent-server-conversation-service.api.ts:1-75`](), [`src/api/agent-server-adapter.ts:1-52`](), [`src/api/conversation-metadata-store.ts:1-77`](), [`src/stores/conversation-launch-store.ts:40-105`](), [`src/hooks/query/use-task-polling.ts:76-130`](), [`src/stores/optimistic-user-message-store.ts:156-176`]()

### Conversation Architecture Diagram

This diagram bridges the **Natural Language Space** (User Intent) to the **Code Entity Space** (Service Methods, Zustand Stores, and Adapters).

```mermaid
graph TD
    UI["Chat UI / HomeLauncher"]
    Hook["useCreateConversation<br/>src/hooks/mutation/use-create-conversation.ts"]
    LaunchStore["useConversationLaunchStore<br/>src/stores/conversation-launch-store.ts"]
    Service["AgentServerConversationService<br/>src/api/conversation-service/agent-server-conversation-service.api.ts"]
    Adapter["agent-server-adapter.ts<br/>buildStartConversationRequest()"]
    Metadata["conversation-metadata-store.ts<br/>setStoredConversationMetadata()"]
    Backend["Agent Server API<br/>POST /api/conversations"]

    UI -- "User query + repo spec" --> Hook
    Hook -- "Begin provisional launch ID" --> LaunchStore
    Hook -- "Resolve AgentProfile" --> Service
    Service -- "Payload Assembly" --> Adapter
    Adapter -- "Inject Runtime Services" --> Service
    Service -- "Persist UI Metadata" --> Metadata
    Service -- "HTTP POST" --> Backend
```

Sources: [`src/hooks/mutation/use-create-conversation.ts:101-156`](), [`src/api/conversation-service/agent-server-conversation-service.api.ts:1-75`](), [`src/api/agent-server-adapter.ts:13-21`](), [`src/stores/conversation-launch-store.ts:40-57`]()

---

## Conversation Creation Pipeline, Launch Stores, and Task Polling

The conversation creation pipeline transitions user intent into an active containerized session through a multi-phase asynchronous flow.

### Pipeline and Polling Execution Flow

```mermaid
graph LR
    Start["useCreateConversation.mutate()"] --> Launch["useConversationLaunchStore.begin()<br/>src/stores/conversation-launch-store.ts"]
    Launch --> Build["buildStartConversationRequest()<br/>src/api/agent-server-adapter.ts"]
    Build --> Post["AgentServerConversationService.createConversation()<br/>agent-server-conversation-service.api.ts"]
    Post --> Task["Task ID returned: task-{uuid}"]
    Task --> Poll["useTaskPolling()<br/>src/hooks/query/use-task-polling.ts"]
    Poll --> Ready["Status READY -> Navigate to /conversations/{uuid}"]
```

1. **Launch Store Initialization:** `useConversationLaunchStore.begin()` registers an in-memory provisional launch record (`launch-{uuid}`) and starts session activity tracking [`src/stores/conversation-launch-store.ts:42-57`][].
2. **Payload Construction:** Calls `buildStartConversationRequest` to bundle initial messages, repository parameters, plugins, and client tools into an `AppConversationStartRequest` [`src/api/agent-server-adapter.ts:13-21`][].
3. **Task Polling:** When a conversation starts asynchronously, the route consumes `useTaskPolling()` which queries `AgentServerConversationService.getStartTask(taskId)` using dynamic polling intervals (`FAST_POLL_INTERVAL_MS` vs `SLOW_POLL_INTERVAL_MS`) [`src/hooks/query/use-task-polling.ts:86-111`][].
4. **Readiness and Reassignment:** Once the task status resolves to `READY`, `useTaskPollingController` reassigns pending optimistic messages via `useOptimisticUserMessageStore.reassignPendingMessages()` and transitions the router to the concrete conversation ID [`src/hooks/query/use-task-polling.ts:153-171`][].

Sources: [`src/stores/conversation-launch-store.ts:40-105`](), [`src/hooks/query/use-task-polling.ts:76-130`](), [`src/api/agent-server-adapter.ts:13-21`](), [`src/api/conversation-service/agent-server-conversation-service.api.ts:1-75`]()

---

## Messaging, Optimistic User Messages, and Search/Fork Operations

Once initialized, conversations interact with the backend via REST endpoints and WebSockets managed by `AgentServerConversationService`.

- **Sending Messages (`sendMessage`):** Dispatches user or system messages containing text or image payloads (`SendMessageRequest`) [`src/api/conversation-service/agent-server-conversation-service.types.ts:62-65`]() to the active conversation session.
- **Optimistic Queueing (`useOptimisticUserMessageStore`):** User inputs are immediately enqueued with status `"sending"` via `useOptimisticUserMessageStore.enqueuePendingMessage()` [`src/stores/optimistic-user-message-store.ts:160-176`]() and matched against incoming server echoes using `consumeMatchingPendingMessage()` [`src/stores/optimistic-user-message-store.ts:85-89`][]. A watchdog timeout (`PENDING_MESSAGE_TIMEOUT_MS`) flags unacknowledged messages as errors [`src/stores/optimistic-user-message-store.ts:23-154`][].
- **Searching Conversations (`searchConversations`):** Used by pagination hooks to query paginated conversation lists with limits and page tokens [`src/api/conversation-service/agent-server-conversation-service.api.ts:1-75`][].
- **Forking Conversations (`forkConversation`):** Clones an existing conversation state and history from a specific point using `ForkConversationRequest` payloads [`src/api/conversation-service/agent-server-conversation-service.api.ts:4-7`][].

Sources: [`src/api/conversation-service/agent-server-conversation-service.types.ts:62-65`][], [`src/stores/optimistic-user-message-store.ts:23-176`][], [`src/api/conversation-service/agent-server-conversation-service.api.ts:1-75`]()

---

## Profile Switching and Runtime Updates

Mid-conversation mutations allow changing agent configurations, models, or profiles dynamically.

- **Profile Switching (`switchProfile`):** Updates the active agent profile or underlying LLM configuration during an active session [`src/api/conversation-service/agent-server-conversation-service.api.ts:28-28`][].
- **Model Interception:** Hooks like `use-switch-acp-model` and model switch loggers record model transitions into the event stream for audit and UI consistency [`__tests__/hooks/mutation/use-switch-acp-model.test.tsx:1-50`][].

Sources: [`src/api/conversation-service/agent-server-conversation-service.api.ts:28-28`][], [`__tests__/hooks/mutation/use-switch-acp-model.test.tsx:1-50`]()

---

## Conversation Metadata Store (`conversation-metadata-store.ts`)

While the backend agent server maintains execution state and event logs, the frontend uses `conversation-metadata-store.ts` to persist client-side UI configurations per conversation ID [`src/api/conversation-metadata-store.ts:1-77`][].

| Metadata Key | Type | Description |
| :--- | :--- | :--- |
| `selected_repository` | `string \| null` | The git repository name attached to the conversation [`src/api/conversation-metadata-store.ts:1-77`][]. |
| `selected_branch` | `string \| null` | The active target branch for git operations [`src/api/conversation-metadata-store.ts:1-77`][]. |
| `git_provider` | `Provider \| null` | The hosting provider (e.g. `github`, `gitlab`) [`src/api/conversation-metadata-store.ts:1-77`][]. |
| `selected_workspace` | `string \| null` | Local directory path for workspace isolation [`src/api/conversation-metadata-store.ts:1-77`][]. |
| `workspace_mode` | `WorkspaceMode` | Mode indicator (`local_repo`, `new_worktree`, `sandbox_only`) [`src/api/conversation-metadata-store.ts:70-76`][]. |

Sources: [`src/api/conversation-metadata-store.ts:1-77`]()

---

## Child Conversation Launch & Sub-Conversations

Conversations can spawn child tasks or sub-conversations (such as local planners or delegated sub-tasks).

- **Client Tools:** The adapter registers `LAUNCH_CHILD_CONVERSATION_CLIENT_TOOL` and `CANVAS_UI_CLIENT_TOOL` with the runtime, enabling agents to initiate child workflows [`src/api/agent-server-adapter.ts:69-77`][].
- **Server Tracking:** Child conversation links are tracked via `sub_conversation_ids` returned in `DirectConversationInfo` and `AppConversation` responses [`src/api/agent-server-adapter.ts:154-166`][].

Sources: [`src/api/agent-server-adapter.ts:69-77`](), [`src/api/agent-server-adapter.ts:154-166`]()

---

## Stop and Pause Mutations

Execution control is managed via unified mutation hooks that interact with the agent server to halt or suspend conversation loops.

- **Stop Mutations:** `use-unified-stop-conversation.ts` handles stopping active agent runs and cancelling execution tasks [`src/hooks/mutation/use-unified-stop-conversation.ts`][].
- **Pause Mutations:** `use-pause-conversation.ts` and cloud auto-resume hooks (`useCloudSandboxAutoResume`) handle pausing cloud sandboxes and local execution states without terminating container lifecycles [`src/hooks/mutation/use-cloud-sandbox-auto-resume.ts:89-129`]().

Sources: [`src/hooks/mutation/use-unified-stop-conversation.ts`](), [`src/hooks/mutation/use-cloud-sandbox-auto-resume.ts:89-129`]()

---

# Page: WebSocket and Event Streaming

# WebSocket and Event Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/chat/connection-recovery-notice.test.tsx](__tests__/components/chat/connection-recovery-notice.test.tsx)
- [__tests__/components/chat/message-display-continuity.test.tsx](__tests__/components/chat/message-display-continuity.test.tsx)
- [__tests__/components/terminal/terminal-empty-state.test.tsx](__tests__/components/terminal/terminal-empty-state.test.tsx)
- [__tests__/contexts/conversation-websocket-context.test.tsx](__tests__/contexts/conversation-websocket-context.test.tsx)
- [__tests__/contexts/conversation-websocket-provider.behavior.test.tsx](__tests__/contexts/conversation-websocket-provider.behavior.test.tsx)
- [__tests__/contexts/websocket-provider-wrapper.test.tsx](__tests__/contexts/websocket-provider-wrapper.test.tsx)
- [__tests__/hooks/query/use-conversation-history-cloud.test.tsx](__tests__/hooks/query/use-conversation-history-cloud.test.tsx)
- [__tests__/hooks/query/use-conversation-history.test.tsx](__tests__/hooks/query/use-conversation-history.test.tsx)
- [__tests__/hooks/use-connection-error-grace-period.test.tsx](__tests__/hooks/use-connection-error-grace-period.test.tsx)
- [__tests__/hooks/use-load-older-events.test.tsx](__tests__/hooks/use-load-older-events.test.tsx)
- [__tests__/hooks/use-terminal.test.tsx](__tests__/hooks/use-terminal.test.tsx)
- [__tests__/hooks/use-websocket.test.ts](__tests__/hooks/use-websocket.test.ts)
- [__tests__/query-client-config.test.ts](__tests__/query-client-config.test.ts)
- [src/api/event-service/event-service.api.test.ts](src/api/event-service/event-service.api.test.ts)
- [src/api/event-service/event-service.api.ts](src/api/event-service/event-service.api.ts)
- [src/api/event-service/event-service.types.ts](src/api/event-service/event-service.types.ts)
- [src/components/features/terminal/terminal.tsx](src/components/features/terminal/terminal.tsx)
- [src/contexts/conversation-websocket-context.tsx](src/contexts/conversation-websocket-context.tsx)
- [src/hooks/query/use-conversation-history.ts](src/hooks/query/use-conversation-history.ts)
- [src/hooks/use-load-older-events.ts](src/hooks/use-load-older-events.ts)
- [src/hooks/use-terminal.ts](src/hooks/use-terminal.ts)
- [src/hooks/use-websocket.ts](src/hooks/use-websocket.ts)
- [src/routes/conversation.tsx](src/routes/conversation.tsx)
- [src/stores/use-event-store.ts](src/stores/use-event-store.ts)
- [src/utils/status.ts](src/utils/status.ts)
- [src/utils/terminal-commands.ts](src/utils/terminal-commands.ts)

</details>



This wiki page documents the frontend WebSocket architecture and event streaming system in OpenHands. It covers `ConversationWebSocketContext`, the underlying `useWebSocket` hook, the Zustand-based `useEventStore` for state management, streaming delta batching, status utilities, page-visibility reconnection, and REST-backed older event loading via `EventService`.

---

## 1. WebSocket Infrastructure and Context

OpenHands uses WebSockets as the primary transport for real-time agent interactions. The `ConversationWebSocketProvider` manages both the main agent event stream and secondary socket streams (such as planning agent sockets) for a given conversation [src/contexts/conversation-websocket-context.tsx:98-114]().

The underlying `useWebSocket` hook manages the socket lifecycle, tracking connection states (`CONNECTING`, `OPEN`, `CLOSING`, `CLOSED`), parsing incoming frames, and executing reconnection routines [src/hooks/use-websocket.ts:3-150]().

```mermaid
graph TD
    subgraph "Context Layer"
        C["ConversationWebSocketContext"] -->|instantiates| W["useWebSocket"]
        C -->|routes frames| R["routeSessionFrame"]
    end

    subgraph "State & Stores"
        R -->|durable events| ES["useEventStore"]
        R -->|delta tokens| DB["StreamingDeltaBatcher"]
    end

    style C stroke-width:4px
    style W stroke-width:4px
    style ES stroke-width:4px
```

**Sources:** [src/contexts/conversation-websocket-context.tsx:98-180](), [src/hooks/use-websocket.ts:3-150]()

---

## 2. URL Construction and Page-Visibility Reconnect

### URL Construction

WebSocket URLs are dynamically generated using `buildWebSocketUrl`, which extracts the base host and path prefix from the conversation's endpoint URL and handles protocol upgrades (`ws:` or `wss:` depending on page security and target host configuration) [src/utils/websocket-url.ts:87-115]().

### Page-Visibility Reconnect

The `usePageVisibilityReconnect` hook monitors browser tab focus via the `visibilitychange` event. When a user returns to a backgrounded tab where the WebSocket connection dropped or stalled, the hook automatically triggers a reconnection sequence [src/hooks/use-page-visibility-reconnect.ts:1-50]().

```mermaid
sequenceDiagram
    participant UI as Browser Tab
    participant V as usePageVisibilityReconnect
    participant WS as useWebSocket

    UI->>V: visibilitychange -> visible
    V->>WS: reconnect()
    WS->>WS: Close stale socket & open new session
```

**Sources:** [src/utils/websocket-url.ts:87-115](), [src/hooks/use-page-visibility-reconnect.ts:1-50]()

---

## 3. Event Management Store (`useEventStore`)

The `useEventStore` Zustand store acts as the single source of truth for all conversation events accumulated in memory [src/stores/use-event-store.ts:1-50]().

*   **Deduplication**: Incoming events are filtered by their unique `id` against an `eventIds` `Set` to prevent duplicate renders [src/stores/use-event-store.ts:99-102]().
*   **Chronological Sorting**: Events are kept sorted by timestamp using comparison utilities [src/stores/use-event-store.ts:24-35]().
*   **UI Projection**: Action events are mapped to corresponding observation events via UI projection handlers to maintain a clean message transcript [src/stores/use-event-store.ts:127]().

**Sources:** [src/stores/use-event-store.ts:1-127]()

---

## 4. Streaming Deltas and Batching (`streaming-delta-batcher`)

High-frequency token streaming from LLM agent responses can saturate React's render pipeline. The `StreamingDeltaBatcher` coalesces incoming `delta` frames and flushes them to `useEventStore` synchronized with browser repaint cycles using `requestAnimationFrame` [src/utils/streaming-delta-batcher.ts:1-50](), [src/contexts/conversation-websocket-context.tsx:148-180]().

```mermaid
sequenceDiagram
    participant AS as AgentServer
    participant WS as useWebSocket
    participant B as StreamingDeltaBatcher
    participant S as useEventStore
    participant UI as React UI

    AS->>WS: SessionFrame (delta)
    WS->>B: enqueue(frame)
    Note over B: Coalesce until requestAnimationFrame
    B->>S: flush accumulated tokens
    S->>UI: Render batched text update
```

**Sources:** [src/utils/streaming-delta-batcher.ts:1-50](), [src/contexts/conversation-websocket-context.tsx:148-180]()

---

## 5. Status Utilities

Status helper functions (`getStatusColor`, `getStatusText`, and connection state matchers) translate raw backend execution states and WebSocket connection enums into displayable labels and badge styling for UI status indicators [src/utils/status.ts:1-40]().

**Sources:** [src/utils/status.ts:1-40]()

---

## 6. Historical Events and Lazy Loading (`EventService`)

When a conversation loads, initial history is fetched via REST. As users scroll up within the chat interface, older events are lazily fetched using `EventService.searchEvents` combined with the `useLoadOlderEvents` hook [src/api/event-service/event-service.api.ts:75-154](), [src/hooks/use-load-older-events.ts:44-165]().

```mermaid
sequenceDiagram
    participant UI as ChatInterface
    participant L as useLoadOlderEvents
    participant ES as EventService
    participant S as useEventStore

    UI->>L: loadOlder() triggered by scroll
    L->>ES: searchEvents(conversationId, timestampLt: oldestTimestamp)
    ES-->>L: EventSearchPage
    L->>S: addEvents(olderItems.reverse())
    S->>UI: Update rendered transcript
```

**Sources:** [src/api/event-service/event-service.api.ts:75-154](), [src/hooks/use-load-older-events.ts:44-165]()

---

# Page: Conversation Panel and List

# Conversation Panel and List

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/features/conversation-panel/conversation-card-preview.test.tsx](__tests__/components/features/conversation-panel/conversation-card-preview.test.tsx)
- [__tests__/components/features/conversation-panel/conversation-card.test.tsx](__tests__/components/features/conversation-panel/conversation-card.test.tsx)
- [__tests__/components/features/conversation-panel/conversation-panel-actions.test.tsx](__tests__/components/features/conversation-panel/conversation-panel-actions.test.tsx)
- [__tests__/components/features/conversation-panel/conversation-panel-loading.test.tsx](__tests__/components/features/conversation-panel/conversation-panel-loading.test.tsx)
- [__tests__/components/features/conversation-panel/conversation-status-dot.test.tsx](__tests__/components/features/conversation-panel/conversation-status-dot.test.tsx)
- [__tests__/components/features/conversation-panel/conversation-tag-display.test.ts](__tests__/components/features/conversation-panel/conversation-tag-display.test.ts)
- [__tests__/components/features/conversation-panel/start-task-card.test.tsx](__tests__/components/features/conversation-panel/start-task-card.test.tsx)
- [__tests__/components/features/conversation/agent-status.test.tsx](__tests__/components/features/conversation/agent-status.test.tsx)
- [__tests__/components/features/conversation/conversation-name-with-status.test.tsx](__tests__/components/features/conversation/conversation-name-with-status.test.tsx)
- [__tests__/hooks/query/use-active-conversation.test.ts](__tests__/hooks/query/use-active-conversation.test.ts)
- [__tests__/utils/vscode-url-helper.test.ts](__tests__/utils/vscode-url-helper.test.ts)
- [src/api/conversation-service/agent-server-conversation-service.types.ts](src/api/conversation-service/agent-server-conversation-service.types.ts)
- [src/components/features/conversation-panel/compact-conversation-row.tsx](src/components/features/conversation-panel/compact-conversation-row.tsx)
- [src/components/features/conversation-panel/conversation-active-tag-filters.tsx](src/components/features/conversation-panel/conversation-active-tag-filters.tsx)
- [src/components/features/conversation-panel/conversation-card/conversation-card-actions.tsx](src/components/features/conversation-panel/conversation-card/conversation-card-actions.tsx)
- [src/components/features/conversation-panel/conversation-card/conversation-card-header.tsx](src/components/features/conversation-panel/conversation-card/conversation-card-header.tsx)
- [src/components/features/conversation-panel/conversation-card/conversation-card-preview.tsx](src/components/features/conversation-panel/conversation-card/conversation-card-preview.tsx)
- [src/components/features/conversation-panel/conversation-card/conversation-card-title.tsx](src/components/features/conversation-panel/conversation-card/conversation-card-title.tsx)
- [src/components/features/conversation-panel/conversation-card/conversation-card.tsx](src/components/features/conversation-panel/conversation-card/conversation-card.tsx)
- [src/components/features/conversation-panel/conversation-panel-row.tsx](src/components/features/conversation-panel/conversation-panel-row.tsx)
- [src/components/features/conversation-panel/conversation-panel.tsx](src/components/features/conversation-panel/conversation-panel.tsx)
- [src/components/features/conversation-panel/conversation-status-dot.tsx](src/components/features/conversation-panel/conversation-status-dot.tsx)
- [src/routes/react-router-navigation-provider.tsx](src/routes/react-router-navigation-provider.tsx)
- [src/utils/vscode-url-helper.ts](src/utils/vscode-url-helper.ts)

</details>



## Purpose and Scope

The Conversation Panel is the primary navigation sidebar for managing agent interactions within Agent Canvas. It provides a comprehensive interface for pagination, filtering, sorting, grouping, tagging, and handling pinned or archived conversations. This page documents the component architecture, data transformation logic, state persistence via the preferences store, the `ConversationCard` component, and its associated context menus and action handlers.

Sources: [src/components/features/conversation-panel/conversation-panel.tsx:79-87]()

---

## Component Architecture and Layouts

The sidebar navigation is orchestrated by `ConversationPanel` [src/components/features/conversation-panel/conversation-panel.tsx:93-96](), which adapts its presentation based on whether the sidebar is fully expanded or collapsed into a compact icon-only rail (`compact` prop) [src/components/features/conversation-panel/conversation-panel.tsx:86](). 

When collapsed, conversations are rendered as compact rows [src/components/features/conversation-panel/compact-conversation-row.tsx](), displaying an agent status dot `ConversationStatusDot` [src/components/features/conversation-panel/conversation-status-dot.tsx:146-152]() inside a HeroUI tooltip that previews the card content on hover.

Title: "Conversation Panel Component Hierarchy to Code Entities"
```mermaid
graph TD
    CP["ConversationPanel<br/>(src/components/features/conversation-panel/conversation-panel.tsx)"]
    Store["useConversationPanelPreferencesStore<br/>(src/stores/conversation-panel-preferences-store.ts)"]
    Hook["usePaginatedConversations<br/>(src/hooks/query/use-paginated-conversations.ts)"]
    
    CP --> Store
    CP --> Hook
    
    CP -->|Expanded Mode| CC["ConversationCard<br/>(src/components/features/conversation-panel/conversation-card/conversation-card.tsx)"]
    CP -->|Compact Mode| CCR["CompactConversationRow<br/>(src/components/features/conversation-panel/compact-conversation-row.tsx)"]
    
    CC --> CCH["ConversationCardHeader<br/>(src/components/features/conversation-panel/conversation-card/conversation-card-header.tsx)"]
    CC --> CCA["ConversationCardActions<br/>(src/components/features/conversation-panel/conversation-card/conversation-card-actions.tsx)"]
    CCR --> CCH
```

Sources: [src/components/features/conversation-panel/conversation-panel.tsx:93-141](), [src/components/features/conversation-panel/conversation-card/conversation-card.tsx:89-125]()

---

## Data Flow and List Transformation Helpers

The raw list of conversations fetched from the backend is transformed using pure utility functions defined in `conversation-panel-list-helpers.ts`. These functions handle pagination boundaries, timestamp cutoffs, tag filtering, sorting fields, and hierarchical grouping.

### Partitioning and Filtering
- **Cutoff Partitioning**: `partitionByCutoff` splits conversations into recent and older buckets based on `olderConversationCutoff` thresholds.
- **Automation Filtering**: `applyAutomationConversationFilter` filters conversations based on automation filter modes and selected automation name facets [src/components/features/conversation-panel/conversation-panel.tsx:50-53]().
- **Tag Filtering**: `applyTagConversationFilter` restricts the list to conversations matching selected tag facets [src/components/features/conversation-panel/conversation-panel.tsx:52]().

### Sorting and Grouping
- **Sorting**: `sortConversationsByField` sorts items by created or updated timestamps in descending order [src/components/features/conversation-panel/conversation-panel.tsx:64]().
- **Grouping**: `groupConversations` clusters conversations into folders based on organize mode (grouped vs chronological) [src/components/features/conversation-panel/conversation-panel.tsx:58]().

Title: "Conversation List Transformation Pipeline"
```mermaid
graph LR
    Raw["AppConversation[]<br/>(from AgentServerConversationService)"] --> Partition["partitionByCutoff<br/>(src/components/features/conversation-panel/conversation-panel.tsx)"]
    Partition --> Filter["applyAutomationConversationFilter & applyTagConversationFilter"]
    Filter --> Sort["sortConversationsByField<br/>(created / updated)"]
    Sort --> Group["groupConversations<br/>(chronological or grouped workspace/repo)"]
    Group --> Render["ConversationGroupFolderList / ConversationCard"]
```

Sources: [src/components/features/conversation-panel/conversation-panel.tsx:49-66]()

---

## The Conversation Card and Compact Rows

The `ConversationCard` [src/components/features/conversation-panel/conversation-card/conversation-card.tsx:89-125]() component renders individual conversation entries in the expanded panel.

### Metadata and Footer Components
- **`ConversationCardHeader`** [src/components/features/conversation-panel/conversation-card/conversation-card-header.tsx:24-33](): Renders the execution status dot `ConversationStatusDot` [src/components/features/conversation-panel/conversation-card/conversation-card-header.tsx:39-46]() and editable title components.
- **`ConversationStatusDot`** [src/components/features/conversation-panel/conversation-status-dot.tsx:146-152](): Computes the visual representation of the agent session (`check`, `working`, `active`, `paused`, `error`, `unknown`, `starting`) based on `ExecutionStatus` and `SandboxStatus`, displaying tooltips accordingly [src/components/features/conversation-panel/conversation-status-dot.tsx:46-63]().
- **Tag Chips**: Non-reserved metadata tags are displayed as raised pill chips using `getDisplayConversationTags` [src/components/features/conversation-panel/conversation-card/conversation-card.tsx:131]().
- **Pinned & Archived State**: Managed via `usePinnedConversationsStore` [src/components/features/conversation-panel/conversation-panel.tsx:68]() and `useArchivedConversationsStore` [src/components/features/conversation-panel/conversation-panel.tsx:67](), allowing pin toggles and conditional archive filtering.

Sources: [src/components/features/conversation-panel/conversation-card/conversation-card.tsx:89-138](), [src/components/features/conversation-panel/conversation-card/conversation-card-header.tsx:24-57](), [src/components/features/conversation-panel/conversation-status-dot.tsx:146-205]()

---

## Context Menu and Actions

Conversation cards expose inline action buttons and context menus managed through props passed down from `ConversationPanelRow` [src/components/features/conversation-panel/conversation-panel-row.tsx:45-74]().

### Actions and Mutations
- **Renaming**: Switches title mode between `view` and `edit` via `onChangeTitle` callbacks [src/components/features/conversation-panel/conversation-card/conversation-card.tsx:128-145]().
- **Execution Control**: Triggers conversation stopping/pausing via `useUnifiedPauseConversation` [src/components/features/conversation-panel/conversation-panel.tsx:17]() and `handleStop` [src/components/features/conversation-panel/conversation-card/conversation-card.tsx:168-173]().
- **Deletion**: Triggers deletion via `useDeleteConversation` [src/components/features/conversation-panel/conversation-panel.tsx:16]() and `handleDelete` [src/components/features/conversation-panel/conversation-card/conversation-card.tsx:147-152]().
- **VS Code URL Transformation**: Safely transforms VS Code deep link URLs using `transformVSCodeUrl` to ensure protocol validity and match the current window hostname [src/utils/vscode-url-helper.ts:14-37]().

Sources: [src/components/features/conversation-panel/conversation-card/conversation-card.tsx:147-194](), [src/components/features/conversation-panel/conversation-panel-row.tsx:45-184](), [src/utils/vscode-url-helper.ts:14-37]()

---

## Preferences and Persistence Store

User display choices and layout narrowing filters are stored in `useConversationPanelPreferencesStore`, which persists state to `localStorage` via Zustand [src/components/features/conversation-panel/conversation-panel.tsx:121-140]().

### Persisted State Properties
| State Field | Type | Description |
| :--- | :--- | :--- |
| `showOlderConversations` | `boolean` | Toggles visibility of conversations older than the cutoff threshold [src/components/features/conversation-panel/conversation-panel.tsx:121-123]() |
| `olderConversationCutoff` | `string` | Age threshold for older items [src/components/features/conversation-panel/conversation-panel.tsx:124-126]() |
| `showArchivedConversations` | `boolean` | Toggles visibility of archived threads [src/components/features/conversation-panel/conversation-panel.tsx:127-129]() |
| `showRepoBranchMetadata` | `boolean` | Renders repository and branch metadata pills on cards [src/components/features/conversation-panel/conversation-panel.tsx:130-132]() |
| `showLlmProfiles` | `boolean` | Renders the LLM model / ACP provider chip [src/components/features/conversation-panel/conversation-panel.tsx:133-135]() |
| `showTagsMetadata` | `boolean` | Renders custom server tags on conversation cards [src/components/features/conversation-panel/conversation-panel.tsx:136-138]() |
| `showHoverMetadata` | `boolean` | Renders preview tooltip on hover in compact mode [src/components/features/conversation-panel/conversation-panel.tsx:139-141]() |

Sources: [src/components/features/conversation-panel/conversation-panel.tsx:121-141]()

---

# Page: Conversation Tabs and Main View

# Conversation Tabs and Main View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/features/conversation/conversation-main.test.tsx](__tests__/components/features/conversation/conversation-main.test.tsx)
- [__tests__/components/features/conversation/conversation-name.test.tsx](__tests__/components/features/conversation/conversation-name.test.tsx)
- [__tests__/hooks/use-conversation-display-title.test.tsx](__tests__/hooks/use-conversation-display-title.test.tsx)
- [src/api/cloud/shared-conversation-service.api.ts](src/api/cloud/shared-conversation-service.api.ts)
- [src/components/features/chat/chat-send-button.tsx](src/components/features/chat/chat-send-button.tsx)
- [src/components/features/controls/agent-status.tsx](src/components/features/controls/agent-status.tsx)
- [src/components/features/conversation-panel/local-new-conversation-menu.tsx](src/components/features/conversation-panel/local-new-conversation-menu.tsx)
- [src/components/features/conversation/conversation-main/conversation-main.tsx](src/components/features/conversation/conversation-main/conversation-main.tsx)
- [src/components/features/conversation/conversation-name-context-menu.tsx](src/components/features/conversation/conversation-name-context-menu.tsx)
- [src/components/features/conversation/conversation-name.tsx](src/components/features/conversation/conversation-name.tsx)
- [src/components/features/conversation/conversation-title-text.tsx](src/components/features/conversation/conversation-title-text.tsx)
- [src/components/features/onboarding/steps/say-hello-step.tsx](src/components/features/onboarding/steps/say-hello-step.tsx)
- [src/hooks/use-conversation-display-title.ts](src/hooks/use-conversation-display-title.ts)
- [tests/e2e/mobile-conversation-navigation.spec.ts](tests/e2e/mobile-conversation-navigation.spec.ts)

</details>



## Purpose and Scope

This page documents the conversation main view and tabbed inspection system within the Agent Canvas frontend (`@openhands/agent-canvas`). It covers the layout architecture using resizable panels, mobile panel views, right-panel toggles, the tabbed interface for inspecting agent outputs (`files`, `commits`, `planner`, `terminal`, `browser`, `usage`, and `tasklist`), tab content containers, the `canvas-ui` service, tab context menus with pinning logic, and inline editing via `ConversationName` and `ConversationNameContextMenu`.

Sources: [src/components/features/conversation/conversation-main/conversation-main.tsx:92-151](), [src/components/features/conversation/conversation-name.tsx:20-109]()

---

## Root Layout and Resizable Panels

The conversation main view is hosted within a flexible layout managed by `ConversationMain` [src/components/features/conversation/conversation-main/conversation-main.tsx:92]() inside the root layout architecture. It adapts dynamically to desktop split-pane configurations and mobile drawer views.

### Component Hierarchy and Right-Panel Toggle

1.  **Chat Panel (Left):** Always present, containing the chat interface wrapper and header controls [src/components/features/conversation/conversation-main/conversation-main.tsx:15-18]().
2.  **Tabs Panel (Right):** A side panel hosting `ConversationTabs` and `ConversationTabContent` [src/components/features/conversation/conversation-tabs/conversation-tab-content/conversation-tab-content.tsx:9]() via `ConversationMain`.
3.  **RightPanelToggle:** Controlled via the header toolbar or conversation store state (`isRightPanelShown`) to show or hide the tabs drawer [src/components/features/conversation/conversation-main/conversation-main.tsx:98-99]().

### Resizable Paneling Logic

The `useResizablePanels` hook manages the horizontal split between the chat container and the side panel [src/components/features/conversation/conversation-main/conversation-main.tsx:145-151]().

*   **Storage Key:** Panel widths are persisted in `localStorage` under `desktop-layout-panel-width` [src/components/features/conversation/conversation-main/conversation-main.tsx:150]().
*   **Constraints:** Defaults to a 50% split, bounded between a minimum width of 30% and a maximum of 80% for the left panel [src/components/features/conversation/conversation-main/conversation-main.tsx:146-149]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserResize["User drags vertical divider between chat and tabs"]
        StorePersistence["Panel width saved across sessions"]
    end

    subgraph "Code Entity Space"
        Main["ConversationMain.tsx"]
        Hook["useResizablePanels.ts"]
        Storage["localStorage['desktop-layout-panel-width']"]
    end

    UserResize -->|"handleMouseDown"| Main
    Main -->|"calculate widths"| Hook
    Hook -->|"write width"| Storage
    Storage -.->|"initial load"| Hook
```

Sources: [src/components/features/conversation/conversation-main/conversation-main.tsx:92-151]()

---

## Conversation Name and Inline Editing

The `ConversationName` component enables direct inspection and modification of active conversation titles [src/components/features/conversation/conversation-name.tsx:20-28]().

### Implementation Details

*   **View vs Edit Mode:** Maintained via the `titleMode` state (`"view"` or `"edit"`). Double-clicking the title switches the element to an inline `<input>` [src/components/features/conversation/conversation-name.tsx:31-78]().
*   **Persistence:** Triggered on input `blur` or when pressing the `Enter` key. If modified, it invokes `updateConversation` via `useUpdateConversation` and displays a success toast [src/components/features/conversation/conversation-name.tsx:80-99]().
*   **Title Resolution:** Uses `useConversationDisplayTitleState` to resolve active titles against cached queries, optimistic launch metadata, and title generation timeouts [src/hooks/use-conversation-display-title.ts:46-110]().
*   **Context Menu Integration:** Provides extended actions through `ConversationNameContextMenu`, including public sharing toggles, transcript exports, and runtime stopping/deletion [src/components/features/conversation/conversation-name-context-menu.tsx:92-173]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        DoubleClick["User double clicks conversation title"]
        TypeTitle["User types new name and presses Enter"]
    end

    subgraph "Code Entity Space"
        Comp["ConversationName.tsx"]
        Hook["useUpdateConversation.ts"]
        Api["AgentServerConversationService"]
    end

    DoubleClick -->|"handleDoubleClick()"| Comp
    Comp -->|"setTitleMode('edit')"| Comp
    TypeTitle -->|"handleBlur() / handleKeyUp()"| Comp
    Comp -->|"updateConversation()"| Hook
    Hook -->|"PATCH /conversations/{id}"| Api
```

Sources: [src/components/features/conversation/conversation-name.tsx:20-109](), [src/components/features/conversation/conversation-name-context-menu.tsx:92-173](), [src/hooks/use-conversation-display-title.ts:46-110]()

---

## Conversation Tabs Interface

The `ConversationTabs` component provides a navigation header for switching between output inspection tabs [src/components/features/conversation/conversation-tabs/conversation-tabs.tsx]().

### Tab Configuration

| Tab Value | Role | Icon | Availability Condition |
| :--- | :--- | :--- | :--- |
| `files` | Workspace file tree and editor | `DocumentIcon` | Always (Default leftmost tab) |
| `commits` | Git diffs and commit history | `LuFileDiff` | Always |
| `tasklist` | Structured task tracking | `DoubleCheckIcon` | When task list data is present |
| `planner` | Agent planning and strategy | `ListTodo` | Always |
| `terminal` | Interactive bash shell | `SquareChevronRight` | Always |
| `browser` | Web browsing visualization | `Globe` | Always |
| `usage` | LLM token and cost tracking | `Gauge` | Always |

Sources: [src/components/features/conversation/conversation-tabs/conversation-tabs.tsx]()

---

## Tab Content Containers and Canvas UI Service

Tab contents are rendered dynamically using `ConversationTabContent` and supporting tab containers [src/components/features/conversation/conversation-tabs/conversation-tab-content/conversation-tab-content.tsx:9]().

*   **Dynamic Container Routing:** `ConversationTabContent` evaluates the active `selectedTab` from Zustand stores and mounts the appropriate view (e.g., file viewer, terminal emulator, git diff list, or usage monitor) [src/components/features/conversation/conversation-tabs/conversation-tab-content/conversation-tab-content.tsx:9-61]().
*   **Canvas UI Service (`src/services/canvas-ui.ts`):** Acts as a coordination layer for canvas interactions, handling specialized UI bindings, layout state adjustments, and event broadcasts across tab boundaries.

Sources: [src/components/features/conversation/conversation-tabs/conversation-tab-content/conversation-tab-content.tsx:9-61](), [src/services/canvas-ui.ts]()

---

## Context Menu and Tab Pinning

The context menu subsystems provide options for pinning or unpinning tabs and navigating directly to hidden views or secondary drawers [src/components/features/conversation/conversation-name-context-menu.tsx:92-173]().

*   **Viewport Clamping and Portals:** Uses `clampLeftToViewport` and React portals to prevent menus from being clipped by side drawer boundaries [src/components/features/conversation/conversation-name-context-menu.tsx:118-152]().
*   **Pinning Logic:** Pinned tabs remain permanently visible in the tab bar. Unpinned tabs are hidden unless currently selected.

Sources: [src/components/features/conversation/conversation-name-context-menu.tsx:92-173]()

---

# Page: Conversation Modals: Skills, Hooks, and System Message

# Conversation Modals: Skills, Hooks, and System Message

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/automations/detail/run-logs-modal.test.tsx](__tests__/components/automations/detail/run-logs-modal.test.tsx)
- [__tests__/components/features/conversation-panel/conversation-lg-modals-viewport.test.tsx](__tests__/components/features/conversation-panel/conversation-lg-modals-viewport.test.tsx)
- [__tests__/components/shared/hook-execution-event-message.test.tsx](__tests__/components/shared/hook-execution-event-message.test.tsx)
- [__tests__/themes/color-themes.test.tsx](__tests__/themes/color-themes.test.tsx)
- [src/components/features/automations/built-in-integration-choice-modal.tsx](src/components/features/automations/built-in-integration-choice-modal.tsx)
- [src/components/features/automations/import-automation-modal.tsx](src/components/features/automations/import-automation-modal.tsx)
- [src/components/features/conversation-panel/advanced-conversation-options-modal.tsx](src/components/features/conversation-panel/advanced-conversation-options-modal.tsx)
- [src/components/features/conversation-panel/hook-event-item.tsx](src/components/features/conversation-panel/hook-event-item.tsx)
- [src/components/features/conversation-panel/hook-matcher-content.tsx](src/components/features/conversation-panel/hook-matcher-content.tsx)
- [src/components/features/conversation-panel/hooks-modal.tsx](src/components/features/conversation-panel/hooks-modal.tsx)
- [src/components/features/conversation-panel/plugins-modal.tsx](src/components/features/conversation-panel/plugins-modal.tsx)
- [src/components/features/conversation-panel/skills-modal.tsx](src/components/features/conversation-panel/skills-modal.tsx)
- [src/components/shared/hook-execution-event-message.tsx](src/components/shared/hook-execution-event-message.tsx)
- [src/utils/transcript-export/index.test.ts](src/utils/transcript-export/index.test.ts)
- [src/utils/transcript-export/index.ts](src/utils/transcript-export/index.ts)

</details>



## Purpose and Scope
This document details the conversation-panel modals within the Agent Canvas frontend (`@openhands/agent-canvas`). Specifically, it covers the implementation, data flows, and boundaries for the **Skills Modal**, **Hooks Modal**, **Plugins Modal**, **Advanced Options Modal**, **System Message Modal**, and **Transcript Export**. These components provide runtime visibility into active agent capabilities, loaded hooks, plugin snapshots, system prompts, conversation workspace preferences, and exported transcripts during an active conversation session.

---

## 1. Skills Modal and Scopes
The **Skills Modal** surfaces the agent capabilities currently active or available within the context of a conversation workspace. It interacts with the conversation skills hook to scope the catalog and filters out disabled capabilities [src/components/features/conversation-panel/skills-modal.tsx:42-60]().

### Implementation & Data Flow
`SkillsModal` uses `useConversationSkills()` to fetch project, user, and public skills [src/components/features/conversation-panel/skills-modal.tsx:42-48](). The active workspace directory is resolved via `getAgentServerWorkingDir()` [src/components/features/conversation-panel/skills-modal.tsx:37] to group skills by scope (`project`, `personal`, `public`) via `groupSkillsByScope()` [src/components/features/conversation-panel/skills-modal.tsx:62-65] following `SKILL_SCOPE_ORDER` [src/components/features/conversation-panel/skills-modal.tsx:99].

```mermaid
graph TD
  SkillsModal["SkillsModal"] -->|"useConversationSkills()"| UseConvSkills["use-conversation-skills.ts"]
  SkillsModal -->|"useSkillEnabledFilter()"| UseSkillEnablement["use-skill-enablement.ts"]
  SkillsModal -->|"groupSkillsByScope()"| GroupSkillsByScope["skill-scope.ts"]
  GroupSkillsByScope -->|"project"| ProjectSkills["Project Skills"]
  GroupSkillsByScope -->|"personal"| PersonalSkills["Personal/User Skills"]
  GroupSkillsByScope -->|"public"| PublicSkills["Public/Catalog Skills"]
  
  style SkillsModal fill:none,stroke:#000,stroke-width:1px
  style UseConvSkills fill:none,stroke:#000,stroke-width:1px
  style UseSkillEnablement fill:none,stroke:#000,stroke-width:1px
  style GroupSkillsByScope fill:none,stroke:#000,stroke-width:1px
  style ProjectSkills fill:none,stroke:#000,stroke-width:1px
  style PersonalSkills fill:none,stroke:#000,stroke-width:1px
  style PublicSkills fill:none,stroke:#000,stroke-width:1px
```
*Diagram 1: Skills Modal Code Entity Data Flow Architecture*

Sources:
- `src/components/features/conversation-panel/skills-modal.tsx`
- `src/utils/skill-scope.ts`

---

## 2. Hooks Modal, Matchers, and Event Messages
The **Hooks Modal** provides insight into execution hooks configured for a workspace (`.openhands/hooks.json`), allowing users to inspect event triggers, matchers (`HookMatcherContent`), timeouts, and asynchronous command executions [src/components/features/conversation-panel/hook-matcher-content.tsx:14-76]().

### Implementation & Data Flow
- **`HooksService.loadWorkspaceHooks()`**: Evaluates effective local backends, bypassing loading attempts on cloud backends or unseeded registries [src/api/hooks-service.ts:13-28]().
- **`HookEventItem` & `HookMatcherContent`**: Render collapsible hook configuration groups [src/components/features/conversation-panel/hook-event-item.tsx:28-82]() and individual matchers [src/components/features/conversation-panel/hook-matcher-content.tsx:14-76]().
- **`HookExecutionEventMessage`**: Renders runtime hook executions in chat streams, handling success, exit codes, stdout/stderr logs, and tool execution blocks [src/components/shared/hook-execution-event-message.tsx:33-136]().

```mermaid
graph TD
  EventStream["OpenHandsEvent"] -->|"isHookExecutionEvent()"| CheckGuard["type-guards.ts"]
  CheckGuard -->|Valid| ExecMsg["HookExecutionEventMessage"]
  ExecMsg -->|"formatHookCommand()"| TruncatedCmd["Command String"]
  ExecMsg -->|"getStatusClassName()"| StatusBadge["Feedback Badge"]
  ExecMsg -->|"GenericEventMessage"| ChatUI["Chat Render Pipeline"]

  style EventStream fill:none,stroke:#000,stroke-width:1px
  style CheckGuard fill:none,stroke:#000,stroke-width:1px
  style ExecMsg fill:none,stroke:#000,stroke-width:1px
  style TruncatedCmd fill:none,stroke:#000,stroke-width:1px
  style StatusBadge fill:none,stroke:#000,stroke-width:1px
  style ChatUI fill:none,stroke:#000,stroke-width:1px
```
*Diagram 2: Hook Execution Event Rendering Data Flow*

Sources:
- `src/components/features/conversation-panel/hook-event-item.tsx`
- `src/components/features/conversation-panel/hook-matcher-content.tsx`
- `src/components/shared/hook-execution-event-message.tsx`
- `src/api/hooks-service.ts`

---

## 3. Plugins Modal
The **Plugins Modal** presents a display-only inventory of plugins loaded into the active conversation [src/components/features/conversation-panel/plugins-modal.tsx:31-84]().

### Implementation & Data Flow
Because the agent-server does not expose a live conversation's loaded plugins directly via a real-time endpoint, `PluginsModal` reads a client-side metadata snapshot captured at conversation creation via `useConversationPlugins()` [src/components/features/conversation-panel/plugins-modal.tsx:33](). It differentiates between local plugins and source-managed plugins using `isLocalPluginSource()` and `getPluginSourceLabel()` [src/components/features/conversation-panel/plugins-modal.tsx:71-75]().

Sources:
- `src/components/features/conversation-panel/plugins-modal.tsx`

---

## 4. Advanced Options Modal
The **Advanced Options Modal** exposes the conversation panel preferences store (`useConversationPanelPreferencesStore`) to manage organize modes, sort criteria, and view filters [src/components/features/conversation-panel/advanced-conversation-options-modal.tsx:60-187]().

### Implementation & Data Flow
`AdvancedConversationOptionsModal` reads scroll-edge states via `readVerticalScrollEdgeState()` [src/components/features/conversation-panel/advanced-conversation-options-modal.tsx:78] and mutates active preferences such as `organizeMode`, `conversationSort`, and automation filters instantly through actions provided by `useConversationPanelPreferencesStore()` [src/components/features/conversation-panel/advanced-conversation-options-modal.tsx:160-185]().

Sources:
- `src/components/features/conversation-panel/advanced-conversation-options-modal.tsx`

---

## 5. System Message Modal and Workspace Boundaries
The **System Message Modal** exposes the active agent’s system prompts, underlying tool definitions, parameters, and version metadata [src/components/features/conversation-panel/system-message-modal.tsx:19-79].

### Workspace Resolution and Docker Isolation
When `usesIsolatedWorkspace()` evaluates to `true` (via `ServerClient.getServerInfo()` yielding `conversation_runtime: "docker"`), the backend locks conversations into an isolated `/workspace` path [src/api/conversation-workspace.ts:18-66].

Sources:
- `src/components/features/conversation-panel/system-message-modal.tsx`
- `src/api/conversation-workspace.ts`

---

## 6. Transcript Export
The transcript export utility converts an array of conversation events into formatted Markdown or HTML suitable for sharing, debugging, or documentation [src/utils/transcript-export/index.ts:41-73]().

### Implementation & Data Flow
- **`eventsToMarkdown()` / `eventsToHtml()`**: Transform message events, actions, observations, and tool executions into structured text outputs [src/utils/transcript-export/index.ts:21-48]().
- **`TranscriptExportOptions`**: Controls inclusion criteria for tool details and timestamps [src/utils/transcript-export/index.ts:43-48]().

Sources:
- `src/utils/transcript-export/index.ts`

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/chat/chat-interface.test.tsx](__tests__/components/chat/chat-interface.test.tsx)
- [__tests__/components/features/chat/pending-user-messages.test.tsx](__tests__/components/features/chat/pending-user-messages.test.tsx)
- [src/components/features/chat/chat-interface.tsx](src/components/features/chat/chat-interface.tsx)
- [src/components/features/chat/pending-user-messages.tsx](src/components/features/chat/pending-user-messages.tsx)

</details>



## Purpose and Scope

The Chat Interface serves as the primary interaction hub between the user and the OpenHands agent runtime [src/components/features/chat/chat-interface.tsx:88-102](). It manages real-time message streams, handles user input (including file uploads, drafts, and commands), and renders complex agent states such as tool executions, reasoning steps, and error banners [src/components/features/chat/chat-interface.tsx:103-147]().

As a parent page, this document provides a high-level overview of the chat subsystems. For detailed technical specifications, refer to the child pages:
- [Chat Interface and Input](#8.1) — Documenting `ChatInterface`, `CustomChatInput`, `InteractiveChatBox`, and draft persistence [src/components/features/chat/chat-interface.tsx:88]().
- [Event Rendering and Message Display](#8.2) — Documenting the event normalization pipeline, `handleEventForUI`, and message list components [src/components/conversation-events/chat/messages.tsx:1-52]().
- [Chat Model Switching and Context Window](#8.3) — Documenting in-conversation model switching, profile pickers, and token context usage [src/components/features/chat/chat-interface.tsx:21-22]().
- [Git Control Bar and File Operations](#8.4) — Documenting `GitControlBar`, diff viewers, and file synchronization hooks [src/components/features/chat/chat-interface.tsx:89]().

Sources:
- [src/components/features/chat/chat-interface.tsx:88-147]()
- [src/components/conversation-events/chat/messages.tsx:1-52]()

---

## Architecture Overview

The chat interface bridges the **Natural Language Space** (user prompts, agent thoughts, conversational responses) with the **Code Entity Space** (underlying agent server events, tool calls, REST queries via `EventService`, and WebSocket synchronization).

### Chat System Architecture
Title: Chat System Architecture and Component Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["User Prompt / Chat Input"]
        AgentThought["Agent Reasoning / Think Tags"]
        ChatDisplay["Message Stream & Markdown"]
    end

    subgraph "CodeEntitySpace"
        ChatInterface["ChatInterface<br/>(chat-interface.tsx)"]
        InteractiveChatBox["InteractiveChatBox<br/>(interactive-chat-box.tsx)"]
        EventService["EventService<br/>(event-service.api.ts)"]
        EventStore["useEventStore<br/>(use-event-store.ts)"]
        HistoryQuery["useConversationHistory<br/>(use-conversation-history.ts)"]
    end

    UserPrompt -- "Submits via" --> InteractiveChatBox
    InteractiveChatBox -- "Invokes" --> ChatInterface
    ChatInterface -- "Renders stream" --> ChatDisplay
    AgentThought -- "Normalized by" --> EventStore
    EventStore -- "Hydrated by" --> HistoryQuery
    HistoryQuery -- "Calls REST" --> EventService
```

Sources:
- [src/components/features/chat/chat-interface.tsx:88-102]()
- [src/components/features/chat/interactive-chat-box.tsx:1-24]()
- [src/hooks/query/use-conversation-history.ts:1-40]()

---

## Sub-System Overviews

### 1. Chat Interface and Input
The input subsystem coordinates user interaction, supporting rich text prompts, file uploads with validation, draft persistence, and optimistic user message enqueuing via `useOptimisticUserMessageStore` [src/components/features/chat/chat-interface.tsx:45-56](). It provides send and stop mutation controls alongside docked composer targets [src/components/features/chat/chat-interface.tsx:69-102]().
- For details, see [Chat Interface and Input](#8.1).

Sources:
- [src/components/features/chat/chat-interface.tsx:45-102]()
- [src/components/features/chat/pending-user-messages.tsx:1-47]()

### 2. Event Rendering and Message Display
The event display pipeline translates raw WebSocket streams and REST history pages into structured UI components [src/components/conversation-events/chat/messages.tsx:1-52](). It uses event filtering hooks, groups consecutive tool invocations, and renders markdown content alongside error banners [src/components/features/chat/chat-interface.tsx:26-52]().
- For details, see [Event Rendering and Message Display](#8.2).

Sources:
- [src/components/features/chat/chat-interface.tsx:26-52]()
- [src/components/conversation-events/chat/messages.tsx:1-52]()

### 3. Chat Model Switching and Context Window
Users can switch LLM profiles mid-conversation using model selectors or slash commands [src/components/features/chat/chat-interface.tsx:21-22](). This subsystem tracks active models through `useModelStore`, records model switch observations, and displays context window consumption metrics.
- For details, see [Chat Model Switching and Context Window](#8.3).

Sources:
- [src/components/features/chat/chat-interface.tsx:21-22]()
- [src/stores/model-store.ts:1-30]()

### 4. Git Control Bar and File Operations
Embedded directly above or within the chat experience, the git control and file subsystem exposes branch selection, push/pull actions, PR creation triggers, unified diff views, and auto-refresh hooks triggered during file edits [src/components/features/chat/chat-interface.tsx:31-89]().
- For details, see [Git Control Bar and File Operations](#8.4).

Sources:
- [src/components/features/chat/chat-interface.tsx:31-89]()

---

## Event Pipeline and Data Flow

### Event Pipeline Flow
Title: Event Pipeline Flow from Storage to UI Rendering

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        RemoteEventsList["RemoteEventsList<br/>(remote-events-list.ts)"]
        EventServiceAPI["EventService<br/>(event-service.api.ts)"]
        ConversationHistory["useConversationHistory<br/>(use-conversation-history.ts)"]
        LoadOlderEvents["useLoadOlderEvents<br/>(use-load-older-events.ts)"]
    end

    subgraph "NaturalLanguageSpace"
        RenderableUI["Renderable Chat Stream"]
    end

    EventServiceAPI -- "Searches" --> RemoteEventsList
    ConversationHistory -- "Fetches tail" --> EventServiceAPI
    LoadOlderEvents -- "Paginates older" --> EventServiceAPI
    ConversationHistory -- "Seeds events" --> RenderableUI
    LoadOlderEvents -- "Appends older" --> RenderableUI
```

Sources:
- [src/api/event-service/event-service.api.ts:1-50]()
- [src/hooks/query/use-conversation-history.ts:1-50]()
- [src/hooks/use-load-older-events.ts:1-50]()

---

# Page: Chat Interface and Input

# Chat Interface and Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/api/conversation-file-upload.test.ts](__tests__/api/conversation-file-upload.test.ts)
- [__tests__/api/workspace-upload-path.test.ts](__tests__/api/workspace-upload-path.test.ts)
- [__tests__/components/chat/chat-interface.test.tsx](__tests__/components/chat/chat-interface.test.tsx)
- [__tests__/components/features/chat/pending-task-attachment-delivery.test.tsx](__tests__/components/features/chat/pending-task-attachment-delivery.test.tsx)
- [__tests__/components/features/chat/pending-user-messages.test.tsx](__tests__/components/features/chat/pending-user-messages.test.tsx)
- [__tests__/hooks/mutation/resolve-conversation-launch.test.ts](__tests__/hooks/mutation/resolve-conversation-launch.test.ts)
- [__tests__/utils/flush-pending-task-attachments.test.ts](__tests__/utils/flush-pending-task-attachments.test.ts)
- [__tests__/utils/send-message-with-attachments.test.ts](__tests__/utils/send-message-with-attachments.test.ts)
- [src/api/conversation-file-upload.api.ts](src/api/conversation-file-upload.api.ts)
- [src/api/workspace-upload-path.ts](src/api/workspace-upload-path.ts)
- [src/components/features/chat/chat-interface.tsx](src/components/features/chat/chat-interface.tsx)
- [src/components/features/chat/chat-status-indicator.tsx](src/components/features/chat/chat-status-indicator.tsx)
- [src/components/features/chat/pending-user-messages.tsx](src/components/features/chat/pending-user-messages.tsx)
- [src/components/features/chat/plan-preview.tsx](src/components/features/chat/plan-preview.tsx)
- [src/utils/assert-active-environment.ts](src/utils/assert-active-environment.ts)

</details>



## Purpose and Scope

The Chat Interface serves as the primary interaction hub between the user and the OpenHands agent. It encapsulates message history, input mechanisms, and real-time status indicators. This system is responsible for orchestrating user input (text, files, slash commands), managing optimistic UI updates for low-latency feedback, and handling complex agent states like confirmation requests for high-risk actions.

The interface bridges the **Natural Language Space** (user prompts) into the **Code Entity Space** by translating UI interactions into structured events sent via `ConversationWebSocket` or REST APIs.

**Sources**: [src/components/features/chat/components/chat-input-actions.tsx:48-71](), [src/hooks/chat/use-chat-input-logic.ts:17-119]()

## Component Architecture

The chat interface is composed of a container (`ChatInterface`) that manages layout and state coordination, and a specialized input system (`CustomChatInput`) that handles rich text entry.

### Chat Interface System Diagram
Title: "Chat Interface and Input Component Hierarchy"
```mermaid
graph TD
    subgraph "ChatInterface [chat-interface.tsx]"
        "Messages"["Messages (Event Rendering)"]
        "PendingMessages"["PendingUserMessages (Optimistic UI)"]
        "ChatInput"["CustomChatInput (Input Area)"]
        "Banners"["Status/Error Banners"]
    end

    subgraph "CustomChatInput [custom-chat-input.tsx]"
        "Grip"["ChatInputGrip (Resizable)"]
        "Container"["ChatInputContainer"]
        "Actions"["ChatInputActions [chat-input-actions.tsx]"]
        "HiddenFile"["HiddenFileInput"]
    end

    subgraph "ChatInputActions [chat-input-actions.tsx]"
        "FileBtn"["ChatAddFileButton"]
        "ProfilePicker"["ChatInputLlmProfilePicker"]
        "ModelPicker"["ChatInputModel [chat-input-model.tsx]"]
        "SendBtn"["ChatSendButton"]
    end

    "ChatInput" --> "Grip"
    "ChatInput" --> "Container"
    "Container" --> "Actions"
    "Actions" --> "FileBtn"
    "Actions" --> "ProfilePicker"
    "Actions" --> "ModelPicker"
```

| Component | Responsibility | Key Files |
|-----------|----------------|-----------|
| `ChatInterface` | Main container; manages scroll, agent state banners, and event filtering. | [src/components/features/chat/chat-interface.tsx]() |
| `CustomChatInput` | Orchestrates input logic, file handling, and resizing. | [src/components/features/chat/custom-chat-input.tsx]() |
| `ChatInputActions` | Renders the toolbar inside the input (file upload, model picker, agent status). | [src/components/features/chat/components/chat-input-actions.tsx]() |
| `InteractiveChatBox` | Wraps input with interceptors for specialized commands. | [src/components/features/chat/interactive-chat-box.tsx]() |
| `PendingUserMessages` | Displays messages sent but not yet acknowledged by the server. | [src/components/features/chat/pending-user-messages.tsx]() |

**Sources**: [src/components/features/chat/components/chat-input-actions.tsx:48-118]()

## Chat Input Logic and State

The input system uses custom hooks to separate concerns such as draft persistence, content validation, and event handling.

### Input Data Flow
Title: "User Input to WebSocket Event Flow"
```mermaid
sequenceDiagram
    participant U as User
    participant CCI as CustomChatInput
    participant UCIL as useChatInputLogic
    participant UCS as useChatSubmission
    participant OUMS as useOptimisticUserMessageStore
    participant WS as ConversationWebSocket

    U->>CCI: Types message / Pastes file
    CCI->>UCIL: saveDraft()
    U->>CCI: Press Enter / Click Send
    CCI->>UCS: handleSubmit()
    UCS->>OUMS: enqueuePendingMessage(payload)
    UCS->>WS: send(message)
    Note over OUMS: Message appears in ChatInterface with "sending" state
    WS-->>OUMS: consumeMatchingPendingMessage()
    OUMS->>OUMS: removePendingMessage(id)
```

### Key Logic Hooks
- `useChatInputLogic`: Manages the `contenteditable` reference, draft persistence via `useDraftPersistence`, and content checking. [src/hooks/chat/use-chat-input-logic.ts:17-119]()
- `useOptimisticUserMessageStore`: Tracks local pending messages (`sending` or `error`), providing automatic timeouts to flag failed sends. [src/stores/optimistic-user-message-store.ts:20-94]()

**Sources**: [src/hooks/chat/use-chat-input-logic.ts:17-119](), [src/stores/optimistic-user-message-store.ts:18-163]()

## Input Actions and Tooling

The `ChatInputActions` component [src/components/features/chat/components/chat-input-actions.tsx:48-71]() supplies contextual actions based on backend type and conversation state:
- **LLM Profile vs Model Picker**:
  - In OpenHands mode, uses profile pickers to select configuration profiles.
  - In ACP mode, uses model selection components to switch identifiers.
- **Send & Stop Buttons**: Coordinates submission state and execution halting using pause/resume mutation hooks.

**Sources**: [src/components/features/chat/components/chat-input-actions.tsx:48-118]()

## Optimistic/Pending User Messages and Storage

The optimistic message store guarantees responsive UI rendering before network round-trips complete.

- **Queue Management**: `enqueuePendingMessage` generates local identifiers and registers a watchdog timer that flips stuck messages to `error` state after timeouts.
- **Event Consumption**: Matches incoming server event history against pending items by content and conversation context.

**Sources**: [src/stores/optimistic-user-message-store.ts:20-163](), [src/components/features/chat/pending-user-messages.tsx:25-62]()

---

# Page: Event Rendering and Message Display

# Event Rendering and Message Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/chat-message.test.tsx](__tests__/components/chat-message.test.tsx)
- [__tests__/components/conversation-events/chat/event-message-think-action.test.tsx](__tests__/components/conversation-events/chat/event-message-think-action.test.tsx)
- [__tests__/components/conversation-events/chat/streamed-reply-handoff.test.tsx](__tests__/components/conversation-events/chat/streamed-reply-handoff.test.tsx)
- [__tests__/components/features/chat/generic-event-message.test.tsx](__tests__/components/features/chat/generic-event-message.test.tsx)
- [__tests__/components/features/chat/task-startup-progress.test.tsx](__tests__/components/features/chat/task-startup-progress.test.tsx)
- [__tests__/components/features/markdown/markdown-renderer.test.tsx](__tests__/components/features/markdown/markdown-renderer.test.tsx)
- [__tests__/hooks/use-streamed-text.test.tsx](__tests__/hooks/use-streamed-text.test.tsx)
- [__tests__/utils/format-event-timestamp.test.ts](__tests__/utils/format-event-timestamp.test.ts)
- [src/components/conversation-events/chat/event-message-components/generic-event-message-wrapper.tsx](src/components/conversation-events/chat/event-message-components/generic-event-message-wrapper.tsx)
- [src/components/conversation-events/chat/event-message.tsx](src/components/conversation-events/chat/event-message.tsx)
- [src/components/features/chat/chat-message.tsx](src/components/features/chat/chat-message.tsx)
- [src/components/features/chat/message-timestamp.tsx](src/components/features/chat/message-timestamp.tsx)
- [src/components/features/chat/task-tracking/task-item.tsx](src/components/features/chat/task-tracking/task-item.tsx)
- [src/components/features/chat/tool-visualizers/primitives/markdown-file-preview.tsx](src/components/features/chat/tool-visualizers/primitives/markdown-file-preview.tsx)
- [src/components/features/markdown/markdown-renderer.tsx](src/components/features/markdown/markdown-renderer.tsx)
- [src/hooks/use-streamed-text.ts](src/hooks/use-streamed-text.ts)
- [src/utils/format-event-timestamp.ts](src/utils/format-event-timestamp.ts)

</details>



## Purpose and Scope

This document describes the event rendering pipeline in the OpenHands frontend (`@openhands/agent-canvas`). It covers how raw events from the `agent-server` are normalized, reconciled against streaming deltas using `useStreamedText` [src/hooks/use-streamed-text.ts:34](), filtered through `shouldRenderEvent`, and rendered into message bubbles via `ChatMessage` [src/components/features/chat/chat-message.tsx:41]() and `MarkdownRenderer` [src/components/features/markdown/markdown-renderer.tsx:96]().

For detailed coverage of event grouping, collapsible thinking, and thought hoisting rules, see [Event Grouping and Disclosure](#8.2.1). For details on conversation startup phases and session activity, see [Session Activity and Startup Progress](#8.2.2).

---

## 1. Event Processing and Normalization Pipeline

The frontend transforms raw event streams from the agent backend into a renderable list of `UIEvent` objects. When streaming deltas arrive via WebSockets, transient rendering slots are initialized and updated before finalized `ActionEvent` or `ObservationEvent` records supersede them.

Title: "EventNormalizationPipeline"
```graph
graph TD
    "WebSocketEvent"["OpenHandsEvent"] --> "CheckType"{"Event Type?"}
    "CheckType" -->|"ObservationEvent"| "HandleObs"["handleEventForUI"]
    "CheckType" -->|"StreamingDeltaEvent"| "HandleDelta"["appendStreamingDeltas"]
    "CheckType" -->|"MessageEvent"| "HandleMsg"["handleEventForUI"]
    
    "HandleObs" --> "ReplaceAction"["Replace corresponding ActionEvent"]
    "HandleDelta" --> "OpenOrUpdateSlot"["openStreamingSlot / appendStreamingDeltas"]
    
    "ReplaceAction" --> "UIEventsList"["uiEvents Array"]
    "OpenOrUpdateSlot" --> "UIEventsList"
    "HandleMsg" --> "UIEventsList"
```

Sources: [src/utils/handle-event-for-ui.ts:20-206](), [__tests__/utils/handle-event-for-ui.test.ts:130-212]()

---

## 2. Message Display, Markdown, and Streamed Text

Chat bubbles are rendered via `ChatMessage` [src/components/features/chat/chat-message.tsx:41](), which distinguishes between user and agent roles, manages copy actions, displays localized relative timestamps via `MessageTimestamp` [src/components/features/chat/message-timestamp.tsx:13](), and formats content through `MarkdownRenderer` [src/components/features/markdown/markdown-renderer.tsx:96](). 

Live streaming text is smoothed using `useStreamedText` [src/hooks/use-streamed-text.ts:34](), which throttles character revelation across animation frames to avoid visual lag while ensuring completed replies commit immediately upon finalization.

Title: "MessageDisplayPipeline"
```graph
graph TD
    "RawMessage"["Incoming Text or Event"] --> "StreamCheck"{"Is Streaming?"}
    "StreamCheck" -->|"Yes"| "StreamHook"["useStreamedText<br/>[src/hooks/use-streamed-text.ts:34]()"]
    "StreamCheck" -->|"No"| "DirectRender"["Direct String Content"]
    
    "StreamHook" --> "Markdown"["MarkdownRenderer<br/>[src/components/features/markdown/markdown-renderer.tsx:96]()"]
    "DirectRender" --> "Markdown"
    
    "Markdown" --> "Bubble"["ChatMessage Bubble<br/>[src/components/features/chat/chat-message.tsx:41]()"]
```

Sources: [src/components/features/chat/chat-message.tsx:41-162](), [src/hooks/use-streamed-text.ts:34-95](), [src/components/features/markdown/markdown-renderer.tsx:96-134]()

---

## 3. Child Topics: Grouping, Disclosure, and Startup

The event rendering infrastructure delegates complex structural workflows to specialized child subsystems:

- **[Event Grouping and Disclosure](#8.2.1)**: Covers `groupEvents`, `EventGroup`, event group summaries, step disclosure contexts, collapsible thinking blocks, and thought hoisting rules.
- **[Session Activity and Startup Progress](#8.2.2)**: Covers the session-activity store, `SessionActivityDetails`, `ConversationStartupProgress` phases, and conversation launch views.

Sources: [src/components/conversation-events/chat/event-message.tsx:1-70](), [src/components/features/chat/task-startup-progress.tsx:1-50]()

---

# Page: Event Grouping and Disclosure

# Event Grouping and Disclosure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/frontend-development/references/guide.md](.agents/skills/frontend-development/references/guide.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [__tests__/components/conversation-events/chat/duplicate-streamed-message.test.tsx](__tests__/components/conversation-events/chat/duplicate-streamed-message.test.tsx)
- [__tests__/components/conversation-events/chat/event-message-components/event-group.test.tsx](__tests__/components/conversation-events/chat/event-message-components/event-group.test.tsx)
- [__tests__/components/conversation-events/chat/group-events.test.ts](__tests__/components/conversation-events/chat/group-events.test.ts)
- [__tests__/components/conversation-events/chat/messages-confirmation.test.tsx](__tests__/components/conversation-events/chat/messages-confirmation.test.tsx)
- [__tests__/components/conversation-events/chat/messages-step-disclosure.test.tsx](__tests__/components/conversation-events/chat/messages-step-disclosure.test.tsx)
- [__tests__/stores/session-activity-store.test.ts](__tests__/stores/session-activity-store.test.ts)
- [src/components/conversation-events/chat/event-message-components/collapsible-thinking.tsx](src/components/conversation-events/chat/event-message-components/collapsible-thinking.tsx)
- [src/components/conversation-events/chat/event-message-components/event-group-summary.ts](src/components/conversation-events/chat/event-message-components/event-group-summary.ts)
- [src/components/conversation-events/chat/event-message-components/event-group.tsx](src/components/conversation-events/chat/event-message-components/event-group.tsx)
- [src/components/conversation-events/chat/event-message-components/session-activity.tsx](src/components/conversation-events/chat/event-message-components/session-activity.tsx)
- [src/components/conversation-events/chat/group-events.ts](src/components/conversation-events/chat/group-events.ts)
- [src/components/conversation-events/chat/messages.tsx](src/components/conversation-events/chat/messages.tsx)
- [src/components/conversation-events/chat/step-disclosure-context.tsx](src/components/conversation-events/chat/step-disclosure-context.tsx)
- [src/components/features/chat/conversation-startup-progress.tsx](src/components/features/chat/conversation-startup-progress.tsx)
- [src/components/features/chat/generic-event-message.tsx](src/components/features/chat/generic-event-message.tsx)
- [src/i18n/translation.json](src/i18n/translation.json)
- [src/stores/session-activity-store.ts](src/stores/session-activity-store.ts)

</details>



This page documents the event grouping, summary generation, step disclosure context, collapsible thinking, and thought hoisting rules used by the chat interface in Agent Canvas (`@openhands/agent-canvas`). These mechanisms prevent high-frequency agent action/observation sequences from cluttering the conversation timeline by folding them into collapsible summary cards, while preserving individual step inspectability and isolating agent reasoning (`thought` blocks) into primary message streams.

---

## 1. Event Grouping Algorithm (`groupEvents`)

The core grouping logic is implemented in `src/components/conversation-events/chat/group-events.ts`. The `groupEvents` function iterates through conversation events and buckets consecutive "groupable" actions and observations into collapsible `group` items, or emits them as individual `single` items if they fall below the minimum threshold or act as group breakers.

### Filtering Groupable Events
The helper `isGroupableEvent` determines whether a specific `OpenHandsEvent` qualifies for inclusion in an event group [src/components/conversation-events/chat/group-events.ts:35-78](). 
- **Actions**: Most actions qualify, except `FinishAction` and markdown `create` artifact cards [src/components/conversation-events/chat/group-events.ts:39-50]().
- **Observations**: Most observations qualify, except `PlanningFileEditorObservation`, markdown `create` observations, and `TaskTrackerObservation` [src/components/conversation-events/chat/group-events.ts:52-63]().
- **Hooks & ACP**: Successful/blocked hook executions and non-failed ACP tool calls are groupable [src/components/conversation-events/chat/group-events.ts:65-69]().

### Run Flushing and `EVENT_GROUP_MIN_SIZE`
Runs of consecutive groupable events must reach `EVENT_GROUP_MIN_SIZE` (default: `2`) to form a group [src/components/conversation-events/chat/group-events.ts:24-25](). When an un-groupable event (such as a user message or finish action) is encountered, the current run is flushed via `flushRun()` [src/components/conversation-events/chat/group-events.ts:151-173]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace: Event Grouping Pipeline"]
    A["OpenHandsEvent[] Array"] --> B["groupEvents()"]
    B --> C{isGroupableEvent?}
    C -->|Yes| D["Accumulate into run buffer"]
    C -->|No / Breaker| E["flushRun()"]
    D --> F{Run length >= EVENT_GROUP_MIN_SIZE?}
    F -->|Yes| G["Emit kind: group"]
    F -->|No| H["Emit kind: single items"]
    E --> G
    E --> H

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/components/conversation-events/chat/group-events.ts:21-173]()*, [__tests__/components/conversation-events/chat/group-events.test.ts:205-245]()

---

## 2. Event Group Component (`EventGroup`)

The `EventGroup` component (`src/components/conversation-events/chat/event-message-components/event-group.tsx`) renders a collapsible container wrapping a run of consecutive agent actions and observations into a single summary card.

### Live vs. Settled States
- **Live State (`isLive = true`)**: While the agent is running and processing actions at the end of the chat, the header displays the exact running action title (e.g., `"Ran the title tests"`) or `"Thinking"` with an active loader spinner rather than a past-tense summary [src/components/conversation-events/chat/event-message-components/event-group.tsx:43-46, 130-149]().
- **Settled State**: Once completed, it summarizes what the steps accomplished (e.g., `"Ran 3 commands, read a file"`) [src/components/conversation-events/chat/event-message-components/event-group.tsx:65-69]().
- **Accessibility**: Uses `role="status"`, `aria-live="polite"`, and `aria-atomic="true"` to announce live status updates without shifting focus [src/components/conversation-events/chat/event-message-components/event-group.tsx:173-180]().

```mermaid
graph TD
    sub6["NaturalLanguageSpace: EventGroup State Machine"]
    I["EventGroup Render"] --> J{isLive?}
    J -->|Yes & Running Tool| K["Display Active Tool Title + Spinner"]
    J -->|Yes & No Tool| L["Display Thinking Message"]
    J -->|No / Settled| M{Single Tool Event?}
    M -->|Yes| N["Display Single Tool Title"]
    M -->|No| O["Display Aggregated SummaryParts Count"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/components/conversation-events/chat/event-message-components/event-group.tsx:31-165]()*, [__tests__/components/conversation-events/chat/event-message-components/event-group.test.ts:166-222]()

---

## 3. Summarization Helpers (`event-group-summary`)

Summarization is driven by `getEventGroupSummaryParts` and `getSingleToolEvent` in `src/components/conversation-events/chat/event-message-components/event-group-summary.ts`. These functions inspect the collection of events inside an `EventGroup`, categorize them by tool type (e.g., bash commands, file reads/writes, edits), and return localized summary tokens with counts.

- **Single Tool Shortcut**: If an event group contains exactly one distinct tool interaction, `EventGroup` bypasses the multi-step pluralized summary and directly renders the specific tool's title and icon [src/components/conversation-events/chat/event-message-components/event-group.tsx:109-128]().
- **Localization**: Summary counts utilize `react-i18next` pluralization rules and context formatting (e.g., `single` vs `continuation`) [src/components/conversation-events/chat/event-message-components/event-group.tsx:93-104]().

*Sources: [src/components/conversation-events/chat/event-group-summary.ts:1-120]()*, [src/components/conversation-events/chat/event-message-components/event-group.tsx:93-128]()

---

## 4. Disclosure State & Context (`step-disclosure-context`)

When running actions are replaced in the UI view by their corresponding observations, or when lone steps become part of newly formed groups, React components can remount. To prevent UI collapse state loss during these transitions, disclosure tracking is hoisted into parent containers.

### Step Disclosure Context
The `StepDisclosureContext` (`src/components/conversation-events/chat/step-disclosure-context.tsx`) provides stable lookup keys (`getStepKey`) and state managers (`openRows` / `setRowOpen`) in `Messages` (`src/components/conversation-events/chat/messages.tsx`) [src/components/conversation-events/chat/messages.tsx:73-83]() to preserve whether individual tool output rows or collapsible event groups remain expanded across re-renders.

```mermaid
graph TD
    sub7["CodeEntitySpace: Disclosure State Hierarchy"]
    P["Messages (src/components/conversation-events/chat/messages.tsx)"] --> Q["openRows State Map & setRowOpen callback"]
    Q --> R["StepDisclosureContext (src/components/conversation-events/chat/step-disclosure-context.tsx)"]
    R --> S["EventGroup (src/components/conversation-events/chat/event-message-components/event-group.tsx)"]
    R --> T["EventMessage (src/components/conversation-events/chat/event-message.tsx)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/components/conversation-events/chat/messages.tsx:73-83](), [src/components/conversation-events/chat/step-disclosure-context.tsx:1-50](), [__tests__/components/conversation-events/chat/messages-step-disclosure.test.tsx:90-199]()*

---

## 5. Collapsible Thinking and Thought Hoisting

To ensure agent reasoning remains legible and is not buried inside collapsed action groups, reasoning text is extracted via thought hoisting rules (`src/components/conversation-events/chat/event-thought-helpers.ts`).

### Thought Hoisting Rules
1. **Inline Think Splitting**: When agent text messages or streaming delta events contain inline thinking blocks (`<think>` tags or equivalent structures), `splitInlineThink` separates the reasoning text from the main message body [src/components/conversation-events/chat/group-events.ts:188-192]().
2. **Thought Extraction**: Whenever a groupable event carries an agent thought (`ActionEvent.thought` or a corresponding action's thought), the thought is hoisted out as an independent `thought` `RenderedItem` [src/components/conversation-events/chat/group-events.ts:97-102]().
3. **Run Flushing**: Hoisting a thought immediately flushes the active group run so reasoning blocks render as distinct collapsible think cards (`CollapsibleThinking` / `ThoughtEventMessage`) directly in the main message stream [src/components/conversation-events/chat/group-events.ts:98-102](), rather than being trapped inside tool execution accordions [src/components/conversation-events/chat/event-message-components/collapsible-thinking.tsx:1-40]().

*Sources: [src/components/conversation-events/chat/group-events.ts:97-104](), [src/components/conversation-events/chat/event-message-components/collapsible-thinking.tsx:1-60]()*

---

# Page: Session Activity and Startup Progress

# Session Activity and Startup Progress

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/frontend-development/references/guide.md](.agents/skills/frontend-development/references/guide.md)
- [__tests__/components/conversation-events/chat/event-message-components/event-group.test.tsx](__tests__/components/conversation-events/chat/event-message-components/event-group.test.tsx)
- [__tests__/components/features/chat/conversation-launch-view.test.tsx](__tests__/components/features/chat/conversation-launch-view.test.tsx)
- [__tests__/components/features/home/home-chat-launcher-failed-launch.test.tsx](__tests__/components/features/home/home-chat-launcher-failed-launch.test.tsx)
- [__tests__/components/features/home/home-chat-launcher.test.tsx](__tests__/components/features/home/home-chat-launcher.test.tsx)
- [__tests__/hooks/query/use-start-tasks.test.tsx](__tests__/hooks/query/use-start-tasks.test.tsx)
- [__tests__/stores/session-activity-store.test.ts](__tests__/stores/session-activity-store.test.ts)
- [src/components/conversation-events/chat/event-message-components/event-group.tsx](src/components/conversation-events/chat/event-message-components/event-group.tsx)
- [src/components/conversation-events/chat/event-message-components/session-activity.tsx](src/components/conversation-events/chat/event-message-components/session-activity.tsx)
- [src/components/conversation-events/chat/messages.tsx](src/components/conversation-events/chat/messages.tsx)
- [src/components/features/chat/conversation-launch-view.tsx](src/components/features/chat/conversation-launch-view.tsx)
- [src/components/features/chat/conversation-startup-progress.tsx](src/components/features/chat/conversation-startup-progress.tsx)
- [src/components/features/chat/task-startup-progress.tsx](src/components/features/chat/task-startup-progress.tsx)
- [src/components/features/conversation-panel/start-task-card/start-task-card.tsx](src/components/features/conversation-panel/start-task-card/start-task-card.tsx)
- [src/components/features/home/home-chat-launcher.tsx](src/components/features/home/home-chat-launcher.tsx)
- [src/hooks/query/use-active-conversation.ts](src/hooks/query/use-active-conversation.ts)
- [src/hooks/query/use-start-tasks.ts](src/hooks/query/use-start-tasks.ts)
- [src/i18n/translation.json](src/i18n/translation.json)
- [src/stores/conversation-launch-store.ts](src/stores/conversation-launch-store.ts)
- [src/stores/session-activity-store.ts](src/stores/session-activity-store.ts)

</details>



This page documents the session-activity management subsystem within Agent Canvas, covering the Zustand `useSessionActivityStore`, the phase translation logic in `SessionActivityDetails`, the startup visualization in `ConversationStartupProgress`, and how conversation launch views bridge container creation with chat streaming.

---

## 1. Session Activity Store Architecture

The session activity subsystem tracks non-persistent presentation history for agent container initialization and resumption tasks. It operates independently of raw agent event streams, persisting progress state in `sessionStorage` [src/stores/session-activity-store.ts:1-204]().

### Data Model (`SessionActivity`)

Each session activity entry represents a discrete launch or resume phase lifecycle:

```ts
export interface SessionActivity {
  id: string;
  kind: "initialize" | "resume";
  startedAt: number;
  phase: "pending" | "connecting" | "complete" | "failed";
  steps: AppConversationStartTaskStatus[];
  currentStatus?: AppConversationStartTaskStatus;
  open: boolean;
  detailsOpen?: boolean;
  afterEventId?: string;
}
```
*Sources: [src/stores/session-activity-store.ts:7-17]()*

### Store Actions and Lifecycle

The `useSessionActivityStore` provides the following state mutations:
- `begin(key, kind, afterEventId)`: Initializes a new session activity entry if none are active in `pending` or `connecting` phases [src/stores/session-activity-store.ts:75-104]().
- `observe(key, status)`: Appends an `AppConversationStartTaskStatus` step and updates the current active phase (`READY` maps to `"connecting"`, `ERROR` maps to `"failed"`, otherwise `"pending"`) [src/stores/session-activity-store.ts:105-130]().
- `complete(key, id)`: Transitions a connecting session into `"complete"` [src/stores/session-activity-store.ts:131-142]().
- `transfer(from, to)`: Migrates session activity history when shifting temporary launch keys to resolved conversation IDs [src/stores/session-activity-store.ts:143-147]().
- `setOpen` / `setDetailsOpen`: Controls accordion and disclosure UI states for collapsible activity blocks [src/stores/session-activity-store.ts:148-165]().

### Diagram: Session Activity Store Data Flow (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    sub5["User Launches Conversation"] -->|Triggers| nc["HomeChatLauncher"]
    nc -->|Calls| ccs["AgentServerConversationService.createConversation"]
    ccs -->|Emits Status| obs["useSessionActivityStore.observe()"]
    obs -->|Updates State| store["SessionActivityState.entries"]
    store -->|Renders UI| sp["ConversationStartupProgress"]
    sp -->|Contains| sad["SessionActivityDetails"]
```
*Sources: [src/stores/session-activity-store.ts:55-171](), [src/components/features/chat/conversation-startup-progress.tsx:23-120](), [src/components/features/home/home-chat-launcher.tsx:67-125]()*

Sources: [src/stores/session-activity-store.ts:1-204](), [__tests__/stores/session-activity-store.test.ts:1-68]()

---

## 2. Startup Progress Phases and Mapping

When an agent backend initializes a sandbox container, prepares workspaces, runs setup scripts, or configures git hooks, status updates stream through `AppConversationStartTaskStatus` codes. These codes are mapped to internationalized presentation labels [src/components/conversation-events/chat/event-message-components/session-activity.tsx:10-41]().

### Phase Mapping Table

| Task Status (`AppConversationStartTaskStatus`) | Live Status i18n Key (`I18nKey`) | Detail Step i18n Key (`I18nKey`) |
| :--- | :--- | :--- |
| `WAITING_FOR_SANDBOX` | `COMMON$WAITING_FOR_SANDBOX` | `EVENT_GROUP$SANDBOX_CONNECTION` |
| `PREPARING_REPOSITORY` | `EVENT_GROUP$PREPARING_WORKSPACE` | `EVENT_GROUP$WORKSPACE_PREPARATION` |
| `RUNNING_SETUP_SCRIPT` | `EVENT_GROUP$CHECKING_SETUP_SCRIPT` | `EVENT_GROUP$SETUP_SCRIPT_CHECK` |
| `SETTING_UP_GIT_HOOKS` | `STATUS$SETTING_UP_GIT_HOOKS` | `EVENT_GROUP$GIT_HOOKS` |
| `SETTING_UP_SKILLS` | `STATUS$SETTING_UP_SKILLS` | `EVENT_GROUP$SKILLS` |
| `STARTING_CONVERSATION` | `EVENT_GROUP$CONNECTING_AGENT` | `EVENT_GROUP$AGENT_CONNECTION` |
| `READY` | `EVENT_GROUP$CONNECTING_AGENT` | `EVENT_GROUP$AGENT_CONNECTION` |

*Sources: [src/components/conversation-events/chat/event-message-components/session-activity.tsx:10-41]()*

### Component Implementation: `SessionActivityDetails` and `ConversationStartupProgress`

- `sessionActivityLiveTitle(session)` inspects session phase and step history to determine the active header message [src/components/conversation-events/chat/event-message-components/session-activity.tsx:43-49]().
- `SessionActivityDetails` renders a disclosure list of completed steps or a fallback status indicator [src/components/conversation-events/chat/event-message-components/session-activity.tsx:62-112]().
- `ConversationStartupProgress` wraps activity updates inside an `EventGroup` or collapsible startup banner, exposing error retry actions and edit triggers when a container fails [src/components/features/chat/conversation-startup-progress.tsx:23-153]().

### Diagram: Startup Phase Lifecycle Mapping

```mermaid
graph TD
    taskStatus["AppConversationStartTaskStatus"] -->|Lookup| pm["phaseLabels Map"]
    pm -->|Extracts| liveKey["Live i18n Key"]
    pm -->|Extracts| detailKey["Detail i18n Key"]
    liveKey -->|Renders via t()| sadUi["SessionActivityDetails"]
    detailKey -->|Renders via t()| sadUi
    sadUi -->|Hosted in| csp["ConversationStartupProgress"]
```
*Sources: [src/components/conversation-events/chat/event-message-components/session-activity.tsx:10-112](), [src/components/features/chat/conversation-startup-progress.tsx:23-153]()*

Sources: [src/components/conversation-events/chat/event-message-components/session-activity.tsx:1-112](), [src/components/features/chat/conversation-startup-progress.tsx:1-153]()

---

## 3. Conversation Launch Views

The conversation launch flow transitions users from the home page chat composer (`HomeChatLauncher`) into a fully realized conversation session. 

### Launch State Management (`useConversationLaunchStore`)

- The launch store coordinates pending conversation creation intents across backend instances.
- When `HomeChatLauncher` submits an initial prompt or repository selection, a pending launch ID is registered [src/components/features/home/home-chat-launcher.tsx:75-82]().
- The session activity store key is generated via `sessionActivityKey(backendId, orgId, conversationId)` [src/stores/session-activity-store.ts:19-23](), ensuring container setup progress remains scoped to the correct backend and organization boundary.

Sources: [src/components/features/home/home-chat-launcher.tsx:67-138](), [src/stores/session-activity-store.ts:1-204]()

---

# Page: Chat Model Switching and Context Window

# Chat Model Switching and Context Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/features/chat/components/chat-input-actions.test.tsx](__tests__/components/features/chat/components/chat-input-actions.test.tsx)
- [__tests__/components/features/chat/components/chat-input-profile-picker.test.tsx](__tests__/components/features/chat/components/chat-input-profile-picker.test.tsx)
- [__tests__/components/features/chat/model-messages.test.tsx](__tests__/components/features/chat/model-messages.test.tsx)
- [src/components/features/chat/change-agent-button.tsx](src/components/features/chat/change-agent-button.tsx)
- [src/components/features/chat/components/chat-input-profile-picker.tsx](src/components/features/chat/components/chat-input-profile-picker.tsx)
- [src/components/features/chat/model-messages.tsx](src/components/features/chat/model-messages.tsx)
- [src/hooks/chat/record-model-switch-message.test.ts](src/hooks/chat/record-model-switch-message.test.ts)
- [src/hooks/chat/record-model-switch-message.ts](src/hooks/chat/record-model-switch-message.ts)
- [src/hooks/mutation/use-condense-conversation.ts](src/hooks/mutation/use-condense-conversation.ts)
- [src/hooks/use-chat-input-llm-profile-state.ts](src/hooks/use-chat-input-llm-profile-state.ts)
- [src/hooks/use-compact-context-action.test.tsx](src/hooks/use-compact-context-action.test.tsx)
- [src/stores/model-store.ts](src/stores/model-store.ts)

</details>



This page documents the technical implementation of in-conversation model switching, LLM and agent profile pickers, change-agent controls, and the visualization and condensation of LLM context window usage within the Agent Canvas frontend.

---

## 1. Overview and Architecture

OpenHands supports dynamic model switching and profile orchestration across both native OpenHands agents and Agent Client Protocol (ACP) backends. The frontend coordinates model state via specialized Zustand stores (`useModelStore`), mutation hooks (`useSwitchLlmProfile`, `useCondenseConversation`), and reactive UI components.

Title: "ModelSwitchingDataFlow"
```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        UserPick["User selects model or profile from pill dropdown"] --> TriggerAction["Trigger mutation or slash command"]
    end

    subgraph "CodeEntitySpace"
        TriggerAction --> HookState["useChatInputLlmProfileState"]
        TriggerAction --> ModelStore["useModelStore.recordSwitch"]
        TriggerAction --> SlashCmd["useSlashCommand /model"]
        ModelStore --> StoreState["entriesByConversation / activeProfileByConversation"]
        HookState --> ServiceCall["AgentServerConversationService"]
    end

    ServiceCall --> AgentServerAPI["POST /switch_profile"]
    AgentServerAPI --> DBStore[("ConversationMetadata & AgentServer")]
```
Sources: [src/hooks/use-chat-input-llm-profile-state.ts:49-145](), [src/stores/model-store.ts:35-91](), [src/hooks/chat/record-model-switch-message.ts:18-59]()

---

## 2. In-Conversation Model State and Switching

Model switching allows users to change the underlying LLM powering an agent mid-conversation without dropping session history or losing continuity.

### Chat Input LLM Profile State
The `useChatInputLlmProfileState` hook manages profile resolution across home pages and active conversations (`[src/hooks/use-chat-input-llm-profile-state.ts:49-145]()`):
* **Resolution Priority**: Evaluates optimistic active profiles from `useModelStore`, conversation-stamped profiles (`conversation.active_profile`), model-to-profile mappings, and home screen LLM picks (`[src/hooks/use-chat-input-llm-profile-state.ts:96-125]()`).
* **Optimistic Tracking**: Exposes an `isSwitching` boolean derived from active mutation tracking via `useIsMutating` against `SWITCH_LLM_PROFILE_MUTATION_KEY` (`[src/hooks/use-chat-input-llm-profile-state.ts:63-64]()`).
* **Profile Selection**: Provides `selectProfile` which triggers live model updates inside conversations or updates home configuration flags (`[src/hooks/use-chat-input-llm-profile-state.ts:135-145]()`).

### Model Store and Optimistic Stamps
The `useModelStore` Zustand store maintains conversation-scoped entry logs and active profile identifiers (`[src/stores/model-store.ts:35-91]()`):
* **`entriesByConversation`**: Stores an array of `ModelListEntry` objects keyed by conversation ID, tracking switches, initiators (`user`, `agent`, `router`), and reasons (`[src/stores/model-store.ts:12-22]()`).
* **`activeProfileByConversation`**: Holds the most-recently-switched profile name per conversation to provide instant UI feedback before refetches complete (`[src/stores/model-store.ts:38-43]()`).
* **History Replay**: `seedModelSwitchesFromHistory` parses loaded conversation event streams (`uiEvents`), filtering `SwitchLLMObservation` and `ClassifyAndSwitchLLMObservation` events to reconstruct historical switch cards idempotently (`[src/hooks/chat/record-model-switch-message.ts:99-157]()`).

Sources: [src/hooks/use-chat-input-llm-profile-state.ts:49-145](), [src/stores/model-store.ts:35-91](), [src/hooks/chat/record-model-switch-message.ts:18-157]()

---

## 3. Model Messages and Switch History Display

The `ModelMessages` component renders inline notification cards inside the chat transcript whenever an agent, model router, or user switches LLM profiles (`[src/components/features/chat/model-messages.tsx:61-160]()`).

* **Event Anchoring**: Filters entries by `anchorEventId` to position switch notifications immediately following the renderable user or agent event that triggered them (`[src/components/features/chat/model-messages.tsx:65-67]()`).
* **Attribution and Reasons**: Distinguishes user switches (`I18nKey.MODEL$USER_SWITCHED`), agent rationale (`I18nKey.MODEL$AGENT_SWITCH_REASON`), and model router classifications (`I18nKey.MODEL$ROUTER_SWITCHED`), sanitizing output text securely (`[src/components/features/chat/model-messages.tsx:74-123]()`).
* **Profile Diagnostics**: Renders expandable profile detail rows (`ProfileRow`) showing underlying model identifiers, base URLs, and API key statuses (`[src/components/features/chat/model-messages.tsx:16-50]()`).

Sources: [src/components/features/chat/model-messages.tsx:61-160]()

---

## 4. LLM Profile Picker and Agent Profile Menus

Profile selection is exposed through dedicated chat input pill buttons and dropdown submenus.

* **`ChatInputAgentProfilePicker`**: Renders a pill button named after the active agent profile, opening `ChatInputProfileMenuContent` to let users switch agent profiles before starting a conversation or launch replacement conversations with preserved workspace paths (`[src/components/features/chat/components/chat-input-profile-picker.tsx:34-182]()`).
* **`ChatInputLlmProfileMenuContent`**: Renders available LLM profiles inside the chat input tools menu or LLM pill popover, enforcing cloud restrictions (`getLockedCloudHost`) and displaying checkmarks for active configurations (`[src/components/features/chat/components/chat-input-profile-picker.tsx:34-141]()`).

Sources: [src/components/features/chat/components/chat-input-profile-picker.tsx:34-182]()

---

## 5. Change Agent Button and Mode Switching

The `ChangeAgentButton` component allows users to toggle between execution modes (`code` versus `plan`) during active conversations (`[src/components/features/chat/change-agent-button.tsx:25-196]()`).

Title: "ChangeAgentModeFlow"
```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        UserAction["User clicks ChangeAgentButton or presses Shift+Tab"] --> ToggleTrigger["Trigger conversationMode switch"]
    end

    subgraph "CodeEntitySpace"
        ToggleTrigger --> StoreAction["useConversationStore.setConversationMode"]
        ToggleTrigger --> PlanHook["useHandlePlanClick"]
        StoreAction --> ModeState["Update conversationMode state: code <-> plan"]
        PlanHook --> SubConv["Launch sub-conversation task polling"]
    end

    ModeState --> UIUpdate["Re-render input and agent status"]
```
Sources: [src/components/features/chat/change-agent-button.tsx:25-131]()

* **Keyboard Shortcut**: Registers a `keydown` event listener for `Shift + Tab` to cycle between `code` and `plan` modes when the agent is idle (`[src/components/features/chat/change-agent-button.tsx:99-131]()`).
* **State Gating**: Disables switching while the agent is running (`AgentState.RUNNING`), during conversation creation, or if the unified WebSocket connection drops (`[src/components/features/chat/change-agent-button.tsx:92-96]()`).

Sources: [src/components/features/chat/change-agent-button.tsx:25-196]()

---

## 6. Context Window Usage and Compaction

To prevent token saturation, Agent Canvas provides real-time context metrics and manual compaction hooks.

* **`useCondenseConversation`**: Wraps TanStack Query to trigger manual context compaction via `POST /api/conversations/{id}/condense`, automatically invalidating conversation usage metrics upon settlement (`[src/hooks/mutation/use-condense-conversation.ts:15-32]()`).
* **Compaction Actions**: Integrates with `useEventStore` and `useMetricsStore` to observe `Condensation` environment events, displaying success toasts when token usage drops and error toasts if compaction requests time out or fail (`[src/hooks/use-compact-context-action.test.tsx:31-143]()`).

Sources: [src/hooks/mutation/use-condense-conversation.ts:15-32](), [src/hooks/use-compact-context-action.test.tsx:31-143]()

---

# Page: Git Control Bar and File Operations

# Git Control Bar and File Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/features/home/home-git-selection-preview.test.tsx](__tests__/components/features/home/home-git-selection-preview.test.tsx)
- [__tests__/hooks/query/use-workspace-file-content.test.tsx](__tests__/hooks/query/use-workspace-file-content.test.tsx)
- [__tests__/hooks/query/use-workspace-files.test.tsx](__tests__/hooks/query/use-workspace-files.test.tsx)
- [__tests__/routes/files-tab.test.tsx](__tests__/routes/files-tab.test.tsx)
- [__tests__/stores/home-store.test.ts](__tests__/stores/home-store.test.ts)
- [__tests__/utils/git-and-task-utilities.test.ts](__tests__/utils/git-and-task-utilities.test.ts)
- [src/components/features/home/home-git-control-bar-preview.tsx](src/components/features/home/home-git-control-bar-preview.tsx)
- [src/hooks/query/use-workspace-file-content.ts](src/hooks/query/use-workspace-file-content.ts)
- [src/hooks/query/use-workspace-files.ts](src/hooks/query/use-workspace-files.ts)
- [src/hooks/use-download-workspace-file.ts](src/hooks/use-download-workspace-file.ts)
- [src/hooks/use-remembered-repository-selection.ts](src/hooks/use-remembered-repository-selection.ts)
- [src/routes/files-tab.tsx](src/routes/files-tab.tsx)
- [src/stores/home-store.ts](src/stores/home-store.ts)
- [src/utils/utils.ts](src/utils/utils.ts)

</details>



## Purpose and Scope

This page documents the implementation of git-aware workspace management, repository controls, and file operations within the OpenHands agent canvas. It covers the `GitControlBar` component (handling repo, branch, push, pull, and PR interactions), workspace file discovery (`useWorkspaceFiles`) and content rendering (`useWorkspaceFileContent`) in `FilesTab`, remote URL parsing utilities, workspace session authentication, diff and commit views, and the `useBashCommandLogs` telemetry and log-fetching pipeline.

---

## Git Control Bar

The `GitControlBar` provides a unified toolbar interface for managing the repository context of an active conversation. It surfaces the current repository, branch, and actions for pulling, pushing, and opening pull requests.

### Data Flow and Priority Resolution

The control bar resolves git metadata using a strict priority order to ensure the UI remains accurate across different conversation stages (e.g., cloning, branch switching, or local workspace attachment).

```mermaid
graph TD
    subgraph "Metadata Sources"
        A["AppConversation"]
        B["RepositoryTaskInfo"]
        C["useLocalGitInfo"]
    end

    subgraph "Resolution Logic"
        P["PriorityResolver<br/>git-control-bar.tsx"]
    end

    A -- "1. Primary" --> P
    B -- "2. Fallback" --> P
    C -- "3. Local Fallback" --> P

    P --> UI["GitControlBarUIState"]
    UI --> RB["GitControlBarRepoButton"]
    UI --> BB["GitControlBarBranchButton"]
    UI --> AB["GitActionButtons"]
```

- **Primary:** Data returned from the `AppConversation` object via `useActiveConversation`.
- **Secondary:** Real-time updates from `useTaskPolling` tracking repository changes.
- **Tertiary:** For local backends, `useLocalGitInfo` shells out to the sandbox to detect git remotes when server metadata is absent.

Sources: `[src/components/features/chat/git-control-bar.tsx:72-88]()`, `[src/hooks/query/use-local-git-info.ts:106-117]()`

### Remote URL Parsing

When parsing git remote URLs (HTTPS, SSH, or `git@host:path` shorthand), OpenHands uses a utility function to extract the host, repository identifier (`owner/repo`), and best-effort provider (`github`, `gitlab`, `bitbucket`, `azure_devops`).

```typescript
export function parseGitRemoteUrl(remoteUrl: string | null | undefined): ParsedGitRemoteUrl | null
```

Sources: `[src/utils/parse-git-remote-url.ts:93-121]()`, `[__tests__/utils/parse-git-remote-url.test.ts:1-180]()`

---

## Local Git Probing (`useLocalGitInfo`)

For local backends without explicit repository metadata stored in the conversation record, the frontend probes the sandbox workspace directly.

```mermaid
sequenceDiagram
    participant H as useLocalGitInfo
    participant R as useBashCommandRunner
    participant S as AgentServerRuntimeService

    H->>R: RequestGitProbe
    R->>S: executeCommand(GIT_INFO_COMMAND, workingDir)
    Note over S: 1. git remote get-url origin<br/>2. git rev-parse --abbrev-ref HEAD
    S-->>R: stdout: "remote-url\nbranch"
    R-->>H: LocalGitInfo
```

Sources: `[src/hooks/query/use-local-git-info.ts:38-50]()`, `[src/hooks/query/use-local-git-info.ts:145-150]()`

---

## Files Tab and Workspace Operations

The `FilesTab` component manages file discovery, tree rendering, and file content viewing `[src/routes/files-tab.tsx:49-122]()`.

### File Listing and Content Classification

File content fetching is handled by `useWorkspaceFileContent`, which reads individual files and classifies them into specific renderable kinds: `text`, `image`, `pdf`, or `binary` `[src/hooks/query/use-workspace-file-content.ts:142-193]()`.

```mermaid
graph TD
    subgraph "Files Tab Architecture"
        FT["FilesTab"] --> FTW["FileTreeView"]
        FT --> FCV["FileContentViewer"]
        FCV --> Q["useWorkspaceFileContent"]
    end

    Q --> Kind{"ClassifyKind"}
    Kind -->|text| TextRender["HighlightedSourceView"]
    Kind -->|image| ImgRender["ImagePreview"]
    Kind -->|pdf| PdfRender["PdfPreview"]
    Kind -->|binary| BinRender["UnpreviewableFallback"]
```

- **Local vs Cloud Listing:** Local backends enumerate workspace files using `useLocalWorkspaceFiles`, which invokes `AgentServerRuntimeService.executeCommand` running a bounded bash `find` command `[src/hooks/query/use-workspace-files.ts:45-100]()`. Cloud backends leverage `useCloudWorkspaceFiles` to query the first-class `listCloudConversationFiles` endpoint `[src/hooks/query/use-workspace-files.ts:115-154]()`.
- **Cache Busting:** The `useWorkspaceMutationCounter` store increments on agent edits and manual refreshes. This counter is appended to file URLs via `withWorkspaceCacheBuster` to bypass browser caching `[src/stores/use-workspace-mutation-counter.ts:1-28]()`, `[src/routes/files-tab.tsx:122-153]()`.

Sources: `[src/routes/files-tab.tsx:49-122]`, `[src/hooks/query/use-workspace-files.ts:45-154]`, `[src/hooks/query/use-workspace-file-content.ts:142-193]`

---

## Workspace Session Management

To render rich workspace previews (such as local HTML/CSS apps) where relative assets must load successfully, OpenHands provisions an authenticated workspace session.

### Cookie-Based Authentication

On local backends, `useWorkspaceSession` exchanges the conversation's session key for an `oh_workspace_session_key` cookie scoped to `/api/conversations` `[src/hooks/query/use-workspace-session.ts:18-45]()`.

```mermaid
graph LR
    subgraph "Frontend"
        WS["useWorkspaceSession"]
        Iframe["IframeViewer"]
    end

    subgraph "Agent Server"
        Auth["WorkspaceSessionEndpoint"]
        FS["StaticFileserver"]
    end

    WS -- "1. ExchangeApiKey" --> Auth
    Auth -- "2. SetCookie" --> WS
    Iframe -- "3. AuthenticatedGet" --> FS
```

Sources: `[src/hooks/query/use-workspace-session.ts:18-45]()`, `[src/hooks/query/use-workspace-session.ts:69-87]()`

---

## Diff Viewer, Commit List, and Git Hooks

Git diff operations and commit histories are displayed via dedicated tabs and hooks:
- **`useUnifiedGitDiff`**: Unified hook bridging local bash-based diffs and cloud API diff retrieval.
- **`useHasGitCommits`**: Validates whether the current repository contains a commit history.
- **`FileDiffViewer` & `CommitList`**: Render the repository change sets and commit metadata.

Sources: `[src/hooks/query/use-unified-git-diff.ts:1-50]()`, `[src/hooks/query/use-has-git-commits.ts:1-30]()`

---

## Bash Command Logs (`useBashCommandLogs`)

The `useBashCommandLogs` hook fetches execution logs for specific bash commands (frequently used in automation runs and agent diagnostics) `[src/hooks/query/use-bash-command-logs.ts:142-164]()`.

### Sandbox State Handling

Before dispatching log retrieval requests, the hook performs preflight checks against the sandbox status to avoid doomed round-trips:

```mermaid
stateDiagram-v2
    [*] --> EvaluatingStatus
    EvaluatingStatus --> Missing: StatusMissing
    EvaluatingStatus --> Paused: StatusPaused
    EvaluatingStatus --> Starting: StatusStarting
    EvaluatingStatus --> Errored: StatusError
    EvaluatingStatus --> FetchLogs: StatusRunning
    FetchLogs --> Unreachable: NetworkError
    FetchLogs --> Success: StatusCode200
```

- **Sandbox Issues Handled:** `missing`, `paused`, `starting`, `errored`, and `unreachable` `[src/hooks/query/use-bash-command-logs.ts:17-22]()`.
- **Transport:** Relies on `BashService.listOutputs` to page through `BashOutput` events filtered by `command_id__eq` `[src/api/bash-service/bash-service.api.ts]()`, `[__tests__/api/bash-service.test.ts:92-124]()`.

Sources: `[src/hooks/query/use-bash-command-logs.ts:17-119]()`, `[__tests__/api/bash-service.test.ts:92-124]()`

---

## Key Components and Summary Table

| Entity | Role | File Path |
| :--- | :--- | :--- |
| `GitControlBar` | UI for repository, branch, and git actions. | `[src/components/features/chat/git-control-bar.tsx]()` |
| `FilesTab` | Main container for file browsing and viewing. | `[src/routes/files-tab.tsx]()` |
| `FileContentViewer` | Renderer selection for text, images, PDFs, and binaries. | `[src/components/features/files-tab/file-content-viewer.tsx]()` |
| `useLocalGitInfo` | Probes sandbox for git metadata via bash. | `[src/hooks/query/use-local-git-info.ts]()` |
| `useWorkspaceSession` | Mints workspace static session cookies. | `[src/hooks/query/use-workspace-session.ts]()` |
| `useBashCommandLogs` | Fetches and classifies bash command outputs. | `[src/hooks/query/use-bash-command-logs.ts]()` |
| `parseGitRemoteUrl` | Extracts host, repo, and provider from remote URLs. | `[src/utils/parse-git-remote-url.ts]()` |

Sources: `[src/components/features/chat/git-control-bar.tsx:34-111]()`, `[src/routes/files-tab.tsx:49-122]()`, `[src/components/features/files-tab/file-content-viewer.tsx:72-168]()`, `[src/hooks/query/use-workspace-session.ts:18-45]()`, `[src/hooks/query/use-bash-command-logs.ts:142-164]()`, `[src/utils/parse-git-remote-url.ts:93-121]()`

---

# Page: Automations System

# Automations System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/automations/automation-setup-panel.test.tsx](__tests__/components/automations/automation-setup-panel.test.tsx)
- [__tests__/components/features/home/automation-run-health.test.ts](__tests__/components/features/home/automation-run-health.test.ts)
- [src/api/automation-form-session.ts](src/api/automation-form-session.ts)
- [src/api/automation-setup-types.ts](src/api/automation-setup-types.ts)
- [src/components/features/automations/setup/automation-setup-panel.tsx](src/components/features/automations/setup/automation-setup-panel.tsx)
- [src/components/features/automations/setup/automation-setup-prompt-stack.tsx](src/components/features/automations/setup/automation-setup-prompt-stack.tsx)
- [src/components/features/home/featured-automations/automation-run-health.ts](src/components/features/home/featured-automations/automation-run-health.ts)
- [src/manifests/types.ts](src/manifests/types.ts)
- [src/utils/automation-edit-draft.ts](src/utils/automation-edit-draft.ts)

</details>



The Automations System provides a robust framework for creating, managing, and monitoring automated agent workflows. Unlike standard interactive conversations, automations are designed to be triggered by external events (webhooks) or schedules (cron), allowing agents to perform repetitive tasks like PR reviews, security scanning, or daily status reports autonomously.

## System Architecture

The automations feature is implemented as a sidecar service that interfaces with the OpenHands agent-server [src/api/automation-service/automation-service.api.ts:1-60](). It uses a manifest-driven approach where automation capabilities and UI forms are defined by an interface specification [src/components/features/automations/setup/automation-setup-panel.tsx:25-53]().

### Automation Topology
```mermaid
graph TB
    subgraph "Frontend (Agent Canvas)"
        UI["AutomationSetupPanel<br/>src/components/features/automations/setup/automation-setup-panel.tsx"]
        Service["AutomationService<br/>src/api/automation-service/automation-service.api.ts"]
        FormSession["AutomationFormSession<br/>src/api/automation-form-session.ts"]
    end

    subgraph "Automation Sidecar (/api/automation)"
        API["Automation API Engine"]
        Scheduler["Cron/Event Scheduler"]
        GitSync["Git Sync Subsystem"]
    end

    subgraph "Agent Server (/api)"
        Sandbox["Agent Sandbox"]
        Bash["Bash Command Execution"]
        LLM["LLM Integration"]
    end

    UI --> FormSession
    UI --> Service
    Service --> API
    API --> Scheduler
    API --> GitSync
    Scheduler --> Sandbox
    Sandbox --> Bash
    Bash --> LLM
```

**Sources:**
- [src/api/automation-service/automation-service.api.ts:1-60]()
- [src/components/features/automations/setup/automation-setup-panel.tsx:25-53]()
- [src/api/automation-form-session.ts:1-38]()

---

## Core Subsystems

### Automation Service and API
The `AutomationService` acts as the primary transport layer for automation management [src/api/automation-service/automation-service.api.ts:1-60](). It handles communication with local sidecars and backend transports, supporting multi-step creation flows, draft validation, tarball uploads, and server-side draft execution [__tests__/components/automations/automation-setup-panel.test.tsx:149-167]().

For details, see [Automation Service and API](#9.1).

**Sources:**
- [src/api/automation-service/automation-service.api.ts:1-60]()
- [__tests__/components/automations/automation-setup-panel.test.tsx:149-167]()

### Automation Types and Manifests
Automations are defined by `AutomationSpec`, `AutomationRun`, and form draft specifications [src/api/automation-setup-types.ts:1-79](). The system uses manifest-setup dialogs, draft form sessions [`src/api/automation-form-session.ts`](), repository source utilities [`src/utils/automation-repo-sources.ts`](), and edit draft mappers [src/utils/automation-edit-draft.ts:103-159]() to configure schedules and timeouts.

For details, see [Automation Types and Manifests](#9.2).

**Sources:**
- [src/api/automation-setup-types.ts:1-79]()
- [src/api/automation-form-session.ts:1-38]()
- [src/utils/automation-edit-draft.ts:103-159]()

### Automation UI: List, Detail, and Activity
The UI provides a comprehensive management interface via dashboards, `AutomationSetupPanel` [src/components/features/automations/setup/automation-setup-panel.tsx:24-25](), and activity log viewers [src/components/features/automations/setup/automation-setup-panel.tsx:102-102](). Users can monitor execution history, check run statuses [src/components/features/home/featured-automations/automation-run-health.ts:19-42](), filter trigger sources [src/components/features/home/featured-automations/automation-run-health.ts:73-80](), and configure parameters.

For details, see [Automation UI: List, Detail, and Activity](#9.3).

**Sources:**
- [src/components/features/automations/setup/automation-setup-panel.tsx:24-102]()
- [src/components/features/home/featured-automations/automation-run-health.ts:19-80]()

### Automation Git Sync
The Git Sync subsystem allows automations to be synchronized with remote repositories using configuration forms, remote URL parsing utilities, and status components on dedicated routes.

For details, see [Automation Git Sync](#9.4).

**Sources:**
- [src/api/automation-service/automation-service.api.ts:1-60]()

---

## Telemetry and Monitoring

The automations system integrates with telemetry services to track user interactions, setup funnels, and draft validation states across the automation engine.

### Telemetry Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Setup["Automation Setup Form Session"]
        Health["Automation Run Health Check"]
    end

    subgraph "Code Entity Space"
        FormSession["initializeAutomationFormSession<br/>src/api/automation-form-session.ts"]
        EditDraft["setupDraftFromAutomation<br/>src/utils/automation-edit-draft.ts"]
        RunHealth["deriveRunHealth<br/>src/components/features/home/featured-automations/automation-run-health.ts"]
        ServiceAPI["AutomationService<br/>src/api/automation-service/automation-service.api.ts"]
    end

    Setup --> FormSession
    FormSession --> EditDraft
    EditDraft --> ServiceAPI
    Health --> RunHealth
```

| Event Name / Action | Trigger Point | Code Location |
|---|---|---|
| `initializeAutomationFormSession` | Session state boot | [src/api/automation-form-session.ts:31-33]() |
| `setupDraftFromAutomation` | Automation edit transition | [src/utils/automation-edit-draft.ts:103-159]() |
| `deriveRunHealth` | Run health badge resolution | [src/components/features/home/featured-automations/automation-run-health.ts:19-42]() |

**Sources:**
- [src/api/automation-form-session.ts:31-33]()
- [src/utils/automation-edit-draft.ts:103-159]()
- [src/components/features/home/featured-automations/automation-run-health.ts:19-42]()

---

# Page: Automation Service and API

# Automation Service and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/automations/detail/detail-header.test.tsx](__tests__/components/automations/detail/detail-header.test.tsx)
- [__tests__/routes/automation-detail.test.tsx](__tests__/routes/automation-detail.test.tsx)
- [src/components/features/automations/detail/detail-header.tsx](src/components/features/automations/detail/detail-header.tsx)
- [src/hooks/query/use-automations.ts](src/hooks/query/use-automations.ts)
- [src/mocks/automations.mock.ts](src/mocks/automations.mock.ts)
- [src/types/automation.ts](src/types/automation.ts)
- [src/utils/automation-state.ts](src/utils/automation-state.ts)

</details>



This document details the architecture, API operations, draft management, transport layers, capabilities discovery, and state utility functions that power the **Automation Service** within OpenHands. It bridges the **Agent Canvas** frontend with backend automation runtimes (local automation sidecars and OpenHands Cloud).

## Automation Service Architecture

The `AutomationService` [src/api/automation-service/automation-service.api.ts:225-225]() acts as the primary TypeScript interface for all automation-related network requests. It abstracts two distinct transport mechanisms:

1. **Local Transport**: Communicates with the local automation sidecar spawned alongside the agent-server. It uses an Axios instance (`localAutomationAxios`) configured dynamically with the active local backend URL and session API key [src/api/automation-service/automation-service.api.ts:122-165]().
2. **Cloud Transport**: Routes requests through the cloud proxy helper `callCloudProxy` [src/api/cloud/proxy.ts:18-20](), injecting organization-level scoping via the `X-Org-Id` header.

### Data Flow and Service Boundaries

Diagram: Automation Service Transport and Code Routing Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UI["Automation UI Dashboard and Detail"]
    end

    subgraph "CodeEntitySpace"
        Hook["useAutomations and useAutomationDrafts (use-automations.ts)"]
        AS["AutomationService (automation-service.api.ts)"]
        LocalAxios["localAutomationAxios (axios instance)"]
        CloudProxy["callCloudProxy (proxy.ts)"]
    end

    subgraph "InfrastructureSpace"
        Ingress["Ingress Proxy scripts/ingress.mjs"]
        Sidecar["Automation Sidecar /api/automation"]
        Cloud["OpenHands Cloud Backend"]
    end

    UI --> Hook
    Hook --> AS
    AS -->|"local transport"| LocalAxios
    AS -->|"cloud transport"| CloudProxy
    LocalAxios -->|"X-Session-API-Key"| Ingress
    Ingress --> Sidecar
    CloudProxy -->|"X-Org-Id"| Cloud

    style AS stroke-width:2px
    style LocalAxios stroke-dasharray: 5 5
    style CloudProxy stroke-dasharray: 5 5
```
Sources: [src/api/automation-service/automation-service.api.ts:122-165](), [src/hooks/query/use-automations.ts:75-146]()

## Core API Operations and Lifecycle

The service provides standard CRUD operations for automations communicating under the `/api/automation/v1` base path [src/api/automation-service/automation-service.api.ts:60-60]().

| Function / Hook | Endpoint | Description |
| :--- | :--- | :--- |
| `getAutomations` / `useAutomations` | `GET /v1` | Fetches a paginated list of automations with `limit`, `offset`, and optional filters like `createdBy` or `tag` [src/hooks/query/use-automations.ts:119-153](). |
| `getAutomation` | `GET /v1/{id}` | Retrieves detailed configuration for a specific automation [__tests__/routes/automation-detail.test.tsx:29-29](). |
| `updateAutomation` / `useUpdateAutomationTags` | `PATCH /v1/{id}` | Updates automation fields (such as metadata tags, name, or model) [src/hooks/query/use-automations.ts:181-192](). |
| `deleteAutomation` | `DELETE /v1/{id}` | Removes an existing automation record [__tests__/routes/automation-detail.test.tsx:32-32](). |
| `toggleAutomation` | `PATCH /v1/{id}` | Enables or disables an automation [__tests__/routes/automation-detail.test.tsx:31-31](). |

### Multi-Step Import and Trigger Safety
`createAutomation` implements a safety sequence to prevent newly imported or created automations from triggering immediately before their configuration is finalized:
1. **Trigger Generation**: Generates a temporary inert pending event trigger.
2. **Initial Creation**: Dispatches a `POST` request with the inert trigger and `enabled: false`.
3. **Finalization**: Applies a subsequent `PATCH` containing the user-defined trigger and final activation status.

Sources: [src/api/automation-service/automation-service.api.ts:225-225](), [src/types/automation.ts:1-28]()

## Draft Management and Validation

The automation service supports server-side drafts via specialized hooks and API methods, enabling users to save work-in-progress configurations before dispatching or finalizing [src/hooks/query/use-automations.ts:75-105]().

Diagram: Automation Draft Lifecycle and Validation
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        DraftHook["useAutomationDrafts (use-automations.ts)"]
        ListDrafts["AutomationService.listServerDrafts()"]
        DispatchDraft["AutomationService.dispatchServerDraft()"]
        DeleteDraft["AutomationService.deleteServerDraft()"]
    end

    subgraph "SidecarServer"
        Endpoint["/v1/preset/prompt or /v1/preset/plugin"]
        Validator["Draft Validation Engine"]
    end

    DraftHook --> ListDrafts
    ListDrafts --> Endpoint
    Endpoint --> Validator
    DispatchDraft --> Endpoint
    DeleteDraft --> Endpoint

    style DraftHook stroke-width:2px
    style Validator stroke-dasharray: 3 3
```
Sources: [src/hooks/query/use-automations.ts:75-105](), [src/hooks/query/use-automations.ts:177-194]()

* **`useAutomationDrafts`**: Queries server-side drafts using `AutomationService.listServerDrafts()`, returning an empty list gracefully if capabilities lack draft support or yield `404`/`405` SDK HTTP status errors [src/hooks/query/use-automations.ts:75-110]().
* **`useUpdateAutomationKeepAlive`**: Manages the `keep_alive` toggle state for preserving execution sandboxes across runs [src/hooks/query/use-automations.ts:194-205]().

Sources: [src/hooks/query/use-automations.ts:75-110](), [src/hooks/query/use-automations.ts:194-205]()

## SDK Version Checks and Telemetry

### SDK Version Interrogation
`AutomationService.getSdkVersion()` queries the automation sidecar or cloud proxy to verify version compatibility. It normalizes responses, supporting string values as well as structured objects containing `sdk_version` or `version` keys [src/api/automation-service/automation-service.api.ts:111-184]().

### Consent Synchronization
* **`syncTelemetryConsent`**: Propagates local telemetry preference grants or denials to the automation sidecar via `POST /v1/telemetry/consent`, incorporating the PostHog distinct ID [src/api/automation-service/automation-service.api.ts:1-8]().
* **Identity Reconciliation**: Utilizes `getTelemetryDistinctId` to maintain event correlation between the browser client and the backend runner.

Sources: [src/api/automation-service/automation-service.api.ts:111-184](), [__tests__/api/automation-service.test.ts:142-206]()

## Tarball Upload and Git Sync Interface

### Tarball Upload
For automations configured without an external Git repository reference, `uploadAutomationTarball` transmits a `multipart/form-data` payload directly to the automation sidecar to unpack bundled execution scripts [src/api/automation-service/automation-service.api.ts:25-27]().

### Git Sync Subsystem
The service provides a direct interface to synchronize automation assets with remote version control stores:
* **`getGitSyncStatus`**: Retrieves repository revision states, current commit hashes, and detects branch drift.
* **`updateGitSyncConfig`**: Modifies target remote URLs, active branches, and associated token bindings.
* **`triggerGitSync`**: Forces an immediate pull and synchronization operation against the upstream repository.

Sources: [src/api/automation-service/automation-service.api.ts:19-23](), [src/types/git-sync.ts]()

## Capabilities Discovery

`AutomationService.getCapabilities()` interacts with `/v1/capabilities` to inspect deployment feature flags (such as `automationDrafts`), supported trigger types (`cron`, `event`), and event source filters [__tests__/hooks/query/use-automations-backend-switch.test.tsx:136-144](). Dependent hooks evaluate `supportsAutomationDrafts(capabilities)` to condition their query lifecycles [src/hooks/query/use-automations.ts:75-87]().

Sources: [src/hooks/query/use-automations.ts:75-87](), [__tests__/hooks/query/use-automations-backend-switch.test.tsx:136-144]()

## Automation State Utilities

State management and normalization utilities defined in `src/utils/automation-state.ts` interpret raw backend fields into standard frontend states:
* **`getAutomationLifecycleState`**: Evaluates `automation.state` (`ACTIVE`, `INACTIVE`, `DRAFT`) or falls back to checking `automation.enabled` to return a normalized lifecycle string (`active`, `inactive`, or `draft`) [src/utils/automation-state.ts:11-18]().
* **`isDraftAutomation`**: Helper that asserts if an automation is currently in a draft state [src/utils/automation-state.ts:20-22]().
* **`isKeepAliveForced`**: Determines whether an event-driven automation with the `continue_conversation` destination must keep its sandbox alive regardless of user preferences [src/utils/automation-state.ts:30-37]().

Sources: [src/utils/automation-state.ts:1-37]()

---

# Page: Automation Types and Manifests

# Automation Types and Manifests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/verify-openhands/references/feature-map/F26-runtime-variants.md](.agents/skills/verify-openhands/references/feature-map/F26-runtime-variants.md)
- [.agents/skills/verify-openhands/references/feature-map/F28-automation-setup-page.md](.agents/skills/verify-openhands/references/feature-map/F28-automation-setup-page.md)
- [__tests__/components/automations/automation-setup-panel.test.tsx](__tests__/components/automations/automation-setup-panel.test.tsx)
- [__tests__/components/automations/build-automation-pills.test.tsx](__tests__/components/automations/build-automation-pills.test.tsx)
- [__tests__/components/automations/detail/configuration-section.test.tsx](__tests__/components/automations/detail/configuration-section.test.tsx)
- [__tests__/components/features/home/automation-run-health.test.ts](__tests__/components/features/home/automation-run-health.test.ts)
- [__tests__/utils/automation-repo-sources.test.ts](__tests__/utils/automation-repo-sources.test.ts)
- [src/api/automation-form-session.ts](src/api/automation-form-session.ts)
- [src/api/automation-setup-types.ts](src/api/automation-setup-types.ts)
- [src/components/features/automations/build-automation-pills.tsx](src/components/features/automations/build-automation-pills.tsx)
- [src/components/features/automations/detail/configuration-section.tsx](src/components/features/automations/detail/configuration-section.tsx)
- [src/components/features/automations/setup/automation-setup-panel.tsx](src/components/features/automations/setup/automation-setup-panel.tsx)
- [src/components/features/automations/setup/automation-setup-prompt-stack.tsx](src/components/features/automations/setup/automation-setup-prompt-stack.tsx)
- [src/components/features/home/featured-automations/automation-run-health.ts](src/components/features/home/featured-automations/automation-run-health.ts)
- [src/manifests/manifest-validation.ts](src/manifests/manifest-validation.ts)
- [src/manifests/types.ts](src/manifests/types.ts)
- [src/utils/automation-edit-draft.ts](src/utils/automation-edit-draft.ts)
- [src/utils/automation-repo-sources.ts](src/utils/automation-repo-sources.ts)

</details>



The Automations subsystem in OpenHands orchestrates scheduled and event-driven background agent workflows. It uses a declarative, manifest-driven architecture where extension-authored configurations define UI components, validation policies, and execution payloads. The `@openhands/agent-canvas` frontend consumes these manifests and manages local drafts, form sessions, repository sources, and validation logic through dedicated services.

---

## 1. Automation Core Types and Data Models

The system enforces strict type boundaries between abstract templates, persisted automation records, and execution instances. These are defined primarily in `src/types/automation.ts`.

### Core Data Structures

| Type | Role | Key Fields | Source Code Pointer |
|:---|:---|:---|:---|
| `AutomationTrigger` | Dictates execution initiation (cron or webhook event). | `type` (cron/event), `schedule`, `source`, `on`, `filter` | `[src/types/automation.ts:1-22]()` |
| `Automation` | Persisted configuration and metadata record. | `id`, `name`, `trigger`, `enabled`, `prompt`, `repository`, `model`, `timeout` | `[src/types/automation.ts:24-53]()` |
| `AutomationSpec` | Template or draft representation used during creation. | Mirrors `Automation` without system-assigned identifiers (`id`, `created_at`) | `[src/types/automation.ts:55-58]()` |
| `AutomationRun` | Tracks a discrete execution run instance. | `id`, `status`, `conversation_id`, `bash_command_id`, `cost`, `error` | `[src/types/automation.ts:82-120]()` |

### Execution Status Phases
Automations transition through specific run phases managed by `AutomationRunStatus`: `PENDING`, `RUNNING`, `COMPLETED`, `FAILED`, `CANCELLED`, and `SKIPPED` `[src/types/automation.ts:73-80]()`.

Sources:
- `[src/types/automation.ts:1-120]()`

---

## 2. Manifest Types and Validation

OpenHands leverages strict manifest contracts published by `@openhands/extensions` and validated locally via `src/manifests/manifest-validation.ts`.

### Admission Policy and `SetupChecker`
A manifest is data authored externally that instructs the host to render copy and compose requests. The host enforces an admission policy via `SetupChecker` `[src/manifests/manifest-validation.ts:99-145]()`. It checks for markup injection in copy `[src/manifests/manifest-validation.ts:108-116]()`, validates placeholder namespaces against `SETUP_PLACEHOLDER_NAMESPACES` `[src/manifests/manifest-validation.ts:118-123]()`, and ensures path safety (`isRelativePath`, `isPlainCommand`) `[src/manifests/manifest-validation.ts:154-184]()`.

Title: Natural Language Space to Code Entity Mapping: Manifest Admission
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        IM["InterfaceManifest"]
        SE["SetupEntry_Catalog"]
        SC["SetupChecker_Rules"]
    end

    subgraph "Code_Entity_Space"
        IM ---|"Validated by"| VIM["admitInterfaceManifest"]
        IM ---|"Exposes"| AIS["src/manifests/automation-interface.ts"]
        SE ---|"Registered in"| SR["SETUP_REGISTRY"]
        SC ---|"Enforces security"| SVC["SetupChecker"]
    end

    AIS -->|"Controls"| EAM["EditAutomationModal"]
    SR -->|"Drives"| MSD["SetupDialog"]
    SVC -->|"Rejects invalid"| MVAL["src/manifests/manifest-validation.ts"]
```

Sources:
- `[src/manifests/manifest-validation.ts:1-187]()`
- `[src/manifests/types.ts:1-210]()`

---

## 3. Automation Form Session and Draft Architecture

To support interactive setup, multi-step editing, and agent-driven form population, the frontend maintains an in-memory form session store in `src/api/automation-form-session.ts` and draft typing in `src/api/automation-setup-types.ts`.

### Form Session Management (`automation-form-session.ts`)
*   **`PENDING_AUTOMATION_SETUP_ID`**: Sentinel identifier (`pending-new-automation`) used during initial creation before server persistence `[src/api/automation-form-session.ts:22-28]()`.
*   **Session Map**: Stores `AutomationSetupDraft` entries keyed by conversation or setup ID `[src/api/automation-form-session.ts:70-70]()`.
*   **Normalization**: `normalizeDraft` ensures string fields, triggers, plugin mappings (`resolveAutomationSetupPlugins`), and metadata are structurally sound before rendering `[src/api/automation-form-session.ts:140-212]()`.

### Converting Existing Automations (`setupDraftFromAutomation`)
`src/utils/automation-edit-draft.ts` exposes `setupDraftFromAutomation`, which maps a persisted `Automation` entity back into an `AutomationSetupDraft` suitable for the setup form editor `[src/utils/automation-edit-draft.ts:103-159]()`. It computes prompt vs plugin vs custom kinds `[src/utils/automation-edit-draft.ts:26-30]`, reconstructs cron or event trigger shapes `[src/utils/automation-edit-draft.ts:68-134]()`, and retains repository state `[src/utils/automation-edit-draft.ts:146-148]()`.

Title: Natural Language Space to Code Entity Mapping: Draft and Session Flow
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        AS["Automation_Setup_Draft"]
        FS["Form_Session_State"]
        ED["Saved_Automation_Entity"]
    end

    subgraph "Code_Entity_Space"
        AS ---|"Typed in"| AST["src/api/automation-setup-types.ts"]
        FS ---|"Managed by"| AFS["src/api/automation-form-session.ts"]
        ED ---|"Converted by"| SDA["setupDraftFromAutomation"]
    end

    AFS -->|"Normalizes via"| NORM["normalizeDraft"]
    SDA -->|"Maps fields in"| UAED["src/utils/automation-edit-draft.ts"]
```

Sources:
- `[src/api/automation-form-session.ts:1-212]()`
- `[src/api/automation-setup-types.ts:1-79]()`
- `[src/utils/automation-edit-draft.ts:1-159]()`

---

## 4. Automation Setup Panel and Prompt Stack

The primary authoring UI is hosted inside `AutomationSetupPanel` (`[src/components/features/automations/setup/automation-setup-panel.tsx:1-193]()`) and accompanied by `AutomationSetupPromptStack` and `SetupModelPill` (`[src/components/features/automations/setup/automation-setup-prompt-stack.tsx:72-170]()`).

### Key UI Features
*   **Field Render Order**: Iterates through `AUTOMATION_SETUP_FIELD_RENDER_ORDER` to present kind, name, prompt, plugins, schedules, and timeout controls `[src/components/features/automations/setup/automation-setup-panel.tsx:188-193]()`.
*   **Model Selection Pill**: `SetupModelPill` provides a popover menu allowing users to pin or clear LLM profiles per automation `[src/components/features/automations/setup/automation-setup-prompt-stack.tsx:72-170]()`.
*   **Repository and Plugin Sources**: Integrates with `useGitRepositories` and `useSearchRepositories` to bind repository targets and plugin definitions dynamically.

Sources:
- `[src/components/features/automations/setup/automation-setup-panel.tsx:1-193]()`
- `[src/components/features/automations/setup/automation-setup-prompt-stack.tsx:1-170]()`

---

## 5. Schedule, Timeout, and Repository Utilities

Automations rely on helper modules to parse cron schedules, format git repository addresses, and enforce deployment limits.

*   **Repository Address Resolution**: `src/utils/automation-repo-sources.ts` normalizes GitHub shorthands, GitLab/Forgejo base URLs, Bitbucket Data Center `/scm/` URLs, and Azure DevOps `_git` targets (`[src/utils/automation-repo-sources.ts:1-120]()`).
*   **Schedule Parsing**: `src/utils/automation-schedule.ts` handles parsing and serialization of cron expressions, frequencies, and timezone configurations.
*   **Timeout Boundaries**: Enforces maximum execution run limits and validates timeout constraints against deployment capabilities.

Sources:
- `[src/utils/automation-repo-sources.ts:1-120]()`
- `[__tests__/utils/automation-repo-sources.test.ts:1-120]()`

---

# Page: Automation UI: List, Detail, and Activity

# Automation UI: List, Detail, and Activity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/verify-openhands/references/feature-map/F18-skills.md](.agents/skills/verify-openhands/references/feature-map/F18-skills.md)
- [.agents/skills/verify-openhands/references/feature-map/F21-automations-dashboard.md](.agents/skills/verify-openhands/references/feature-map/F21-automations-dashboard.md)
- [__tests__/components/automations/automation-list-row.test.tsx](__tests__/components/automations/automation-list-row.test.tsx)
- [__tests__/components/automations/recommended-automations.test.tsx](__tests__/components/automations/recommended-automations.test.tsx)
- [__tests__/components/features/chat/change-agent-button.test.tsx](__tests__/components/features/chat/change-agent-button.test.tsx)
- [__tests__/components/features/chat/change-agent-context-menu.test.tsx](__tests__/components/features/chat/change-agent-context-menu.test.tsx)
- [__tests__/utils/utils.test.ts](__tests__/utils/utils.test.ts)
- [src/components/conversation-events/chat/task-tracking/task-item.tsx](src/components/conversation-events/chat/task-tracking/task-item.tsx)
- [src/components/conversation-events/chat/task-tracking/task-list-section.tsx](src/components/conversation-events/chat/task-tracking/task-list-section.tsx)
- [src/components/features/automations/add-automation-menu.tsx](src/components/features/automations/add-automation-menu.tsx)
- [src/components/features/automations/automation-list-row.tsx](src/components/features/automations/automation-list-row.tsx)
- [src/components/features/automations/automation-tag-pill.tsx](src/components/features/automations/automation-tag-pill.tsx)
- [src/components/features/automations/create-instructions.tsx](src/components/features/automations/create-instructions.tsx)
- [src/components/features/automations/dashboard/automations-dashboard-controls.tsx](src/components/features/automations/dashboard/automations-dashboard-controls.tsx)
- [src/components/features/automations/detail/active-status-badge.tsx](src/components/features/automations/detail/active-status-badge.tsx)
- [src/components/features/automations/detail/run-logs-modal.tsx](src/components/features/automations/detail/run-logs-modal.tsx)
- [src/components/features/automations/detail/run-status-badge.tsx](src/components/features/automations/detail/run-status-badge.tsx)
- [src/components/features/automations/detail/script-section.tsx](src/components/features/automations/detail/script-section.tsx)
- [src/components/features/automations/kebab-menu.tsx](src/components/features/automations/kebab-menu.tsx)
- [src/components/features/automations/recommended-automations-section.tsx](src/components/features/automations/recommended-automations-section.tsx)
- [src/components/features/chat/components/chat-input-llm-profile-picker.tsx](src/components/features/chat/components/chat-input-llm-profile-picker.tsx)
- [src/components/features/context-menu/context-menu-icon-text-with-description.tsx](src/components/features/context-menu/context-menu-icon-text-with-description.tsx)
- [src/components/features/conversation-panel/cloud-new-conversation-menu.tsx](src/components/features/conversation-panel/cloud-new-conversation-menu.tsx)
- [src/routes/automation-detail.tsx](src/routes/automation-detail.tsx)
- [src/utils/automation-catalog.ts](src/utils/automation-catalog.ts)
- [src/utils/recommended-automation-rail.ts](src/utils/recommended-automation-rail.ts)

</details>



## Purpose and Scope

This document details the frontend implementation of the Automations management interface within OpenHands (`@openhands/agent-canvas`). It covers the routing, component architecture, and data flow for listing automations, viewing specific automation details, managing them through kebab menus, monitoring execution history through activity logs and run logs modals, rendering run status badges, and featuring automations on the home dashboard and recommended rails.

Sources: `[src/routes/automation-detail.tsx:57-65]()`, `[src/routes/automations-list.tsx:87-98]()`

## Automations List View and Dashboard

The `AutomationsList` route serves as the primary dashboard for managing automated agent workflows. It supports two primary layout modes: a grid of `AutomationCard` components and a tabular `AutomationListRow` view (`[src/components/features/automations/automation-list-row.tsx:45-65]()`).

### List Architecture and Filtering

```mermaid
graph TD
    subgraph "ListRoute [src/routes/automations-list.tsx]"
        AL["AutomationsList"]
        UseA["useAutomations"]
        UseH["useAutomationHealth"]
        Filter["applyDashboardView"]
    end

    subgraph "UIComponents"
        AC["AutomationCard"]
        AR["AutomationListRow"]
        AG["AutomationGroup"]
        ADC["AutomationsDashboardControls"]
    end

    AL --> UseH
    UseH -->|isHealthy| UseA
    UseA -->|Raw Data| Filter
    Filter -->|Filtered Data| AG
    AG --> AC
    AG --> AR
    ADC -->|Set Search/Status/Sort| AL
```

Sources: `[src/routes/automation-detail.tsx:1-40]`, `[src/components/features/automations/automation-list-row.tsx:45-75]()`

**Key Implementation Details:**
- **Health Guard**: The page first checks the automation backend health via `useAutomationHealth` before attempting to fetch the list (`[src/routes/automation-detail.tsx:92-96]()`).
- **View Persistence**: The user's preference for Grid vs. List view is persisted in `localStorage`.
- **Filtering and Search**: The dashboard view utility handles multi-dimensional filtering (status, trigger type, and text search) and sorting (`[src/components/features/automations/automation-list-row.tsx:95-103]()`).

Sources: `[src/routes/automation-detail.tsx:92-96]()`, `[src/components/features/automations/automation-list-row.tsx:95-103]()`

## AutomationCard, ListRow, tag pills, and Kebab Menus

Automations are represented across list and dashboard views using compact card containers or streamlined tabular rows (`AutomationListRow`), paired with tag pills (`AutomationTagPill`) and action dropdowns via `KebabMenu` (`[src/components/features/automations/automation-list-row.tsx:56-94]()`, `[src/components/features/automations/automation-tag-pill.tsx:13-31]()`).

### Tag Pills and List Row Layout

```mermaid
graph TD
    subgraph "RowLayout [src/components/features/automations/automation-list-row.tsx]"
        ALR["AutomationListRow"]
        TagPill["AutomationTagPill [src/components/features/automations/automation-tag-pill.tsx]"]
        Kebab["KebabMenu"]
    end

    ALR -->|Renders Metadata| TagPill
    ALR -->|Action Dropdown| Kebab
```

Sources: `[src/components/features/automations/automation-list-row.tsx:45-125]()`, `[src/components/features/automations/automation-tag-pill.tsx:13-31]()`

**Key Implementation Details:**
- **Tag Pills (`AutomationTagPill`)**: Renders automation tags with an icon and truncation behavior inside extension module card pill containers (`[src/components/features/automations/automation-tag-pill.tsx:13-31]()`).
- **List Row (`AutomationListRow`)**: Combines health indicators, title, draft badges (`ActiveStatusBadge`), tag lists, and trigger details into a responsive row (`[src/components/features/automations/automation-list-row.tsx:125-166]()`).

Sources: `[src/components/features/automations/automation-tag-pill.tsx:13-31]`, `[src/components/features/automations/automation-list-row.tsx:125-166]()`

## Detail Header and Configuration Section

The `AutomationDetail` route (`[src/routes/automation-detail.tsx:83-120]()`) hosts the main inspection header (`DetailHeader`) and the configuration panel (`ConfigurationSection`).

### Configuration Section Mapping

| Field | Component / Icon | Description |
|:---|:---|:---|
| **Repositories** | `GitBranchIcon`, `BranchBadge` | Lists configured remote repositories and target git references/branches |
| **Trigger Type** | `CheckCircleIcon` | Displays whether the automation runs via schedule (`cron`) or webhook/event source (`[src/routes/automation-detail.tsx:65-67]()`) |
| **Schedule / Source** | `CalendarIcon` / `Zap` | Human-readable schedule string with timezone suffix or event provider name (`[src/components/features/automations/automation-list-row.tsx:95-103]()`) |
| **Tags Editor** | `AutomationTagsEditor` | Allows inline editing and management of automation category tags (`[src/routes/automation-detail.tsx:28-28]()`) |
| **Runs As** | `useCloudOrgMember` | Resolved creator email or user ID identity executing the run (`[src/routes/automation-detail.tsx:133-134]()`) |

Sources: `[src/routes/automation-detail.tsx:63-69]`, `[src/routes/automation-detail.tsx:133-134]()`

## Activity Log and Execution Monitoring

The activity sections (`ActivitySection`, `ActivityLogSection`) manage historical execution records, streaming runs, and formatting attributes such as LLM run cost and phase tracking (`[src/routes/automation-detail.tsx:34-35]()`).

### Run Status and Log Flow

```mermaid
graph LR
    subgraph "ActivityTracking [src/components/features/automations/detail/]"
        ALS["ActivityLogSection"]
        RLM["RunLogsModal [src/components/features/automations/detail/run-logs-modal.tsx]"]
        RSB["RunStatusBadge [src/components/features/automations/detail/run-status-badge.tsx]"]
    end

    subgraph "API / Service Layer"
        UAR["useAutomationRuns"]
        AS["AutomationService"]
    end

    ALS --> UAR
    UAR --> AS
    ALS -->|On Click| RLM
    RLM -->|Fetch Logs via useBashCommandLogs| AS
```

Sources: `[src/routes/automation-detail.tsx:34-35]`, `[src/components/features/automations/detail/run-logs-modal.tsx:38-54]()`

## Run Logs Modal and Output Streaming

When an execution includes a `bash_command_id`, users can inspect raw execution output via `RunLogsModal` (`[src/components/features/automations/detail/run-logs-modal.tsx:38-54]()`).

### Run Logs Architecture

```mermaid
graph TD
    subgraph "RunLogsModal [src/components/features/automations/detail/run-logs-modal.tsx]"
        Modal["RunLogsModal"]
        Hook["useBashCommandLogs"]
        Stream["concatStream"]
        Tabs["LogTab (stdout | stderr)"]
        Summary["RunInspectionSummary"]
    end

    subgraph "DataHandling"
        Outputs["BashOutput[]"]
        Sort["Sort by (timestamp, order)"]
        Join["Join string chunks"]
    end

    Modal --> Hook
    Hook -->|Fetch outputs| Outputs
    Outputs --> Sort
    Sort --> Join
    Join --> Tabs
    Modal --> Summary
```

Sources: `[src/components/features/automations/detail/run-logs-modal.tsx:38-68]`, `[src/components/features/automations/detail/run-logs-modal.tsx:102-120]()`

**Key Implementation Details:**
- **Stream Concatenation (`concatStream`)**: Sorts raw `BashOutput[]` items by timestamp and order index to ensure chronological stream integrity across paginated chunks (`[src/components/features/automations/detail/run-logs-modal.tsx:56-68]()`).
- **Sandbox Issue Handling**: Centralizes empty-state messaging for sandbox provisioning states (`missing`, `paused`, `starting`, `errored`, `unreachable`) using `SANDBOX_ISSUE_I18N` (`[src/components/features/automations/detail/run-logs-modal.tsx:28-34]()`).
- **Run Inspection Summary**: Displays run status badge, task outcome summaries, metadata blocks, and system error strings (`[src/components/features/automations/detail/run-logs-modal.tsx:102-120]()`).

Sources: `[src/components/features/automations/detail/run-logs-modal.tsx:28-68]`, `[src/components/features/automations/detail/run-logs-modal.tsx:102-120]()`

## Run Status Badges and Active Status Badges

Run statuses are visualized consistently across dashboard widgets, detail headers, and activity logs via `RunStatusBadge` and `ActiveStatusBadge` (`[src/components/features/automations/detail/active-status-badge.tsx:36-55]()`).

- **Active Status Badge**: Renders lifecycle states (`active`, `inactive`, `draft`) with appropriate semantic coloring and compact mode support (`[src/components/features/automations/detail/active-status-badge.tsx:15-34]()`).
- **Status Mapping**: Translates `AutomationRunStatus` enum values into distinct styling variants.

Sources: `[src/components/features/automations/detail/active-status-badge.tsx:15-55]()`

## Recommended and Featured Automations

Automations are surfaced on the home screen and dashboard via recommended sections and rails (`[src/components/features/automations/recommended-automations-section.tsx:60-80]()`, `[src/utils/recommended-automation-rail.ts:10-21]()`).

- **Popularity and Sorting**: `getAutomationsByPopularity` orders catalog entries based on `popularityRank` and catalog order (`[src/utils/recommended-automation-rail.ts:10-21]()`).
- **Catalog Derivations**: `getAutomationIcon`, `getTemplateIntegrationIds`, and `getRequiredIntegrationIds` process catalog definitions into UI-ready states (`[src/utils/automation-catalog.ts:39-88]()`).

Sources: `[src/components/features/automations/recommended-automations-section.tsx:60-80]`, `[src/utils/recommended-automation-rail.ts:10-21]`, `[src/utils/automation-catalog.ts:39-88]()`

---

# Page: Automation Git Sync

# Automation Git Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/features/automations/git-sync/git-sync-overview-section.test.tsx](src/components/features/automations/git-sync/git-sync-overview-section.test.tsx)
- [src/components/features/automations/git-sync/git-sync-overview-section.tsx](src/components/features/automations/git-sync/git-sync-overview-section.tsx)

</details>



The Automation Git Sync subsystem provides the infrastructure for synchronizing automation definitions between the OpenHands backend and remote Git repositories. This allows users to manage their automated agent workflows using version control, facilitating collaborative development, configuration management, and automated deployments.

---

## Git Sync Overview

The Git Sync feature allows an automation backend to be linked to a specific repository, branch, and path. The system tracks synchronization status, including the last synced commit, timestamps, encryption states, and dirty local file counts.

### Implementation Details
Synchronization data is fetched and managed via `AutomationService` and consumed through dedicated UI components such as `GitSyncOverviewSection` and `GitSyncConfigForm`. The system processes various Git remote URL formats—including HTTPS, SSH, and SCP-style shorthands—to generate safe, clean web browse links while stripping sensitive credentials.

### Key Data Structures
- **`GitSyncStatus`**: Tracks synchronization state, including `enabled`, `repo_url`, `branch`, `path`, `encryption_enabled`, `last_synced_commit`, `last_synced_at`, `last_error`, `dirty_count`, and `sync_in_progress` [src/api/automation-service/automation-service.api:8-9](), [src/components/features/automations/git-sync/git-sync-overview-section.test.tsx:6-18]().
- **`ParsedGitRemoteUrl`**: An interface representing parsed components of a git remote URL: `url`, `host`, `repository` (`owner/repo`), and `provider` [src/utils/parse-git-remote-url.ts:3-16]().

### Natural Language to Code Entity Space: Git URL Parsing
This diagram illustrates how a natural language string representing a Git remote URL is transformed into structured data used by the sync subsystem.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input[""git@github.com:OpenHands/OpenHands.git""]
    end

    subgraph "Code Entity Space (parse-git-remote-url.ts)"
        parseGitRemoteUrl["parseGitRemoteUrl(remoteUrl)"]
        buildParsedGitRemoteUrl["buildParsedGitRemoteUrl(url, host, rawPath)"]
        stripGitSuffix["stripGitSuffix(path)"]
        detectProvider["detectProvider(host)"]
        
        ParsedGitRemoteUrl["interface ParsedGitRemoteUrl {
            url: string
            host: string
            repository: string
            provider: Provider
        }"]
    end

    Input --> parseGitRemoteUrl
    parseGitRemoteUrl --> buildParsedGitRemoteUrl
    buildParsedGitRemoteUrl --> stripGitSuffix
    buildParsedGitRemoteUrl --> detectProvider
    detectProvider --> ParsedGitRemoteUrl
```
Sources: [src/utils/parse-git-remote-url.ts:3-16](), [src/utils/parse-git-remote-url.ts:67-95]()

---

## Git Remote URL Utility

The `parse-git-remote-url` utility (`[src/utils/parse-git-remote-url.ts]()`) parses and normalizes Git URLs into structured metadata.

### Supported Formats & Normalization
- **HTTPS & HTTP**: `https://github.com/owner/repo.git` [src/utils/parse-git-remote-url.ts:93-110]()
- **SSH**: `ssh://git@github.com:owner/repo.git` [src/utils/parse-git-remote-url.ts:93-110]()
- **SCP Shorthand**: `git@github.com:owner/repo.git` [src/utils/parse-git-remote-url.ts:113-118]()
- **Azure DevOps**: Normalizes paths by removing `_git` segments and stripping `v3` prefixes from SSH URIs [src/utils/parse-git-remote-url.ts:50-65]()

### Provider Detection
The utility maps known hostnames to internal `Provider` enums:
- `github.com` → `github` [src/utils/parse-git-remote-url.ts:18-23]()
- `gitlab.com` → `gitlab` [src/utils/parse-git-remote-url.ts:18-23]()
- `bitbucket.org` → `bitbucket` [src/utils/parse-git-remote-url.ts:18-23]()
- `dev.azure.com` → `azure_devops` [src/utils/parse-git-remote-url.ts:18-23]()

Sources: [src/utils/parse-git-remote-url.ts:18-65](), [src/utils/parse-git-remote-url.ts:93-121]()

---

## Git Sync UI Components

### GitSyncOverviewSection
The `GitSyncOverviewSection` component renders the current status of Git synchronization [src/components/features/automations/git-sync/git-sync-overview-section.tsx:81-88](). It features:
- **Status Pills**: Indicate whether Git sync and payload encryption are enabled or disabled [src/components/features/automations/git-sync/git-sync-overview-section.tsx:100-117]().
- **Sync Now Action**: Triggers an immediate synchronization run via `onSyncNow` [src/components/features/automations/git-sync/git-sync-overview-section.tsx:119-137]().
- **Credential Stripping & Safe Links**: Uses `browseUrlFor` and `displayUrlFor` helpers to strip tokens or passwords from UI displays and anchor hrefs [src/components/features/automations/git-sync/git-sync-overview-section.tsx:32-70]().

Sources: [src/components/features/automations/git-sync/git-sync-overview-section.tsx:32-188](), [src/components/features/automations/git-sync/git-sync-overview-section.test.tsx:34-114]()

---

## Automation Git Sync Route & Polling Loop

The `AutomationGitSync` route (`[src/routes/automation-git-sync.tsx]()`) manages the full page view for Git synchronization configuration and monitoring.

### Polling Cadence and Activity States
The route manages background polling depending on whether a sync is actively running:
- **Active Polling (`POLL_INTERVAL_MS`)**: Set to `3,000ms` when a sync cycle is in progress [src/routes/automation-git-sync.tsx:27-32]().
- **Idle Polling (`IDLE_POLL_INTERVAL_MS`)**: Set to `15,000ms` during steady state [src/routes/automation-git-sync.tsx:27-32]().
- **Sync Activity State Machine**: Tracks `idle`, `running`, `succeeded`, and `failed` states by monitoring changes to `last_synced_at` and `last_error_at` timestamps [src/routes/automation-git-sync.tsx:34-50]().

### Natural Language to Code Entity Space: Automation Git Sync Route
This diagram bridges the frontend route state management with the underlying hooks and API services.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction[""User clicks 'Sync Now' or views Git Sync page""]
    end

    subgraph "Code Entity Space (automation-git-sync.tsx)"
        Route["AutomationGitSync()"]
        Permissions["useAutomationPermissions()"]
        Health["useAutomationHealth()"]
        Status["useGitSyncStatus()"]
        Trigger["useTriggerGitSync()"]
        
        Route --> Permissions
        Route --> Health
        Route --> Status
        Route --> Trigger
    end

    subgraph "API / Service Space"
        AutomationService["AutomationService.getGitSyncStatus()"]
        Status --> AutomationService
    end

    UserAction --> Route
```
Sources: [src/routes/automation-git-sync.tsx:52-117](), [src/hooks/query/use-git-sync.ts]()

### Error Handling & Unsupported Backends
- **Unsupported APIs**: If an automation backend predates the Git Sync API and returns a `404 Not Found`, the route renders `GitSyncUnsupportedState` rather than a generic error panel [src/routes/automation-git-sync.tsx:162-174]().
- **Permissions Check**: Enforces organization-level permissions via `useAutomationPermissions()` to ensure only authorized admins can view or manage sync settings [src/routes/automation-git-sync.tsx:58-60]().

Sources: [src/routes/automation-git-sync.tsx:52-190](), [__tests__/routes/automation-git-sync.test.tsx:134-176]()

---

## Key Functions and Classes

| Entity | Location | Role |
| :--- | :--- | :--- |
| `parseGitRemoteUrl` | `[src/utils/parse-git-remote-url.ts]()` | Parses and normalizes Git remote URLs into host, repository, and provider info. |
| `GitSyncOverviewSection` | `[src/components/features/automations/git-sync/git-sync-overview-section.tsx]()` | UI component showing sync status, repository links, and sync controls. |
| `GitSyncConfigForm` | `[src/components/features/automations/git-sync/git-sync-config-form.tsx]()` | Form for editing repository URL, branch, path, and credentials. |
| `AutomationGitSync` | `[src/routes/automation-git-sync.tsx]()` | Page route managing polling, activity state, permissions, and error boundaries. |
| `AutomationService` | `[src/api/automation-service/automation-service.api.ts]()` | API client handling `getGitSyncStatus`, `updateGitSyncConfig`, and `triggerGitSync`. |

Sources: [src/utils/parse-git-remote-url.ts:93-121](), [src/components/features/automations/git-sync/git-sync-overview-section.tsx:81-88](), [src/routes/automation-git-sync.tsx:52-60]()

---

# Page: Skills and Extensions

# Skills and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/routes/skills-settings.test.tsx](__tests__/routes/skills-settings.test.tsx)
- [__tests__/utils/skill-key.test.ts](__tests__/utils/skill-key.test.ts)
- [src/routes/skills-settings.tsx](src/routes/skills-settings.tsx)
- [src/utils/skill-key.ts](src/utils/skill-key.ts)

</details>



## Purpose and Scope

The **Skills and Extensions** system provides the architecture for discovering, managing, and extending agent capabilities within OpenHands. It bridges the gap between core agent execution logic and external tools, specialized knowledge, specialized environments, and standardized protocol servers. 

The system is organized into four primary pillars:
- **Skills**: Fine-grained capabilities, knowledge files, and tool triggers managed via `SkillsSettingsScreen` [src/routes/skills-settings.tsx:45-130]().
- **Plugins**: Extension bundles combining scripts, skills, and dependencies managed via `SkillsPluginsScreen` [src/routes/skills-plugins.tsx:38-125]().
- **MCP Marketplace**: Standardized third-party tool integrations via the Model Context Protocol managed via `MCPPage` [src/routes/mcp.tsx:42-171]().
- **Canvas Extensions**: Local frontend and runtime extensions managed via `CanvasExtensionsScreen` [src/routes/canvas-extensions.tsx:41-126]().

Since this is a parent page, it provides a high-level architectural overview. For detailed implementation mechanics, refer to the child pages:
- [Skills System](#10.1)
- [Plugins System](#10.2)
- [MCP Marketplace](#10.3)
- [Canvas Extensions](#10.4)

Sources: [src/routes/skills-settings.tsx:45-130](), [src/routes/skills-plugins.tsx:38-125](), [src/routes/mcp.tsx:42-171](), [src/routes/canvas-extensions.tsx:41-126]()

---

## Extensions Navigation and Discovery

The `ExtensionsNavigation` component acts as the primary sidebar hub for navigating between extension domains on desktop layouts [src/components/features/skills/extensions-navigation.tsx:75-92](). It renders distinct navigation links (`EXTENSIONS_NAV_ITEMS`) for MCP Servers, Skills, Plugins, and Apps [src/components/features/skills/extensions-navigation.tsx:31-73]().

### Extension Availability by Backend

Backend type (`local` vs `cloud`) determines feature availability. For instance, cloud backends redirect the **Skills** link to an external cloud settings host and hide local-only **Plugins** and **Apps** [src/components/features/skills/extensions-navigation.tsx:19-21](), [src/components/features/skills/extensions-navigation.tsx:94-148]().

| Extension Type | Local Backend | Cloud Backend |
| :--- | :--- | :--- |
| **MCP Servers** | Available in-app (`/mcp`) [src/components/features/skills/extensions-navigation.tsx:31-37]() | Available in-app [__tests__/components/features/skills/extensions-navigation.test.tsx:182-192]() |
| **Skills** | In-app settings (`/skills`) [src/components/features/skills/extensions-navigation.tsx:38-43]() | External Cloud link (`/settings/skills`) [src/components/features/skills/extensions-navigation.tsx:125-147]() |
| **Plugins** | Full management (`/plugins`) [src/components/features/skills/extensions-navigation.tsx:44-66]() | **Hidden** [src/components/features/skills/extensions-navigation.test.tsx:167-180]() |
| **Apps (Canvas Extensions)** | Local management (`/apps`) [src/components/features/skills/extensions-navigation.tsx:67-73]() | **Hidden** [src/components/features/skills/extensions-navigation.test.tsx:167-180]() |

### Navigation Flow: Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction[""User clicks extension sidebar item""]
        CloudCheck[""Determine if active backend is cloud or local""]
    end

    subgraph "Code Entity Space"
        Nav[ExtensionsNavigation]
        Links[ExtensionsNavigationLinks]
        BackendContext[useActiveBackendContext]
        RouteMcp[MCPPage]
        RouteSkills[SkillsSettingsScreen]
        RoutePlugins[SkillsPluginsScreen]
        RouteApps[CanvasExtensionsScreen]
    end

    UserAction --> Nav
    Nav --> Links
    Links --> BackendContext
    BackendContext -->|isCloudBackend| CloudCheck
    CloudCheck -->|"/mcp"| RouteMcp
    CloudCheck -->|"/skills (external)"| RouteSkills
    BackendContext -->|isLocalBackend| RoutePlugins
    BackendContext -->|isLocalBackend| RouteApps
```
Sources: [src/components/features/skills/extensions-navigation.tsx:31-148](), [__tests__/components/features/skills/extensions-navigation.test.tsx:146-192]()

---

## Skills System Overview

The **Skills System** manages domain-specific instructions, markdown documentation, and prompt triggers for agents. The interface is hosted at `SkillsSettingsScreen` [src/routes/skills-settings.tsx:45-130]() and utilizes `useSkillCatalog` and `useSkills` hooks to fetch catalog entries and user-configured skills [src/routes/skills-settings.tsx:52-56](). 

To reconcile duplicate skill names across local paths and bundled catalogs, the utility `getSkillKey` incorporates skill source paths [src/utils/skill-key.ts:11-14](). Users can search, filter via facet groups (`buildSkillFacetGroups`), and toggle individual skills using `useSkillEnablement` [src/routes/skills-settings.tsx:57]().

For detailed information on skill configuration files, schema formatting, and chat invocation, see [Skills System](#10.1).

Sources: [src/routes/skills-settings.tsx:45-130](), [src/utils/skill-key.ts:11-14](), [__tests__/utils/skill-key.test.ts:14-42]()

---

## Plugins System Overview

The **Plugins System** handles extension modules that bundle custom execution logic and dependencies. Managed via `SkillsPluginsScreen` [src/routes/skills-plugins.tsx:38-125](), it reconciles marketplace definitions with locally installed plugins [src/routes/skills-plugins.tsx:60-63]().

Key hooks power plugin mutation workflows:
- `useInstallPlugin` and `useUninstallPlugin` [src/routes/skills-plugins.tsx:49-51]() manage installation lifecycle.
- `useSetPluginEnabled` [src/routes/skills-plugins.tsx:23]() controls active status.
- `useRefreshPlugin` [src/routes/skills-plugins.tsx:25]() syncs updates.

For detailed information on plugin cards, detail modals, and view models, see [Plugins System](#10.2).

Sources: [src/routes/skills-plugins.tsx:20-53](), [src/routes/skills-plugins.tsx:60-125]()

---

## MCP Marketplace Overview

The Model Context Protocol (MCP) Marketplace (`MCPPage`) allows users to discover, configure, and install standardized tool servers (`MCPServerConfig`) [src/routes/mcp.tsx:42-171](). 

MCP configurations are stored in settings (`settings.mcp_config`) and are forwarded to agent subprocesses at session creation time [src/routes/mcp.tsx:55-58]().

### MCP Installation Flow: Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserSelect[""User clicks marketplace tile or adds custom server""]
        UserConfig[""Provide secret credentials & parameters""]
    end

    subgraph "Code Entity Space"
        Page[MCPPage]
        Modal[InstallServerModal]
        UpdateHook[useUpdateMcpServer]
        McpServiceApi[McpService]
        SettingsApi[SettingsService]
    end

    UserSelect --> Page
    Page --> Modal
    Modal --> UserConfig
    UserConfig --> McpServiceApi
    McpServiceApi -->|Validation Success| UpdateHook
    UpdateHook --> SettingsApi
```
Sources: [src/routes/mcp.tsx:42-171](), [__tests__/routes/mcp-page.test.tsx:47-108]()

For detailed instructions on custom server editing, credential redaction, and marketplace utilities, see [MCP Marketplace](#10.3).

---

## Canvas Extensions Overview

The **Canvas Extensions** system enables frontend and runtime extensions within Agent Canvas (`CanvasExtensionsScreen`) [src/routes/canvas-extensions.tsx:41-126](). It allows installing, enabling, refreshing, and uninstalling custom extension modules when connected to a local backend (`backend.kind === "local"`) [src/routes/canvas-extensions.tsx:52-56]().

When extensions are unsupported or unavailable on cloud backends, `CanvasExtensionsUnsupportedError` is thrown [src/routes/canvas-extensions.tsx:136-150]().

For detailed information on extension runtimes, cards, and mutation hooks, see [Canvas Extensions](#10.4).

Sources: [src/routes/canvas-extensions.tsx:41-150]()

---

## Child Pages Reference

| Child Page | Description |
| :--- | :--- |
| [Skills System](#10.1) | Managing core agent behaviors, filtering, and preferences. |
| [Plugins System](#10.2) | Plugin installation, file viewing, and local discovery. |
| [MCP Marketplace](#10.3) | Standardized tool integration via Model Context Protocol. |
| [Canvas Extensions](#10.4) | Frontend and runtime extensions management. |

Sources: [src/components/features/skills/extensions-navigation.tsx:31-73]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/verify-openhands/references/feature-map/F18-skills.md](.agents/skills/verify-openhands/references/feature-map/F18-skills.md)
- [.agents/skills/verify-openhands/references/feature-map/F21-automations-dashboard.md](.agents/skills/verify-openhands/references/feature-map/F21-automations-dashboard.md)
- [__tests__/routes/skills-settings.test.tsx](__tests__/routes/skills-settings.test.tsx)
- [__tests__/utils/skill-key.test.ts](__tests__/utils/skill-key.test.ts)
- [src/routes/skills-settings.tsx](src/routes/skills-settings.tsx)
- [src/utils/skill-key.ts](src/utils/skill-key.ts)

</details>



The Skills System provides a centralized mechanism for discovering, managing, and loading agent capabilities. Skills are reusable code snippets, instructions, or knowledge bases that extend agent capabilities through keyword or task-based triggers. The system coordinates between the frontend (Agent Canvas), the agent-server (executing inside sandboxes), and a bundled catalog of public skills.

## System Architecture

The architecture uses a multi-tiered discovery model where skills are aggregated from local files, remote organization repositories, and a build-time snapshot of public skills.

### Natural Language to Code Entity Space: Architecture

```mermaid
graph TB
    subgraph "Frontend Space src"
        UI["SkillsSettingsScreen<br/>(routes/skills-settings.tsx)"]
        Hook["useSkills hook<br/>(hooks/query/use-skills.ts)"]
        Service["SkillsService<br/>(api/skills-service.ts)"]
        Modal["SkillsModal<br/>(conversation-panel/skills-modal.tsx)"]
        
        UI --> Hook
        Modal --> Hook
        Hook --> Service
    end
    
    subgraph "Skill Sources"
        Public["Public Catalog<br/>(@openhands/extensions/skills)"]
        Local[".agents/skills/ in Workspace"]
        User["~/.openhands/cache/skills"]
        Cloud["Cloud Skills API"]
    end
    
    Service -->|"Build-time Import"| Public
    Service -->|"SkillsClient.getSkills()"| Local
    Service -->|"fetchCloudSkills()"| Cloud
    
    subgraph "Persistence"
        Pref["AppPreferences.disabled_skills"]
    end
    
    UI -->|"useSaveSettings()"| Pref
```

**Sources:** [src/api/skills-service.ts:1-67](), [src/routes/skills-settings.tsx:45-123](), [src/components/features/conversation-panel/skills-modal.tsx:30-48]()

---

## Skill Key Utilities

To reliably distinguish between skills that share the same name across different scopes (such as a local personal skill and a bundled public skill, or two local skills at different absolute paths), the system utilizes a unique key generation utility function `getSkillKey` [src/utils/skill-key.ts:11-14]().

```typescript
export function getSkillKey(skill: SkillInfo): string {
  const source = skill.source?.trim();
  return source ? `${source}#${skill.name}` : skill.name;
}
```

This prevents duplicate key collision errors during React list reconciliation [src/utils/skill-key.ts:4-10]().

### Natural Language to Code Entity Space: Skill Key Resolution

```mermaid
graph LR
    subgraph "Natural Language Concept"
        ScopeConcept["'Local skill vs bundled skill of same name'"]
        PathConcept["'Personal path vs project path'"]
    end

    subgraph "Code Entity"
        GetSkillKey["getSkillKey(skill: SkillInfo)<br/>(src/utils/skill-key.ts)"]
        SourceTrim["skill.source?.trim()"]
        KeyOutput["`${source}#${skill.name}` or `skill.name`"]
    end

    ScopeConcept --- GetSkillKey
    PathConcept --- SourceTrim
    SourceTrim --- KeyOutput
```

**Sources:** [src/utils/skill-key.ts:1-14](), [__tests__/utils/skill-key.test.ts:1-42]()

---

## Skill Discovery and Loading

Skills are loaded from multiple scopes. When skills with the same name exist in multiple sources, the system categorizes them by scope to help users understand their origin.

### Skill Scopes and Priority

| Scope | Location | Description |
|-------|----------|-------------|
| **Public** | `@openhands/extensions` | Immutable build-time snapshot bundled with the frontend [src/api/skills-service.ts:26-34](). |
| **User/Personal** | `~/.openhands/cache/skills` | User-specific skills stored in the local home directory. |
| **Project/Repo** | `.agents/skills/` | Project-specific skills bundled within the active workspace [src/api/agent-server-config.ts:6-7](). |
| **Cloud** | Remote Backend | Managed skills provided by the OpenHands Cloud platform [src/api/skills-service.ts:38-40](). |

### Skills Service API

The `SkillsService` class acts as the primary orchestrator for skill retrieval. It differentiates between Cloud and Local backends:

- **Cloud Mode**: Directly calls `fetchCloudSkills()` to retrieve managed skills [src/api/skills-service.ts:38-40]().
- **Local Mode**: Combines the bundled `PUBLIC_SKILLS` catalog with local skills fetched from the agent-server via the `SkillsClient` from `@openhands/typescript-client` [src/api/skills-service.ts:46-63]().

**Sources:** [src/api/skills-service.ts:12-65](), [src/components/features/conversation-panel/skills-modal.tsx:24-28]()

---

## UI Components and Data Flow

### Skills Settings Route (`/skills`)
The `SkillsSettingsScreen` route provides a full-page management interface for discovering and enabling/disabling skills [src/routes/skills-settings.tsx:45-144]().

- **SkillCard**: Displays skill metadata including `description`, `source`, `triggers`, and `type` [__tests__/routes/skills-settings.test.tsx:151-201]().
- **SkillsToolbar**: Provides search and filter capabilities [src/components/features/skills/skills-toolbar.tsx:1-22]().
- **Search and URL Sync**: The route uses `useSearchParams` to synchronize the query parameter (`q`) with the search input via a debounced write (`SEARCH_URL_SYNC_DELAY_MS = 300`) to prevent excessive history stack entries [src/routes/skills-settings.tsx:43-122]().

```typescript
  React.useEffect(() => {
    const current = searchParams.get(SKILL_FILTER_QUERY_PARAM) ?? "";
    if (current === queryInput) return undefined;

    const timeout = setTimeout(() => {
      lastWrittenQuery.current = queryInput;
      setSearchParams(
        (previous) => {
          const next = new URLSearchParams(previous);
          if (queryInput) {
            next.set(SKILL_FILTER_QUERY_PARAM, queryInput);
          } else {
            next.delete(SKILL_FILTER_QUERY_PARAM);
          }
          return next;
        },
        { replace: true },
      );
    }, SEARCH_URL_SYNC_DELAY_MS);

    return () => clearTimeout(timeout);
  }, [queryInput, searchParams, setSearchParams]);
```

**Sources:** [src/routes/skills-settings.tsx:41-144](), [__tests__/routes/skills-settings.test.tsx:1-206]()

### Skills Modal
The `SkillsModal` is accessible from the conversation panel, allowing users to view skills currently active in their session.

- **Filtering & Grouping**: The modal uses `useSkillEnabledFilter` to check `AppPreferences` and `groupSkillsByScope` to categorize skills into Project, Personal, and Public sections [src/components/features/conversation-panel/skills-modal.tsx:30-57]().

**Sources:** [src/components/features/conversation-panel/skills-modal.tsx:30-122]()

### Skill Launch in Chat
Skills can be launched directly into a conversation or pre-filled into the Home composer using action hooks and the conversation store.

- **Message Dispatch**: Interacts with `useConversationStore` to queue message payloads targeting active conversations or the home composer [src/hooks/chat/use-chat-input-logic.ts:43-50]().

**Sources:** [src/hooks/chat/use-chat-input-logic.ts:43-50](), [__tests__/components/features/skills/skill-detail-modal.test.tsx:147-172]()

---

## Hooks and State Management

- **useSkills**: A TanStack Query hook that fetches the aggregate list of all available skills for the settings page.
- **useConversationSkills**: A specialized hook that scopes the skill catalog to the active conversation's workspace, ensuring the UI matches the agent's runtime capabilities [src/components/features/conversation-panel/skills-modal.tsx:38-44]().
- **useSkillEnablement / useSkillEnabledFilter**: Manages the `disabled_skills` and `enabled_skills` preference configurations derived from `AppPreferences` [src/components/features/conversation-panel/skills-modal.tsx:49-52]().

**Sources:** [src/routes/skills-settings.tsx:41-57](), [src/components/features/conversation-panel/skills-modal.tsx:38-52]()

---

# Page: Plugins System

# Plugins System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/automations/detail/run-logs-modal.test.tsx](__tests__/components/automations/detail/run-logs-modal.test.tsx)
- [__tests__/components/features/conversation-panel/conversation-lg-modals-viewport.test.tsx](__tests__/components/features/conversation-panel/conversation-lg-modals-viewport.test.tsx)
- [__tests__/themes/color-themes.test.tsx](__tests__/themes/color-themes.test.tsx)
- [src/components/features/automations/built-in-integration-choice-modal.tsx](src/components/features/automations/built-in-integration-choice-modal.tsx)
- [src/components/features/automations/import-automation-modal.tsx](src/components/features/automations/import-automation-modal.tsx)
- [src/components/features/conversation-panel/advanced-conversation-options-modal.tsx](src/components/features/conversation-panel/advanced-conversation-options-modal.tsx)
- [src/components/features/conversation-panel/hooks-modal.tsx](src/components/features/conversation-panel/hooks-modal.tsx)
- [src/components/features/conversation-panel/plugins-modal.tsx](src/components/features/conversation-panel/plugins-modal.tsx)
- [src/components/features/conversation-panel/skills-modal.tsx](src/components/features/conversation-panel/skills-modal.tsx)

</details>



The Plugins System provides a mechanism for discovering, installing, and managing extensions that enhance agent capabilities. It reconciles a dynamic marketplace catalog with locally-installed plugins and ambient "local" plugins found in the user's environment.

---

## 1. Architecture and Data Flow

The frontend interacts with the plugin system through two primary service layers: `PluginsService` for read-only discovery and file inspection [src/api/plugins-service.ts:1-150](), and `PluginsManagementService` for lifecycle operations like installation and enabling/disabling [src/api/plugins-management-service.ts:1-136]().

### Plugin Reconciliation Model
The system uses `buildPluginsViewModel` to merge data from three distinct sources into a unified UI state [src/components/features/plugins/build-plugins-view-model.ts:51-130]().

| Source | Entity Type | Role | Code Reference |
| :--- | :--- | :--- | :--- |
| **Marketplace** | `MarketplacePlugin` | Remote catalog of available plugins | [src/api/plugins-service.ts:21-31]() |
| **Installed** | `InstalledPluginInfo` | Plugins explicitly installed to disk | [src/api/plugins-management-service.ts:13-25]() |
| **Local** | `LocalPlugin` | Ambient plugins discovered in workspace paths | [src/api/plugins-service.ts:41-48]() |

### Diagram: Plugin Reconciliation Architecture
The following diagram bridges natural language concepts of plugin discovery to their concrete code entities and service functions in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Marketplace["Remote Marketplace Catalog"]
        NL_Installed["Locally Installed Plugins"]
        NL_Local["Ambient Local Plugins"]
    end

    subgraph "CodeEntitySpace"
        PC["PluginsService.getPluginsMarketplace()"]
        PMC["PluginsManagementService.listInstalledPlugins()"]
        LP["PluginsService.getLocalPlugins()"]
        VM["buildPluginsViewModel()"]
        PVM["PluginViewModel"]
    end

    NL_Marketplace --> PC
    NL_Installed --> PMC
    NL_Local --> LP
    PC --> VM
    PMC --> VM
    LP --> VM
    VM --> PVM
    
    PVM -- "installed=true" --> IC["PluginCard (Installed)"]
    PVM -- "installed=false, isLocal=false" --> AC["PluginCard (Available)"]
    PVM -- "isLocal=true" --> LC["PluginCard (Local)"]
```
Sources: [src/components/features/plugins/build-plugins-view-model.ts:51-130](), [src/api/plugins-service.ts:67-117](), [src/api/plugins-management-service.ts:13-25]()

---

## 2. Frontend Components and Routing

### SkillsPluginsScreen (`/settings/skills/plugins`)
The main route orchestrates the fetching of plugin data using TanStack Query hooks (`usePluginsMarketplace`, `usePlugins`, and `useLocalPlugins`) [__tests__/routes/plugins-page.test.tsx:5-10]().

- **PluginsToolbar**: Provides real-time free-text search input and status filtering (`all`, `installed`, `available`, `local`) [src/components/features/plugins/plugins-toolbar.tsx:14-97]().
- **PluginCard**: Renders individual plugin metadata, source paths, version pills, and action buttons (`CirclePlusCheckToggle` for installed plugins or `BrandButton` for marketplace installs) [src/components/features/plugins/plugin-card.tsx:25-132]().
- **PluginDetailModal**: Provides a comprehensive modal view displaying the plugin description, source metadata, bundled tools/skills, and an integrated file inspection section [src/components/features/plugins/plugin-detail-modal.tsx:26-141]().

Sources: [src/components/features/plugins/plugins-toolbar.tsx:1-98](), [src/components/features/plugins/plugin-card.tsx:1-133](), [src/components/features/plugins/plugin-detail-modal.tsx:1-181]()

---

## 3. API and Service Layer

### PluginsService
Handles read-only communication with the `PluginsClient` and `FileClient` from the `@openhands/typescript-client` [src/api/plugins-service.ts:1-66]().

- `getPluginsMarketplace()`: Fetches the dynamic catalog [src/api/plugins-service.ts:76-91]().
- `getLocalPlugins()`: Fetches ambient plugins found in user directories [src/api/plugins-service.ts:104-117]().
- `getPluginFileContent(basePath, relativePath)`: Downloads a specific file and evaluates binary safety via null-byte inspection heuristics [src/api/plugins-service.ts:56-65](), [src/api/plugins-service.ts:127-147]().

### PluginsManagementService
Drives mutation endpoints on the agent-server [src/api/plugins-management-service.ts:1-135]().

- `installPlugin(request)`: Installs a plugin from a git or local source [src/api/plugins-management-service.ts:92-101]().
- `setPluginEnabled(name, enabled)`: Toggles automatic loading into new conversations [src/api/plugins-management-service.ts:103-113]().
- `uninstallPlugin(name)`: Removes an installed plugin [src/api/plugins-management-service.ts:115-122]().
- `refreshPlugin(name)`: Triggers a re-pull or re-load of an installed plugin [src/api/plugins-management-service.ts:124-133]().

### Diagram: Plugin Mutation and File Inspection Architecture
The diagram below bridges natural language user operations (mutations and file inspection) to their corresponding code entity implementations.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Install["Install Remote or Local Plugin"]
        NL_Toggle["Enable or Disable Plugin"]
        NL_Inspect["Inspect Plugin Source Files"]
    end

    subgraph "CodeEntitySpace"
        UIP["useInstallPlugin()"]
        UIM["useSetPluginEnabled()"]
        UIC["usePluginFileContent()"]
        PMS_Inst["PluginsManagementService.installPlugin()"]
        PMS_Tog["PluginsManagementService.setPluginEnabled()"]
        PS_File["PluginsService.getPluginFileContent()"]
    end

    NL_Install --> UIP
    UIP --> PMS_Inst
    NL_Toggle --> UIM
    UIM --> PMS_Tog
    NL_Inspect --> UIC
    UIC --> PS_File
```
Sources: [src/api/plugins-management-service.ts:92-113](), [src/api/plugins-service.ts:127-147](), [src/hooks/mutation/use-install-plugin.ts:20-45]()

---

## 4. Plugin Mutation Hooks

State modifications are encapsulated in TanStack Query mutation hooks that handle cache invalidation and user toast feedback [src/hooks/mutation/use-install-plugin.ts:1-46](), [src/hooks/mutation/use-uninstall-plugin.ts]().

- **`useInstallPlugin`**: Invokes `PluginsManagementService.installPlugin`, invalidates installed and marketplace query keys, and handles `409 Conflict` errors by prompting the user to update or uninstall via the detail modal [src/hooks/mutation/use-install-plugin.ts:20-45]().
- **`useRefreshPlugin`**: Re-installs an app from its recorded source coordinates (`force=true`) [__tests__/hooks/mutation/use-install-canvas-extension.test.ts:54-72]().
- **`useSetPluginEnabled`**: Updates the enabled/disabled state of installed plugins [__tests__/routes/plugins-page.test.tsx:150-166]().
- **`useUninstallPlugin`**: Removes installed plugins and triggers query refetching [__tests__/routes/plugins-page.test.tsx:168-187]().

Sources: [src/hooks/mutation/use-install-plugin.ts:1-46](), [__tests__/hooks/mutation/use-plugin-mutations.test.ts:1-172]()

---

## 5. Plugin Launch Modal and Routing

Plugins can be launched directly into a new conversation session via the `/launch` route and `PluginLaunchModal` [__tests__/routes/launch.test.tsx:1-154]().

- **Query Parameter Parsing**: Decodes base64-encoded plugin specs (`?plugins=...`) or simple query parameters (`?plugin_source=...&plugin_ref=...`) [__tests__/routes/launch.test.tsx:63-146]().
- **Security Sanitization**: Sanitizes incoming launch messages to prevent XSS injection or malicious payload execution before initializing conversation creation [__tests__/routes/launch.test.tsx:156-190]().

Sources: [__tests__/routes/launch.test.tsx:1-190](), [src/utils/plugin-launch-url.ts:1-17]()

---

## 6. Constraints and Error Handling

- **Local Backend Constraint**: Most plugin management and file reading features require direct filesystem access, restricting them to local backend configurations [src/api/plugins-management-service.ts:71-75]().
- **De-duplication**: If a plugin is discovered as both local and installed, the managed installed entry takes precedence in `buildPluginsViewModel` [src/components/features/plugins/build-plugins-view-model.ts:98-101]().
- **Error Formatting**: API failures utilize `getApiErrorMessage` and `displayApiErrorToast` to extract FastAPI validation errors or server exception details cleanly without exposing raw transport text [src/utils/api-error-message.ts:70-113](), [src/utils/custom-toast-handlers.tsx:125-132]().

Sources: [src/utils/api-error-message.ts:70-113](), [src/utils/custom-toast-handlers.tsx:125-132](), [src/components/features/plugins/build-plugins-view-model.ts:51-130]()

---

# Page: MCP Marketplace

# MCP Marketplace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [__tests__/components/manifest/manifest-setup-dialog.test.tsx](__tests__/components/manifest/manifest-setup-dialog.test.tsx)
- [__tests__/manifests/manifest-validation.test.ts](__tests__/manifests/manifest-validation.test.ts)
- [__tests__/utils/automation-catalog.test.ts](__tests__/utils/automation-catalog.test.ts)
- [__tests__/utils/recommended-automation-rail.test.ts](__tests__/utils/recommended-automation-rail.test.ts)
- [src/api/cloud/settings-service.api.ts](src/api/cloud/settings-service.api.ts)
- [src/components/features/automations/recommended-automations-launcher.tsx](src/components/features/automations/recommended-automations-launcher.tsx)
- [src/components/features/automations/recommended-automations-rail.tsx](src/components/features/automations/recommended-automations-rail.tsx)
- [src/components/features/automations/unlikely-integration-notice-modal.tsx](src/components/features/automations/unlikely-integration-notice-modal.tsx)
- [src/hooks/query/use-native-git-integrations.ts](src/hooks/query/use-native-git-integrations.ts)

</details>



The MCP Marketplace provides a user interface for discovering, installing, and managing Model Context Protocol (MCP) servers and pre-built automations that leverage these servers. It serves as the primary extension catalog within Agent Canvas, allowing users to expand agent capabilities with tools like Slack, GitHub, Linear, and Tavily.

Sources: [src/components/features/mcp-page/marketplace-section.tsx:1-73](), [src/utils/mcp-marketplace-utils.ts:1-184]()

## Architecture and Data Flow

The marketplace is built on top of static catalogs defined in the `@openhands/extensions` package (`INTEGRATION_CATALOG` and `AUTOMATION_CATALOG`). It bridges these static definitions with the active runtime state (installed servers and secrets) managed by `SettingsService` and `McpService`.

### Marketplace Discovery and Code Mapping

The following diagram bridges natural language discovery concepts to the exact code entities implementing the MCP marketplace architecture.

Title: "MCP Marketplace Architecture & Code Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["ExtensionCatalogs"]
        N2["MarketplaceUIGrid"]
        N3["AutomationLauncher"]
        N4["ServerMatchingValidation"]
    end

    subgraph "Code Entity Space"
        IC["INTEGRATION_CATALOG"]
        AC["AUTOMATION_CATALOG"]
        MS["MarketplaceSection"]
        MC["MarketplaceCard"]
        RAL["RecommendedAutomationsLauncher"]
        UTILS["mcpMarketplaceUtils"]
    end

    N1 --> IC
    N1 --> AC
    N2 --> MS
    N2 --> MC
    N3 --> RAL
    N4 --> UTILS

    IC --> MS
    AC --> RAL
    MS --> MC
    MC -.-> UTILS
    RAL -.-> UTILS
```
Sources: [src/components/features/mcp-page/marketplace-section.tsx:1-73](), [src/components/features/automations/recommended-automations-launcher.tsx:1-45](), [src/utils/mcp-marketplace-utils.ts:1-184]()

## Key Components

### Marketplace UI Components

*   **`MarketplaceSection`**: The top-level container for the MCP library. It handles filtering and sorting entries by popularity using `getMarketplaceEntriesByPopularity` [src/components/features/mcp-page/marketplace-section.tsx:32-35](), [src/utils/mcp-marketplace-utils.ts:9-10]().
*   **`MarketplaceCard`**: Renders an individual integration from the catalog. It displays the transport type (e.g., `STDIO`, `HTTP`, `SSE`) and provides an add toggle button [src/components/features/mcp-page/marketplace-card.tsx:24-36](), [src/components/features/mcp-page/marketplace-card.tsx:72-82]().
*   **`McpLogoBadge`**: A specialized component for rendering integration logos. It handles remote URLs from the catalog, falling back to bundled local icons or a default bot icon if the remote URL fails to load [src/components/features/mcp-page/mcp-logo-badge.tsx:32-79]().
*   **`McpLogoStackBadge`**: Used in automation cards to show multiple integrations at once. It supports different layouts: single logo, overlapping pair, or a 2x2 quadrant grid for multiple logos [src/components/features/mcp-page/mcp-logo-stack-badge.tsx:40-106]().
*   **`InstalledServerCard`**: Displays servers currently configured in `mcp_config`. It shows real-time health status via `McpServerHealthSection` and allows toggling the server's enabled state without deleting the configuration [src/components/features/mcp-page/installed-server-card.tsx:49-142]().
*   **`InstalledServersSection`**: Renders the list of installed MCP servers or empty state handlers when search queries yield no matches [src/components/features/mcp-page/installed-servers-section.tsx:27-85]().

Sources: [src/components/features/mcp-page/marketplace-section.tsx:1-73](), [src/components/features/mcp-page/marketplace-card.tsx:1-91](), [src/components/features/mcp-page/mcp-logo-badge.tsx:1-82](), [src/components/features/mcp-page/mcp-logo-stack-badge.tsx:1-106](), [src/components/features/mcp-page/installed-server-card.tsx:1-142](), [src/components/features/mcp-page/installed-servers-section.tsx:1-85]()

## Recommended Automations Launcher

The `RecommendedAutomationsLauncher` surfaces MCP-backed automations. It manages the complex state of ensuring all required MCP servers are installed before launching a conversation [src/components/features/automations/recommended-automations-launcher.tsx:86-162]().

*   **Dependency Resolution**: It uses `getRequiredEntries` to determine which catalog integrations are needed for a specific automation [src/components/features/automations/recommended-automations-launcher.tsx:64-68]().
*   **Install Queue**: If dependencies are missing, it populates an `installQueue` and presents the `InstallServerModal` to the user before proceeding [src/components/features/automations/recommended-automations-launcher.tsx:111-112](), [src/components/features/automations/recommended-automations-launcher.tsx:25-25]().
*   **Conversation Injection**: Once dependencies are met, it creates a new conversation and injects a specialized prompt to trigger the automation workflow [src/components/features/automations/recommended-automations-launcher.tsx:139-165]().

Sources: [src/components/features/automations/recommended-automations-launcher.tsx:1-173](), [src/components/features/automations/recommended-automations-section.tsx:1-100]()

## Implementation Utilities

The `src/utils/mcp-marketplace-utils.ts` file contains core logic for matching catalog entries against runtime configuration.

| Function | Purpose |
| :--- | :--- |
| `getMcpMarketplaceCatalog` | Filters the raw integration catalog for entries that support MCP [src/utils/mcp-marketplace-utils.ts:110-114](). |
| `findInstalledEntryMatch` | Checks if a specific catalog entry is already configured in the user's `MCPServerConfig` list [src/utils/mcp-marketplace-utils.ts:175-184](). |
| `urlsMatch` | A defensive URL comparison utility that ignores trailing slashes and query parameters when matching HTTP/SSE servers [src/utils/mcp-marketplace-utils.ts:145-159](). |
| `isMcpInstallableEntry` | Determines if a catalog entry has connection options compatible with the current backend [src/utils/mcp-marketplace-utils.ts:122-124](). |
| `getInstallableMcpConnectionOption` | Prefers local-compatible transports (like `stdio`) over provider-hosted OAuth for local backends [src/utils/mcp-marketplace-utils.ts:66-70](). |

Sources: [src/utils/mcp-marketplace-utils.ts:1-210]()

## Data Flow: Automation Launch Sequence

The following diagram bridges the automation launch requirements to code execution pathways within `RecommendedAutomationsLauncher` and `mcp-marketplace-utils.ts`.

Title: "Automation Launch & Dependency Resolution Sequence"
```mermaid
sequenceDiagram
    participant User as "User"
    participant RAL as "RecommendedAutomationsLauncher"
    participant UTILS as "mcpMarketplaceUtils"
    participant API as "useCreateConversation"
    
    User->>RAL: "ClickAutomationCard"
    RAL->>UTILS: "getRequiredEntries"
    alt MissingDependencies
        RAL->>User: "ShowInstallServerModal"
        User->>RAL: "CompleteInstallation"
    end
    RAL->>API: "mutatePrompt"
    API-->>RAL: "ConversationId"
    RAL->>RAL: "NavigateToConversation"
```
Sources: [src/components/features/automations/recommended-automations-launcher.tsx:64-162](), [src/utils/mcp-marketplace-utils.ts:175-184]()

## Extensions Catalog Constants

The marketplace is driven by two primary catalogs imported from `@openhands/extensions`:

1.  **`INTEGRATION_CATALOG`**: Contains definitions for tools like Slack, GitHub, and Linear. It includes metadata like `logoUrl`, `docsUrl`, and `connectionOptions` [__tests__/constants/extensions-catalogs.test.ts:3-11]().
2.  **`AUTOMATION_CATALOG`**: Contains pre-defined agent workflows. Each automation maps to one or more `integrationIds` from the integration catalog [__tests__/constants/extensions-catalogs.test.ts:2-15]().

Sources: [__tests__/constants/extensions-catalogs.test.ts:1-40](), [src/components/features/automations/recommended-automations-section.tsx:6-12]()

---

# Page: Canvas Extensions

# Canvas Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/features/canvas-extensions/canvas-extensions-runtime.test.tsx](src/components/features/canvas-extensions/canvas-extensions-runtime.test.tsx)
- [src/components/features/canvas-extensions/canvas-extensions-runtime.tsx](src/components/features/canvas-extensions/canvas-extensions-runtime.tsx)
- [src/hooks/use-app-title.test.tsx](src/hooks/use-app-title.test.tsx)
- [src/hooks/use-app-title.ts](src/hooks/use-app-title.ts)
- [src/routes/canvas-extension-page.tsx](src/routes/canvas-extension-page.tsx)
- [src/routes/root-layout.tsx](src/routes/root-layout.tsx)

</details>



## Purpose and Scope

Canvas Extensions are installable packages that extend the Agent Canvas frontend itself by contributing custom UI elements, routed pages, conversation panels, and rendering logic. Unlike skills and plugins—which modify the behavior and tools available to the OpenHands agent—Canvas Extensions modify the host application interface. 

This document details the architectural implementation of the Canvas Extensions subsystem, including the API client layer (`CanvasExtensionsService`), the extension runtime environment (`CanvasExtensionsRuntimeProvider` in `[src/components/features/canvas-extensions/canvas-extensions-runtime.tsx:115-347]()`), routed pages (`CanvasExtensionPage` in `[src/routes/canvas-extension-page.tsx:1-101]()`), title integration (`useAppTitle` in `[src/hooks/use-app-title.ts:1-43]()`), management mutation hooks, UI components like `CanvasExtensionCard`, and the manifest/fixtures specification.

Sources:
- `specs/canvas-extensions.md:1-20` [specs/canvas-extensions.md]()
- `src/components/features/canvas-extensions/canvas-extensions-runtime.tsx:115-348` [src/components/features/canvas-extensions/canvas-extensions-runtime.tsx]()
- `src/routes/canvas-extension-page.tsx:1-101` [src/routes/canvas-extension-page.tsx]()
- `src/hooks/use-app-title.ts:1-43` [src/hooks/use-app-title.ts]()

---

## Architecture and Service Layer (`canvas-extensions-service`)

The active Agent Server owns and stores all installed extensions. The frontend communicates with the backend via `CanvasExtensionsService` (`[src/api/canvas-extensions-service.ts:1-217]()`), which interfaces with the `/api/canvas-extensions` endpoints.

```mermaid
graph TD
    sub5["UserAction"]
    sub4["CanvasExtensionCard"]
    sub3["useInstallCanvasExtension"]
    sub2["CanvasExtensionsService"]
    sub1["AgentServerBackend"]

    sub5 -->|ClickInstall| sub4
    sub4 -->|TriggerMutation| sub3
    sub3 -->|CallClient| sub2
    sub2 -->|HTTPRequest| sub1

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for extension installation lifecycle.*

Sources:
- `src/api/canvas-extensions-service.ts:1-217` [src/api/canvas-extensions-service.ts]()

---

## Extension Runtime and Loading (`canvas-extensions-runtime`)

Extensions are loaded dynamically at runtime via ES module import. The `CanvasExtensionsRuntimeProvider` (`[src/components/features/canvas-extensions/canvas-extensions-runtime.tsx:115-347]()`) evaluates enabled extensions, fetches bundles via `CanvasExtensionsService`, loads them using `loadCanvasExtensionModule`, and provides page registration via `CanvasExtensionHost`.

```mermaid
graph TD
    subgraph "CanvasExtensionsRuntimeProvider"
        Query["useCanvasExtensions"] --> Filter["enabledExtensions"]
        Filter --> Effect["React.useEffect"]
        Effect --> Fetch["CanvasExtensionsService.fetchBundle"]
        Fetch --> Loader["loadCanvasExtensionModule"]
        Loader --> Activate["module.activate(CanvasExtensionHost)"]
        Activate --> Register["host.registerPage"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Natural Language Space to Code Entity Space mapping for `CanvasExtensionsRuntimeProvider` lifecycle and module activation.*

Sources:
- `src/components/features/canvas-extensions/canvas-extensions-runtime.tsx:115-348` [src/components/features/canvas-extensions/canvas-extensions-runtime.tsx]()

---

## Routed Extension Pages (`CanvasExtensionPage`)

Extensions contribute custom sub-pages rendered via `CanvasExtensionPage` (`[src/routes/canvas-extension-page.tsx:1-101]()`). The component parses `extensionName` and route parameters (`routePath`), matches the contribution via `selectCanvasExtensionPage` (`[src/components/features/canvas-extensions/canvas-extensions-runtime.tsx:46-62]()`), and mounts the extension container by calling `page.mount(...)`.

It also integrates with the document title provider (`useAppTitle` in `[src/hooks/use-app-title.ts:1-43]()`), setting the window title to match the contributed page title followed by `| OpenHands`.

```mermaid
graph TD
    RouteParam["useParams"] --> Select["selectCanvasExtensionPage"]
    Select --> Ref["containerRef.current"]
    Ref --> Mount["page.mount(...)"]
    Mount --> Cleanup["disposeMount()"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: `CanvasExtensionPage` mount and DOM lifecycle flow.*

Sources:
- `src/routes/canvas-extension-page.tsx:1-101` [src/routes/canvas-extension-page.tsx]()
- `src/components/features/canvas-extensions/canvas-extensions-runtime.tsx:46-62` [src/components/features/canvas-extensions/canvas-extensions-runtime.tsx]()
- `src/hooks/use-app-title.ts:1-43` [src/hooks/use-app-title.ts]()

---

## UI Components: `CanvasExtensionCard`

The `CanvasExtensionCard` component (`[src/components/features/canvas-extensions/canvas-extension-card.tsx:1-142]()`) provides the administrative interface for individual extensions within the Customize > Apps view. It renders metadata, version information, contributor route counts, a toggle switch for hot enablement, and controls for refreshing or uninstalling the extension.

Sources:
- `src/components/features/canvas-extensions/canvas-extension-card.tsx:1-142` [src/components/features/canvas-extensions/canvas-extension-card.tsx]()

---

## Install and Manage Mutation Hooks

State modifications for extensions are handled by TanStack Query mutation hooks located in `[src/hooks/mutation/use-manage-canvas-extensions.ts:1-93]()`. These hooks manage cache invalidation via query keys and handle API error propagation.

- `useInstallCanvasExtension`: Submits an installation payload (`InstallCanvasExtensionRequest`), handles `409 Conflict` errors when an extension is already present, and invalidates extension query caches (`[src/hooks/mutation/use-manage-canvas-extensions.ts:25-48]()`).
- `useRefreshCanvasExtension`: Re-installs an app from recorded source coordinates with `force: true` to preserve enabled state (`[src/hooks/mutation/use-manage-canvas-extensions.ts:54-72]()`).
- `useSetCanvasExtensionEnabled`: Toggles active runtime status for a given extension name (`[src/hooks/mutation/use-manage-canvas-extensions.ts:74-81]()`).
- `useUninstallCanvasExtension`: Removes the extension bundle and metadata from the backend (`[src/hooks/mutation/use-manage-canvas-extensions.ts:83-93]()`).

Sources:
- `src/hooks/mutation/use-manage-canvas-extensions.ts:1-94` [src/hooks/mutation/use-manage-canvas-extensions.ts]()

---

## Extension Fixtures and Demo Pages

The repository includes fixtures and test cases for validating extension behavior, such as the demo page extension (`[src/fixtures/canvas-extensions/demo-page/extension.js]()`). These mock extensions provide reference implementations for manifest definitions (`canvas-extension.json`), page contributions, and lifecycle cleanup hooks.

Sources:
- `specs/canvas-extensions.md:66-115` [specs/canvas-extensions.md]()

---

# Page: Frontend Application Architecture

# Frontend Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/features/canvas-extensions/canvas-extensions-runtime.test.tsx](src/components/features/canvas-extensions/canvas-extensions-runtime.test.tsx)
- [src/components/features/canvas-extensions/canvas-extensions-runtime.tsx](src/components/features/canvas-extensions/canvas-extensions-runtime.tsx)
- [src/hooks/use-app-title.test.tsx](src/hooks/use-app-title.test.tsx)
- [src/hooks/use-app-title.ts](src/hooks/use-app-title.ts)
- [src/routes/canvas-extension-page.tsx](src/routes/canvas-extension-page.tsx)
- [src/routes/root-layout.tsx](src/routes/root-layout.tsx)

</details>



The OpenHands frontend, known as **Agent Canvas**, is a React-based single-page application (SPA) built with **Vite** and **React Router 7** [src/routes/root-layout.tsx:1-7](). It serves as the primary interface for interacting with AI agents, managing workspaces, and orchestrating automated workflows. The application is designed to be highly portable, functioning as a standalone web app, an Electron desktop application, or an embedded library via the `@openhands/agent-canvas` package.

For details on the backend services the frontend communicates with, see [Conversation System](#7).

Sources: [src/routes/root-layout.tsx:1-7](), [src/routes.ts:1-50]()

---

## Architecture Overview

Agent Canvas acts as a thin client that translates user intent into actions executed by the **agent-server** and **automation backend**. It is responsible for UI rendering, event streaming visualization, and state management, but it does not execute agents or host LLM credentials directly.

### System Boundaries and Service Stack
The application operates within a three-service stack, often orchestrated via an **Ingress Proxy** that routes traffic based on path prefixes:
*   `/api/automation/*` → Automation Backend
*   `/api/*` → Agent Server (OpenHands or ACP)
*   `/*` → Frontend Static Assets

### Client Entry and Architecture Code Entity Mapping
This diagram bridges system entry points and runtime container components to their underlying code entities.

```mermaid
graph TD
    subgraph "Client Entry & Initialization"
        EC["src/entry.client.tsx"]
        PRV["AgentServerUIProviders [src/components/providers/agent-server-ui-providers.tsx]"]
        ROT["AgentServerUIRoot [src/components/providers/agent-server-ui-root.tsx]"]
    end

    subgraph "Layout & Routing Core"
        RL["MainAppContent [src/routes/root-layout.tsx]"]
        RR["HydratedRouter [src/routes.ts]"]
    end

    EC --> PRV
    PRV --> ROT
    ROT --> RR
    RR --> RL
```

Sources: [src/entry.client.tsx:1-53](), [src/components/providers/agent-server-ui-providers.tsx:62-145](), [src/components/providers/agent-server-ui-root.tsx:21-59](), [src/routes/root-layout.tsx:117-123](), [src/routes.ts:1-50]()

---

## Application Structure and Routing

The application uses file-based routing defined via React Router 7 (`src/routes.ts`), mapping paths to components such as home views, conversation panels, settings pages, and automations. Client entry is initialized in `src/entry.client.tsx`, which wraps the application in `AgentServerUIProviders` to supply global query clients, internationalization instances, and active backend contexts. Root layouts and boundaries are managed centrally in `src/routes/root-layout.tsx`.

For a comprehensive explanation of route structures, root guards in `root-layout.tsx`, layouts, and entry-point providers, see [Application Structure and Routing](#11.1).

Sources: [src/routes.ts:1-50](), [src/entry.client.tsx:1-53](), [src/routes/root-layout.tsx:84-115]()

---

## State Management

Agent Canvas employs a dual-state strategy separating server-side data from client-side UI state. Server state is managed via TanStack Query with pre-fetching capabilities, while client-side UI states, panel preferences, error messages, and active conversation models are maintained through Zustand stores (such as `useConversationStateStore`). Persistence patterns ensure layout choices and configurations survive session reloads.

For detailed documentation on Zustand stores, TanStack Query configuration, query keys, and persistence strategies, see [State Management](#11.2).

Sources: [src/hooks/use-app-title.test.tsx:7-8](), [src/stores/conversation-state-store.ts:1-41]()

---

## Sidebar and Navigation

The navigation infrastructure accommodates both desktop rail views and mobile drawer layouts through components like `Sidebar` and `SidebarMobileMenuBar`. It integrates onboarding checklists, command menus via `CommandMenu`, and dynamic settings navigation items that adapt to backend capabilities.

### Navigation and Shell Code Entity Mapping
This diagram maps high-level navigation features to their precise code implementations in the sidebar and shell layout.

```mermaid
graph LR
    subgraph "Shell & Sidebar Components"
        SB["Sidebar [src/components/features/sidebar/sidebar.tsx]"]
        MB["SidebarMobileMenuBar [src/components/features/sidebar/sidebar-mobile-menu-bar.tsx]"]
        RL["MainAppContent [src/routes/root-layout.tsx]"]
    end

    subgraph "Navigation Extensions"
        CM["CommandMenu [src/components/features/command-menu/command-menu.tsx]"]
        ER["CanvasExtensionPage [src/routes/canvas-extension-page.tsx]"]
    end

    RL --> SB
    RL --> MB
    SB --> CM
    ER --> CM
```

For full details on the sidebar structure, mobile drawers, onboarding checklists, and the `CommandMenu`, see [Sidebar and Navigation](#11.3).

Sources: [src/routes/root-layout.tsx:130-193](), [src/routes/canvas-extension-page.tsx:11-101]()

---

## Internationalization

Internationalization is powered by `i18next`, supporting multi-language bundles, translation key types (`I18nKey`), and available language definitions. Continuous integration workflows enforce translation completeness via automated validation scripts. Language synchronization is actively handled by hooks like `useSyncDocumentLanguage` inside the application root layout.

For details on i18next integration, translation structure, and CI validation rules, see [Internationalization](#11.4).

Sources: [src/routes/root-layout.tsx:8-10](), [src/routes/root-layout.tsx:147-152]()

---

## Theming and Styling

Styling is built on Tailwind CSS alongside HeroUI integrations, configurable color themes in `src/themes`, and scoped styles via `agent-server-ui-style-scope` for embedded deployments. Global styles and variable overrides are anchored by `AgentServerUIRoot`.

### Theming Code Entity Mapping
This diagram links styling configurations and root elements to their supporting code files.

```mermaid
graph TD
    subgraph "Provider & Styling Scope"
        ASU["AgentServerUIProviders [src/components/providers/agent-server-ui-providers.tsx]"]
        ASR["AgentServerUIRoot [src/components/providers/agent-server-ui-root.tsx]"]
        STS["AgentServerUIStyleScope [src/styles/agent-server-ui-style-scope.ts]"]
    end

    subgraph "Theme Definitions"
        CT["COLOR_THEMES [src/themes/color-themes.ts]"]
        UCT["useColorTheme [src/hooks/use-color-theme.ts]"]
    end

    ASU --> ASR
    ASR --> UCT
    UCT --> CT
    ASR --> STS
```

For details on Tailwind configuration, theme colors, HeroUI integration, and styling lint rules, see [Theming and Styling](#11.5).

Sources: [src/components/providers/agent-server-ui-providers.tsx:62-145](), [src/components/providers/agent-server-ui-root.tsx:21-59]()

---

# Page: Application Structure and Routing

# Application Structure and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/features/conversation-panel/conversation-panel-actions.test.tsx](__tests__/components/features/conversation-panel/conversation-panel-actions.test.tsx)
- [src/components/features/canvas-extensions/canvas-extensions-runtime.test.tsx](src/components/features/canvas-extensions/canvas-extensions-runtime.test.tsx)
- [src/components/features/canvas-extensions/canvas-extensions-runtime.tsx](src/components/features/canvas-extensions/canvas-extensions-runtime.tsx)
- [src/components/features/conversation-panel/conversation-card/conversation-card.tsx](src/components/features/conversation-panel/conversation-card/conversation-card.tsx)
- [src/components/features/conversation-panel/conversation-panel-row.tsx](src/components/features/conversation-panel/conversation-panel-row.tsx)
- [src/components/features/conversation-panel/conversation-panel.tsx](src/components/features/conversation-panel/conversation-panel.tsx)
- [src/hooks/use-app-title.test.tsx](src/hooks/use-app-title.test.tsx)
- [src/hooks/use-app-title.ts](src/hooks/use-app-title.ts)
- [src/routes/canvas-extension-page.tsx](src/routes/canvas-extension-page.tsx)
- [src/routes/react-router-navigation-provider.tsx](src/routes/react-router-navigation-provider.tsx)
- [src/routes/root-layout.tsx](src/routes/root-layout.tsx)

</details>



This page details the frontend application architecture of Agent Canvas, focusing on the React Router route structure (`src/routes.ts`, `src/routes/`), the `ReactRouterNavigationProvider` bridge, the root layout orchestrator (`src/routes/root-layout.tsx`), document title management (`src/hooks/use-app-title.ts`), canvas extension page hosting (`src/routes/canvas-extension-page.tsx`), and the settings navigation subsystem.

## 1. React Router Route Structure

Agent Canvas uses **React Router 7** to manage its single-page application route tree and build-time code splitting [src/routes.ts:1-50](). The routes are defined centrally in `src/routes.ts` using nested layouts and route groupings [src/routes.ts:1-50]().

### Route Map and Hierarchy

```mermaid
graph TD
    Root["ReactRouterRouteConfig"] --> RootLayout["RootLayout / MainApp"]
    
    subgraph "Core App Routes"
        RootLayout --> HomeIndex["index route -> routes/index-home.tsx"]
        RootLayout --> Conversations["conversations -> routes/home.tsx"]
        RootLayout --> ConversationDetail["conversations/:conversationId -> routes/conversation.tsx"]
        RootLayout --> Automations["automations -> routes/automations-list.tsx"]
        RootLayout --> MCP["mcp -> routes/mcp.tsx"]
    end

    subgraph "Settings Nested Routes"
        RootLayout --> Settings["settings -> routes/settings.tsx"]
        Settings --> SettingsIndex["index -> routes/settings-index.tsx"]
        Settings --> LlmSettings["llm -> routes/llm-settings.tsx"]
        Settings --> AgentSettings["agent -> routes/agent-settings.tsx"]
        Settings --> SecretsSettings["secrets -> routes/secrets-settings.tsx"]
    end

    subgraph "Canvas Extensions"
        RootLayout --> ExtensionPage["extensions/:extensionName/* -> routes/canvas-extension-page.tsx"]
    end

    RootLayout --> Fallback["* -> routes/not-found.tsx"]
    Root --> SharedConv["shared/conversations/:conversationId -> routes/shared-conversation.tsx"]

    style Root fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [src/routes.ts:1-50]()

---

## 2. Navigation Provider and Context Bridge

To decouple lower-level components from direct React Router dependencies while preserving SPA routing capabilities, Agent Canvas wraps the React Router context in a custom `NavigationProvider` via `ReactRouterNavigationProvider` [src/routes/react-router-navigation-provider.tsx:19-49]().

### Implementation and Data Flow

```mermaid
graph TD
    RouterHooks["React Router Hooks (useLocation, useNavigate, useMatches)"] --> Bridge["ReactRouterNavigationProvider [src/routes/react-router-navigation-provider.tsx:19]"]
    Bridge --> ExtractID["Extract conversationId from matched params [src/routes/react-router-navigation-provider.tsx:27]"]
    ExtractID --> ContextValue["Construct NavigationContextValue [src/routes/react-router-navigation-provider.tsx:38]"]
    ContextValue --> ProviderNode["NavigationProvider [src/context/navigation-context.ts]"]
    ProviderNode --> ChildComponents["Sub-components & Feature Panels"]
```

- **`conversationId` Resolution**: The provider iterates backwards through matched route segments via `useMatches()` to locate a populated `conversationId` parameter, making it globally accessible to sidebars and panels without prop drilling [src/routes/react-router-navigation-provider.tsx:27-36]().
- **Navigation Context Value**: Exposes `currentPath`, `conversationId`, `isNavigating`, and `navigate` down the component tree [src/routes/react-router-navigation-provider.tsx:38-46]().

Sources: [src/routes/react-router-navigation-provider.tsx:1-49]()

---

## 3. Root Layout and Lifecycle (`root-layout.tsx`)

The `RootLayout` component (mapped to `routes/root-layout.tsx`) wraps all authenticated primary routes, establishing global context synchronization, telemetry binding, error boundary containment, and structural UI chrome.

### Implementation Details
1. **Error Handling (`ErrorBoundary`)**: Catches React Router route errors and runtime failures, wrapping them in an `ErrorShell` that accommodates platform-specific title bar regions [src/routes/root-layout.tsx:84-115]().
2. **Desktop Shell Integration (`TitleBarDragRegion`)**: On macOS desktop shells (`isMacDesktopShell`), reserves a 28px draggable top region (`pt-7`) to sit underneath native window traffic lights [src/routes/root-layout.tsx:57-72]().
3. **Configuration Gate**: Suspends rendering via `useConfig` until global application feature flags and runtime parameters are fetched [src/routes/root-layout.tsx:154-161]().
4. **Telemetry & Language Sync**: Triggers `useSyncTelemetryConsent`, `useSyncAutomationTelemetryConsent`, `useTelemetryIdentity`, and document language updates [src/routes/root-layout.tsx:136-152]().
5. **State Initialization**: Executes `useEnsureActiveProfile`, `useMigrateEnabledSkills`, and `useMigrateDefaultAgentProfile` to normalize local states [src/routes/root-layout.tsx:140-145]().

Sources: [src/routes/root-layout.tsx:1-221]()

---

## 4. Document Title and Status Branding (`use-app-title.ts`)

The `useAppTitle` hook dynamically manages the browser document title (`<title>`) based on the active route, conversation status, and loaded canvas extensions [src/hooks/use-app-title.ts:12-43]().

### Title Resolution Logic
- **Extension Pages**: If the user is viewing a canvas extension page (`/extensions/:extensionName/*`), the title resolves to the extension's contributed page title prefixed to the OSS application name [src/hooks/use-app-title.ts:13-19]() [src/hooks/use-app-title.ts:35]().
- **Conversations**: When inside a conversation route, it appends the conversation title and prefixes an agent state emoji (e.g., `🟢`, `✅`, `🔴`) derived from live execution statuses (`useConversationStateStore` or conversation metadata) [src/hooks/use-app-title.ts:20-42]().
- **Default Fallback**: Outside active conversations or extensions, it returns the base application name (`OpenHands`) [src/hooks/use-app-title.ts:32]().

Sources: [src/hooks/use-app-title.ts:1-43]()

---

## 5. Canvas Extensions Routing (`CanvasExtensionPage`)

Dynamic extension views are handled by `CanvasExtensionPage` (`src/routes/canvas-extension-page.tsx`) in conjunction with `CanvasExtensionsRuntimeProvider` [src/routes/canvas-extension-page.tsx:11-101]() [src/components/features/canvas-extensions/canvas-extensions-runtime.tsx:115-118]().

### Extension Page Data Flow
1. **Route Matching**: Captures `extensionName` and a wildcard path `*` from the URL parameters [src/routes/canvas-extension-page.tsx:13-16]().
2. **Contribution Lookup**: Selects the matching registered extension page contribution using `selectCanvasExtensionPage` [src/components/features/canvas-extensions/canvas-extensions-runtime.tsx:46-62]().
3. **Runtime Mounting**: Invokes the extension's `mount` lifecycle method into a managed container ref, passing navigation helpers and container bindings [src/routes/canvas-extension-page.tsx:26-67]().

Sources: [src/routes/canvas-extension-page.tsx:1-101](), [src/components/features/canvas-extensions/canvas-extensions-runtime.tsx:46-118]()

---

## 6. Settings Navigation and Layout

The settings subsystem uses a parent layout (`routes/settings.tsx`) with nested child routes for LLM configuration, agent profiles, secrets, and application preferences [src/routes.ts:24-35]().

### Settings Entity and Navigation Structure

```mermaid
classDiagram
    class SettingsRoute {
        +clientLoader()
        +SettingsLayout
    }
    class SettingsDesktopSidebar {
        +useSettingsNavItems()
    }
    class SettingsMobileDrawer {
        +useSettingsNavItems()
    }
    class NavItemsConstants {
        +OSS_NAV_ITEMS
    }

    SettingsRoute --> SettingsDesktopSidebar : "renders on desktop"
    SettingsRoute --> SettingsMobileDrawer : "renders on mobile"
    SettingsDesktopSidebar --> NavItemsConstants : "consumes definitions"
    SettingsMobileDrawer --> NavItemsConstants : "consumes definitions"
```

### Navigation Rules and Access Control
- **Navigation Items**: Defined in configuration constants and filtered dynamically by `useSettingsNavItems` based on active feature flags and backend server capabilities.
- **Client Loader Redirects**: The `clientLoader` function in `src/routes/settings.tsx` checks feature flags (e.g., `hide_llm_settings`). If an unauthorized route is requested, it redirects the user to an allowed fallback subroute [src/routes/settings.tsx:1-106]().

Sources: [src/routes.ts:24-35](), [src/routes/settings.tsx:1-106]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/conversation-events/chat/messages-model-messages.test.tsx](__tests__/components/conversation-events/chat/messages-model-messages.test.tsx)
- [__tests__/components/conversation-events/chat/messages-stable-event-props.test.tsx](__tests__/components/conversation-events/chat/messages-stable-event-props.test.tsx)
- [__tests__/components/features/home/home-git-selection-preview.test.tsx](__tests__/components/features/home/home-git-selection-preview.test.tsx)
- [__tests__/hooks/mutation/conversation-mutation-utils.test.ts](__tests__/hooks/mutation/conversation-mutation-utils.test.ts)
- [__tests__/hooks/query/use-task-polling.test.tsx](__tests__/hooks/query/use-task-polling.test.tsx)
- [__tests__/query-client-config.behavior.test.ts](__tests__/query-client-config.behavior.test.ts)
- [__tests__/stores/home-store.test.ts](__tests__/stores/home-store.test.ts)
- [__tests__/utils/status.test.ts](__tests__/utils/status.test.ts)
- [__tests__/utils/transient-error-retry.test.ts](__tests__/utils/transient-error-retry.test.ts)
- [src/components/features/home/home-git-control-bar-preview.tsx](src/components/features/home/home-git-control-bar-preview.tsx)
- [src/hooks/query/use-shared-conversation.ts](src/hooks/query/use-shared-conversation.ts)
- [src/hooks/query/use-task-polling.ts](src/hooks/query/use-task-polling.ts)
- [src/hooks/use-connection-error-grace-period.ts](src/hooks/use-connection-error-grace-period.ts)
- [src/hooks/use-remembered-repository-selection.ts](src/hooks/use-remembered-repository-selection.ts)
- [src/query-client-config.ts](src/query-client-config.ts)
- [src/stores/home-store.ts](src/stores/home-store.ts)
- [src/stores/model-store.ts](src/stores/model-store.ts)
- [src/utils/transient-error-retry.ts](src/utils/transient-error-retry.ts)

</details>



## Purpose and Scope

This document covers frontend state management in the OpenHands React application. It details the dual-state architecture utilizing **Zustand** for lightweight client-side global and UI state, **TanStack Query** for asynchronous server state synchronization, and custom persistence patterns targeting `localStorage` for cross-session continuity.

---

## State Management Architecture Overview

OpenHands employs a structured multi-tier state management architecture that separates concerns between browser-local client state, server-synchronized queries, and real-time event streams:

1.  **Client State (Zustand)**: Ephemeral and persistent UI state existing solely in the browser, including panel visibilities, active tabs, error banners, input drafts, and optimistic message queues.
2.  **Server State (TanStack Query)**: Data fetched from backend agent-servers and cloud APIs (settings, configurations, paginated conversations, plugins), governed by centralized query keys and jittered backoff policies [src/hooks/query/query-keys.ts:1](), [src/query-client-config.ts:38]().
3.  **Persistent UI State (LocalStorage)**: Specialized hooks and middleware synchronizing user preferences, pinned tabs, and unpinned states across page reloads.

```mermaid
graph TB
    UI["React Components"]
    Zustand["Zustand Stores<br/>(Client State)"]
    TanStack["TanStack Query<br/>(Server State)"]
    Persistence["LocalStorage Sync<br/>(persist middleware / custom hooks)"]
    Backend["Backend API / WebSocket"]
    
    UI -->|"read/write"| Zustand
    UI -->|"useQuery/useMutation"| TanStack
    Zustand <-->|"persist()"| Persistence
    TanStack -->|"HTTP GET/POST"| Backend
    
    subgraph "Browser Memory"
        Zustand
        TanStack
    end
```
Sources: [src/hooks/query/query-keys.ts:1](), [src/query-client-config.ts:38]()

---

## Zustand Stores for Client State

OpenHands utilizes **Zustand** stores to manage granular, high-frequency UI updates without triggering React context re-renders across the entire tree.

### Key Zustand Stores

| Store | Purpose | Code Entity |
|-------|---------|-------------|
| `useConversationStore` | Manages active conversation UI state: right panel visibility, selected tabs, file/image upload queues, and draft messages. | `src/stores/conversation-store.ts` |
| `useOptimisticUserMessageStore` | Manages optimistic user message queues (`sending`, `error`), watchdog timeouts, and content matching against incoming server echoes. | `src/stores/optimistic-user-message-store.ts` |
| `useErrorMessageStore` | A global registry for error banners, allowing the UI to display and dismiss critical system errors. | `src/stores/error-message-store.ts` |
| `useSessionActivityStore` | Tracks session initialization progress and startup phases during conversation launch. | `src/stores/session-activity-store.ts` |
| `useConversationLaunchStore` | Manages conversation creation and initial launch states across navigation. | `src/stores/conversation-launch-store.ts` |
| `useHomeStore` | Persists user repository selections, recent repositories, and last selected providers on the home screen. | [src/stores/home-store.ts:40]() |
| `useModelStore` | Tracks in-conversation model switching history, active profiles per conversation, and home page model picks. | [src/stores/model-store.ts:109]() |
| `useEventStore` | Manages live WebSocket event transcripts for active conversations. | `src/stores/use-event-store.ts` |
| `useConversationPanelPreferencesStore` | Persists sidebar display preferences like `organizeMode` and `automationFilterMode`. | `src/stores/conversation-panel-preferences-store.ts` |

### Optimistic User Message Queue Mechanics
The `useOptimisticUserMessageStore` ensures instant UI feedback when users send messages. Messages are enqueued with a `sending` status and a watchdog timer that automatically flags timeouts.

```mermaid
sequenceDiagram
    participant User
    participant UI as ChatInterface
    participant Store as useOptimisticUserMessageStore
    participant WS as WebSocket / AgentServer

    User->>UI: Type message and click send
    UI->>Store: enqueuePendingMessage(payload)
    Store-->>UI: Return pending ID (status: "sending")
    UI->>WS: Transmit message action
    
    alt Successful Echo
        WS-->>Store: Echo UserMessageEvent
        Store->>Store: consumeMatchingPendingMessage()
        Store-->>UI: Remove from queue
    else Timeout or Error
        Store->>Store: Watchdog timeout / markError()
        Store-->>UI: Display retry action link
    end
```
Sources: [src/stores/optimistic-user-message-store.ts:1](), [src/stores/model-store.ts:109](), [src/stores/home-store.ts:40]()

---

## TanStack Query Configuration and Query Keys

**TanStack Query** manages all asynchronous server interactions. The global query client is configured with jittered exponential backoffs, transient error retry budgets, and specialized error/success caching interceptors [src/query-client-config.ts:38](), [src/utils/transient-error-retry.ts:3]().

### Centralized Query Keys
All query keys are centralized in `src/hooks/query/query-keys.ts` to guarantee type safety and prevent cache invalidation typos [src/hooks/query/query-keys.ts:1]().

```mermaid
graph TD
    QueryKeys["QUERY_KEYS / Specialized Objects"] --> WC["WEB_CLIENT_CONFIG<br/>['web-client-config']"]
    QueryKeys --> Settings["SETTINGS_QUERY_KEYS<br/>['settings', scope]"]
    QueryKeys --> LLM["LLM_PROFILES_QUERY_KEYS<br/>['llm-profiles']"]
    QueryKeys --> Conv["CONVERSATION_QUERY_KEYS<br/>['v1', 'sub-conversations']"]
    QueryKeys --> Plugins["PLUGINS_QUERY_KEYS<br/>['plugins-marketplace']"]

    classDef codeEntity fill:#f9f,stroke:#333,stroke-width:2px;
    class QueryKeys,WC,Settings,LLM,Conv,Plugins codeEntity;
```
Sources: [src/hooks/query/query-keys.ts:1]()

### Query Client Configuration and Retry Behavior
The query client setup in `src/query-client-config.ts` handles 401 authentication invalidations, automatic toast error suppression via meta flags, and active backend health recording [src/query-client-config.ts:38](). 

Transient errors (such as HTTP 408, 429, 500, 502, 503, 504, network drops, or timeouts) are intercepted by `retryTransientRequest` [src/utils/transient-error-retry.ts:3](), allowing up to 3 automatic retries with jittered exponential backoff delays [src/query-client-config.ts:48]().

```typescript
// Example from src/utils/transient-error-retry.ts showing retry policy
export const retryTransientRequest = (failureCount: number, error: unknown) =>
  failureCount < 3 && isTransientRequestError(error);
```
Sources: [src/query-client-config.ts:38](), [src/utils/transient-error-retry.ts:3]()

---

## Persistence Patterns and LocalStorage Integration

OpenHands bridges React state with `localStorage` and `sessionStorage` to preserve user workflows across page refreshes.

### Conversation-Specific and Global Persistence
- **Conversation State**: Stored per conversation using utility functions to manage drafts, unpinned tabs, and sidebar metrics.
- **Home Store Persistence**: `useHomeStore` uses Zustand's `persist` middleware with `localStorage` to retain `recentRepositories` and `repositorySelections` per backend [src/stores/home-store.ts:40]() [src/stores/home-store.ts:90]().
- **Optimistic Queue Isolation**: Filtered by active conversation IDs so messages enqueued in one thread never leak into another when switching tabs [src/stores/optimistic-user-message-store.ts:20]().

Sources: [src/stores/home-store.ts:40](), [src/stores/optimistic-user-message-store.ts:20]()

---

## Event and Transcript State Management

Managing conversation event streams requires reconciling live WebSocket streams with historical persistence.

### Transcript Loading Logic
The complete transcript loading utility fetches historical events via cursor pagination, merging them with active event store items while de-duplicating by event ID.

```mermaid
graph TD
    Start["loadCompleteTranscriptEvents"] --> Fetch["Fetch Page (TIMESTAMP_DESC)"]
    Fetch --> CheckCursor{"Next Page ID?"}
    CheckCursor -- Yes --> Fetch
    CheckCursor -- No --> Merge["Merge with Live Store Events"]
    Merge --> DeDup["De-duplicate by ID"]
    DeDup --> Sort["Sort by Timestamp"]
    Sort --> Result["Complete Event List"]
```
Sources: [src/stores/use-event-store.ts:1]()

---

# Page: Sidebar and Navigation

# Sidebar and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/backends/backend-selector.test.tsx](__tests__/components/backends/backend-selector.test.tsx)
- [__tests__/components/features/sidebar/sidebar.test.tsx](__tests__/components/features/sidebar/sidebar.test.tsx)
- [__tests__/components/ui/dropdown.test.tsx](__tests__/components/ui/dropdown.test.tsx)
- [src/components/features/backends/backend-selector.tsx](src/components/features/backends/backend-selector.tsx)
- [src/components/features/sidebar/sidebar-layout.ts](src/components/features/sidebar/sidebar-layout.ts)
- [src/components/features/sidebar/sidebar-mobile-menu-toggle.tsx](src/components/features/sidebar/sidebar-mobile-menu-toggle.tsx)
- [src/components/features/sidebar/sidebar-rail-body.tsx](src/components/features/sidebar/sidebar-rail-body.tsx)
- [src/components/features/sidebar/sidebar.tsx](src/components/features/sidebar/sidebar.tsx)
- [src/tailwind.css](src/tailwind.css)
- [src/ui/dropdown/dropdown-menu.tsx](src/ui/dropdown/dropdown-menu.tsx)
- [src/ui/dropdown/dropdown.tsx](src/ui/dropdown/dropdown.tsx)
- [src/ui/dropdown/types.ts](src/ui/dropdown/types.ts)

</details>



## Purpose and Scope

This document details the Sidebar and Navigation architecture of the OpenHands frontend. It covers the responsive `Sidebar` component (including the desktop collapsible rail and mobile drawer) `[src/components/features/sidebar/sidebar.tsx:52-105]`, `SidebarRailBody` `[src/components/features/sidebar/sidebar-rail-body.tsx:76-96]`, `SidebarNavLink`, the mobile menu toggle `[src/components/features/sidebar/sidebar-mobile-menu-toggle.tsx:11-35]`, dropdown UI primitives (`[src/ui/dropdown/dropdown.tsx:46-68]`, `[src/ui/dropdown/dropdown-menu.tsx:29-41]`), the backend selector integration `[src/components/features/backends/backend-selector.tsx:150-159]`, the onboarding checklist, desktop shell integration, and the keyboard-driven `CommandMenu`.

Sources: `[src/components/features/sidebar/sidebar.tsx:52-105]`, `[src/components/features/sidebar/sidebar-rail-body.tsx:76-96]`, `[src/components/features/sidebar/sidebar-mobile-menu-toggle.tsx:11-35]`, `[src/ui/dropdown/dropdown.tsx:46-68]`

---

## Sidebar Component Architecture (Desktop Rail & Mobile Drawer)

The `Sidebar` component `[src/components/features/sidebar/sidebar.tsx:52-105]` serves as the primary navigation hub. It adapts dynamically between a desktop collapsible rail and a mobile slide-over drawer.

### Responsive Layout and States
- **Desktop Rail**: A persistent vertical bar supporting a `collapsed` state managed by `useSidebarStore` `[src/components/features/sidebar/sidebar.tsx:65-66]`, with adjustable drawer width via `useResizableDrawerWidth` `[src/components/features/sidebar/sidebar.tsx:91-103]` and layout constants defined in `[src/components/features/sidebar/sidebar-layout.ts:97-101]`.
- **Mobile Drawer**: A slide-over menu controlled via `useSidebarMobileNav` `[src/components/features/sidebar/sidebar.tsx:82-83]` with a transition timer of `MOBILE_DRAWER_TRANSITION_MS` (`250ms`) `[src/components/features/sidebar/sidebar.tsx:47-50]`.
- **Click-Outside & Escape Handling**: Dismisses popovers and mobile drawers using `useClickOutsideElement` `[src/components/features/sidebar/sidebar.tsx:86-88]` and `useCloseOnEscape` `[src/components/features/sidebar/sidebar.tsx:126]`.
- **Modals Lifting**: Backend management modals (`AddBackendModal`, `ManageBackendsModal`) and `SettingsModal` are lifted into the sidebar scope `[src/components/features/sidebar/sidebar.tsx:27-45]` so they survive collapsed-rail popover unmounting.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["User Interaction Space"]
        DesktopRail["Desktop Collapsible Rail"]
        MobileDrawer["Mobile Slide-over Drawer"]
        BackendPopover["Backend Selector Popover"]
    end

    subgraph CodeEntitySpace["Code Entity Implementation"]
        SidebarComp["Sidebar (sidebar.tsx)"]
        SidebarStore["useSidebarStore"]
        MobileNavCtx["useSidebarMobileNav"]
        RailBody["SidebarRailBody (sidebar-rail-body.tsx)"]
        BackendSel["BackendSelector (backend-selector.tsx)"]
        AddModal["AddBackendModal"]
        ManageModal["ManageBackendsModal"]
    end

    DesktopRail --> SidebarComp
    MobileDrawer --> SidebarComp
    BackendPopover --> BackendSel
    
    SidebarComp --> SidebarStore
    SidebarComp --> MobileNavCtx
    SidebarComp --> RailBody
    RailBody --> BackendSel
    BackendSel --> AddModal
    BackendSel --> ManageModal
```
*Figure 1: Sidebar Architecture mapping user interaction modes to React components and state stores.*

Sources: `[src/components/features/sidebar/sidebar.tsx:27-103]`, `[src/components/features/sidebar/sidebar-rail-body.tsx:76-96]`

---

## SidebarRailBody and Navigation Items

`SidebarRailBody` (`[src/components/features/sidebar/sidebar-rail-body.tsx:76-96]`) encapsulates the interior content of the sidebar rail, rendering the OpenHands logo button, collapse/expand toggle controls, backend selection component, conversation history list (`SidebarConversationList`), onboarding checklist (`SidebarOnboardingChecklist`), and navigation links.

### Navigation Links and Route Pinning
- **`SidebarNavLink`**: Renders individual routes with strict or sub-route active checking, icon slots (`SIDEBAR_ICON_SLOT_CLASS` `[src/components/features/sidebar/sidebar-layout.ts:8-10]`), and tooltip integration when collapsed.
- **Route Pinning**: Integrates with `usePinnedHomeRoute` (`[src/components/features/sidebar/sidebar-rail-body.tsx:100]`) to allow pinning custom landing views (`[src/components/features/sidebar/sidebar-rail-body.tsx:103-113]`).

Sources: `[src/components/features/sidebar/sidebar-rail-body.tsx:76-128]`, `[src/components/features/sidebar/sidebar-layout.ts:8-48]`

---

## Mobile Menu Toggle and Drawer Flow

The mobile menu experience is controlled by `SidebarMobileMenuToggle` (`[src/components/features/sidebar/sidebar-mobile-menu-toggle.tsx:11-35]`), which exposes a touch-friendly icon button (`mobileTopBarIconButtonClassName` `[src/components/features/sidebar/sidebar-mobile-menu-toggle.tsx:24-27]`) to toggle the mobile navigation context (`useSidebarMobileNav` `[src/components/features/sidebar/sidebar-mobile-menu-toggle.tsx:13]`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Mobile Toggle Interaction"]
        UserTap["User Taps Mobile Menu Button"]
        DrawerSlide["Mobile Drawer Slides In/Out"]
        RouteNavigation["User Selects Navigation Route"]
    end

    subgraph CodeEntitySpace["Mobile Navigation Code Entities"]
        ToggleComp["SidebarMobileMenuToggle (sidebar-mobile-menu-toggle.tsx)"]
        NavContext["useSidebarMobileNav (sidebar-mobile-nav-context.ts)"]
        SidebarMain["Sidebar (sidebar.tsx)"]
        PathEffect["useEffect (currentPath change listener)"]
    end

    UserTap --> ToggleComp
    ToggleComp --> NavContext
    NavContext --> SidebarMain
    SidebarMain --> DrawerSlide
    RouteNavigation --> PathEffect
    PathEffect --> NavContext
```
*Figure 2: Mobile Navigation flow linking toggle interaction to mobile drawer visibility and close handlers.*

Sources: `[src/components/features/sidebar/sidebar-mobile-menu-toggle.tsx:11-35]`, `[src/components/features/sidebar/sidebar.tsx:105-123]`

---

## Dropdown UI Primitives and Backend Selector Integration

The sidebar relies on flexible dropdown primitives (`[src/ui/dropdown/dropdown.tsx:46-68]`, `[src/ui/dropdown/dropdown-menu.tsx:29-41]`) built on Downshift (`useCombobox`), supporting type-ahead filtering, keyboard accessibility, custom footers, and hover trigger states (`openOnHover` `[src/ui/dropdown/dropdown.tsx:61]`).

- **`BackendSelector`**: (`[src/components/features/backends/backend-selector.tsx:150-159]`) manages agent backend connections (local and cloud organizations) and exposes health status indicators (`BackendStatusDot`) via `useBackendsHealth` (`[src/components/features/backends/backend-selector.tsx:165]`).

Sources: `[src/ui/dropdown/dropdown.tsx:46-134]`, `[src/ui/dropdown/dropdown-menu.tsx:29-55]`, `[src/components/features/backends/backend-selector.tsx:150-169]`

---

## Onboarding Checklist

The onboarding checklist component provides guided steps for first-time users directly inside the sidebar rail (`[src/components/features/sidebar/sidebar-onboarding-checklist.tsx]`).

### Checklist State and Completion Rules
Managed by `useSidebarOnboardingChecklist` (`[src/components/features/sidebar/use-sidebar-onboarding-checklist.ts:40-176]`), checklist item states evaluate application settings, LLM profiles, and database records:
- **`configure-llm`**: Evaluated via `isConfigureLlmChecklistItemComplete`.
- **`connect-mcp`**: Checked via `hasConfiguredMcpServers` parsing `settings?.agent_settings?.mcp_config`.
- **`start-conversation`**: Evaluated by verifying paginated conversation counts.

Sources: `[src/components/features/sidebar/use-sidebar-onboarding-checklist.ts:40-176]`

---

## Command Menu and Quick Actions

The `CommandMenu` (`[src/components/features/command-menu/command-menu.tsx:62-216]`) offers a modal command palette for quick navigation and feature execution.

### Key Behaviors
- **Shortcut Listener**: Registers a global window keydown listener capturing `Cmd+K` or `Ctrl+K` to toggle state via `useCommandMenuStore` (`[src/components/features/command-menu/command-menu.tsx:73-86]`).
- **Portal Rendering**: Rendered via `createPortal` (`[src/components/features/command-menu/command-menu.tsx:199]`) with backdrop blur and trap focus management.
- **Fuzzy Search & Indexing**: `matchesQuery` filters command definitions across translated titles, descriptions, and keywords (`[src/components/features/command-menu/command-menu.tsx:36-60]`).

Sources: `[src/components/features/command-menu/command-menu.tsx:36-199]`

---

## Desktop Shell Integration

In desktop runtime modes (such as Electron on macOS), the application shell coordinates window frames with the sidebar layout (`[src/routes/root-layout.tsx:56-81]`):

- **`useShowTitleBarBand()`**: Checks `isMacDesktopShell()` and full-screen mode status (`[src/routes/root-layout.tsx:56-60]`).
- **`TitleBarDragRegion`**: Reserves a top band configured with `.app-region-drag` to let users drag the frameless macOS window while keeping traffic-light controls clear (`[src/routes/root-layout.tsx:62-71]`).

Sources: `[src/routes/root-layout.tsx:56-81]`, `[src/utils/desktop-shell.ts:1-20]`

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/frontend-development/references/guide.md](.agents/skills/frontend-development/references/guide.md)
- [__tests__/components/conversation-events/chat/event-message-components/event-group.test.tsx](__tests__/components/conversation-events/chat/event-message-components/event-group.test.tsx)
- [__tests__/stores/session-activity-store.test.ts](__tests__/stores/session-activity-store.test.ts)
- [src/components/conversation-events/chat/event-message-components/event-group.tsx](src/components/conversation-events/chat/event-message-components/event-group.tsx)
- [src/components/conversation-events/chat/event-message-components/session-activity.tsx](src/components/conversation-events/chat/event-message-components/session-activity.tsx)
- [src/components/conversation-events/chat/messages.tsx](src/components/conversation-events/chat/messages.tsx)
- [src/components/features/chat/conversation-startup-progress.tsx](src/components/features/chat/conversation-startup-progress.tsx)
- [src/i18n/translation.json](src/i18n/translation.json)
- [src/stores/session-activity-store.ts](src/stores/session-activity-store.ts)

</details>



This wiki page covers the internationalization (i18n) architecture used in the OpenHands frontend application (`@openhands/agent-canvas`). It explains the `i18next` integration, the structure of `translation.json`, the auto-generated `I18nKey` type system, the `AvailableLanguages` registry, the `check-translation-completeness.cjs` CI validation script, and the library namespace isolation model.

---

## System Architecture

The i18n subsystem is built on top of `i18next` and `react-i18next`. Localization keys are centralized in a single JSON document [src/i18n/translation.json:1-120](), while TypeScript types (`I18nKey`) are generated to provide compile-time safety across component render trees.

Title: Internationalization Data Flow
```mermaid
graph TB
    subgraph "Translation Source"
        translation_json["src/i18n/translation.json"]
    end
    
    subgraph "Build-Time Code Generation"
        GenScript["Generation Script (Internal)"]
        declaration_ts["src/i18n/declaration.ts"]
    end
    
    subgraph "CI Validation"
        CheckScript["scripts/check-translation-completeness.cjs"]
        Allowlist["IDENTICAL_VALUE_ALLOWLIST"]
    end
    
    subgraph "React Component Layer"
        useTranslation_hook["useTranslation()"]
        EventGroup["src/components/conversation-events/chat/event-message-components/event-group.tsx"]
    end
    
    subgraph "State Management"
        SessionActivityStore["useSessionActivityStore"]
        SessionActivityDetails["SessionActivityDetails"]
    end
    
    subgraph "Runtime Translation Engine"
        I18nextInstance["i18next instance (src/i18n/index.ts)"]
        AvailableLanguages["AvailableLanguages (src/i18n/index.ts)"]
    end
    
    translation_json -->|"Parse keys"| GenScript
    GenScript -->|"Generate I18nKey enum"| declaration_ts
    
    translation_json -->|"Validate completeness"| CheckScript
    CheckScript -->|"Consults"| Allowlist
    AvailableLanguages -->|"Verify codes"| CheckScript
    
    declaration_ts -->|"import I18nKey"| EventGroup
    
    useTranslation_hook -->|"const { t }"| EventGroup
    
    SessionActivityStore -->|"session phase"| SessionActivityDetails
    
    EventGroup -->|"t(I18nKey.EVENT_GROUP$COLLAPSE)"| I18nextInstance
    
    AvailableLanguages -->|"i18n.init()"| I18nextInstance
    translation_json -->|"i18next.init()"| I18nextInstance
    I18nextInstance -->|"Localized String"| EventGroup
```

Sources: [src/i18n/translation.json:1-18](), [src/i18n/declaration.ts:1-29](), [src/components/conversation-events/chat/event-message-components/event-group.tsx:1-85](), [scripts/check-translation-completeness.cjs:15-70](), [src/i18n/index.ts:1-25]()

---

## Core Components and Data Structure

### 1. Translation Configuration (`src/i18n/index.ts`)
The initialization module configures resource binding, locale resolution, and interpolation parameters for `i18next`.
- **AvailableLanguages:** An exported array defining the supported locales (including `en`, `ja`, `zh-CN`, `ko-KR`, `no`, `it`, `pt`, `es`, `ar`, `fr`, `tr`, `de`, `uk`, `ca`, `id`) along with their native display names [.agents/skills/frontend-development/references/guide.md:52-52]().
- **Interpolation Protection:** `escapeValue` is set to `false` because React inherently guards against XSS injections. This configuration is essential for rendering format strings containing HTML-like interpolation tokens or inline command tags.

### 2. Translation JSON Structure (`src/i18n/translation.json`)
Translations reside in a flat key-value dictionary where each entry maps language codes to localized strings. This includes structured namespaces for file discovery configurations, error states, modal dialogs, and chat interfaces [src/i18n/translation.json:1-120]().

### 3. CI Completeness Validation (`scripts/check-translation-completeness.cjs`)
To prevent incomplete localizations from entering production builds, the test and commit pipeline executes `check-translation-completeness.cjs` [.agents/skills/frontend-development/references/guide.md:52-53]().
- **Completeness Verification:** Extracts active language codes from `src/i18n/index.ts` and asserts that every key in `translation.json` possesses a matching translation across all configured locales [.agents/skills/frontend-development/references/guide.md:52-53]().
- **Verbatim Detection:** Flags keys where all non-English language values are identical to the English string, which indicates an untranslated placeholder.
- **Allowlist Bypass:** `IDENTICAL_VALUE_ALLOWLIST` exempts brand names, technical identifiers, and symbols that remain uniform across all supported languages.

Sources: [.agents/skills/frontend-development/references/guide.md:50-53](), [src/i18n/translation.json:1-120](), [src/components/conversation-events/chat/event-message-components/event-group.tsx:80-105]()

---

## I18nKey Type System

The `I18nKey` type definition guarantees type-safety when developers invoke translation lookups via `react-i18next`. Passing an invalid or mistyped string key triggers a TypeScript compilation error [.agents/skills/frontend-development/references/guide.md:50-54]().

### Component Integration Pattern
React components import `useTranslation` and reference type-safe keys via the `I18nKey` enum [.agents/skills/frontend-development/references/guide.md:56-64]():

```tsx
// Example pattern in event groups and UI controls
const { t, i18n } = useTranslation("openhands");
const label = t(I18nKey.EVENT_GROUP$COLLAPSE);
```

### Key Naming Taxonomy
Keys follow a convention-based `CATEGORY$SUB_KEY` structure [.agents/skills/frontend-development/references/guide.md:70-71]():
- `COMMON$*`: Shared user interface fragments (e.g., confirmations, pagination labels).
- `CHAT_INTERFACE$*`: Chat operational statuses, timestamps, and input messages [src/i18n/translation.json:2-19]().
- `FILES$*`: File discovery workspace preferences, exclusion patterns, and symlink flags [src/i18n/translation.json:20-128]().
- `EVENT_GROUP$*`: Collapsible agent task step summaries and activity indicators [src/components/conversation-events/chat/event-message-components/event-group.tsx:100-105]().

Sources: [.agents/skills/frontend-development/references/guide.md:55-72](), [src/i18n/translation.json:1-128](), [src/components/conversation-events/chat/event-message-components/event-group.tsx:80-105]()

---

## Library Namespace and Embedded Usage

When embedded in larger host frameworks, Agent Canvas isolates its localization resources using the `openhands` i18next namespace to avoid global key collisions.

### Namespace and Session Activity Integration
The i18n layer coordinates with session activity components and conversation startup progress bars to display dynamic execution phases [src/components/features/chat/conversation-startup-progress.tsx:30-40]().

Title: Mapping Session Activities to Localized Strings
```mermaid
graph LR
    subgraph "Code Entity Space"
        ConversationStartupProgress["ConversationStartupProgress"]
        SessionActivityDetails["SessionActivityDetails"]
        sessionActivityLiveTitle["sessionActivityLiveTitle"]
    end
    
    subgraph "Natural Language Space"
        WaitingSandbox["COMMON$WAITING_FOR_SANDBOX"]
        PreparingRepo["EVENT_GROUP$PREPARING_WORKSPACE"]
        ConnectingAgent["EVENT_GROUP$CONNECTING_AGENT"]
    end
    
    ConversationStartupProgress -->|"status === WAITING_FOR_SANDBOX"| WaitingSandbox
    SessionActivityDetails -->|"sessionActivityLiveTitle"| sessionActivityLiveTitle
    sessionActivityLiveTitle -->|"phase === connecting"| ConnectingAgent
    ConversationStartupProgress -->|"status === PREPARING_REPOSITORY"| PreparingRepo
```

Sources: [src/components/features/chat/conversation-startup-progress.tsx:30-55](), [src/components/conversation-events/chat/event-message-components/session-activity.tsx:10-50]()

---

## Summary of Key Entities

| Entity | Role | File Path |
|--------|------|-----------|
| `I18nKey` | Type-safe enum for translation keys | [src/i18n/declaration.ts:1-29]() |
| `AvailableLanguages` | List of supported UI locales and display metadata | [src/i18n/index.ts:6-22]() |
| `translation.json` | Centralized multi-language dictionary store | [src/i18n/translation.json:1-120]() |
| `check-translation-completeness.cjs` | CI validation script checking translation coverage | [scripts/check-translation-completeness.cjs:1-149]() |
| `EventGroup` | Component rendering localized agent task summaries | [src/components/conversation-events/chat/event-message-components/event-group.tsx:70-110]() |
| `ConversationStartupProgress` | Component showing server-reported startup progress via i18n | [src/components/features/chat/conversation-startup-progress.tsx:23-55]() |

Sources: [src/i18n/declaration.ts:1-29](), [src/i18n/index.ts:6-22](), [src/i18n/translation.json:1-120](), [scripts/check-translation-completeness.cjs:1-149](), [src/components/conversation-events/chat/event-message-components/event-group.tsx:70-110](), [src/components/features/chat/conversation-startup-progress.tsx:23-55]()

---

# Page: Theming and Styling

# Theming and Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/context-menu/tools-context-menu.test.tsx](__tests__/components/context-menu/tools-context-menu.test.tsx)
- [__tests__/components/features/sidebar/sidebar.test.tsx](__tests__/components/features/sidebar/sidebar.test.tsx)
- [__tests__/scripts/raw-colors-lint.test.ts](__tests__/scripts/raw-colors-lint.test.ts)
- [__tests__/vite-config.test.ts](__tests__/vite-config.test.ts)
- [eslint.config.js](eslint.config.js)
- [src/components/features/controls/tools-context-menu.tsx](src/components/features/controls/tools-context-menu.tsx)
- [src/components/features/conversation-panel/conversation-card/conversation-card-context-menu.tsx](src/components/features/conversation-panel/conversation-card/conversation-card-context-menu.tsx)
- [src/components/features/conversation-panel/conversation-card/conversation-tag-chips.tsx](src/components/features/conversation-panel/conversation-card/conversation-tag-chips.tsx)
- [src/components/features/conversation/conversation-overview-context-menu.tsx](src/components/features/conversation/conversation-overview-context-menu.tsx)
- [src/components/features/conversation/conversation-tabs/conversation-tabs-context-menu.tsx](src/components/features/conversation/conversation-tabs/conversation-tabs-context-menu.tsx)
- [src/components/features/sidebar/sidebar-layout.ts](src/components/features/sidebar/sidebar-layout.ts)
- [src/components/features/sidebar/sidebar.tsx](src/components/features/sidebar/sidebar.tsx)
- [src/components/features/skills/skill-card-pill-row.tsx](src/components/features/skills/skill-card-pill-row.tsx)
- [src/components/shared/buttons/styled-tooltip.tsx](src/components/shared/buttons/styled-tooltip.tsx)
- [src/index.css](src/index.css)
- [src/tailwind.css](src/tailwind.css)

</details>



This page documents the multi-layered styling architecture of Agent Canvas (`@openhands/agent-canvas`), covering Tailwind CSS configuration, `src/tailwind.css`, `src/index.css`, runtime color themes in `src/themes`, HeroUI integration, styling lint rules (`raw-colors`), and shared styled components.

---

## Tailwind Configuration, `src/tailwind.css`, and `src/index.css`

Agent Canvas utilizes Tailwind CSS v4, configured to integrate with HeroUI and provide a semantic design system backed by a custom "Cool Grey" neutral scale.

### Core Configuration Files
- **`tailwind.config.js`**: Defines base theme extensions and component layers.
- **`src/tailwind.css`**: The main stylesheet entry point. It imports Tailwind v4 via `@import "tailwindcss";`, the HeroUI plugin (`../hero.ts`), and defines an `@theme inline` block mapping CSS custom properties to Tailwind utility classes [src/tailwind.css:1-12](). It also establishes `:root` variables for the default dark mode color theme [src/tailwind.css:96-166]().
- **`src/index.css`**: Complements the stylesheet entry by supplying base document styles and vendor resets.

### Semantic Aliases
Tailwind utilities map to semantic CSS variables ensuring consistent theming:
- `--color-primary`: Linked to `--oh-color-primary` [src/tailwind.css:17-17]().
- `--color-surface`: Linked to `--oh-surface` [src/tailwind.css:44-44]().
- `--color-foreground`: Linked to `--oh-foreground` [src/tailwind.css:49-49]().
- `--color-feedback-error` / `--color-feedback-success`: Mapped to readable theme text roles ensuring contrast compliance [src/tailwind.css:26-27]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ThemeSystem["SemanticThemeTokens"]
        TailwindEngine["TailwindCSSv4Engine"]
    end

    subgraph "CodeEntitySpace"
        CSS["src/tailwind.css"]
        IndexCSS["src/index.css"]
        Config["tailwind.config.js"]
        HeroConfig["hero.ts"]
    end

    ThemeSystem --> CSS
    TailwindEngine --> CSS
    IndexCSS --> CSS
    Config --> CSS
    HeroConfig --> CSS

    Sources: [tailwind.config.js:1-55](), [src/tailwind.css:1-166](), [src/index.css:1-50](), [hero.ts:1-65]()
```

Sources: [tailwind.config.js:1-55](), [src/tailwind.css:1-166](), [src/index.css:1-50](), [hero.ts:1-65]()

---

## Color Themes and Dynamic Injection (`src/themes/color-themes.ts`)

The application supports multiple runtime color themes (such as `openhands-neutral`, `openhands-deepsea`, `light-plus`, `solarized-light`, and `openhands-neo`) managed through `src/themes/color-themes.ts`.

### Key Mechanisms
- **`applyColorTheme(themeKey)`**: Applies a selected theme by injecting or updating a `<style id="oh-color-theme-override">` tag in `document.head`.
- **Doubled Scope Selectors**: To ensure theme overrides win over base stylesheet rules (even when React re-inserts base stylesheets dynamically), `applyColorTheme` generates override rules with doubled scope selectors like `[data-agent-server-ui][data-agent-server-ui]` and `[data-theme][data-theme]` [__tests__/themes/color-themes.test.tsx:135-151]().
- **Cascade Precedence**: On every theme application, the override style tag is re-appended to the end of `<head>` to maintain cascade precedence over static assets [__tests__/themes/color-themes.test.tsx:153-168]().

Sources: [src/themes/color-themes.ts:1-31](), [__tests__/themes/color-themes.test.tsx:1-200]()

---

## HeroUI Integration and Component Wrappers

Agent Canvas leverages HeroUI for complex components like Autocomplete, Tooltips, and Modals. These are customized via `hero.ts` and wrapped in shared UI components.

### Custom Wrappers
1. **`SettingsDropdownInput`**: Wraps HeroUI `Autocomplete` and `AutocompleteItem`, applying standardized form control classes (`formControlSettingsFieldClassName`) [src/components/features/settings/settings-dropdown-input.tsx:1-106]().
2. **`StyledTooltip`**: A wrapper around HeroUI `Tooltip` enforcing specific visual styling and z-index layers [src/components/shared/buttons/styled-tooltip.tsx:1-62]().
3. **`ModelSelector`**: Uses `Autocomplete` and `AutocompleteSection` to categorize LLM providers and models [src/components/shared/modals/settings/model-selector.tsx:1-217]().

Sources: [src/components/features/settings/settings-dropdown-input.tsx:1-106](), [src/components/shared/buttons/styled-tooltip.tsx:1-62](), [src/components/shared/modals/settings/model-selector.tsx:1-217]()

---

## Raw-Colors Lint Rule and Styling Guards

To prevent regressions in visual consistency, the project enforces strict custom ESLint rules defined in `eslint.config.js` and tested in `__tests__/scripts/raw-colors-lint.test.ts`.

- **`shadcn/no-raw-colors`**: Flags raw Tailwind color classes (e.g., `text-red-500`) or unregistered tokens, forcing the use of semantic tokens like `text-danger` or `bg-surface` [__tests__/scripts/raw-colors-lint.test.ts:28-109]().
- **Enforcement**: Warns or errors when raw palette classes are detected in migrated components, while allowing approved SVG paint-none classes or verified token structures [__tests__/scripts/raw-colors-lint.test.ts:73-108]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DesignContract["DesignSystemConstraints"]
        CodeReview["LintValidationEngine"]
    end

    subgraph "CodeEntitySpace"
        ESLintConfig["eslint.config.js"]
        RawColorTest["__tests__/scripts/raw-colors-lint.test.ts"]
    end

    DesignContract --> ESLintConfig
    CodeReview --> RawColorTest

    Sources: [eslint.config.js:1-178](), [__tests__/scripts/raw-colors-lint.test.ts:1-109]()
```

Sources: [eslint.config.js:1-178](), [__tests__/scripts/raw-colors-lint.test.ts:1-109]()

---

## Shared Styled Components and Form Control Classes

Standardized styling constants in `src/utils/form-control-classes.ts` ensure form inputs, buttons, and dropdowns maintain identical metrics and interactive states across views.

- **`formControlHeightClassName`**: `h-9 min-h-9` (36px control height) [src/utils/form-control-classes.ts:3-4]().
- **`formControlRadiusClassName`**: `rounded-lg` [src/utils/form-control-classes.ts:6-6]().
- **`formControlFieldClassName`**: Composes height, radius, border, surface background, focus rings, and disabled states for native and HeroUI fields [src/utils/form-control-classes.ts:73-82]().
- **`formControlBackNavButtonClassName`**: Outlined navigation button style with tertiary hover fill [src/utils/form-control-classes.ts:141]().

Sources: [src/utils/form-control-classes.ts:1-141]()

---

# Page: Onboarding Flow

# Onboarding Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md](.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md)

</details>



The purpose of this page is to document the first-run onboarding experience and home screen entry points for Agent Canvas, linking to child pages for the onboarding modal, home/workspace selection, and the setup guide tour [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md:1-11]().

For detailed information, refer to the child pages:
- [Onboarding Modal and Steps](#12.1)
- [Home Screen and Workspace Selection](#12.2)
- [Setup Guide Tour](#12.3)

---

## 12.1. Onboarding Modal and Steps

The onboarding flow is managed by `OnboardingHost` [src/components/features/onboarding/onboarding-host.tsx:39-72](), which evaluates backend health and existing settings to determine whether to render the `OnboardingModal` [src/components/features/onboarding/onboarding-modal.tsx:135-298](). The modal acts as a multi-step wizard tracking phases like `backend`, `agent`, `setup`, and `hello` [src/components/features/onboarding/onboarding-modal.tsx:40-52](), with no `openhands-onboarded` flag present in localStorage [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md:17-17]().

Each step is housed within a sliding rail container where inactive steps are absolutely positioned and active steps drive the layout height [src/components/features/onboarding/onboarding-modal.tsx:83-104]().

```mermaid
graph TD
    subgraph "Natural Language / UI Space"
        User["First-Run User"]
        Wizard["OnboardingModal Wizard"]
    end

    subgraph "Code Entity Space"
        OH["OnboardingHost.tsx"]
        OM["OnboardingModal.tsx"]
        CBS["CheckBackendStep.tsx"]
        CAS["ChooseAgentStep.tsx"]
        SLS["SetupLlmStep.tsx"]
        SAS["SetupAcpSecretsStep.tsx"]
        SHS["SayHelloStep.tsx"]
    end

    User --> OH
    OH -- "evaluates health" --> OM
    OM --> CBS
    OM --> CAS
    OM --> SLS
    OM --> SAS
    OM --> SHS
```
**Onboarding Wizard Architecture**

Key steps include:
- `CheckBackendStep`: Validates connectivity via `useBackendsHealth` [src/components/features/onboarding/steps/check-backend-step.tsx:154-156]() and handles cloud token replacement in locked modes [src/components/features/onboarding/steps/check-backend-step.tsx:136-142](), supporting public mode API key entry [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md:20-20]().
- `ChooseAgentStep`: Selects target agent kinds (`openhands` or ACP agents) [src/components/features/onboarding/steps/choose-agent-step.tsx:24-28]().
- `SetupLlmStep`: Configures language model profiles and default parameters like `ONBOARDING_DEFAULT_LLM_MODEL` [src/components/features/onboarding/steps/setup-llm-step.tsx:52-52]().
- `SetupAcpSecretsStep`: Prompts for required credentials if an ACP provider is chosen [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md:24-24]().
- `SayHelloStep`: Initializes the first conversation thread via `useCreateConversation` [src/components/features/onboarding/steps/say-hello-step.tsx:56-68]() and provides recommended automation links [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md:25-25]().

For details, see [Onboarding Modal and Steps](#12.1).

Sources: [src/components/features/onboarding/onboarding-host.tsx:39-72](), [src/components/features/onboarding/onboarding-modal.tsx:40-52](), [src/components/features/onboarding/onboarding-modal.tsx:83-104](), [src/components/features/onboarding/onboarding-modal.tsx:135-298](), [src/components/features/onboarding/steps/check-backend-step.tsx:136-142](), [src/components/features/onboarding/steps/check-backend-step.tsx:154-156](), [src/components/features/onboarding/steps/choose-agent-step.tsx:24-28](), [src/components/features/onboarding/steps/setup-llm-step.tsx:52-52](), [src/components/features/onboarding/steps/say-hello-step.tsx:56-68](), [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md:1-36]().

---

## 12.2. Home Screen and Workspace Selection

Once onboarding completes or is bypassed, users land on the main entry interface. This view integrates workspace configuration forms, git repository selection menus, and initial chat launchers [src/routes/home.tsx]().

```mermaid
graph LR
    subgraph "Natural Language / UI Space"
        Dashboard["Home Screen Dashboard"]
        RepoPicker["Repository Selector"]
    end

    subgraph "Code Entity Space"
        HCL["HomeChatLauncher"]
        WSF["WorkspaceSelectionForm"]
        RSF["RepoSelectionForm"]
        URW["use-resolved-workspaces"]
        URD["use-repository-data"]
    end

    Dashboard --> HCL
    HCL --> WSF
    HCL --> RSF
    WSF -- "resolves paths" --> URW
    RSF -- "queries repo" --> URD
```
**Home Workspace and Repository Binding**

- `WorkspaceSelectionForm`: Manages local folder browser inputs and cloud workspace targets using `use-resolved-workspaces`.
- `RepoSelectionForm`: Handles git repository, branch, and provider selections via `use-repository-data`.
- Checklist persistence is controlled via local storage flags such as `SIDEBAR_ONBOARDING_CHECKLIST_DISMISSED_STORAGE_KEY` [__tests__/components/onboarding/onboarding-modal.test.tsx:17-17](), aligning with the `F01.onboarding-skip-checklist` preference [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md:28-28]().

For details, see [Home Screen and Workspace Selection](#12.2).

Sources: [src/routes/home.tsx](), [__tests__/components/onboarding/onboarding-modal.test.tsx:17-17](), [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md:28-28]().

---

## 12.3. Setup Guide Tour

To assist new system administrators or enterprise users, Agent Canvas includes a super-admin setup guide and tour system. The tour engine highlights critical platform configuration controls, backend connection health endpoints, and cloud setup states.

- **Tour Engine & Types**: Coordinates step sequences, tooltips, and overlay themes.
- **Super-Admin Integration**: Governed by `use-super-admin-setup-guide` hooks to present relevant guides based on runtime capabilities.

For details, see [Setup Guide Tour](#12.3).

Sources: [src/components/features/onboarding/onboarding-host.tsx:39-72]()

---

# Page: Onboarding Modal and Steps

# Onboarding Modal and Steps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md](.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md)
- [__tests__/components/features/conversation/conversation-main.test.tsx](__tests__/components/features/conversation/conversation-main.test.tsx)
- [src/components/features/chat/chat-send-button.tsx](src/components/features/chat/chat-send-button.tsx)
- [src/components/features/conversation-panel/local-new-conversation-menu.tsx](src/components/features/conversation-panel/local-new-conversation-menu.tsx)
- [src/components/features/conversation/conversation-main/conversation-main.tsx](src/components/features/conversation/conversation-main/conversation-main.tsx)
- [src/components/features/onboarding/steps/say-hello-step.tsx](src/components/features/onboarding/steps/say-hello-step.tsx)

</details>



This technical documentation page covers the first-run onboarding experience in OpenHands (`@openhands/agent-canvas`), focusing on the multi-step wizard orchestrator `OnboardingModal`, `OnboardingHost`, the progress indicator, state management phases, and individual implementation steps: `CheckBackendStep`, `ChooseAgentStep`, `SetupLlmStep`, `SetupAcpSecretsStep`, and `SayHelloStep`.

## Architecture and Phase-Based Orchestration

The onboarding system uses a phase-based state machine rather than simple numeric indices to handle dynamic step skipping (e.g., when a backend is already healthy and reachable or when locked to a Cloud host). The top-level orchestrator is `OnboardingModal` defined in `src/components/features/onboarding/onboarding-modal.tsx`, which manages `OnboardingPhase` transitions (`"backend" | "agent" | "setup" | "hello"`) [src/components/features/onboarding/onboarding-modal.tsx:40-52]().

### Natural Language to Code Entity Mapping: Onboarding Stack

| Natural Language Concept | Code Symbol / Entity | File Path |
|:---|:---|:---|
| Onboarding Orchestrator | `OnboardingModal` | [src/components/features/onboarding/onboarding-modal.tsx:135-139]() |
| Onboarding Host Wrapper | `OnboardingHost` | [src/components/features/onboarding/onboarding-host.tsx:1-25]() |
| Slide Viewport Rail | `Slide` | [src/components/features/onboarding/onboarding-modal.tsx:83-84]() |
| Progress Indicator | `OnboardingProgressBar` | [src/components/features/onboarding/onboarding-progress-bar.tsx:10-14]() |
| Backend Health Probe | `useBackendsHealth` | [src/hooks/query/use-backends-health.ts:1-15]() |
| Cloud Lock Guard | `getLockedCloudHost`, `isSameCloudHost` | [src/api/agent-server-config.ts:1-30]() |
| Connectivity Check Step | `CheckBackendStep` | [src/components/features/onboarding/steps/check-backend-step.tsx:26-26]() |
| Agent Selection Step | `ChooseAgentStep` | [src/components/features/onboarding/steps/choose-agent-step.tsx:41-41]() |
| LLM Profile Setup Step | `SetupLlmStep` | [src/components/features/onboarding/steps/setup-llm-step.tsx:43-43]() |
| ACP Secrets Collection | `SetupAcpSecretsStep` | [src/components/features/onboarding/steps/setup-acp-secrets-step.tsx:32-32]() |
| Final Conversation Launch | `SayHelloStep` | [src/components/features/onboarding/steps/say-hello-step.tsx:28-28]() |

Sources: [src/components/features/onboarding/onboarding-modal.tsx:40-139](), [src/api/agent-server-config.ts:1-30]()

### Onboarding Flow & Skip Logic

```mermaid
graph TD
    Start[""StartOnboardingOnboardingModal""] --> CheckHealth[""useBackendsHealth active backend""]
    CheckHealth --> CheckConn{"Connected?"}
    
    CheckConn -- "No" --> BackendStep[""CheckBackendStep backend phase""]
    CheckConn -- "Yes" --> LockedCloud{"getLockedCloudHost match?"}
    
    LockedCloud -- "Mismatch" --> BackendStep
    LockedCloud -- "Match / None" --> AgentStep[""ChooseAgentStep agent phase""]
    
    BackendStep --> AgentStep
    AgentStep --> LLMStep[""SetupLlmStep setup phase""]
    LLMStep --> HelloStep[""SayHelloStep hello phase""]

    subgraph "State Machine Layer"
        CheckHealth
        CheckConn
        LockedCloud
    end
```
Sources: [src/components/features/onboarding/onboarding-modal.tsx:149-173](), [src/api/agent-server-config.ts:1-50]()

---

## Key Components and Step Implementations

### OnboardingModal, OnboardingHost, and Progress Bar
- **`OnboardingHost`**: Serves as the high-level boundary component that evaluates whether first-run conditions are met and conditionally mounts `OnboardingModal` over the app root.
- **`OnboardingModal` and Slide Rail**: Renders a sliding viewport container where inactive slides are positioned absolutely (`inset-0`, `pointer-events-none`) and the active step dictates container dimensions [src/components/features/onboarding/onboarding-modal.tsx:83-104](). The horizontal slide offset is computed dynamically via `(index - currentStep) * 100%` [src/components/features/onboarding/onboarding-modal.tsx:78-85]().
- **`OnboardingProgressBar`**: Renders a segmented or linear progress bar reflecting completed phases and the active step index within the wizard.

Sources: [src/components/features/onboarding/onboarding-modal.tsx:78-104]()

### CheckBackendStep
Implemented in `src/components/features/onboarding/steps/check-backend-step.tsx`, this step evaluates active backend connectivity. When no backend is selected (`isNoBackend`), it presents backend registration options and invokes `useBackendsHealth` to poll endpoint availability [src/components/features/onboarding/onboarding-modal.tsx:151-154]().

Sources: [src/components/features/onboarding/steps/check-backend-step.tsx:1-40]()

### ChooseAgentStep
Implemented in `src/components/features/onboarding/steps/choose-agent-step.tsx`, this step allows users to pick between standard OpenHands execution agents and ACP (Agent Client Protocol) providers (e.g., Claude Code, Codex, Gemini CLI). Selecting an ACP provider dynamically injects `SetupAcpSecretsStep` into the active wizard sequence.

Sources: [src/components/features/onboarding/steps/choose-agent-step.tsx:1-50]()

### SetupLlmStep
Implemented in `src/components/features/onboarding/steps/setup-llm-step.tsx`, this step embeds `LlmSettingsScreen` in an `embedded` profile configuration mode [src/routes/llm-settings.tsx:122-141]().
- **Default Model:** Pre-fills the form with `ONBOARDING_DEFAULT_LLM_MODEL` (`openai/gpt-5.6-sol`), matching `DEFAULT_SETTINGS.llm_model` [src/components/features/onboarding/steps/setup-llm-step.tsx:52-52]().
- **Profile Seeding:** `useOnboardingProfileSeed` reads active profiles or initializes a fresh profile configuration [src/components/features/onboarding/steps/setup-llm-step.tsx:106-165](). Saving coordinates through `useSaveLlmProfile` and `useApplyOnboardingAgentProfile` [src/components/features/onboarding/steps/setup-llm-step.tsx:17-19]().

Sources: [src/components/features/onboarding/steps/setup-llm-step.tsx:42-165]()

### SetupAcpSecretsStep
Implemented in `src/components/features/onboarding/steps/setup-acp-secrets-step.tsx`, this step collects required containerized credentials and secrets (e.g., `ANTHROPIC_API_KEY`, `CODEX_AUTH_JSON`) using definitions supplied by `getAcpProviderSecrets` [src/constants/acp-providers.ts:1-12]() and persisted via `SecretsService` [src/api/secrets-service/index.ts:1-20]().

Sources: [src/components/features/onboarding/steps/setup-acp-secrets-step.tsx:1-40]()

### SayHelloStep
Implemented in `src/components/features/onboarding/steps/say-hello-step.tsx`, this concluding step renders onboarding starter prompts and invokes `useCreateConversation` to initialize the user's first active session before closing the modal [src/components/features/onboarding/onboarding-modal.tsx:124-124]().

Sources: [src/components/features/onboarding/steps/say-hello-step.tsx:28-75]()

---

## Data Flow: Settings and Profile Persistence

When completing LLM configuration during onboarding, settings flow through specialized mutations interacting with profile services and API endpoints.

### Natural Language to Code Entity Mapping: Profile Persistence

```mermaid
graph LR
    subgraph "UI Component Layer"
        SetupLlmStep[""SetupLlmStep setup-llm-step.tsx""]
        LlmSettingsScreen[""LlmSettingsScreen llm-settings.tsx""]
    end
    
    subgraph "React Query Mutations"
        useSaveLlmProfile[""useSaveLlmProfile use-save-llm-profile.ts""]
        useApplyOnboardingAgentProfile[""useApplyOnboardingAgentProfile use-apply-onboarding-agent-profile.ts""]
    end
    
    subgraph "Backend Client API"
        ProfilesService[""ProfilesService profiles-service.api.ts""]
        AgentProfilesService[""AgentProfilesService agent-profiles-service.api.ts""]
    end
    
    SetupLlmStep --> LlmSettingsScreen
    LlmSettingsScreen -->|onSaveSuccess payload| useSaveLlmProfile
    useSaveLlmProfile --> ProfilesService
    SetupLlmStep -->|bindProfileRef| useApplyOnboardingAgentProfile
    useApplyOnboardingAgentProfile --> AgentProfilesService
```
Sources: [src/components/features/onboarding/steps/setup-llm-step.tsx:17-20](), [src/api/profiles-service/profiles-service.api.ts:1-35](), [src/api/agent-profiles-service/agent-profiles-service.api.ts:1-30]()

---

## Technical Implementation Details

### Analytics Tracking and Storage Keys
- **Telemetry:** Onboarding lifecycle milestones are tracked via `useTracking` bindings (`trackOnboardingStarted`, `trackOnboardingStepViewed`, `trackOnboardingCompleted`, `trackOnboardingSkipped`) [src/components/features/onboarding/onboarding-modal.tsx:143-148]().
- **Checklist Dismissal:** Sidebar onboarding checklists respect `SIDEBAR_ONBOARDING_CHECKLIST_DISMISSED_STORAGE_KEY` [__tests__/components/onboarding/onboarding-modal.test.tsx:17-17]().

### Testing Infrastructure
- **Component Tests:** `__tests__/components/onboarding/onboarding-modal.test.tsx` mocks `ServerClient`, `ProfilesClient`, and `AgentProfilesClient` to test step progression, backend auto-skipping, and default model propagation [__tests__/components/onboarding/onboarding-modal.test.tsx:42-81]().

Sources: [src/components/features/onboarding/onboarding-modal.tsx:143-148](), [__tests__/components/onboarding/onboarding-modal.test.tsx:40-120]()

---

# Page: Home Screen and Workspace Selection

# Home Screen and Workspace Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/features/chat/conversation-launch-view.test.tsx](__tests__/components/features/chat/conversation-launch-view.test.tsx)
- [__tests__/components/features/home/home-chat-launcher-failed-launch.test.tsx](__tests__/components/features/home/home-chat-launcher-failed-launch.test.tsx)
- [__tests__/components/features/home/home-chat-launcher.test.tsx](__tests__/components/features/home/home-chat-launcher.test.tsx)
- [__tests__/components/features/home/home-git-selection-preview.test.tsx](__tests__/components/features/home/home-git-selection-preview.test.tsx)
- [__tests__/components/features/home/workspace-selection-form.test.tsx](__tests__/components/features/home/workspace-selection-form.test.tsx)
- [__tests__/hooks/query/use-start-tasks.test.tsx](__tests__/hooks/query/use-start-tasks.test.tsx)
- [__tests__/stores/home-store.test.ts](__tests__/stores/home-store.test.ts)
- [src/components/features/chat/conversation-launch-view.tsx](src/components/features/chat/conversation-launch-view.tsx)
- [src/components/features/chat/task-startup-progress.tsx](src/components/features/chat/task-startup-progress.tsx)
- [src/components/features/conversation-panel/start-task-card/start-task-card.tsx](src/components/features/conversation-panel/start-task-card/start-task-card.tsx)
- [src/components/features/home/home-chat-launcher.tsx](src/components/features/home/home-chat-launcher.tsx)
- [src/components/features/home/home-git-control-bar-preview.tsx](src/components/features/home/home-git-control-bar-preview.tsx)
- [src/components/features/home/shared/generic-dropdown-menu.tsx](src/components/features/home/shared/generic-dropdown-menu.tsx)
- [src/components/features/home/workspace-dropdown/folder-browser-modal.tsx](src/components/features/home/workspace-dropdown/folder-browser-modal.tsx)
- [src/components/features/home/workspace-dropdown/manage-workspaces-modal.tsx](src/components/features/home/workspace-dropdown/manage-workspaces-modal.tsx)
- [src/hooks/query/use-active-conversation.ts](src/hooks/query/use-active-conversation.ts)
- [src/hooks/query/use-start-tasks.ts](src/hooks/query/use-start-tasks.ts)
- [src/hooks/use-remembered-repository-selection.ts](src/hooks/use-remembered-repository-selection.ts)
- [src/stores/conversation-launch-store.ts](src/stores/conversation-launch-store.ts)
- [src/stores/home-store.ts](src/stores/home-store.ts)

</details>



The Home Screen and Workspace Selection system provides the primary entry point for users to initialize agent sessions. It facilitates the selection of local filesystem directories or remote Git repositories, branch management, plugin configuration, and prompt drafting before a conversation begins.

## Purpose and Scope

This document details the architecture, state management, and data flow of the home route interface in OpenHands. It covers `HomeChatLauncher` (`src/components/features/home/home-chat-launcher.tsx`), `WorkspaceSelectionForm`, `RepoSelectionForm`, the workspace dropdown, the folder browser modal, git integration hooks, the conversation launch store (`src/stores/conversation-launch-store.ts`), and the conversation creation pipeline.

---

## 1. Overview and Architecture

The home route centers around `HomeChatLauncher` (`src/components/features/home/home-chat-launcher.tsx`), which serves as the orchestrator for starting new tasks [src/components/features/home/home-chat-launcher.tsx:52-67](). Depending on the active backend type (Local vs. Cloud), the launcher toggles between selection forms: `WorkspaceSelectionForm` for local directory browsing and repository selection components for cloud workflows.

Title: "Home Screen Architecture and Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        HCL["HomeChatLauncher"]
        WSF["WorkspaceSelectionForm"]
        FBM["FolderBrowserModal"]
        MWM["ManageWorkspacesModal"]
    end

    subgraph "CodeEntitySpace"
        CLS["useConversationLaunchStore"]
        CC["useCreateConversation"]
        GS["GitService"]
        URW["useResolvedWorkspaces"]
    end

    HCL --> WSF
    WSF --> URW
    URW --> FBM
    FBM --> MWM
    HCL --> CC
    HCL --> CLS
    HCL --> GS
```
Sources: [src/components/features/home/home-chat-launcher.tsx:52-114](), [src/hooks/query/use-resolved-workspaces.ts:52-88](), [src/stores/conversation-launch-store.ts:40-105]()

---

## 2. Local Workspace Selection and Resolution

For local backends, workspaces are resolved dynamically via the `useResolvedWorkspaces` hook. Workspaces are aggregated from three distinct sources:
1. **Explicitly Added**: Workspaces manually added by the user using `FolderBrowserModal`.
2. **Parent-Derived**: Immediate subdirectories of saved workspace parent paths.
3. **Implicit Parents**: Well-known directories included automatically in development mode.

### Workspace Resolution Pipeline
The resolution pipeline coordinates local storage, directory searching, and UI modals such as `ManageWorkspacesModal` (`src/components/features/home/workspace-dropdown/manage-workspaces-modal.tsx`) which allows users to view, verify, and prune active workspace paths and parent directories [src/components/features/home/workspace-dropdown/manage-workspaces-modal.tsx:32-68]().

Title: "Workspace Resolution and Management Data Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        MWM["ManageWorkspacesModal"]
        FBM["FolderBrowserModal"]
    end

    subgraph "CodeEntitySpace"
        ULW["useLocalWorkspaces"]
        URW["useResolvedWorkspaces"]
        SS["searchAllSubdirectories"]
    end

    MWM --> ULW
    FBM --> URW
    URW --> SS
    ULW --> URW
```
Sources: [src/components/features/home/workspace-dropdown/manage-workspaces-modal.tsx:32-68](), [src/hooks/query/use-resolved-workspaces.ts:52-136]()

---

## 3. Git Repository Selection and Dropdowns

When operating with cloud backends or repository-based workflows, repository selection is handled via `GitService` and dedicated React hooks.

| Component / Hook | Role | Data Source |
|------------------|------|-------------|
| `GitProviderDropdown` | Selects git provider (GitHub, GitLab) | `useUserProviders` |
| `GitRepoDropdown` | Searchable repository picker | `GitService.searchGitRepositories` [src/api/git-service/git-service.api.ts:61-86]() |
| `GitBranchDropdown` | Branch selector | `GitService.getRepositoryBranches` [src/api/git-service/git-service.api.ts:132-149]() |
| `useUrlSearch` | URL parser and repository finder | `GitService.searchGitRepositories` |

Sources: [src/api/git-service/git-service.api.ts:60-182](), [__tests__/hooks/query/use-git-repositories.test.ts:102-216]()

---

## 4. Conversation Launch Architecture and Store

To maintain high perceived performance before a conversation is fully established on the agent server, the frontend utilizes `useConversationLaunchStore` (`src/stores/conversation-launch-store.ts`) [src/stores/conversation-launch-store.ts:40-105]() and `useStartTasks` (`src/hooks/query/use-start-tasks.ts`) [src/hooks/query/use-start-tasks.ts:30-121]().

- **In-Memory Handoff**: `useConversationLaunchStore` creates an ephemeral launch ID (`launch-*`) when a user submits a prompt, tracking the message, files, attachments, and target task ID before server confirmation [src/stores/conversation-launch-store.ts:10-22]().
- **Task Polling**: `useStartTasks` queries background start tasks (`task-*`) on cloud backends, polling for readiness and automatically invalidating conversation queries once the server reports a `READY` execution state [src/hooks/query/use-start-tasks.ts:53-95]().
- **Launch View**: `ConversationLaunchView` renders progress states and offers a fallback or editing option if task initialization fails [src/components/features/chat/conversation-launch-view.tsx:20-124]().

Sources: [src/stores/conversation-launch-store.ts:1-105](), [src/hooks/query/use-start-tasks.ts:30-121](), [src/components/features/chat/conversation-launch-view.tsx:20-124]()

---

## 5. Conversation Initialization and Payload Construction

When a user submits a prompt in `HomeChatLauncher`, the submission handler orchestrates payload creation and routing [src/components/features/home/home-chat-launcher.tsx:52-125]().

### Submission Logic and Attachments
- **Payload Building**: Combines working directories (for local backends) or repository/branch metadata (for cloud backends) with optional plugin specifications (`PluginSpec`) [src/components/features/home/home-chat-launcher.tsx:43-106]().
- **Attachment Handling**: If images or files are attached to the home launcher input, the system creates the conversation first, queues pending task attachments via `setPendingTaskAttachments`, and delivers the message via `sendMessageWithAttachments` [src/components/features/home/home-chat-launcher.tsx:1-21]().

Sources: [src/components/features/home/home-chat-launcher.tsx:1-125](), [src/stores/pending-task-attachments-store.ts:1-11]()

---

## 6. Navigation, Persistence, and State Management

The system persists the user's selected local workspace path in `sessionStorage` under `oh:home-selected-workspace-path`. When returning to the home screen, hooks restore previous selections automatically if valid.

Navigation to the active session is managed via `useNavigation`, transitioning from the root route (`/`) to `/conversations/:id` upon successful creation or task resolution [src/components/features/chat/conversation-launch-view.tsx:35-39]().

Sources: [src/components/features/home/workspace-selection-form.tsx:38-140](), [src/components/features/chat/conversation-launch-view.tsx:35-39]()

---

# Page: Setup Guide Tour

# Setup Guide Tour

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/manifest/manifest-setup-dialog.test.tsx](__tests__/components/manifest/manifest-setup-dialog.test.tsx)
- [__tests__/manifests/manifest-validation.test.ts](__tests__/manifests/manifest-validation.test.ts)
- [__tests__/utils/automation-catalog.test.ts](__tests__/utils/automation-catalog.test.ts)
- [__tests__/utils/recommended-automation-rail.test.ts](__tests__/utils/recommended-automation-rail.test.ts)
- [src/api/cloud/settings-service.api.ts](src/api/cloud/settings-service.api.ts)
- [src/components/features/automations/recommended-automations-launcher.tsx](src/components/features/automations/recommended-automations-launcher.tsx)
- [src/components/features/automations/recommended-automations-rail.tsx](src/components/features/automations/recommended-automations-rail.tsx)
- [src/components/features/automations/unlikely-integration-notice-modal.tsx](src/components/features/automations/unlikely-integration-notice-modal.tsx)
- [src/hooks/query/use-native-git-integrations.ts](src/hooks/query/use-native-git-integrations.ts)

</details>



## Purpose and Scope
This document provides comprehensive technical documentation for the Super-Admin Setup Guide and interactive Tour Engine in Agent Canvas (`src/components/features/setup-guide/super-admin-setup-guide.tsx` [src/components/features/setup-guide/super-admin-setup-guide.tsx:1-79]()). It covers the underlying cloud setup-state architecture, the React hooks managing guide progression, tour specification data structures, the wrapper around `driver.js` (`src/components/features/setup-guide/tour/tour-engine.ts` [src/components/features/setup-guide/tour/tour-engine.ts:1-15]()), custom theming, and event-driven tour step completion lifecycles.

---

## 1. Cloud Setup-State Architecture and Hooks

The setup guide is driven by server-side state retrieved from an OpenHands Enterprise backend (`src/api/cloud/setup-state-service.api.ts`()). The hook `useSuperAdminSetupGuide` queries `GET /api/admin/setup-state` to determine the visibility of the guide, the assigned organization ID, and the completion status of individual onboarding tasks (`src/api/cloud/types.ts` [src/api/cloud/types.ts:66-72]()).

### Data Flow and State Definitions
The state payload consists of `CloudSetupState` which contains optional `guide_steps` for the primary Super Admin (`src/api/cloud/types.ts` [src/api/cloud/types.ts:72]()).

```mermaid
graph TD
    subgraph "Code Entity Space"
        API["setup-state-service.api.ts"]
        Hook["useSuperAdminSetupGuide"]
        Widget["SuperAdminSetupGuide"]
    end
    
    subgraph "Natural Language Space"
        CloudServer["Enterprise Cloud Backend"] -->|"GET /api/admin/setup-state"| API
        API -->|"CloudSetupState"| Hook
        Hook -->|"steps, completedCount, nextStep"| Widget
    end

    style API fill:none,stroke:#333,stroke-width:2px
    style Hook fill:none,stroke:#333,stroke-width:2px
    style Widget fill:none,stroke:#333,stroke-width:2px
```

* Sources: `src/api/cloud/types.ts` [src/api/cloud/types.ts:66-72](), `__tests__/components/features/setup-guide/super-admin-setup-guide.test.tsx` [__tests__/components/features/setup-guide/super-admin-setup-guide.test.tsx:106-110]()

---

## 2. Super Admin Setup Guide Widget

The floating lower-right guide widget (`src/components/features/setup-guide/super-admin-setup-guide.tsx` [src/components/features/setup-guide/super-admin-setup-guide.tsx:77-79]()) renders the progress bar, completion counts, and links or triggers for each setup step.

### Step Navigation and Event Listeners
When a user completes an action, custom events (`SUPER_ADMIN_SETUP_STEP_EVENT`) trigger progression or automatic launching of the next step's tour (`src/components/features/setup-guide/super-admin-setup-guide.tsx` [src/components/features/setup-guide/super-admin-setup-guide.tsx:130-166]()).

```mermaid
graph TD
    subgraph "Code Entity Space"
        EventDispatcher["super-admin-setup-step-event.ts"]
        GuideComponent["SuperAdminSetupGuide"]
        TourLauncher["startSetupGuideTour"]
    end

    subgraph "Natural Language Space"
        UserAction["User completes setup action"] -->|"dispatches custom event"| EventDispatcher
        EventDispatcher -->|"SUPER_ADMIN_SETUP_STEP_EVENT"| GuideComponent
        GuideComponent -->|"fetches fresh setup state"| Refetch["refetch()"]
        GuideComponent -->|"starts next tour"| TourLauncher
    end

    style EventDispatcher fill:none,stroke:#333,stroke-width:2px
    style GuideComponent fill:none,stroke:#333,stroke-width:2px
    style TourLauncher fill:none,stroke:#333,stroke-width:2px
```

* Sources: `src/components/features/setup-guide/super-admin-setup-guide.tsx` [src/components/features/setup-guide/super-admin-setup-guide.tsx:1-178]()

---

## 3. Tour Types and Specifications

Tours are defined statically via specifications (`src/components/features/setup-guide/tour/setup-guide-tour.ts` [src/components/features/setup-guide/tour/setup-guide-tour.ts:18-63]()) using types declared in `tour-types.ts` [src/components/features/setup-guide/tour/tour-types.ts:5-34]()).

### Key Interfaces
* `GuidedTourStop`: Defines individual spotlight popovers, targeting CSS selectors via `anchor`, specifying `route`, and setting completion hooks such as `waitForComplete` or `advanceOnClick` [src/components/features/setup-guide/tour/tour-types.ts:5-34]().
* `GuidedTour`: Groups an ordered collection of `GuidedTourStop` entries under a unique `id` [src/components/features/setup-guide/tour/tour-types.ts:36-39]().

```typescript
export interface GuidedTourStop {
  id: string;
  route?: string;
  anchor: string;
  title: string;
  body: string;
  side?: GuidedTourSide;
  advanceOnClick?: string;
  waitForComplete?: SuperAdminSetupStepId;
  interactive?: boolean;
  hideFooter?: boolean;
}
```

* Sources: `src/components/features/setup-guide/tour/tour-types.ts` [src/components/features/setup-guide/tour/tour-types.ts:1-46](), `src/components/features/setup-guide/tour/setup-guide-tour.ts` [src/components/features/setup-guide/tour/setup-guide-tour.ts:1-63]()

---

## 4. Tour Engine & driver.js Integration

The tour engine (`src/components/features/setup-guide/tour/tour-engine.ts` [src/components/features/setup-guide/tour/tour-engine.ts:1-15]()) wraps `driver.js` to manage multi-step spotlights across route transitions, asynchronous DOM element resolution, and event-driven step termination.

### Execution Lifecycle
1. **Initialization:** `startGuidedTour` clears existing drivers, verifies the target route, and resolves the first anchor element with a timeout (`src/components/features/setup-guide/tour/tour-engine.ts` [src/components/features/setup-guide/tour/tour-engine.ts:179-197]()).
2. **Waiting States:** If a stop relies on `waitForComplete`, the engine attaches listeners to `SUPER_ADMIN_SETUP_STEP_EVENT` to automatically advance or conclude the tour (`__tests__/components/features/setup-guide/tour-engine.test.ts` [__tests__/components/features/setup-guide/tour-engine.test.ts:86-101]()).
3. **Interactive Overlays:** Stops marked `interactive` allow click events to pass through background overlays while keeping the target element highlighted (`src/components/features/setup-guide/tour/tour-engine.ts` [src/components/features/setup-guide/tour/tour-engine.ts:71-76]()).

* Sources: `src/components/features/setup-guide/tour/tour-engine.ts` [src/components/features/setup-guide/tour/tour-engine.ts:1-222](), `__tests__/components/features/setup-guide/tour-engine.test.ts` [__tests__/components/features/setup-guide/tour-engine.test.ts:1-102]()

---

## 5. Tour Theming & CSS Scoping

Visual styling for the driver.js popovers and spotlight overlays is isolated in `tour-theme.css` [src/components/features/setup-guide/tour/tour-theme.css:1-1]() and imported directly by `tour-engine.ts` [src/components/features/setup-guide/tour/tour-engine.ts:1-10]()).

* **Body Classes:** Controls layout flags like `.oh-setup-tour-interactive` and `.oh-setup-tour-waiting` during asynchronous DOM element resolution (`src/components/features/setup-guide/tour/tour-engine.ts` [src/components/features/setup-guide/tour/tour-engine.ts:17-22]()).

* Sources: `src/components/features/setup-guide/tour/tour-theme.css` [src/components/features/setup-guide/tour/tour-theme.css:1-1](), `src/components/features/setup-guide/tour/tour-engine.ts` [src/components/features/setup-guide/tour/tour-engine.ts:1-22]()

---

# Page: Telemetry and Analytics

# Telemetry and Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/scripts/dev-safe.test.ts](__tests__/scripts/dev-safe.test.ts)
- [__tests__/scripts/dev-static.test.ts](__tests__/scripts/dev-static.test.ts)
- [__tests__/scripts/dev-with-automation.test.ts](__tests__/scripts/dev-with-automation.test.ts)
- [scripts/dev-safe.mjs](scripts/dev-safe.mjs)
- [scripts/dev-static.mjs](scripts/dev-static.mjs)
- [scripts/dev-with-automation.mjs](scripts/dev-with-automation.mjs)

</details>



## Purpose and Scope

This document describes the telemetry and analytics infrastructure for the `@openhands/agent-canvas` package. The system provides insights into library usage, feature adoption, and error rates while strictly adhering to user privacy and consent requirements.

The architecture centers around a **PostHog** integration that handles event delivery, identity reconciliation across different backend types (Local vs. Cloud), and consent management.

For implementation details, see:
- [Telemetry Service](#13.1) — Detailed documentation of the telemetry service (`src/services/telemetry.ts`), PostHog instance isolation, and backend context decoration.
- [Tracking Hooks and Identity](#13.2) — Documentation on React hooks for event tracking (`useTracking`), identity synchronization (`useTelemetryIdentity`), and cross-service consent propagation.

Sources: [src/services/telemetry.ts:1-80]()

---

## System Architecture

The telemetry system bridges the frontend application with PostHog's ingestion infrastructure. It uses a reverse proxy (`z.openhands.dev`) by default to ensure reliable delivery through ad-blockers [src/services/telemetry.ts:76-77]().

### Telemetry Component Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction[""User Action (e.g. Start Chat)""]
        Consent[""User Consent Decision""]
    end

    subgraph "Code Entity Space (Agent Canvas Frontend)"
        TH[""useTracking Hook (src/hooks/use-tracking.ts)""]
        TS[""Telemetry Service (src/services/telemetry.ts)""]
        TID[""useTelemetryIdentity (src/hooks/use-telemetry-identity.ts)""]
        TC[""telemetry-context.ts utilities""]
    end

    subgraph "External Ingestion"
        PH[""PostHog JS Instance ('agent-canvas')""]
        PROXY[""Reverse Proxy (z.openhands.dev)""]
    end

    UserAction --> TH
    Consent --> TS
    TH --> TS
    TID --> TS
    TS -- "addCanvasEventProperties" --> TC
    TS -- "capture" --> PH
    PH --> PROXY
```

Sources: [src/services/telemetry.ts:64-77](), [src/hooks/use-tracking.ts:48-81](), [src/hooks/use-telemetry-identity.ts:54-65]()

---

## Consent and Privacy

OpenHands follows an "opt-in" philosophy for all behavioral tracking. Only an anonymous installation event is sent by default to track package reach. For comprehensive details on consent configuration and persistence, see [Telemetry Service](#13.1) and [Tracking Hooks and Identity](#13.2).

### Consent Lifecycle
1. **Installation**: A `canvas_install` event is sent immediately on first use, regardless of consent. This is anonymous and contains no PII [src/services/telemetry.ts:9-10]().
2. **Consent Persistence**: Consent is stored in `localStorage` under `openhands-telemetry-consent` [src/services/telemetry.ts:54]().
3. **Revocation**: When consent is denied, `posthog.opt_out_capturing()` is called. A pending revocation ID is tracked to allow synchronization with backends [src/services/telemetry.ts:57-58]().
4. **Automation Sync**: For local backends, consent is propagated to the automation sidecar.

### Telemetry Configuration
| Property | Code Symbol / Default | Code Reference |
| :--- | :--- | :--- |
| **Instance Name** | `agent-canvas` | [src/services/telemetry.ts:64]() |
| **Default Host** | `https://z.openhands.dev` | [src/services/telemetry.ts:76]() |
| **Consent Key** | `openhands-telemetry-consent` | [src/services/telemetry.ts:54]() |
| **Package Name** | `@openhands/agent-canvas` | [src/services/telemetry.ts:164]() |

Sources: [src/services/telemetry.ts:35-64]()

---

## Identity Reconciliation

The system reconciles anonymous frontend sessions with authenticated backend identities, specifically for Cloud users, while maintaining isolation for local users.

```mermaid
sequenceDiagram
    participant FE as "useTelemetryIdentity (src/hooks/use-telemetry-identity.ts)"
    participant TS as "Telemetry Service (src/services/telemetry.ts)"
    participant PH as "PostHog Instance"

    FE->>FE: Check Active Backend
    
    alt is Cloud Backend
        FE->>TS: setTelemetryIdentity(userId, { email })
        TS->>PH: identify(userId, { email })
        Note over PH: Links anonymous ID to Cloud User
    else is Local Backend
        FE->>TS: setTelemetryIdentity(null)
        TS->>PH: reset(false)
        Note over PH: Clears user identity but keeps device ID
    end
```

Sources: [src/hooks/use-telemetry-identity.ts:54-86]()

---

## Event Tracking and Decoration

Events are decorated with rich metadata via a `before_send` interceptor before ingestion by PostHog. For implementation specifics on tracking hooks, see [Tracking Hooks and Identity](#13.2).

### Automatic Context Injection
Every event captured automatically includes properties derived from `telemetry-context.ts`:
* **Backend Context**: `backend_kind`, `agent_server_version`, and `automation_sdk_version` [src/services/telemetry-context.ts:15-21]().
* **Cloud Context**: `cloud_user_id`, `cloud_user_email`, and `cloud_org_id` [src/services/telemetry-context.ts:9-13]().
* **Package Info**: `package_name` and `package_version` from `package.json` [src/services/telemetry.ts:164-165]().

### High-Level Tracking Methods
The `useTracking` hook provides semantic wrappers for tracking:
* `trackConversationCreated`: Logs `conversation_id`, `agent_type`, and workspace parameters [src/hooks/use-tracking.ts:87-123]().
* `trackAutomationSetupCreated`: Monitors the automation creation funnel [src/hooks/use-tracking.ts:181-192]().
* `trackLoginButtonClick`: Logs authentication clicks [src/hooks/use-tracking.ts:83-85]().

Sources: [src/hooks/use-tracking.ts:48-81](), [src/services/telemetry-context.ts:9-21]()

---

# Page: Telemetry Service

# Telemetry Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/scripts/dev-safe.test.ts](__tests__/scripts/dev-safe.test.ts)
- [__tests__/scripts/dev-static.test.ts](__tests__/scripts/dev-static.test.ts)
- [__tests__/scripts/dev-with-automation.test.ts](__tests__/scripts/dev-with-automation.test.ts)
- [scripts/dev-safe.mjs](scripts/dev-safe.mjs)
- [scripts/dev-static.mjs](scripts/dev-static.mjs)
- [scripts/dev-with-automation.mjs](scripts/dev-with-automation.mjs)

</details>



The Telemetry service provides anonymous usage tracking for the `@openhands/agent-canvas` package. It utilizes the PostHog SDK for reliable event delivery with built-in batching, retry logic, and offline support [src/services/telemetry.ts:1-7](). The service balances product telemetry needs with user privacy, enforcing a strict consent model and supporting complete opt-out mechanisms.

## Tracking Philosophy and Architecture

The service operates under a tiered tracking model:
1.  **Install Event (`canvas_install`)**: Sent immediately upon first use to track unique installations. This is anonymous and contains no PII [src/services/telemetry.ts:8-10]().
2.  **Session/Custom Events**: Only captured after a user explicitly grants consent via the consent banner [src/services/telemetry.ts:11-12]().
3.  **Ad Blocker Resilience**: Telemetry is routed through OpenHands' reverse proxy (`https://z.openhands.dev`) to avoid ad blockers, though library consumers can override this via `VITE_POSTHOG_HOST` [src/services/telemetry.ts:14-18]().
4.  **Hard Disables**: Telemetry can be entirely disabled via `VITE_DO_NOT_TRACK`, the browser's Do Not Track setting, or runtime injection of `window.__AGENT_CANVAS_DO_NOT_TRACK__ = true` by the static server [src/services/telemetry.ts:24-32](). Under any of these conditions, the PostHog client is never initialized.

### Named Instance Isolation
To prevent conflicts with other PostHog instances in host applications, the service initializes a named PostHog instance identified as `agent-canvas` [src/services/telemetry.ts:64](). This ensures persistence and configuration remain strictly isolated to the library's scope [src/services/telemetry.ts:122-133]().

Sources: [src/services/telemetry.ts:1-33](), [src/services/telemetry.ts:64-83]()

## Implementation Detail

### Core Data Flow

The following sequence diagram illustrates the lifecycle of a telemetry event, from the UI invocation to final PostHog ingestion, including backend context decoration.

```mermaid
sequenceDiagram
    participant UI as "useTracking"
    participant Svc as "trackEvent"
    participant PH as "PostHogInstance"
    participant Interceptor as "before_send"
    participant Proxy as "PostHogProxy"

    UI->>Svc: "trackEvent(name, props)"
    Svc->>PH: "capture(name, props)"
    PH->>Interceptor: "before_send(event)"
    Note over Interceptor: "Decorates backend_kind, client_version, etc."
    Interceptor-->>PH: "Decorated Event Object"
    PH->>Proxy: "POST /batch/"
```

Sources: [src/services/telemetry.ts:151-192](), [src/__tests__/services/telemetry.test.ts:134-154]()

### System Entities Mapping

This diagram maps conceptual telemetry operations to their underlying code entities, bridging natural language concepts to concrete code symbols.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        Consent["UserConsentState"]
        Identity["UserIdentityCloud"]
        Context["BackendMetadata"]
        Revocation["OptOutSync"]
    end

    subgraph CodeEntitySpace
        S_Consent["setTelemetryConsent"]
        S_Identity["setTelemetryIdentity"]
        S_Context["setTelemetryBackendContext"]
        S_Revocation["clearPendingLocalTelemetryRevocation"]
        Store["localStorage"]
        Init["initializePostHogClient"]
    end

    Consent --> S_Consent
    S_Consent --> Store
    Identity --> S_Identity
    Context --> S_Context
    Revocation --> S_Revocation
    
    S_Context -.-> Init
    S_Identity -.-> Init
    Init --> PH["PostHogClient"]
```

Sources: [src/services/telemetry.ts:54-63](), [src/services/telemetry.ts:184-215](), [src/services/telemetry.ts:245-277]()

## Key Functions and Classes

The telemetry module exposes a functional API to manage configuration, identity, and consent:

| Function / Symbol | Purpose |
| :--- | :--- |
| `configureTelemetry` | Configures PostHog API keys, API hosts, and UI hosts at runtime [src/services/telemetry.ts:84-91]() |
| `setTelemetryConsent` | Persists user consent state (`granted`, `denied`) to `localStorage` [src/services/telemetry.ts:108-114]() |
| `trackInstall` | Captures the one-time anonymous `canvas_install` telemetry event [src/services/telemetry.ts:326-340]() |
| `initializePostHogClient` | Asynchronously initializes the named `agent-canvas` PostHog instance [src/services/telemetry.ts:184-215]() |
| `setTelemetryIdentity` | Links distinct user IDs and custom properties to the active telemetry session [src/services/telemetry.ts:149-160]() |

Sources: [src/services/telemetry.ts:84-340]()

## Context Decoration (`before_send`)

Every event captured by the `agent-canvas` PostHog instance passes through a `before_send` interceptor. This function automatically injects standard client and deployment metadata into every event payload:
*   `client_source`: Source client identifier [src/api/client-source.ts:1-5]()
*   `client_version`: Version string of the Agent Canvas client [src/api/client-source.ts:1-10]()
*   `backend_kind`: Active backend deployment kind (`local` or `remote`) [src/services/telemetry-context.ts:5-41]()
*   `agent_server_version`: Version of the connected agent server instance [src/services/telemetry-context.ts:15-21]()
*   `automation_sdk_version`: Version of the automation sidecar SDK [src/services/telemetry-context.ts:15-21]()

Sources: [src/services/telemetry.ts:151-192](), [src/services/telemetry-context.ts:43-67]()

## Consent Persistence and Revocation

### Local Persistence
Consent states are stored in `localStorage` under keys such as `openhands-telemetry-consent` [src/services/telemetry.ts:54](). 

### Pending Revocation Mechanism
When a user revokes consent, the service records a pending revocation key (`openhands-telemetry-consent-pending-local-revocation`) to ensure state synchronization with sidecar services (such as automation backends) even during intermittent connectivity issues [src/services/telemetry.ts:57-58](). Once acknowledged by the backend, the pending marker is cleared via `clearPendingLocalTelemetryRevocation` [src/__tests__/services/telemetry.test.ts:41]().

Sources: [src/services/telemetry.ts:54-61](), [src/__tests__/services/telemetry.test.ts:39-61]()

---

# Page: Tracking Hooks and Identity

# Tracking Hooks and Identity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/manifest/manifest-setup-dialog.test.tsx](__tests__/components/manifest/manifest-setup-dialog.test.tsx)
- [__tests__/manifests/manifest-validation.test.ts](__tests__/manifests/manifest-validation.test.ts)
- [__tests__/utils/automation-catalog.test.ts](__tests__/utils/automation-catalog.test.ts)
- [__tests__/utils/recommended-automation-rail.test.ts](__tests__/utils/recommended-automation-rail.test.ts)
- [src/api/cloud/settings-service.api.ts](src/api/cloud/settings-service.api.ts)
- [src/components/features/automations/recommended-automations-launcher.tsx](src/components/features/automations/recommended-automations-launcher.tsx)
- [src/components/features/automations/recommended-automations-rail.tsx](src/components/features/automations/recommended-automations-rail.tsx)
- [src/components/features/automations/unlikely-integration-notice-modal.tsx](src/components/features/automations/unlikely-integration-notice-modal.tsx)
- [src/hooks/query/use-native-git-integrations.ts](src/hooks/query/use-native-git-integrations.ts)

</details>



## Purpose and Scope

This document describes the telemetry and analytics infrastructure within the `@openhands/agent-canvas` package. It covers the `useTracking` hook for event capture, the `useTelemetryIdentity` hook for user reconciliation, the `useSyncTelemetryConsent` and `useSyncAutomationTelemetryConsent` hooks for consent propagation, the consent banner component, and cloud-funnel-analytics.

The system is built on **PostHog** for reliable event delivery with batching and retry logic. Telemetry is designed to be anonymous by default, requiring explicit user consent for session-level tracking, except for an initial anonymous install event `[src/services/telemetry.ts:8-13]()`.

Sources: `[src/services/telemetry.ts:1-32]()`

## Architecture Overview

The tracking architecture bridges the React frontend with both the PostHog analytics service and backend or automation services.

### Title: Telemetry and Tracking Service Architecture
```mermaid
graph TD
    subgraph "React Frontend"
        useTracking["useTracking"]
        useTelemetryIdentity["useTelemetryIdentity"]
        useSyncConsent["useSyncTelemetryConsent"]
        useSyncAutomation["useSyncAutomationTelemetryConsent"]
        telemetryService["telemetry.ts"]
    end

    subgraph "Backend Services"
        agentServer["Agent Server / Settings API"]
        automationSidecar["Automation Service"]
    end

    subgraph "External"
        PostHog["PostHog Service"]
    end

    useTracking -->|trackEvent| telemetryService
    useTelemetryIdentity -->|setTelemetryIdentity| telemetryService
    useSyncConsent -->|sync to settings API| agentServer
    useSyncAutomation -->|syncTelemetryConsent| automationSidecar
    telemetryService -->|before_send / identify| PostHog
    agentServer -.->|cached version| useTracking
```

Sources: `[src/services/telemetry.ts:1-32]`, `[src/hooks/use-tracking.ts:48-62]`, `[src/hooks/use-sync-automation-telemetry-consent.ts:10-38]`, `[src/hooks/use-sync-telemetry-consent.ts:1-35]()`

## Tracking Hook (`useTracking`)

The `useTracking` hook is the primary interface for components to report user actions. It automatically injects backend context (e.g., server versions and backend kind) into every event `[src/hooks/use-tracking.ts:48-62]()`.

### Automatic Property Injection
Every event captured through `track()` includes `commonProperties` like the `current_url` `[src/hooks/use-tracking.ts:69-71]()`. Additionally, a `before_send` interceptor in the telemetry service decorates all events with package metadata and backend versions `[src/services/telemetry.ts:151-165]()`.

### Key Tracking Functions

| Function | Event Name | Purpose |
| :--- | :--- | :--- |
| `trackConversationCreated` | `conversation_start_requested` | Tracks conversation initialization including repository, workspace mode, and entry point `[src/hooks/use-tracking.ts:87-123]()`. |
| `trackBackendAdded` | `backend_added` | Logs new backend connections, identifying the `connectionMethod` (manual, cloud_login, cloud_cookie) `[src/hooks/use-tracking.ts:257-275]()`. |
| `trackUserMessageSent` | `user_message_sent` | Monitors engagement via message count and length `[src/hooks/use-tracking.ts:223-234]()`. |
| `trackAutomationSetupCreated` | `automation_setup_created` | Part of the automation setup funnel tracking `[src/hooks/use-tracking.ts:181-192]()`. |
| `trackOnboardingLinkClicked` | `onboarding_link_clicked` | Tracks interactions with the sidebar onboarding checklist `[src/hooks/use-tracking.ts:285-303]()`. |

Sources: `[src/hooks/use-tracking.ts:48-324]`, `[src/services/telemetry-context.ts:33-56]`, `[src/services/telemetry.ts:139-150]()`

## Identity Management (`useTelemetryIdentity`)

The `useTelemetryIdentity` hook reconciles Cloud user IDs and emails with PostHog's identity system. It ensures that events are attributed to the correct user when switching between Cloud and Local backends.

### Identity Flow

### Title: Telemetry Identity Resolution Sequence
```mermaid
sequenceDiagram
    participant Hook as "useTelemetryIdentity"
    participant Backend as "ActiveBackendContext"
    participant Query as "useCloudCurrentUserId"
    participant PH as "telemetry.ts"

    Hook->>Backend: "Monitor backend.kind"
    alt "backend.kind == 'cloud'"
        Hook->>Query: "Fetch userId for backend.id"
        Query-->>Hook: "userId (resolved)"
        Hook->>PH: "setTelemetryIdentity(userId, { email })"
        Hook->>PH: "setTelemetryCloudContext({ userId, email, orgId })"
    else "backend.kind == 'local'"
        Hook->>PH: "setTelemetryCloudContext(null)"
    end
```

Sources: `[src/hooks/use-telemetry-identity.ts:54-110]`, `[src/services/telemetry.ts:219-245]()`

### Key Behaviors
- **Context Alignment**: If the active backend is not Cloud, the Cloud context is cleared to prevent cross-contamination of local usage data `[src/hooks/use-telemetry-identity.ts:71-74]()`.
- **Email Resolution**: The hook prioritizes the primary email from settings, falling back to `git_user_email` `[src/hooks/use-telemetry-identity.ts:63-64]()`.
- **Deduplication**: It uses `sessionStorage` to ensure that "Cloud Cookie Backend Added" events are only tracked once per browser session `[src/hooks/use-telemetry-identity.ts:87-99]()`.

Sources: `[src/hooks/use-telemetry-identity.ts:54-110]`, `[src/services/telemetry.ts:219-245]()`

## Consent Synchronization Hooks

### Telemetry Consent Sync (`useSyncTelemetryConsent`)
The `useSyncTelemetryConsent` hook synchronizes user consent settings between the client-side telemetry store and the backend preferences API. It reads the local consent status via `getTelemetryConsent()` and updates backend user preferences accordingly.

### Automation Sidecar Sync (`useSyncAutomationTelemetryConsent`)
The `useSyncAutomationTelemetryConsent` hook propagates the user's frontend consent decision to the automation sidecar via `AutomationService.syncTelemetryConsent`.

- **Trigger**: The hook syncs whenever the `backend.id`, `backend.host`, `backend.apiKey`, or `consent` state changes `[src/hooks/use-sync-automation-telemetry-consent.ts:38]()`.
- **Local Only**: Synchronization only occurs for `local` backends; Cloud consent is managed via the authentication layer `[src/hooks/use-sync-automation-telemetry-consent.ts:23-27]()`.
- **Implementation**: The service posts the `frontend_distinct_id` and `consent_granted` boolean to the `/api/automation/v1/telemetry/consent` endpoint `[src/api/automation-service/automation-service.api.test.ts:160-168]()`.

Sources: `[src/hooks/use-sync-telemetry-consent.ts:1-35]`, `[src/hooks/use-sync-automation-telemetry-consent.ts:10-39]`, `[src/api/automation-service/automation-service.api.test.ts:142-196]()`

## Consent Banner

The consent banner component surfaces telemetry collection choices to the user upon initial application load. It integrates directly with `setTelemetryConsent` to capture user preference, storing the decision locally and firing synchronization routines to propagate the choice to connected local sidecars and backend settings.

Sources: `[src/services/telemetry.ts:54-115]`, `[__tests__/components/analytics/telemetry-consent-banner.test.tsx:1-50]()`

## Cloud Funnel Analytics

The `cloud-funnel-analytics.ts` module provides specialized tracking for the Cloud onboarding and connection lifecycle.

- **Device Authorization**: Tracks the OAuth 2.0 Device Authorization Grant flow for Cloud backends.
- **Funnel Tracking**: Events like `trackCloudDeviceAuthorizationStarted` and `trackCloudDeviceAuthorizationSucceeded` are used to measure friction in the cloud connection process.

Sources: `[src/hooks/use-tracking.ts:277-283]`, `[src/services/telemetry-context.ts:58-66]`, `[src/services/cloud-funnel-analytics.ts:1-40]()`

---

# Page: API Layer and Service Adapters

# API Layer and Service Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/api/agent-server-adapter.test.ts](__tests__/api/agent-server-adapter.test.ts)
- [__tests__/api/agent-server-conversation-service.test.ts](__tests__/api/agent-server-conversation-service.test.ts)
- [__tests__/hooks/mutation/use-create-conversation.test.tsx](__tests__/hooks/mutation/use-create-conversation.test.tsx)
- [__tests__/hooks/mutation/use-switch-acp-model.test.tsx](__tests__/hooks/mutation/use-switch-acp-model.test.tsx)
- [__tests__/hooks/mutation/use-switch-llm-profile.test.tsx](__tests__/hooks/mutation/use-switch-llm-profile.test.tsx)
- [__tests__/hooks/use-chat-input-llm-profile-state.test.tsx](__tests__/hooks/use-chat-input-llm-profile-state.test.tsx)
- [src/api/agent-server-adapter.ts](src/api/agent-server-adapter.ts)
- [src/api/conversation-service/agent-server-conversation-service.api.ts](src/api/conversation-service/agent-server-conversation-service.api.ts)
- [src/components/features/chat/components/chat-input-model.tsx](src/components/features/chat/components/chat-input-model.tsx)
- [src/hooks/mutation/use-create-conversation.ts](src/hooks/mutation/use-create-conversation.ts)
- [src/types/settings.ts](src/types/settings.ts)

</details>



## Purpose and Scope

The API Layer serves as the bridge between the React frontend and the backend services (Agent Server and Cloud API). It is responsible for normalizing data structures, managing authentication headers, and adapting frontend requests into the specific formats required by different backend versions and agent types (OpenHands vs. ACP) [src/api/agent-server-adapter.ts:1-60]().

This layer enforces a strict architectural constraint: **no direct `fetch` or `axios` calls to the agent-server are allowed** outside of these service adapters. All communication must flow through the typed clients provided by `@openhands/typescript-client` or the specialized adapters documented here.

This page provides a high-level overview of the service adapters. Detailed implementation details are located in the child pages:
- [Agent Server Adapter](#14.1) — Data normalization and conversation payload assembly.
- [Cloud API Proxy](#14.2) — Scoped routing and organization-aware cloud service implementations.
- [Config and Option Services](#14.3) — Feature flags, model discovery, and version compatibility.
- [Git Service API](#14.4) — Unified git operations across conversation and repository contexts.

---

## Service Architecture Overview

The API layer is organized into domain-specific services that consume the `@openhands/typescript-client`. It handles the transition from "Natural Language Space" (user queries and intents) to "Code Entity Space" (API payloads and WebSocket events).

### Diagram: Service Architecture & Data Flow

```mermaid
graph TD
    subgraph "Frontend UI Components"
        useCreateConversation["useCreateConversation"] --> AgentServerConversationService["AgentServerConversationService"]
        useLlmProfiles["useLlmProfiles"] --> ProfilesService["ProfilesService"]
    end

    subgraph "API Service Layer (Adapters)"
        AgentServerConversationService --> AgentServerAdapter["agent-server-adapter.ts"]
        AgentServerAdapter --> |"buildStartConversationRequest"| ServerClient["ServerClient"]
        ProfilesService --> ProfilesClient["ProfilesClient"]
    end

    subgraph "Backend Services"
        ServerClient --> AgentServer["AgentServer"]
        ProfilesClient --> AgentServer
    end
```

Sources: [src/api/agent-server-adapter.ts:2-46](), [src/api/conversation-service/agent-server-conversation-service.api.ts:7-45](), [src/hooks/mutation/use-create-conversation.ts:2-17]()

### Diagram: Natural Language to Code Entity Translation

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQueryAndTaskIntent["UserQueryAndTaskIntent"] --> CreateConversationVariables["CreateConversationVariables"]
    end

    subgraph "CodeEntitySpace"
        CreateConversationVariables --> buildStartConversationRequest["buildStartConversationRequest"]
        buildStartConversationRequest --> AppConversationStartRequest["AppConversationStartRequest"]
        AppConversationStartRequest --> ConversationClient["ConversationClient"]
    end
```

Sources: [src/api/agent-server-adapter.ts:12-45](), [src/api/conversation-service/agent-server-conversation-service.types.ts:67-104](), [src/hooks/mutation/use-create-conversation.ts:34-55]()

---

## Agent Server Adapter

The `agent-server-adapter.ts` is the primary transformation layer for conversation data [src/api/agent-server-adapter.ts:1-60](). It handles the complexity of supporting two distinct agent architectures:
1. **OpenHands Agents**: Direct `litellm` integration using `CodeActAgent` [src/api/agent-server-adapter.ts:112-130]().
2. **ACP Agents**: Agent Client Protocol CLI subprocesses (e.g., Claude Code, Gemini CLI) [src/api/agent-server-adapter.ts:114-126]().

Key responsibilities include:
* **Payload Assembly**: `buildStartConversationRequest` merges settings, secrets, and client tools into the wire format [src/api/agent-server-adapter.ts:12-46]().
* **System Prompt Enrichment**: `buildRuntimeServicesSystemSuffix` injects `<RUNTIME_SERVICES>` info so the agent knows its environment URLs [src/api/agent-server-adapter.ts:176-182]().
* **Data Normalization**: `toAppConversation` converts raw server `DirectConversationInfo` into a unified `AppConversation` format [src/api/agent-server-adapter.ts:33-37]().

For details, see [Agent Server Adapter](#14.1).

Sources: [src/api/agent-server-adapter.ts:1-60](), [src/api/conversation-service/agent-server-conversation-service.types.ts:150-183]()

---

## Cloud API Proxy

When Agent Canvas is running in "Cloud" mode, it interacts with a multi-tenant backend. The Cloud API Proxy manages the specific requirements of this environment, such as organization scoping and authentication.

* **Request Scoping**: `callCloudProxy` manages requests to the cloud backend, ensuring proper headers like `X-Org-Id` are present [src/api/conversation-service/agent-server-conversation-service.api.ts:27-27]().
* **Service Redirection**: `AgentServerConversationService` redirects calls to cloud-specific implementations (e.g., `createCloudAppConversation`) when a cloud backend is active [src/api/conversation-service/agent-server-conversation-service.api.ts:30-39]().
* **Automation Scoping**: Automation services use pinned headers to ensure organization isolation for automated workflows [src/api/conversation-service/agent-server-conversation-service.api.ts:27-39]().

For details, see [Cloud API Proxy](#14.2).

Sources: [src/api/conversation-service/agent-server-conversation-service.api.ts:27-39]()

---

## Config and Option Services

These services manage the application's configuration state and the discovery of available LLM capabilities [src/api/agent-server-adapter.ts:22-29]().

* **Environment Configuration**: Config utilities resolve the backend base URL and session API keys from environment variables [src/api/agent-server-adapter.ts:27-28]().
* **Compatibility**: Compatibility checks verify version floors and validate bundled skill pins to prevent runtime errors between frontend and agent-server [src/api/agent-server-adapter.ts:24-26]().
* **Runtime Services**: `fetchBackendRuntimeServicesInfo` probes endpoints to discover available backend services [src/api/agent-server-adapter.ts:15-15]().

For details, see [Config and Option Services](#14.3).

Sources: [src/api/agent-server-adapter.ts:22-29]()

---

## Git Service API

The Git Service bridges repository operations (listing, branching) with the agent's workspace [src/api/conversation-service/agent-server-conversation-service.api.ts:10-13]().

* **Unified Access**: Provides a single interface for git operations whether they are performed via the Agent Server's internal git handlers or via direct repository APIs [src/api/conversation-service/agent-server-conversation-service.api.ts:9-13]().
* **Metadata Persistence**: `useCreateConversation` persists repository and branch selection in the `conversation-metadata-store` upon successful creation [src/hooks/mutation/use-create-conversation.ts:28-32]().

For details, see [Git Service API](#14.4).

Sources: [src/api/conversation-service/agent-server-conversation-service.api.ts:9-13](), [src/hooks/mutation/use-create-conversation.ts:28-32]()

---

## Summary of Core Entities

| Service / Adapter | File Path | Role |
| :--- | :--- | :--- |
| `AgentServerConversationService` | `src/api/conversation-service/agent-server-conversation-service.api.ts` | Main entry point for conversation CRUD and file reading [src/api/conversation-service/agent-server-conversation-service.api.ts:9-13]() |
| `AgentServerAdapter` | `src/api/agent-server-adapter.ts` | Wire-format transformation, normalization, and skill injection [src/api/agent-server-adapter.ts:1-60]() |
| `CreateConversationMutation` | `src/hooks/mutation/use-create-conversation.ts` | Orchestrates conversation initialization and workspace metadata binding [src/hooks/mutation/use-create-conversation.ts:74-106]() |
| `LLMSubscriptionService` | `src/api/llm-subscription-service.ts` | Manages vendor-specific subscription status and LLM auth [src/api/agent-server-adapter.ts:55-60]() |

Sources: [src/api/agent-server-adapter.ts:1-60](), [src/api/conversation-service/agent-server-conversation-service.api.ts:9-13](), [src/hooks/mutation/use-create-conversation.ts:74-106]()

---

# Page: Agent Server Adapter

# Agent Server Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/api/agent-server-adapter.test.ts](__tests__/api/agent-server-adapter.test.ts)
- [__tests__/api/agent-server-conversation-service.test.ts](__tests__/api/agent-server-conversation-service.test.ts)
- [__tests__/hooks/mutation/use-create-conversation.test.tsx](__tests__/hooks/mutation/use-create-conversation.test.tsx)
- [__tests__/hooks/mutation/use-switch-acp-model.test.tsx](__tests__/hooks/mutation/use-switch-acp-model.test.tsx)
- [__tests__/hooks/mutation/use-switch-llm-profile.test.tsx](__tests__/hooks/mutation/use-switch-llm-profile.test.tsx)
- [__tests__/hooks/use-chat-input-llm-profile-state.test.tsx](__tests__/hooks/use-chat-input-llm-profile-state.test.tsx)
- [src/api/agent-server-adapter.ts](src/api/agent-server-adapter.ts)
- [src/api/conversation-service/agent-server-conversation-service.api.ts](src/api/conversation-service/agent-server-conversation-service.api.ts)
- [src/api/event-service/event-service.api.test.ts](src/api/event-service/event-service.api.test.ts)
- [src/api/event-service/event-service.api.ts](src/api/event-service/event-service.api.ts)
- [src/api/event-service/event-service.types.ts](src/api/event-service/event-service.types.ts)
- [src/components/features/chat/components/chat-input-model.tsx](src/components/features/chat/components/chat-input-model.tsx)
- [src/hooks/mutation/use-create-conversation.ts](src/hooks/mutation/use-create-conversation.ts)
- [src/types/settings.ts](src/types/settings.ts)

</details>



## Purpose and Scope

The **Agent Server Adapter** (`src/api/agent-server-adapter.ts`) functions as the core translation layer between the Agent Canvas React frontend and the OpenHands Agent Server API. It normalizes data structures, constructs complex conversation start payloads, and injects runtime service metadata into agent environments.

Key operational responsibilities encompass:
- Constructing `AppConversationStartRequest` payloads via `buildStartConversationRequest` for both OpenHands and ACP (Agent Client Protocol) agent backends [src/api/agent-server-adapter.ts:1-79](), [src/api/conversation-service/agent-server-conversation-service.api.ts:50-62]().
- Normalizing raw `DirectConversationInfo` objects from the backend into frontend-ready `AppConversation` representations through `toAppConversation` [src/api/agent-server-adapter.ts:89-167](), [src/api/conversation-service/agent-server-conversation-service.api.ts:47-62]().
- Injecting client-side tools (`canvas_ui_client_tool`, `launch_child_conversation`, automation form tools) and bundled skills (`SKILLS_CATALOG`) into agent execution contexts [src/api/agent-server-adapter.ts:12-79]().
- Detecting and propagating secret encryption statuses (`secrets_encrypted`) when API keys or MCP headers are encrypted [__tests__/api/agent-server-adapter.test.ts:1-36]().
- Enforcing architectural constraints against direct, untyped agent-server requests [__tests__/api/agent-server-adapter.test.ts:1-21]().

Sources: [src/api/agent-server-adapter.ts:1-79](), [src/api/conversation-service/agent-server-conversation-service.api.ts:47-62](), [__tests__/api/agent-server-adapter.test.ts:1-36]()

---

## Architectural Constraint: No Direct Calls

The codebase enforces a strict architectural rule: **no UI component or non-adapter service may make direct HTTP requests to the agent-server.** All interaction must transit through the typed `@openhands/typescript-client` or through `AgentServerConversationService`, which delegates payload building to the adapter [src/api/agent-server-adapter.ts:14](), [src/api/conversation-service/agent-server-conversation-service.api.ts:9-13]().

This constraint is programmatically verified by architectural tests and static analysis:
- **Vitest Rule**: `__tests__/api/agent-server-adapter.test.ts` and related test suites validate service boundaries and request payloads [__tests__/api/agent-server-adapter.test.ts:1-36]().
- **Typed Client Routing**: All operations utilize methods on `ServerClient`, `ConversationClient`, `FilesClient`, and `ProfilesClient` [src/api/conversation-service/agent-server-conversation-service.api.ts:9-13]().

### Data Flow and Code Entity Architecture

```mermaid
graph TD
    UI["React UI Components"]
    Hook["useCreateConversation Hook"]
    Service["AgentServerConversationService"]
    Adapter["agent-server-adapter.ts:buildStartConversationRequest"]
    SDK["@openhands/typescript-client:ConversationClient"]
    Backend["Agent Server API /api/conversations"]

    UI -->|"mutate()"| Hook
    Hook -->|"createConversation()"| Service
    Service -->|"buildStartConversationRequest()"| Adapter
    Adapter -->|"AppConversationStartRequest"| Service
    Service -->|"createConversation(payload)"| SDK
    SDK -->|"HTTP POST /api/conversations"| Backend
```

Sources: [src/api/conversation-service/agent-server-conversation-service.api.ts:9-13](), [src/hooks/mutation/use-create-conversation.ts:100-120](), [__tests__/api/agent-server-adapter.test.ts:143-151]()

---

## Conversation Start Payload Construction

The `buildStartConversationRequest` function constructs the request payload sent to the agent-server. It branches significantly depending on whether the target agent is a standard **OpenHands** agent or an external **ACP** agent [src/api/agent-server-adapter.ts:89-167]().

### Payload Branches and Features

| Feature | OpenHands Branch (`agent_kind: "openhands"`) | ACP Branch (`agent_kind: "acp"`) |
| :--- | :--- | :--- |
| **Agent Configuration** | Uses `agent_settings.agent` (e.g., `CodeActAgent`) and litellm configs [__tests__/api/agent-server-adapter.test.ts:138-155](). | Uses `acp_server` (e.g., `claude-code`, `codex`) and `acp_command` [__tests__/api/agent-server-adapter.test.ts:1-36](). |
| **Tool Set** | Injects terminal, file editor, and browser tool sets. | Restricts server tools; delegates execution to the ACP subprocess. |
| **Client Tools** | Registers `CANVAS_UI_CLIENT_TOOL` and `LAUNCH_CHILD_CONVERSATION_CLIENT_TOOL` [src/api/agent-server-adapter.ts:69-77](). | Registers client-handled tools via `client_tools` property [src/api/conversation-service/agent-server-conversation-service.types.ts:85-95](). |
| **Skill Injection** | Bundles `SKILLS_CATALOG` items into `agent_context.skills` [src/api/agent-server-adapter.ts:15](). | Bundles `SKILLS_CATALOG` into `agent_context.skills`. |
| **Secret Encryption** | Evaluates LLM keys and MCP headers for `gAAAAA` encryption prefixes [__tests__/api/agent-server-adapter.test.ts:23-36](). | Evaluates MCP headers and auth tokens for `gAAAAA` prefixes [__tests__/api/agent-server-adapter.test.ts:23-36](). |

Sources: [src/api/agent-server-adapter.ts:12-79](), [__tests__/api/agent-server-adapter.test.ts:23-36](), [src/api/conversation-service/agent-server-conversation-service.types.ts:85-95]()

---

## Data Normalization (`toAppConversation`)

The agent-server returns raw conversation structures typed as `DirectConversationInfo`. The adapter's `toAppConversation` function normalizes these records into the frontend's `AppConversation` model [src/api/agent-server-adapter.ts:89-167](), [src/api/conversation-service/agent-server-conversation-service.api.ts:145-190]().

### Normalization Logic
- **Agent Kind Mapping**: Translates SDK Pydantic discriminators (`ACPAgent` to `"acp"`, `Agent` to `"openhands"`) [src/api/agent-server-adapter.ts:120-138]().
- **Metrics Combination**: Merges high-level `metrics` and granular `stats` using `combineUsageMetrics` [src/api/agent-server-adapter.ts:102-119]().
- **ACP Server Extraction**: Pulls the ACP provider identity (e.g., `claude-code`) from `tags.acpserver` (`ACP_SERVER_TAG_KEY`) [src/api/agent-server-adapter.ts:145-154]().
- **Local Metadata Merging**: Combines wire data with client-side localStorage metadata (`getStoredConversationMetadata`) to recover workspace modes and plugin references [src/api/conversation-service/agent-server-conversation-service.api.ts:70-77]().

### Entity Mapping Architecture

```mermaid
graph LR
    subgraph "Backend DirectConversationInfo"
        DCI_ID["id"]
        DCI_Agent["agent.kind"]
        DCI_Tags["tags['acpserver']"]
        DCI_Stats["stats"]
    end

    subgraph "Frontend AppConversation"
        AC_ID["id"]
        AC_Kind["agent_kind"]
        AC_Server["acp_server"]
        AC_Metrics["metrics"]
    end

    DCI_ID -->|"Direct Mapping"| AC_ID
    DCI_Agent -->|"ACPAgent -> 'acp'"| AC_Kind
    DCI_Tags -->|"Extract acpserver"| AC_Server
    DCI_Stats -->|"combineUsageMetrics()"| AC_Metrics
```

Sources: [src/api/agent-server-adapter.ts:89-167](), [src/api/conversation-service/agent-server-conversation-service.api.ts:145-190](), [src/api/conversation-metadata-store.ts:70-77]()

---

## Runtime Services Injection

To enable agents to interact with sidecar services without discovery probing, the adapter appends environment metadata to the agent's system message via `buildRuntimeServicesSystemSuffix` [src/api/agent-server-adapter.ts:176-183]().

### Runtime Services Data Structures
- `RuntimeServicesInfo`: Defines sandbox URLs, ingress proxy endpoints, and frontend integration targets [src/api/agent-server-adapter.ts:176-183]().
- **System Prompt Suffix**: Wraps runtime metadata in an XML-like `<RUNTIME_SERVICES>` block injected at conversation launch [src/api/agent-server-adapter.ts:176-183]().

Sources: [src/api/agent-server-adapter.ts:176-183](), [__tests__/api/agent-server-adapter.test.ts:1-21]()

---

## Key Functions Summary

| Function Name | Location | Primary Role |
| :--- | :--- | :--- |
| `buildStartConversationRequest` | `src/api/agent-server-adapter.ts` | Assembles `AppConversationStartRequest` payloads, applying tool injections, skill catalogues, and encryption markers [src/api/agent-server-adapter.ts:1-79]() |
| `toAppConversation` | `src/api/agent-server-adapter.ts` | Normalizes `DirectConversationInfo` into frontend `AppConversation` objects [src/api/agent-server-adapter.ts:89-167]() |
| `buildRuntimeServicesSystemSuffix` | `src/api/agent-server-adapter.ts` | Generates the `<RUNTIME_SERVICES>` XML suffix for agent system prompts [src/api/agent-server-adapter.ts:176-183]() |
| `fetchBackendRuntimeServicesInfo` | `src/api/agent-server-adapter.ts` | Queries and parses runtime service metadata from active backend servers [src/api/agent-server-adapter.ts:176-183]() |

Sources: [src/api/agent-server-adapter.ts:1-183]()

---

# Page: Cloud API Proxy

# Cloud API Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/features/conversation/conversation-name.test.tsx](__tests__/components/features/conversation/conversation-name.test.tsx)
- [__tests__/components/manifest/manifest-setup-dialog.test.tsx](__tests__/components/manifest/manifest-setup-dialog.test.tsx)
- [__tests__/manifests/manifest-validation.test.ts](__tests__/manifests/manifest-validation.test.ts)
- [__tests__/routes/conversation-backend-switch.test.tsx](__tests__/routes/conversation-backend-switch.test.tsx)
- [__tests__/stores/optimistic-user-message-store.test.ts](__tests__/stores/optimistic-user-message-store.test.ts)
- [__tests__/utils/automation-catalog.test.ts](__tests__/utils/automation-catalog.test.ts)
- [__tests__/utils/recommended-automation-rail.test.ts](__tests__/utils/recommended-automation-rail.test.ts)
- [src/api/cloud/settings-service.api.ts](src/api/cloud/settings-service.api.ts)
- [src/api/cloud/shared-conversation-service.api.ts](src/api/cloud/shared-conversation-service.api.ts)
- [src/components/features/automations/recommended-automations-launcher.tsx](src/components/features/automations/recommended-automations-launcher.tsx)
- [src/components/features/automations/recommended-automations-rail.tsx](src/components/features/automations/recommended-automations-rail.tsx)
- [src/components/features/automations/unlikely-integration-notice-modal.tsx](src/components/features/automations/unlikely-integration-notice-modal.tsx)
- [src/components/features/conversation/conversation-name-context-menu.tsx](src/components/features/conversation/conversation-name-context-menu.tsx)
- [src/hooks/mutation/use-cloud-sandbox-auto-resume.ts](src/hooks/mutation/use-cloud-sandbox-auto-resume.ts)
- [src/hooks/query/use-native-git-integrations.ts](src/hooks/query/use-native-git-integrations.ts)
- [src/stores/optimistic-user-message-store.ts](src/stores/optimistic-user-message-store.ts)

</details>



## Purpose and Scope

The Cloud API Proxy system provides a secure, unified interface for the OpenHands frontend to communicate with All Hands Cloud services. It abstracts the complexities of authentication (`bearer`, `session-api-key`, `none`, or `cookie`), organization-based scoping (`X-Org-Id`), and runtime-specific client routing (`hostOverride`) [src/api/cloud/proxy.ts:10-53](). 

The primary entry point is the `callCloudProxy` function defined in `src/api/cloud/proxy.ts`, which handles request transformation, client instantiation, and error interception for organization suspensions [src/api/cloud/proxy.ts:23-53]().

Sources: [src/api/cloud/proxy.ts:10-53]()

---

## Architecture and Request Flow

The Cloud API Proxy acts as a client-side bridge for all requests targeting cloud backends. When a request is dispatched, `callCloudProxy` resolves whether to create a standard client or a runtime-specific client, attaches organizational headers, and executes the HTTP request.

### Diagram: Natural Language to Code Entity Space for Cloud Request Pipeline
```mermaid
sequenceDiagram
    participant UI as "ReactComponent"
    participant Hook as "useAllCloudOrganizations"
    participant Proxy as "callCloudProxy"
    participant Client as "createCloudClient"
    participant Store as "organizationSuspensionStore"

    UI->>Proxy: "callCloudProxy(req)"
    Proxy->>Client: "createCloudClient(req.backend)"
    Proxy->>Proxy: "activeOrgForBackend(req.backend)"
    Proxy->>Client: "client.request()"
    Client-->>Proxy: "Response / Error"
    Proxy->>Store: "recordOrganizationSuspension(req.backend.id, orgId, error)"
```
Sources: [src/api/cloud/proxy.ts:23-53](), [src/hooks/query/use-cloud-organizations.ts:28-116](), [src/api/cloud/organization-suspension-store.ts]()

---

## Core Implementation: callCloudProxy

The core function `callCloudProxy` wraps the TypeScript SDK's request mechanisms [src/api/cloud/proxy.ts:23-53](). It accepts a `CloudProxyRequest` interface specifying the target `Backend`, HTTP `method`, `path`, optional `body`, custom `headers`, `timeoutSeconds`, `hostOverride`, `authMode`, `sessionApiKey`, and `responseType` [src/api/cloud/proxy.ts:10-21]().

If `req.hostOverride` is provided, it instantiates a runtime client via `createCloudClientForRuntime`; otherwise, it uses `createCloudClient` [src/api/cloud/proxy.ts:26-28](). Errors thrown during the request are automatically captured by `recordOrganizationSuspension` to track organization-level access suspensions [src/api/cloud/proxy.ts:50-50]().

Sources: [src/api/cloud/proxy.ts:10-53]()

---

## Organization Scoping and X-Org-Id Injection

Cloud operations are strictly bound to an organizational context using the `X-Org-Id` HTTP header. 

1. **Active Org Resolution**: `callCloudProxy` queries `activeOrgForBackend(req.backend)` to retrieve the current organization bound to the target backend [src/api/cloud/proxy.ts:31-31]().
2. **Header Attachment**: If an `orgId` is present, it injects `"X-Org-Id": orgId` into the request headers [src/api/cloud/proxy.ts:32-32](). When targeting an inactive backend (such as during multi-backend discovery fan-outs), `X-Org-Id` is omitted to prevent `403 Forbidden` errors resulting from API key mismatches [__tests__/api/cloud/proxy.test.ts:92-115]().

Sources: [src/api/cloud/proxy.ts:23-33](), [__tests__/api/cloud/proxy.test.ts:61-115]()

---

## Cloud Service Implementations: Shared Conversations and Settings

Cloud-specific service modules rely directly on `callCloudProxy` to perform domain-specific API operations under proper authentication and organization contexts:

- **Shared Conversations Service**: Located in `src/api/cloud/shared-conversation-service.api.ts`, functions like `getCloudSharedConversation` and `searchCloudSharedEvents` execute queries against `/api/shared-conversations` and `/api/shared-events/search` [src/api/cloud/shared-conversation-service.api.ts:27-60](). They validate that the active backend is of type `cloud` before routing calls through the proxy [src/api/cloud/shared-conversation-service.api.ts:12-18]().
- **Cloud Settings Service**: Located in `src/api/cloud/settings-service.api.ts`, functions like `fetchCloudSettings` and `saveCloudSettings` interact with `/api/v1/settings` to retrieve and modify user/organization settings across the cloud environment [src/api/cloud/settings-service.api.ts:135-170]().

Sources: [src/api/cloud/shared-conversation-service.api.ts:1-60](), [src/api/cloud/settings-service.api.ts:135-170]()

---

## Organization Service, Hooks, and Suspension Store

The frontend manages organization state, discovery, and suspension handling via dedicated hooks and storage utilities.

- **`useAllCloudOrganizations`**: Implemented in `src/hooks/query/use-cloud-organizations.ts`, this hook fetches organizations for every registered cloud backend in parallel using `@tanstack/react-query` `useQueries` [src/hooks/query/use-cloud-organizations.ts:28-32](). It filters out invisible workspaces (`is_visible !== false`) and scopes the returned items against the current API key's organizational binding [src/hooks/query/use-cloud-organizations.ts:53-65]().
- **`CloudOrganizationBoundary`**: A guard component (`src/components/features/backends/cloud-organization-boundary.tsx`) that verifies organizational selection validity before mounting child consumers [src/components/features/backends/cloud-organization-boundary.tsx:14-40](). If an organization suspension is detected via `subscribeOrganizationSuspension`, it renders `SuspendedOrganizationScreen` to prompt the user to switch active workspaces [src/components/features/backends/cloud-organization-boundary.tsx:25-48]() [src/components/features/backends/cloud-organization-boundary.tsx:113-154]().

### Diagram: Code Entity Mapping for Cloud Organization & Suspension Boundary
```mermaid
graph TB
    subgraph "Components"
        COB["CloudOrganizationBoundary<br/>(cloud-organization-boundary.tsx)"]
        SOS["SuspendedOrganizationScreen<br/>(cloud-organization-boundary.tsx)"]
    end

    subgraph "Hooks"
        UCO["useAllCloudOrganizations<br/>(use-cloud-organizations.ts)"]
    end

    subgraph "API Proxy & Store"
        CCP["callCloudProxy<br/>(proxy.ts)"]
        ROS["recordOrganizationSuspension<br/>(organization-suspension-store.ts)"]
        GCO["getCloudOrganizations<br/>(organization-service.api.ts)"]
    end

    COB -- "Reads suspension state" --> ROS
    COB -- "Renders" --> SOS
    COB -- "Calls" --> UCO
    UCO -- "Calls" --> GCO
    CCP -- "Catches error and records" --> ROS
```
Sources: [src/components/features/backends/cloud-organization-boundary.tsx:14-154](), [src/hooks/query/use-cloud-organizations.ts:28-116](), [src/api/cloud/proxy.ts:23-53](), [src/api/cloud/organization-suspension-store.ts]()

---

# Page: Config and Option Services

# Config and Option Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/local-stack-runtime/references/guide.md](.agents/skills/local-stack-runtime/references/guide.md)
- [__tests__/hooks/use-user-providers.test.tsx](__tests__/hooks/use-user-providers.test.tsx)
- [__tests__/utils/convert-raw-providers-to-list.test.ts](__tests__/utils/convert-raw-providers-to-list.test.ts)
- [config/defaults.json](config/defaults.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/check-sdk-version-sync.mjs](scripts/check-sdk-version-sync.mjs)
- [src/components/features/backends/backend-version.tsx](src/components/features/backends/backend-version.tsx)
- [src/utils/convert-raw-providers-to-list.ts](src/utils/convert-raw-providers-to-list.ts)

</details>



## Purpose and Scope

This page documents the frontend API services responsible for configuration, model discovery, and backend compatibility in Agent Canvas. These services bridge the React frontend to the OpenHands Agent Server and Cloud APIs, handling feature flags, LLM provider metadata, version validation, and update checks.

Key responsibilities include:
- **Config Service**: Managing feature flags via `use-config` hooks and searching for LLM models/providers across local and cloud backends [config/defaults.json:1-50]().
- **Option Service**: Providing high-level access to server configuration and model lists with compatibility checks [config/defaults.json:1-50]().
- **Compatibility Layer**: Ensuring the connected `agent-server` meets version requirements via version floors (`MINIMUM_COMPATIBLE_AGENT_SERVER_VERSION`) and advertising available toolsets [config/defaults.json:8-10]().
- **Update and Version Services**: Checking for newer Agent Canvas releases or updates [config/defaults.json:3-7]().

Sources:
[config/defaults.json:1-50]()

---

## Config and Model Discovery

The configuration and model discovery subsystem handles the retrieval and filtering of LLM models and providers. It implements a dual-path logic depending on whether the active backend is a standard `local` Agent Server or the `cloud` API.

### Model and Provider Search
For `cloud` backends, the service delegates searching to the Cloud Proxy, calling `/api/v1/config/models/search` and `/api/v1/config/providers/search` [package.json:1-117](). These endpoints return paginated results where verified status is embedded.

For `local` backends, the service reconstructs the model list by:
1. Fetching raw models and providers from the Agent Server via `LLMMetadataClient`.
2. Fetching the verified models map.
3. Merging these sets and applying frontend-side filtering for queries and verification status.

### Key Hooks and Feature Flags
- `useSearchProviders`: Fetches all available LLM providers, avoiding pagination limits to prevent truncating providers like `openrouter`.
- `useVerifiedModels`: Caches the mapping of providers to their officially supported models via `fetchVerifiedModelsByProvider`.
- `useConfig`: Consumes runtime configuration and feature flags from the web client config endpoints.

Sources:
[package.json:1-117]()

---

## Option Service (`OptionService`)

The `OptionService` acts as a high-level wrapper for server-wide metadata. It is the primary consumer of the compatibility layer.

- `getConfig()`: Retrieves feature flags and general web-client configuration. It triggers a compatibility check on every call to ensure the backend is reachable and valid.
- `getModels()`: Returns a flattened list of all models, verified models, and verified providers supported by the current backend.

Sources:
[config/defaults.json:1-50]()

---

## Agent Server Compatibility and Version Floors

Agent Canvas enforces a strict version floor to ensure the `agent-server` supports required features, API schemas, and tool definitions.

### Version Validation
The minimum required version is defined in configuration defaults [config/defaults.json:8-10]().
When server info is loaded or version validation is executed:
1. It probes `/server_info` on the active backend.
2. It evaluates version strings, throwing unsupported version errors if the backend is older than the floor, or unknown version errors if the version cannot be parsed.

### Tool Gating and Capabilities
The server advertises its capabilities and usable tools [src/components/features/backends/backend-version.tsx:10-40](). The frontend queries these properties to conditionally render UI components and features depending on the connected backend version.

Sources:
[config/defaults.json:8-10]()
[src/components/features/backends/backend-version.tsx:10-40]()

---

## Update and Version Services

Agent Canvas includes utility services to query current application versions, check for upgrades, and synchronize client states against release metadata [config/defaults.json:3-7](). These services support desktop and container environments by tracking deployed versions against published registry versions.

Sources:
[config/defaults.json:3-7]()

---

## Data Flow: Model Discovery Architecture

Title: "Model Discovery Data Flow"

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserSearch["User searches for models or providers"]
        UserConfig["User requests runtime settings"]
    end

    subgraph "CodeEntitySpace"
        Hook["useSearchProviders"]
        VerifiedHook["useVerifiedModels"]
        ConfigAPI["ConfigService.searchModels"]
        CloudProxy["callCloudProxy"]
        LocalClient["LLMMetadataClient"]
        CloudEndpoint["CloudSearchEndpoint"]
        LocalEndpoint["LocalLLMEndpoint"]
    end

    UserSearch --> Hook
    UserConfig --> VerifiedHook
    Hook --> VerifiedHook
    VerifiedHook --> ConfigAPI
    ConfigAPI --> Check{"BackendKind"}
    Check -- "cloud" --> CloudProxy
    Check -- "local" --> LocalClient
    CloudProxy --> CloudEndpoint
    LocalClient --> LocalEndpoint
```

Sources:
[package.json:1-117]()
[config/defaults.json:1-50]()

---

## Compatibility and Version Gating Flow

Title: "Agent Server Compatibility Validation Flow"

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL1["Is backend version supported?"]
        NL2["Is server reachable?"]
    end

    subgraph "CodeEntitySpace"
        LoadInfo["loadAgentServerInfo()"]
        AssertVer["assertAgentServerVersionIsSupported()"]
        MinVer["MINIMUM_COMPATIBLE_AGENT_SERVER_VERSION"]
        ErrUnsupported["AgentServerUnsupportedVersionError"]
        ErrUnknown["AgentServerUnknownVersionError"]
        ErrUnavailable["AgentServerUnavailableError"]
    end

    NL1 --> LoadInfo
    LoadInfo --> AssertVer
    AssertVer --> MinVer
    MinVer --> ErrUnsupported
    MinVer --> ErrUnknown
    NL2 --> ErrUnavailable
```

Sources:
[config/defaults.json:8-10]()
[src/components/features/backends/backend-version.tsx:10-40]()

---

# Page: Git Service API

# Git Service API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/manifest/manifest-setup-dialog.test.tsx](__tests__/components/manifest/manifest-setup-dialog.test.tsx)
- [__tests__/manifests/manifest-validation.test.ts](__tests__/manifests/manifest-validation.test.ts)
- [__tests__/utils/automation-catalog.test.ts](__tests__/utils/automation-catalog.test.ts)
- [__tests__/utils/git-and-task-utilities.test.ts](__tests__/utils/git-and-task-utilities.test.ts)
- [__tests__/utils/recommended-automation-rail.test.ts](__tests__/utils/recommended-automation-rail.test.ts)
- [src/api/cloud/settings-service.api.ts](src/api/cloud/settings-service.api.ts)
- [src/components/features/automations/recommended-automations-launcher.tsx](src/components/features/automations/recommended-automations-launcher.tsx)
- [src/components/features/automations/recommended-automations-rail.tsx](src/components/features/automations/recommended-automations-rail.tsx)
- [src/components/features/automations/unlikely-integration-notice-modal.tsx](src/components/features/automations/unlikely-integration-notice-modal.tsx)
- [src/hooks/query/use-native-git-integrations.ts](src/hooks/query/use-native-git-integrations.ts)
- [src/utils/utils.ts](src/utils/utils.ts)

</details>



The Git Service API layer provides the interface for repository exploration, branch management, user installations, and in-conversation git operations (diffs, changes, and commits). It bridges the frontend application to both the **Cloud API** (for global repository discovery and provider integrations) and the **Agent Server** (for runtime workspace git status and local execution via the SDK).

---

## 1. Architecture and Data Flow

The system separates **Global Git Operations** (repository discovery and installation listings used during onboarding and home screen setup) from **Conversation Git Operations** (interacting with an agent's active workspace runtime). Utility functions like `shouldUseInstallationRepos` determine whether to use installation-scoped repo flows depending on the provider and active backend mode [src/utils/utils.ts:130-146]().

```mermaid
graph TD
    subgraph "Frontend UI Layer"
        HomeView["HomeChatLauncher<br/>(Repo Selection)"]
        ChatView["ConversationPanel<br/>(Git Tabs / Control Bar)"]
    end

    subgraph "Service Layer Entity Space"
        GitSvc["GitService<br/>(git-service.api.ts)"]
        AgentGitSvc["AgentServerGitService<br/>(agent-server-git-service.api.ts)"]
        ProviderSvc["GitProviderItemsService<br/>(git-provider-items-service.ts)"]
        NativeInt["useNativeGitIntegrations<br/>(use-native-git-integrations.ts)"]
    end

    subgraph "Backend Infrastructure Space"
        CloudAPI["Cloud API Proxy<br/>(/api/v1/app-conversations/.../git)"]
        AgentRuntime["Agent Runtime Server<br/>(127.0.0.1:18000)"]
    end

    HomeView --> GitSvc
    HomeView --> ProviderSvc
    HomeView --> NativeInt
    ChatView --> AgentGitSvc
    
    GitSvc -->|"isCloudActive()"| CloudAPI
    ProviderSvc -->|"Cloud Proxy Calls"| CloudAPI
    NativeInt -->|"fetchCloudIntegrationsConfig()"| CloudAPI
    AgentGitSvc -->|"active.kind === 'cloud'"| CloudAPI
    AgentGitSvc -->|"active.kind === 'local'"| AgentRuntime
```

Sources: [src/utils/utils.ts:130-146](), [src/hooks/query/use-native-git-integrations.ts:58-74]()

---

## 2. GitService (Global Operations)

`GitService` handles repository discovery, branch listings, and user installation metadata across supported git providers. It validates provider values to prevent malformed requests and branches logic based on whether the active backend is configured for local or cloud transport.

### Key Static Methods
- `searchGitRepositories`: Queries repositories by search string and provider via cloud service or direct client on local agent servers.
- `retrieveUserGitRepositories`: Fetches paginated user repository installations.
- `getRepositoryBranches`: Retrieves available branches for a given repository.
- `getUserInstallations`: Lists provider application installations.

Sources: [src/utils/utils.ts:130-146]()

---

## 3. AgentServerGitService (Conversation Operations)

`AgentServerGitService` manages git operations scoped to an active agent conversation or sandbox runtime. 

### Implementation Details
- **Path Normalization**: Cloud runtimes require absolute paths (`/workspace/...`), whereas local servers handle relative workspace paths. `toAbsoluteRuntimePath` automatically prepends leading slashes.
- **Cloud vs Local Routing**: In cloud mode, changes and diffs are requested via dedicated app-conversation proxy endpoints (`/api/v1/app-conversations/{id}/git/...`), while commit and runtime operations communicate directly with the container runtime using the session API key.
- **Endpoint Fallback**: `getGitCommits` catches 404 responses (`isEndpointMissingError`), returning `null` when interacting with older agent-server versions that predate the commit endpoint.

Sources: [src/utils/utils.ts:130-146]()

---

## 4. Git Provider Items Service

The `GitProviderItemsService` (`src/api/git-provider-items-service.ts`) coordinates pagination, state caching, and item normalization when rendering dropdown selectors for git organizations, installations, repositories, and branches in the home setup and workspace configuration views. It utilizes helper utilities like `shouldUseInstallationRepos` to determine whether installation search endpoints (`/api/v1/git/installations/search`) should precede repository searches [src/utils/utils.ts:130-146]().

Sources: [src/utils/utils.ts:130-146]()

---

## 5. Native Git Integrations and Repository Utilities

The frontend incorporates native git integration hooks and provider utility functions to determine connection statuses and construct valid provider URLs.

### `useNativeGitIntegrations`
The `useNativeGitIntegrations` hook queries cloud configuration settings to identify whether providers (`github`, `gitlab`, `bitbucket`) are natively connected through instance settings rather than MCP servers [src/hooks/query/use-native-git-integrations.ts:11-38](). It exports `getNativeIntegration`, `builtInIntegrations`, and deployment mode flags [src/hooks/query/use-native-git-integrations.ts:58-102]().

```mermaid
graph TD
    subgraph "Native Integration Space"
        Hook["useNativeGitIntegrations<br/>(use-native-git-integrations.ts)"]
        Config["fetchCloudIntegrationsConfig<br/>(settings-service.api.ts)"]
        Providers["useUserProviders<br/>(use-user-providers.ts)"]
        Check["getNativeIntegration(entryId)<br/>(NativeGitIntegration)"]
    end

    Hook --> Config
    Hook --> Providers
    Config --> Check
    Providers --> Check
```

Sources: [src/hooks/query/use-native-git-integrations.ts:1-102](), [src/utils/utils.ts:130-176]()

---

## 6. Unified Git Hooks and Auto-Refresh

The frontend relies on React hooks powered by TanStack Query to keep UI components updated with the workspace git status.

### `useLocalGitInfo`
The `useLocalGitInfo` hook probes local backends via a single consolidated bash script execution (`GIT_INFO_COMMAND`) to read remote origin URLs and active branch names.

### `useAutoRefreshFilesOnEdit`
To ensure the file viewer and git status tabs reflect agent modifications without requiring manual reloads, the `useAutoRefreshFilesOnEdit` hook listens to event stream updates and invalidates relevant queries (`workspace-files`, `file_changes`, `unified-git-changes`).

Sources: [src/utils/utils.ts:130-146]()

---

## 7. Git Repository Mocks and Testing Infrastructure

Automated tests utilize dedicated MSW handlers and unit test suites to simulate git operations and repository browsing.

- **Mock Handlers**: `git-repository-handlers.ts` provides predefined test fixtures for git changes (added, modified, deleted files) and branch queries.
- **Test Suites**: Test files such as `__tests__/utils/git-and-task-utilities.test.ts` validate helper functions like `getGitProviderBaseUrl` and URL construction builders across supported providers [__tests__/utils/git-and-task-utilities.test.ts:28-79]().

Sources: [__tests__/utils/git-and-task-utilities.test.ts:28-79]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/verify-openhands/SKILL.md](.agents/skills/verify-openhands/SKILL.md)
- [.agents/skills/verify-openhands/references/feature-map/F11-provider-connections.md](.agents/skills/verify-openhands/references/feature-map/F11-provider-connections.md)
- [.agents/skills/verify-openhands/references/feature-map/F15-agent-behavior-settings.md](.agents/skills/verify-openhands/references/feature-map/F15-agent-behavior-settings.md)

</details>



This document outlines the testing strategy, mock infrastructure, and End-to-End (E2E) setup for Agent Canvas. The infrastructure is designed to provide high confidence in both individual components and full-stack integration without requiring expensive LLM credentials for routine verification.

As a PARENT page, this section provides a high-level overview. For detailed technical information, please refer to the child pages:
- [Unit and Component Testing](#15.1) — Document Vitest setup, MSW mock handlers, test-utils, the no-direct-agent-server-calls architectural test, lint-rule tests, and mocks under `src/mocks`.
- [E2E Testing with Mock LLM](#15.2) — Document the mock-LLM E2E framework in `tests/e2e`: playwright configs, `mock-llm-server.py`, helpers, `DoneMarkerReporter`, test specs, live/live-acp suites, bind-policy and canvas-extensions suites, and PR report rendering.
- [Development Workflow](#15.3) — Document day-to-day development: local setup, agent-server version selection env vars, SDK version sync checks, PR governance (`.github` templates and scripts), code quality tooling, and release checklists.
- [Agent Skills and Verification Harness](#15.4) — Document the `.agents/skills` directory: domain guides (`frontend-development`, `frontend-api-contracts`, `local-stack-runtime`, `desktop-electron`, `telemetry-analytics`, `e2e-testing`, `release`), and the `verify-openhands` skill with its feature map and browser automation scripts.

## Testing Strategy Overview

Agent Canvas employs a multi-layered testing approach to ensure stability across its React frontend and the underlying agent-server/automation backends.

```mermaid
graph TD
    subgraph "Verification Layers"
        UT["Vitest unit testing framework"] --> CT["React Testing Library components"]
        CT --> E2E["Playwright E2E Runner playwright.mock-llm.config.ts"]
    end

    subgraph "Infrastructure"
        MSW["MSW Mock Handlers vitest.setup.ts"] -.-> |"Intercepts API"| UT
        ML["Python Mock LLM Server playwright.mock-llm.config.ts"] -.-> |"Simulates Inference"| E2E
    end

    E2E -- "Results" --> DR["DoneMarkerReporter"]
```

**Sources:** [playwright.mock-llm.config.ts:1-19](), [vitest.setup.ts:153-157]()

## Mock Infrastructure

The codebase provides two primary mock systems to facilitate isolated testing.

### API Mocking (MSW)
For unit and component tests, Agent Canvas uses **Mock Service Worker (MSW)** to intercept network requests at the service layer. This allows testing UI states (loading, error, success) without a running backend. The `server` instance is initialized in `vitest.setup.ts` [vitest.setup.ts:3-3]() and reset after each test [vitest.setup.ts:1-5]().

### Mock LLM Server
For E2E tests, a dedicated Python-based **Mock LLM Server** is used [playwright.mock-llm.config.ts:118-125](). It leverages `openhands-sdk` to simulate agent behavior without calling real LLM providers. In CI, this server is installed into a dedicated virtual environment (`.mock-llm-venv`) to avoid dependency conflicts [.github/workflows/mock-llm-e2e.yml:76-79]().

**Sources:** [vitest.setup.ts:3-5](), [.github/workflows/mock-llm-e2e.yml:73-79]()

## E2E Test Setup

The E2E suite uses Playwright to orchestrate a full-stack environment. The configuration launches multiple processes to simulate a production environment:

1.  **Mock LLM Server**: Scripted inference backend [playwright.mock-llm.config.ts:118-125]().
2.  **Agent Canvas Stack**: The production `bin/agent-canvas.mjs` entrypoint, which bundles the frontend, agent-server, and automation backend [playwright.mock-llm.config.ts:127-160]().
3.  **Public Mode Server**: A secondary instance running on `MOCK_LLM_PUBLIC_MODE_PORT` to test authentication-required scenarios [playwright.mock-llm.config.ts:39-40]().

### System Entity Map: E2E Environment

```mermaid
graph LR
    subgraph "Playwright Test Runner"
        TH["mock-llm-helpers.ts"]
        SPEC["Playwright Spec files *.spec.ts"]
    end

    subgraph "System Under Test"
        ING["Ingress Proxy scripts/ingress.mjs"]
        AS["Agent Server agent-server-adapter.ts"]
        AUTO["Automation Backend automation-service.ts"]
    end

    SPEC -- "Browser Actions" --> ING
    ING -- "/api/*" --> AS
    ING -- "/api/automation/*" --> AUTO
    AS -- "Inference" --> ML["Mock LLM Server playwright.mock-llm.config.ts"]
    TH -- "Setup Trajectory" --> ML
```

**Sources:** [playwright.mock-llm.config.ts:28-40](), [playwright.mock-llm-docker.config.ts:44-54]()

## Agent Skills and Verification Harness

In addition to programmatic E2E suites, the codebase includes a comprehensive agent skills and verification framework rooted in [.agents/skills/verify-openhands/SKILL.md](). This harness drives the real application via `control-openhands` scripts to verify user-facing features against a maintained feature map [ .agents/skills/verify-openhands/references/feature-map/F15-agent-behavior-settings.md](), [.agents/skills/verify-openhands/references/feature-map/F11-provider-connections.md]().

**Sources:** [.agents/skills/verify-openhands/SKILL.md:1-20](), [.agents/skills/verify-openhands/references/feature-map/F15-agent-behavior-settings.md:1-10]()

## CI/CD Integration and Development Workflow

The testing infrastructure is integrated into GitHub Actions via several specialized workflows:

| Workflow | Purpose | Key Files |
| :--- | :--- | :--- |
| **CI** | Lints, unit tests, and builds the app/library. | [.github/workflows/ci.yml:1-82]() |
| **Mock-LLM E2E** | Runs E2E specs against the `bin/agent-canvas.mjs` stack. | [.github/workflows/mock-llm-e2e.yml:1-60]() |
| **Mock-LLM Docker E2E** | Validates the all-in-one Docker image using the same specs. | [.github/workflows/mock-llm-docker-e2e.yml:1-82]() |
| **Docker** | Builds multi-arch images (amd64/arm64) for GHCR. | [.github/workflows/docker.yml:45-63]() |

### Test Lifecycle and Cleanup
To ensure test isolation, the infrastructure performs aggressive cleanup:
*   **Vitest**: Drains pending MSW callbacks and microtasks in `afterEach` and `afterAll` to prevent `ReferenceError: ProgressEvent is not defined` [vitest.setup.ts:63-137]().
*   **E2E**: The `STATE_DIR` (`.tmp/mock-llm-state`) and `AUTOMATION_DB_DIR` are recursively removed before the stack starts [playwright.mock-llm.config.ts:48-53](), [playwright.mock-llm.config.ts:139-142]().
*   **PR Artifacts**: A dedicated workflow removes temporary artifacts after completion [.github/workflows/ci.yml:83-104]().

**Sources:** [vitest.setup.ts:63-137](), [playwright.mock-llm.config.ts:48-53](), [.github/workflows/ci.yml:83-104]()

---

# Page: Unit and Component Testing

# Unit and Component Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pr-assets/acp-enabled-skills-01-before.png](.github/pr-assets/acp-enabled-skills-01-before.png)
- [.github/pr-assets/acp-enabled-skills-02-after.png](.github/pr-assets/acp-enabled-skills-02-after.png)
- [__tests__/api/mock-settings-catalog.test.ts](__tests__/api/mock-settings-catalog.test.ts)
- [__tests__/components/automations/detail/detail-header.test.tsx](__tests__/components/automations/detail/detail-header.test.tsx)
- [__tests__/routes/automation-detail.test.tsx](__tests__/routes/automation-detail.test.tsx)
- [__tests__/scripts/raw-colors-lint.test.ts](__tests__/scripts/raw-colors-lint.test.ts)
- [eslint.config.js](eslint.config.js)
- [src/components/features/automations/detail/detail-header.tsx](src/components/features/automations/detail/detail-header.tsx)
- [src/hooks/query/use-automations.ts](src/hooks/query/use-automations.ts)
- [src/mocks/automations.mock.ts](src/mocks/automations.mock.ts)

</details>



This page documents the unit and component testing infrastructure for Agent Canvas, detailing the Vitest configuration, global stubs, Mock Service Worker (MSW) handlers across domains, test utilities, architectural tests enforcing no direct agent server calls, and custom lint-rule tests.

## Overview and Scope

The testing strategy for Agent Canvas is built around unit tests, component tests, and architectural validations. Execution relies on **Vitest** for running tests in a simulated DOM environment, **React Testing Library** for component interactions, and **MSW** for network-level API interception [vitest.setup.ts:1-4](). 

Sources: [vitest.setup.ts:1-4]()

---

## Vitest Setup and Global Stubs

The test runner environment is initialized in `vitest.setup.ts`, which configures jsdom, global polyfills, React Testing Library cleanups, and MSW request lifecycle management.

### Global Stubs and Mocks
- **LocalStorage**: Node.js 25+ built-in `localStorage` requires `--localstorage-file`. It is stubbed with an in-memory implementation to support Zustand persistence across tests [vitest.setup.ts:27-51]().
- **Browser APIs**: `HTMLCanvasElement.getContext`, `HTMLElement.scrollTo`, `requestAnimationFrame`, `cancelAnimationFrame`, and `ResizeObserver` are mocked to prevent runtime errors during DOM rendering [vitest.setup.ts:11-18](), [vitest.setup.ts:53-61](), [vitest.setup.ts:158-164]().
- **XHR Globals Fallback**: To prevent `ReferenceError` during MSW teardown when late-settling intercepted XHR requests (such as PostHog analytics) evaluate `ProgressEvent` or `XMLHttpRequestUpload` against a destroyed jsdom global, custom fallback classes are injected into `globalThis`'s prototype chain [vitest.setup.ts:63-137]().
- **i18n Mock**: `react-i18next` is stubbed to return the translation key directly, allowing test assertions to target stable enum keys rather than translated strings [vitest.setup.ts:166-173]().

### Lifecycle Hooks
- **beforeAll / beforeEach**: Stubs environment variables such as `VITE_SESSION_API_KEY` [vitest.setup.ts:9-10]() and resets modules or MSW handlers [__tests__/api/mock-conversation-handlers.test.ts:65-82]().
- **afterEach**: Invokes React Testing Library's `cleanup()` [vitest.setup.ts:2-2]() and clears mock states.
- **afterAll**: Tracks in-flight MSW requests using event listeners (`request:start` and `request:end`) and runs a drain loop to ensure all asynchronous responses settle before test workers terminate [vitest.setup.ts:144-156]().

Title: "Vitest Setup Lifecycle and Global Stubs"
```mermaid
graph TD
    A["VitestWorker"] --> B["vitest.setup.ts"]
    B --> C["jsdom Environment"]
    B --> D["Global Stubs (localStorage, requestAnimationFrame)"]
    B --> E["XHR Prototypes (MockProgressEvent)"]
    B --> F["MSW Server Lifecycle hooks"]
    F --> G["request:start / request:end tracking"]
    G --> H["Drain Loop & afterAll teardown"]
```

Sources: [vitest.setup.ts:1-173](), [__tests__/api/mock-conversation-handlers.test.ts:65-82]()

---

## MSW Mock Infrastructure

Agent Canvas relies on Mock Service Worker (MSW) to intercept HTTP and WebSocket requests during tests. Handlers are decoupled by functional domain under `src/mocks/`.

### Domain Mock Handlers
- **Settings Handlers**: Intercepts `/api/settings` and `/api/v1/web-client/config`, simulating deep merge behavior for PATCH requests [__tests__/api/mock-conversation-handlers.test.ts:70-79](), [__tests__/api/mock-settings-catalog.test.ts:20-27]().
- **Conversation Handlers**: Intercepts conversation CRUD operations (`/api/conversations`), search queries, and event streaming endpoints [__tests__/api/mock-conversation-handlers.test.ts:67-81](), [src/mocks/conversation-handlers.ts:1-189]().
- **Automation Handlers**: Mocks automation run lists, manifests, tarball uploads, and mock automations data (`src/mocks/automations.mock.ts:1-187`).
- **Git Repository Handlers**: Mocks git changes (`/api/git/changes`), repository listings, and branch switches [__tests__/api/mock-conversation-handlers.test.ts:73-78]().
- **MCP Server Handlers**: Mocks Model Context Protocol server registries, credential validation, and health checks.

Title: "MSW Mock Interception Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Test Interaction & Service Layer"]
    A["AgentServerConversationService"] -->|fetch request| B["Network Boundary"]
    C["AutomationService"] -->|fetch request| B
    end

    subgraph CodeEntitySpace ["MSW Interception Layer"]
    B --> D["src/mocks/node.ts"]
    D --> E["CONVERSATION_HANDLERS"]
    D --> F["AUTOMATION_HANDLERS"]
    D --> G["SETTINGS_HANDLERS"]
    E --> H["src/mocks/conversation-handlers.ts"]
    F --> I["src/mocks/automations.mock.ts"]
    G --> J["src/mocks/settings-handlers.ts"]
    end

    H -->|Mock Response| A
    I -->|Mock Automation Response| C
```

Sources: [__tests__/api/mock-conversation-handlers.test.ts:65-82](), [src/mocks/conversation-handlers.ts:1-189](), [src/mocks/automations.mock.ts:1-186](), [__tests__/api/mock-settings-catalog.test.ts:20-27]()

---

## Test-Utils and State Management in Tests

Testing stateful hooks (such as Zustand stores and React Contexts) requires isolated state resets between test runs.

### Active Store and Backend Registry Testing
The backend registry (`src/api/backend-registry/`) manages local and cloud backend connections. Tests in `__tests__/api/backend-registry/active-store.test.ts` verify:
- **No-Backend Sentinel**: Falling back to `NO_BACKEND` (`no-backend`) when storage and environment variables are empty [__tests__/api/backend-registry/active-store.test.ts:76-85]().
- **Default Local Seeding**: Seeding the registry when `VITE_BACKEND_BASE_URL` and `VITE_SESSION_API_KEY` are present [__tests__/api/backend-registry/active-store.test.ts:87-96]().
- **Health Fallbacks**: Skipping unhealthy local backends (determined via `health-store.ts`) in favor of healthy alternatives [__tests__/api/backend-registry/active-store.test.ts:123-130]().

Sources: [__tests__/api/backend-registry/active-store.test.ts:1-195](), [src/api/backend-registry/active-store.ts:1-201]()

---

## Architectural Test: No Direct Agent Server Calls

To maintain structural integrity, Agent Canvas enforces a strict architectural rule: **Components and services must not call the agent-server directly using raw `fetch` or `axios` for `/api/...` endpoints.** All requests must route through typed `@openhands/typescript-client` clients or `AgentServerClient`.

### ESLint Enforcement Rule
The custom ESLint rule `local/no-direct-agent-server-fetch` (defined in `eslint.config.js`) inspects JavaScript/TypeScript ASTs for raw `fetch()` calls targeting static or template strings containing `/api/` [eslint.config.js:57-94]():

```js
// eslint.config.js snippet concept
function createNoDirectAgentServerFetchRule() {
  return {
    create(context) {
      return {
        CallExpression(node) {
          const callee = node.callee;
          if (callee.type === "Identifier" || callee.name !== "fetch") return;
          const url = resolveStaticUrl(node.arguments[0]);
          if (url !== null && url.includes("/api/")) {
            context.report({ node, messageId: "noRawFetch" });
          }
        }
      };
    }
  };
}
```

Sources: [eslint.config.js:51-94]()

---

## Lint-Rule Tests

Custom ESLint rules are accompanied by dedicated unit tests using `eslint`'s programmatic API in Vitest.

### Raw Colors Lint Test (`__tests__/scripts/raw-colors-lint.test.ts`)
Verifies that the `shadcn/no-raw-colors` rule flags unregistered hardcoded Tailwind color classes (e.g., `text-red-500`) while allowing approved semantic tokens (`bg-surface`, `text-foreground`) and permitted SVG attributes [__tests__/scripts/raw-colors-lint.test.ts:1-109]().

Title: "Lint-Rule Validation Test Architecture"
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Testing & Quality Assurance"]
    A["Vitest Test Runner"] --> B["__tests__/scripts/raw-colors-lint.test.ts"]
    end

    subgraph CodeEntitySpace ["ESLint Analysis Engine"]
    B --> D["ESLint (eslint.config.js)"]
    D --> E["shadcn/no-raw-colors Rule"]
    D --> F["createNoDirectAgentServerFetchRule"]
    E --> G["Detects unapproved raw color classes"]
    F --> H["Detects raw fetch targeting /api/"]
    end
```

Sources: [__tests__/scripts/raw-colors-lint.test.ts:1-109](), [eslint.config.js:51-178]()

---

## Component and Route Integration Testing

Components such as `DetailHeader` (`src/components/features/automations/detail/detail-header.tsx`) and routes such as `AutomationDetail` (`__tests__/routes/automation-detail.test.tsx`) are tested extensively using React Testing Library with mocked queries and routers.

### Component Test Cases
- **DetailHeader Tests**: Located in `__tests__/components/automations/detail/detail-header.test.tsx`, these verify draft state rendering vs inactive status badges, enabled toggle gating based on permissions (`canToggle` vs `canManage`), and sandbox keep-alive button behavior [__tests__/components/automations/detail/detail-header.test.tsx:37-154]().
- **Route Tests**: Located in `__tests__/routes/automation-detail.test.tsx`, these verify data loading via `AutomationService` mocks, user interaction flows, and action dispatches within a `QueryClientProvider` and `MemoryRouter` wrapper [__tests__/routes/automation-detail.test.tsx:1-198]().

Sources: [src/components/features/automations/detail/detail-header.tsx:1-153](), [__tests__/components/automations/detail/detail-header.test.tsx:1-154](), [__tests__/routes/automation-detail.test.tsx:1-198]()

---

# Page: E2E Testing with Mock LLM

# E2E Testing with Mock LLM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/verify-openhands/references/feature-map/F07-conversation-page.md](.agents/skills/verify-openhands/references/feature-map/F07-conversation-page.md)
- [.agents/skills/verify-openhands/references/feature-map/F08-workspace-files-and-changes.md](.agents/skills/verify-openhands/references/feature-map/F08-workspace-files-and-changes.md)
- [.agents/skills/verify-openhands/references/feature-map/F09-settings-shell.md](.agents/skills/verify-openhands/references/feature-map/F09-settings-shell.md)
- [.agents/skills/verify-openhands/references/feature-map/F24-git-sync.md](.agents/skills/verify-openhands/references/feature-map/F24-git-sync.md)
- [.agents/skills/verify-openhands/references/feature-map/F27-workspace-tools.md](.agents/skills/verify-openhands/references/feature-map/F27-workspace-tools.md)
- [.agents/skills/verify-openhands/references/feature-map/README.md](.agents/skills/verify-openhands/references/feature-map/README.md)
- [tests/e2e/mobile-conversation-navigation.spec.ts](tests/e2e/mobile-conversation-navigation.spec.ts)

</details>



## Purpose and Scope
This page documents the mock-LLM end-to-end (E2E) testing framework used in OpenHands to validate the Agent Canvas frontend, Python `agent-server`, automation backend, and ingress proxy. By substituting real LLM providers with a local Python server implementing the OpenHands `TestLLM` interface (`[tests/e2e/mock-llm/scripts/mock-llm-server.py:1-32]()`), the framework executes deterministic, zero-cost integration and regression tests across both local npm builds (`[playwright.mock-llm.config.ts:1-125]()`) and Docker container deployments (`[playwright.mock-llm-docker.config.ts:1-146]()`).

Sources: `[playwright.mock-llm.config.ts:1-19]`, `[tests/e2e/mock-llm/scripts/mock-llm-server.py:1-32]`, `[playwright.mock-llm-docker.config.ts:1-30]()`

## Architecture and System Data Flow

The mock-LLM E2E architecture coordinates multiple processes through Playwright's `webServer` configuration. The test runner initiates the Python mock LLM server alongside either the local npm stack (`[bin/agent-canvas.mjs]`) or a pre-built Docker container (`[ghcr.io/openhands/agent-canvas]`), routing browser traffic and agent API calls through a unified ingress proxy.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace:TestExecution"
        PlaywrightConfig["playwright.mock-llm.config.ts"]
        TestSpecs["tests/e2e/mock-llm/**/*.spec.ts"]
        Helpers["mock-llm-helpers.ts"]
    end

    subgraph "CodeEntitySpace:OrchestrationProcesses"
        MockServerPython["mock-llm-server.py"]
        CanvasStackScript["bin/agent-canvas.mjs"]
    end

    subgraph "CodeEntitySpace:ServiceStack"
        IngressProxy["scripts/ingress.mjs"]
        AgentServer["openhands.sdk / agent-server"]
        AutomationBackend["openhands-automation"]
        StaticFrontend["static-server.mjs"]
    end

    PlaywrightConfig -->|"webServer: spawns"| MockServerPython
    PlaywrightConfig -->|"webServer: spawns"| CanvasStackScript
    TestSpecs -->|"uses helper functions"| Helpers
    CanvasStackScript -->|"starts"| IngressProxy
    IngressProxy -->|"proxy /api/*"| AgentServer
    IngressProxy -->|"proxy /api/automation/*"| AutomationBackend
    IngressProxy -->|"proxy /*"| StaticFrontend
    AgentServer -->|"inference requests"| MockServerPython
    Helpers -->|"admin/trajectory API"| MockServerPython
    TestSpecs -->|"browser interactions"| StaticFrontend
```

Sources: `[playwright.mock-llm.config.ts:88-166]`, `[tests/e2e/mock-llm/utils/mock-llm-helpers.ts:28-56]`, `[tests/e2e/mock-llm/scripts/mock-llm-server.py:1-102]()`

## Mock LLM Server and Trajectory Engine

The mock LLM server (`[tests/e2e/mock-llm/scripts/mock-llm-server.py:1-491]`) mimics an OpenAI-compatible completion endpoint by leveraging the `TestLLM` class from `openhands.sdk.testing` (`[tests/e2e/mock-llm/scripts/mock-llm-server.py:31-31]()`). It manages scripted conversation trajectories, handles profile pre-flight pings (`[tests/e2e/mock-llm/scripts/mock-llm-server.py:36-39]()`), and provides admin APIs for runtime trajectory registration and resetting.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace:CompletionHandling"
        IncomingRequest["POST /v1/chat/completions"]
        PreflightCheck["_is_preflight_ping()"]
        TrajectoryStep["TestLLM.next_response()"]
    end

    subgraph "CodeEntitySpace:ServerClasses"
        HandlerClass["MockLLMHandler"]
        ServerClass["HTTPServer"]
        TestLLMInstance["TestLLM.from_messages()"]
    end

    subgraph "CodeEntitySpace:AdminAPIEndpoints"
        ResetEndpoint["/admin/reset"]
        RegisterEndpoint["/admin/trajectory/register"]
        ActivateEndpoint["/admin/trajectory/activate"]
        RequestsEndpoint["/admin/requests"]
    end

    HandlerClass -->|"routes request"| IncomingRequest
    IncomingRequest -->|"checks message text"| PreflightCheck
    PreflightCheck -->|"returns ping ack"| IncomingRequest
    IncomingRequest -->|"consumes turn"| TrajectoryStep
    TrajectoryStep -->|"returns Message or Exception"| TestLLMInstance
    HandlerClass -->|"manages state"| ResetEndpoint
    HandlerClass -->|"registers named turns"| RegisterEndpoint
    HandlerClass -->|"switches active sequence"| ActivateEndpoint
    HandlerClass -->|"logs payloads"| RequestsEndpoint
```

Sources: `[tests/e2e/mock-llm/scripts/mock-llm-server.py:1-173]()`

## Playwright Configurations

The testing framework provides two distinct Playwright configuration targets depending on whether tests validate the npm executable or the container image:

| Configuration File | Target Runtime | Orchestration Mechanism | Key Environment Variables |
| :--- | :--- | :--- | :--- |
| `[playwright.mock-llm.config.ts:1-199]()` | Local npm build (`bin/agent-canvas.mjs`) | Spawns `mock-llm-server.py` and `bin/agent-canvas.mjs` via `webServer` | `MOCK_LLM_PORT`, `MOCK_LLM_BACKEND_URL`, `OH_CANVAS_SAFE_STATE_DIR` |
| `[playwright.mock-llm-docker.config.ts:1-237]()` | Docker Container Image (`ghcr.io/openhands/agent-canvas`) | Spawns `mock-llm-server.py` and runs Docker container with volume mounts | `MOCK_LLM_DOCKER_IMAGE`, `MOCK_LLM_AGENT_URL`, `MOCK_LLM_DOCKER_MODE` |

Sources: `[playwright.mock-llm.config.ts:1-166]`, `[playwright.mock-llm-docker.config.ts:1-146]()`

## Test Helpers and State Seeding

The helper module `[tests/e2e/mock-llm/utils/mock-llm-helpers.ts:1-1033]` supplies utility functions for browser initialization, authentication header injection, and trajectory manipulation:

*   `[tests/e2e/mock-llm/utils/mock-llm-helpers.ts:96-119]()`: Seeds browser `localStorage` with telemetry consent opt-outs, onboarding completion flags (`openhands-onboarded`), and a pre-configured local backend registry entry.
*   `[tests/e2e/mock-llm/utils/mock-llm-helpers.ts:122-133]()`: Intercepts API requests using `page.route` to automatically inject the `X-Session-API-Key` header (`[tests/e2e/mock-llm/utils/mock-llm-helpers.ts:127-130]()`).
*   `[tests/e2e/mock-llm/utils/mock-llm-helpers.ts:73-94]()`: Performs a direct `PATCH /api/settings` call to configure analytics preferences before UI tests render.
*   Constants like `BASH_TOKEN` (`[tests/e2e/mock-llm/utils/mock-llm-helpers.ts:12-12]()`) and `REPLY_TOKEN` (`[tests/e2e/mock-llm/utils/mock-llm-helpers.ts:13-13]()`) match the scripted behavior expected by the mock server.

Sources: `[tests/e2e/mock-llm/utils/mock-llm-helpers.ts:1-133]()`

## DoneMarkerReporter

To coordinate Playwright test suite termination in continuous integration pipelines without hanging during process teardown, a custom Playwright reporter is implemented at `[tests/e2e/mock-llm/reporters/done-marker-reporter.ts:1-30]()`. 

*   `onEnd()`: Writes a `.tests-done` marker file to disk upon test suite completion.
*   CI runner scripts check for this marker to cleanly distinguish between active execution phases and lingering `webServer` background processes (`[.github/workflows/mock-llm-e2e.yml:135-137]()`).

Sources: `[tests/e2e/mock-llm/reporters/done-marker-reporter.ts:1-30]`, `[.github/workflows/mock-llm-e2e.yml:135-148]()`

## Test Specifications and Suites

The testing suite comprises several specialized sub-suites under `tests/e2e/`:
*   **Automations Suite (`[ tests/e2e/mock-llm/automations/mock-llm-automation.spec.ts:1-759 ]()`)**: Exercises cron automation creation, API run dispatch, polling for `COMPLETED` run status via `[tests/e2e/mock-llm/automations/mock-llm-automation.spec.ts:181-192]()`, and verification of associated conversation links through the UI.
*   **Profile Management Suite (`[ tests/e2e/mock-llm/settings/mock-llm-profile-management.spec.ts:1-522 ]()`)**: Verifies active profile deletion reconciliation (`[tests/e2e/mock-llm/settings/mock-llm-profile-management.spec.ts:79-108]()`), same-model profile identity stamping, and hidden `base_url` preservation when switching between Basic and Advanced profile views.
*   **Live and Live-ACP Suites (`[ .github/workflows/ci.yml:83-105 ]()`)**: Executes live LLM-backed integration suites against `https://llm-proxy.app.all-hands.dev` for protected main-branch builds (`[.github/workflows/ci.yml:97-98]()`), validating real protocol interactions including Agent Client Protocol (ACP) providers.
*   **Bind-Policy and Canvas-Extensions Suites**: Validates sandbox security bind policies and dynamic frontend extension loading within Agent Canvas conversations.

Sources: `[tests/e2e/mock-llm/automations/mock-llm-automation.spec.ts:1-192]`, `[tests/e2e/mock-llm/settings/mock-llm-profile-management.spec.ts:1-108]`, `[.github/workflows/ci.yml:83-105]()`

## Reporting and PR Renderers

Post-test reporting is managed by custom reporting infrastructure:
*   `[tests/e2e/mock-llm/reporters/done-marker-reporter.ts]()`: Outputs the `.tests-done` marker file upon suite completion.
*   `[tests/e2e/mock-llm/scripts/render-mock-llm-report.mjs]()`: Parses Playwright JSON test output artifacts to generate structured markdown summaries containing test categorization, execution timing, failure highlights, and workflow artifact links for pull request comments.

Sources: `[tests/e2e/mock-llm/reporters/done-marker-reporter.ts:1-30]`, `[.github/workflows/mock-llm-e2e.yml:135-148]()`

## Summary of E2E Commands

| Purpose | Command / Script Pointer | Description |
| :--- | :--- | :--- |
| Run mock-LLM suite (npm) | `npx playwright test --config=playwright.mock-llm.config.ts` | Executes tests against local npm binary stack. |
| Run mock-LLM suite (Docker) | `npx playwright test --config=playwright.mock-llm-docker.config.ts` | Executes tests against packaged Docker container. |
| Run Mock LLM Python unit tests | `.mock-llm-venv/bin/python3 -m pytest tests/e2e/mock-llm/scripts -q` | Validates the mock server's internal mechanisms. |
| Run Live E2E tests | `npm run test:e2e:live` | Executes live LLM integration tests with real credentials. |

Sources: `[playwright.mock-llm.config.ts:88-102]`, `[playwright.mock-llm-docker.config.ts:142-146]`, `[.github/workflows/mock-llm-e2e.yml:90-92]()`

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/local-stack-runtime/references/guide.md](.agents/skills/local-stack-runtime/references/guide.md)
- [.release-please-manifest.json](.release-please-manifest.json)
- [README.md](README.md)
- [README.windows.md](README.windows.md)
- [config/defaults.json](config/defaults.json)
- [helm/agent-canvas/Chart.yaml](helm/agent-canvas/Chart.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/check-sdk-version-sync.mjs](scripts/check-sdk-version-sync.mjs)

</details>



This document describes the day-to-day development workflow for Agent Canvas. It covers local stack orchestration, agent-server version selection environment variables, SDK version sync checks, pull request governance, issue readiness policies, code quality tooling, and release verification checklists.

## Recommended Local Setup

The primary development workflow uses `npm run dev` to launch the full multi-service stack without requiring Docker. This orchestrates the frontend, the agent-server, and the automation backend through a single command [package.json:76-76]().

### Full Stack Orchestration

The dev stack uses `scripts/dev-with-automation.mjs` and `scripts/dev-safe.mjs` to manage the lifecycle of several local processes. It coordinates `uvx` execution of Python backends alongside the Vite dev server [.agents/skills/local-stack-runtime/references/guide.md:23-27]().

1. **Ingress Proxy**: A Node.js proxy (`scripts/ingress.mjs`) that routes traffic based on path prefixes [.agents/skills/local-stack-runtime/references/guide.md:25-25]():
   - `/api/automation/*` → Automation Backend (Port 18001) [config/defaults.json:20-21]()
   - `/api/*` and `/sockets` → Agent Server (Port 18000) [config/defaults.json:20-20]()
   - `/*` → Frontend (Vite dev server on Port 3001) [.agents/skills/local-stack-runtime/references/guide.md:45-49]()
2. **Agent Server**: Started via `uvx` or from a local path to ensure a clean, isolated Python environment [.agents/skills/local-stack-runtime/references/guide.md:93-94]().
3. **Automation Backend**: Orchestrated alongside the server, using the same session API key for unified authentication [.agents/skills/local-stack-runtime/references/guide.md:15-21]().
4. **Vite Dev Server**: Provides hot module replacement (HMR) for the React/TypeScript frontend [.agents/skills/local-stack-runtime/references/guide.md:45-49]().

Alternative runtime modes are supported for partial or constrained environments [package.json:76-81]():
- `npm run dev:minimal` runs only the agent-server and Vite without the automation service or ingress proxy [package.json:79-79]().
- `npm run dev:static` serves a static production frontend build behind the proxy [package.json:77-77]().

### Local Stack Architecture

```mermaid
graph TD
    subgraph "LocalDevStack[npm run dev]"
        Proxy["ingress.mjs (Port 8000)"]
        Vite["Vite Dev Server (Port 3001)"]
        AS["Agent Server (Port 18000)"]
        Auto["Automation Backend (Port 18001)"]
    end

    Browser["Web Browser"] -->|":8000"| Proxy
    Proxy -->|"/api/*"| AS
    Proxy -->|"/api/automation/*"| Auto
    Proxy -->|"/*"| Vite

    subgraph "CodeEntitySpace"
        ProxyCode["scripts/ingress.mjs"]
        ASCode["openhands-agent-server (via uvx)"]
        DevSafe["scripts/dev-safe.mjs"]
        DevWithAuto["scripts/dev-with-automation.mjs"]
    end

    Proxy -.-> ProxyCode
    AS -.-> ASCode
    DevWithAuto -->|"Uses"| DevSafe
    DevWithAuto -->|"Orchestrates"| Proxy
```

**Authentication Persistence:** To keep the dev environment stable, a cryptographically secure API key is managed for local sessions. This key is automatically injected into the frontend and used by backends via the `X-Session-API-Key` header [.agents/skills/local-stack-runtime/references/guide.md:21-21]().

Sources: [package.json:76-81](), [config/defaults.json:19-25](), [.agents/skills/local-stack-runtime/references/guide.md:15-49]()

## Agent Server Version Selection

Developers can control which version of the agent-server the local environment uses by setting environment variables before running `npm run dev` [.agents/skills/local-stack-runtime/references/guide.md:93-94]().

| Variable | Description | Precedence |
| :--- | :--- | :--- |
| `OH_AGENT_SERVER_LOCAL_PATH` | Absolute path to a local SDK checkout. Rebuilds from source and installs as editable. | 1 (Highest) |
| `OH_AGENT_SERVER_GIT_REF` | Uses a specific branch or commit hash from GitHub. | 2 |
| `OH_AGENT_SERVER_VERSION` | Uses a specific version released to PyPI. | 3 |

**Implementation:** The agent server command builder evaluates these variables to construct the appropriate `uv` or `uvx` invocation [.agents/skills/local-stack-runtime/references/guide.md:93-94]().

Sources: [config/defaults.json:3-10](), [.agents/skills/local-stack-runtime/references/guide.md:93-94]()

## SDK Version Sync Checks

The codebase includes explicit tooling to prevent version drift between the frontend TypeScript client pins, agent-server releases, and automation packages [scripts/check-sdk-version-sync.mjs:4-24]().

### Version Sync Verification Script
`scripts/check-sdk-version-sync.mjs` verifies two major synchronization conditions against `config/defaults.json` [scripts/check-sdk-version-sync.mjs:6-24]():
1. **TypeScript Client Pin**: Verifies the local `@openhands/typescript-client` pin in `package.json` against `versions.agentServer` to ensure the ACP provider picker matches backend capabilities [scripts/check-sdk-version-sync.mjs:6-12]().
2. **PyPI Automation SDK Pin**: Verifies that the released `openhands-automation` package uses expected SDK dependency versions (`openhands-sdk`, `openhands-tools`, `openhands-workspace`, `openhands-agent-server`) [scripts/check-sdk-version-sync.mjs:13-23]().

Usage:
```sh
node scripts/check-sdk-version-sync.mjs
EXPECTED_SDK_VERSION=1.59.0 node scripts/check-sdk-version-sync.mjs
node scripts/check-sdk-version-sync.mjs --check-pypi
```

Sources: [config/defaults.json:3-10](), [scripts/check-sdk-version-sync.mjs:1-120]()

## PR Governance and Issue Validation

The project enforces structured pull request governance, issue traceability, and testing evidence requirements.

### Pull Request Governance Architecture

```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        Issue["GitHub Issue<br/>'ready-for-dev' + 'bug'/'enhancement'"]
        PRDesc["PR Description<br/>(HUMAN section + Video/Screenshots)"]
    end

    subgraph "CodeEntitySpace"
        CheckScript["check_pr_description.py"]
        ReadinessWorkflow["issue-readiness-check.yml"]
        Template["pull_request_template.md"]
    end

    Issue --> ReadinessWorkflow
    PRDesc --> CheckScript
    Template --> PRDesc
    CheckScript -->|"Validates API Labels"| Issue
```

### Automation & Validation Pipelines
1. **PR Description Validation**: CI checks validate that required sections (`Why`, `Summary`, `How to Test`) are present and that frontend changes include required visual media [README.md:1-20]().
2. **Issue Readiness**: Issues must carry the `ready-for-dev` label before associated pull requests are accepted [README.md:1-20]().

Sources: [README.md:1-20](), [config/defaults.json:1-15]()

## Code Quality Standards and Architectural Enforcement

### Linting and Architectural Constraints
* **ESLint & Type Checking**: The codebase uses ESLint alongside TypeScript type generation (`react-router typegen && tsc`) to enforce strict type safety [package.json:99-103]().
* **Repository Boundaries**: The frontend UI is strictly separated from backend logic. Agent behavior and server contracts belong in core libraries, while UI integration resides within Agent Canvas [package.json:1-25]().
* **Dependabot**: Automated dependency updates are governed with a release cooldown policy [.agents/skills/local-stack-runtime/references/guide.md:12-12]().

Sources: [package.json:99-103](), [.agents/skills/local-stack-runtime/references/guide.md:12-12]()

## Release Verification Checklist

Before releasing or merging major changes, contributors must complete the verification checklist:
1. **Build Verification**: Run `npm run build` and `npm run build:lib` to ensure application and library bundles compile cleanly [package.json:106-107]().
2. **Static Stack Test**: Run `npm run dev:static` to verify production-mode routing behind the ingress proxy [package.json:77-77]().
3. **SDK Version Sync**: Run `node scripts/check-sdk-version-sync.mjs` to ensure version pins match intended SDK and automation releases [scripts/check-sdk-version-sync.mjs:27-30]().
4. **E2E Testing**: Execute Playwright test suites (e.g., `npm run test:e2e:mock-llm`) to validate end-to-end flows [package.json:88-88]().

Sources: [package.json:77-107](), [scripts/check-sdk-version-sync.mjs:27-30]()

---

# Page: Agent Skills and Verification Harness

# Agent Skills and Verification Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/verify-openhands/SKILL.md](.agents/skills/verify-openhands/SKILL.md)
- [.agents/skills/verify-openhands/references/feature-map/F02-app-shell.md](.agents/skills/verify-openhands/references/feature-map/F02-app-shell.md)
- [.agents/skills/verify-openhands/references/feature-map/F03-home.md](.agents/skills/verify-openhands/references/feature-map/F03-home.md)
- [.agents/skills/verify-openhands/references/feature-map/F04-conversation-list.md](.agents/skills/verify-openhands/references/feature-map/F04-conversation-list.md)
- [.agents/skills/verify-openhands/references/feature-map/F05-composer.md](.agents/skills/verify-openhands/references/feature-map/F05-composer.md)
- [.agents/skills/verify-openhands/references/feature-map/F06-agent-activity.md](.agents/skills/verify-openhands/references/feature-map/F06-agent-activity.md)
- [.agents/skills/verify-openhands/references/feature-map/F07-conversation-page.md](.agents/skills/verify-openhands/references/feature-map/F07-conversation-page.md)
- [.agents/skills/verify-openhands/references/feature-map/F08-workspace-files-and-changes.md](.agents/skills/verify-openhands/references/feature-map/F08-workspace-files-and-changes.md)
- [.agents/skills/verify-openhands/references/feature-map/F09-settings-shell.md](.agents/skills/verify-openhands/references/feature-map/F09-settings-shell.md)
- [.agents/skills/verify-openhands/references/feature-map/F10-llm-profiles.md](.agents/skills/verify-openhands/references/feature-map/F10-llm-profiles.md)
- [.agents/skills/verify-openhands/references/feature-map/F11-provider-connections.md](.agents/skills/verify-openhands/references/feature-map/F11-provider-connections.md)
- [.agents/skills/verify-openhands/references/feature-map/F13-agent-profiles.md](.agents/skills/verify-openhands/references/feature-map/F13-agent-profiles.md)
- [.agents/skills/verify-openhands/references/feature-map/F15-agent-behavior-settings.md](.agents/skills/verify-openhands/references/feature-map/F15-agent-behavior-settings.md)
- [.agents/skills/verify-openhands/references/feature-map/F17-mcp-servers.md](.agents/skills/verify-openhands/references/feature-map/F17-mcp-servers.md)
- [.agents/skills/verify-openhands/references/feature-map/F20-canvas-apps.md](.agents/skills/verify-openhands/references/feature-map/F20-canvas-apps.md)
- [.agents/skills/verify-openhands/references/feature-map/F22-automation-creation.md](.agents/skills/verify-openhands/references/feature-map/F22-automation-creation.md)
- [.agents/skills/verify-openhands/references/feature-map/F23-automation-detail.md](.agents/skills/verify-openhands/references/feature-map/F23-automation-detail.md)
- [.agents/skills/verify-openhands/references/feature-map/F24-git-sync.md](.agents/skills/verify-openhands/references/feature-map/F24-git-sync.md)
- [.agents/skills/verify-openhands/references/feature-map/F25-backends-and-cloud.md](.agents/skills/verify-openhands/references/feature-map/F25-backends-and-cloud.md)
- [.agents/skills/verify-openhands/references/feature-map/F27-workspace-tools.md](.agents/skills/verify-openhands/references/feature-map/F27-workspace-tools.md)
- [.agents/skills/verify-openhands/references/feature-map/README.md](.agents/skills/verify-openhands/references/feature-map/README.md)
- [.agents/skills/verify-openhands/references/mapping.md](.agents/skills/verify-openhands/references/mapping.md)

</details>



This wiki page documents the architecture, directory layout, and implementation of the `.agents/skills` repository workspace within OpenHands. Specifically, it covers the collection of domain guides (`frontend-development`, `frontend-api-contracts`, `local-stack-runtime`, `desktop-electron`, `telemetry-analytics`, `e2e-testing`, `release`) and details the `verify-openhands` verification skill, featuring its feature map, exit code taxonomy, and browser automation harness (`control-openhands.mjs` and `browser-daemon.mjs`).

---

## 1. Domain Guides Architecture

The `.agents/skills` directory contains specialized domain knowledge guides and operational harnesses used by both human developers and autonomous agents to interact with, test, and maintain the OpenHands codebase [.agents/skills/verify-openhands/SKILL.md:1-119]().

Each domain guide defines constraints, architectural boundaries, and recipes for specific subsystems:
- **`frontend-development`**: Guides React/TypeScript component authoring, state management via Zustand and TanStack Query, routing rules, and styling conventions under Tailwind CSS [.agents/skills/verify-openhands/SKILL.md:1-119]().
- **`frontend-api-contracts`**: Documents the structural requirements for communicating with backend services, serialization boundaries, and type safety constraints [.agents/skills/verify-openhands/SKILL.md:1-119]().
- **`local-stack-runtime`**: Details the multi-service local stack orchestration scripts (`dev-with-automation.mjs`, `dev-safe.mjs`) and ingress routing proxies [.agents/skills/verify-openhands/references/feature-map/F26-runtime-variants.md:1-45]().
- **`desktop-electron`**: Covers Electron desktop app bundling, main process entry points (`electron/main.mjs`), and bundled binaries [.agents/skills/verify-openhands/SKILL.md:1-119]().
- **`telemetry-analytics`**: Specifies PostHog integration, instance isolation, and telemetry consent persistence [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md:1-44]().
- **`e2e-testing`**: Documents Vitest, Playwright configurations, and MSW mock handlers [.agents/skills/verify-openhands/scripts/control-openhands.test.mjs:1-214]().
- **`release`**: Outlines version synchronization, Docker multi-arch image builds, and npm publishing pipelines [.agents/skills/verify-openhands/SKILL.md:1-119]().

### Domain Guides and Skill Hierarchy

```mermaid
graph TD
  Root[".agents/skills"] --> Verify["verify-openhands"]
  Root --> Frontend["frontend-development"]
  Root --> Contracts["frontend-api-contracts"]
  Root --> Runtime["local-stack-runtime"]
  Root --> Desktop["desktop-electron"]
  Root --> Telemetry["telemetry-analytics"]
  Root --> Testing["e2e-testing"]
  Root --> Release["release"]

  style Root fill:none,stroke:#000,stroke-width:2px
  style Verify fill:none,stroke:#000,stroke-width:2px
  style Frontend fill:none,stroke:#000,stroke-width:2px
  style Contracts fill:none,stroke:#000,stroke-width:2px
  style Runtime fill:none,stroke:#000,stroke-width:2px
  style Desktop fill:none,stroke:#000,stroke-width:2px
  style Telemetry fill:none,stroke:#000,stroke-width:2px
  style Testing fill:none,stroke:#000,stroke-width:2px
  style Release fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Domain Guides and Skill Hierarchy*

Sources: [.agents/skills/verify-openhands/SKILL.md:1-119](), [.agents/skills/verify-openhands/references/feature-map/F26-runtime-variants.md:1-45]()

---

## 2. The `verify-openhands` Skill Architecture

The `verify-openhands` skill (`.agents/skills/verify-openhands/SKILL.md`) provides an end-to-end verification harness designed to prove user-facing behavior in real, isolated Agent Canvas instances rather than relying solely on headless unit tests [.agents/skills/verify-openhands/SKILL.md:16-30]().

### Core Components
1. **The Lever (`control-openhands`)**: A Node.js CLI script that launches an isolated checkout stack (Agent Server, automation backend, static frontend, and ingress proxy), managing process lifecycles and maintaining browser state across commands [.agents/skills/verify-openhands/SKILL.md:21-25]().
2. **The Feature Map**: Maintained markdown documents under `.agents/skills/verify-openhands/references/feature-map/` that map feature IDs (e.g., `F01`, `F05`, `F17`) to exact verification commands, preconditions, and observable results [.agents/skills/verify-openhands/references/feature-map/README.md:1-103]().
3. **Evidence Ledger**: Screenshots, ARIA snapshots, and pass/fail/blocked ledgers stored in run-specific directories [.agents/skills/verify-openhands/SKILL.md:26-30]().

### Bridging Natural Language Space to Code Entity Space for Verification

```mermaid
graph TD
  subNatural["Natural Language Space"]
  subCode["Code Entity Space"]

  subNatural -->|"Trigger verify-openhands"| SkillFile["SKILL.md"]
  SkillFile -->|Invokes CLI| CLIFile["control-openhands.mjs"]
  CLIFile -->|Drives Browser| DaemonFile["browser-daemon.mjs"]
  DaemonFile -->|Playwright Actions| UIComp["Agent Canvas UI"]
  
  subCode --> CLIFile
  subCode --> DaemonFile

  style subNatural fill:none,stroke:#000,stroke-width:1px
  style subCode fill:none,stroke:#000,stroke-width:1px
  style SkillFile fill:none,stroke:#000,stroke-width:2px
  style CLIFile fill:none,stroke:#000,stroke-width:2px
  style DaemonFile fill:none,stroke:#000,stroke-width:2px
  style UIComp fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Bridging Natural Language Space to Code Entity Space for Verification*

Sources: [.agents/skills/verify-openhands/SKILL.md:16-30](), [.agents/skills/verify-openhands/scripts/control-openhands.mjs:1-76]()

---

## 3. Control Harness (`control-openhands.mjs`)

The `control-openhands` CLI (`.agents/skills/verify-openhands/scripts/control-openhands.mjs`) is implemented as an executable Node.js script. It parses arguments, manages isolated run directories under `OH_VERIFY_HOME`, and delegates browser commands [.agents/skills/verify-openhands/scripts/control-openhands.mjs:1-127]().

### Execution Flow and Exit Codes
Every command outputs a single JSON object to `stdout` and exits with one of the following standard codes:
- `0`: Success [.agents/skills/verify-openhands/scripts/control-openhands.mjs:65-67]().
- `1`: Action or assertion failure [.agents/skills/verify-openhands/scripts/control-openhands.mjs:65-67]().
- `2`: Bad usage / parsing error [.agents/skills/verify-openhands/scripts/control-openhands.mjs:65-67]().
- `3`: Environment or doctor failure [.agents/skills/verify-openhands/scripts/control-openhands.mjs:65-67]().

### Control Harness Execution Sequence

```mermaid
sequenceDiagram
  participant User as "User / Agent"
  participant CLI as "control-openhands.mjs"
  participant RunDir as "Run Directory OH_VERIFY_RUN"
  participant Daemon as "browser-daemon.mjs"

  User->>CLI: "launch --new"
  CLI->>RunDir: "Create isolated HOME, session-key, ports"
  CLI->>Daemon: "Spawn browser automation daemon"
  CLI-->>User: "Output run JSON & exit 0"

  User->>CLI: "browser click testid=submit-button"
  CLI->>RunDir: "Load run context & session key"
  CLI->>Daemon: "Send IPC / Playwright command"
  Daemon-->>CLI: "Execution result"
  CLI-->>User: "JSON output & exit status"
```
*Figure 3: Control Harness Execution Sequence*

### Key Implementation Functions
- `parseArgs(argv)`: Parses positional arguments and flags, supporting repeatable flags like `--artifact` [.agents/skills/verify-openhands/scripts/control-openhands.mjs:86-117]().
- `resolveRunDir(flags)`: Resolves active verification directories, ensuring safety checks when multiple runs are active concurrently [.agents/skills/verify-openhands/scripts/control-openhands.mjs:146-176]().
- `liveRuns()`: Scans `OH_VERIFY_HOME` for active runs by inspecting `run.json` and checking process group liveness (`groupAlive`) [.agents/skills/verify-openhands/scripts/control-openhands.mjs:131-144]().

Sources: [.agents/skills/verify-openhands/scripts/control-openhands.mjs:1-184]()

---

## 4. Browser Automation & Daemon (`browser-daemon.mjs`)

Browser control is executed via a persistent automation daemon (`browser-daemon.mjs`) interacting with Playwright. It resolves custom locator syntax and handles complex UI interactions [.agents/skills/verify-openhands/SKILL.md:16-30]().

### Locator Syntax and Selectors
The harness supports a powerful selector chaining syntax using `>>` [reference/feature-map/README.md:34-36]():
- `testid=...`: Resolves to `page.getByTestId(...)` [reference/feature-map/README.md:34-36]()
- `role=...`: Resolves to `page.getByRole(...)` with options for exact matches, names, and states [.agents/skills/verify-openhands/scripts/control-openhands.test.mjs:111-136]()
- `text=...`: Resolves to `page.getByText(...)` [.agents/skills/verify-openhands/scripts/control-openhands.test.mjs:148-161]()
- Chaining with `>>`: Combines locators hierarchically (e.g., `testid=add-secret-form >> testid=submit-button`) [.agents/skills/verify-openhands/scripts/control-openhands.test.mjs:100-109]()

### Selector Translation from Natural Language to Playwright Code Entities

```mermaid
graph TD
  subNatural["Natural Language Space"]
  subCode["Code Entity Space"]

  subNatural -->|"User selector string"| SelectorInput["testid=add-secret-form >> testid=submit-button"]
  SelectorInput -->|Parsed by| BuildLoc["buildLocator()"]
  BuildLoc -->|Generates Playwright chain| Recorder["page.getByTestId()"]
  Recorder -->|Executes on DOM| DOMElement["DOM Element"]

  subCode --> BuildLoc
  subCode --> Recorder

  style subNatural fill:none,stroke:#000,stroke-width:1px
  style subCode fill:none,stroke:#000,stroke-width:1px
  style SelectorInput fill:none,stroke:#000,stroke-width:2px
  style BuildLoc fill:none,stroke:#000,stroke-width:2px
  style Recorder fill:none,stroke:#000,stroke-width:2px
  style DOMElement fill:none,stroke:#000,stroke-width:2px
```
*Figure 4: Selector Translation from Natural Language to Playwright Code Entities*

Sources: [.agents/skills/verify-openhands/references/feature-map/README.md:34-36](), [.agents/skills/verify-openhands/scripts/control-openhands.test.mjs:100-161]()

---

## 5. Testing & Verification Workflow

Verification scripts and unit tests for the harness itself are validated via Vitest (`control-openhands.test.mjs`) without requiring a live browser instance [.agents/skills/verify-openhands/scripts/control-openhands.test.mjs:1-4]().

### Test Suite Structure
The test suite validates selector parsing, environment configuration, credential redaction, and CLI usage validation:
- `scoped testid chain builds nested locators`: Ensures `buildLocator` correctly constructs Playwright locator calls [.agents/skills/verify-openhands/scripts/control-openhands.test.mjs:100-110]().
- `role selectors carry name, exactness and state options`: Validates robust parsing of accessibility roles and attributes [.agents/skills/verify-openhands/scripts/control-openhands.test.mjs:111-136]().
- `keys are refused on argv before any request is made`: Security test preventing sensitive keys from being exposed via command-line arguments [.agents/skills/verify-openhands/scripts/control-openhands.test.mjs:190-210]().

| Test Case | Target Function / Module | Exit / Result Criteria |
| :--- | :--- | :--- |
| Selector Chain Parsing | `buildLocator()` [.agents/skills/verify-openhands/scripts/control-openhands.test.mjs:100-110]() | Returns expected nested locator path array |
| Role Attribute Parsing | `parseRole()` [.agents/skills/verify-openhands/scripts/control-openhands.test.mjs:111-136]() | Extracts correct role name, exactness, and state options |
| CLI Help & Usage | `parseArgs()` / `usage()` [.agents/skills/verify-openhands/scripts/control-openhands.mjs:86-117]() | Exits with status `2` and provides descriptive hints |
| Key Security Enforcement | CLI Validation [.agents/skills/verify-openhands/scripts/control-openhands.test.mjs:190-210]() | Refuses raw API keys on `argv`, exits with status `2` |

Sources: [.agents/skills/verify-openhands/scripts/control-openhands.test.mjs:1-214]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/frontend-development/references/guide.md](.agents/skills/frontend-development/references/guide.md)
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
- [__tests__/components/conversation-events/chat/event-message-components/event-group.test.tsx](__tests__/components/conversation-events/chat/event-message-components/event-group.test.tsx)
- [__tests__/components/terminal/terminal-empty-state.test.tsx](__tests__/components/terminal/terminal-empty-state.test.tsx)
- [__tests__/contexts/conversation-websocket-context.test.tsx](__tests__/contexts/conversation-websocket-context.test.tsx)
- [__tests__/contexts/conversation-websocket-provider.behavior.test.tsx](__tests__/contexts/conversation-websocket-provider.behavior.test.tsx)
- [__tests__/hooks/use-terminal.test.tsx](__tests__/hooks/use-terminal.test.tsx)
- [__tests__/scripts/dev-safe.test.ts](__tests__/scripts/dev-safe.test.ts)
- [__tests__/scripts/dev-static.test.ts](__tests__/scripts/dev-static.test.ts)
- [__tests__/scripts/dev-with-automation.test.ts](__tests__/scripts/dev-with-automation.test.ts)
- [__tests__/stores/session-activity-store.test.ts](__tests__/stores/session-activity-store.test.ts)
- [scripts/dev-safe.mjs](scripts/dev-safe.mjs)
- [scripts/dev-static.mjs](scripts/dev-static.mjs)
- [scripts/dev-with-automation.mjs](scripts/dev-with-automation.mjs)
- [src/components/conversation-events/chat/event-message-components/event-group.tsx](src/components/conversation-events/chat/event-message-components/event-group.tsx)
- [src/components/conversation-events/chat/event-message-components/session-activity.tsx](src/components/conversation-events/chat/event-message-components/session-activity.tsx)
- [src/components/conversation-events/chat/messages.tsx](src/components/conversation-events/chat/messages.tsx)
- [src/components/features/chat/conversation-startup-progress.tsx](src/components/features/chat/conversation-startup-progress.tsx)
- [src/components/features/terminal/terminal.tsx](src/components/features/terminal/terminal.tsx)
- [src/contexts/conversation-websocket-context.tsx](src/contexts/conversation-websocket-context.tsx)
- [src/hooks/use-terminal.ts](src/hooks/use-terminal.ts)
- [src/i18n/translation.json](src/i18n/translation.json)
- [src/routes/conversation.tsx](src/routes/conversation.tsx)
- [src/stores/session-activity-store.ts](src/stores/session-activity-store.ts)
- [src/utils/terminal-commands.ts](src/utils/terminal-commands.ts)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Agent Canvas project. It is intended for onboarding engineers to bridge the gap between high-level architectural concepts and their technical implementations within the React frontend (`@openhands/agent-canvas`), backend adapters, session states, and orchestration scripts.

---

## 1. System Architecture Concepts

Agent Canvas is a multi-service stack comprising the React/TypeScript frontend, an agent-server backend, and an automation service.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Agent Canvas** | The React/TypeScript frontend application delivering the agent chat interface, workspace tools, and management consoles. | [.agents/skills/frontend-development/references/guide.md:1-25]() |
| **Agent Server** | The Python-based backend providing REST and WebSocket APIs for running AI agents, file operations, and executing terminal commands. | [src/contexts/conversation-websocket-context.tsx:1-12]() |
| **Automation Backend** | Service layer managing scheduled tasks, event-driven webhooks, and long-running automated agent workflows. | [.agents/skills/verify-openhands/references/feature-map/F22-automation-creation.md:1-10]() |
| **Ingress Proxy** | A Node.js proxy routing incoming traffic between the static/dev frontend server and downstream backend instances. | [src/routes/conversation.tsx:1-20]() |
| **Runtime Services Info** | A configuration block describing reachable backend endpoints and capabilities injected into agent runtime environments. | [src/api/agent-server-adapter.ts:1-25]() |

Sources: [.agents/skills/frontend-development/references/guide.md:1-25](), [src/contexts/conversation-websocket-context.tsx:1-12](), [src/routes/conversation.tsx:1-20]()

---

## 2. Agent and Protocol Concepts

Concepts governing how AI agents are instantiated, categorized, and communicated with via standard protocols.

*   **ACP (Agent Client Protocol):** A standardized communication protocol utilized for interacting with external agent runtimes like Claude Code or Gemini CLI. [src/contexts/conversation-websocket-context.tsx:120-135]()
*   **Agent Kind:** A discriminator property identifying the underlying agent implementation (e.g., `CodeActAgent` vs. `ACPAgent`). [.agents/skills/frontend-development/references/guide.md:25-35]()
*   **MCP (Model Context Protocol):** An open standard used to connect AI models to external tools, databases, and context servers. [.agents/skills/verify-openhands/references/feature-map/F17-mcp-servers.md:1-10]()
*   **LLM Profile:** A configured collection containing provider details, API keys, model selections, and routing interceptors. [.agents/skills/verify-openhands/references/feature-map/F10-llm-profiles.md:1-10]()

### Implementation Mapping: Agent & Protocol Logic
The following diagram maps high-level agent concepts to their concrete code entities and adapter modules.

**Diagram: "Agent Protocol Entity Mapping"**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "Agent_Kind"["Agent Kind Discriminator"]
        "ACP_Protocol"["Agent Client Protocol"]
        "Conversation_Start"["Conversation Start Request"]
    end

    subgraph "Code_Entity_Space"
        "Agent_Kind" --> "AgentKind_Type"["src/api/agent-server-adapter.ts"]
        "ACP_Protocol" --> "WebSocket_Context"["src/contexts/conversation-websocket-context.tsx"]
        "Conversation_Start" --> "BuildStartReq"["buildStartConversationRequest"]
    end
```
Sources: [src/api/agent-server-adapter.ts:1-25](), [src/contexts/conversation-websocket-context.tsx:120-135]()

---

## 3. Backend and Connectivity

Terminology concerning multi-instance connections, health tracking, and authentication headers.

*   **Local Backend:** An instance of the agent-server running on the developer's local machine or containerized environment. [src/routes/conversation.tsx:46-55]()
*   **Cloud Backend:** A managed agent-server instance provisioned via OpenHands Cloud requiring OAuth or Device Flow authentication. [src/routes/conversation.tsx:145-155]()
*   **Backend Registry:** The centralized frontend store maintaining multi-backend URLs, metadata, and active store selectors. [src/routes/conversation.tsx:56-65]()
*   **Session API Key:** A temporary token generated for authenticating frontend requests against local container stacks. [src/contexts/conversation-websocket-context.tsx:70-80]()

Sources: [src/routes/conversation.tsx:46-78]()

---

## 4. Conversation Lifecycle, Event Grouping, and Session Activity

Core concepts managing the state of an active conversation transcript, real-time WebSocket streaming, and startup progression.

*   **Conversation Lifecycle:** Managed via `src/routes/conversation.tsx`, tracking active conversation routing, store resets, and sandbox connection status. [src/routes/conversation.tsx:110-125]()
*   **Event Grouping:** A UI subsystem defined in `src/components/conversation-events/chat/event-message-components/event-group.tsx` that collapses consecutive tool actions, thoughts, and observation blocks into a single summary card (e.g., `Ran 2 commands · Read 1 file`). [src/components/conversation-events/chat/event-message-components/event-group.tsx:57-70]()
*   **Session Activity Store:** A Zustand store (`src/stores/session-activity-store.ts`) tracking startup phases (`WAITING_FOR_SANDBOX`, `PREPARING_REPOSITORY`, `READY`) independently from agent events. [src/stores/session-activity-store.ts:7-18]()
*   **Streaming Delta Batcher:** Utility responsible for smoothing chunks of text or tool tokens delivered over WebSockets (`src/contexts/conversation-websocket-context.tsx`). [src/contexts/conversation-websocket-context.tsx:51-55]()

### Implementation Mapping: Conversation State & Events
This diagram bridges conversation runtime states and event grouping concepts to their exact source implementations.

**Diagram: "Conversation State and Event Mapping"**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "Session_Activity"["Session Activity Store"]
        "Event_Grouping"["Event Group Component"]
        "Conversation_Route"["Conversation Lifecycle"]
    end

    subgraph "Code_Entity_Space"
        "Session_Activity" --> "SessionStore"["src/stores/session-activity-store.ts"]
        "Event_Grouping" --> "EventGroupComp"["src/components/conversation-events/chat/event-message-components/event-group.tsx"]
        "Conversation_Route" --> "ConvRoute"["src/routes/conversation.tsx"]
    end
```
Sources: [src/components/conversation-events/chat/event-message-components/event-group.tsx:57-70](), [src/stores/session-activity-store.ts:7-18](), [src/routes/conversation.tsx:110-125]()

---

## 5. Automations and Settings Architecture

*   **Automation Manifest:** Structured specifications defining triggers, schedules, timeouts, and target repositories for automated workflows. [.agents/skills/verify-openhands/references/feature-map/F22-automation-creation.md:1-15]()
*   **Settings Service:** Manages global and conversation-specific preferences, supporting two-tier caching, PATCH updates, and configuration normalization. [.agents/skills/frontend-development/references/guide.md:30-40]()
*   **Secrets Management:** Subsystem handling masked API tokens and credential injection via `secrets-service` and encrypted storage stores. [.agents/skills/frontend-development/references/guide.md:40-50]()

Sources: [.agents/skills/frontend-development/references/guide.md:30-50](), [.agents/skills/verify-openhands/references/feature-map/F22-automation-creation.md:1-15]()

---

## 6. Abbreviations

*   **ACP:** Agent Client Protocol. [src/contexts/conversation-websocket-context.tsx:120-135]()
*   **MCP:** Model Context Protocol. [.agents/skills/verify-openhands/references/feature-map/F17-mcp-servers.md:1-10]()
*   **LLM:** Large Language Model. [.agents/skills/verify-openhands/references/feature-map/F10-llm-profiles.md:1-10]()
*   **MSW:** Mock Service Worker, utilized in unit and component tests. [__tests__/components/conversation-events/chat/event-message-components/event-group.test.tsx:1-15]()
*   **UV / UVX:** Python package manager and isolated tool runner utilized for local backend execution. [.agents/skills/frontend-development/references/guide.md:1-10]()

Sources: [src/contexts/conversation-websocket-context.tsx:120-135](), [.agents/skills/verify-openhands/references/feature-map/F17-mcp-servers.md:1-10](), [__tests__/components/conversation-events/chat/event-message-components/event-group.test.tsx:1-15]()