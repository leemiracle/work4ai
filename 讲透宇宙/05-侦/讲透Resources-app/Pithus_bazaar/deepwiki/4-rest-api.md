<!-- source: DeepWiki mcp.deepwiki.com · repo Pithus/bazaar · page 4 REST API · fetched 2026-11-16 -->

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/api_view.py](bazaar/core/api_view.py)
- [bazaar/core/urls.py](bazaar/core/urls.py)

</details>



The Bazaar REST API provides programmatic access to the Pithus malware analysis platform. It enables automated APK submission, analysis tracking, report retrieval, and full-text search against the indexed analysis metadata. The API is built using **Django REST Framework (DRF)** and interfaces directly with the Elasticsearch backend and Minio storage.

### API Architecture Overview

The API is divided into two primary functional areas:
1.  **Core Analysis API**: Handles the lifecycle of an APK sample, from ingestion to report generation.
2.  **User & Auth API**: Manages user profiles, authentication tokens, and account-level metadata.

#### System-to-Code Mapping: API Request Flow

The following diagram illustrates how a request flows from the public endpoint to the internal code entities and storage backends.

"API Request Flow: Endpoint to Code Entity"
```mermaid
graph TD
    subgraph "Public API Surface"
        "POST /api/upload"["POST /upload"]
        "GET /api/report/:sha256"["GET /report/:sha256"]
        "POST /api/search/"["POST /search/"]
    end

    subgraph "DRF Code Entities"
        "apk_upload"["apk_upload (api_view.py)"]
        "apk_analysis_report"["apk_analysis_report (api_view.py)"]
        "search_view"["search (api_view.py)"]
        "TokenAuth"["TokenAuthentication"]
        "Throttle"["UserRateThrottle"]
    end

    subgraph "Storage & Workers"
        "Minio"["default_storage (Minio)"]
        "ES_APK"["ELASTICSEARCH_APK_INDEX"]
        "TaskQueue"["analyze() (Django-Q)"]
    end

    "POST /api/upload" --> "TokenAuth"
    "TokenAuth" --> "apk_upload"
    "apk_upload" --> "Minio"
    "apk_upload" --> "TaskQueue"

    "GET /api/report/:sha256" --> "apk_analysis_report"
    "apk_analysis_report" --> "ES_APK"

    "POST /api/search/" --> "Throttle"
    "Throttle" --> "search_view"
    "search_view" --> "ES_APK"
```
**Sources:**
- `bazaar/core/api_view.py`: [24-43](), [80-92](), [111-146]()
- `bazaar/core/urls.py`: [8-12]()

---

### Authentication and Security

Most API endpoints require authentication via **Token-based Authentication** [bazaar/core/api_view.py:10-12](). Clients must include the header `Authorization: Token <your_token>` in their requests.

- **Authentication Class**: `TokenAuthentication` is enforced on core endpoints [bazaar/core/api_view.py:25]().
- **Permissions**: Most views require `IsAuthenticated` [bazaar/core/api_view.py:26]().
- **Rate Limiting**: The search endpoint specifically implements `UserRateThrottle` to prevent abuse of Elasticsearch resources [bazaar/core/api_view.py:114]().

For details on obtaining a token and managing your user profile, see **[User API & Authentication](#4.2)**.

---

### Core API Surface

The Core API manages the ingestion and retrieval of APK analysis data. It utilizes `default_storage` (typically Minio) for binary storage and Elasticsearch for metadata indexing.

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/upload` | `POST` | Upload a new APK file. Triggers `analyze(sha256)` task [bazaar/core/api_view.py:34-42](). |
| `/report/<sha256>` | `GET` | Retrieves the full analysis JSON from `ELASTICSEARCH_APK_INDEX` [bazaar/core/api_view.py:80-92](). |
| `/status/<sha256>` | `GET` | Checks the status of asynchronous analysis tasks [bazaar/core/api_view.py:97-109](). |
| `/exists/<sha256>` | `GET` | Quick check if a sample is already known to the system [bazaar/core/api_view.py:151-170](). |
| `/search/` | `POST` | Executes a `query_string` search against indexed APK attributes [bazaar/core/api_view.py:111-146](). |

#### Component Interaction Diagram

"Core API Interaction with Data Layers"
```mermaid
graph LR
    subgraph "Core API View"
        "api_view.py"["bazaar/core/api_view.py"]
    end

    subgraph "Data Layers"
        "Minio"["Minio (default_storage)"]
        "Elastic"["Elasticsearch (ES)"]
        "DjangoQ"["Django-Q (Tasks)"]
    end

    "api_view.py" -- "save/exists" --> "Minio"
    "api_view.py" -- "get/search" --> "Elastic"
    "api_view.py" -- "analyze()" --> "DjangoQ"
```
**Sources:**
- `bazaar/core/api_view.py`: [37-41](), [85-87](), [139-141]()

For detailed documentation on request/response schemas for these endpoints, see **[Core API Endpoints](#4.1)**.

---

### User Management and Access

User-related operations are handled via a dedicated `UserViewSet`. This includes profile management and the `/me` endpoint for retrieving current session information. The system supports both standard Django authentication and social login (GitHub) via `django-allauth`.

For details on the User model and token generation, see **[User API & Authentication](#4.2)**.

**Sources:**
- `bazaar/core/api_view.py`: [1-171]()
- `bazaar/core/urls.py`: [1-14]()

---

