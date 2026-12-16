<!-- source: DeepWiki mcp.deepwiki.com · repo FlowiseAI/Flowise · page 9 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/views/agentflowsv2/Canvas.jsx](packages/ui/src/views/agentflowsv2/Canvas.jsx)
- [packages/ui/src/views/agentflowsv2/MarketplaceCanvas.jsx](packages/ui/src/views/agentflowsv2/MarketplaceCanvas.jsx)
- [packages/ui/src/views/agentflowsv2/index.css](packages/ui/src/views/agentflowsv2/index.css)
- [packages/ui/src/views/canvas/ButtonEdge.jsx](packages/ui/src/views/canvas/ButtonEdge.jsx)
- [packages/ui/src/views/canvas/index.css](packages/ui/src/views/canvas/index.css)
- [packages/ui/src/views/canvas/index.jsx](packages/ui/src/views/canvas/index.jsx)
- [packages/ui/src/views/chatmessage/ChatMessage.jsx](packages/ui/src/views/chatmessage/ChatMessage.jsx)
- [packages/ui/src/views/marketplaces/MarketplaceCanvas.jsx](packages/ui/src/views/marketplaces/MarketplaceCanvas.jsx)

</details>



## Purpose and Scope

This wiki page provides a high-level overview of the React-based user interface components, visual canvas architectures, chat interaction loops, and embeddable packages within Flowise (`packages/ui`, `packages/agentflow`, and `@flowiseai/observe`). 

As a PARENT page, this section outlines the core UI subsystems and links to detailed child pages for granular technical specifications.

For detailed information, refer to the following child pages:
- [Chat Interface & Streaming](#9.1)
- [Canvas & Node Rendering](#9.2)
- [Theming System](#9.3)
- [Embeddable Agentflow Package](#9.4)
- [Observe Package (Runtime Observability SDK)](#9.5)

---

## Package Structure & Architecture

The Flowise frontend architecture is organized around a primary dashboard application and specialized embeddable modules:

| Package / Directory | Purpose |
|---------------------|---------|
| `packages/ui` | The main Flowise dashboard, canvas editor, and chat preview client [packages/ui/src/views/canvas/index.jsx:1-60]() |
| `packages/agentflow` | Embeddable React component package for workflow and agent graph visualization |
| `packages/observe` | Runtime observability SDK for execution tracking and Human-In-The-Loop (HITL) interactions |

Sources: [packages/ui/src/views/canvas/index.jsx:1-60]()

---

## Visual Canvas Architecture

Flowise leverages `reactflow` to render interactive graph canvases. It supports distinct execution paradigms: standard directed acyclic graph **Chatflows** and stateful **Agentflows** [packages/ui/src/views/canvas/index.jsx:58-60](), [packages/ui/src/views/agentflowsv2/Canvas.jsx:64-65](). Connections between nodes are managed via custom edge components like `ButtonEdge` [packages/ui/src/views/canvas/ButtonEdge.jsx:13-78]().

### Diagram: UI Component to Code Mapping
```mermaid
graph TD
    subgraph "Canvas Views [packages/ui/src/views]"
        CF_Canvas["Canvas (index.jsx)"]
        AF_Canvas["AgentflowCanvas (agentflowsv2/Canvas.jsx)"]
        MP_Canvas["MarketplaceCanvas (MarketplaceCanvas.jsx)"]
    end

    subgraph "Edge Components"
        BtnEdge["ButtonEdge (ButtonEdge.jsx)"]
    end

    CF_Canvas --> BtnEdge
    AF_Canvas --> BtnEdge
    MP_Canvas --> CF_Canvas
```
Sources: [packages/ui/src/views/canvas/index.jsx:58-60](), [packages/ui/src/views/agentflowsv2/Canvas.jsx:64-65](), [packages/ui/src/views/marketplaces/MarketplaceCanvas.jsx:21-23](), [packages/ui/src/views/canvas/ButtonEdge.jsx:13-78]()

---

## Chat Interface & Streaming

The chat interface provides real-time conversational interaction with configured workflows. 
- **Message Rendering & Cards**: Utilizes memoized markdown and rich cards (`AgentReasoningCard`, `StarterPromptsCard`) [packages/ui/src/views/chatmessage/ChatMessage.jsx:52-59]().
- **Streaming & SSE**: Implements `@microsoft/fetch-event-source` to process Server-Sent Events for token-by-token streaming updates [packages/ui/src/views/chatmessage/ChatMessage.jsx:7-8]().
- **Audio Handling**: Supports audio recording wrappers with MIME-type normalization for Speech-to-Text capabilities [packages/ui/src/views/chatmessage/ChatMessage.jsx:64-118]().

For deep technical details, see [Chat Interface & Streaming](#9.1).

Sources: [packages/ui/src/views/chatmessage/ChatMessage.jsx:1-118]()

---

## Canvas & Node Rendering

The canvas view manages node state, drag-and-drop wiring, and validation. 
- **Chatflows**: Uses `CanvasNode` mapped through `nodeTypes` [packages/ui/src/views/canvas/index.jsx:58-60]().
- **Agentflows**: Uses `AgentflowCanvas` with specialized iteration and agent node definitions [packages/ui/src/views/agentflowsv2/Canvas.jsx:64-65]().
- **State Management**: Integrates with Redux actions such as `SET_DIRTY` and `SET_CHATFLOW` to track unsaved edits [packages/ui/src/views/canvas/index.jsx:8-13]().

For deep technical details, see [Canvas & Node Rendering](#9.2).

Sources: [packages/ui/src/views/canvas/index.jsx:8-13](), [packages/ui/src/views/canvas/index.jsx:58-60](), [packages/ui/src/views/agentflowsv2/Canvas.jsx:64-65]()

---

## Theming System

Flowise provides customizable theme options supporting light and dark modes via Material-UI (`@mui/material`) theme configuration and CSS variables (e.g., `.dark-mode-controls`) [packages/ui/src/views/canvas/index.css:52-88]().

For deep technical details, see [Theming System](#9.3).

Sources: [packages/ui/src/views/canvas/index.css:52-88]()

---

## Embeddable Agentflow Package

The `@flowiseai/agentflow` package allows developers to embed agent builder canvases into external web applications with a modular domain-driven architecture, imperative ref APIs, and flow validation utilities.

For deep technical details, see [Embeddable Agentflow Package](#9.4).

---

## Observe Package (Runtime Observability SDK)

The `@flowiseai/observe` runtime SDK provides components like `ExecutionsViewer` and `ExecutionDetail` for monitoring graph state, execution trees, and managing Human-In-The-Loop (HITL) interactions.

For deep technical details, see [Observe Package (Runtime Observability SDK)](#9.5).

---

## System Integration

### Diagram: UI to Backend Interaction
```mermaid
graph LR
    subgraph "UI Layer [packages/ui]"
        NodesAPI["nodesApi.getAllNodes"]
        ChatflowAPI["chatflowsApi.getSpecificChatflow"]
    end

    subgraph "Server Layer [packages/server]"
        NodesPool["NodesPool.ts"]
        ChatflowService["ChatflowService.ts"]
    end

    NodesAPI -->|GET /api/v1/nodes| NodesPool
    ChatflowAPI -->|GET /api/v1/chatflows/:id| ChatflowService
```
Sources: [packages/ui/src/views/canvas/index.jsx:111-115]()

---

