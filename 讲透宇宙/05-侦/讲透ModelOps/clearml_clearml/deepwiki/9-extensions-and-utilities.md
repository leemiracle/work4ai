<!-- source: DeepWiki mcp.deepwiki.com · repo clearml/clearml · page 9 Extensions and Utilities · fetched 2026-11-28 -->

# Extensions and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/__init__.py](clearml/__init__.py)
- [clearml/backend_api/__init__.py](clearml/backend_api/__init__.py)
- [clearml/backend_api/session/__init__.py](clearml/backend_api/session/__init__.py)
- [clearml/backend_interface/datasets/hyper_dataset.py](clearml/backend_interface/datasets/hyper_dataset.py)
- [clearml/binding/absl_bind.py](clearml/binding/absl_bind.py)
- [clearml/binding/environ_bind.py](clearml/binding/environ_bind.py)
- [clearml/binding/import_bind.py](clearml/binding/import_bind.py)
- [clearml/config/cache.py](clearml/config/cache.py)
- [clearml/hyperdatasets/core.py](clearml/hyperdatasets/core.py)
- [clearml/hyperdatasets/management.py](clearml/hyperdatasets/management.py)
- [clearml/router/__init__.py](clearml/router/__init__.py)
- [clearml/router/endpoint_telemetry.py](clearml/router/endpoint_telemetry.py)
- [clearml/router/fastapi_proxy.py](clearml/router/fastapi_proxy.py)
- [clearml/router/proxy.py](clearml/router/proxy.py)
- [clearml/router/route.py](clearml/router/route.py)
- [clearml/router/router.py](clearml/router/router.py)
- [clearml/storage/__init__.py](clearml/storage/__init__.py)
- [clearml/utilities/async_manager.py](clearml/utilities/async_manager.py)
- [clearml/utilities/process/exit_hooks.py](clearml/utilities/process/exit_hooks.py)
- [examples/router/http_router.py](examples/router/http_router.py)
- [examples/router/requirements.txt](examples/router/requirements.txt)
- [examples/router/simple_webserver.py](examples/router/simple_webserver.py)

</details>



This document covers the various extension mechanisms and utility components that enhance the ClearML framework's core functionality. These modules provide additional capabilities for developers working with ClearML, including environment management, HTTP routing, HyperDatasets, and internal utility libraries.

## HTTP Routing

ClearML provides a comprehensive HTTP routing system for creating, managing, and monitoring HTTP endpoints. This system is designed around several key components that work together to provide flexible request handling, typically accessed via `Task.get_http_router()` [clearml/router/router.py:29-38]().

### Router Architecture

The routing system uses a proxy-based architecture to intercept and forward traffic, allowing for telemetry collection and request transformation.

| Class | Responsibility |
| :--- | :--- |
| `HttpRouter` | High-level API for creating routes and deploying proxies. [clearml/router/router.py:8-44]() |
| `HttpProxy` | Manages the lifecycle of the underlying proxy implementation (currently FastAPI). [clearml/router/proxy.py:8-28]() |
| `FastAPIProxy` | The core engine that handles async request forwarding and streaming. [clearml/router/fastapi_proxy.py:18-42]() |
| `EndpointTelemetry` | Collects metrics such as latency, request counts, and machine stats. [clearml/router/endpoint_telemetry.py:11-47]() |

### Code-to-System Mapping: HTTP Routing

The following diagram bridges the high-level routing concepts to the specific classes and methods in the codebase.

```mermaid
graph TD
    subgraph "Public API"
        TR["Task.get_http_router()"] --> HR["HttpRouter"]
    end

    subgraph "Routing Logic [clearml/router/]"
        HR -->|"create_local_route()"| HP["HttpProxy"]
        HP -->|"add_route()"| FAP["FastAPIProxy"]
        FAP -->|"_send_request()"| Target["Target URL"]
    end

    subgraph "Telemetry [clearml/router/endpoint_telemetry.py]"
        FAP -->|"on_request/on_response"| ET["EndpointTelemetry"]
        ET -->|"register_container()"| ServingAPI["Serving API"]
        ET -->|"container_status_report_daemon()"| RM["ResourceMonitor"]
    end
```

For details, see [HTTP Routing](#9.1).

**Sources:** [clearml/router/router.py:8-152](), [clearml/router/proxy.py:8-64](), [clearml/router/fastapi_proxy.py:18-124](), [clearml/router/endpoint_telemetry.py:11-90]()

## Environment Binding

ClearML provides utilities for managing environment variables and handling process creation to ensure consistent behavior across different execution environments, especially when moving from local to remote execution.

### Environment and Fork Management

The `EnvironmentBind` class captures local environment variables based on configurable patterns (e.g., wildcards like `*` or prefixes) and stores them in the Task [clearml/binding/environ_bind.py:13-70](). When running remotely, it automatically updates the OS environment with these stored values [clearml/binding/environ_bind.py:35-40]().

Additionally, the `PatchOsFork` utility ensures that ClearML's state—such as background reporting threads and exit hooks—is properly handled when processes are forked via `os.fork` or `multiprocessing` [clearml/binding/environ_bind.py:97-138]().

### Process Lifecycle and Exit Hooks

The `ExitHooks` class manages the transition of Task statuses by intercepting system signals and unhandled exceptions.

```mermaid
graph LR
    subgraph "Lifecycle Management [clearml/utilities/process/exit_hooks.py]"
        EH["ExitHooks"] -->|"hook()"| AE["atexit.register()"]
        EH -->|"exc_handler()"| SE["sys.excepthook"]
        EH -->|"signal_handler()"| SIG["signal.signal (SIGINT, SIGTERM)"]
    end
    
    SIG -->|"_exit_callback()"| TaskFlush["Task.flush()"]
    SE -->|"exception = value"| TaskStatus["Set Task Status: Failed"]
```

For details, see [Environment Binding](#9.2).

**Sources:** [clearml/binding/environ_bind.py:13-138](), [clearml/utilities/process/exit_hooks.py:11-105]()

## HyperDatasets

HyperDatasets represent an advanced dataset management system within ClearML, focusing on frame-level annotations, data views, and metadata-rich entries. Unlike standard `Dataset` objects, `HyperDataset` is built for high-performance querying and granular data manipulation.

### Core Components

The system utilizes a specialized backend interface to manage collections and versions.

| Component | File Path | Role |
| :--- | :--- | :--- |
| `HyperDataset` | [clearml/hyperdatasets/core.py:26]() | Main user interface for creating and committing dataset versions. |
| `HyperDatasetManagement` | [clearml/hyperdatasets/management.py:19]() | Utilities for listing, deleting, and fetching existing datasets. |
| `DataEntry` | [clearml/hyperdatasets/data_entry.py:15]() | Represents a single data point (frame) with metadata. |
| `HyperDatasetManagementBackend` | [clearml/backend_interface/datasets/hyper_dataset.py:12]() | Direct communication with the `datasets` service API. |

### Frame Ingestion and Committing

When data entries are added via `add_data_entries`, the system can upload local files to a destination URI, hash them for deduplication, and register them with the backend [clearml/hyperdatasets/core.py:99-158](). A commit operation then refreshes version statistics [clearml/backend_interface/datasets/hyper_dataset.py:151-179]().

For details, see [HyperDatasets](#9.3).

**Sources:** [clearml/hyperdatasets/core.py:26-158](), [clearml/hyperdatasets/management.py:19-179](), [clearml/backend_interface/datasets/hyper_dataset.py:12-179]()

## Internal Utilities

ClearML includes several internal libraries to support its infrastructure:

*   **Session Caching:** `SessionCache` handles the storage of SDK session data in `~/.clearml` to avoid repeated authentication during local development [clearml/config/cache.py:10-54]().
*   **Storage Abstraction:** `StorageManager` provides a unified interface for interacting with local and remote storage backends [clearml/storage/manager.py:3-5]().
*   **Async Management:** Utilities for handling background threads and asynchronous operations within the SDK [clearml/utilities/async_manager.py]().

**Sources:** [clearml/config/cache.py:10-54](), [clearml/storage/__init__.py:1-6]()

---

