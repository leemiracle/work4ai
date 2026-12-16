<!-- source: DeepWiki mcp.deepwiki.com · repo chainreactors/cyber-harness · page 6 Web UI and Frontend · fetched 2026-11-13 -->

# 6. Web UI and Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/web/handler.go](pkg/web/handler.go)
- [pkg/web/service.go](pkg/web/service.go)
- [web/frontend/e2e/goal-rounds.spec.ts](web/frontend/e2e/goal-rounds.spec.ts)
- [web/frontend/src/App.tsx](web/frontend/src/App.tsx)
- [web/frontend/src/api.ts](web/frontend/src/api.ts)
- [web/frontend/src/components/ChatPanel.tsx](web/frontend/src/components/ChatPanel.tsx)
- [web/frontend/src/hooks/useChatSession.ts](web/frontend/src/hooks/useChatSession.ts)
- [web/frontend/src/i18n/locales/en/chat.ts](web/frontend/src/i18n/locales/en/chat.ts)
- [web/frontend/src/i18n/locales/zh/chat.ts](web/frontend/src/i18n/locales/zh/chat.ts)

</details>



The AIScan platform includes a comprehensive web-based user interface, providing an interactive environment for managing scans, agents, and configurations. This page offers a high-level overview of the web interface architecture, which is built using React and TypeScript, leveraging a Vite build pipeline. The frontend integrates with a Go backend web service layer and utilizes several `@cyber/*` submodule packages for shared UI components and protocol definitions.

The web UI serves as the primary interactive console for the AIScan application, allowing users to initiate and monitor security scans, interact with autonomous agents, and review findings. It provides a rich, dynamic experience, abstracting the underlying command-line and protocol interactions into an intuitive graphical interface.

## Web UI Architecture Overview

The web UI is structured around a React/TypeScript frontend application, built and optimized using Vite. It communicates with the Go backend through a well-defined API layer, primarily using ConnectRPC for service calls and WebSockets for real-time event streaming.

The frontend codebase is located in the `web/frontend/` directory [web/frontend/src/api.ts:1-537](). Key architectural components include:
- **React/TypeScript Frontend**: The core application logic and UI components are written in TypeScript using the React framework.
- **Vite Build Pipeline**: Vite is used for fast development and optimized production builds, including features like hot module replacement and efficient asset bundling.
- **`@cyber/*` Submodule Packages**: The frontend consumes several shared UI and protocol packages from the `cyber-ui` submodule. These packages provide standardized components, styling, and protocol definitions, ensuring consistency across different Cyber projects.
- **Backend Web Service Layer**: A Go-based HTTP server handles API requests, authentication, and WebSocket connections, acting as the bridge between the frontend and the core AIScan services.

The following diagram illustrates the high-level architecture of the Web UI and its interaction with the backend:

```mermaid
graph TD
    subgraph "Web UI (Frontend)"
        A[React/TypeScript Application] --> B(Vite Build Pipeline)
        B --> C(Browser)
        C --> D(ConnectRPC Client)
        C --> E(WebSocket Client)
        D --> F(api.ts Facade)
        E --> F
        F --> G(Cyber UI Packages)
    end

    subgraph "AIScan Backend (Go)"
        H[HTTP Server]
        I(ConnectRPC Services)
        J(WebSocket Handlers)
        K(Auth Middleware)
        L(Core AIScan Services)
    end

    F -- "HTTP/ConnectRPC" --> H
    F -- "WebSocket" --> H
    H -- "Routes" --> I
    H -- "Routes" --> J
    H -- "Middleware" --> K
    I -- "Calls" --> L
    J -- "Streams" --> L
    K -- "Authenticates" --> I
    K -- "Authenticates" --> J
```
Sources:
- [web/frontend/src/api.ts:1-537]()
- [pkg/web/handler.go:1-52]()
- [pkg/web/service.go:1-34]()

## 6.1. Web Service Layer and API Transport

The backend web service layer, implemented in Go, is responsible for exposing AIScan's functionalities to the frontend. It defines `Service` [pkg/web/service.go:28-34]() and `Auth` [pkg/web/service.go:17-23]() interfaces to abstract the core business logic and authentication mechanisms. The `NewHandler` function [pkg/web/handler.go:18-54]() sets up the HTTP multiplexer, handling routing, CORS, and integrating various service handlers.

Communication between the frontend and backend primarily uses ConnectRPC for structured API calls and WebSockets for real-time event streaming. The `api.ts` file [web/frontend/src/api.ts:1-537]() in the frontend acts as a facade, providing a convenient interface to interact with the backend services. It uses `@connectrpc/connect` and `@connectrpc/connect-web` to create RPC clients for services like `SessionService`, `ScanService`, `ConfigService`, `AgentService`, `SystemService`, and `ArtifactService` [web/frontend/src/api.ts:73-78]().

The `Handler` struct [pkg/web/handler.go:10-10]() in the backend manages HTTP requests, including setting CORS headers [pkg/web/handler.go:57-60]() and routing requests to the appropriate handlers. WebSocket paths for application and node communication are defined as `ApplicationWebSocketPath` and `NodeWebSocketPath` [pkg/web/service.go:11-14]().

For details, see [Web Service Layer and API Transport](#6.1).

## 6.2. Agent Pool and Remote Session Management

The `AgentPool` component (backend) is crucial for managing connections to remote agent nodes and orchestrating tasks. It handles task dispatch, convergence of results, and PTY subscriptions for interactive agent sessions. The `NamespaceMux` is used for routing agent envelopes, ensuring that messages are directed to the correct handlers. The system also tracks `nodeState` and manages the lifecycle of agent sessions (open, close, cancel), with session data often backed by an SQLite store.

For details, see [Agent Pool and Remote Session Management](#6.2).

## 6.3. Frontend Components and Chat UI

The frontend is composed of various React components that provide a rich user experience. A central part of the UI is the `ChatPanel` [web/frontend/src/components/ChatPanel.tsx:1-191](), which displays the interaction history with agents. This panel utilizes `reduceAOPToTimeline` [web/frontend/src/components/ChatPanel.tsx:34]() from the `@cyber/viewer` package to process AOP events and render them as a coherent timeline, including clock skew harmonization and sub-agent run encapsulation. The `ChatPanel` also handles the display of system messages, evaluator details (`EvalDetailSchema`), compaction details (`CompactDetailSchema`), and token budget warnings (`BudgetWarningSchema`) by translating AOP events into extension timeline items [web/frontend/src/components/ChatPanel.tsx:117-169]().

Other significant UI components, as seen in `App.tsx` [web/frontend/src/App.tsx:1-544](), include:
- `AgentPanel`: For managing and monitoring agents [web/frontend/src/App.tsx:7]().
- `SessionList`: Displays active and historical agent sessions [web/frontend/src/App.tsx:4]().
- `AgentTerminal`: Provides an interactive terminal experience for agents.
- `AssetPanel`, `FindingsPanel`, `ConfigPanel`: For viewing and managing assets, scan findings, and system configurations, respectively [web/frontend/src/App.tsx:6-9]().
- `IOAConsole`: For interacting with the Internet of Agents (IOA) framework [web/frontend/src/App.tsx:14]().
- Scan result views: Dedicated interfaces for visualizing and analyzing scan outcomes.
- `i18n` localization: The UI supports internationalization for a global user base, with locales such as English [web/frontend/src/i18n/locales/en/chat.ts:1-147]() and Chinese [web/frontend/src/i18n/locales/zh/chat.ts:1-143]().

The frontend extensively integrates with `@cyber/*` packages, such as `@cyber/aop` for protocol definitions [web/frontend/src/api.ts:17](), `@cyber/ui` for common UI elements, and `@cyber/viewer` for chat and timeline rendering [web/frontend/src/components/ChatPanel.tsx:33-49](). The `useChatSession` hook [web/frontend/src/hooks/useChatSession.ts:1-839]() manages the state and logic for chat sessions, including message handling, session lifecycle, and agent interactions.

For details, see [Frontend Components and Chat UI](#6.3).

---

