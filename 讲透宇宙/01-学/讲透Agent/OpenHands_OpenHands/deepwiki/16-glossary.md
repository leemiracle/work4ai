<!-- source: DeepWiki mcp.deepwiki.com · repo OpenHands/OpenHands · page 16 Glossary · fetched 2026-11-13 -->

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