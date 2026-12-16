<!-- source: DeepWiki mcp.deepwiki.com · repo Alpha-Dojo/DojoAgents · page 5 Dashboard: Frontend · fetched 2026-11-12 -->

# Dashboard: Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/dashboard/web/package-lock.json](dojoagents/dashboard/web/package-lock.json)
- [dojoagents/dashboard/web/package.json](dojoagents/dashboard/web/package.json)
- [dojoagents/dashboard/web/src/App.tsx](dojoagents/dashboard/web/src/App.tsx)
- [dojoagents/dashboard/web/src/components/ui/DojoButton.tsx](dojoagents/dashboard/web/src/components/ui/DojoButton.tsx)
- [dojoagents/dashboard/web/src/components/ui/DojoControls.css](dojoagents/dashboard/web/src/components/ui/DojoControls.css)
- [dojoagents/dashboard/web/src/components/ui/DojoInput.tsx](dojoagents/dashboard/web/src/components/ui/DojoInput.tsx)
- [dojoagents/dashboard/web/src/components/ui/DojoSelect.tsx](dojoagents/dashboard/web/src/components/ui/DojoSelect.tsx)
- [dojoagents/dashboard/web/src/components/ui/LoadingIndicator.css](dojoagents/dashboard/web/src/components/ui/LoadingIndicator.css)
- [dojoagents/dashboard/web/src/components/ui/index.ts](dojoagents/dashboard/web/src/components/ui/index.ts)
- [dojoagents/dashboard/web/src/i18n/messages/en.ts](dojoagents/dashboard/web/src/i18n/messages/en.ts)
- [dojoagents/dashboard/web/src/i18n/messages/zh.ts](dojoagents/dashboard/web/src/i18n/messages/zh.ts)
- [dojoagents/dashboard/web/vite.config.ts](dojoagents/dashboard/web/vite.config.ts)

</details>



The DojoAgents frontend is a high-performance React Single Page Application (SPA) named `alphadojo-web`. It serves as the primary interface for market analysis, portfolio management, and multi-agent interaction. Built with **Vite** and **TypeScript**, the dashboard provides a real-time, data-intensive environment that bridges the gap between financial data visualization and generative AI reasoning.

### Build Pipeline and Core Stack

The application utilizes a modern build pipeline designed for fast iteration and optimized delivery of heavy financial components.

*   **Build Tooling**: [Vite](https://vite.dev/) is used for the build pipeline, configured to handle complex chunking strategies for third-party vendors like Ant Design and Markdown parsers [dojoagents/dashboard/web/vite.config.ts:1-39]().
*   **Component System**: The UI is built on **Ant Design (antd)** [dojoagents/dashboard/web/package.json:12](), supplemented by a custom set of "Dojo" primitives for a consistent terminal-inspired financial aesthetic [dojoagents/dashboard/web/src/components/ui/DojoControls.css:1-335]().
*   **State Management**: Uses React Context for global state, including `AgentRunProvider` for streaming execution state [dojoagents/dashboard/web/src/agent/AgentRunContext.tsx]() and `AgentModelProvider` for LLM configuration [dojoagents/dashboard/web/src/agent/AgentModelContext.tsx]().
*   **Localization (i18n)**: A robust i18n architecture supports English and Chinese, with type-safe message trees [dojoagents/dashboard/web/src/i18n/messages/zh.ts:1-241](), [dojoagents/dashboard/web/src/i18n/messages/en.ts:1-180]().

### Application Architecture

The frontend follows a "Shell and Pane" architecture where the `App` component manages the global navigation and the persistent `DojoAgentPanel`.

#### Component Entry Space to Code Entity Space
The following diagram maps the visual areas of the dashboard to their implementing React components and routes.

```mermaid
graph TD
    subgraph "App Shell [App.tsx]"
        Header["Header.tsx"]
        MainContent["MainView (Switch)"]
        AgentSidebar["DojoAgentPanel.tsx"]
    end

    Header -->|onTabChange| MainContent
    MainContent -->|"tab: market"| MarketView["MarketView.tsx"]
    MainContent -->|"tab: sector"| SectorView["SectorView.tsx"]
    MainContent -->|"tab: entity"| EntityView["EntityView.tsx"]
    MainContent -->|"tab: folio"| FolioView["FolioView.tsx"]

    AgentSidebar -.->|AgentRunContext| MainContent
    AgentSidebar -.->|AgentModelContext| Header
```
Sources: [dojoagents/dashboard/web/src/App.tsx:24-132](), [dojoagents/dashboard/web/src/components/Header.tsx]()

### Main Application Views

The dashboard is organized into four primary views, each accessible via the main navigation header [dojoagents/dashboard/web/src/App.tsx:33-61]().

| View | Purpose | Code Entity |
| :--- | :--- | :--- |
| **Market** | High-level overview of global market health and indices. | `MarketView` |
| **Sector** | Taxonomy-based discovery of industry trends and movers. | `SectorView` |
| **Entity** | Deep-dive analysis of specific tickers (K-lines, financials). | `EntityView` |
| **Folio** | Portfolio tracking, risk analysis, and order execution. | `FolioView` |

For details on the specific data visualizations and financial logic within these views, see [Financial Views (Market, Sector, Entity, Folio)](#5.2).

### UI Component System

DojoAgents uses a custom set of UI primitives defined in `src/components/ui`. These components wrap standard HTML elements with the "Dojo" design system, supporting multiple sizes (`xs`, `sm`, `md`) and variants (`primary`, `secondary`, `error`).

*   **DojoButton**: Standardized button with loading and icon states [dojoagents/dashboard/web/src/components/ui/DojoButton.tsx:16-40]().
*   **DojoInput**: Form input with integrated labels and consistent focus styling [dojoagents/dashboard/web/src/components/ui/DojoInput.tsx:14-41]().
*   **DojoSelect**: Custom styled dropdowns with chevron icons [dojoagents/dashboard/web/src/components/ui/DojoSelect.tsx:22-83]().
*   **LoadingIndicator**: Orbit-based spinner used for both inline and full-page loading states [dojoagents/dashboard/web/src/components/ui/LoadingIndicator.css:1-106]().

### Agent Integration

The `DojoAgentPanel` is a persistent sidebar (or maximized overlay) that allows users to interact with the AI. It is decoupled from the main views but can interact with them through the `AgentRunContext`.

#### Natural Language to Protocol Mapping
This diagram illustrates how the frontend translates Agent responses into visual components using the internal protocol.

```mermaid
graph LR
    subgraph "Natural Language Space"
        LLM_OUT["LLM Markdown Response"]
    end

    subgraph "Code Entity Space"
        BLOCK_EXT["VIZ_DATA Extraction"]
        VIZ_PROTO["DASHBOARD_VIZ_PROTOCOL"]
        COMP_MAP["AgentVizPanel.tsx"]
    end

    LLM_OUT -->|Regex Match| BLOCK_EXT
    BLOCK_EXT -->|JSON Parse| VIZ_PROTO
    VIZ_PROTO -->|type: price_kline| COMP_MAP
    VIZ_PROTO -->|type: hbar_rank| COMP_MAP
```
Sources: [dojoagents/dashboard/web/src/components/DojoAgent/AgentVizPanel.tsx](), [dojoagents/dashboard/web/src/i18n/messages/en.ts:201-241]()

### Child Pages

*   [DojoAgent Panel](#5.1): Detailed breakdown of the chat interface, session persistence, and streaming state machine.
*   [Financial Views (Market, Sector, Entity, Folio)](#5.2): Deep dive into the four core dashboard views and their associated data fetching logic.
*   [Agent Visualization Protocol](#5.3): Technical specification of the `VIZ_DATA` format and how the agent renders complex charts directly in the chat.

Sources: [dojoagents/dashboard/web/src/App.tsx:1-132](), [dojoagents/dashboard/web/package.json:1-26](), [dojoagents/dashboard/web/vite.config.ts:1-40](), [dojoagents/dashboard/web/src/components/ui/index.ts:1-15]()

---

