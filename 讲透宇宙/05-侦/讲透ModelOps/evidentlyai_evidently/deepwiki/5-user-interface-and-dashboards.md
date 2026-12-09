<!-- source: DeepWiki mcp.deepwiki.com · repo evidentlyai/evidently · page 5 User Interface and Dashboards · fetched 2026-11-28 -->

# User Interface and Dashboards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evidently/legacy/ui/assets/index.html](src/evidently/legacy/ui/assets/index.html)
- [src/evidently/nbextension/static/index.js](src/evidently/nbextension/static/index.js)
- [src/evidently/ui/service/api/artifacts.py](src/evidently/ui/service/api/artifacts.py)
- [src/evidently/ui/service/api/datasets.py](src/evidently/ui/service/api/datasets.py)
- [src/evidently/ui/service/api/prompts.py](src/evidently/ui/service/api/prompts.py)
- [src/evidently/ui/service/app.py](src/evidently/ui/service/app.py)
- [src/evidently/ui/service/assets/index.html](src/evidently/ui/service/assets/index.html)
- [src/evidently/ui/service/local_service.py](src/evidently/ui/service/local_service.py)
- [ui/packages/evidently-ui-lib/src/routes-components/snapshots/index.tsx](ui/packages/evidently-ui-lib/src/routes-components/snapshots/index.tsx)
- [ui/packages/evidently-ui-lib/src/widgets/BigGraphWidgetContent.tsx](ui/packages/evidently-ui-lib/src/widgets/BigGraphWidgetContent.tsx)
- [ui/packages/evidently-ui-lib/src/widgets/RichDataWidget.tsx](ui/packages/evidently-ui-lib/src/widgets/RichDataWidget.tsx)
- [ui/service/tests/visual.spec.ts-snapshots.dvc](ui/service/tests/visual.spec.ts-snapshots.dvc)

</details>



This document covers Evidently's web-based monitoring interface and dashboard system, including the React frontend, storage backends, and API integration. The UI provides interactive visualization capabilities for monitoring ML model performance and data quality over time.

For information about the monitoring service and real-time data collection, see [Real-time Monitoring and Collection](#5.3). For details about project and workspace management concepts, see [Data Storage and Project Management](#5.2).

## Web-based Monitoring Interface

Evidently provides a comprehensive web-based interface for monitoring ML models and data quality. The interface is built as a single-page application using React and serves both interactive dashboards and individual report viewing capabilities.

```mermaid
graph TB
    subgraph "Frontend Application (evidently-ui-lib)"
        A["index.html"]
        B["React Router"]
        C["SnapshotsListTemplate"]
        D["BigGraphWidgetContent"]
    end
    
    subgraph "Backend Services (Litestar)"
        E["LocalServiceComponent"]
        F["projects_router"]
        G["artifacts_router"]
        H["prompts_router"]
    end
    
    subgraph "Data Layer"
        I["LocalStorageComponent"]
        J["DatasetManager"]
        K["ArtifactManager"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
    E --> F
    E --> G
    E --> H
    F --> I
    G --> K
    H --> K
    I --> J
    
    style E fill:#f9f
    style C fill:#9f9
    style I fill:#99f
```

**Frontend Entry Points and Structure**

The main application entry point is defined in the HTML template that loads the React application. The production build uses preloaded module scripts for optimized performance.

Sources: [src/evidently/ui/service/assets/index.html:1-30](), [src/evidently/legacy/ui/assets/index.html:1-25]()

The frontend architecture uses a dedicated UI library (`evidently-ui-lib`) that provides specialized components for different types of data visualization including plots, tables, and interactive dashboards.

## Dashboard System Architecture

The dashboard system consists of configurable panels that display various metrics and visualizations. Each dashboard is associated with a project and can contain multiple panel types including plots, counters, and rich data displays.

```mermaid
graph TD
    subgraph "Dashboard UI Components"
        A["SnapshotsListTemplate"]
        B["BigGraphWidgetContent"]
        C["RichDataWidget"]
    end
    
    subgraph "Visualization Libraries"
        D["Plotly (Plot component)"]
        E["MUI (Material UI)"]
        F["nivo (hack for vite)"]
    end
    
    subgraph "API Models"
        G["ReportModel"]
        H["MetadataModel"]
        I["AdditionalGraphInfo"]
    end
    
    A --> G
    A --> H
    B --> I
    B --> D
    C --> D
    C --> E
    
    style A fill:#f9f
    style B fill:#9f9
    style D fill:#99f
```

**Dashboard Component Implementation**

The UI utilizes a set of robust templates and widgets for rendering ML monitoring data. The `SnapshotsListTemplate` manages the display, filtering, and sorting of project snapshots (Reports and Test Suites).

Sources: [ui/packages/evidently-ui-lib/src/routes-components/snapshots/index.tsx:156-232]()

**Panel Configuration and Types**

Dashboard panels support multiple visualization types including:
- **Big Graph Widgets**: Large-scale visualizations using `BigGraphWidgetContent` with theme-aware Plotly templates.
- **Rich Data Widgets**: Complex displays combining headers, metrics tables, and embedded graphs using `RichDataWidget`.
- **Snapshot Lists**: Interactive tables with pagination, tag filtering, and metadata searching.

Sources: [ui/packages/evidently-ui-lib/src/widgets/BigGraphWidgetContent.tsx:11-48](), [ui/packages/evidently-ui-lib/src/widgets/RichDataWidget.tsx:24-121](), [ui/packages/evidently-ui-lib/src/routes-components/snapshots/index.tsx:188-224]()

## Storage and Data Management

The UI system supports multiple storage backends for persisting projects, snapshots, and dashboard configurations. The backend is built on the `Litestar` framework and follows a component-based architecture.

**Local Service Architecture**

The `LocalServiceComponent` coordinates the API routers and dependencies required for the web interface. It integrates security, storage, and telemetry components.

Sources: [src/evidently/ui/service/local_service.py:47-85](), [src/evidently/ui/service/local_service.py:145-153]()

**Core Managers**

The backend uses specialized managers to handle different data types:
- **DatasetManager**: Handles dataset uploads, updates, and pagination.
- **ArtifactManager**: Manages generic artifacts and versions, which are used as the foundation for prompt management.
- **SnapshotDatasetLinksManager**: Maintains relationships between snapshots and their associated datasets.

Sources: [src/evidently/ui/service/api/datasets.py:102-149](), [src/evidently/ui/service/api/artifacts.py:126-155](), [src/evidently/ui/service/api/prompts.py:104-112]()

## Frontend Components and Visualization

The UI system provides rich visualization capabilities through a component-based architecture built on React and Material-UI. Components support interactive features like tag filtering, metadata search, and theme switching.

**Interactive Features**

The snapshot management interface provides advanced interactivity:
- **Tag Filtering**: Users can filter snapshots by tags, with the state synchronized to the URL query string.
- **Metadata Search**: A text-based search that scans flattened metadata structures.
- **Pagination**: Efficient handling of large snapshot lists using `TablePaginationActions`.

Sources: [ui/packages/evidently-ui-lib/src/routes-components/snapshots/index.tsx:113-154](), [ui/packages/evidently-ui-lib/src/routes-components/snapshots/index.tsx:176-204]()

**Theming and Plotting**

Visualizations are responsive and support light/dark modes. The `BigGraphWidgetContent` and `RichDataWidget` both use a custom `Plot` component that applies `darkPlotlyLayoutTemplate` when the dark mode is active.

Sources: [ui/packages/evidently-ui-lib/src/widgets/BigGraphWidgetContent.tsx:12-28](), [ui/packages/evidently-ui-lib/src/widgets/RichDataWidget.tsx:30-43]()

## API Integration

The UI communicates with the backend through a REST API that provides endpoints for project management, snapshot access, and dataset operations.

**Core API Routers**

The `LocalServiceComponent` registers several key routers:
- **Projects API**: Created via `create_projects_api(guard)` for core project and dashboard operations.
- **Datasets API**: Provides endpoints for uploading (`/upload`), patching, and retrieving datasets.
- **Prompts & Artifacts API**: Manages LLM prompts and generic artifacts.

Sources: [src/evidently/ui/service/local_service.py:54-62](), [src/evidently/ui/service/api/datasets.py:102-192]()

**Application Bootstrapping**

The service is initialized via `create_app`, which builds the Litestar application using an `AppBuilder` and a `ConfigContext`.

Sources: [src/evidently/ui/service/app.py:17-23](), [src/evidently/ui/service/app.py:57-65]()

---

