<!-- source: DeepWiki mcp.deepwiki.com · repo fleetbase/fleetbase · page 8 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cd.yml](.github/workflows/cd.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [RELEASE.md](RELEASE.md)
- [api/composer.json](api/composer.json)
- [api/composer.lock](api/composer.lock)
- [console/app/app.js](console/app/app.js)
- [console/app/controllers/auth/login.js](console/app/controllers/auth/login.js)
- [console/app/controllers/auth/two-fa.js](console/app/controllers/auth/two-fa.js)
- [console/app/index.html](console/app/index.html)
- [console/app/initializers/load-runtime-config.js](console/app/initializers/load-runtime-config.js)
- [console/app/instance-initializers/apply-router-fix.js](console/app/instance-initializers/apply-router-fix.js)
- [console/app/router.js](console/app/router.js)
- [console/app/routes/application.js](console/app/routes/application.js)
- [console/app/routes/auth/two-fa.js](console/app/routes/auth/two-fa.js)
- [console/app/routes/console.js](console/app/routes/console.js)
- [console/app/templates/auth/login.hbs](console/app/templates/auth/login.hbs)
- [console/app/templates/auth/two-fa.hbs](console/app/templates/auth/two-fa.hbs)
- [console/app/utils/runtime-config.js](console/app/utils/runtime-config.js)
- [console/config/ember-intl.js](console/config/ember-intl.js)
- [console/config/environment.js](console/config/environment.js)
- [console/ember-cli-build.js](console/ember-cli-build.js)
- [console/lib/fleetbase-extensions-generator/index.js](console/lib/fleetbase-extensions-generator/index.js)
- [console/package.json](console/package.json)
- [console/pnpm-lock.yaml](console/pnpm-lock.yaml)
- [console/public/favicon/site.webmanifest](console/public/favicon/site.webmanifest)
- [console/tests/unit/utils/runtime-config-test.js](console/tests/unit/utils/runtime-config-test.js)
- [docker-bake.hcl](docker-bake.hcl)
- [docker-compose.override.yml.example](docker-compose.override.yml.example)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [scripts/docker-install.sh](scripts/docker-install.sh)

</details>



This glossary defines technical terms, domain-specific jargon, and architectural concepts used within the Fleetbase codebase. It serves as a reference for onboarding engineers to understand the implementation of logistics abstractions and the interplay between the modular components.

## Core Concepts & Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Console** | The Ember.js-based frontend application providing the administrative and operational interface. | `[console/package.json:2-5]()` |
| **Engine** | An Ember Engine used to isolate functional modules (e.g., FleetOps, IAM) within the Console. | `[console/package.json:106-106]()` |
| **LSOS** | Logistics and Supply Chain Operating System; the conceptual framework Fleetbase is built upon. | `[console/package.json:5-5]()` |
| **Octane** | The modern Ember.js programming model (using Glimmer components and tracked properties). | `[console/package.json:149-151]()` |
| **FrankenPHP** | The PHP application server used to run the Laravel API with high performance via Go. | `[docker/Dockerfile:3-3]()` |
| **Orchestrator** | The logic layer responsible for capacity corrections and resource allocation in FleetOps. | `[RELEASE.md:1-4]()` |
| **Virtual Route** | A dynamic routing mechanism used to load extension views via a slug. | `[console/app/router.js:10-10]()` |

### Natural Language to Code Entity: Core System
The following diagram maps high-level system components to their specific implementation entities in the repository.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Fleetbase API"]
        B["Fleetbase Console"]
        C["Background Worker"]
        D["Job Scheduler"]
    end

    subgraph "Code Entity Space"
        A --> E["laravel/octane (FrankenPHP)"]
        B --> F["@fleetbase/console (Ember.js)"]
        C --> G["php artisan queue:work"]
        D --> H["go-crond (root:./crontab)"]
    end

    E -- "Defined in" --> I["docker/Dockerfile:164-166"]
    F -- "Defined in" --> J["console/package.json:2-5"]
    G -- "Defined in" --> K["docker/Dockerfile:151-151"]
    H -- "Defined in" --> L["docker/Dockerfile:141-141"]
```
Sources: `[docker/Dockerfile:141-166]()`, `[console/package.json:2-5]()`

---

## Technical Jargon & Abbreviations

### 1. IAM (Identity and Access Management)
The system used for managing users, organizations, and permissions. In the codebase, this is often referred to as the `iam-engine` on the frontend and `core-api` on the backend.
*   **Implementation**: Frontend logic is encapsulated in `@fleetbase/iam-engine`.
*   **Sources**: `[console/package.json:41-41]()`, `[api/composer.json:23-23]()`

### 2. FleetOps
The primary module for logistics operations, including vehicle tracking, order management, and routing.
*   **Key Attributes**: `payload_capacity_volume`, `payload_capacity_pallets`, and `payload_capacity_parcels` are standard naming conventions for vehicle capacity.
*   **Sources**: `[RELEASE.md:13-15]()`, `[console/package.json:40-40]()`

### 3. SocketCluster
The WebSocket framework used for real-time updates across the platform, such as live driver tracking.
*   **Implementation**: Configured via the `BROADCAST_DRIVER` environment variable.
*   **Sources**: `[docker/Dockerfile:73-73]()`, `[docker-compose.yml:28-30]()`

---

## Data Flow & Architecture Concepts

### Request Lifecycle (API)
Fleetbase uses Laravel Octane with FrankenPHP. Unlike traditional PHP-FPM, the application remains in memory between requests.

**Octane Request Flow**
```mermaid
sequenceDiagram
    participant C as Client (Console)
    participant H as HTTPD (Nginx/Caddy)
    participant F as FrankenPHP (Octane)
    participant L as Laravel Kernel
    participant R as Redis (Cache/Queue)

    C->>H: Request to /api/v1/vehicles
    H->>F: Proxy to port 8000
    F->>L: Handle Request (Worker)
    L->>R: Check Cache/Session
    R-->>L: Return Data
    L-->>F: Response Object
    F-->>H: HTTP Stream
    H-->>C: JSON Response
```
Sources: `[docker/Dockerfile:160-161]()`, `[docker-compose.yml:112-119]()`, `[api/composer.json:29-30]()`

### Extension Discovery
Extensions are registered dynamically. On the frontend, the `fleetbase-extensions-generator` and `fleetbase-extensions-indexer` manage the inclusion of external modules into the Ember build.
*   **Sources**: `[console/package.json:31-31]()`, `[console/package.json:62-62]()`

---

## Infrastructure Terms

*   **SSM-Parent**: A utility used in Docker entrypoints to manage environment variables from AWS System Manager (SSM) Parameter Store.
    *   **Sources**: `[docker/Dockerfile:61-61]()`, `[docker/Dockerfile:145-145]()`
*   **Bake (Docker Bake)**: The high-level build command used in CI/CD to build multiple targets (api, console, scheduler) simultaneously.
    *   **Sources**: `[docker-bake.hcl:8-14]()`, `[.github/workflows/ci.yml:33-37]()`
*   **GEOS**: A C++ library for processing geometry, required by the PHP API for spatial operations (Service Zones, Geofencing).
    *   **Sources**: `[docker/Dockerfile:28-37]()`

### Natural Language to Code Entity: Infrastructure
Mapping deployment concepts to the `docker-compose` and `Dockerfile` definitions.

**Infrastructure Entity Mapping**
```mermaid
graph LR
    subgraph "Infrastructure Concept"
        DB["Relational Database"]
        CH["Key-Value Cache"]
        WS["WebSocket Server"]
        APP["PHP Application"]
    end

    subgraph "Docker Service Name"
        DB --> DB_S["database"]
        CH --> CH_S["cache"]
        WS --> WS_S["socket"]
        APP --> APP_S["application"]
    end

    DB_S -- "Uses Image" --> MYSQL["mysql:8.0-oracle"]
    CH_S -- "Uses Image" --> REDIS["redis:4-alpine"]
    WS_S -- "Uses Image" --> SC["socketcluster/socketcluster"]
    APP_S -- "Uses Image" --> FAPI["fleetbase/fleetbase-api"]

    style DB_S stroke-dasharray: 5 5
    style CH_S stroke-dasharray: 5 5
```
Sources: `[docker-compose.yml:3-12]()`, `[docker-compose.yml:28-29]()`, `[docker-compose.yml:87-88]()`

---

## Deployment & CI/CD Terms

| Term | Context | Reference |
| :--- | :--- | :--- |
| **GHA** | GitHub Actions; used for both CI (testing) and CD (deployment). | `[.github/workflows/ci.yml:1-3]()` |
| **Fargate** | The AWS serverless compute engine where the API and workers are deployed. | `[.github/workflows/cd.yml:122-122]()` |
| **ECR** | Amazon Elastic Container Registry; where Docker images are stored after `docker-bake`. | `[.github/workflows/cd.yml:60-63]()` |
| **ECS-Tool** | A custom CLI utility used to deploy task definitions and run migrations on AWS ECS. | `[.github/workflows/cd.yml:113-115]()` |

Sources: `[.github/workflows/cd.yml:1-135]()`, `[docker-bake.hcl:1-84]()`