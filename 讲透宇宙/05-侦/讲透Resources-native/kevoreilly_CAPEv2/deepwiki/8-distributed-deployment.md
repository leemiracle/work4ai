<!-- source: DeepWiki mcp.deepwiki.com · repo kevoreilly/CAPEv2 · page 8 Distributed Deployment · fetched 2026-11-16 -->

# Distributed Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/default/distributed.conf.default](conf/default/distributed.conf.default)
- [docs/book/src/usage/dist.rst](docs/book/src/usage/dist.rst)
- [lib/cuckoo/common/socket_utils.py](lib/cuckoo/common/socket_utils.py)
- [tests/test_dist_db.py](tests/test_dist_db.py)
- [tests/test_fstab_path_traversal.py](tests/test_fstab_path_traversal.py)
- [utils/dist.py](utils/dist.py)
- [utils/fstab.py](utils/fstab.py)

</details>



## Purpose and Scope

This page guides the deployment of CAPEv2 in distributed mode using a master-worker architecture. Distributed deployment allows organizations to scale horizontally by running a master node (`utils/dist.py`) that coordinates task distribution, node health monitoring, and report retrieval across multiple worker nodes running standard CAPE instances [utils/dist.py:7-146](), [docs/book/src/usage/dist.rst:1-45]().

This is a PARENT page. For granular implementation details, refer to the following child pages:
- [Master-Worker Architecture](#8.1) — Distributed topology, master responsibilities, worker roles, and communication patterns.
- [Node Management](#8.2) — Distributed REST API endpoints, node registration, status tracking, and health monitoring.
- [Retriever and Report Fetching](#8.3) — Retriever thread architecture, queues, NFS vs REST retrieval, and thread supervision.
- [Distributed Storage and Scaling](#8.4) — `dist_db` design, distributed task lifecycle, and central-mode S3/GCS artifact backends.

---

## 8.1 Master-Worker Architecture

The distributed topology consists of a **master node** running the distributed management script (`utils/dist.py`) and multiple **worker nodes** running standard CAPE instances. All nodes communicate through a shared database (`dist_db`) and optionally share storage via NFS, transfer reports via the REST API, or utilize a central object-store backend.

### Topology and Communication Patterns

The master node coordinates task submission and result retrieval, acting as a proxy for the end user while workers execute the actual analysis routines.

Title: Distributed Topology and Code Mapping
```mermaid
graph TB
    subgraph "Master_Node_[utils/dist.py]"
        WebUI["DjangoWebInterface<br/>web/"]
        DistAPI["DistributedRestAPI<br/>utils/dist.py"]
        MasterDB["MainDatabase<br/>PostgreSQL<br/>lib/cuckoo/core/database.py"]
        DistDB["DistributedDatabase<br/>SQLite/PostgreSQL<br/>lib/cuckoo/common/dist_db.py"]
        Retriever["RetrieverThread<br/>utils/dist.py"]
        
        WebUI --> DistAPI
        DistAPI --> DistDB
        DistAPI --> MasterDB
        DistAPI --> Retriever
    end
    
    subgraph "Worker_Node_1"
        W1_API["CapeRestAPI<br/>web/apiv2/views.py"]
        W1_Scheduler["Scheduler<br/>lib/cuckoo/core/scheduler.py"]
        W1_Storage["AnalysisStorage<br/>storage/analyses/"]
        
        W1_API --> W1_Scheduler
        W1_Scheduler --> W1_Storage
    end
    
    subgraph "Cloud_Storage_Integrations"
        GCS["GCSUploader<br/>lib/cuckoo/common/gcp.py"]
        PubSub["GCPPubSubService<br/>utils/gcp_pubsub_service.py"]
        
        W1_Storage -.gcs.py.-> GCS
        PubSub -.submit_file.-> DistAPI
    end
    
    DistAPI -->|"node_submit_task"| W1_API
    Retriever -->|"node_fetch_tasks"| W1_API
```
Sources: [utils/dist.py:7-146](), [docs/book/src/usage/dist.rst:1-45](), [lib/cuckoo/common/dist_db.py:37-65](), [utils/gcp_pubsub_service.py:165-174]()

### Master Node Responsibilities

The master node, identified by the name configured in `dist_conf.distributed.main_server_name` (default: `"master"`) [utils/dist.py:63](), performs the following core functions:

1.  **Task Distribution**: Accepts task submissions and dispatches them to available workers. The `submit_file` function in `utils/submit.py` handles the initial submission logic, which can be directed to a remote CAPE API server [utils/submit.py:33-117]().
2.  **Node Registration**: Maintains a registry of worker nodes in the `dist_db` database using the `Node` model [lib/cuckoo/common/dist_db.py:51-65]().
3.  **Report Retrieval**: Fetches completed analysis results via NFS or REST API [utils/dist.py:119-120]().
4.  **Status Monitoring**: Tracks worker health using `node_status` [utils/dist.py:206-218]().
5.  **Cleanup Coordination**: Manages task deletion across workers using `CLEANER_MAX_RETRIES` safety bounds [utils/dist.py:64-68]().

For deep technical details, see [Master-Worker Architecture](#8.1).

Sources: [utils/dist.py:63-68](), [utils/dist.py:119-120](), [utils/dist.py:206-218](), [docs/book/src/usage/dist.rst:169-175](), [utils/submit.py:33-117]()

---

## 8.2 Node Management

Node management is handled through a set of REST API endpoints exposed by the distributed master server. Nodes are tracked using the `Node` and `Machine` models implemented in `lib.cuckoo.common.dist_db` [lib/cuckoo/common/dist_db.py:37-95](). The `Machine` model in `lib/cuckoo/core/data/machines.py` defines the structure for configured virtual machines used as guests [lib/cuckoo/core/data/machines.py:44-65]().

### Node Registration and Discovery

Title: Node Registration Sequence
```mermaid
sequenceDiagram
    participant Admin as Administrator
    participant MasterAPI as MasterAPI<br/>utils/dist.py
    participant DistDB as DistDatabase<br/>lib.cuckoo.common.dist_db
    participant WorkerAPI as WorkerAPI<br/>web/apiv2/views.py
    
    Admin->>MasterAPI: POST /node (name, url, apikey)
    MasterAPI->>WorkerAPI: GET /cuckoo/status/ (node_status())
    WorkerAPI-->>MasterAPI: Node Status Data
    MasterAPI->>DistDB: INSERT Node record
    MasterAPI-->>Admin: 200 OK + machine list
```
Sources: [utils/dist.py:206-218](), [docs/book/src/usage/dist.rst:72-125](), [lib/cuckoo/common/dist_db.py:51-65](), [lib/cuckoo/core/data/machines.py:44-65]()

### Node REST API Endpoints

The distributed master exposes the following key endpoints:

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/node` | GET | List all enabled nodes [docs/book/src/usage/dist.rst:47-70]() |
| `/node` | POST | Register a new worker node [docs/book/src/usage/dist.rst:72-91]() |
| `/node/<name>` | GET | Get details for a specific node [docs/book/src/usage/dist.rst:93-101]() |
| `/node/<name>` | PUT | Update node configuration (enable/disable) [docs/book/src/usage/dist.rst:103-125]() |
| `/node/<name>` | DELETE | Disable a node [docs/book/src/usage/dist.rst:126-136]() |

Authentication for these endpoints is controlled by the `auth_token` in `conf/distributed.conf` [docs/book/src/usage/dist.rst:24-34]().

For full documentation on worker lifecycle and health monitoring, see [Node Management](#8.2).

Sources: [docs/book/src/usage/dist.rst:25-44]()

---

## 8.3 Retriever and Report Fetching

The distributed manager in `utils/dist.py` uses a multi-threaded architecture to fetch completed analysis results from worker nodes back to the master.

### Retrieval Methods

-   **NFS Retrieval**: The master node pulls results directly from worker storage if analysis folders are mounted locally via NFS, controlled by the `nfs` setting in `distributed.conf` [utils/dist.py:119](). The `utils/fstab.py` script manages `/etc/fstab` entries for NFS mounts, ensuring proper permissions and validating hostnames and worker folder paths to prevent path traversal vulnerabilities [utils/fstab.py:102-107](), [utils/fstab.py:133-137](), [tests/test_fstab_path_traversal.py:24-35](), [tests/test_fstab_path_traversal.py:37-57]().
-   **REST API Retrieval**: Alternatively, the master downloads reports via the worker's REST API endpoints, controlled by the `restapi` setting [utils/dist.py:120]().
-   **Go Fast-Fetcher**: For high-concurrency deployments using NFS, a specialized Go binary (`utils/go-fetcher`) provides high-speed report retrieval [utils/dist.py:119](), [conf/default/distributed.conf.default:25-26]().

For detailed thread architecture and queue management, see [Retriever and Report Fetching](#8.3).

Sources: [utils/dist.py:119-120](), [docs/book/src/usage/dist.rst:17-23](), [conf/default/distributed.conf.default:17-26](), [utils/fstab.py:102-107](), [utils/fstab.py:133-137](), [tests/test_fstab_path_traversal.py:24-35](), [tests/test_fstab_path_traversal.py:37-57]()

---

## 8.4 Distributed Storage and Scaling

Distributed deployments can leverage centralized storage backends and cloud services to facilitate high-availability and horizontal scaling.

### Central Mode and Cloud Integration

-   **Google Cloud Storage (GCS)**: The `GCSUploader` class provides specialized support for Google Cloud Storage, allowing workers to upload analysis results directly to a bucket [lib/cuckoo/common/gcp.py:41-166](). This is configured in `gcp.conf` and enabled via `reporting.conf` [conf/default/reporting.conf.default:239-242](). The `modules/reporting/gcs.py` module implements the reporting logic for GCS uploads [modules/reporting/gcs.py:15-83]().
-   **GCP Pub/Sub Submission**: The `GCPPubSubService` allows for automated task submission via a message queue, decoupling submission from the master node's REST API [utils/gcp_pubsub_service.py:165-200]().
-   **Database Failover**: `utils/dist.py` includes a `SessionWrapper` and `restart_db_connection` logic to handle connection timeouts (e.g., `QueuePool` errors) by disposing of the engine and recreating the connection pool [utils/dist.py:149-198]().
-   **Task Lifecycle**: Tasks are tracked in the distributed database using the `Task` model, mapping worker-local identifiers to a `main_task_id` on the master [lib/cuckoo/common/dist_db.py:97-123]().
-   **Source URL Handling**: The `AnalysisInfo` processing module handles the `source_url` for tasks. In a multi-tenancy setup, `source_url` is omitted from reports to prevent leaking provenance information between tenants, ensuring that only the original submitter's `source_url` is visible to them [modules/processing/analysisinfo.py:127-132](), [tests/test_analysisinfo_source_url.py:34-39](). If multi-tenancy is disabled, the `source_url` is included as normal [tests/test_analysisinfo_source_url.py:42-46]().

For comprehensive scaling strategies and artifact backends, see [Distributed Storage and Scaling](#8.4).

Sources: [lib/cuckoo/common/gcp.py:41-166](), [utils/gcp_pubsub_service.py:165-200](), [utils/dist.py:149-198](), [lib/cuckoo/common/dist_db.py:97-123](), [conf/default/reporting.conf.default:239-242](), [modules/reporting/gcs.py:15-83](), [modules/processing/analysisinfo.py:127-132](), [tests/test_analysisinfo_source_url.py:34-39](), [tests/test_analysisinfo_source_url.py:42-46]()

---

