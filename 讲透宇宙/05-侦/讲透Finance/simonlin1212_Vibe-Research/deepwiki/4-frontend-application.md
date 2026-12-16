<!-- source: DeepWiki mcp.deepwiki.com · repo simonlin1212/Vibe-Research · page 4 Frontend Application · fetched 2026-11-12 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/package.json](frontend/package.json)
- [frontend/src/components/layout/Layout.tsx](frontend/src/components/layout/Layout.tsx)
- [frontend/src/pages/Notes.tsx](frontend/src/pages/Notes.tsx)
- [frontend/src/router.tsx](frontend/src/router.tsx)

</details>



The Vibe-Research frontend is a modern Single Page Application (SPA) built with **React 19** and **Vite**. It provides a high-performance, responsive interface for investment research, characterized by a "Glass Warm Orange" design system. The architecture emphasizes local-first state for user privacy (e.g., watchlists and notes) while providing seamless integration with the FastAPI backend for real-time market data and AI orchestration.

### System Architecture Overview

The frontend acts as the orchestration layer for the user's research workflow. It handles routing, real-time data polling for stock quotes, markdown rendering for AI responses, and local persistence of research artifacts.

Navigation and code-to-entity mapping:

| UI Concept | Code Entity | Responsibility |
|:---|:---|:---|
| **Router** | `router` [frontend/src/router.tsx:15-33]() | Centralized route definitions and layout wrapping. |
| **Main Layout** | `Layout` [frontend/src/components/layout/Layout.tsx:41-151]() | Sidebar navigation, dark mode toggle, and responsive container. |
| **Local Storage** | `storageGet` / `storageSet` [frontend/src/lib/storage.ts]() | Type-safe wrappers for persisting user preferences and data. |
| **API Client** | `api.ts` [frontend/src/lib/api.ts]() | Typed fetch wrappers and error handling for backend communication. |

### Layout and Navigation

The application uses a persistent sidebar layout defined in `Layout.tsx` [frontend/src/components/layout/Layout.tsx:41](). It features a collapsible navigation menu (`NAV` array) and a specialized "Sector Center" shortcut list (`SECTOR_LINKS`) for quick access to specific industry chains [frontend/src/components/layout/Layout.tsx:18-39]().

The layout also integrates the `useDarkMode` hook to manage the visual theme and displays the current `APP_VERSION` [frontend/src/components/layout/Layout.tsx:9-12]().

For details, see [Layout, Routing, and Navigation](#4.1).

### Core Research and Data Pages

The frontend provides specialized views for different stages of the research pipeline:
*   **Market Awareness**: `DailyReview.tsx` provides a bird's-eye view of market breadth and sentiment [frontend/src/router.tsx:20]().
*   **Information Filtering**: `Intel.tsx` manages the news radar and AI-distilled industry updates [frontend/src/router.tsx:21]().
*   **Deep Dive**: `StockData.tsx` and `SectorDetail.tsx` provide granular data for specific tickers or industries [frontend/src/router.tsx:23-25]().

For details, see [Core Research Pages](#4.2).

### Local Persistence Strategy

Vibe-Research follows a "Local-First" philosophy for sensitive research data. While market data comes from the backend, the following entities are stored exclusively in the user's browser via `localStorage`:
1.  **Watchlists**: Managed via `watchlist.ts` and displayed in `Watchlist.tsx` [frontend/src/router.tsx:27]().
2.  **Research Notes**: Managed via `lib/notes.ts` and displayed in `Notes.tsx` [frontend/src/pages/Notes.tsx:21]().
3.  **AI Configuration**: Provider keys and model selections are stored locally to ensure the backend remains stateless regarding user credentials [frontend/src/router.tsx:30]().

For details, see [Watchlist and Portfolio Pages](#4.3) and [AI Settings, Reports, and Notes Pages](#4.4).

### Design System and Componentry

The "Glass Warm Orange" design system is implemented using **Tailwind CSS**. It utilizes glassmorphism effects (e.g., `GlassCard`) and a specific semantic color palette for financial data:
*   **Success**: A-share "Red-Up" semantics [frontend/src/pages/Notes.tsx:15]().
*   **Danger**: A-share "Green-Down" semantics.
*   **Primary**: Warm Orange accents for interactive elements.

For details, see [UI Component Library and Design System](#4.5).

### Data Flow and State Management

The frontend utilizes **Zustand** for lightweight global state (where needed) and standard React hooks for local component state. Real-time data, such as portfolio P&L or stock quotes, is handled via polling hooks like `useLiveQuotes`, which normalizes Beijing timezones for trading hour detection.

```mermaid
graph TD
    subgraph "Frontend Application (React 19)"
        R["router.tsx"] --> L["Layout.tsx"]
        L --> P["Pages (DailyReview, StockData, etc.)"]
        P --> UC["UI Components (GlassCard, AskAiButton)"]
        P --> H["Hooks (useLiveQuotes, useDarkMode)"]
    end

    subgraph "State & Persistence"
        H --> LS[("Browser LocalStorage")]
        P --> LS
    end

    subgraph "Communication"
        P --> API["api.ts (REST)"]
        P --> AGENT["agents.ts (NDJSON Streams)"]
    end

    API --> B["FastAPI Backend"]
    AGENT --> B
```
Sources: [frontend/src/router.tsx:1-33](), [frontend/src/components/layout/Layout.tsx:18-39](), [frontend/src/pages/Notes.tsx:8-10]().

### Code Entity Mapping

The following diagram maps high-level frontend features to their primary implementation files.

```mermaid
graph LR
    subgraph "User Interface"
        "Navigation" --- L["Layout.tsx"]
        "Market View" --- DR["DailyReview.tsx"]
        "Stock Analysis" --- SD["StockData.tsx"]
        "AI Chat/Debate" --- DB["Debate.tsx"]
    end

    subgraph "Logic & Data"
        L --- DM["useDarkMode.ts"]
        DR --- API["api.ts"]
        SD --- W["watchlist.ts"]
        DB --- AS["agents.ts"]
        "Notes Storage" --- N["lib/notes.ts"]
    end
```
Sources: [frontend/src/router.tsx:1-33](), [frontend/src/components/layout/Layout.tsx:1-12](), [frontend/src/pages/Notes.tsx:1-10]().

### Child Pages
*   [Layout, Routing, and Navigation](#4.1) — Sidebar, dark mode, and route configuration.
*   [Core Research Pages](#4.2) — Daily review, intel radar, and sector center.
*   [Watchlist and Portfolio Pages](#4.3) — Local stock tracking and P&L calculation.
*   [AI Settings, Reports, and Notes Pages](#4.4) — LLM config and research artifact management.
*   [UI Component Library and Design System](#4.5) — Glassmorphism and Tailwind theme.
*   [Frontend Utilities and State Management](#4.6) — API client, storage wrappers, and stream parsers.

---

