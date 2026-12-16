<!-- source: DeepWiki mcp.deepwiki.com · repo skypilot-org/skypilot · page 7 Web Dashboard · fetched 2026-11-19 -->

# Web Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sky/dashboard/.eslintrc.json](sky/dashboard/.eslintrc.json)
- [sky/dashboard/package-lock.json](sky/dashboard/package-lock.json)
- [sky/dashboard/package.json](sky/dashboard/package.json)
- [sky/dashboard/src/components/clusters.jsx](sky/dashboard/src/components/clusters.jsx)
- [sky/dashboard/src/components/elements/icons.jsx](sky/dashboard/src/components/elements/icons.jsx)
- [sky/dashboard/src/components/elements/sidebar.jsx](sky/dashboard/src/components/elements/sidebar.jsx)
- [sky/dashboard/src/components/infra.jsx](sky/dashboard/src/components/infra.jsx)
- [sky/dashboard/src/components/jobs.jsx](sky/dashboard/src/components/jobs.jsx)
- [sky/dashboard/src/components/users.jsx](sky/dashboard/src/components/users.jsx)
- [sky/dashboard/src/components/utils.jsx](sky/dashboard/src/components/utils.jsx)
- [sky/dashboard/src/components/workspaces.jsx](sky/dashboard/src/components/workspaces.jsx)
- [sky/dashboard/src/data/connectors/clusters.jsx](sky/dashboard/src/data/connectors/clusters.jsx)
- [sky/dashboard/src/data/connectors/infra.jsx](sky/dashboard/src/data/connectors/infra.jsx)
- [sky/dashboard/src/data/connectors/jobs.jsx](sky/dashboard/src/data/connectors/jobs.jsx)
- [sky/dashboard/src/data/connectors/users.js](sky/dashboard/src/data/connectors/users.js)
- [sky/dashboard/src/data/connectors/workspaces.jsx](sky/dashboard/src/data/connectors/workspaces.jsx)
- [sky/dashboard/src/hooks/useTour.js](sky/dashboard/src/hooks/useTour.js)
- [sky/dashboard/src/lib/README.md](sky/dashboard/src/lib/README.md)
- [sky/dashboard/src/lib/cache-preloader.js](sky/dashboard/src/lib/cache-preloader.js)
- [sky/dashboard/src/lib/cache.js](sky/dashboard/src/lib/cache.js)
- [sky/dashboard/src/lib/cache.test.js](sky/dashboard/src/lib/cache.test.js)
- [sky/dashboard/src/lib/jobs-cache-manager.js](sky/dashboard/src/lib/jobs-cache-manager.js)
- [sky/dashboard/src/pages/_app.js](sky/dashboard/src/pages/_app.js)
- [sky/dashboard/src/pages/clusters/[cluster].js](sky/dashboard/src/pages/clusters/[cluster].js)
- [sky/dashboard/src/pages/clusters/[cluster]/[job].js](sky/dashboard/src/pages/clusters/[cluster]/[job].js)
- [sky/dashboard/src/pages/jobs/[job].js](sky/dashboard/src/pages/jobs/[job].js)
- [sky/dashboard/src/plugins/PluginProvider.jsx](sky/dashboard/src/plugins/PluginProvider.jsx)
- [sky/dashboard/src/utils/csp.js](sky/dashboard/src/utils/csp.js)
- [sky/jobs/server/utils.py](sky/jobs/server/utils.py)
- [sky/server/csp_utils.py](sky/server/csp_utils.py)
- [sky/server/html/authorize_page.html](sky/server/html/authorize_page.html)
- [tests/unit_tests/test_sky/server/test_csp_utils.py](tests/unit_tests/test_sky/server/test_csp_utils.py)

</details>



The Web Dashboard is a React-based web application that provides a graphical interface for monitoring and managing SkyPilot resources. It displays information about clusters, managed jobs, infrastructure (Kubernetes contexts, SSH node pools, Slurm clusters), workspaces, users, and storage volumes. The dashboard communicates with the SkyPilot API Server via REST endpoints and implements advanced caching and progressive loading strategies to optimize performance.

For information about the API Server backend that serves data to the dashboard, see [API Server](#6). For details about authentication mechanisms, see [Authentication and Authorization](#6.3).

---

## Architecture and Component Structure

The dashboard follows a layered architecture with React components organized by functionality, data connectors for API communication, and a sophisticated caching system for performance optimization.

### Component Organization

```mermaid
graph TB
    subgraph "Pages (Next.js Routing)"
        IndexPage["pages/index.js<br/>Dashboard Home"]
        ClustersPage["pages/clusters/index.js<br/>Clusters List"]
        JobsPage["pages/jobs/index.js<br/>Jobs List"]
        InfraPage["pages/infra/index.js<br/>Infrastructure View"]
        UsersPage["pages/users/index.js<br/>Users Management"]
        WorkspacesPage["pages/workspaces/index.js<br/>Workspaces View"]
        ClusterDetailPage["pages/clusters/[cluster].js<br/>Cluster Details"]
        JobDetailPage["pages/jobs/[job].js<br/>Job Details"]
    end
    
    subgraph "View Components"
        ClustersComp["components/clusters.jsx<br/>Clusters Component"]
        JobsComp["components/jobs.jsx<br/>ManagedJobs Component"]
        InfraComp["components/infra.jsx<br/>InfrastructureSection"]
        UsersComp["components/users.jsx<br/>Users Component"]
        WorkspacesComp["components/workspaces.jsx<br/>Workspaces Component"]
    end
    
    subgraph "Data Layer"
        ClusterConnector["data/connectors/clusters.jsx<br/>getClusters()"]
        JobsConnector["data/connectors/jobs.jsx<br/>getManagedJobs()"]
        InfraConnector["data/connectors/infra.jsx<br/>getWorkspaceInfrastructure()"]
        UsersConnector["data/connectors/users.js<br/>getUsers()"]
        WorkspacesConnector["data/connectors/workspaces.jsx<br/>getWorkspaces()"]
        APIClient["data/connectors/client.js<br/>apiClient"]
    end
    
    subgraph "Caching System"
        DashboardCache["lib/cache.js<br/>DashboardCache"]
        CachePreloader["lib/cache-preloader.js<br/>CachePreloader"]
    end
    
    subgraph "API Server"
        APIServer["FastAPI Server<br/>REST Endpoints"]
    end
    
    IndexPage --> ClustersPage
    IndexPage --> JobsPage
    IndexPage --> InfraPage
    
    ClustersPage --> ClustersComp
    JobsPage --> JobsComp
    InfraPage --> InfraComp
    UsersPage --> UsersComp
    WorkspacesPage --> WorkspacesComp
    
    ClustersComp --> ClusterConnector
    JobsComp --> JobsConnector
    InfraComp --> InfraConnector
    UsersComp --> UsersConnector
    WorkspacesComp --> WorkspacesConnector
    
    ClusterConnector --> DashboardCache
    JobsConnector --> DashboardCache
    InfraConnector --> DashboardCache
    UsersConnector --> DashboardCache
    WorkspacesConnector --> DashboardCache
    
    DashboardCache --> APIClient
    CachePreloader --> DashboardCache
    
    APIClient --> APIServer
```

**Sources:** [sky/dashboard/src/components/clusters.jsx:162-210](), [sky/dashboard/src/components/jobs.jsx:6-78](), [sky/dashboard/src/components/infra.jsx:175-197](), [sky/dashboard/src/data/connectors/clusters.jsx:75-162](), [sky/dashboard/src/data/connectors/jobs.jsx:119-211](), [sky/dashboard/src/lib/cache.js:1-50]()

The dashboard is built using Next.js for routing and React for the UI. Each page component imports view components that handle rendering and state management, while data connector functions abstract API communication. For details, see [Dashboard Architecture and Components](#7.1).

---

## Data Management and Caching

The dashboard implements a sophisticated caching system to minimize redundant API calls and improve page switching performance.

### DashboardCache System

The `DashboardCache` class provides a generalized caching mechanism for all API responses:

```mermaid
graph TB
    subgraph "Cache Access Flow"
        Component["React Component"]
        CacheGet["dashboardCache.get(fn, args)"]
        CheckCache{"Cache Valid?"}
        ReturnCached["Return Cached Data"]
        FetchData["Execute fetchFunction()"]
        UpdateCache["Update Cache Entry"]
        BackgroundRefresh["Background Refresh Job"]
    end
    
    subgraph "Cache Storage"
        CacheMap["Map<key, CacheEntry><br/>- data<br/>- lastUpdated"]
        PendingRequests["Map<key, Promise><br/>Request Deduplication"]
        BackgroundJobs["Map<key, Promise><br/>Background Refresh Tracking"]
    end
    
    Component --> CacheGet
    CacheGet --> CheckCache
    CheckCache -->|"Yes (age < TTL)"| ReturnCached
    CheckCache -->|"No (stale/missing)"| FetchData
    ReturnCached --> BackgroundRefresh
    FetchData --> UpdateCache
    UpdateCache --> Component
    BackgroundRefresh --> FetchData
    
    CacheGet --> CacheMap
    CacheGet --> PendingRequests
    BackgroundRefresh --> BackgroundJobs
```

**Sources:** [sky/dashboard/src/lib/cache.js:19-158]()

Key features of the caching system:

| Feature | Implementation | Benefit |
|---------|---------------|---------|
| Request Deduplication | `pendingRequests` Map tracks in-flight requests | Concurrent identical requests share a single API call |
| TTL-based Expiration | Configurable `DEFAULT_CACHE_TTL` (30s default) | Balances freshness with performance |
| Background Refresh | Stale cache returns immediately, refreshes in background | Zero perceived latency for cached data |
| Refresh on Access | Updates `lastUpdated` timestamp on cache hits | Frequently accessed data stays fresh longer |

For details, see [Caching and Data Loading](#7.2).

### Cache Preloader

The `CachePreloader` implements intelligent background data loading to warm the cache for all pages. It maintains a catalog of cache functions organized by page: [sky/dashboard/src/lib/cache-preloader.js:39-94]().

| Page | Required Functions |
|------|-------------------|
| clusters | `getClusters`, `getWorkspaces` |
| jobs | `getManagedJobs`, `getClusters`, `getWorkspaces`, `getUsers` |
| infra | (Uses progressive loading, preloaded from other pages) |
| workspaces | `getWorkspaces`, `getClusters`, `getManagedJobs`, `getEnabledCloudsBatch` |
| users | `getUsers`, `getClusters`, `getManagedJobs` |

**Sources:** [sky/dashboard/src/lib/cache-preloader.js:99-154]()

---

## Main Dashboard Views

### Infrastructure View

The infrastructure view displays Kubernetes contexts, SSH node pools, and Slurm clusters with GPU availability and node information. It implements progressive loading to display enabled clouds immediately via `getEnabledCloudsList` [sky/dashboard/src/data/connectors/infra.jsx:30-80]() while detailed resource counts load incrementally.

```mermaid
graph TB
    subgraph "Infrastructure Page Data Flow"
        InfraPage["infra.jsx Component"]
        FetchContexts["getWorkspaceContexts()<br/>Fast: context names only"]
        DisplayContexts["Render InfrastructureSection<br/>with context names"]
        LoadGPUData["getContextGPUData(context)<br/>Per-context GPU data"]
        UpdateGPUs["Merge GPU data into state<br/>Progressive updates"]
    end
    
    subgraph "Data Sources"
        WorkspacesAPI["GET /workspaces<br/>Workspace configs"]
        EnabledCloudsAPI["GET /enabled_clouds<br/>Kubernetes/SSH contexts"]
        GPUDataAPI["POST /kubernetes_gpu_info<br/>Per-node GPU metrics"]
        SlurmAPI["POST /slurm_gpu_info<br/>Slurm cluster info"]
    end
    
    InfraPage --> FetchContexts
    FetchContexts --> WorkspacesAPI
    FetchContexts --> EnabledCloudsAPI
    FetchContexts --> DisplayContexts
    DisplayContexts --> LoadGPUData
    LoadGPUData --> GPUDataAPI
    LoadGPUData --> UpdateGPUs
    UpdateGPUs --> DisplayContexts
    
    InfraPage --> SlurmAPI
```

**Sources:** [sky/dashboard/src/components/infra.jsx:175-210](), [sky/dashboard/src/data/connectors/infra.jsx:30-186](), [sky/dashboard/src/data/connectors/infra.jsx:194-208]()

### Jobs View

The managed jobs view displays all managed jobs with filtering, pagination, and status tracking. It uses status groups to distinguish between `active` and `finished` jobs: [sky/dashboard/src/components/jobs.jsx:82-100]().

| Feature | Implementation | Location |
|---------|---------------|----------|
| Server-side pagination | `page` and `limit` parameters to `getManagedJobs()` | [sky/dashboard/src/data/connectors/jobs.jsx:119-161]() |
| Status filtering | `PRIMARY_STATUSES` and `OTHER_STATUSES` | [sky/dashboard/src/components/jobs.jsx:107-119]() |
| Job group status | `getAggregatedStatus` based on primary tasks | [sky/dashboard/src/components/jobs.jsx:142-172]() |

**Sources:** [sky/dashboard/src/components/jobs.jsx:107-230](), [sky/dashboard/src/data/connectors/jobs.jsx:119-211]()

### Clusters View

The clusters view displays all Sky clusters with their status, resources, and workspace information. It includes a toggle for `showHistory` to view terminated clusters from the cost report: [sky/dashboard/src/components/clusters.jsx:170-195]().

Key features:
- **Autostop display**: Shows autostop settings via `formatAutostop`: [sky/dashboard/src/components/clusters.jsx:23]().
- **GPU metrics**: Telemetry integration via `TelemetrySection` for monitoring cluster health: [sky/dashboard/src/pages/clusters/[cluster].js:54]().
- **Instruction Modals**: `SSHInstructionsModal` and `VSCodeInstructionsModal` for connecting to clusters: [sky/dashboard/src/pages/clusters/[cluster].js:45-47]().

### Users View

The users view displays all dashboard users with their resource usage and provides user management capabilities for administrators. It aggregates resource usage across clusters and jobs using `fetchClustersAndJobs`: [sky/dashboard/src/components/users.jsx:194-216]().

Resource aggregation logic:
- Sums GPU counts via `getGPUCount` which parses accelerator strings like `{'V100': 4}`: [sky/dashboard/src/components/users.jsx:128-164]().
- Distinguishes active jobs using `ACTIVE_JOB_STATUSES`: [sky/dashboard/src/components/users.jsx:86]().
- Only counts GPUs for jobs in `GPU_CONSUMING_JOB_STATUSES` (RUNNING, RECOVERING, CANCELLING): [sky/dashboard/src/components/users.jsx:97-101]().

---

## API Communication

The dashboard communicates with the API Server using the `apiClient` abstraction layer.

### API Client Architecture

```mermaid
graph TB
    subgraph "API Client Layer"
        APIClient["apiClient object<br/>data/connectors/client.js"]
        Fetch["fetch() wrapper<br/>Request/response handling"]
        Stream["stream() method<br/>Log streaming"]
    end
    
    subgraph "Request Flow"
        Component["React Component"]
        Connector["Data Connector<br/>(e.g., getClusters)"]
        POST["POST to API endpoint<br/>Get request_id"]
        Poll["GET /api/get?request_id=X<br/>Poll for result"]
        Result["Return parsed data"]
    end
    
    Component --> Connector
    Connector --> APIClient
    APIClient --> Fetch
    Fetch --> POST
    POST --> Poll
    Poll --> Result
    Result --> Component
```

**Sources:** [sky/dashboard/src/data/connectors/client.js](), [sky/dashboard/src/data/connectors/jobs.jsx:161-172]()

The API client provides `fetch` for standard polling requests (often involving a `request_id` and subsequent polling) and `stream` for real-time log updates. Data connectors like `getManagedJobs` and `getClusters` wrap these calls to provide a clean interface for UI components: [sky/dashboard/src/data/connectors/jobs.jsx:119-172](), [sky/dashboard/src/data/connectors/clusters.jsx:75-83]().

---

