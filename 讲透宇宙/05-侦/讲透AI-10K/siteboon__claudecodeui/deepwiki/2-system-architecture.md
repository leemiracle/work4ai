<!-- source: DeepWiki mcp.deepwiki.com · repo siteboon/claudecodeui · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/01-websocket-transport.md](docs/architecture/01-websocket-transport.md)
- [server/modules/providers/tests/claude-runtime-hold.test.ts](server/modules/providers/tests/claude-runtime-hold.test.ts)
- [server/modules/providers/tests/provider-runtime-side-question.test.ts](server/modules/providers/tests/provider-runtime-side-question.test.ts)
- [server/modules/websocket/services/chat-websocket.service.ts](server/modules/websocket/services/chat-websocket.service.ts)
- [server/modules/websocket/tests/chat-stop-task.test.ts](server/modules/websocket/tests/chat-stop-task.test.ts)
- [server/shared/interfaces.ts](server/shared/interfaces.ts)
- [server/shared/types.ts](server/shared/types.ts)
- [src/modules/chat/hooks/useChatRealtimeHandlers.ts](src/modules/chat/hooks/useChatRealtimeHandlers.ts)
- [src/modules/chat/tests/backgroundTasksStrip.test.tsx](src/modules/chat/tests/backgroundTasksStrip.test.tsx)
- [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx](src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx)
- [src/modules/chat/transcript/BackgroundTasksStrip.tsx](src/modules/chat/transcript/BackgroundTasksStrip.tsx)
- [src/modules/project-workspace/hooks/useProjectsState.ts](src/modules/project-workspace/hooks/useProjectsState.ts)
- [src/shared/types.ts](src/shared/types.ts)

</details>



## Purpose and Scope

This page outlines how CloudCLI separates its frontend from its backend, routes chat through a shared session gateway, and adapts provider runtimes to common application interfaces. It is a high-level map; detailed transport, frontend, backend, and storage behavior is covered in the child pages. The frontend and backend share provider identifiers, while the backend provider contract groups runtime, models, auth, skills, sessions, and synchronization facets. [src/shared/types.ts:5-8]()[server/shared/interfaces.ts:84-105]()

For details, see [WebSocket Transport and Chat Gateway](#2.1), [Frontend Architecture](#2.2), [Backend Architecture](#2.3), and [Data Storage, Sessions Database and Discovery](#2.4).

Sources: [src/shared/types.ts:5-8](), [server/shared/interfaces.ts:84-105]()

---

## High-Level Architecture

The browser uses the shared WebSocket event stream for chat and other realtime updates, while backend services resolve session context and dispatch provider work. For chat sends, `resolveSendTarget` reads the session from `sessionsDb`; the provider is resolved from that database session rather than trusted from the client frame. [src/modules/project-workspace/hooks/useProjectsState.ts:14-20]()[server/modules/websocket/services/chat-websocket.service.ts:158-200]()

**Diagram: Client-to-provider path mapped to code entities**

```mermaid
flowchart LR
    subgraph Client["Client"]
        ProjectsState["useProjectsState"]
        RealtimeHandlers["useChatRealtimeHandlers"]
        SharedTypes["src/shared/types.ts"]
    end
    subgraph Backend["Backend"]
        ChatService["chat-websocket.service.ts"]
        ResolveTarget["resolveSendTarget"]
        SessionsDb["sessionsDb.getSessionById"]
        RuntimeGateway["ProviderRuntimeGateway"]
        ProviderContract["IProviderRuntime"]
    end
    ProjectsState -->|"subscribe"| RealtimeHandlers
    RealtimeHandlers -->|"ServerEvent"| SharedTypes
    ChatService --> ResolveTarget
    ResolveTarget --> SessionsDb
    ResolveTarget --> RuntimeGateway
    RuntimeGateway -->|"run"| ProviderContract
```

Sources: [src/modules/project-workspace/hooks/useProjectsState.ts:14-20](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:20-24](), [server/modules/websocket/services/chat-websocket.service.ts:76-99](), [server/modules/websocket/services/chat-websocket.service.ts:158-200](), [server/shared/interfaces.ts:30-44]()

---

## Communication Architecture

The chat gateway is the boundary between the WebSocket client and provider runtime dispatch. `handleChatConnection` is the entry point documented for the chat socket; the client-side `useChatRealtimeHandlers` reduces the unified, `kind`-based event stream into session state and tracks per-session sequence progress for catch-up. See [WebSocket Transport and Chat Gateway](#2.1) for frame vocabulary, authentication, reconnection, replay, and run lifecycle details. [docs/architecture/01-websocket-transport.md:11-23]()[docs/architecture/01-websocket-transport.md:64-81]()[src/modules/chat/hooks/useChatRealtimeHandlers.ts:60-68]()[src/modules/chat/hooks/useChatRealtimeHandlers.ts:126-133]()

Sources: [docs/architecture/01-websocket-transport.md:11-23](), [docs/architecture/01-websocket-transport.md:64-81](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:60-68](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:126-133]()

---

## Provider Adapter Pattern

Provider integrations implement shared contracts rather than requiring the gateway to encode each provider’s runtime behavior. `IProvider` groups a provider’s runtime, model catalog, MCP, auth, skills, sessions, and session synchronizer facets; `IProviderRuntime` defines run and abort operations, with optional capabilities such as steering, side questions, and background-task handling. [server/shared/interfaces.ts:30-81]()[server/shared/interfaces.ts:84-105]()

The frontend and backend both define the provider identifiers `claude`, `cursor`, `codex`, and `opencode`. The provider contract also includes session operations for normalizing provider messages and fetching history, forming a boundary between provider-native data and application-facing chat/session behavior. [src/shared/types.ts:5-8]()[server/shared/types.ts:62-70]()[server/shared/interfaces.ts:84-105]()

**Diagram: Provider concepts mapped to adapter contracts**

```mermaid
flowchart LR
    UserIntent["Run chat or inspect history"]
    Gateway["ProviderRuntimeGateway"]
    Runtime["IProviderRuntime"]
    Adapter["IProvider"]
    Sessions["IProviderSessions"]
    Models["IProviderModels"]
    Native["Provider SDK or CLI"]
    UserIntent --> Gateway
    Gateway -->|"run"| Runtime
    Runtime --> Adapter
    Adapter --> Sessions
    Adapter --> Models
    Runtime --> Native
```

Sources: [server/modules/websocket/services/chat-websocket.service.ts:76-99](), [server/shared/interfaces.ts:30-44](), [server/shared/interfaces.ts:84-105](), [server/shared/interfaces.ts:132-155]()

---

## Run Registry and Normalized Message Model

Chat execution is separated from the socket that initiated it: the architecture overview describes server-owned runs, while the chat service exposes a `ProviderRuntimeGateway` for dispatching runs and runtime actions. The websocket architecture identifies `chatRunRegistry` as the run-level component for sequencing and replay; consult [WebSocket Transport and Chat Gateway](#2.1) for its lifecycle and buffering details. [docs/architecture/01-websocket-transport.md:19-23]()[docs/architecture/01-websocket-transport.md:64-71]()[server/modules/websocket/services/chat-websocket.service.ts:76-99]()

Provider runtime and session contracts use `NormalizedMessage` as the application-facing message shape. The frontend realtime handler appends events to the session store and converts normalized messages for background-task state, keeping event handling keyed by the app session ID rather than branching on provider-specific session identifiers. [server/shared/interfaces.ts:1-10]()[src/modules/chat/hooks/useChatRealtimeHandlers.ts:4-10]()[src/modules/chat/hooks/useChatRealtimeHandlers.ts:60-68]()

Sources: [docs/architecture/01-websocket-transport.md:19-23](), [docs/architecture/01-websocket-transport.md:64-71](), [server/modules/websocket/services/chat-websocket.service.ts:76-99](), [server/shared/interfaces.ts:1-10](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:4-10](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:60-68]()

---

## Frontend and Backend Boundaries

The frontend’s `useProjectsState` consumes the shared event subscription and owns project/session sidebar state, while `useChatRealtimeHandlers` handles chat events and session processing state. On the backend, the chat service uses the session database and runtime gateway to resolve and dispatch chat work. [src/modules/project-workspace/hooks/useProjectsState.ts:14-20]()[src/modules/project-workspace/hooks/useProjectsState.ts:23-44]()[src/modules/chat/hooks/useChatRealtimeHandlers.ts:20-24]()[src/modules/chat/hooks/useChatRealtimeHandlers.ts:60-68]()[server/modules/websocket/services/chat-websocket.service.ts:6-15]()[server/modules/websocket/services/chat-websocket.service.ts:76-99]()

For the frontend module structure and shared UI contracts, see [Frontend Architecture](#2.2). For Express and backend module organization, see [Backend Architecture](#2.3). For session persistence, synchronization, and project discovery, see [Data Storage, Sessions Database and Discovery](#2.4).

Sources: [src/modules/project-workspace/hooks/useProjectsState.ts:14-20](), [src/modules/project-workspace/hooks/useProjectsState.ts:23-44](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:20-24](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:60-68](), [server/modules/websocket/services/chat-websocket.service.ts:6-15](), [server/modules/websocket/services/chat-websocket.service.ts:76-99]()

---

