<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/data-formulator · page 4 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/App.tsx](src/app/App.tsx)
- [src/app/utils.tsx](src/app/utils.tsx)
- [src/views/DataFormulator.tsx](src/views/DataFormulator.tsx)

</details>



This document provides an overview of Data Formulator's primary user interface components and their organization. It describes the component hierarchy, responsibilities, and how components integrate with the Redux state management system.

For detailed information about state management patterns, see [State Management](#3.4). For specific implementation details of individual component groups, refer to the child pages of this section.

---

## Component Architecture Overview

Data Formulator's frontend is organized as a React application with a hierarchical component structure. The application follows a modular design where each major UI area is encapsulated in a dedicated component with clear responsibilities.

**Component Architecture Diagram**

```mermaid
graph TB
    AppFC["AppFC<br/>Application Root"]
    AppBar["AppBar<br/>Navigation & Menus"]
    Router["RouterProvider<br/>react-router-dom"]
    
    About["About<br/>Landing Page"]
    DataFormulatorFC["DataFormulatorFC<br/>Main Workspace"]
    MessageSnackbar["MessageSnackbar<br/>Notifications"]
    
    DataThread["DataThread<br/>Lineage View"]
    VisualizationViewFC["VisualizationViewFC<br/>Chart Area"]
    FreeDataViewFC["FreeDataViewFC<br/>Table Display"]
    ReportView["ReportView<br/>Report Generation"]
    
    ConceptShelf["ConceptShelf<br/>Field Browser"]
    EncodingShelfCard["EncodingShelfCard<br/>Chart Config"]
    
    ModelSelectionButton["ModelSelectionButton<br/>LLM Selector"]
    UnifiedDataUploadDialog["UnifiedDataUploadDialog<br/>Data Import"]
    
    AppFC --> AppBar
    AppFC --> Router
    AppFC --> MessageSnackbar
    
    Router --> About
    Router --> DataFormulatorFC
    
    AppBar --> ModelSelectionButton
    
    DataFormulatorFC --> DataThread
    DataFormulatorFC --> VisualizationViewFC
    DataFormulatorFC --> FreeDataViewFC
    DataFormulatorFC --> ReportView
    DataFormulatorFC --> UnifiedDataUploadDialog
    
    DataThread --> ConceptShelf
    VisualizationViewFC --> EncodingShelfCard
```

**Sources:** [src/app/App.tsx:4-62](), [src/views/DataFormulator.tsx:99-347]()

---

## Application Root and Session Management

The `AppFC` component serves as the application entry point and manages global concerns including routing, session state, and the application shell. It handles workspace auto-naming via the `useWorkspaceAutoName` hook and manages identity migration for users moving between anonymous and authenticated states.

For details, see [Application Root and Session Management](#4.1).

**AppFC Responsibilities**

| Responsibility | Implementation | Key Code |
|----------------|----------------|----------|
| Application shell | Renders AppBar, router, and notification system | [src/app/App.tsx:533-895]() |
| Theme provider | Wraps app in Material-UI theme | [src/app/App.tsx:576-621](), [890-894]() |
| Routing setup | Configures routes for `/about` and `/app` | [src/app/App.tsx:848-862]() |
| Session initialization | Fetches available models and session ID on mount | [src/app/App.tsx:570-574]() |
| Workspace Naming | Auto-generates names based on content | [src/app/App.tsx:66]() |

**Sources:** [src/app/App.tsx:66-80](), [src/app/App.tsx:848-862](), [src/app/App.tsx:19]()

---

## Data Thread Visualization

The `DataThread` component visualizes the lineage of data transformations. It represents tables as nodes in a graph, showing how derived tables are created from source tables through AI-powered transformations or manual code.

For details, see [Data Thread Visualization](#4.2).

**Data Thread Responsibilities**

| Feature | Implementation | Key Code |
|---------|----------------|----------|
| Lineage Graph | Visualizes table relationships and derivation paths | [src/views/DataFormulator.tsx:46]() |
| Thread Layout | Manages column-based layout of nodes | [src/views/DataFormulator.tsx:47-53]() |
| Concept Management | Hosts the `ConceptShelf` for field browsing | [src/views/DataFormulator.tsx:210-215]() |

**Sources:** [src/views/DataFormulator.tsx:46-53](), [src/views/DataFormulator.tsx:210-215]()

---

## Encoding Shelf and Chart Configuration

The `EncodingShelfCard` and `EncodingBox` components allow users to map data fields to visual channels (x, y, color, etc.). This area supports natural language restyling and manages "staleness" detection when data changes but encodings remain from a previous state.

For details, see [Encoding Shelf and Chart Configuration](#4.3).

**Sources:** [src/views/DataFormulator.tsx:40](), [src/app/utils.tsx:61-62]()

---

## Visualization View

`VisualizationViewFC` is responsible for rendering the active chart using the **Flint** engine and **Vega-Lite**. It provides controls for chart magnification, uniform scaling, and handles the display rows cache to ensure smooth rendering of large datasets.

For details, see [Visualization View](#4.4).

**Sources:** [src/views/VisualizationView.tsx:1-100](), [src/app/utils.tsx:12]()

---

## Concept Shelf and Data Display

The `ConceptShelf` displays available fields from the focused table, while the `DataView` (often utilizing `SelectableDataGrid`) provides a tabular view of the data. These components support virtualization for performance and type inference for field categories.

For details, see [Concept Shelf and Data Display](#4.5).

**Sources:** [src/views/DataFormulator.tsx:210-215](), [src/app/App.tsx:84]()

---

## Data Loading Interfaces

Data Formulator provides a `UnifiedDataUploadDialog` that centralizes various data ingestion methods, including file uploads, database connections, and AI-powered extraction from unstructured text or images via the `DataLoadingChat`.

For details, see [Data Loading Interfaces](#4.6).

**Sources:** [src/views/UnifiedDataUploadDialog.tsx:1-100](), [src/app/utils.tsx:26-27]()

---

## Report View and Chartifact System

The `ReportView` component allows users to transition from data exploration to storytelling. It uses the `TiptapReportEditor` for rich-text editing and the "Chartifact" system to embed interactive visualizations directly into AI-generated or user-edited Markdown reports.

For details, see [Report View and Chartifact System](#4.7).

**Sources:** [src/views/ReportView.tsx:1-50](), [src/views/DataFormulator.tsx:61]()

---

## Component Lifecycle and Data Refresh

The workspace implements automatic data refresh mechanisms using custom hooks to keep visualizations and derivations synchronized with changing source data.

**Data Refresh Hooks**

| Hook | Purpose | Source |
|------|---------|--------|
| `useDataRefresh` | Manages global data refresh triggers | [src/views/DataFormulator.tsx:65]() |
| `useDerivedTableRefresh` | Monitors source tables and refreshes derived tables when data changes | [src/views/DataFormulator.tsx:65]() |

**Sources:** [src/views/DataFormulator.tsx:65](), [src/app/useDataRefresh.ts:1-50]()

---

## Drag-and-Drop Context

The workspace is wrapped in a `DndProvider` to enable drag-and-drop interactions for chart configuration and field manipulation.

**DnD Context Setup**

```mermaid
graph TB
    AppComponent["DataFormulatorFC"]
    DndProvider["DndProvider<br/>(HTML5Backend)"]
    
    Workspace["Workspace Layout"]
    
    DragSources["Drag Sources:<br/>• ConceptShelf fields<br/>• EncodingBox items"]
    
    DropTargets["Drop Targets:<br/>• Encoding channels<br/>• Chart areas"]
    
    AppComponent --> DndProvider
    DndProvider --> Workspace
    Workspace --> DragSources
    Workspace --> DropTargets
```

**Sources:** [src/views/DataFormulator.tsx:43-44](), [src/views/DataFormulator.tsx:315-346]()

---

