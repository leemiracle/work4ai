<!-- source: DeepWiki mcp.deepwiki.com · repo virattt/ai-hedge-fund · page 5 Frontend Application · fetched 2026-11-19 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/frontend/src/App.tsx](app/frontend/src/App.tsx)
- [app/frontend/src/components/Flow.tsx](app/frontend/src/components/Flow.tsx)
- [app/frontend/src/components/Layout.tsx](app/frontend/src/components/Layout.tsx)
- [app/frontend/src/components/custom-controls.tsx](app/frontend/src/components/custom-controls.tsx)
- [app/frontend/src/components/ui/sonner.tsx](app/frontend/src/components/ui/sonner.tsx)
- [app/frontend/src/components/ui/table.tsx](app/frontend/src/components/ui/table.tsx)
- [app/frontend/src/data/multi-node-mappings.ts](app/frontend/src/data/multi-node-mappings.ts)
- [app/frontend/src/data/node-mappings.ts](app/frontend/src/data/node-mappings.ts)
- [app/frontend/src/data/sidebar-components.ts](app/frontend/src/data/sidebar-components.ts)
- [app/frontend/src/edges/index.ts](app/frontend/src/edges/index.ts)
- [app/frontend/src/index.css](app/frontend/src/index.css)
- [app/frontend/src/nodes/components/portfolio-manager-node.tsx](app/frontend/src/nodes/components/portfolio-manager-node.tsx)
- [app/frontend/src/nodes/index.ts](app/frontend/src/nodes/index.ts)
- [app/frontend/src/nodes/types.ts](app/frontend/src/nodes/types.ts)

</details>



## Overview

The frontend application is a React/TypeScript single-page application (SPA) that provides a visual flow editor for composing and executing multi-agent investment analysis workflows. Built on React Flow, it enables users to drag-and-drop agent nodes onto a canvas, connect them to form analysis pipelines, and monitor execution in real-time via Server-Sent Events (SSE).

The frontend is organized into six major subsystems, each documented in detail in subsequent pages:

- **[Visual Flow Editor](#5.1)**: React Flow canvas with auto-save, undo/redo, and keyboard shortcuts.
- **[Node System & Components](#5.2)**: Type-safe node components, dynamic agent loading, and multi-node templates (Swarms).
- **[Application Layout & Navigation](#5.3)**: VSCode-style layout with collapsible panels and tab management.
- **[State Management](#5.4)**: Context providers for flow isolation and persistence strategies.
- **[Real-Time Updates](#5.5)**: SSE streaming for live execution progress.
- **[Settings & Configuration](#5.6)**: API key management and model selection interfaces.

This page provides a high-level architectural overview of how these subsystems integrate to form the complete application.

Sources: [app/frontend/src/components/Flow.tsx:1-313](), [app/frontend/src/components/Layout.tsx:1-201]()

---

## Node System Architecture

The frontend implements a type-safe node system where each node type represents a distinct component in the investment analysis workflow. Nodes are created from a sidebar library, placed on a canvas, and connected to form execution graphs.

### Node Type Registry

The system defines core node types registered in the `nodeTypes` object [app/frontend/src/nodes/index.ts:52-59]().

| Node Type | Component | Purpose |
|-----------|-----------|---------|
| `agent-node` | `AgentNode` | Analysis agents (Buffett, Munger, etc.) |
| `portfolio-start-node` | `PortfolioStartNode` | Portfolio input with tickers and positions |
| `stock-analyzer-node` | `StockAnalyzerNode` | Individual stock analysis input |
| `portfolio-manager-node` | `PortfolioManagerNode` | Final decision aggregator and model selector |
| `investment-report-node` | `InvestmentReportNode` | Visual report output node |
| `json-output-node` | `JsonOutputNode` | Raw data output node |

**Node Type Hierarchy**

```mermaid
graph TB
    subgraph "Node Registry [nodes/index.ts]"
        nodeTypes["nodeTypes object"]
    end
    
    subgraph "React Components"
        AgentNode["AgentNode"]
        PortfolioStartNode["PortfolioStartNode"]
        StockAnalyzerNode["StockAnalyzerNode"]
        PortfolioManagerNode["PortfolioManagerNode"]
    end
    
    subgraph "TypeScript Types [nodes/types.ts]"
        AppNode["AppNode (Union Type)"]
        NodeData["Node Data Interface<br/>{name, description, status}"]
    end
    
    nodeTypes --> AgentNode
    nodeTypes --> PortfolioStartNode
    nodeTypes --> StockAnalyzerNode
    nodeTypes --> PortfolioManagerNode
    
    AgentNode --> AppNode
    PortfolioStartNode --> AppNode
    StockAnalyzerNode --> AppNode
    PortfolioManagerNode --> AppNode
    
    AppNode --> NodeData
```

Sources: [app/frontend/src/nodes/index.ts:52-59](), [app/frontend/src/nodes/types.ts:1-13]()

### Node Creation and Mapping

The `node-mappings.ts` module provides a factory system for creating nodes. It maintains a `nodeTypeDefinitionsCache` [app/frontend/src/data/node-mappings.ts:10]() to store `NodeTypeDefinition` objects, which contain `createNode` functions.

Each created node receives a unique ID composed of a base key and a 6-character random suffix generated by `generateUniqueIdSuffix()` [app/frontend/src/data/node-mappings.ts:13-21](). For example, a Buffett node might be `warren_buffett_abc123`.

**Agent Node Generation**

Agent nodes are generated dynamically by fetching the agent configuration from the backend via `getAgents()` [app/frontend/src/data/node-mappings.ts:90](). This allows the UI to automatically support new agents added to the backend `ANALYST_CONFIG`.

Sources: [app/frontend/src/data/node-mappings.ts:1-140]()

---

## Component Library and Sidebar

The sidebar provides a categorized library of components organized into four groups: Start Nodes, Analysts, Swarms, and End Nodes.

### Sidebar Component Groups

**Sidebar Data Flow**

```mermaid
graph LR
    subgraph "Data Source"
        getAgents["getAgents()<br/>(Backend API)"]
    end
    
    subgraph "Sidebar Logic [sidebar-components.ts]"
        getComponentGroups["getComponentGroups()"]
    end
    
    subgraph "UI Categories"
        StartNodes["Start Nodes<br/>(Inputs)"]
        Analysts["Analysts<br/>(AI Agents)"]
        Swarms["Swarms<br/>(Templates)"]
        EndNodes["End Nodes<br/>(Portfolio Manager)"]
    end
    
    getAgents --> getComponentGroups
    getComponentGroups --> StartNodes
    getComponentGroups --> Analysts
    getComponentGroups --> Swarms
    getComponentGroups --> EndNodes
```

Sources: [app/frontend/src/data/sidebar-components.ts:31-74]()

### Multi-Node Templates (Swarms)

Swarms are pre-configured templates defined in `multi-node-mappings.ts` [app/frontend/src/data/multi-node-mappings.ts:14-73](). They allow users to instantiate multiple connected nodes in one action.

| Swarm Name | Primary Nodes |
|------------|---------------|
| **Value Investors** | Graham, Munger, Buffett |
| **Data Wizards** | Technical, Fundamentals, Sentiment, Valuation |
| **Market Mavericks** | Burry, Ackman, Druckenmiller |

Sources: [app/frontend/src/data/multi-node-mappings.ts:1-81]()

---

## Visual Flow Editor

The `Flow` component [app/frontend/src/components/Flow.tsx]() is the heart of the visual editor. It integrates React Flow with the application's persistence and history systems.

### Key Editor Features

- **Auto-Save**: A debounced (1 second) save mechanism [app/frontend/src/components/Flow.tsx:71-88]() that triggers on node/edge changes [app/frontend/src/components/Flow.tsx:92-120]().
- **Undo/Redo**: Managed via `useFlowHistory` [app/frontend/src/components/Flow.tsx:55](), providing a snapshot-based history stack for each flow.
- **Keyboard Shortcuts**: Supports `Cmd+S` for manual save, `Cmd+Z` for undo, and `Cmd+Shift+Z` for redo [app/frontend/src/components/Flow.tsx:198-230]().
- **Theme Integration**: Automatically switches React Flow's `colorMode` between `light` and `dark` based on the system theme [app/frontend/src/components/Flow.tsx:35-38]().

For details, see [Visual Flow Editor](#5.1).

Sources: [app/frontend/src/components/Flow.tsx:1-313]()

---

## Layout Architecture

The `Layout` component [app/frontend/src/components/Layout.tsx]() implements a multi-panel workspace. It uses absolute positioning and a dynamic width calculation system to manage collapsible sidebars.

### Dynamic Panel Management

The layout tracks the width of the `LeftSidebar` and `RightSidebar` to adjust the central `main` content area [app/frontend/src/components/Layout.tsx:34-36]().

**Layout Positioning Logic**

```mermaid
graph TD
    subgraph "Layout State [Layout.tsx]"
        LSW["leftSidebarWidth"]
        RSW["rightSidebarWidth"]
        BPH["bottomPanelHeight"]
    end
    
    subgraph "Positioning [getMainContentStyle]"
        MainLeft["Left: LSW or 0"]
        MainRight["Right: RSW or 0"]
        MainBottom["Bottom: BPH or 0"]
    end
    
    LSW --> MainLeft
    RSW --> MainRight
    BPH --> MainBottom
```

Sources: [app/frontend/src/components/Layout.tsx:65-101]()

Sidebar states (collapsed/expanded) are persisted across sessions using the `SidebarStorageService` [app/frontend/src/components/Layout.tsx:56-62]().

For details, see [Application Layout & Navigation](#5.3).

---

## State & Real-Time Updates

The frontend uses a tiered state management approach:

1.  **Flow Isolation**: `FlowProvider` within `Layout` ensures that different tabs (flows) do not leak state into each other via `FlowContext` [app/frontend/src/components/Layout.tsx:191-197]().
2.  **Node State**: `NodeContext` tracks the execution status, messages, and model selections for individual nodes. For example, `PortfolioManagerNode` updates the context when a user selects a specific LLM using `setAgentModel` [app/frontend/src/nodes/components/portfolio-manager-node.tsx:77-83]().
3.  **Real-Time Streaming**: The system connects to the backend via SSE. As the backend executes the LangGraph workflow, updates are pushed to the UI, updating node statuses like `IN_PROGRESS` or `IDLE` [app/frontend/src/nodes/components/portfolio-manager-node.tsx:37-38]().

For details, see [State Management](#5.4) and [Real-Time Updates](#5.5).

Sources: [app/frontend/src/nodes/components/portfolio-manager-node.tsx:25-38](), [app/frontend/src/components/Layout.tsx:187-200]()

---

