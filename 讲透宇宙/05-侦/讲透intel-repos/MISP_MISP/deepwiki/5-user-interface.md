<!-- source: DeepWiki mcp.deepwiki.com · repo MISP/MISP · page 5 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [app/Console/Command/DashboardShell.php](app/Console/Command/DashboardShell.php)
- [app/Controller/AttributesController.php](app/Controller/AttributesController.php)
- [app/Controller/DashboardsController.php](app/Controller/DashboardsController.php)
- [app/Controller/EventsController.php](app/Controller/EventsController.php)
- [app/Controller/ServersController.php](app/Controller/ServersController.php)
- [app/Lib/Dashboard/AttributeGeoMapWidget.php](app/Lib/Dashboard/AttributeGeoMapWidget.php)
- [app/Lib/Dashboard/ThreatActorCountryMapWidget.php](app/Lib/Dashboard/ThreatActorCountryMapWidget.php)
- [app/Model/Dashboard.php](app/Model/Dashboard.php)
- [app/Model/Event.php](app/Model/Event.php)
- [app/Model/Server.php](app/Model/Server.php)
- [app/View/Attributes/index.ctp](app/View/Attributes/index.ctp)
- [app/View/Attributes/search.ctp](app/View/Attributes/search.ctp)
- [app/View/Dashboards/index.ctp](app/View/Dashboards/index.ctp)
- [app/View/Elements/dashboard/Widgets/FeedList.ctp](app/View/Elements/dashboard/Widgets/FeedList.ctp)
- [app/View/Elements/dashboard/Widgets/HealthList.ctp](app/View/Elements/dashboard/Widgets/HealthList.ctp)
- [app/View/Elements/dashboard/widget/wrapper.ctp](app/View/Elements/dashboard/widget/wrapper.ctp)
- [app/View/Elements/eventattribute.ctp](app/View/Elements/eventattribute.ctp)
- [app/View/Elements/healthElements/diagnostics.ctp](app/View/Elements/healthElements/diagnostics.ctp)
- [app/View/Events/index.ctp](app/View/Events/index.ctp)
- [app/View/Events/view.ctp](app/View/Events/view.ctp)
- [app/View/Themed/Overmind/Elements/dashboard/widget/wrapper.ctp](app/View/Themed/Overmind/Elements/dashboard/widget/wrapper.ctp)
- [app/files/scripts/selftest.php](app/files/scripts/selftest.php)
- [app/webroot/css/dashboard/dashboard.default.css](app/webroot/css/dashboard/dashboard.default.css)
- [app/webroot/css/main.css](app/webroot/css/main.css)
- [app/webroot/js/dashboard/board.module.mjs](app/webroot/js/dashboard/board.module.mjs)
- [app/webroot/js/dashboard/canonical/analysis_filter.mjs](app/webroot/js/dashboard/canonical/analysis_filter.mjs)
- [app/webroot/js/dashboard/canonical/galaxy_cluster_filter.mjs](app/webroot/js/dashboard/canonical/galaxy_cluster_filter.mjs)
- [app/webroot/js/dashboard/charts/charts.module.mjs](app/webroot/js/dashboard/charts/charts.module.mjs)
- [app/webroot/js/dashboard/config-io.module.mjs](app/webroot/js/dashboard/config-io.module.mjs)
- [app/webroot/js/dashboard/configure.module.mjs](app/webroot/js/dashboard/configure.module.mjs)
- [app/webroot/js/dashboard/gallery.module.mjs](app/webroot/js/dashboard/gallery.module.mjs)
- [app/webroot/js/dashboard/gallery/render-thumbs.mjs](app/webroot/js/dashboard/gallery/render-thumbs.mjs)
- [app/webroot/js/dashboard/refresh-indicator.module.mjs](app/webroot/js/dashboard/refresh-indicator.module.mjs)
- [app/webroot/js/dashboard/scheduler.module.mjs](app/webroot/js/dashboard/scheduler.module.mjs)
- [app/webroot/js/dashboard/toolbar.module.mjs](app/webroot/js/dashboard/toolbar.module.mjs)
- [app/webroot/js/misp.js](app/webroot/js/misp.js)
- [docs/dev/dashboard-design-decisions.md](docs/dev/dashboard-design-decisions.md)
- [docs/dev/dashboard-handoff.md](docs/dev/dashboard-handoff.md)
- [docs/dev/dashboard-prd.md](docs/dev/dashboard-prd.md)
- [docs/dev/dashboard-progress.md](docs/dev/dashboard-progress.md)

</details>



This page provides a high-level overview of MISP's web interface architecture, frontend frameworks, and UI patterns. MISP employs a traditional Model-View-Controller (MVC) approach using CakePHP, enhanced by a modular JavaScript layer for interactivity and real-time data visualization.

## UI Architecture

MISP uses server-side rendering for its primary views, supplemented by an extensive library of JavaScript components for dynamic interactions, inline editing, and complex data visualization.

### Frontend-to-Backend Mapping

The following diagram bridges the visual components to the underlying code entities responsible for rendering and logic.

```mermaid
flowchart TD
    subgraph "Client-Side (Browser)"
        MispJS["misp.js"]
        DashboardJS["board.module.mjs"]
        WorkflowJS["workflows-editor.js"]
        CSS["main.css / Overmind theme"]
    end
    
    subgraph "Server-Side (CakePHP)"
        EventsCtrl["EventsController.php"]
        AttrCtrl["AttributesCtrl.php"]
        DashCtrl["DashboardsController.php"]
        GenericView["single_view.ctp"]
        AssetLoader["assetLoader.php"]
    end

    MispJS -->|"AJAX Requests"| EventsCtrl
    MispJS -->|"AJAX Requests"| AttrCtrl
    DashboardJS -->|"Widget Data"| DashCtrl
    WorkflowJS -->|"Graph State"| EventsCtrl
    
    EventsCtrl -->|"Renders"| GenericView
    AssetLoader -->|"Injects JS/CSS"| GenericView
    CSS -->|"Styles"| GenericView
```

Sources:
- [app/webroot/js/misp.js:1-87]()
- [app/Controller/EventsController.php:10-30]()
- [app/View/Events/view.ctp:1-15]()
- [app/View/Elements/genericElements/assetLoader.ctp:1-5]()

## Core Interface Systems

The MISP interface is divided into several specialized subsystems, each handling a specific domain of threat intelligence analysis.

### 1. Event and Attribute Management
The primary workspace for analysts. It features a dense, table-based layout for managing Indicators of Compromise (IoCs), supporting inline editing and bulk operations.
*   **Key Files:** `app/View/Events/view.ctp`, `app/View/Elements/eventattribute.ctp`.
*   **For details, see [Event and Attribute Management UI](#5.1).**

### 2. Workflow Editor
A visual node-based interface for automating MISP logic. It uses the Drawflow library to allow users to construct execution graphs for triggers, logic, and actions.
*   **Key Files:** `app/webroot/js/workflow/workflows-editor.js`, `app/Model/Workflow.php`.
*   **For details, see [Workflow Editor UI](#5.2).**

### 3. Dashboard System (v2)
A highly customizable visualization engine using CSS Grid and ECharts. It allows users to build personal or organizational dashboards with auto-refreshing widgets.
*   **Key Files:** `app/webroot/js/dashboard/board.module.mjs`, `app/Controller/DashboardsController.php`.
*   **For details, see [Dashboard System](#5.3).**

### 4. Overmind Theme and Reusable Components
MISP utilizes a modern Bootstrap 5-based theme named "Overmind". It provides generic scaffolding for tables, forms, and single-view layouts to ensure UI consistency.
*   **Key Files:** `app/webroot/css/main.css`, `app/View/Themed/Overmind/`.
*   **For details, see [Overmind Theme and Generic UI Components](#5.4).**

## UI Interaction Patterns

### AJAX and Dynamic Loading
MISP minimizes full-page reloads by using the `xhr()` wrapper in `misp.js`. This function handles CSRF tokens, loading indicators, and standardized error reporting.

```mermaid
sequenceDiagram
    participant UI as Browser UI
    participant JS as misp.js (xhr function)
    participant Srv as PHP Controller
    
    UI->>JS: Trigger Action (e.g., deleteObject)
    JS->>UI: Show .loading spinner
    JS->>Srv: AJAX GET/POST (baseurl + path)
    Srv-->>JS: JSON/HTML Response
    JS->>UI: Hide .loading spinner
    JS->>UI: Update DOM / showMessage()
```

Sources:
- [app/webroot/js/misp.js:72-87]()
- [app/webroot/js/misp.js:89-92]()
- [app/webroot/js/misp.js:906-931]()

### Generic View Scaffolding
To maintain consistency, MISP uses a "SingleView" pattern where complex entities (Events, Organizations) are rendered using a standard field-mapping array passed to a generic element.

| Component | File Path | Purpose |
| :--- | :--- | :--- |
| **Asset Loader** | `app/View/Elements/genericElements/assetLoader.ctp` | Dynamically loads CSS/JS dependencies for a specific view. |
| **Single View** | `app/View/Elements/genericElements/SingleViews/single_view.ctp` | Renders a standard layout for individual record viewing. |
| **Index Table** | `app/View/Elements/genericElements/IndexTable/scaffold.ctp` | Provides the base for all searchable, paginated list views. |

Sources:
- [app/View/Events/view.ctp:2-5]()
- [app/View/Events/view.ctp:12-17]()
- [app/View/Events/index.ctp:64-86]()

## UI State and Persistence
User preferences, such as hidden columns in the event index or dashboard layouts, are persisted either in the session or the `user_settings` table.
*   `EventsController::ACCEPTED_FILTERING_NAMED_PARAMS` defines the allowed parameters for index views [app/Controller/EventsController.php:33-38]().
*   `DashboardsController` manages the persistence of widget positions and configurations [app/Controller/DashboardsController.php:12-45]().

Sources:
- [app/Controller/EventsController.php:33-38]()
- [app/Controller/DashboardsController.php:10-50]()

---

