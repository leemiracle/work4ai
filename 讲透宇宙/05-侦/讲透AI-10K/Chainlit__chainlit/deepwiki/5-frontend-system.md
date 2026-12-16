<!-- source: DeepWiki mcp.deepwiki.com · repo Chainlit/chainlit · page 5 Frontend System · fetched 2026-11-19 -->

# Frontend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/chat/MessageComposer/Attachments.tsx](frontend/src/components/chat/MessageComposer/Attachments.tsx)
- [frontend/src/components/chat/ScrollContainer.tsx](frontend/src/components/chat/ScrollContainer.tsx)
- [frontend/src/components/chat/index.tsx](frontend/src/components/chat/index.tsx)
- [frontend/src/state/chat.ts](frontend/src/state/chat.ts)
- [libs/copilot/src/chat/body.tsx](libs/copilot/src/chat/body.tsx)

</details>



## Purpose and Scope

This page documents the architecture and components of Chainlit's frontend system, which provides the user interface for conversational AI applications. The frontend is built as a React/TypeScript monorepo consisting of three main packages: the core chat application (`@chainlit/app`), a reusable WebSocket client library (`@chainlit/react-client`), and an embeddable widget (`@chainlit/copilot`) [frontend/package.json:14](), [libs/copilot/package.json:16-17](), [package.json:46]().

For detailed information on specific subsystems, see:
- WebSocket client implementation and hooks: [React Client Library](#5.1)
- User input handling and file attachments: [Message Composition](#5.2)
- Slash commands and command palette: [Command System](#5.3)
- State management with Recoil: [State Management](#5.4)
- Message rendering and streaming: [Message Display](#5.5)
- Embeddable chat widget: [Copilot Widget](#5.6)
- Bidirectional audio streaming: [Audio System](#5.7)
- Model and approach selection: [Modes System](#5.8)
- Chat settings and input widgets: [Chat Settings and Input Widgets](#5.9)
- Navigation, threads UI, and starters: [Navigation, Threads UI and Starters](#5.10)

Sources: [frontend/package.json:14](), [libs/copilot/package.json:16-17](), [package.json:46]()

## Monorepo Structure

The frontend is organized as a pnpm workspace with three packages that share dependencies and enable code reuse.

```mermaid
graph TB
    subgraph "pnpm-Workspace"
        ReactClient["@chainlit/react-client<br/>libs/react-client/"]
        App["@chainlit/app<br/>frontend/"]
        Copilot["@chainlit/copilot<br/>libs/copilot/"]
    end
    
    subgraph "Python-Backend"
        FastAPI["FastAPI-Server<br/>FastAPI()"]
    end
    
    ReactClient -->|"workspace-dependency"| App
    ReactClient -->|"workspace-dependency"| Copilot
    App -->|"Vite-build-dist/"| FastAPI
    Copilot -->|"Vite-build-dist/"| FastAPI
```

Sources: [frontend/package.json:14](), [libs/copilot/package.json:16-17](), [package.json:46]()

### Package Roles

| Package | Purpose | Published | Main Exports |
|---------|---------|-----------|--------------|
| `@chainlit/react-client` | WebSocket client, state management hooks, API utilities | Yes (npm) | `useChatSession`, `useChatInteract`, `useChatData` |
| `@chainlit/app` | Full-featured chat UI with all components | No (private) | React application entry point |
| `@chainlit/copilot` | Lightweight embeddable widget using Shadow DOM | No (private) | Widget bundle for embedding |

Sources: [libs/react-client/package.json:1-4](), [frontend/package.json:2-3](), [libs/copilot/package.json:2-3]()

## Technology Stack

### Core Dependencies

The frontend uses modern React tooling and libraries:

```mermaid
graph LR
    subgraph "Build-Development"
        Vite["Vite<br/>vite.config.ts"]
        TypeScript["TypeScript<br/>tsconfig.json"]
        pnpm["pnpm<br/>pnpm-workspace.yaml"]
    end
    
    subgraph "UI-Framework"
        React["React<br/>react"]
        RadixUI["Radix-UI<br/>@radix-ui/react-*"]
        Tailwind["Tailwind-CSS<br/>tailwindcss"]
    end
    
    subgraph "State-Data"
        Recoil["Recoil<br/>recoil"]
        SWR["SWR<br/>swr"]
        SocketIO["socket.io-client<br/>socket.io-client"]
    end
```

Sources: [frontend/package.json:47,64,100](), [libs/react-client/package.json:56](), [package.json:46]()

### Key Library Choices

- **Recoil**: Chosen for fine-grained reactivity and atom-based state management [frontend/package.json:64]().
- **Socket.IO Client**: Provides reliable WebSocket communication with automatic reconnection [libs/react-client/package.json:56]().
- **SWR**: Implements stale-while-revalidate pattern for HTTP API calls like project translations [frontend/src/AppWrapper.tsx:25]().
- **Radix UI**: Unstyled, accessible component primitives for dialogs and popovers [frontend/package.json:16-35]().

Sources: [frontend/package.json:16-35](), [frontend/package.json:64](), [frontend/src/AppWrapper.tsx:25](), [libs/react-client/package.json:56]()

## Application Architecture

### Entry Point and Initialization

The `Chat` component (`[frontend/src/components/chat/index.tsx]()` and `[libs/copilot/src/chat/body.tsx]()`) handles initial connection, file upload specifications, and container rendering. It integrates hooks like `useChatData`, `useChatInteract`, and `useConfig` to manage session state and file attachments via `attachmentsState` [frontend/src/components/chat/index.tsx:32-66](), [libs/copilot/src/chat/body.tsx:26-43](), [frontend/src/state/chat.ts:18-21]().

```mermaid
graph TD
    subgraph "Chat Initialization & File Handling [frontend/src/components/chat/index.tsx]"
        Chat["Chat() component"] --> UseConfig["useConfig()"]
        Chat --> UseChatData["useChatData()"]
        Chat --> UseChatInteract["useChatInteract()"]
        Chat --> UseUpload["useUpload()"]
        UseUpload --> OnFileUpload["onFileUpload()<br/>Creates IAttachment[]"]
        OnFileUpload --> SetAttachments["setAttachments()<br/>recoil: attachmentsState"]
    end
```

Sources: [frontend/src/components/chat/index.tsx:32-158](), [frontend/src/state/chat.ts:18-21](), [libs/copilot/src/chat/body.tsx:26-125]()

### State Management & Components Overview

Chainlit uses Recoil atoms such as `attachmentsState` and `persistentCommandState` to manage UI and interaction state across components (`[frontend/src/state/chat.ts:18-26]()`). The layout relies heavily on container components like `ScrollContainer` (`[frontend/src/components/chat/ScrollContainer.tsx:23-29]()`) which manages automatic scrolling, spacer sizing for messages, and user scroll position tracking.

For specific subsystem details, consult the following child pages:
- **React Client Library**: See [React Client Library](#5.1).
- **Message Composition**: See [Message Composition](#5.2).
- **Command System**: See [Command System](#5.3).
- **State Management**: See [State Management](#5.4).
- **Message Display**: See [Message Display](#5.5).
- **Copilot Widget**: See [Copilot Widget](#5.6).
- **Audio System**: See [Audio System](#5.7).
- **Modes System**: See [Modes System](#5.8).
- **Chat Settings and Input Widgets**: See [Chat Settings and Input Widgets](#5.9).
- **Navigation, Threads UI and Starters**: See [Navigation, Threads UI and Starters](#5.10).

Sources: [frontend/src/components/chat/ScrollContainer.tsx:23-29](), [frontend/src/state/chat.ts:18-26]()

---

