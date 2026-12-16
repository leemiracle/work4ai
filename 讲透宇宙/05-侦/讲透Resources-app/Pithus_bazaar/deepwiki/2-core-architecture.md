<!-- source: DeepWiki mcp.deepwiki.com · repo Pithus/bazaar · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/__init__.py](bazaar/__init__.py)
- [bazaar/core/__init__.py](bazaar/core/__init__.py)
- [bazaar/core/models.py](bazaar/core/models.py)
- [bazaar/core/urls.py](bazaar/core/urls.py)

</details>



The Pithus/Bazaar platform is built on a containerized Django architecture designed for high-throughput Android malware analysis. It leverages a distributed task queue for heavy lifting and utilizes **Elasticsearch** as its primary storage engine for analysis metadata, while relational data (users, YARA rules) is managed via **PostgreSQL**.

## Application Structure

The codebase follows the standard Django application pattern, subdivided into functional domains:

*   **`bazaar.core`**: The heart of the system. It handles the API, analysis logic, and interactions with Elasticsearch.
*   **`bazaar.front`**: Manages the server-side rendered (SSR) web interface, forms, and data visualization.
*   **`bazaar.users`**: Extends the default Django user model to support API tokens and social authentication.
*   **`config`**: Contains project-wide configuration, including settings hierarchy and the root URL routing.

### System Components Overview

The following diagram illustrates how the various architectural components interact across the "Natural Language" (conceptual) and "Code Entity" spaces.

**System Component Interaction**
```mermaid
graph TD
    subgraph "Web Layer"
        [Browser/Client] --> |"HTTP Requests"| [Traefik_Proxy]
        [Traefik_Proxy] --> |"WSGI/ASGI"| [Django_App]
    end

    subgraph "Logic & Routing (Code Space)"
        [Django_App] --> [config.urls:urlpatterns]
        [config.urls:urlpatterns] --> [bazaar.core.urls:urlpatterns]
        [config.urls:urlpatterns] --> [bazaar.front.urls:urlpatterns]
    end

    subgraph "Storage & Tasks"
        [Django_App] --> |"Relational Data"| [PostgreSQL_DB]
        [Django_App] --> |"Primary Search/Reports"| [Elasticsearch_Cluster]
        [Django_App] --> |"Async Tasks"| [Redis_Broker]
        [Redis_Broker] --> [Django_Q_Workers]
        [Django_Q_Workers] --> |"Blob Storage"| [Minio_S3]
    end
```
**Sources:** [config/urls.py:1-40](), [bazaar/core/urls.py:1-13](), [bazaar/core/models.py:20-27]()

---

## Data Storage Strategy

Unlike traditional Django applications that rely solely on a relational database, Bazaar uses a hybrid approach:

1.  **Relational (PostgreSQL)**: Used for entities requiring strict consistency, such as the `Yara` model [bazaar/core/models.py:20-27]() and user accounts.
2.  **Document Store (Elasticsearch)**: Acts as the primary data store for APK analysis reports. This allows for complex full-text searches across millions of extracted attributes.
3.  **Object Storage (Minio)**: Stores the physical `.apk` files.

### Elasticsearch Initialization
The system ensures that necessary indices are present at startup. The `bazaar/__init__.py` file triggers the initialization of core indices and fuzzy matching indices [bazaar/__init__.py:9-12]().

For details on schema definitions and index management, see [Data Models & Elasticsearch Indices](#2.2).

**Sources:** [bazaar/__init__.py:1-14](), [bazaar/core/models.py:42-61]()

---

## Settings & Configuration

The project uses a hierarchical settings structure located in `config/settings/`. Environment variables are managed via `django-environ`, allowing the same codebase to run in `local`, `test`, and `production` environments with minimal friction.

Key configurations include:
*   **Elasticsearch Hosts**: Defined in `settings.ELASTICSEARCH_HOSTS` [bazaar/core/models.py:44]().
*   **Storage Backends**: Integration with Minio for file persistence.
*   **Task Queues**: Configuration for Django-Q to handle intensive static analysis.

For details, see [Django Settings & Configuration](#2.1).

**Sources:** [bazaar/core/models.py:1-5]()

---

## URL Routing & Entrypoints

Bazaar provides two primary interfaces: a REST API for automated ingestion and a Web UI for human analysis.

| Interface | Entrypoint | Purpose |
| :--- | :--- | :--- |
| **REST API** | `bazaar.core.urls` | Endpoints for `upload`, `report` retrieval, and `search` [bazaar/core/urls.py:6-13](). |
| **Web UI** | `bazaar.front.urls` | Search interface, report visualization, and YARA management. |
| **Admin** | `admin/` | Internal management of users and database records. |

### API Routing Table
The core API endpoints are mapped directly to views in `bazaar.core.api_view`.

| Path | Name | Function |
| :--- | :--- | :--- |
| `/upload` | `core:bazaar-api` | Ingest new APK samples [bazaar/core/urls.py:8](). |
| `/report/<sha256>` | `core:bazaar-api` | Retrieve analysis from Elasticsearch [bazaar/core/urls.py:9](). |
| `/status/<sha256>` | `core:bazaar-api` | Check Django-Q task progression [bazaar/core/urls.py:10](). |
| `/search/` | `core:bazaar-api` | Query the Elasticsearch index [bazaar/core/urls.py:12](). |

For details, see [URL Routing](#2.3).

**Sources:** [bazaar/core/urls.py:1-13]()

---

## Execution Flow: Analysis Pipeline

The architecture is designed to be non-blocking. When a file is uploaded, the system performs minimal synchronous work before handing off the heavy lifting to background workers.

**Request-Response-Task Lifecycle**
```mermaid
sequenceDiagram
    participant C as Client/User
    participant V as bazaar.core.api_view
    participant Q as Django-Q Worker
    participant E as Elasticsearch

    C->>V: POST /upload (APK File)
    V->>V: Generate SHA256
    V->>Q: Dispatch Analysis Tasks
    V-->>C: 200 OK (Task ID/Status)
    
    loop Background Analysis
        Q->>Q: Static Analysis (Quark, APKiD, etc.)
        Q->>E: Index Analysis Results
    end

    C->>V: GET /report/<sha256>
    V->>E: Query Document
    E-->>V: JSON Report
    V-->>C: 200 OK (Analysis Data)
```

**Sources:** [bazaar/core/urls.py:8-10](), [bazaar/core/models.py:43-61]()

---

