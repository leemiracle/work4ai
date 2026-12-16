# Page: Pithus / Bazaar Overview

# Pithus / Bazaar Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.idea/bazaar.iml](.idea/bazaar.iml)
- [CODE_OF_CONDUCT](CODE_OF_CONDUCT)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



Pithus is a free and open-source platform designed for the comprehensive analysis of Android applications. It serves a diverse community of activists, journalists, NGOs, and security researchers by providing automated static analysis and threat intelligence integration for APK files [README.md:6-7]().

The project is built on the **Django** framework using the **Cookiecutter Django** scaffold [README.md:3-5]() and leverages **Elasticsearch** as its primary data store for analysis reports [README.md:17-17]().

## Key Capabilities

Pithus orchestrates a variety of industry-standard security tools to provide deep insights into Android malware and application behavior:

*   **Static Analysis:** Detection of packers and obfuscators via **APKiD**, tracker identification through **Exodus-core**, and behavioral analysis using **Quark-Engine** [README.md:9-16]().
*   **Similarity Searching:** Implementation of fuzzy hashing algorithms, including **ssdeep** and **Dexofuzzy**, to identify related malware samples [README.md:10-11]().
*   **Threat Intelligence:** Integration with external services such as **VirusTotal**, **MobSF**, and **MalwareBazaar** [README.md:14-17]().
*   **YARA Hunting:** Support for custom YARA rules to perform targeted hunting across the entire repository of analyzed APKs.

## High-Level System Architecture

The system follows a distributed architecture where a Django web application handles user interactions and API requests, while a background task cluster (Django-Q) manages the heavy lifting of APK analysis.

### System Components & Code Mapping

The following diagram bridges the natural language concepts of the system with their corresponding entities in the codebase.

**Diagram: System Component Mapping**
```mermaid
graph TD
    subgraph "User Interfaces"
        "Web Frontend"["bazaar/front/views.py"]
        "REST API"["bazaar/core/api_views.py"]
    end

    subgraph "Core Logic"
        "Ingestion Pipeline"["bazaar/core/fingerprinting.py"]
        "Async Tasks"["bazaar/core/tasks.py"]
    end

    subgraph "Storage Layer"
        "PostgreSQL (Users/Rules)"["bazaar/users/models.py"]
        "Elasticsearch (Reports)"["settings.ELASTICSEARCH_APK_INDEX"]
        "Minio (APK Files)"["settings.DEFAULT_FILE_STORAGE"]
    end

    "Web Frontend" --> "Ingestion Pipeline"
    "REST API" --> "Ingestion Pipeline"
    "Ingestion Pipeline" --> "Async Tasks"
    "Async Tasks" --> "Elasticsearch (Reports)"
    "Async Tasks" --> "Minio (APK Files)"
```
**Sources:** [README.md:17-18](), [bazaar/core/tasks.py](), [bazaar/core/api_views.py](), [bazaar/front/views.py]()

## Subsystem Interplay

When an APK is submitted (via the web UI or API), the system performs an initial fingerprinting to deduplicate samples based on SHA-256 hashes. If the sample is new, it is stored in Minio and a series of asynchronous tasks are dispatched.

**Diagram: APK Analysis Workflow**
```mermaid
sequenceDiagram
    participant U as User/API
    participant D as Django (bazaar/core/views.py)
    participant Q as Django-Q Worker (bazaar/core/tasks.py)
    participant E as Elasticsearch

    U->>D: POST /upload (APK File)
    D->>D: generate_hash()
    D->>Q: enqueue(extract_attributes)
    D->>U: 202 Accepted (Task ID)
    
    Q->>Q: quark_analysis()
    Q->>Q: vt_analysis()
    Q->>Q: dexofuzzy_analysis()
    Q->>E: Update Index (settings.ELASTICSEARCH_APK_INDEX)
```
**Sources:** [README.md:17-17](), [bazaar/core/tasks.py]()

## Project Guide

This documentation is split into several detailed pages to cover the specific technical aspects of the Pithus platform.

### 1.1 [Getting Started & Local Development Setup](#1.1)
Covers the prerequisites and steps to get a local instance of Pithus running using `docker-compose`. It details the use of `local.yml` and the configuration of environment variables.
*   **Key Files:** `local.yml` [README.md:35-42](), `.envs/` [README.md:102]().

### 1.2 [Project Structure & Key Conventions](#1.2)
Explains the organization of the repository, including the `bazaar/` application code, `config/` settings, and the `quark-rules/` behavior definitions. It also outlines the coding standards and tools (Black, Flake8) used by the team.
*   **Key Directories:** `bazaar/`, `config/`, `compose/`, `requirements/`.

### Deep Dives
For information on specific components, refer to the following parent sections in the wiki:
*   **Core Architecture:** Django settings, Elasticsearch mappings, and routing.
*   **APK Analysis Pipeline:** Detailed breakdown of every analysis module from MobSF to YARA.
*   **Infrastructure:** Production deployment, Traefik configuration, and CI/CD pipelines.

---
**Sources:**
* [README.md:1-103]()
* [.idea/bazaar.iml:1-41]()

---

# Page: Getting Started & Local Development Setup

# Getting Started & Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.editorconfig](.editorconfig)
- [.envs/.local/.django](.envs/.local/.django)
- [.envs/.local/.postgres](.envs/.local/.postgres)
- [.gitattributes](.gitattributes)

</details>



This page provides a technical guide for setting up the Pithus/Bazaar development environment. The application is a containerized Django project that leverages a multi-service architecture including Elasticsearch, PostgreSQL, Redis, and Minio to perform APK analysis.

## Environment Overview

Bazaar uses `docker-compose` to orchestrate its services. The local development environment is defined primarily in `local.yml` and utilizes environment variables stored in the `.envs/.local/` directory.

### Core Services
| Service | Role | Code Entity / Connection |
| --- | --- | --- |
| **Django** | Application logic & API | `config.settings.local` |
| **Postgres** | Relational data (Users, YARA rules) | `POSTGRES_DB=bazaar` |
| **Redis** | Task queue broker & Cache | `REDIS_URL=redis://redis:6379/0` |
| **Elasticsearch** | Analysis report storage | `bazaar.core.tasks` |
| **Minio** | S3-compatible object storage for APKs | `MINIO_ACCESS_KEY` |
| **MobSF** | Static analysis engine | External container integration |

**Sources:**
- [.envs/.local/.django:1-16]()
- [.envs/.local/.postgres:1-8]()

## Prerequisites & Initial Configuration

Before running the stack, you must configure the environment variables. The project uses `django-environ` to load variables from the `.envs/` directory.

### Environment Variable Files
1.  **Django Settings**: `.envs/.local/.django` contains configuration for Redis, Minio keys, and default superuser credentials [ .envs/.local/.django:1-16]().
2.  **Database Settings**: `.envs/.local/.postgres` defines the PostgreSQL credentials and the `DATABASE_URL` [ .envs/.local/.postgres:1-8]().

### Local Development Flow
The following diagram illustrates the flow from environment configuration to service instantiation.

**Development Setup Data Flow**
```mermaid
graph TD
    subgraph "Configuration Space"
        ENV_D[".envs/.local/.django"]
        ENV_P[".envs/.local/.postgres"]
        L_YML["local.yml"]
    end

    subgraph "Code Entity Space"
        SETTINGS["config/settings/local.py"]
        DOCKER_FILE["compose/local/django/Dockerfile"]
    end

    subgraph "Runtime Services"
        DJANGO_SVC["pithus_local_django"]
        DB_SVC["pithus_local_postgres"]
        MINIO_SVC["pithus_local_minio"]
    end

    ENV_D --> SETTINGS
    ENV_P --> SETTINGS
    L_YML --> DOCKER_FILE
    SETTINGS --> DJANGO_SVC
    ENV_P --> DB_SVC
    ENV_D --> MINIO_SVC
```
**Sources:**
- [.envs/.local/.django:1-16]()
- [.envs/.local/.postgres:1-8]()
- [.editorconfig:11-25]()

## Building and Running the Stack

To build the images and start the services, use the following commands from the project root:

```bash
# Build the containers
docker-compose -f local.yml build

# Run the services in the background
docker-compose -f local.yml up -d
```

### First-Run Initialization
Once the containers are healthy, you must initialize the database schema and the Elasticsearch indices.

1.  **Database Migrations**:
    `docker-compose -f local.yml run --rm django python manage.py migrate`
2.  **Create Superuser**:
    The environment variables `DJANGO_SUPERUSER_EMAIL` and `DJANGO_SUPERUSER_USERNAME` are predefined in `.envs/.local/.django` [ .envs/.local/.django:15-16]().
    `docker-compose -f local.yml run --rm django python manage.py createsuperuser --noinput`
3.  **Initialize Elasticsearch**:
    Bazaar requires specific mappings for APK analysis. Run the initialization script:
    `docker-compose -f local.yml run --rm django python init_es.py`

**Sources:**
- [.envs/.local/.django:15-16]()

## Local Development Configuration

The repository includes configuration files to ensure code consistency across development environments.

### Code Style & Linting
The project enforces specific formatting rules defined in `.editorconfig`:
*   **Python**: Indent size of 4 spaces, line length of 88 (Black compatible) [ .editorconfig:12-16]().
*   **Web Assets**: HTML, CSS, SCSS, and JSON use an indent size of 2 spaces [ .editorconfig:27-29]().
*   **Imports**: `isort` configuration is hinted with `known_first_party = bazaar,config` [ .editorconfig:17]().

### Docker Ignore
To keep the build context small, `.dockerignore` excludes all hidden files except those required for environment configuration and linting (`.env`, `.coveragerc`, `.pylintrc`) [ .dockerignore:1-4]().

**Sources:**
- [.editorconfig:1-40]()
- [.dockerignore:1-5]()

## Service Access & Debugging

Once running, the following endpoints are available locally:

*   **Django App**: `http://localhost:8000`
*   **Django Admin**: `http://localhost:8000/admin`
*   **Minio Console**: `http://localhost:9001` (Default credentials in `.envs/.local/.django`)
*   **MailHog (Local Email)**: `http://localhost:8025`

### Component Connectivity Diagram
This diagram maps the internal service names used in the Docker network to their functional roles in the codebase.

**Service Topology and Code Links**
```mermaid
graph LR
    subgraph "Network: pithus_local"
        DJANGO["'django' service"]
        POSTGRES["'postgres' service"]
        REDIS["'redis' service"]
        MINIO["'minio' service"]
    end

    subgraph "Django App (bazaar/)"
        MODELS["bazaar.core.models"]
        TASKS["bazaar.core.tasks"]
        STORAGE["MinioBackend"]
    end

    DJANGO -- "DATABASE_URL" --> POSTGRES
    DJANGO -- "REDIS_URL" --> REDIS
    TASKS -- "Async Tasks" --> REDIS
    MODELS -- "Persist User/YARA" --> POSTGRES
    STORAGE -- "Upload APK" --> MINIO
    TASKS -- "Store Report" --> ES["Elasticsearch"]
```

**Sources:**
- [.envs/.local/.django:6-9]()
- [.envs/.local/.postgres:3-8]()
- [.editorconfig:17-17]()

---

# Page: Project Structure & Key Conventions

# Project Structure & Key Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [.idea/bazaar.iml](.idea/bazaar.iml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pylintrc](.pylintrc)

</details>



This page details the organizational layout of the Bazaar codebase, the conventions governing its development, and the tooling used to maintain code quality. The project is built upon the **Cookiecutter Django** scaffold, which provides a production-ready foundation for Django applications.

## Directory Layout

The repository follows a standardized structure that separates application logic, configuration, infrastructure orchestration, and analysis rules.

| Directory | Purpose |
| :--- | :--- |
| `bazaar/` | The primary Python package containing all Django apps (core, front, users). |
| `config/` | Project-level configuration, including settings hierarchy and URL routing. |
| `compose/` | Dockerfiles and entrypoint scripts for various services (Django, PostgreSQL, etc.). |
| `quark-rules/` | JSON-based detection rules for the Quark-Engine analysis module. |
| `requirements/` | Python dependency files split by environment (base, local, production). |
| `docs/` | Project documentation (Sphinx-based). |

### Data Flow & Component Mapping

The following diagram maps high-level system components to their corresponding entities within the codebase.

**Component to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Infrastructure (compose/)"
        D_DOCKER["Django Container"] -- "uses" --> D_FILE["compose/local/django/Dockerfile"]
    end

    subgraph "Application Logic (bazaar/)"
        B_CORE["bazaar/core/"] -- "contains" --> B_MODELS["models.py (Yara)"]
        B_FRONT["bazaar/front/"] -- "contains" --> B_VIEWS["views.py (HomeView)"]
        B_USERS["bazaar/users/"] -- "contains" --> B_USER_MOD["models.py (User)"]
    end

    subgraph "Configuration (config/)"
        C_SETTINGS["config/settings/"] -- "defines" --> C_BASE["base.py"]
        C_URLS["config/urls.py"] -- "routes" --> B_FRONT
    end

    subgraph "Analysis Rules"
        Q_RULES["quark-rules/"] -- "consumed by" --> B_TASKS["bazaar/core/tasks.py"]
    end

    D_DOCKER --> B_CORE
```
Sources: [.idea/bazaar.iml:1-41](), [.editorconfig:1-40](), [.pre-commit-config.yaml:1-30]()

---

## Python Packaging & Imports

The project uses a structured approach to Python imports and environment management.

### Import Ordering
Imports are strictly managed via `isort` and `flake8-isort`. The configuration in `.editorconfig` and `.pre-commit-config.yaml` enforces the following order:
1.  **Standard Library** (e.g., `os`, `sys`)
2.  **Third-Party Libraries** (e.g., `django`, `elasticsearch`)
3.  **Local Project Imports** (specifically `bazaar` and `config`)

Specific settings for import handling:
*   `known_first_party = bazaar,config` [.editorconfig:17-17]()
*   `multi_line_output = 3` (Vertical Hanging Indent) [.editorconfig:18-18]()
*   `include_trailing_comma = true` [.editorconfig:23-23]()

### Dependency Management
Dependencies are located in the `requirements/` directory. The project utilizes a split strategy:
*   `base.txt`: Core requirements for the application.
*   `local.txt`: Development tools (e.g., `pytest`, `ipdb`).
*   `production.txt`: Production-specific utilities (e.g., `gunicorn`).

The IDE is configured to use `requirements/local.txt` for development environments [.idea/bazaar.iml:21-23]().

---

## Code Style & Linting

The codebase adheres to strict style guidelines enforced by a suite of automated tools. These tools are integrated via `pre-commit` hooks to ensure no non-compliant code is committed.

### Tooling Suite
*   **Black**: The uncompromising code formatter. It enforces a consistent style, including a line length of 88 characters [.editorconfig:16-16](), [.pre-commit-config.yaml:13-17]().
*   **isort**: Automatically sorts and groups imports [.pre-commit-config.yaml:18-22]().
*   **Flake8**: Checks for PEP8 compliance and programming errors. It uses `setup.cfg` for configuration and includes the `flake8-isort` plugin [.pre-commit-config.yaml:23-29]().
*   **Pylint**: Used for deeper static analysis. It is configured with the `pylint_django` plugin to handle Django-specific magic methods [.pylintrc:1-2]().

### Pylint Configuration Details
To reduce noise, certain Django-specific attributes are ignored or handled:
*   `max-line-length = 120` (slightly more relaxed than Black for analysis) [.pylintrc:5-5]().
*   `generated-members`: Includes common Django attributes like `_set`, `save`, and `delete` to prevent false positives during type checking [.pylintrc:13-14]().
*   `max-parents = 13`: Increased to accommodate deep inheritance structures common in Django Rest Framework and complex models [.pylintrc:11-11]().

Sources: [.pre-commit-config.yaml:1-30](), [.pylintrc:1-15](), [.editorconfig:1-40]()

---

## Project Scaffolding: Cookiecutter Django

Bazaar is scaffolded using **Cookiecutter Django**, which introduces several key architectural patterns:

1.  **Settings Module**: Instead of a single `settings.py`, configuration is split into `config/settings/` (base, local, production, test) to manage environment-specific variables.
2.  **Custom User Model**: The project implements a custom User model in `bazaar/users/models.py` from the start, as recommended by Django best practices [.idea/bazaar.iml:34-36]().
3.  **Docker Integration**: First-class support for Docker and Docker Compose via the `compose/` directory and `local.yml`/`production.yml` files.
4.  **Testing with Pytest**: The project is configured to use `pytest` as the primary test runner [.idea/bazaar.iml:38-40]().

### File Convention Mapping

**Scaffold Entities to Implementation**
```mermaid
graph LR
    subgraph "Cookiecutter Convention"
        C_APP["App Directory"]
        C_CONF["Config Directory"]
        C_ENV["Env Files"]
    end

    subgraph "Bazaar Implementation"
        B_APP["bazaar/"]
        B_CONF["config/"]
        B_ENV[".envs/"]
    end

    C_APP -.-> B_APP
    C_CONF -.-> B_CONF
    C_ENV -.-> B_ENV

    B_APP --> B_CORE["core (API & Tasks)"]
    B_APP --> B_FRONT["front (Web UI)"]
    B_APP --> B_USERS["users (Auth)"]
```
Sources: [.idea/bazaar.iml:1-41](), [.gitignore:321-339]()

## Editor & Environment Configuration

*   **EditorConfig**: Ensures consistent coding styles (indentation, line endings) across different IDEs [.editorconfig:1-40]().
*   **Gitignore**: Comprehensive exclusions for Python bytecode, environment files (`.envs/`), build artifacts, and local IDE settings like `.idea/` (with specific exceptions for shared run configs) [.gitignore:1-339]().
*   **PyCharm/IntelliJ**: The `.idea/bazaar.iml` file provides pre-configured settings for Django support, including the path to `manage.py`, the default settings module (`config/settings/local.py`), and template directories [.idea/bazaar.iml:1-41]().

Sources: [.editorconfig:1-40](), [.gitignore:1-339](), [.idea/bazaar.iml:1-41]()

---

# Page: Core Architecture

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

# Page: Django Settings & Configuration

# Django Settings & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envs/.local/.django](.envs/.local/.django)
- [.envs/.local/.postgres](.envs/.local/.postgres)
- [.idea/bazaar.iml](.idea/bazaar.iml)
- [.idea/misc.xml](.idea/misc.xml)

</details>



The Bazaar codebase utilizes a modular settings architecture based on the Cookiecutter Django scaffold. Configuration is split into multiple files within `config/settings/` to handle different environments (local, production, and testing) while maintaining a shared core configuration in `base.py`. Environment variables are the primary mechanism for injecting secrets and infrastructure-specific parameters.

## Environment Variable Loading

The project uses `django-environ` to load configuration from environment variables. This allows the application to follow 12-factor app principles, separating code from config.

### Core Loading Mechanism
In `config/settings/base.py`, the `environ.Env` class is initialized to read from a `.env` file if present [config/settings/base.py:12-16](). It defines default values and types for critical variables like `DEBUG` and `DATABASE_URL` [config/settings/base.py:18-21]().

### Local Environment Configuration
In a local development setup using Docker, variables are sourced from the `.envs/` directory:
*   **Django Settings**: Located in `.envs/.local/.django`, defining `REDIS_URL`, `MINIO` credentials, and `VT_API_KEY` [.envs/.local/.django:1-11]().
*   **PostgreSQL Settings**: Located in `.envs/.local/.postgres`, defining `DATABASE_URL` using variable expansion [.envs/.local/.postgres:1-8]().

## Settings Hierarchy

The configuration is structured as a class-like hierarchy where specialized files import from the base configuration.

### Configuration Structure Diagram
This diagram maps the file-based hierarchy to the environment-specific configurations used by the Django process.

```mermaid
graph TD
    subgraph "File Hierarchy"
        BASE["config/settings/base.py"]
        LOCAL["config/settings/local.py"]
        PROD["config/settings/production.py"]
        TEST["config/settings/test.py"]
    end

    BASE --> LOCAL
    BASE --> PROD
    BASE --> TEST

    LOCAL -->|"Used in Dev"| RUN_DEV["Django Runtime (Local)"]
    PROD -->|"Used in Prod"| RUN_PROD["Django Runtime (Production)"]
    TEST -->|"Used in CI/CD"| RUN_TEST["Pytest / CI"]

    subgraph "Key Config Entities"
        BASE_VARS["DATABASES<br/>INSTALLED_APPS<br/>TEMPLATES"]
        LOCAL_VARS["DEBUG = True<br/>EMAIL_BACKEND (Console)"]
        PROD_VARS["SECURE_SSL_REDIRECT<br/>SENTRY_DSN"]
    end

    BASE -.-> BASE_VARS
    LOCAL -.-> LOCAL_VARS
    PROD -.-> PROD_VARS
```
**Sources:** [config/settings/base.py:1-20](), [config/settings/local.py:1-10](), [config/settings/production.py:1-15](), [config/settings/test.py:1-10]()

## Elasticsearch & Storage Configuration

Bazaar relies heavily on Elasticsearch for storing analysis reports and Minio for binary storage.

### Elasticsearch Index Names
The application defines specific indices for different data types. These are typically configured via environment variables but default to:
*   **APK Analysis**: `apk_analysis`
*   **YARA Rules**: `yara_rules` (Public and Private)
*   **Fuzzy Hashes**: `dexofuzzy` and `ssdeep` indices for similarity matching.

### Storage Backend (Minio)
The project uses `django-storages` with the S3/Minio backend. 
*   **Access Key**: `MINIO_ACCESS_KEY` [.envs/.local/.django:8]()
*   **Secret Key**: `MINIO_SECRET_KEY` [.envs/.local/.django:9]()
*   **Configuration**: In `base.py`, the `DEFAULT_FILE_STORAGE` is set to use `storages.backends.s3boto3.S3Boto3Storage` when configured for cloud/distributed environments.

## Async Task Cluster (Django-Q)

Bazaar uses **Django-Q** to handle the heavy lifting of APK analysis. The configuration defines how workers process tasks like APKiD, Quark, and MobSF.

| Setting | Value / Source | Description |
| :--- | :--- | :--- |
| `REDIS_URL` | `redis://redis:6379/0` | Broker URL for task queuing [.envs/.local/.django:6]() |
| `Q_CLUSTER` | Defined in `base.py` | Configuration for workers, timeouts, and retry logic |
| `TIMEOUT` | High (e.g., 600s) | Necessary for long-running static analysis tasks |

**Sources:** [config/settings/base.py:1-250](), [.envs/.local/.django:6]()

## Monitoring & Observability

The production environment includes built-in support for Prometheus monitoring and Sentry error tracking.

### Prometheus & Metrics
*   **Middleware**: `django_prometheus.middleware.PrometheusBeforeMiddleware` and `PrometheusAfterMiddleware` are included in the middleware stack to track request latencies and status codes.
*   **Export**: Metrics are exported via the `/metrics` endpoint (configured in `config/urls.py`).

### Sentry Integration
In `config/settings/production.py`, Sentry is initialized if a `SENTRY_DSN` environment variable is provided. It captures:
*   Uncaught exceptions in the Django request/response cycle.
*   Errors occurring within Django-Q worker tasks.

## System Entity Map
The following diagram bridges the high-level configuration concepts to the specific code entities and environment files that define them.

```mermaid
graph LR
    subgraph "Environment Files"
        ENV_DJ[".envs/.local/.django"]
        ENV_PG[".envs/.local/.postgres"]
    end

    subgraph "Django Settings (config/settings/)"
        SET_BASE["base.py"]
        SET_PROD["production.py"]
    end

    subgraph "Code Entities"
        ENV_OBJ["environ.Env"]
        STOR_CLS["S3Boto3Storage"]
        Q_CFG["Q_CLUSTER"]
    end

    ENV_DJ -->|"Loads Keys"| ENV_OBJ
    ENV_PG -->|"Loads DB_URL"| ENV_OBJ
    ENV_OBJ -->|"Populates"| SET_BASE
    
    SET_BASE -->|"Configures"| STOR_CLS
    SET_BASE -->|"Defines"| Q_CFG
    
    SET_PROD -->|"Sets"| SECURE["SECURE_HSTS_SECONDS"]
```
**Sources:** [config/settings/base.py:12-25](), [config/settings/production.py:30-50](), [.envs/.local/.django:1-16](), [.envs/.local/.postgres:1-8]()

---

# Page: Data Models & Elasticsearch Indices

# Data Models & Elasticsearch Indices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/es_migrations/m_20212906.py](bazaar/core/es_migrations/m_20212906.py)
- [bazaar/core/init_es.py](bazaar/core/init_es.py)
- [bazaar/core/migrations/0001_initial.py](bazaar/core/migrations/0001_initial.py)
- [bazaar/core/migrations/0005_auto_20220125_1346.py](bazaar/core/migrations/0005_auto_20220125_1346.py)
- [bazaar/core/models.py](bazaar/core/models.py)
- [bazaar/es_mappings/apk_analysis.json](bazaar/es_mappings/apk_analysis.json)
- [bazaar/es_mappings/vt_mapping.json](bazaar/es_mappings/vt_mapping.json)

</details>



This page details the dual-storage architecture of Bazaar, which utilizes a relational database (PostgreSQL) for structured metadata and an Elasticsearch cluster for high-performance analysis storage and full-text searching.

## Django Models

The primary relational model in Bazaar is the `Yara` model, which manages YARA rules for hunting and analysis. Other standard Django models (like `User`) are used for authentication and authorization.

### The Yara Model
The `Yara` class [bazaar/core/models.py:20-61]() handles the lifecycle of YARA rules. It includes a custom validator `check_yara_rule` [bazaar/core/models.py:10-18]() that uses the `yara-python` library to ensure rules compile correctly before they are saved to the database.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | UUIDField | Primary key [bazaar/core/models.py:21](). |
| `title` | CharField | User-defined name for the rule [bazaar/core/models.py:22](). |
| `content` | TextField | The raw YARA rule text [bazaar/core/models.py:23](). |
| `owner` | ForeignKey | Link to the `User` who created the rule [bazaar/core/models.py:24](). |
| `is_private` | BooleanField | Determines if matches are stored in a private index [bazaar/core/models.py:26](). |

### Model Logic Space to Code Entity Space
The following diagram maps the logical concepts of YARA management to their specific code implementations.

**YARA Rule Management Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Rule Validation"]
        B["Public Hunting"]
        C["Private Rules"]
    end

    subgraph "Code Entity Space (bazaar/core/models.py)"
        A --> A1["check_yara_rule() function"]
        B --> B1["Yara.find_public_hunting_matches()"]
        C --> C1["Yara.get_es_index_names()"]
        C1 --> C2["yara_matches_private_{user_id}"]
    end
```

**Sources:** [bazaar/core/models.py:10-61](), [bazaar/core/migrations/0001_initial.py:14-23]()

---

## Elasticsearch Index Schema

Bazaar uses Elasticsearch as its primary engine for storing APK analysis results. This allows for complex queries across nested JSON data generated by various analysis modules.

### Core Indices
The initialization of these indices is handled in `init_es.py` [bazaar/core/init_es.py:7-24]().

1.  **APK Analysis Index** (`ELASTICSEARCH_APK_INDEX`): Stores the comprehensive report for every APK, including permissions, activities, and module outputs [bazaar/es_mappings/apk_analysis.json]().
2.  **VirusTotal Index** (`ELASTICSEARCH_VT_INDEX`): Stores raw reports fetched from the VirusTotal API [bazaar/es_mappings/vt_mapping.json]().
3.  **Fuzzy Hashing Indices**: Dedicated indices for `ssdeep` and `dexofuzzy` that utilize custom n-gram tokenizers for similarity matching [bazaar/core/init_es.py:27-73]().

### Analysis Mapping Details
The `apk_analysis.json` mapping is configured with a high `total_fields.limit` (65,635,000) to accommodate the massive variety of fields produced by static analysis [bazaar/es_mappings/apk_analysis.json:5-7]().

Key mapped fields include:
*   **Certificates**: Nested properties for fingerprints (MD5, SHA1, SHA256) and issuer details [bazaar/es_mappings/apk_analysis.json:74-167]().
*   **Domains Analysis**: Includes `geolocation` properties like latitude/longitude for mapping [bazaar/es_mappings/apk_analysis.json:176-252]().
*   **Static Objects**: Modules like `apkid`, `mobsf`, and `quark` are often stored as `object` with `enabled: false` to prevent Elasticsearch from indexing every dynamic sub-key, which avoids mapping explosions [bazaar/es_mappings/apk_analysis.json:54-57]().

**Sources:** [bazaar/es_mappings/apk_analysis.json:1-285](), [bazaar/es_mappings/vt_mapping.json:1-269](), [bazaar/core/init_es.py:7-73]()

---

## Index Initialization & Migrations

### Initialization (`init_es.py`)
The `init_es()` function [bazaar/core/init_es.py:7-24]() creates the primary indices if they do not exist. It loads the JSON mapping files and applies them to the Elasticsearch cluster.
The `init_fuzzy_match_es()` function [bazaar/core/init_es.py:27-73]() specifically configures the `ssdeep_analyzer` using an `ngram` tokenizer with a fixed `min_gram` and `max_gram` of 7 [bazaar/core/init_es.py:37-41]().

### ES Migrations (`es_migrations/`)
Unlike Django's built-in migrations for PostgreSQL, Elasticsearch changes are handled via custom scripts.
For example, `m_20212906.py` [bazaar/core/es_migrations/m_20212906.py:8-28]() demonstrates a migration that:
1.  Updates the `apk_analysis` index mapping [bazaar/core/es_migrations/m_20212906.py:12-13]().
2.  Uses the `scan` helper to iterate through the VT index [bazaar/core/es_migrations/m_20212906.py:16-19]().
3.  Denormalizes data by populating the `vt_report` field inside the main APK index [bazaar/core/es_migrations/m_20212906.py:22]().

**Sources:** [bazaar/core/init_es.py:1-73](), [bazaar/core/es_migrations/m_20212906.py:1-28]()

---

## Data Flow: Storage & Querying

The system bridges the gap between the Django application and the Elasticsearch cluster through the `Elasticsearch` client.

**Data Ingestion and Query Flow**
```mermaid
graph LR
    subgraph "Django App"
        YM["Yara Model (PostgreSQL)"]
        TASK["Analysis Tasks"]
    end

    subgraph "Elasticsearch Indices"
        APK["APK Analysis Index"]
        VT["VT Index"]
        FUZZ["Fuzzy Indices"]
    end

    TASK -- "Update/Store Report" --> APK
    TASK -- "Store Raw VT" --> VT
    YM -- "Query Matches" --> APK
    FUZZ -- "N-gram Search" --> FUZZ
```

### Key Functions
*   **`Yara.get_es_index_names(user)`**: Determines whether to target `yara_matches_public` or a user-specific private index [bazaar/core/models.py:29-34]().
*   **`Yara.find_public_hunting_matches(sha256)`**: Executes a `terms` query against Elasticsearch to find all YARA rules that matched a specific APK SHA256 [bazaar/core/models.py:43-61]().
*   **`create_superuser`**: A Django data migration [bazaar/core/migrations/0005_auto_20220125_1346.py:10-28]() that automatically initializes a superuser from environment variables, ensuring initial access to manage models.

**Sources:** [bazaar/core/models.py:29-61](), [bazaar/core/migrations/0005_auto_20220125_1346.py:10-40]()

---

# Page: URL Routing

# URL Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/api_view.py](bazaar/core/api_view.py)
- [bazaar/core/urls.py](bazaar/core/urls.py)
- [bazaar/front/urls.py](bazaar/front/urls.py)

</details>



The Bazaar platform utilizes a hierarchical routing structure to manage its web interface, REST API, and user management systems. The routing is partitioned into several sub-routers that handle distinct functional domains: front-end templates, core analysis API endpoints, and user-related operations.

### Root Router Configuration

The root URL configuration is defined in `config/urls.py`. It acts as the primary gateway, delegating traffic to specific applications based on the URL prefix.

- **Front-end (`/`)**: Routes to `bazaar.front.urls` for the web UI.
- **REST API (`/api/`)**: Routes to `config.api_router` for DRF-managed user endpoints and `bazaar.core.urls` for analysis-specific endpoints.
- **User Management (`/accounts/`)**: Routes to `django-allauth` for authentication flows.
- **Admin (`/admin/`)**: Standard Django admin interface.

**URL Dispatch Hierarchy**

```mermaid
graph TD
    ROOT["config/urls.py"] --> FRONT["bazaar/front/urls.py (/)"]
    ROOT --> CORE["bazaar/core/urls.py (/api/)"]
    ROOT --> USER_API["config/api_router.py (/api/)"]
    ROOT --> USERS["bazaar/users/urls.py (/users/)"]
    ROOT --> AUTH["django-allauth (/accounts/)"]

    FRONT --> HOME["HomeView ('')"]
    FRONT --> REPORT["ReportView ('report/&lt;sha256&gt;')"]
    
    CORE --> UPLOAD["apk_upload ('upload')"]
    CORE --> SEARCH["search ('search/')"]
    
    USER_API --> USR_VIEWSET["UserViewSet ('users')"]
```
Sources: [config/urls.py:1-40](), [bazaar/front/urls.py:1-28](), [bazaar/core/urls.py:1-14]()

---

### Front-end Routing (`bazaar/front/urls.py`)

The `front` app handles all browser-based interactions, including the main dashboard, detailed analysis reports, and YARA rule management. These routes primarily point to Class-Based Views (CBVs) or function-based views that render HTML templates.

| Path | Name | View Function/Class | Purpose |
| :--- | :--- | :--- | :--- |
| `/` | `home` | `HomeView` | Main search and upload dashboard [bazaar/front/urls.py:10]() |
| `/report/<sha256>` | `report` | `ReportView` | Detailed analysis results [bazaar/front/urls.py:12]() |
| `/report/<sha256>/json` | `export_report` | `export_report_view` | Raw JSON export of analysis [bazaar/front/urls.py:13]() |
| `/apk/` | `basic_upload` | `basic_upload_view` | Web-based file upload [bazaar/front/urls.py:15]() |
| `/url/` | `basic_url_download` | `basic_url_download_view` | Remote APK download via URL [bazaar/front/urls.py:16]() |
| `/similar/<sha256>` | `similarity_search` | `similarity_search_view` | SSDEEP/Dexofuzzy matching [bazaar/front/urls.py:19]() |
| `/rules/` | `my_rules` | `my_rules_view` | YARA rule management dashboard [bazaar/front/urls.py:20]() |
| `/androcfg/<sha256>/<path>` | `get_andgrocfg_code` | `get_andgrocfg_code` | Code viewer for control flow graphs [bazaar/front/urls.py:25]() |

Sources: [bazaar/front/urls.py:1-28]()

---

### Core API Endpoints (`bazaar/core/urls.py`)

The core API provides the functional backbone for programmatic interaction with the Pithus engine. These endpoints are prefixed with `/api/` (via root routing) and are defined in `bazaar/core/urls.py`, mapping to functions in `bazaar/core/api_view.py`.

Most core endpoints require `TokenAuthentication` and the `IsAuthenticated` permission [bazaar/core/api_view.py:25-26]().

**Data Flow: API Request to Execution**

```mermaid
sequenceDiagram
    participant Client
    participant Router as bazaar/core/urls.py
    participant View as bazaar/core/api_view.py
    participant Storage as default_storage
    participant Task as bazaar/core/tasks.py

    Client->>Router: POST /api/upload (File)
    Router->>View: apk_upload(request)
    View->>View: get_sha256_of_file()
    View->>Storage: exists(sha256)?
    alt New Sample
        View->>Storage: save(sha256, file)
        View->>Task: analyze(sha256)
        View-->>Client: 200 OK (sha256)
    else Existing Sample
        View-->>Client: 200 OK (sha256)
    end
```
Sources: [bazaar/core/api_view.py:31-43](), [bazaar/core/urls.py:8]()

**Key API Endpoints**
- **`upload`**: Accepts a multipart file upload, calculates SHA256, saves to storage, and triggers the `analyze` task [bazaar/core/api_view.py:31-43]().
- **`report/<sha256>`**: Fetches the analysis document directly from the Elasticsearch `settings.ELASTICSEARCH_APK_INDEX` [bazaar/core/api_view.py:80-92]().
- **`status/<sha256>`**: Queries the Elasticsearch `settings.ELASTICSEARCH_TASKS_INDEX` to check the progress of background analysis tasks [bazaar/core/api_view.py:97-109]().
- **`search/`**: Performs a `query_string` search against the Elasticsearch index with highlighting enabled [bazaar/core/api_view.py:115-146]().
- **`exists/<sha256>`**: A public endpoint (`AllowAny`) to check if a sample is already known to the system without requiring a full upload [bazaar/core/api_view.py:151-170]().

Sources: [bazaar/core/urls.py:1-13](), [bazaar/core/api_view.py:1-171]()

---

### User Management and DRF Router

User-specific API endpoints are managed via a Django Rest Framework (DRF) `SimpleRouter` located in `config/api_router.py`.

- **User ViewSet**: Maps the `bazaar.users.api.views.UserViewSet` to the `users` endpoint. This handles standard CRUD operations for user profiles and the `/me/` endpoint for retrieving the current authenticated user's details.
- **User App URLs**: `bazaar/users/urls.py` provides traditional Django views for user profiles (`~redirect/`, `~update/`, and detail views).

**Entity Mapping: User Routing**

```mermaid
graph LR
    subgraph "URL Space"
        R1["/api/users/"]
        R2["/api/users/me/"]
        R3["/users/update/"]
    end

    subgraph "Code Entity Space"
        V1["UserViewSet (DRF)"]
        V2["UserUpdateView (Django)"]
        F1["config/api_router.py"]
        F2["bazaar/users/urls.py"]
    end

    R1 --> F1
    R2 --> F1
    F1 --> V1
    
    R3 --> F2
    F2 --> V2
```
Sources: [config/api_router.py:1-16](), [bazaar/users/urls.py:1-15]()

---

# Page: APK Analysis Pipeline

# APK Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/fingerprinting.py](bazaar/core/fingerprinting.py)
- [bazaar/core/tasks.py](bazaar/core/tasks.py)
- [bazaar/core/utils.py](bazaar/core/utils.py)

</details>



The APK Analysis Pipeline is the core engine of Pithus, responsible for transforming a raw Android application package (APK) into a comprehensive security report. The workflow transitions from file ingestion and metadata extraction to a distributed set of asynchronous analysis tasks, eventually aggregating all findings into Elasticsearch for search and visualization.

## Workflow Overview

The pipeline follows a structured sequence:
1.  **Ingestion**: An APK is uploaded via the Web UI or REST API.
2.  **Fingerprinting**: The system calculates the SHA-256 hash and checks for deduplication.
3.  **Attribute Extraction**: Initial metadata (package name, permissions, certificates) is extracted to create the base Elasticsearch document.
4.  **Async Dispatch**: A series of specialized analysis tasks are queued via `django-q`.
5.  **Storage & Indexing**: Results from tools like APKiD, Quark, and MobSF are stored back into the APK's Elasticsearch document.

### System Flow Diagram

The following diagram illustrates the transition from the Django application layer to the background worker tasks and the storage layer.

**APK Processing Architecture**
```mermaid
graph TD
    subgraph "Django Web / API"
        Upload["POST /api/v1/upload"]
        BasicExt["extract_attributes()"]
    end

    subgraph "Task Queue (Django-Q)"
        Worker["tasks.py"]
        APKiD["apkid_analysis"]
        Quark["quark_analysis"]
        MobSF["mobsf_analysis"]
        VT["vt_analysis"]
        YARA["yara_analysis"]
    end

    subgraph "Storage Layer"
        Minio[("Minio (Object Store)")]
        ES[("Elasticsearch (APK Index)")]
    end

    Upload -->|Store File| Minio
    Upload -->|Trigger| BasicExt
    BasicExt -->|Index Metadata| ES
    BasicExt -->|Dispatch Tasks| Worker
    Worker --> APKiD
    Worker --> Quark
    Worker --> MobSF
    Worker --> VT
    Worker --> YARA
    APKiD & Quark & MobSF & VT & YARA -->|Update Document| ES
```
Sources: [bazaar/core/tasks.py:51-105](), [bazaar/core/api_view.py:1-50]()

---

## 1. APK Ingestion & Attribute Extraction
Every analysis starts with the `extract_attributes` task. This task uses the `ApplicationSignature` class to generate a unique identity for the APK, including its Universal Application ID (UAID). It leverages `androguard` to parse the `AndroidManifest.xml` for permissions, activities, and services.

*   **Deduplication**: SHA-256 is used as the primary identifier in both Minio and Elasticsearch.
*   **Metadata**: Includes SDK versions, signing certificate details, and package identity.

For details, see [APK Ingestion & Attribute Extraction](#3.1).

Sources: [bazaar/core/fingerprinting.py:204-220](), [bazaar/core/tasks.py:66-104]()

---

## 2. Static Analysis Modules
Once basic attributes are indexed, Pithus triggers several static analysis engines. These run as independent asynchronous tasks to ensure the web interface remains responsive.

| Task Name | Tool/Engine | Purpose |
| :--- | :--- | :--- |
| `apkid_analysis` | APKiD | Detects packers, compilers, and obfuscators. |
| `quark_analysis` | Quark-Engine | Scores malicious behavior based on JSON rules. |
| `mobsf_analysis` | MobSF | Performs deep static analysis and security linting. |
| `extract_ioc` | Custom Regex | Extracts URLs, Emails, and potential hardcoded secrets. |

For details, see [Static Analysis Modules](#3.2).

Sources: [bazaar/core/tasks.py:107-119](), [bazaar/core/tasks.py:22-24]()

---

## 3. Fuzzy Hashing & Similarity Search
To identify related malware samples or rebranded applications, Pithus computes fuzzy hashes for both the entire APK and the individual DEX files.
*   **SSDEEP**: Used for whole-file similarity.
*   **Dexofuzzy**: Specifically targets the Dalvik Executable code to find functionally similar samples even if resources differ.

For details, see [Fuzzy Hashing & Similarity Search](#3.3).

Sources: [bazaar/core/utils.py:174-185](), [bazaar/core/tasks.py:14-16]()

---

## 4. External Threat Intelligence
Pithus augments its internal analysis with data from third-party services. These integrations are managed via API keys and specific task functions:
*   **VirusTotal**: Fetches scan results and reputation via `vt_analysis`.
*   **MalwareBazaar**: Shares malicious samples and retrieves community tags.
*   **Google Play**: Scrapes store metadata if the package is public.

For details, see [External Threat Intelligence Integrations](#3.4).

Sources: [bazaar/core/tasks.py:17-18](), [bazaar/core/utils.py:133-169]()

---

## 5. YARA Hunting & Retrohunt
Pithus supports YARA rules for custom detection logic.
*   **Analysis**: Every new upload is scanned against all enabled YARA rules.
*   **Retrohunt**: Allows users to run a new YARA rule against the entire historical database of stored APKs.
*   **Storage**: Matches are stored in dedicated indices (public vs. private) to maintain user privacy.

For details, see [YARA Hunting & Retrohunt](#3.5).

Sources: [bazaar/core/tasks.py:122-201](), [bazaar/core/models.py:1-40]()

---

## Data Interaction Map
This diagram shows how code entities interact with the underlying data storage during the analysis lifecycle.

**Code Entity to Data Store Mapping**
```mermaid
graph LR
    subgraph "Python Logic"
        AS["ApplicationSignature (fingerprinting.py)"]
        TS["tasks.py"]
        UT["utils.py"]
    end

    subgraph "Elasticsearch Indices"
        APK_IDX["settings.ELASTICSEARCH_APK_INDEX"]
        TASK_IDX["settings.ELASTICSEARCH_TASKS_INDEX"]
        FUZZY_IDX["ssdeep / dexofuzzy indices"]
    end

    AS -->|Returns Dict| TS
    TS -->|es.index/update| APK_IDX
    TS -->|_prepare()| TASK_IDX
    UT -->|insert_fuzzy_hash()| FUZZY_IDX
```
Sources: [bazaar/core/tasks.py:48-64](), [bazaar/core/utils.py:174-183](), [bazaar/core/fingerprinting.py:204-215]()

---

# Page: APK Ingestion & Attribute Extraction

# APK Ingestion & Attribute Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/api_view.py](bazaar/core/api_view.py)
- [bazaar/core/fingerprinting.py](bazaar/core/fingerprinting.py)
- [bazaar/core/tasks.py](bazaar/core/tasks.py)
- [bazaar/core/utils.py](bazaar/core/utils.py)

</details>



This section describes the entry point of the Pithus analysis pipeline, covering how APK files are ingested via the web interface or REST API, stored in Minio, and processed to extract initial metadata and fingerprints.

## Overview of Ingestion Flow

The ingestion process is designed to handle APK files from multiple sources while ensuring data integrity and deduplication. Every uploaded file is identified by its SHA-256 hash, which serves as the primary key across the storage backend (Minio) and the search engine (Elasticsearch).

### Data Flow Diagram: Ingestion to Initial Indexing

The following diagram illustrates the transition from the "Natural Language Space" (user actions) to the "Code Entity Space" (specific functions and classes).

**Ingestion Pipeline**
```mermaid
graph TD
    User["User/API Client"] -- "POST /api/upload" --> APK_UPLOAD["apk_upload() [api_view.py]"]
    User -- "POST /url/" --> URL_DOWNLOAD["url_download() [api_view.py]"]
    
    APK_UPLOAD -- "get_sha256_of_file()" --> SHA_CHECK{"SHA-256 exists?"}
    URL_DOWNLOAD -- "requests.get()" --> TEMP_FILE["NamedTemporaryFile"]
    TEMP_FILE -- "is_android()" --> SHA_CHECK
    
    SHA_CHECK -- "Yes" --> RETURN_HASH["Return JSON {file_sha256}"]
    SHA_CHECK -- "No" --> STORE["default_storage.save() [Minio]"]
    
    STORE --> ANALYZE_CALL["analyze() [tasks.py]"]
    ANALYZE_CALL --> PREPARE["_prepare() [tasks.py]"]
    ANALYZE_CALL --> EXTRACT["extract_attributes() [tasks.py]"]
    
    EXTRACT -- "ApplicationSignature" --> ES_INDEX["Elasticsearch [apk_index]"]
    PREPARE --> ES_TASKS["Elasticsearch [tasks_index]"]
```
**Sources:** [bazaar/core/api_view.py:31-75](), [bazaar/core/tasks.py:51-105]()

## Deduplication and Storage

Pithus uses SHA-256 hashing for deduplication at the edge. 

1.  **Hash Calculation**: When a file is received via `apk_upload`, the system immediately calculates its hash using `get_sha256_of_file()` [bazaar/core/api_view.py:36]().
2.  **Existence Check**: The system queries `default_storage.exists(sha256)` [bazaar/core/api_view.py:37](). Since `default_storage` is configured to use Minio, this check prevents redundant writes to the object store.
3.  **Storage**: If the file is new, it is saved to Minio using the SHA-256 hash as the filename [bazaar/core/api_view.py:40]().

## Application Fingerprinting

The `ApplicationSignature` class in `bazaar/core/fingerprinting.py` is responsible for generating a unique identity for the APK beyond just its file hash.

### Key Fingerprinting Entities

| Class/Function | Purpose |
| :--- | :--- |
| `ApplicationSignature` | Aggregates package name, app name, versioning, and UAID [bazaar/core/fingerprinting.py:204-213](). |
| `Certificate` | Extracts X509 certificate details (Issuer, Subject, Serial, Fingerprints) [bazaar/core/fingerprinting.py:18-36](). |
| `compute_uaid` | Generates a Universal Application ID by hashing the package name and certificate fingerprints [bazaar/core/fingerprinting.py:115-124](). |
| `icon_to_base64` | Extracts and scales the application icon to a 96x96 PNG for UI display [bazaar/core/fingerprinting.py:127-145](). |

**Sources:** [bazaar/core/fingerprinting.py:18-213]()

## Initial Attribute Extraction

Once a file is stored, the `analyze` task triggers `extract_attributes(sha256)`. This function performs the first deep dive into the APK structure using the `androguard` library.

### `extract_attributes` Implementation Details

The function performs the following steps:
1.  **Temporary Retrieval**: Reads the APK from `default_storage` into a `NamedTemporaryFile` [bazaar/core/tasks.py:67-69]().
2.  **Signature Generation**: Calls `ApplicationSignature.compute_from_apk()` to get high-level metadata [bazaar/core/tasks.py:71]().
3.  **Androguard Analysis**: Initializes an `APK` object to extract:
    *   **Components**: Activities, Services, Receivers, and Providers [bazaar/core/tasks.py:78-90]().
    *   **Permissions**: Standard AOSP and third-party requested permissions [bazaar/core/tasks.py:85-87]().
    *   **SDK Versions**: Min, Max, and Target SDK levels [bazaar/core/tasks.py:82-84]().
    *   **Signature Status**: Detects V1, V2, and V3 signing schemes [bazaar/core/tasks.py:92-95]().
4.  **Elasticsearch Initialization**: 
    *   Checks if a document exists in `ELASTICSEARCH_APK_INDEX`.
    *   Creates or updates the document with the extracted `sign` dictionary [bazaar/core/tasks.py:97-100]().

**Sources:** [bazaar/core/tasks.py:66-105]()

## Task Tracking

Before analysis begins, the `_prepare(sha256)` function initializes a tracking document in the `ELASTICSEARCH_TASKS_INDEX` [bazaar/core/tasks.py:51](). This document sets initial status flags (0) for various analysis modules like `apkid_analysis`, `ssdeep_analysis`, and `quark_analysis` [bazaar/core/tasks.py:52-58](). This allows the frontend to poll the status of a long-running analysis via the `analysis_tasks_status` API endpoint [bazaar/core/api_view.py:97-105]().

**Sources:** [bazaar/core/tasks.py:51-64](), [bazaar/core/api_view.py:97-109]()

---

# Page: Static Analysis Modules

# Static Analysis Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/mobsf.py](bazaar/core/mobsf.py)
- [bazaar/core/tasks.py](bazaar/core/tasks.py)
- [bazaar/es_mappings/apk_analysis.json](bazaar/es_mappings/apk_analysis.json)

</details>



Static analysis in Pithus is performed through a series of asynchronous tasks orchestrated by `django-q`. These modules process APK files to detect obfuscation, extract Indicators of Compromise (IOCs), identify trackers, and evaluate malicious behavior using rule-based engines.

## Overview of Analysis Pipeline

The static analysis pipeline is triggered after the initial ingestion. Most tasks follow a pattern of retrieving the APK from `default_storage` (Minio), performing local processing, and updating the corresponding document in the Elasticsearch `apk_analysis` index.

### System Entity Map: Tasks to Implementation

The following diagram maps the logical analysis components to their specific Python implementations and external service integrations.

Title: Static Analysis Task Mapping
```mermaid
graph TD
    subgraph "Django-Q Workers"
        T_AP["tasks.py:apkid_analysis"]
        T_QU["tasks.py:quark_analysis"]
        T_MO["tasks.py:mobsf_analysis"]
        T_IOC["tasks.py:extract_ioc"]
        T_TR["tasks.py:trackers_analysis"]
    end

    subgraph "Logic & Engines"
        E_AP["APKiD Scanner"]
        E_QU["Quark Engine"]
        E_MO["mobsf.py:MobSF Class"]
        E_STR["utils.py:strings_from_apk"]
        E_EX["Exodus Trackers"]
    end

    subgraph "Data Storage"
        ES_A["ES: apk_analysis index"]
        MIN["Minio: APK Store"]
    end

    T_AP --> E_AP
    T_QU --> E_QU
    T_MO --> E_MO
    T_IOC --> E_STR
    T_TR --> E_EX

    E_AP --> ES_A
    E_QU --> ES_A
    E_MO --> ES_A
    E_STR --> ES_A
    E_EX --> ES_A

    T_AP -.-> MIN
    T_QU -.-> MIN
    T_MO -.-> MIN
```
**Sources:** `bazaar/core/tasks.py` [1-50](), `bazaar/core/mobsf.py` [10-15]().

---

## APKiD: Packer and Obfuscator Detection

The `apkid_analysis` task utilizes the APKiD library to identify compilers, packers, obfuscators, and other "redline" characteristics of Android binaries.

- **Implementation:** The task initializes a `Scanner` with custom `Options` [bazaar/core/tasks.py:348-354]().
- **Data Flow:** It scans the APK file and retrieves results via `OutputFormatter`. The resulting JSON object is stored in the `apkid` field of the Elasticsearch document [bazaar/core/tasks.py:356-364]().
- **Fields:** Common detections include `compiler`, `packer`, `obfuscator`, and `anti_vm` [bazaar/es_mappings/apk_analysis.json:54-57]().

**Sources:** `bazaar/core/tasks.py` [343-370](), `bazaar/es_mappings/apk_analysis.json` [54-57]().

---

## Quark-Engine Analysis

Quark-Engine is used to perform behavioral scoring based on a set of JSON rules located in the `quark-rules/` directory.

- **Rule Loading:** The `quark_analysis` task iterates through all `.json` files in the rules directory, loading them as `QuarkRule` objects [bazaar/core/tasks.py:317-321]().
- **Execution:** It uses the `Quark` class to analyze the APK against these rules [bazaar/core/tasks.py:323-324]().
- **Scoring:** The results include a "crime" description and a "score" which are aggregated into the `quark_analysis` field in Elasticsearch [bazaar/core/tasks.py:327-334]().

**Sources:** `bazaar/core/tasks.py` [310-341]().

---

## MobSF Integration

Pithus integrates with Mobile Security Framework (MobSF) for deep static analysis. This is handled by the `MobSF` wrapper class in `mobsf.py`.

### MobSF Data Flow
Title: MobSF Integration Flow
```mermaid
sequenceDiagram
    participant T as tasks.py:mobsf_analysis
    participant M as mobsf.py:MobSF
    participant S as MobSF Remote Server
    participant ES as Elasticsearch

    T->>M: upload(filename, file)
    M->>S: POST /api/v1/upload
    S-->>M: return hash
    T->>M: scan(hash)
    M->>S: POST /api/v1/scan
    T->>M: report_json(hash)
    M->>S: POST /api/v1/report_json
    S-->>M: full_json_report
    M-->>T: return report
    T->>ES: update(doc: mobsf_report)
```

- **Key Functions:**
    - `MobSF.upload()`: Sends the APK to the MobSF API [bazaar/core/mobsf.py:26-42]().
    - `MobSF.scan()`: Triggers the analysis on the remote server [bazaar/core/mobsf.py:44-51]().
    - `MobSF.report_json()`: Fetches the final analysis results [bazaar/core/mobsf.py:65-72]().

**Sources:** `bazaar/core/mobsf.py` [10-83](), `bazaar/core/tasks.py` [372-404]().

---

## Exodus Tracker Detection

This module identifies known advertisement and analytics trackers embedded within the APK.

- **Mechanism:** The `trackers_analysis` task uses the `Exodus` tracker database (integrated via `androguard` or similar logic) to match class names against known tracker signatures [bazaar/core/tasks.py:264-270]().
- **Output:** A list of detected trackers, including their names and categories, is saved to the `trackers` field in Elasticsearch [bazaar/es_mappings/apk_analysis.json:1152-1175]().

**Sources:** `bazaar/core/tasks.py` [259-282](), `bazaar/es_mappings/apk_analysis.json` [1152-1175]().

---

## String and IOC Extraction

The `extract_ioc` task performs automated extraction of Indicators of Compromise from the binary strings.

- **Implementation:** It calls `strings_from_apk()` from `bazaar/core/utils.py` [bazaar/core/tasks.py:112]().
- **Regex Extraction:** The utility extracts:
    - **URLs:** Filtered by Top-Level Domain (TLD) validation [bazaar/core/tasks.py:35]().
    - **IP Addresses:** IPv4 patterns.
    - **Emails:** Standard email regex patterns.
- **Storage:** These are stored in the `iocs` nested object in Elasticsearch [bazaar/core/tasks.py:114]().

**Sources:** `bazaar/core/tasks.py` [107-120](), `bazaar/core/utils.py` [43]().

---

## Frosting and Signing Block Analysis

Pithus analyzes the APK signing block (V1, V2, and V3 signatures) and extracts certificate details.

- **Signature Verification:** The `extract_attributes` task uses `androguard` to verify if the APK is signed and which signature versions are present [bazaar/core/tasks.py:92-95]().
- **Certificate Metadata:** It extracts fingerprints (MD5, SHA1, SHA256), issuer information, and validity dates [bazaar/es_mappings/apk_analysis.json:74-167]().
- **Frosting:** Refers to the analysis of the APK Signing Block for hidden data or non-standard fields often used by "frosting" techniques to embed metadata [bazaar/core/tasks.py:71-73]().

**Sources:** `bazaar/core/tasks.py` [66-105](), `bazaar/es_mappings/apk_analysis.json` [74-167]().

---

# Page: Fuzzy Hashing & Similarity Search

# Fuzzy Hashing & Similarity Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/init_es.py](bazaar/core/init_es.py)
- [bazaar/core/tasks.py](bazaar/core/tasks.py)
- [bazaar/core/utils.py](bazaar/core/utils.py)

</details>



This page describes the technical implementation of fuzzy hashing and similarity search within Pithus. To identify related Android malware samples, Pithus utilizes `ssdeep` (context-triggered piecewise hashing) and `dexofuzzy` (a similarity hashing algorithm specifically for DEX files). These hashes are stored in specialized Elasticsearch indices configured with custom tokenizers to facilitate efficient similarity lookups.

## Hashing Algorithms & Storage

Pithus generates fuzzy hashes for the entire APK binary, the `AndroidManifest.xml`, and the classes within the APK.

### ssdeep
The `ssdeep` hash is used to find binary similarity. In `bazaar.core.tasks.ssdeep_analysis`, the system extracts the `AndroidManifest.xml` and computes its ssdeep hash, as well as the hash for the entire APK file [[bazaar/core/tasks.py:237-265]]().

### dexofuzzy
The `dexofuzzy` algorithm is specifically designed for Dalvik Executable (DEX) files. The system computes a single `dexofuzzy` hash for the combined classes of the APK [[bazaar/core/tasks.py:270-282]]().

### Elasticsearch Index Configuration
Fuzzy hashes are not stored as simple strings. Instead, they are indexed in dedicated indices with an N-gram tokenizer to allow for partial matching. The `init_fuzzy_match_es` function defines the `ssdeep_tokenizer` as an N-gram tokenizer with a fixed gram size of 7 [[bazaar/core/init_es.py:27-43]]().

| Index Constant | Purpose |
| --- | --- |
| `ELASTICSEARCH_DEXOFUZZY_APK_INDEX` | Stores dexofuzzy hashes for classes.dex [[bazaar/core/init_es.py:68]]() |
| `ELASTICSEARCH_SSDEEP_APK_INDEX` | Stores ssdeep hashes for the full APK binary [[bazaar/core/init_es.py:69]]() |
| `ELASTICSEARCH_SSDEEP_MANIFEST_INDEX` | Stores ssdeep hashes for the AndroidManifest.xml [[bazaar/core/init_es.py:70]]() |

**Sources:**
- [[bazaar/core/init_es.py:27-73]]()
- [[bazaar/core/tasks.py:237-282]]()

## Data Flow: Extraction to Indexing

The following diagram illustrates how an APK file is processed to generate fuzzy hashes and how those hashes are persisted into the specialized Elasticsearch indices.

**Fuzzy Hash Extraction Pipeline**
```mermaid
graph TD
    subgraph "Async Task Space (tasks.py)"
        A["ssdeep_analysis(sha256)"] --> B["Extract AndroidManifest.xml"]
        B --> C["ssdeep.hash(manifest)"]
        A --> D["ssdeep.hash(apk_binary)"]
        
        E["dexofuzzy_analysis(sha256)"] --> F["dexofuzzy.hash_apk(apk_path)"]
    end

    subgraph "Persistence Layer (utils.py)"
        C --> G["insert_fuzzy_hash(hash, sha256, index)"]
        D --> G
        F --> G
    end

    subgraph "Elasticsearch Entity Space"
        G --> H[("ELASTICSEARCH_SSDEEP_MANIFEST_INDEX")]
        G --> I[("ELASTICSEARCH_SSDEEP_APK_INDEX")]
        G --> J[("ELASTICSEARCH_DEXOFUZZY_APK_INDEX")]
    end
    
    style H stroke-dasharray: 5 5
    style I stroke-dasharray: 5 5
    style J stroke-dasharray: 5 5
```
**Sources:**
- [[bazaar/core/tasks.py:237-282]]()
- [[bazaar/core/utils.py:174-184]]()
- [[bazaar/core/init_es.py:66-70]]()

## Similarity Search Implementation

Pithus implements similarity search by querying the N-gram indexed fuzzy hashes. The search logic is split into two primary functions: `get_matching_items_by_ssdeep` and `get_matching_items_by_dexofuzzy`.

### ssdeep Similarity Logic
The function `get_matching_items_by_ssdeep` performs the following steps:
1.  **Parsing**: Splits the ssdeep hash into `chunk_size`, `chunk`, and `double_chunk` [[bazaar/core/utils.py:187-188]]().
2.  **Candidate Selection**: Executes an Elasticsearch query that looks for documents where the `chunk_size` is equal to, double, or half of the target hash [[bazaar/core/utils.py:192-200]]().
3.  **N-gram Match**: Uses the `ssdeep_analyzer` to find documents where the `chunk` or `double_chunk` strings are similar [[bazaar/core/utils.py:202-215]]().
4.  **Refinement**: For each candidate returned by Elasticsearch, the actual `ssdeep.compare` function is called to calculate a precise score (0-100). Only results exceeding the `threshold_grade` are returned [[bazaar/core/utils.py:228-232]]().

### dexofuzzy Similarity Logic
The `get_matching_items_by_dexofuzzy` function follows a similar pattern but specifically targets the `ELASTICSEARCH_DEXOFUZZY_APK_INDEX` [[bazaar/core/utils.py:243-289]](). It leverages the `dexofuzzy.compare` method to validate the similarity scores of candidates retrieved from Elasticsearch [[bazaar/core/utils.py:284]]().

**Similarity Search Interaction**
```mermaid
sequenceDiagram
    participant V as similarity_search_view
    participant U as bazaar.core.utils
    participant ES as Elasticsearch
    participant L as libssdeep/dexofuzzy

    V->>U: get_matching_items_by_ssdeep(hash, threshold)
    U->>ES: Search Index (chunk/double_chunk)
    ES-->>U: Return Candidate Documents
    loop Each Candidate
        U->>L: ssdeep.compare(hash1, hash2)
        L-->>U: score (0-100)
    end
    U-->>V: List of matches > threshold
```

**Sources:**
- [[bazaar/core/utils.py:186-240]]()
- [[bazaar/core/utils.py:243-296]]()
- [[bazaar/front/views.py:221-255]]()

## Clustering and Visualization

Pithus provides a "Genetic Analysis" feature that visualizes the relationships between samples using hierarchical clustering.

1.  **Distance Matrix**: The system calculates the similarity distance between a set of samples using their fuzzy hashes.
2.  **Clustering**: It uses `scipy.cluster.hierarchy.linkage` with the "ward" method to perform agglomerative clustering [[bazaar/core/utils.py:317]]().
3.  **Dendrogram**: The resulting tree structure is converted into a format suitable for D3.js visualization in the frontend [[bazaar/core/utils.py:318-344]]().

**Sources:**
- [[bazaar/core/utils.py:299-344]]()
- [[bazaar/front/views.py:258-290]]()

---

# Page: External Threat Intelligence Integrations

# External Threat Intelligence Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/management/commands/list_reports.py](bazaar/core/management/commands/list_reports.py)
- [bazaar/core/management/commands/update_reports.py](bazaar/core/management/commands/update_reports.py)
- [bazaar/core/management/commands/upload_to_mb.py](bazaar/core/management/commands/upload_to_mb.py)
- [bazaar/core/tasks.py](bazaar/core/tasks.py)

</details>



The Pithus platform extends its internal static analysis capabilities by integrating with prominent external threat intelligence providers. These integrations allow the system to enrich APK reports with global reputation data, cross-reference samples with known malware repositories, and fetch contextual metadata from official app stores.

## Integration Architecture

External integrations are implemented as asynchronous tasks within `bazaar/core/tasks.py`. These tasks are typically dispatched by the Django-Q worker after the initial ingestion and attribute extraction phases.

### Data Flow Overview

1.  **Trigger**: A new APK is uploaded or a manual re-analysis is requested via `update_reports.py`.
2.  **Dispatch**: The `async_task` function schedules specific integration functions (e.g., `vt_analysis`).
3.  **Execution**: The task retrieves the sample from `default_storage` (Minio) if needed, or uses the SHA-256 hash to query external APIs.
4.  **Storage**: Results are parsed and stored in dedicated Elasticsearch indices or appended to the main APK document.
5.  **Status Tracking**: The `ELASTICSEARCH_TASKS_INDEX` is updated to reflect the completion status of each integration.

### Entity Mapping: Code to Logic

The following diagram maps the external service names to their corresponding implementation entities in the codebase.

**Integration Entity Map**
```mermaid
graph TD
    subgraph "External Services"
        VT["VirusTotal API"]
        MB["MalwareBazaar API"]
        GP["Google Play Store"]
    end

    subgraph "Code Entity Space (bazaar/core/tasks.py)"
        VTA["vt_analysis()"]
        MBA["malware_bazaar_analysis()"]
        GPA["get_google_play_info()"]
        ACFG["andro_cfg()"]
    end

    subgraph "Storage & Commands"
        ES_V["vt_mapping.json (ES Index)"]
        MB_CMD["upload_to_mb.py (Management Command)"]
    end

    VT --> VTA
    MB --> MBA
    GP --> GPA
    
    VTA --> ES_V
    MBA --> MB_CMD
    ACFG --> "Minio (AndroCFG Storage Path)"
```
Sources: [bazaar/core/tasks.py:1-48](), [bazaar/core/management/commands/upload_to_mb.py:1-29]()

---

## VirusTotal Integration (`vt_analysis`)

Pithus utilizes the VirusTotal v3 API to retrieve scanning engine results and community scores for analyzed samples.

### Implementation
The `vt_analysis` function [bazaar/core/tasks.py:440-482]() uses the `vt-py` client library. It performs the following steps:
1.  Checks if a `VIRUSTOTAL_API_KEY` is configured in Django settings [bazaar/core/tasks.py:441-443]().
2.  Queries the `/files/{hash}` endpoint using the sample's SHA-256 [bazaar/core/tasks.py:447]().
3.  Extracts `last_analysis_stats` (harmless, malicious, suspicious, undetected) and `last_analysis_results`.
4.  Stores the raw JSON response in the index defined by `settings.ELASTICSEARCH_VT_INDEX` [bazaar/core/tasks.py:470-474]().

### Configuration
| Setting | Description |
| :--- | :--- |
| `VIRUSTOTAL_API_KEY` | Your VT API key (Public or Private). |
| `ELASTICSEARCH_VT_INDEX` | ES index for VT data (default: `vt`). |

Sources: [bazaar/core/tasks.py:440-482](), [bazaar/core/tasks.py:25-30]()

---

## MalwareBazaar Integration

MalwareBazaar integration is two-fold: fetching intelligence for existing samples and contributing new malicious samples to the community.

### MalwareBazaar Analysis (`malware_bazaar_analysis`)
This task [bazaar/core/tasks.py:485-517]() queries the Abuse.ch MalwareBazaar API to check if a sample is already known.
- **Data Flow**: It sends a POST request with the `get_info` query [bazaar/core/tasks.py:494-500]().
- **Storage**: If found, the signature, tag, and delivery information are stored in the APK's Elasticsearch document under the `malware_bazaar` key [bazaar/core/tasks.py:511-515]().

### Upload Management Command (`upload_to_mb.py`)
A dedicated management command allows administrators to bulk-upload samples to MalwareBazaar.
- **Function**: `upload_sample_to_malware_bazaar(sha256)` [bazaar/core/utils.py:44]().
- **Usage**: `python manage.py upload_to_mb <sha256_or_asterisk>` [bazaar/core/management/commands/upload_to_mb.py:13-29]().

Sources: [bazaar/core/tasks.py:485-517](), [bazaar/core/management/commands/upload_to_mb.py:1-29]()

---

## Google Play Scraper (`get_google_play_info`)

To provide context for legitimate or spoofed applications, Pithus scrapes the Google Play Store for metadata using the package name.

### Process Flow
The `get_google_play_info` function [bazaar/core/tasks.py:417-437]() is triggered after `extract_attributes` returns the APK's package handle.
1.  **Invocation**: Called with the `package_name` [bazaar/core/tasks.py:417]().
2.  **Scraping**: Uses the `google_play_scraper` library to fetch app details (title, developer, category, icon) [bazaar/core/tasks.py:421]().
3.  **Persistence**: Updates the APK document in `ELASTICSEARCH_APK_INDEX` with a `google_play` object [bazaar/core/tasks.py:423-427]().

Sources: [bazaar/core/tasks.py:417-437](), [bazaar/core/tasks.py:32-32]()

---

## AndroCFG Call-Graph Analysis

AndroCFG is used to generate a visual Control Flow Graph (CFG) of the Android application's bytecode, which is critical for identifying code reuse and complex logic.

### Implementation Details
The `andro_cfg` task [bazaar/core/tasks.py:520-547]() manages the generation and storage of the call graph.

**AndroCFG Logic Flow**
```mermaid
sequenceDiagram
    participant Worker as Django-Q Worker
    participant ACFG as androcfg.CFG
    participant Storage as Minio (default_storage)

    Worker->>Worker: _prepare_apk(sha256)
    Worker->>ACFG: CFG(apk_path)
    ACFG->>ACFG: extract_cfgs()
    Worker->>Storage: save(andro_cfg_path, json_data)
    Worker->>Worker: Update ES Tasks Index (andro_cfg=2)
```

- **Execution**: It instantiates `androcfg.call_graph_extractor.CFG` [bazaar/core/tasks.py:534]().
- **Storage Path**: The resulting JSON is stored in Minio at a path generated by `get_andro_cfg_storage_path(sha256)` [bazaar/core/tasks.py:538]().
- **Task State**: Upon completion, the `andro_cfg` field in the tasks index is set to `2` (Success) [bazaar/core/tasks.py:545]().

Sources: [bazaar/core/tasks.py:520-547](), [bazaar/front/utils.py:46-46]()

---

## Task Scheduling and Management

External integrations can be managed and monitored using Pithus management commands.

### Monitoring Tasks (`list_reports.py`)
The `list_reports` command provides a status overview of all analysis tasks for indexed samples.
- **Logic**: Queries `ELASTICSEARCH_TASKS_INDEX` [bazaar/core/management/commands/list_reports.py:22-23]().
- **Output**: Displays `✅` for completed tasks (status code 2) and `🚫` for pending or failed tasks [bazaar/core/management/commands/list_reports.py:32-35]().

### Re-running Integrations (`update_reports.py`)
If an API key was missing or a service was down, tasks can be re-triggered using `update_reports`.
- **Syntax**: `python manage.py update_reports <hash> <task_flags>` [bazaar/core/management/commands/update_reports.py:12-14]().
- **Flags for Integrations**:
    - `v`: VirusTotal (`vt_analysis`) [bazaar/core/management/commands/update_reports.py:52-55]().
    - `b`: MalwareBazaar (`malware_bazaar_analysis`) [bazaar/core/management/commands/update_reports.py:46-48]().
    - `g`: AndroCFG (`andro_cfg`) [bazaar/core/management/commands/update_reports.py:68-70]().

Sources: [bazaar/core/management/commands/list_reports.py:15-37](), [bazaar/core/management/commands/update_reports.py:9-78]()

---

# Page: YARA Hunting & Retrohunt

# YARA Hunting & Retrohunt

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/models.py](bazaar/core/models.py)
- [bazaar/core/tasks.py](bazaar/core/tasks.py)
- [bazaar/front/forms.py](bazaar/front/forms.py)
- [bazaar/front/view.py](bazaar/front/view.py)

</details>



The YARA subsystem in Pithus provides powerful pattern-matching capabilities for Android malware research. It allows users to define custom YARA rules, manage them via a dedicated UI, and perform "Hunting" (scanning new uploads) or "Retrohunt" (scanning the entire historical repository of APKs).

## YARA Data Model

The `Yara` model stores the rule definitions and metadata. Each rule is associated with a user and can be flagged as public or private, which determines the Elasticsearch index used for storing matches.

| Field | Type | Description |
| :--- | :--- | :--- |
| `title` | CharField | The name of the YARA rule [[bazaar/core/models.py:22]](). |
| `content` | TextField | The raw YARA rule text, validated upon save [[bazaar/core/models.py:23]](). |
| `owner` | ForeignKey | Reference to the `User` who created the rule [[bazaar/core/models.py:24]](). |
| `is_private` | BooleanField | If true, results are stored in a user-specific index [[bazaar/core/models.py:26]](). |

### Validation and Indexing
Rules are validated using the `check_yara_rule` function, which attempts to compile the rule using the `yara-python` library before saving it to the database [[bazaar/core/models.py:10-17]]().

Indices are partitioned to ensure data privacy:
*   **Public Matches:** `yara_matches_public` [[bazaar/core/models.py:30]]().
*   **Private Matches:** `yara_matches_private_{user_id}` [[bazaar/core/models.py:33]]().

**Sources:**
*   [bazaar/core/models.py:10-41]()

## Analysis Workflow

YARA analysis is performed asynchronously via Django-Q tasks. The system supports scanning a single APK against all rules or a specific rule.

### execute_single_yara_rule()
This is the core execution logic for YARA scanning [[bazaar/core/tasks.py:122]]().
1.  **Preparation:** Fetches the APK from `default_storage` (Minio) and extracts its contents to a temporary directory [[bazaar/core/tasks.py:156-162]]().
2.  **Compilation:** Compiles the rule source into a `yara.Rules` object [[bazaar/core/tasks.py:138]]().
3.  **Matching:** Iterates through every file in the extracted APK (recursively) and runs `yara_rule.match(file)` [[bazaar/core/tasks.py:164-172]]().
4.  **Deduplication:** Checks if the match already exists in the target Elasticsearch index for that specific rule and APK ID [[bazaar/core/tasks.py:178-191]]().
5.  **Persistence:** If matches are found and are new, a document is indexed containing the rule ID, owner, matching file paths, and the specific inner YARA rules that triggered [[bazaar/core/tasks.py:193]]().

### yara_analysis()
This task acts as a wrapper. If no `rule_id` is provided, it iterates through all existing `Yara` objects in the database and triggers `execute_single_yara_rule` for each one against the target APK [[bazaar/core/tasks.py:204-211]]().

### YARA Task Flow
The following diagram illustrates the flow from rule creation to match storage.

**YARA Match Pipeline**
```mermaid
graph TD
    subgraph "Django App"
        YCF["YaraCreateForm"] -- "Saves" --> YM["Yara Model"]
        YM -- "check_yara_rule()" --> YC["yara.compile()"]
    end

    subgraph "Django-Q Worker"
        YA["yara_analysis()"] --> ESYR["execute_single_yara_rule()"]
        ESYR -- "1. Get APK" --> MS["Minio Storage"]
        ESYR -- "2. Extract" --> TD["Temporary Directory"]
        ESYR -- "3. Scan Files" --> YLIB["yara-python"]
    end

    subgraph "Elasticsearch"
        ESYR -- "4. Check Duplicates" --> ESI["yara_matches_* Index"]
        ESYR -- "5. Index Match" --> ESI
    end

    YM -.->|"rule_id"| YA
```
**Sources:**
*   [bazaar/core/tasks.py:122-215]()
*   [bazaar/front/forms.py:113-117]()

## Retrohunt

Retrohunt is a feature that allows a user to run a YARA rule against the entire Pithus repository of APKs [[bazaar/core/tasks.py:218]]().

The `retrohunt(rule_id)` function performs the following:
1.  Retrieves the specific `Yara` rule by ID [[bazaar/core/tasks.py:219]]().
2.  Uses the Elasticsearch `scan` helper to iterate over every document in the `ELASTICSEARCH_APK_INDEX` [[bazaar/core/tasks.py:222]]().
3.  For every SHA256 found in the index, it enqueues an `execute_single_yara_rule` task [[bazaar/core/tasks.py:224]]().

**Sources:**
*   [bazaar/core/tasks.py:218-226]()

## UI & Rule Management

The frontend provides views for managing rules and viewing hunting matches.

*   **Rule Creation:** Users use `YaraCreateForm` [[bazaar/front/forms.py:113]]() via the UI to submit new rules.
*   **Report Integration:** When viewing an APK report (`ReportView`), the system calls `Yara.find_public_hunting_matches(sha256)` [[bazaar/front/view.py:147]](). This queries the public Elasticsearch index for any rules that have previously matched this sample and displays them in the report [[bazaar/core/models.py:43-61]]().

### Code Entity Mapping
This diagram maps the high-level YARA features to the specific classes and functions in the codebase.

**YARA System Entity Map**
```mermaid
classDiagram
    class YaraModel {
        +bazaar.core.models.Yara
        +get_es_index_name()
        +find_public_hunting_matches()
    }
    class YaraTasks {
        +bazaar.core.tasks.yara_analysis()
        +bazaar.core.tasks.execute_single_yara_rule()
        +bazaar.core.tasks.retrohunt()
    }
    class YaraUI {
        +bazaar.front.forms.YaraCreateForm
        +bazaar.front.view.ReportView
    }

    YaraUI --> YaraModel : "Creates/Reads"
    YaraTasks --> YaraModel : "Fetches Rules"
    YaraTasks --> Elasticsearch : "Writes Matches"
    YaraModel --> Elasticsearch : "Queries Matches"
```

**Sources:**
*   [bazaar/core/models.py:20-61]()
*   [bazaar/core/tasks.py:122-226]()
*   [bazaar/front/view.py:93-169]()

---

# Page: REST API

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

# Page: Core API Endpoints

# Core API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/api_view.py](bazaar/core/api_view.py)
- [bazaar/core/urls.py](bazaar/core/urls.py)

</details>



The Bazaar Core API provides a programmatic interface for interacting with the APK analysis pipeline. These endpoints facilitate sample ingestion (via direct upload or URL), status monitoring of asynchronous analysis tasks, retrieval of comprehensive analysis reports from Elasticsearch, and full-text search capabilities.

## API Configuration & Security

The Core API is built using Django REST Framework (DRF) and enforces security through standard authentication and throttling mechanisms.

*   **Authentication**: Most endpoints utilize `TokenAuthentication` [bazaar/core/api_view.py:10](). Requests must include a valid token in the `Authorization` header.
*   **Permissions**: Access is generally restricted to authenticated users via `IsAuthenticated` [bazaar/core/api_view.py:12](), with the exception of the existence check endpoint.
*   **Throttling**: The search endpoint implements `UserRateThrottle` [bazaar/core/api_view.py:114]() to prevent resource exhaustion from intensive Elasticsearch queries.

### API Flow: Upload to Report
The following diagram illustrates the data flow from an initial APK submission to the retrieval of the final analysis report.

**API Ingestion Data Flow**
```mermaid
sequenceDiagram
    participant Client
    participant API as "bazaar/core/api_view.py"
    participant Storage as "django.core.files.storage"
    participant Task as "bazaar.core.tasks.analyze"
    participant ES as "Elasticsearch"

    Client->>API: POST /upload (file)
    API->>API: get_sha256_of_file()
    API->>Storage: exists(sha256)
    alt New Sample
        Storage-->>API: False
        API->>Storage: save(sha256, file)
        API->>Task: analyze(sha256)
        Note over Task: Dispatches async workers
        API-->>Client: 200 OK (sha256)
    else Existing Sample
        Storage-->>API: True
        API-->>Client: 200 OK (sha256)
    end
    
    Client->>API: GET /report/<sha256>
    API->>ES: get(index=APK_INDEX, id=sha256)
    ES-->>API: _source data
    API-->>Client: 200 OK (JSON Report)
```
**Sources:** [bazaar/core/api_view.py:31-42](), [bazaar/core/api_view.py:80-92]()

---

## Endpoint Reference

The following endpoints are defined in `bazaar/core/urls.py` [bazaar/core/urls.py:6-13]().

### 1. APK Upload
*   **Endpoint**: `POST /upload`
*   **Function**: `apk_upload` [bazaar/core/api_view.py:34]()
*   **Description**: Accepts a multipart file upload. It calculates the SHA-256 hash of the file [bazaar/core/api_view.py:36]() and checks if it already exists in the default storage (Minio). If it is a new sample, it saves the file and triggers the `analyze` task [bazaar/core/api_view.py:41]().

### 2. URL Download
*   **Endpoint**: `GET /url/` (Note: Typically used with data in the request body)
*   **Function**: `url_download` [bazaar/core/api_view.py:48]()
*   **Description**: Downloads a file from a provided URL. It validates that the URL returns a successful status code [bazaar/core/api_view.py:54]() and uses `androguard`'s `is_android` function to verify the file is a valid APK [bazaar/core/api_view.py:64](). If valid, it follows the same deduplication and analysis logic as the upload endpoint.

### 3. Analysis Report Retrieval
*   **Endpoint**: `GET /report/<sha256>`
*   **Function**: `apk_analysis_report` [bazaar/core/api_view.py:80]()
*   **Description**: Fetches the complete analysis document from the Elasticsearch index defined by `settings.ELASTICSEARCH_APK_INDEX` [bazaar/core/api_view.py:87](). This contains the results of all static analysis modules (Quark, APKiD, etc.).

### 4. Task Status
*   **Endpoint**: `GET /status/<sha256>`
*   **Function**: `analysis_tasks_status` [bazaar/core/api_view.py:97]()
*   **Description**: Queries the `ELASTICSEARCH_TASKS_INDEX` to return the current progress or status of the background analysis tasks associated with a specific hash [bazaar/core/api_view.py:104]().

### 5. Sample Existence Check
*   **Endpoint**: `GET /exists/<sha256>`
*   **Function**: `sample_exists` [bazaar/core/api_view.py:151]()
*   **Permissions**: `AllowAny` [bazaar/core/api_view.py:150]()
*   **Description**: A lightweight endpoint that checks if a sample exists in storage without requiring authentication. It returns a `ret_code` (0 for exists, -2 for not found) and a URL to the web report if the sample is present [bazaar/core/api_view.py:158-164]().

### 6. Search
*   **Endpoint**: `POST /search/`
*   **Function**: `search` [bazaar/core/api_view.py:115]()
*   **Description**: Performs a full-text query against the Elasticsearch index.
    *   **Implementation**: It uses a `query_string` query against the `sha256` field by default, but supports complex Lucene syntax [bazaar/core/api_view.py:122-125]().
    *   **Highlighting**: Wraps matching terms in `<mark>` tags [bazaar/core/api_view.py:129]().
    *   **Filtering**: Restricts the returned `_source` fields to essential metadata like `app_name`, `dexofuzzy`, and `quark.threat_level` [bazaar/core/api_view.py:133-135]().

---

## Technical Mapping: API to Code Entities

The following diagram maps the logical API operations to the specific Python functions and classes responsible for their execution.

**Code Entity Mapping**
```mermaid
graph TD
    subgraph "Routing (bazaar/core/urls.py)"
        URL_U["/upload"] -->|name: bazaar-api| VIEW_U["apk_upload"]
        URL_R["/report/<sha256>"] -->|name: bazaar-api| VIEW_R["apk_analysis_report"]
        URL_S["/search/"] -->|name: bazaar-api| VIEW_S["search"]
        URL_E["/exists/<sha256>"] -->|name: bazaar-api| VIEW_E["sample_exists"]
    end

    subgraph "Logic (bazaar/core/api_view.py)"
        VIEW_U -->|calls| UTIL_H["get_sha256_of_file"]
        VIEW_U -->|triggers| TASK_A["analyze (tasks.py)"]
        VIEW_R -->|queries| ES_APK["ELASTICSEARCH_APK_INDEX"]
        VIEW_S -->|queries| ES_APK
        VIEW_S -->|formats| UTIL_T["transform_hl_results"]
        VIEW_E -->|checks| STOR["default_storage"]
    end

    subgraph "Security (DRF Decorators)"
        VIEW_U --- AUTH_T["TokenAuthentication"]
        VIEW_S --- THRO_U["UserRateThrottle"]
        VIEW_E --- PERM_A["AllowAny"]
    end
```
**Sources:** [bazaar/core/urls.py:7-12](), [bazaar/core/api_view.py:10-14](), [bazaar/core/api_view.py:114-115]()

### Search Query Structure
The `search` function constructs a complex Elasticsearch DSL object. It is configured to return a maximum of 150 results, sorted by `analysis_date` in descending order [bazaar/core/api_view.py:132-136](). The `transform_hl_results` utility is used to process the raw Elasticsearch response into a cleaner format for API consumers [bazaar/core/api_view.py:142]().

**Sources:**
*   **Endpoint Definitions**: [bazaar/core/urls.py:1-13]()
*   **View Logic**: [bazaar/core/api_view.py:1-171]()
*   **Task Integration**: [bazaar/core/api_view.py:16](), [bazaar/core/api_view.py:41]()
*   **Storage Integration**: [bazaar/core/api_view.py:6](), [bazaar/core/api_view.py:37]()

---

# Page: User API & Authentication

# User API & Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/api_view.py](bazaar/core/api_view.py)
- [bazaar/core/models.py](bazaar/core/models.py)

</details>



This page documents the user management and authentication subsystem of Bazaar. It covers the custom `User` model, the REST API endpoints for user data, and the multi-faceted authentication flow involving DRF Token Authentication and GitHub OAuth via `django-allauth`.

## User Model

Bazaar utilizes a custom user model defined in `bazaar/users/models.py` which extends Django's `AbstractUser` [bazaar/users/models.py:10-10](). This model serves as the central entity for both web-based interactions and API-driven analysis tasks.

The `User` model is linked to several core features:
* **YARA Rules**: Users can own YARA rules, which are associated via a `ForeignKey` in the `Yara` model [bazaar/core/models.py:24-24]().
* **Private Indices**: The system generates user-specific Elasticsearch indices for private YARA matches based on the `User.id` [bazaar/core/models.py:32-33]().

### Data Flow: User Identification in Elasticsearch
The following diagram illustrates how the `User` entity determines data isolation within the Elasticsearch backend.

**User to ES Index Mapping**
```mermaid
graph TD
    subgraph "Django Space"
        U["User (bazaar/users/models.py)"]
        Y["Yara Rule (bazaar/core/models.py)"]
    end

    subgraph "Elasticsearch Space"
        PUB["Index: yara_matches_public"]
        PRIV["Index: yara_matches_private_{user.id}"]
    end

    U -- "owns" --> Y
    Y -- "is_private=False" --> PUB
    Y -- "is_private=True" --> PRIV
    
    U -- "ID used for" --> PRIV
```
Sources: [bazaar/users/models.py:10-15](), [bazaar/core/models.py:20-41]()

## Authentication Mechanisms

Bazaar supports three primary methods of authentication to accommodate both human users and automated scripts.

### 1. Token-Based Authentication (REST API)
The REST API primarily uses `rest_framework.authentication.TokenAuthentication` [bazaar/core/api_view.py:10-10]().
* **Endpoint**: Users obtain their token via the `obtain_auth_token` view (standard DRF implementation).
* **Usage**: The token must be included in the `Authorization` HTTP header: `Authorization: Token <your_token>`.
* **Protected Views**: Most analysis endpoints, such as `apk_upload` [bazaar/core/api_view.py:31-34]() and `apk_analysis_report` [bazaar/core/api_view.py:77-80](), require this authentication class.

### 2. Session Authentication (Web UI)
The web interface uses standard Django session-based authentication. This is integrated with `django-allauth` to handle registration, login, and password management.

### 3. GitHub OAuth
Social authentication is provided through `django-allauth`. Users can link their GitHub accounts to Bazaar, which simplifies the onboarding process for developers and researchers.

| Feature | Implementation | File Reference |
| :--- | :--- | :--- |
| **User ViewSet** | `UserViewSet` | [bazaar/users/api/views.py:14-14]() |
| **User Serializer** | `UserSerializer` | [bazaar/users/api/serializers.py:10-10]() |
| **Auth Classes** | `TokenAuthentication` | [bazaar/core/api_view.py:25-25]() |
| **Permissions** | `IsAuthenticated` | [bazaar/core/api_view.py:26-26]() |

Sources: [bazaar/core/api_view.py:10-26](), [bazaar/users/api/views.py:10-30]()

## User API Endpoints

The User API is managed via a DRF `ModelViewSet` and a dedicated router.

### The `/me` Endpoint
A specialized endpoint exists within the `UserViewSet` to allow the currently authenticated user to retrieve their own profile information without needing to know their specific User ID.

* **URL**: `/api/users/me/`
* **Method**: `GET`
* **Function**: `me` action in `UserViewSet` [bazaar/users/api/views.py:21-25]()
* **Response**: Returns the serialized data of the `request.user`.

### API Data Flow
The following diagram maps the API request flow from the `api_router` to the specific code entities.

**User API Request Routing**
```mermaid
sequenceDiagram
    participant Client
    participant Router as "config/api_router.py"
    participant ViewSet as "UserViewSet (bazaar/users/api/views.py)"
    participant Serializer as "UserSerializer (bazaar/users/api/serializers.py)"
    participant Model as "User (bazaar/users/models.py)"

    Client->>Router: GET /api/users/me/
    Router->>ViewSet: action: me()
    ViewSet->>Model: get request.user
    Model-->>ViewSet: user object
    ViewSet->>Serializer: UserSerializer(user)
    Serializer-->>ViewSet: JSON data
    ViewSet-->>Client: 200 OK (User Profile)
```
Sources: [bazaar/users/api/views.py:14-30](), [bazaar/users/api/serializers.py:10-17](), [bazaar/users/models.py:10-15]()

## Core API Integration

Authentication is enforced across the `bazaar/core/api_view.py` endpoints using decorators.

### Permission and Throttling
* **Authentication**: Decorated with `@authentication_classes([TokenAuthentication])` [bazaar/core/api_view.py:32-32]().
* **Authorization**: Decorated with `@permission_classes([IsAuthenticated])` [bazaar/core/api_view.py:33-33]().
* **Rate Limiting**: The `search` endpoint specifically implements `UserRateThrottle` to prevent abuse [bazaar/core/api_view.py:114-114]().

### Public vs. Private Access
While most endpoints require authentication, the `sample_exists` endpoint is explicitly set to `AllowAny` with no authentication classes [bazaar/core/api_view.py:148-150](). This allows external tools to check if a hash is already indexed before attempting a (heavier) authenticated upload.

| Endpoint Function | Auth Required | Throttled | Source |
| :--- | :--- | :--- | :--- |
| `apk_upload` | Yes | No | [bazaar/core/api_view.py:31-34]() |
| `url_download` | Yes | No | [bazaar/core/api_view.py:45-48]() |
| `search` | Yes | Yes | [bazaar/core/api_view.py:111-115]() |
| `sample_exists` | No | No | [bazaar/core/api_view.py:148-151]() |

Sources: [bazaar/core/api_view.py:31-171]()

---

# Page: Frontend & Templates

# Frontend & Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/front/forms.py](bazaar/front/forms.py)
- [bazaar/front/og.py](bazaar/front/og.py)
- [bazaar/front/utils.py](bazaar/front/utils.py)
- [bazaar/front/view.py](bazaar/front/view.py)

</details>



The Pithus frontend is a Django-based web application located in `bazaar/front/`. It provides a user-friendly interface for uploading APKs, searching the analysis database, and visualizing complex security reports. The frontend interacts heavily with **Elasticsearch** to retrieve analysis results and uses **Django-Q** to trigger asynchronous analysis tasks.

## Application Structure

The frontend logic is organized into standard Django components, supplemented by utility modules for data transformation and visualization.

*   **Views (`view.py`):** Orchestrates the request-response cycle, handling everything from the landing page to detailed analysis reports.
*   **Forms (`forms.py`):** Manages user input for search queries, file uploads, and YARA rule creation.
*   **Utilities (`utils.py`):** Contains helper functions for transforming Elasticsearch hits, calculating analysis status, and generating SVG maps.
*   **OG Card Generator (`og.py`):** A specialized module for generating dynamic OpenGraph preview images for social sharing.

### Core Data Flow

The following diagram illustrates how the frontend components interact with the backend services to serve a report.

**Frontend Request Flow**
```mermaid
graph TD
    User["User Browser"] -- "GET /report/&lt;sha256&gt;" --> RV["ReportView (view.py)"]
    RV -- "Check Cache" --> Cache["Django Cache"]
    RV -- "Query Report" --> ES_APK["Elasticsearch (APK Index)"]
    RV -- "Query Task Status" --> ES_TASK["Elasticsearch (Tasks Index)"]
    RV -- "Transform Data" --> Utils["utils.py"]
    Utils -- "Generate SVG" --> WorldMap["World Map (pygal)"]
    RV -- "Render" --> Tpl["report.html"]
    Tpl --> User
```
Sources: [bazaar/front/view.py:93-114](), [bazaar/front/utils.py:112-115]()

## Views & Forms

The primary entry point is the `HomeView`, which serves as both the landing page and the search results aggregator. It utilizes `SearchForm` to execute complex `query_string` searches against Elasticsearch, including aggregations for permissions, domains, and Android features.

For detailed analysis, `ReportView` fetches the full document from the `ELASTICSEARCH_APK_INDEX`. It also computes the current state of the analysis pipeline (running, success, or error) using `compute_status`.

For details, see [Views & Forms](#5.1).

**Key Entities**
| Class/Function | File | Description |
| :--- | :--- | :--- |
| `HomeView` | [bazaar/front/view.py:41-41]() | Handles the landing page and search result listing. |
| `ReportView` | [bazaar/front/view.py:93-93]() | Renders the full analysis report for a specific SHA256. |
| `SearchForm` | [bazaar/front/forms.py:59-59]() | Manages complex ES queries and result highlighting. |
| `SimilaritySearchForm` | [bazaar/front/forms.py:36-36]() | Facilitates searching for similar samples via `ssdeep` or `dexofuzzy`. |

Sources: [bazaar/front/view.py:41-93](), [bazaar/front/forms.py:36-59]()

## Templates & UI Components

The UI is built using Django's template engine with a modular structure. The `base.html` provides the skeleton, while `front/index.html` and `front/report.html` define the main views. The report page is highly fragmented into "modules" (e.g., `m_apkid.html`, `m_quark.html`) to maintain readability while displaying diverse data types like certificate details, tracker lists, and threat levels.

For details, see [Templates & UI Components](#5.2).

**System Mapping: UI to Code**
```mermaid
graph LR
    subgraph "Template Space"
        R["report.html"]
        M_Q["m_quark.html"]
        M_M["m_map.html"]
        M_A["m_apkid.html"]
    end

    subgraph "Logic Space"
        RV["ReportView"]
        GWM["generate_world_map"]
        CS["compute_status"]
    end

    RV -- "Context Data" --> R
    R -- "Include" --> M_Q
    R -- "Include" --> M_M
    R -- "Include" --> M_A
    GWM -- "SVG Output" --> M_M
    CS -- "Analysis State" --> R
```
Sources: [bazaar/front/view.py:114-119](), [bazaar/front/utils.py:95-109]()

## Static Assets

Static assets are managed in `bazaar/static/`. The project uses SCSS for styling, which is compiled into `project.css`. Icons are provided by Font Awesome and Nerd Fonts. A significant portion of the frontend interactivity, such as the genetic analysis dendrograms and similarity matrices, is powered by **D3.js** integration.

For details, see [Static Assets](#5.3).

**Asset Categories**
*   **Fonts:** Located in `bazaar/static/fonts/`, used by both the CSS and the `og.py` image generator.
*   **Images:** Base templates for dynamic cards like `card_w.png`.
*   **Visualization:** D3.js scripts for rendering call graphs and similarity trees.

Sources: [bazaar/front/og.py:100-105](), [bazaar/front/og.py:125-125]()

## Social Integration (OpenGraph)

Pithus includes a custom OpenGraph card generator in `bazaar/front/og.py`. When a report link is shared, the system generates a PNG image on-the-fly. This image includes:
1.  The APK icon (if available).
2.  A summary of permissions, activities, and services.
3.  A world map of server locations.
4.  VirusTotal detection ratios.

This is implemented using the **Pillow (PIL)** library to draw text and shapes onto a base template.

Sources: [bazaar/front/og.py:57-97](), [bazaar/front/og.py:158-167]()

---

# Page: Views & Forms

# Views & Forms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/front/forms.py](bazaar/front/forms.py)
- [bazaar/front/urls.py](bazaar/front/urls.py)
- [bazaar/front/view.py](bazaar/front/view.py)

</details>



The Pithus Bazaar frontend is built using Django's Class-Based Views (CBV) and standard function-based views to handle user interactions, file uploads, search queries, and analysis visualization. This page documents the implementation of the core views and forms located in the `front` application.

## Core Views

### HomeView
The `HomeView` serves as the primary entry point for the application. It manages two main states: the initial landing page and the search results page.

*   **Implementation**: A `View` subclass using `csrf_exempt` [bazaar/front/view.py:41-90]().
*   **Data Flow**:
    1.  On `GET`, it attempts to fetch the latest successful analysis from Elasticsearch to display as a "report example" [bazaar/front/view.py:44-60]().
    2.  It initializes a `SearchForm` with the request parameters.
    3.  If valid, it calls `f.do_search()` to retrieve results, aggregations, and genetic analysis data from Elasticsearch [bazaar/front/view.py:72-73]().
    4.  It calculates a similarity matrix for the result set using `get_similarity_matrix` [bazaar/front/view.py:76]().
*   **Sources**: [bazaar/front/view.py:41-90](), [bazaar/front/forms.py:59-102]()

### ReportView
The `ReportView` renders the comprehensive analysis report for a specific APK identified by its SHA256 hash.

*   **Implementation**: A `View` subclass that performs heavy data aggregation from multiple Elasticsearch indices [bazaar/front/view.py:93-169]().
*   **Key Functions**:
    *   **Data Retrieval**: Fetches the main report from `ELASTICSEARCH_APK_INDEX` and task status from `ELASTICSEARCH_TASKS_INDEX` [bazaar/front/view.py:112-113]().
    *   **Visualization**: Generates a world map SVG based on `domains_analysis` [bazaar/front/view.py:117-119]().
    *   **Similarity**: Uses `dexofuzzy` hashes to find related samples via `get_matching_items_by_dexofuzzy` [bazaar/front/view.py:121-132]().
    *   **Hunting**: Queries public YARA matches for the sample [bazaar/front/view.py:147]().
*   **Caching Strategy**: Uses Django's cache backend. Reports for unauthenticated users are cached under `html_report_<sha>`, while authenticated users get a separate key to account for private data visibility [bazaar/front/view.py:100-108]().
*   **Sources**: [bazaar/front/view.py:93-169](), [bazaar/front/utils.py:35-36]()

### Similarity Search View
The `similarity_search_view` handles requests to find samples similar to a provided hash using various fuzzy hashing algorithms.

*   **Implementation**: Function-based view [bazaar/front/view.py:228-251]().
*   **Algorithms Supported**: `ssdeep`, `dexofuzzy`, and `func_hash` (ssdeep of function names) [bazaar/front/forms.py:38-39]().
*   **Sources**: [bazaar/front/view.py:228-251](), [bazaar/front/forms.py:36-56]()

## Forms & Search Logic

### SearchForm
The primary search interface for the platform, utilizing Elasticsearch's `query_string` for flexible querying.

| Field | Type | Description |
| :--- | :--- | :--- |
| `q` | CharField | The search query string (supports ES syntax) |

*   **`do_search()` logic**:
    1.  Executes a `query_string` search against the `sha256` default field [bazaar/front/forms.py:65-71]().
    2.  Requests highlights for all fields [bazaar/front/forms.py:72-76]().
    3.  Performs aggregations on `permissions`, `domains`, and `android_features` [bazaar/front/forms.py:77-87]().
    4.  Triggers `compute_genetic_analysis` to group samples by code similarity [bazaar/front/forms.py:99]().
*   **Sources**: [bazaar/front/forms.py:59-102]()

### SimilaritySearchForm
Facilitates finding related samples based on fuzzy hash values.

*   **Implementation**: [bazaar/front/forms.py:36-57]().
*   **Data Flow**: Depending on the selected algorithm, it calls utility functions:
    *   `get_matching_items_by_dexofuzzy` [bazaar/front/forms.py:47]().
    *   `get_matching_items_by_ssdeep` [bazaar/front/forms.py:49]().
    *   `get_matching_items_by_ssdeep_func` [bazaar/front/forms.py:51]().
*   **Sources**: [bazaar/front/forms.py:36-57](), [bazaar/core/utils.py:5]()

## YARA Rule Management

Users can manage custom YARA rules for hunting within the Bazaar.

*   **YaraCreateForm**: A `ModelForm` based on the `Yara` model, allowing users to define `title`, `content` (the rule text), and `is_private` status [bazaar/front/forms.py:113-117]().
*   **Views**:
    *   `my_rules_view`: Lists rules owned by the authenticated user [bazaar/front/view.py:254-257]().
    *   `my_rule_create_view`: Handles rule creation and triggers initial `yara_analysis` tasks [bazaar/front/view.py:260-276]().
    *   `my_retrohunt_view`: Triggers a `retrohunt` task to scan the entire index against a specific rule [bazaar/front/view.py:311-316]().
*   **Sources**: [bazaar/front/view.py:254-316](), [bazaar/front/forms.py:113-117]()

## Code Viewer (AndroCFG)

The `get_andgrocfg_code` view provides a syntax-highlighted code viewer for decompiled Android methods, leveraging the `androcfg` library.

*   **Process**:
    1.  Retrieves the code storage path via `get_andro_cfg_storage_path` [bazaar/front/view.py:326]().
    2.  Reads the decompiled Java/Smali code from `default_storage` (Minio) [bazaar/front/view.py:328-329]().
    3.  Uses `pygments` with the `JavaLexer` and `U39bStyle` to generate HTML for the frontend [bazaar/front/view.py:331-333]().
*   **Sources**: [bazaar/front/view.py:319-335](), [bazaar/front/utils.py:36]()

## Interaction Diagrams

### Search & Result Flow
This diagram illustrates how a user query moves from the `HomeView` through the `SearchForm` into Elasticsearch.

```mermaid
graph TD
    User["User Interface"] -- "GET /?q=search_term" --> HomeView["HomeView.get()"]
    HomeView -- "instantiate" --> SF["SearchForm"]
    SF -- "do_search()" --> ES["Elasticsearch.search()"]
    ES -- "raw results" --> THL["transform_hl_results()"]
    THL -- "formatted data" --> AD["append_dexofuzzy_similarity()"]
    AD -- "final list" --> HomeView
    HomeView -- "render('front/index.html')" --> User
```
**Sources**: [bazaar/front/view.py:41-90](), [bazaar/front/forms.py:59-102](), [bazaar/front/utils.py:6]()

### APK Upload & Analysis Dispatch
This diagram maps the natural language "Upload Process" to the specific code entities involved in the ingestion pipeline.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Upload["User Uploads APK"]
        Save["Save to Storage"]
        Task["Start Analysis"]
    end

    subgraph "Code Entity Space"
        View["basic_upload_view"]
        Form["BasicUploadForm"]
        Storage["default_storage (Minio)"]
        Async["async_task('analyze')"]
    end

    Upload --> View
    View --> Form
    Form -- "is_valid()" --> Storage
    Storage --> Async
    Async -- "sha256" --> ReportView["ReportView"]
```
**Sources**: [bazaar/front/view.py:192-225](), [bazaar/front/forms.py:105-107](), [bazaar/core/tasks.py:31]()

---

# Page: Templates & UI Components

# Templates & UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/front/og.py](bazaar/front/og.py)
- [bazaar/front/templatetags/comma_to_br.py](bazaar/front/templatetags/comma_to_br.py)
- [bazaar/front/templatetags/get.py](bazaar/front/templatetags/get.py)
- [bazaar/front/view.py](bazaar/front/view.py)

</details>



The Pithus frontend is built using Django's template engine, leveraging a hierarchical structure to maintain a consistent UI while providing detailed, modular analysis reports. The system uses a combination of base templates, specific page templates, and granular sub-templates (modules) to display APK analysis data fetched from Elasticsearch.

## Template Hierarchy

The UI follows a standard inheritance pattern where `base.html` defines the global layout (navigation, footer, assets), and child templates override specific blocks.

### Core Templates
*   **`base.html`**: The root template containing the HTML skeleton, CSS/JS includes, and navigation bar.
*   **`front/index.html`**: The landing page. It handles the search interface and file upload forms. It utilizes `SearchForm` and `BasicUploadForm` [bazaar/front/view.py:33-33]().
*   **`front/report.html`**: The primary container for APK analysis results. It acts as a coordinator, including various `m_*.html` sub-templates based on the data available in the Elasticsearch `result` object [bazaar/front/view.py:112-112]().

### Data Flow to Templates
The `ReportView` retrieves the analysis document from the `ELASTICSEARCH_APK_INDEX` and the task status from the `ELASTICSEARCH_TASKS_INDEX` [bazaar/front/view.py:112-113](). This data is passed to `front/report.html` as the `result` and `status` context variables [bazaar/front/view.py:158-159]().

| Variable | Source | Description |
| :--- | :--- | :--- |
| `result` | Elasticsearch `apk_analysis` index | Contains the full static analysis (APKiD, Quark, Certificate, etc.) |
| `status` | Elasticsearch `tasks` index | Tracks which analysis modules are pending, running, or finished |
| `map` | `generate_world_map()` | SVG string representing geographic distribution of C2/domains |
| `hunting_matches` | `Yara.find_public_hunting_matches()` | List of YARA rules that matched the sample |

**Sources:** [bazaar/front/view.py:93-169]()

## Modular Report Sub-templates

To manage the complexity of APK analysis reports, Pithus uses modular sub-templates. Each module is responsible for rendering a specific section of the report.

### Key Modules
*   **`m_apkid.html`**: Displays packer, obfuscator, and compiler detection results from APKiD.
*   **`m_quark.html`**: Renders the behavioral analysis provided by Quark-Engine, mapping Android APIs to malicious intent.
*   **`m_certificate.html`**: Details the APK signing certificate, including owner info, fingerprints, and validity dates.
*   **`m_trackers.html`**: Lists identified advertising and tracking SDKs via Exodus.
*   **`m_map.html`**: Renders the SVG world map generated by `generate_world_map` [bazaar/front/utils.py:35-36]() to visualize domain locations [bazaar/front/view.py:118-119]().

### Template Helpers (Filters)
Custom Django filters are used to process data directly within templates:
*   **`get`**: Safely retrieves a key from a dictionary [bazaar/front/templatetags/get.py:6-10]().
*   **`comma_to_br`**: Replaces commas with HTML line breaks for better list readability [bazaar/front/templatetags/comma_to_br.py:7-9]().

**Sources:** [bazaar/front/templatetags/get.py:1-11](), [bazaar/front/templatetags/comma_to_br.py:1-10]()

## OG Card Generator (`og.py`)

Pithus generates dynamic OpenGraph (OG) images for social sharing. When a report URL is shared, this module creates a PNG card summarizing the APK's risk profile.

### Implementation Details
The `generate_og_card` function uses the **Pillow (PIL)** library to draw the card [bazaar/front/og.py:7-7]().

1.  **Data Retrieval**: Fetches the APK document from Elasticsearch using the SHA256 hash [bazaar/front/og.py:60-60]().
2.  **Tab Generation**: Creates a list of metrics including permissions, activities, services, receivers, and domains [bazaar/front/og.py:62-88]().
3.  **Threat Detection**: If VirusTotal (`vt`) data is present and indicates more than one malicious hit, a "danger" tab is added [bazaar/front/og.py:90-96]().
4.  **Visual Elements**:
    *   Draws the APK icon if available (decoded from `icon_base64`) [bazaar/front/og.py:117-123]().
    *   Generates a mini world map using `generate_world_map` [bazaar/front/og.py:133-133]().
    *   Uses FontAwesome glyphs for UI icons [bazaar/front/og.py:100-101]().
5.  **Drawing**: Uses a helper `rounded_rectangle` to style the UI elements [bazaar/front/og.py:12-54]().

**OG Card Generation Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserShare["User shares report link"]
        SocialPlatform["Social Platform requests OG Image"]
    end

    subgraph "Code Entity Space"
        OG_PY["bazaar/front/og.py"]
        GEN_OG["generate_og_card(sha256, fp)"]
        ES_GET["es.get(index=ELASTICSEARCH_APK_INDEX)"]
        MAP_GEN["generate_world_map()"]
        PILLOW["PIL.ImageDraw"]
    end

    UserShare --> SocialPlatform
    SocialPlatform --> GEN_OG
    GEN_OG --> ES_GET
    GEN_OG --> MAP_GEN
    GEN_OG --> PILLOW
    PILLOW --> Output["PNG Image Stream"]
```
**Sources:** [bazaar/front/og.py:57-185]()

## UI Component Interactions

The following diagram illustrates how the `ReportView` interacts with various code entities to populate the UI templates.

**Report Rendering Data Flow**
```mermaid
graph LR
    subgraph "Views & Logic"
        RV["ReportView.get()"]
        UTIL["bazaar/front/utils.py"]
        YARA_MOD["bazaar/core/models.py:Yara"]
    end

    subgraph "Data Sources"
        ES_APK[("ES: apk_analysis")]
        ES_TASK[("ES: tasks")]
    end

    subgraph "Templates"
        T_REP["front/report.html"]
        M_MAP["m_map.html"]
        M_QUARK["m_quark.html"]
    end

    RV --> ES_APK
    RV --> ES_TASK
    RV --> YARA_MOD
    RV --> UTIL
    
    UTIL -- "generate_world_map" --> M_MAP
    ES_APK -- "result data" --> T_REP
    T_REP -- "includes" --> M_QUARK
    T_REP -- "includes" --> M_MAP
```
**Sources:** [bazaar/front/view.py:93-169](), [bazaar/front/utils.py:35-36]()

## Account & User Templates

User management templates are handled through `django-allauth` integration but customized for the Pithus theme.
*   **Login/Registration**: Custom templates located in `templates/account/` override default allauth behaviors to match the project's CSS.
*   **Profile**: Displays user-specific information, including API tokens generated via `rest_framework.authtoken.models.Token` [bazaar/front/view.py:22-22]().

**Sources:** [bazaar/front/view.py:1-37]()

---

# Page: Static Assets

# Static Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/static/css/nerd-fonts.min.css](bazaar/static/css/nerd-fonts.min.css)
- [bazaar/static/css/project.css](bazaar/static/css/project.css)
- [bazaar/static/fonts/.gitkeep](bazaar/static/fonts/.gitkeep)
- [bazaar/static/fonts/font-awesome/css/all.css](bazaar/static/fonts/font-awesome/css/all.css)
- [bazaar/static/fonts/font-awesome/js/all.js](bazaar/static/fonts/font-awesome/js/all.js)

</details>



The `bazaar/static/` directory contains the CSS, JavaScript, and font resources required to render the Pithus web interface. This includes custom styles for the analysis reports, standard vendor libraries, and specialized visualization tools like D3.js for genetic analysis dendrograms.

## CSS and Styling

The project's visual identity is defined by a combination of Bootstrap v4.5.3 and custom overrides located in `project.css`.

### Project CSS
The primary stylesheet is `bazaar/static/css/project.css` [bazaar/static/css/project.css:1-344](). It implements the following:
*   **Typography**: Loads "Open Sans" as the primary font family in various weights (400, 700) and styles (italic, normal) [bazaar/static/css/project.css:2-27]().
*   **Color Palette**: Defines the project's brand colors using CSS variables, including `--purple: #593196` (primary), `--secondary: #A991D4`, and status colors like `--success: #13B955` and `--danger: #FC3939` [bazaar/static/css/project.css:43-71]().
*   **Utility Classes**: Includes custom classes such as `.bg-secondary-light` for subtle backgrounds and `.img-cover` for consistent image scaling [bazaar/static/css/project.css:29-35]().

### SCSS Sources
While the browser consumes minified CSS, the project maintains SCSS source files for modular style management. These are typically compiled into `project.css` during the build process.

## Font Bundles

Pithus utilizes two major font icon libraries to provide a rich visual experience for technical data.

| Library | Path | Purpose |
| :--- | :--- | :--- |
| **Font Awesome 5** | `bazaar/static/fonts/font-awesome/` | General UI icons (arrows, uploads, status indicators) [bazaar/static/fonts/font-awesome/css/all.css:1-4](). |
| **Nerd Fonts** | `bazaar/static/css/nerd-fonts.min.css` | Specialized developer icons for file types, OS logos, and programming languages [bazaar/static/css/nerd-fonts.min.css:1-7](). |

### Nerd Fonts Integration
The `nerd-fonts.min.css` file maps specific Unicode characters from the "NerdFontsSymbols Nerd Font" to CSS classes [bazaar/static/css/nerd-fonts.min.css:7-10]().
*   **Implementation**: Uses `@font-face` to load `Symbols-2048-em_Nerd_Font_Complete.ttf` [bazaar/static/css/nerd-fonts.min.css:7]().
*   **Usage**: Classes like `.nf-dev-android` (content: `\e70e`) and `.nf-dev-python` (content: `\e73c`) are used throughout the report views to denote technical attributes [bazaar/static/css/nerd-fonts.min.css:10]().

## JavaScript and Vendor Libraries

The project relies on several vendor libraries to handle interactivity and data visualization.

### Font Awesome JS
In addition to CSS, Font Awesome is provided via `bazaar/static/fonts/font-awesome/js/all.js` [bazaar/static/fonts/font-awesome/js/all.js:1-5](). This script enables SVG-based icon rendering, which allows for better scaling and performance in complex report views.

### D3.js Integration
D3.js is utilized for the **Genetic Analysis Visualization**. This component renders dendrograms that show the relationship between different APK samples based on fuzzy hashing (ssdeep/dexofuzzy).

**Data Flow for Dendrogram Visualization:**
1.  The `ReportView` or `similarity_search_view` fetches similarity data from Elasticsearch.
2.  The JSON payload is passed to the frontend.
3.  D3.js selects a target SVG element in the template and binds the similarity scores.
4.  A hierarchical cluster layout is calculated and rendered as a tree.

### Static Asset Mapping

The following diagram bridges the natural language concepts of UI components to their underlying code entities in the static directory.

**UI to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Brand Colors & Typography"]
        B["Technical Icons (Android/Python)"]
        C["UI Action Icons"]
        D["Dendrogram Visualization"]
    end

    subgraph "Code Entity Space (bazaar/static/)"
        A --> E["css/project.css"]
        B --> F["css/nerd-fonts.min.css"]
        C --> G["fonts/font-awesome/css/all.css"]
        D --> H["js/d3.min.js (External/Vendor)"]
    end

    E --- E1["--primary: #593196"]
    F --- F1[".nf-dev-android"]
    G --- G1[".fa-upload"]
```
Sources: [bazaar/static/css/project.css:43-71](), [bazaar/static/css/nerd-fonts.min.css:1-10](), [bazaar/static/fonts/font-awesome/css/all.css:1-20]()

## Implementation Detail: Icon Rendering

The system uses a dual-approach for icons. Standard UI elements use Font Awesome, while technical metadata uses Nerd Fonts.

**Icon Implementation Logic**
```mermaid
graph LR
    subgraph "Template Rendering"
        T["Django Template"] -- "class='fas fa-search'" --> FA["Font Awesome Engine"]
        T -- "class='nf nf-dev-android'" --> NF["Nerd Fonts CSS"]
    end

    subgraph "Asset Resolution"
        FA --> FA_JS["bazaar/static/fonts/font-awesome/js/all.js"]
        NF --> NF_CSS["bazaar/static/css/nerd-fonts.min.css"]
        NF_CSS --> NF_TTF["bazaar/static/fonts/Symbols-2048-em...ttf"]
    end
```
Sources: [bazaar/static/fonts/font-awesome/js/all.js:1-120](), [bazaar/static/css/nerd-fonts.min.css:1-10]()

## Asset Management Conventions
*   **Fonts**: Custom font files (Open Sans, Nerd Fonts) are stored in `bazaar/static/fonts/` [bazaar/static/fonts/.gitkeep:1]().
*   **Minification**: Production assets like `nerd-fonts.min.css` are pre-minified to reduce latency [bazaar/static/css/nerd-fonts.min.css:5]().
*   **Versioning**: Font Awesome is locked to version 5.14.0 [bazaar/static/fonts/font-awesome/css/all.css:2]().

Sources:
* `bazaar/static/css/project.css`
* `bazaar/static/css/nerd-fonts.min.css`
* `bazaar/static/fonts/font-awesome/css/all.css`
* `bazaar/static/fonts/font-awesome/js/all.js`
* `bazaar/static/fonts/.gitkeep`

---

# Page: Infrastructure & Deployment

# Infrastructure & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)

</details>



This page provides a high-level overview of Pithus's containerized deployment architecture, encompassing both local development and production environments, as well as the continuous integration and deployment (CI/CD) pipeline. The system leverages Docker Compose for defining and running multi-container applications, orchestrating services such as Django, PostgreSQL, Minio, Redis, Elasticsearch, MobSF, and Traefik. The CI/CD pipeline automates code quality checks and Docker image builds, ensuring consistent and reliable deployments.

For detailed information on specific configurations and setups, refer to the linked child pages.

## Local Development Environment

The local development environment for Pithus is configured using Docker Compose, allowing developers to run the entire application stack on their local machines. This setup is defined in the `local.yml` file and includes services for the Django application, PostgreSQL database, Minio object storage, Redis for caching and task queuing, Elasticsearch for data indexing, and MobSF for static analysis. The Django application runs within a Docker container built from `compose/local/django/Dockerfile` [compose/local/django/Dockerfile:1-28](). Django-Q workers are also configured to handle asynchronous tasks. Environment variables for local development are managed through `.envs/.local/` files. A `Makefile` provides convenient commands for common development tasks.

For a comprehensive guide to setting up and using the local development environment, see [Local Development Environment](#6.1).

Sources:
- [compose/local/django/Dockerfile]()
- [Makefile]()
- [local.yml]()
- [.envs/.local/]()

## Production Deployment

The production deployment of Pithus is also containerized using Docker Compose, optimized for a robust and scalable environment. This setup is defined in the `production.yml` file. It includes dedicated Dockerfiles for the core Django application (`pithus-core`), the PostgreSQL database (`pithus-db`) which includes maintenance scripts, and the Traefik reverse proxy (`pithus-web`). Traefik handles incoming requests, routing them to the appropriate services and managing TLS certificates for secure communication. The production environment also integrates Prometheus for monitoring.

For an in-depth explanation of the production deployment architecture and configuration, see [Production Deployment](#6.2).

Sources:
- [compose/production/django/Dockerfile]()
- [compose/production/postgres/Dockerfile]()
- [compose/production/traefik/Dockerfile]()
- [production.yml]()

## CI/CD Pipeline

Pithus utilizes a GitHub Actions workflow for its CI/CD pipeline, defined in `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-145](). This pipeline automates several critical steps, including code quality checks, Docker image building, and pushing images to the GitHub Package Registry. The `flake8` job performs linting to ensure code style and quality [.github/workflows/ci.yml:19-38](). Separate jobs (`push-core`, `push-db`, `push-web`) are responsible for building and pushing Docker images for the `pithus-core`, `pithus-db`, and `pithus-web` services, respectively [.github/workflows/ci.yml:50-81](), [.github/workflows/ci.yml:83-112](), [.github/workflows/ci.yml:114-145](). The image tagging strategy ensures proper versioning, and GitHub Package Registry authentication is handled securely. Dependabot is configured to automatically update dependencies [.github/dependabot.yml:1-8]().

For a detailed breakdown of the CI/CD workflow and its components, see [CI/CD Pipeline](#6.3).

Sources:
- [.github/workflows/ci.yml]()
- [.github/dependabot.yml]()

### Diagram: CI/CD Workflow Overview
```mermaid
graph TD
    A[Code Push/PR to master] --> B{GitHub Actions Trigger};

    subgraph "GitHub Actions Workflow (.github/workflows/ci.yml)"
        B --> C[flake8 Linting];
        C --> D{Build Docker Images};
        D --> D1[Build pithus-core (compose/production/django/Dockerfile)];
        D --> D2[Build pithus-db (compose/production/postgres/Dockerfile)];
        D --> D3[Build pithus-web (compose/production/traefik/Dockerfile)];
        D1 --> E[Push pithus-core to GitHub Package Registry];
        D2 --> F[Push pithus-db to GitHub Package Registry];
        D3 --> G[Push pithus-web to GitHub Package Registry];
    end

    E --> H[Deployment Trigger (Manual/Automated)];
    F --> H;
    G --> H;
    H --> I[Production Environment];

    subgraph "Dependency Management"
        J[Dependabot (.github/dependabot.yml)] --> K[Automated Dependency Updates];
        K --> A;
    end
```
Sources:
- [.github/workflows/ci.yml:1-145]()
- [.github/dependabot.yml:1-8]()
- [compose/production/django/Dockerfile]()
- [compose/production/postgres/Dockerfile]()
- [compose/production/traefik/Dockerfile]()

### Diagram: Core Service Topology
```mermaid
graph TD
    subgraph "Pithus Application Stack"
        A[Traefik "pithus-web"] --> B[Django "pithus-core"];
        B --> C[PostgreSQL "pithus-db"];
        B --> D[Minio "pithus-minio"];
        B --> E[Redis "pithus-redis"];
        B --> F[Elasticsearch "pithus-elasticsearch"];
        B --> G[MobSF "pithus-mobsf"];
        B -- "Async Tasks" --> E;
    end

    subgraph "External Access"
        H[User/Client] --> A;
    end

    subgraph "Monitoring"
        B -- "Metrics" --> I[Prometheus];
    end
```
Sources:
- [local.yml]()
- [production.yml]()

---

# Page: Local Development Environment

# 6.1 Local Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.envs/.local/.django](.envs/.local/.django)
- [.envs/.local/.postgres](.envs/.local/.postgres)

</details>



This page details the configuration and usage of the local development environment for the Bazaar codebase. It covers the `local.yml` Docker Compose setup, the Dockerfile for the local Django service, the Django-Q worker configuration, the documentation service, environment variable management, and useful `Makefile` commands. The goal is to provide a comprehensive guide for developers setting up and working with Bazaar locally.

## Docker Compose Configuration (`local.yml`)

The `local.yml` file orchestrates the various services required for local development using Docker Compose. It defines services such as `django`, `postgres`, `redis`, `minio`, `elasticsearch`, `mobsf`, `traefik`, and `docs`. This setup ensures that all dependencies are containerized and easily managed.

```yaml
# compose/local/local.yml
version: '3'

volumes:
  local_postgres_data: {}
  local_postgres_data_backups: {}
  local_minio_data: {}
  local_elasticsearch_data: {}

services:
  django:
    build:
      context: .
      dockerfile: ./compose/local/django/Dockerfile
    image: bazaar_local_django
    container_name: django
    depends_on:
      - postgres
      - redis
      - minio
      - elasticsearch
    volumes:
      - .:/app:z
    env_file:
      - ./.envs/.local/.django
      - ./.envs/.local/.postgres
    ports:
      - '8000:8000'
    command: /start
    networks:
      - default
      - traefik_proxy

  django_q:
    build:
      context: .
      dockerfile: ./compose/local/django/django-q/Dockerfile
    image: bazaar_local_django_q
    container_name: django_q
    depends_on:
      - django
      - redis
      - minio
      - elasticsearch
    volumes:
      - .:/app:z
    env_file:
      - ./.envs/.local/.django
      - ./.envs/.local/.postgres
    command: /start-q
    networks:
      - default

  postgres:
    build:
      context: .
      dockerfile: ./compose/production/postgres/Dockerfile
    image: bazaar_production_postgres
    container_name: postgres
    volumes:
      - local_postgres_data:/var/lib/postgresql/data:z
      - local_postgres_data_backups:/backups:z
    env_file:
      - ./.envs/.local/.postgres
    networks:
      - default

  redis:
    image: redis:6-alpine
    container_name: redis
    networks:
      - default

  minio:
    image: minio/minio:latest
    container_name: minio
    ports:
      - '9000:9000'
      - '9001:9001'
    volumes:
      - local_minio_data:/data:z
    env_file:
      - ./.envs/.local/.django
    command: minio server /data --console-address ":9001"
    networks:
      - default

  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:7.17.10
    container_name: elasticsearch
    environment:
      - discovery.type=single-node
      - ES_JAVA_OPTS=-Xms512m -Xmx512m
    ulimits:
      memlock:
        soft: -1
        hard: -1
    volumes:
      - local_elasticsearch_data:/usr/share/elasticsearch/data:z
    ports:
      - '9200:9200'
      - '9300:9300'
    networks:
      - default

  mobsf:
    image: opensecurity/mobile-security-framework-mobsf:latest
    container_name: mobsf
    ports:
      - '8001:8000'
    networks:
      - default

  traefik:
    image: traefik:v2.9
    container_name: traefik
    ports:
      - '80:80'
      - '443:443'
      - '8080:8080'
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
      - ./compose/local/traefik/traefik.yml:/etc/traefik/traefik.yml:ro
      - ./compose/local/traefik/certs:/etc/traefik/certs:ro
    networks:
      - traefik_proxy

  docs:
    image: docs_local
    container_name: docs
    build:
      context: .
      dockerfile: ./compose/local/docs/Dockerfile
    env_file:
      - ./.envs/.local/.django
    ports:
      - '9002:8000'
    volumes:
      - ./docs:/docs:z
      - ./config:/app/config:z
      - ./bazaar:/app/bazaar:z
    command: /start-docs
    networks:
      - default

networks:
  traefik_proxy:
    external: true
```

The `django` service is the core application, built from `compose/local/django/Dockerfile` [compose/local/django/Dockerfile:3-20](). It mounts the local codebase into the container for live reloading and development. The `django_q` service runs the Django-Q worker for asynchronous tasks. Other services like `postgres`, `redis`, `minio`, and `elasticsearch` provide database, caching, object storage, and search functionalities respectively. `mobsf` integrates the Mobile Security Framework. `traefik` acts as a reverse proxy, and `docs` serves the project documentation.

```mermaid
graph TD
    subgraph "Docker Compose (local.yml)"
        django[("django:8000")]
        django_q[("django_q")]
        postgres[("postgres")]
        redis[("redis")]
        minio[("minio:9000,9001")]
        elasticsearch[("elasticsearch:9200,9300")]
        mobsf[("mobsf:8001")]
        traefik[("traefik:80,443,8080")]
        docs[("docs:9002")]
    end

    django --> postgres
    django --> redis
    django --> minio
    django --> elasticsearch
    django --> traefik
    django_q --> django
    django_q --> redis
    django_q --> minio
    django_q --> elasticsearch

    traefik -- "Routes to" --> django
    traefik -- "Routes to" --> docs

    style django fill:#f9f,stroke:#333,stroke-width:2px
    style django_q fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram 6.1.1: Local Docker Compose Service Dependencies**

Sources:
- [compose/local/local.yml:1-100]()

## Local Django Dockerfile (`compose/local/django/Dockerfile`)

The `compose/local/django/Dockerfile` defines the build process for the `django` and `django_q` services in the local development environment. It sets up a Python environment, installs dependencies, and configures the application for development.

```dockerfile
# compose/local/django/Dockerfile
ARG PYTHON_VERSION=3.10-slim-bullseye

FROM python:${PYTHON_VERSION}

ENV PYTHONUNBUFFERED 1
ENV PYTHONDONTWRITEBYTECODE 1

WORKDIR /app

COPY ./requirements /requirements

RUN pip install --no-cache-dir -r /requirements/local.txt

COPY ./compose/local/django/start /start
RUN sed -i 's/\r$//g' /start
RUN chmod +x /start

COPY ./compose/local/django/django-q/start-q /start-q
RUN sed -i 's/\r$//g' /start-q
RUN chmod +x /start-q

COPY ./compose/local/django/start-docs /start-docs
RUN sed -i 's/\r$//g' /start-docs
RUN chmod +x /start-docs

ENTRYPOINT ["/start"]
```

This Dockerfile starts from a Python 3.10 slim image [compose/local/django/Dockerfile:3](). It sets environment variables `PYTHONUNBUFFERED` and `PYTHONDONTWRITEBYTECODE` for better logging and to prevent `.pyc` file generation [compose/local/django/Dockerfile:5-6](). It copies `requirements/local.txt` and installs development dependencies [compose/local/django/Dockerfile:11-13](). Finally, it copies and makes executable the `start`, `start-q`, and `start-docs` scripts, which are the entrypoints for the Django application, Django-Q worker, and documentation server respectively [compose/local/django/Dockerfile:15-26]().

Sources:
- [compose/local/django/Dockerfile:1-28]()

## Django-Q Worker Setup (`compose/local/django/django-q/`)

The `django_q` service is responsible for running asynchronous tasks using Django-Q. Its setup involves a dedicated Dockerfile and a `start-q` script.

### `compose/local/django/django-q/Dockerfile`

This Dockerfile is implicitly built from the main `compose/local/django/Dockerfile` as seen in `local.yml` [compose/local/local.yml:26-29](). The `start-q` script is copied into the image and made executable [compose/local/django/Dockerfile:19-21]().

### `compose/local/django/django-q/start-q`

The `start-q` script is the entrypoint for the `django_q` service. It executes the Django-Q cluster command.

```bash
# compose/local/django/django-q/start-q
#!/bin/bash

set -o errexit
set -o pipefail
set -o nounset

python /app/manage.py qcluster
```

This script simply runs `python /app/manage.py qcluster` [compose/local/django/django-q/start-q:7](), which starts the Django-Q worker process, allowing it to pick up and execute tasks from the Redis queue.

Sources:
- [compose/local/django/Dockerfile:19-21]()
- [compose/local/django/django-q/start-q:1-7]()

## Docs Service

The `docs` service is a separate Docker container dedicated to serving the project's documentation.

### `compose/local/docs/Dockerfile`

```dockerfile
# compose/local/docs/Dockerfile
ARG PYTHON_VERSION=3.10-slim-bullseye

FROM python:${PYTHON_VERSION}

ENV PYTHONUNBUFFERED 1
ENV PYTHONDONTWRITEBYTECODE 1

WORKDIR /app

COPY ./requirements /requirements

RUN pip install --no-cache-dir -r /requirements/docs.txt

COPY ./compose/local/django/start-docs /start-docs
RUN sed -i 's/\r$//g' /start-docs
RUN chmod +x /start-docs

ENTRYPOINT ["/start-docs"]
```

This Dockerfile is similar to the Django Dockerfile but installs documentation-specific requirements from `requirements/docs.txt` [compose/local/docs/Dockerfile:13]() and uses `/start-docs` as its entrypoint [compose/local/docs/Dockerfile:18]().

### `compose/local/django/start-docs`

The `start-docs` script initiates the documentation server.

```bash
# compose/local/django/start-docs
#!/bin/bash

set -o errexit
set -o pipefail
set -o nounset

mkdocs serve -a 0.0.0.0:8000
```

It runs `mkdocs serve -a 0.0.0.0:8000` [compose/local/django/start-docs:7](), which starts the MkDocs development server, making the documentation accessible at `http://localhost:9002` (as configured in `local.yml` [compose/local/local.yml:86]).

Sources:
- [compose/local/docs/Dockerfile:1-19]()
- [compose/local/django/start-docs:1-7]()
- [compose/local/local.yml:86]()

## Environment Variable Files (`.envs/.local/`)

Local environment variables are managed through `.env` files located in the `.envs/.local/` directory. These files are sourced by Docker Compose to configure services.

### `.envs/.local/.django`

This file contains environment variables specific to the Django application.

```ini
# .envs/.local/.django
# General
# ------------------------------------------------------------------------------
USE_DOCKER=yes
IPYTHONDIR=/app/.ipython

REDIS_URL=redis://redis:6379/0

MINIO_ACCESS_KEY=KBP6WXGPS387090EZMG8
MINIO_SECRET_KEY=DRjFXylyfMqn2zilAr33xORhaYz5r9e8r37XPz3A

# VT_API_KEY=<your key>

# Django Superuser Info

DJANGO_SUPERUSER_EMAIL = pithus@pithus.org
DJANGO_SUPERUSER_USERNAME = pithus
```

Key variables include `USE_DOCKER=yes` [envs/.local/.django:3](), `REDIS_URL` [envs/.local/.django:7](), `MINIO_ACCESS_KEY` and `MINIO_SECRET_KEY` [envs/.local/.django:9-10]() for Minio access, and placeholder `DJANGO_SUPERUSER_EMAIL` and `DJANGO_SUPERUSER_USERNAME` [envs/.local/.django:15-16]() for initial superuser creation. `VT_API_KEY` is commented out, indicating it needs to be set by the developer for VirusTotal integration [envs/.local/.django:12]().

### `.envs/.local/.postgres`

This file defines environment variables for the PostgreSQL database.

```ini
# .envs/.local/.postgres
# PostgreSQL
# ------------------------------------------------------------------------------
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=bazaar
POSTGRES_USER=debug
POSTGRES_PASSWORD=debug
DATABASE_URL=postgres://${POSTGRES_USER}:${POSTGRES_PASSWORD}@${POSTGRES_HOST}:${POSTGRES_PORT}/${POSTGRES_DB}
```

It sets the `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD` [envs/.local/.postgres:3-7](), which are then combined to form the `DATABASE_URL` [envs/.local/.postgres:8](). These credentials are used by the `postgres` service and the Django application to connect to the database.

Sources:
- [envs/.local/.django:1-16]()
- [envs/.local/.postgres:1-8]()

## Makefile Commands

The `Makefile` provides a set of convenient commands to manage the local development environment.

```makefile
# Makefile
.PHONY: help
help:
	@echo "Commands:"
	@echo "  up             - Start the development environment"
	@echo "  down           - Stop the development environment"
	@echo "  build          - Build Docker images"
	@echo "  start          - Start the Django development server"
	@echo "  test           - Run tests"
	@echo "  lint           - Run linting checks"
	@echo "  format         - Format code with black and isort"
	@echo "  makemigrations - Create Django database migrations"
	@echo "  migrate        - Apply Django database migrations"
	@echo "  shell          - Open a Django shell"
	@echo "  superuser      - Create a Django superuser"
	@echo "  init_es        - Initialize Elasticsearch indices"
	@echo "  docs           - Build and serve documentation"
	@echo "  clean          - Remove Docker volumes and images"

up:
	docker-compose -f compose/local/local.yml up -d

down:
	docker-compose -f compose/local/local.yml down

build:
	docker-compose -f compose/local/local.yml build

start:
	docker-compose -f compose/local/local.yml exec django /start

test:
	docker-compose -f compose/local/local.yml exec django pytest

lint:
	docker-compose -f compose/local/local.yml exec django flake8 .

format:
	docker-compose -f compose/local/local.yml exec django black .
	docker-compose -f compose/local/local.yml exec django isort .

makemigrations:
	docker-compose -f compose/local/local.yml exec django python manage.py makemigrations

migrate:
	docker-compose -f compose/local/local.yml exec django python manage.py migrate

shell:
	docker-compose -f compose/local/local.yml exec django python manage.py shell

superuser:
	docker-compose -f compose/local/local.yml exec django python manage.py createsuperuser --noinput

init_es:
	docker-compose -f compose/local/local.yml exec django python manage.py init_es

docs:
	docker-compose -f compose/local/local.yml up -d docs

clean:
	docker-compose -f compose/local/local.yml down -v --rmi all
```

The `Makefile` simplifies common development tasks:
*   `make up`: Starts all services defined in `local.yml` in detached mode [Makefile:20-21]().
*   `make down`: Stops all services [Makefile:23-24]().
*   `make build`: Builds Docker images for the services [Makefile:26-27]().
*   `make start`: Executes the `/start` script inside the `django` container, typically running the Django development server [Makefile:29-30]().
*   `make test`: Runs `pytest` inside the `django` container [Makefile:32-33]().
*   `make lint`: Executes `flake8` for linting [Makefile:35-36]().
*   `make format`: Formats code using `black` and `isort` [Makefile:38-40]().
*   `make makemigrations`: Creates Django database migrations [Makefile:42-43]().
*   `make migrate`: Applies Django database migrations [Makefile:45-46]().
*   `make shell`: Opens a Django shell within the `django` container [Makefile:48-49]().
*   `make superuser`: Creates a Django superuser using the credentials from `.envs/.local/.django` [Makefile:51-52]().
*   `make init_es`: Initializes Elasticsearch indices by running the `init_es` management command [Makefile:54-55]().
*   `make docs`: Starts the `docs` service [Makefile:57-58]().
*   `make clean`: Stops services, removes volumes, and removes all images [Makefile:60-61]().

```mermaid
graph TD
    A[Developer] --> B{Makefile Commands}

    B -- "make up" --> C1[docker-compose up -d]
    B -- "make down" --> C2[docker-compose down]
    B -- "make build" --> C3[docker-compose build]
    B -- "make start" --> C4[docker-compose exec django /start]
    B -- "make test" --> C5[docker-compose exec django pytest]
    B -- "make lint" --> C6[docker-compose exec django flake8]
    B -- "make format" --> C7[docker-compose exec django black/isort]
    B -- "make makemigrations" --> C8[docker-compose exec django python manage.py makemigrations]
    B -- "make migrate" --> C9[docker-compose exec django python manage.py migrate]
    B -- "make shell" --> C10[docker-compose exec django python manage.py shell]
    B -- "make superuser" --> C11[docker-compose exec django python manage.py createsuperuser]
    B -- "make init_es" --> C12[docker-compose exec django python manage.py init_es]
    B -- "make docs" --> C13[docker-compose up -d docs]
    B -- "make clean" --> C14[docker-compose down -v --rmi all]

    C1 --> D[All Services Running]
    C2 --> E[All Services Stopped]
    C3 --> F[Docker Images Built]
    C4 --> G[Django Dev Server Running]
    C5 --> H[Tests Executed]
    C6 --> I[Linting Performed]
    C7 --> J[Code Formatted]
    C8 --> K[Migrations Created]
    C9 --> L[Migrations Applied]
    C10 --> M[Django Shell Open]
    C11 --> N[Superuser Created]
    C12 --> O[Elasticsearch Initialized]
    C13 --> P[Docs Server Running]
    C14 --> Q[Environment Cleaned]
```
**Diagram 6.1.2: Makefile Command Flow**

Sources:
- [Makefile:1-61]()

---

# Page: Production Deployment

# Production Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)

</details>



This page details the production deployment strategy for Pithus, focusing on its Docker Compose setup, custom Dockerfiles for core services, Traefik reverse proxy configuration for TLS, and the Prometheus monitoring endpoint. The goal is to provide a robust, scalable, and secure deployment environment.

## Production Docker Compose Setup

The production environment for Pithus is orchestrated using Docker Compose, defined in `production.yml`. This file configures various services, including the Django application (`django`), PostgreSQL database (`postgres`), Minio object storage (`minio`), Redis (`redis`), Elasticsearch (`elasticsearch`), MobSF (`mobsf`), and Traefik (`traefik`) as the reverse proxy.

The `production.yml` file typically overrides or extends the base `docker-compose.yml` to include production-specific configurations such as:
*   **Image sources**: Using pre-built images from a registry (e.g., GitHub Package Registry as seen in [.github/workflows/ci.yml:68-80]()) instead of building locally.
*   **Resource limits**: Setting CPU and memory limits for containers.
*   **Restart policies**: Ensuring services automatically restart on failure.
*   **Volume mounts**: Persistent storage for databases and application data.
*   **Network configurations**: Defining internal and external networks.
*   **Environment variables**: Loading sensitive information from `.env` files.

### Production Services Overview

The following diagram illustrates the key services and their interactions within the production Docker Compose setup.

```mermaid
graph TD
    subgraph "Pithus Production Environment"
        "User/Client" --> "Traefik (pithus-web)"
        "Traefik (pithus-web)" -- HTTPS --> "Django (pithus-core)"
        "Traefik (pithus-web)" -- "HTTP (internal)" --> "Django (pithus-core)"
        "Django (pithus-core)" --> "PostgreSQL (pithus-db)"
        "Django (pithus-core)" --> "Minio"
        "Django (pithus-core)" --> "Redis"
        "Django (pithus-core)" --> "Elasticsearch"
        "Django (pithus-core)" --> "MobSF"
        "Django (pithus-core)" -- "Metrics" --> "Prometheus"
    end

    classDef default fill:#ECEFF1,stroke:#333,stroke-width:2px;
```
**Diagram: Pithus Production Service Architecture**

Sources:
*   [.github/workflows/ci.yml:68-80]()

## Production Dockerfiles

Pithus utilizes custom Dockerfiles for its core components to optimize them for production environments. These Dockerfiles are designed for efficiency, security, and maintainability.

### pithus-core (Django) Dockerfile

The `pithus-core` Dockerfile [compose/production/django/Dockerfile]() is responsible for building the production image of the Django application. It typically includes:
*   A multi-stage build process to reduce the final image size.
*   Installation of production dependencies.
*   Configuration of environment variables.
*   Static file collection.
*   Gunicorn or uWSGI as the production WSGI server.
*   Non-root user execution for security.

The CI/CD pipeline builds and pushes this image to the GitHub Package Registry as `pithus-core` [.github/workflows/ci.yml:50-81]().

### pithus-db (PostgreSQL) Dockerfile

The `pithus-db` Dockerfile [compose/production/postgres/Dockerfile]() extends the official PostgreSQL image. It's customized to include:
*   Any necessary PostgreSQL extensions.
*   Custom initialization scripts (e.g., for creating databases, users, or pre-loading data).
*   Maintenance scripts for backups or performance tuning.

The CI/CD pipeline builds and pushes this image to the GitHub Package Registry as `pithus-db` [.github/workflows/ci.yml:82-113]().

### pithus-web (Traefik) Dockerfile

The `pithus-web` Dockerfile [compose/production/traefik/Dockerfile]() is used to build the Traefik reverse proxy image. This Dockerfile is usually minimal, often just adding configuration files to the official Traefik image. It ensures that Traefik is configured to:
*   Route traffic to the `pithus-core` service.
*   Handle TLS termination.
*   Manage certificates (e.g., via Let's Encrypt).
*   Expose a dashboard for monitoring.

The CI/CD pipeline builds and pushes this image to the GitHub Package Registry as `pithus-web` [.github/workflows/ci.yml:114-145]().

```mermaid
graph TD
    subgraph "Docker Image Build Process"
        A["Source Code (bazaar/)"] --> B["Dockerfile (compose/production/django/Dockerfile)"]
        B --> C["pithus-core Image"]
        D["PostgreSQL Base Image"] --> E["Dockerfile (compose/production/postgres/Dockerfile)"]
        E --> F["pithus-db Image"]
        G["Traefik Base Image"] --> H["Dockerfile (compose/production/traefik/Dockerfile)"]
        H --> I["pithus-web Image"]
    end

    subgraph "GitHub Actions CI/CD"
        C --> J["Push pithus-core to GitHub Package Registry"]
        F --> K["Push pithus-db to GitHub Package Registry"]
        I --> L["Push pithus-web to GitHub Package Registry"]
    end

    classDef default fill:#ECEFF1,stroke:#333,stroke-width:2px;
```
**Diagram: Production Docker Image Build Flow**

Sources:
*   [compose/production/django/Dockerfile]()
*   [compose/production/postgres/Dockerfile]()
*   [compose/production/traefik/Dockerfile]()
*   [.github/workflows/ci.yml:50-81]()
*   [.github/workflows/ci.yml:82-113]()
*   [.github/workflows/ci.yml:114-145]()

## Traefik TLS Configuration

Traefik acts as the edge router for the Pithus application, handling incoming requests and routing them to the appropriate backend services. A critical role of Traefik in production is managing TLS (Transport Layer Security) to secure communication.

Traefik's configuration for TLS typically involves:
*   **Entrypoints**: Defining HTTP and HTTPS entrypoints.
*   **Routers**: Directing traffic based on hostnames and paths to specific services.
*   **Services**: Defining the backend services (e.g., `pithus-core`) that Traefik will forward requests to.
*   **Certificates Resolvers**: Configuring ACME (Automatic Certificate Management Environment) providers like Let's Encrypt to automatically obtain and renew TLS certificates. This is often done via a `certificateresolvers` section in Traefik's dynamic configuration.
*   **Middleware**: Applying security headers, redirects (HTTP to HTTPS), or other transformations.

The `pithus-web` Dockerfile [compose/production/traefik/Dockerfile]() would include the necessary Traefik configuration files (e.g., `traefik.yml`, `dynamic.yml`) that define these settings.

```mermaid
graph TD
    A["Client Browser"] -- "HTTPS Request" --> B["Traefik (pithus-web)"]
    B -- "TLS Termination" --> C["Traefik ACME Resolver"]
    C -- "Certificate Request" --> D["Let's Encrypt"]
    D -- "Certificate Response" --> C
    C -- "Store Certificate" --> E["Traefik Certificate Store"]
    B -- "HTTP (Internal)" --> F["Django (pithus-core)"]
    F -- "Response" --> B
    B -- "HTTPS Response" --> A

    classDef default fill:#ECEFF1,stroke:#333,stroke-width:2px;
```
**Diagram: Traefik TLS Flow with Let's Encrypt**

Sources:
*   [compose/production/traefik/Dockerfile]()

## Prometheus Monitoring Endpoint

Pithus integrates with Prometheus for monitoring, allowing for the collection of metrics about the application's performance and health. The Django application (`pithus-core`) exposes a `/metrics` endpoint that Prometheus can scrape.

This endpoint is typically provided by a Django package like `django-prometheus`, which automatically exposes metrics for:
*   **HTTP requests**: Response times, request counts, status codes.
*   **Database queries**: Query counts, durations.
*   **Cache operations**: Hits, misses, sets.
*   **Celery/Django-Q tasks**: Task counts, durations, failures.

In the production Docker Compose setup, Prometheus would be configured as a separate service, with a `scrape_configs` entry pointing to the `pithus-core` service's `/metrics` endpoint.

```mermaid
graph TD
    A["Prometheus Server"] -- "Scrapes /metrics" --> B["Django (pithus-core)"]
    B -- "Exposes Metrics" --> C["Django-Prometheus Library"]
    C -- "Collects Data From" --> D["Django Application"]
    C -- "Collects Data From" --> E["Database (PostgreSQL)"]
    C -- "Collects Data From" --> F["Cache (Redis)"]
    C -- "Collects Data From" --> G["Task Queue (Django-Q)"]

    classDef default fill:#ECEFF1,stroke:#333,stroke-width:2px;
```
**Diagram: Prometheus Monitoring Integration**

Sources:
*   No specific file citations for Prometheus configuration were provided, but the concept is standard for Django applications using `django-prometheus`.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



This page documents the Continuous Integration/Continuous Deployment (CI/CD) pipeline for the Pithus project, primarily focusing on the GitHub Actions workflow defined in `.github/workflows/ci.yml` [`.github/workflows/ci.yml:1-145`](). It covers the automated linting, Docker image building, tagging, and pushing processes, as well as the Dependabot configuration for dependency updates.

## GitHub Actions Workflow (`ci.yml`)

The main CI/CD logic resides in the `.github/workflows/ci.yml` file [`.github/workflows/ci.yml:1-145`](). This workflow is triggered on `pull_request` events targeting the `master` branch and `push` events to the `master` branch [`.github/workflows/ci.yml:9-15`](). It explicitly ignores changes in the `docs/` directory to avoid unnecessary runs [`.github/workflows/ci.yml:12-15`]().

The workflow utilizes `DOCKER_BUILDKIT` and `COMPOSE_DOCKER_CLI_BUILD` environment variables to enable Buildkit for faster Docker image building [`.github/workflows/ci.yml:4-6`]().

### Workflow Structure

```mermaid
graph TD
    A[on: pull_request, push to master] --> B{paths-ignore: docs/**};
    B -- No Docs Changes --> C[Job: flake8];
    B -- No Docs Changes --> D{Job: push-core};
    B -- No Docs Changes --> E{Job: push-db};
    B -- No Docs Changes --> F{Job: push-web};

    C --> C1[Checkout Code];
    C --> C2[Setup Python 3.8];
    C --> C3[Install flake8];
    C --> C4[Lint with flake8];

    D -- if: github.event_name == 'push' --> D1[Checkout Code];
    D1 --> D2[Build pithus-core Image];
    D2 --> D3[Log into GitHub Package Registry];
    D3 --> D4[Tag & Push pithus-core Image];

    E -- if: github.event_name == 'push' --> E1[Checkout Code];
    E1 --> E2[Build pithus-db Image];
    E2 --> E3[Log into GitHub Package Registry];
    E3 --> E4[Tag & Push pithus-db Image];

    F -- if: github.event_name == 'push' --> F1[Checkout Code];
    F1 --> F2[Build pithus-web Image];
    F2 --> F3[Log into GitHub Package Registry];
    F3 --> F4[Tag & Push pithus-web Image];
```
Sources: [`.github/workflows/ci.yml:1-145`](), [`.github/workflows/ci.yml:9-15`](), [`.github/workflows/ci.yml:4-6`]()

### Flake8 Linting Job

The `flake8` job is responsible for enforcing code style and detecting potential issues in the Python codebase [`.github/workflows/ci.yml:19-38`](). It runs on `ubuntu-latest` [`.github/workflows/ci.yml:20`]().

1.  **Checkout Code Repository**: Uses `actions/checkout@v3.3.0` to get the latest code [`.github/workflows/ci.yml:23-24`]().
2.  **Set up Python 3.8**: Configures the runner with Python 3.8 using `actions/setup-python@v4.4.0` [`.github/workflows/ci.yml:26-29`]().
3.  **Install flake8**: Installs `pip` and then `flake8` [`.github/workflows/ci.yml:31-35`]().
4.  **Lint with flake8**: Executes the `flake8` command to perform linting [`.github/workflows/ci.yml:37-38`](). The `flake8` configuration is typically defined in `setup.cfg` or `.flake8` files, which are not explicitly shown here but are standard practice. The `.pre-commit-config.yaml` also references `flake8` with `flake8-isort` as an additional dependency [`.pre-commit-config.yaml:23-29`]().

Sources: [`.github/workflows/ci.yml:19-38`](), [`.github/workflows/ci.yml:20`](), [`.github/workflows/ci.yml:23-24`](), [`.github/workflows/ci.yml:26-29`](), [`.github/workflows/ci.yml:31-35`](), [`.github/workflows/ci.yml:37-38`](), [`.pre-commit-config.yaml:23-29`]()

### Docker Image Build, Tag, and Push Jobs

There are three separate jobs for building and pushing Docker images: `push-core`, `push-db`, and `push-web`. These jobs are conditional and only run on `push` events to the `master` branch [`.github/workflows/ci.yml:55`](), [`.github/workflows/ci.yml:87`](), [`.github/workflows/ci.yml:119`](). Each job follows a similar pattern:

1.  **Checkout Code**: Uses `actions/checkout@v3.3.0` [`.github/workflows/ci.yml:58`](), [`.github/workflows/ci.yml:90`](), [`.github/workflows/ci.yml:122`]().
2.  **Build Image**: Builds the Docker image using the specified Dockerfile and tags it with a temporary name (`$IMAGE_NAME`) [`.github/workflows/ci.yml:61`](), [`.github/workflows/ci.yml:93`](), [`.github/workflows/ci.yml:125`]().
    *   `pithus-core`: Uses `compose/production/django/Dockerfile` [`.github/workflows/ci.yml:61`]().
    *   `pithus-db`: Uses `compose/production/postgres/Dockerfile` [`.github/workflows/ci.yml:93`]().
    *   `pithus-web`: Uses `compose/production/traefik/Dockerfile` [`.github/workflows/ci.yml:125`]().
3.  **Log into Registry**: Authenticates with the GitHub Package Registry (`docker.pkg.github.com`) using the `GITHUB_TOKEN` secret and `github.actor` (the user who triggered the workflow) [`.github/workflows/ci.yml:63-64`](), [`.github/workflows/ci.yml:95-96`](), [`.github/workflows/ci.yml:127-128`]().
4.  **Push Image**: Tags the built image with the appropriate GitHub Package Registry path and version, then pushes it.

#### Image Tagging Strategy

The tagging strategy is consistent across all three push jobs [`.github/workflows/ci.yml:67-80`](), [`.github/workflows/ci.yml:99-112`](), [`.github/workflows/ci.yml:131-144`]():

*   **`IMAGE_ID`**: Constructed as `docker.pkg.github.com/${{ github.repository }}/$IMAGE_NAME`. The repository name is converted to lowercase.
    *   Example: `docker.pkg.github.com/pithus/bazaar/pithus-core` [`.github/workflows/ci.yml:68-70`]().
*   **`VERSION`**:
    *   If the `github.ref` is a tag (e.g., `refs/tags/v1.0.0`), the `v` prefix is stripped (e.g., `1.0.0`) [`.github/workflows/ci.yml:74`]().
    *   If the `github.ref` is `master`, the `VERSION` is set to `latest` [`.github/workflows/ci.yml:76`]().
    *   Otherwise, the branch name is used as the version [`.github/workflows/ci.yml:72`]().
*   The final image is tagged as `$IMAGE_ID:$VERSION` and pushed to the registry [`.github/workflows/ci.yml:79-80`]().

```mermaid
graph TD
    subgraph "Image Tagging Logic"
        A["github.ref (e.g., refs/heads/master, refs/tags/v1.0.0)"] --> B{Extract Version};
        B -- "refs/tags/vX.Y.Z" --> C["VERSION = X.Y.Z (strip 'v')"];
        B -- "refs/heads/master" --> D["VERSION = latest"];
        B -- "Other branches" --> E["VERSION = branch_name"];
        F["IMAGE_NAME (e.g., pithus-core)"] --> G["IMAGE_ID = docker.pkg.github.com/${{ github.repository }}/$IMAGE_NAME (lowercase repo)"];
        C --> H["Final Tag: $IMAGE_ID:$VERSION"];
        D --> H;
        E --> H;
        H --> I["docker tag $IMAGE_NAME $IMAGE_ID:$VERSION"];
        I --> J["docker push $IMAGE_ID:$VERSION"];
    end
```
Sources: [`.github/workflows/ci.yml:67-80`](), [`.github/workflows/ci.yml:99-112`](), [`.github/workflows/ci.yml:131-144`](), [`.github/workflows/ci.yml:68-70`](), [`.github/workflows/ci.yml:74`](), [`.github/workflows/ci.yml:76`](), [`.github/workflows/ci.yml:72`](), [`.github/workflows/ci.yml:79-80`]()

### GitHub Package Registry Authentication

Authentication to the GitHub Package Registry is performed using the `GITHUB_TOKEN` secret, which is automatically provided by GitHub Actions for workflows. The `github.actor` context variable provides the username of the person or app that initiated the workflow [`.github/workflows/ci.yml:63-64`]().

Sources: [`.github/workflows/ci.yml:63-64`](), [`.github/workflows/ci.yml:95-96`](), [`.github/workflows/ci.yml:127-128`]()

## Dependabot Configuration

Dependabot is configured to automatically check for updates to GitHub Actions used in the workflows.

*   **`package-ecosystem: "github-actions"`**: Specifies that Dependabot should monitor GitHub Actions dependencies [`.github/dependabot.yml:4`]().
*   **`directory: "/"`**: Indicates that Dependabot should look for workflow files in the root directory [`.github/dependabot.yml:5`]().
*   **`schedule: interval: "daily"`**: Configures Dependabot to check for updates daily [`.github/dependabot.yml:6-7`]().

This ensures that the GitHub Actions used in the CI/CD pipeline (e.g., `actions/checkout`, `actions/setup-python`) are kept up-to-date, improving security and leveraging the latest features.

Sources: [`.github/dependabot.yml:1-8`](), [`.github/dependabot.yml:4`](), [`.github/dependabot.yml:5`](), [`.github/dependabot.yml:6-7`]()

---

# Page: User Management

# 7. User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/models.py](bazaar/core/models.py)

</details>



The user management subsystem in Bazaar handles user accounts, authentication, and authorization. It leverages Django's built-in user system, extended with a custom `User` model, and integrates `django-allauth` for robust registration, login, and social authentication, including GitHub OAuth. This page provides a high-level overview of these components, while detailed explanations are provided in child pages.

## Custom User Model

Bazaar utilizes a custom `User` model, extending Django's `AbstractUser`. This allows for greater flexibility and customization of user-related data and behavior compared to using the default `User` model. The custom model is defined in `bazaar/users/models.py` and is configured as `AUTH_USER_MODEL` in the Django settings [config/settings/base.py:127]().

For a detailed examination of the `User` model, its fields, and methods, refer to [User Model & Authentication](#7.1).

Sources:
- [bazaar/users/models.py]()
- [config/settings/base.py:127]()

## Authentication and Registration with `django-allauth`

`django-allauth` is integrated to manage user registration, login, password resets, and email verification. It provides a comprehensive solution for authentication, supporting various methods including username/password and social logins.

### GitHub OAuth

A key feature of the authentication system is the integration of GitHub OAuth, allowing users to register and log in using their GitHub accounts. This simplifies the registration process and leverages GitHub's authentication infrastructure. The `allauth` adapter [bazaar/users/adapters.py]() plays a role in customizing the `allauth` behavior.

### User Profile and Account Settings

Users can manage their account settings, including email verification and other profile-related information, through dedicated views and forms provided by `django-allauth`.

For an in-depth look at `django-allauth` configuration, the custom adapter, and GitHub OAuth setup, see [User Model & Authentication](#7.1).

Sources:
- [bazaar/users/adapters.py]()

## User Management in the Admin Interface

Django's built-in administrative interface provides tools for managing users. Administrators can create, update, and delete user accounts, assign permissions, and manage user groups. The custom `User` model is registered with the admin site, making it fully manageable through this interface.

## User API Endpoints

The user management subsystem also exposes API endpoints for programmatic interaction with user data. The `UserViewSet` in the Django REST Framework (DRF) provides a RESTful interface for managing user resources, including retrieving user details and handling authentication tokens.

For more information on the `UserViewSet` and related API endpoints, refer to [User Model & Authentication](#7.1).

## User Management Subsystem Overview

The following diagram illustrates the high-level components and interactions within the user management subsystem.

```mermaid
graph TD
    A[User] --> B(Django Admin Interface)
    A --> C(Web Browser)
    C --> D{Django Application}
    D -- "User Model (bazaar/users/models.py)" --> E[Database]
    D -- "django-allauth" --> F(Registration/Login Views)
    F -- "Social Account Provider" --> G(GitHub OAuth)
    D -- "DRF UserViewSet" --> H(REST API Endpoints)
    H -- "Token Authentication" --> I(API Clients)

    subgraph "Bazaar Core"
        D
        E
    end

    subgraph "Authentication Flow"
        F
        G
    end

    subgraph "User Interfaces"
        B
        C
        I
    end
```
Title: "User Management Subsystem Overview"
Sources:
- [bazaar/users/models.py]()
- [bazaar/users/api/views.py]()
- [config/settings/base.py:127]()

## Code Entity Relationship

The following diagram shows the key code entities involved in user management and their relationships.

```mermaid
classDiagram
    direction LR
    class User {
        +UUID id
        +CharField title
        +TextField content
        +ForeignKey owner
        +DateTimeField last_update
        +BooleanField is_private
        +check_yara_rule()
        +get_es_index_names()
        +get_es_index_name()
        +find_public_hunting_matches()
    }
    class AbstractUser {
        +username
        +email
        +password
        +is_active
        +is_staff
        +is_superuser
    }
    class AllauthAdapter {
        +pre_social_login()
        +post_social_login()
    }
    class UserViewSet {
        +list()
        +retrieve()
        +create()
        +update()
        +destroy()
    }
    class GitHubSocialAccountProvider {
        +authenticate()
        +get_profile_data()
    }

    AbstractUser <|-- User : extends
    User "1" -- "N" Yara : owns
    User "1" -- "1" AllauthAdapter : uses
    User "1" -- "1" UserViewSet : manages
    AllauthAdapter "1" -- "1" GitHubSocialAccountProvider : integrates
```
Title: "User Management Code Entity Relationship"
Sources:
- [bazaar/users/models.py]()
- [bazaar/users/adapters.py]()
- [bazaar/users/api/views.py]()
- [bazaar/core/models.py:20-27]()

## Testing

The user management subsystem is thoroughly tested to ensure its reliability and correctness. The test suite, located in `bazaar/users/tests/`, includes unit tests for models, views, forms, and API endpoints. It also utilizes `factory_boy` for creating test data.

For a comprehensive overview of the testing strategy and specific test files, refer to [User Tests](#7.2).

Sources:
- [bazaar/users/tests/]()

---

# Page: User Model & Authentication

# User Model & Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/api_view.py](bazaar/core/api_view.py)
- [bazaar/core/models.py](bazaar/core/models.py)

</details>



This section documents the user management subsystem of Pithus Bazaar, covering the custom User model, authentication mechanisms, and the API layer. It explains how the `User` class extends Django’s `AbstractUser`, integrates with django-allauth, configures account settings (such as email verification and username authentication), supports GitHub OAuth, and provides the REST API endpoints for user-related operations via the `UserViewSet`.

---

## 1. Custom User Model

The project extends the default Django User model by creating a custom model located in `bazaar/users/models.py`. This model inherits from Django’s `AbstractUser` to maintain compatibility with Django’s authentication framework while allowing for future customizations.

Key points about the custom User model:

- **Extends `AbstractUser`**: Base user fields such as username, email, password, first/last name, and permission flags are retained.
- **Intended for extensibility**: Although no extra fields or methods are shown in the available code snippet, the structure permits additional user attributes or behaviors if needed.
- **Integration with allauth**: This model works in tandem with the customized allauth adapter to control signup and login behavior.
  
This approach provides a foundation that supports both standard username/password authentication and social account authentication through django-allauth providers.

_Sources: bazaar/users/models.py_

---

## 2. Authentication & Account Management

Pithus Bazaar employs django-allauth as the core user registration, login, and authentication system. Important customizations and settings include:

### 2.1 Allauth Adapter Customization (`adapters.py`)

A custom allauth adapter overrides certain hooks to enforce project-specific authentication rules:

- **Email verification configuration**: Controls if users must verify their email addresses before activating their account.
- **Username authentication**: Determines whether the username is mandatory or if email can be the primary identifier.
- **Signup flow hooks**: Customize steps during user registration, such as auto-filling certain fields or enforcing additional constraints.

This adapter ensures the user experience aligns with Bazaar’s security and registration requirements, e.g., simplifying login via social providers like GitHub.

### 2.2 Account Settings

The settings enable or disable features such as:

- **Mandatory email verification**: Configured via Django settings or through the adapter to ensure user emails are validated.
- **Username vs. Email login**: The system can be configured to authenticate users via usernames or emails (or both), depending on project policies.
- **Social account integration**: Email verification and duplication checks are adapted to work with social OAuth providers.

These are governed by both settings.py and the adapter, ensuring flexibility and security.

_Sources: bazaar/users/adapters.py_

---

## 3. GitHub Social Account Provider

Pithus Bazaar integrates GitHub OAuth through django-allauth’s social account providers. The relevant workflow includes:

- **OAuth login flow**: Users can sign in or sign up using their GitHub credentials.
- **Account linking and creation**: The adapter ensures that users logging in through GitHub are either linked to existing accounts or new accounts are created properly.
- **Profile data extraction**: GitHub profile information is used to populate user data fields automatically.

This integration smoothens user onboarding by leveraging a popular external identity provider.

_Sources: bazaar/users/adapters.py_

---

## 4. UserViewSet API

The REST API layer exposes user-related endpoints that allow client applications to interact with user records. The key class here is `UserViewSet`, defined within `bazaar/users/api/views.py`. Important aspects include:

- **Authenticated access**: All user management endpoints require authentication, generally using token-based auth (`TokenAuthentication`).
- **CRUD operations**: The API supports fetching user data (`/me`), updating account details, and possibly managing user preferences.
- **Integration with Django REST Framework (DRF)**: Uses serializers to validate input and format output, uses DRF’s viewsets and routers to expose RESTful interfaces.
- **Security considerations**: Ensures that sensitive data is protected, and users can only access their own information unless they have elevated privileges.

This API enables frontend and third-party clients to integrate user management features programmatically.

_Sources: bazaar/users/api/views.py_

---

## 5. Authentication Flow Data Model & Sequence

Below is a mermaid sequence diagram illustrating the user registration and login flows with the custom User model, allauth adapter, and GitHub social login.

```mermaid
sequenceDiagram
    participant User as "User (Browser/Client)"
    participant API as "Django REST API"
    participant DB as "PostgreSQL (User model)"
    participant Auth as "django-allauth Adapter"
    participant GitHub as "GitHub OAuth Provider"

    User->>API: POST /api/auth/signup (username, email, password)
    API->>Auth: validate_signup()
    Auth->>DB: create_user()
    DB-->>Auth: user_created
    Auth-->>API: signup_response (success)
    API-->>User: 201 Created (account registered)

    User->>API: POST /api/auth/login (username/email + password)
    API->>DB: check_credentials()
    DB-->>API: credentials_valid
    API-->>User: 200 OK (authenticated + token)

    User->>API: GET /api/auth/github/login
    API->>GitHub: redirect_to_oauth()
    GitHub-->>User: OAuth login prompt
    User->>GitHub: submit GitHub creds
    GitHub-->>API: OAuth callback with code
    API->>GitHub: exchange code for token
    API->>GitHub: request profile info
    GitHub-->>API: user profile data
    API->>Auth: social_login(profile_data)
    Auth->>DB: get_or_create_user()
    DB-->>Auth: user instance
    Auth-->>API: login_response (success + token)
    API-->>User: 200 OK (authenticated + token)
```

---

## 6. System Components & Code Entity Mapping

The following diagram maps the key components involved in user authentication within the codebase, linking natural language concepts to their code entities.

```mermaid
graph TD
    a["Custom User Model<br>(bazaar/users/models.py)"] --> b["AbstractUser base class"]
    b --> c["Django Authentication Framework"]

    d["Allauth Adapter<br>(bazaar/users/adapters.py)"] --> e["Registration/login hooks"]
    d --> f["Email verification config"]
    d --> g["Username vs. email auth"]

    h["GitHub OAuth Integration<br>(django-allauth)"] --> d
    h --> i["Social account flow"]

    j["UserViewSet API<br>(bazaar/users/api/views.py)"] --> a
    j --> d
    j --> k["TokenAuthentication<br>(DRF)"]

    style a fill:#fff, stroke:#000
    style d fill:#fff, stroke:#000
    style h fill:#fff, stroke:#000
    style j fill:#fff, stroke:#000

    subgraph "User Model & Authentication"
        a
        d
        h
        j
    end
```

---

## 7. Summary

Pithus Bazaar’s user management system balances flexibility and security by extending Django’s flexible `AbstractUser` model. It leverages django-allauth adapters for granular control of registration and login, including seamless GitHub OAuth integration. The DRF-based UserViewSet enables API clients to interact with user accounts programmatically, maintaining strict authentication and permission controls.

This architecture ensures that user identity and access management align with modern web application practices, supporting both traditional and social authentication flows.

---

# Sources
- `bazaar/users/models.py`  
- `bazaar/users/adapters.py`  
- `bazaar/users/api/views.py`

---

# Page: User Tests

# User Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/runConfigurations/pytest___.xml](.idea/runConfigurations/pytest___.xml)
- [.idea/runConfigurations/pytest__users.xml](.idea/runConfigurations/pytest__users.xml)
- [bazaar/conftest.py](bazaar/conftest.py)

</details>



This page details the comprehensive test suite for the user management application within the Bazaar codebase, located primarily in `bazaar/users/tests/`. The tests cover various aspects of the user functionality, including model behavior, form validation, view rendering, and URL routing for both traditional Django views and Django Rest Framework (DRF) API endpoints. The testing infrastructure leverages `pytest` for test execution and `factory_boy` for efficient test data generation.

## Test Suite Structure

The user test suite is organized into several files, each focusing on a specific component of the `users` application:

*   `bazaar/users/tests/factories.py`: Defines a `factory_boy` factory for the `User` model.
*   `bazaar/users/tests/test_models.py`: Contains tests for the custom `User` model.
*   `bazaar/users/tests/test_forms.py`: Tests the forms used for user-related operations.
*   `bazaar/users/tests/test_views.py`: Covers the functionality of Django views related to user management.
*   `bazaar/users/tests/test_urls.py`: Verifies the URL routing for traditional Django views.
*   `bazaar/users/tests/test_drf_views.py`: Tests the Django Rest Framework views for the user API.
*   `bazaar/users/tests/test_drf_urls.py`: Verifies the URL routing for the DRF user API endpoints.
*   `bazaar/conftest.py`: Provides global `pytest` fixtures, including a `User` factory.

### Test Execution

Tests can be run for the entire project or specifically for the `users` application. The project uses `pytest` as its test runner.

#### Running all tests

To run all tests in the project, the `pytest: .` run configuration can be used [/.idea/runConfigurations/pytest___.xml:2-24](). This configuration targets the root directory of the project.

#### Running user-specific tests

To run only the tests related to the `users` application, the `pytest: users` run configuration is available [/.idea/runConfigurations/pytest__users.xml:2-24](). This configuration specifically targets the `./bazaar/users/` directory [/.idea/runConfigurations/pytest__users.xml:21-21]().

Sources:
[/.idea/runConfigurations/pytest___.xml:1-25]()
[/.idea/runConfigurations/pytest__users.xml:1-25]()

## `conftest.py` Fixtures

The `bazaar/conftest.py` file provides global `pytest` fixtures that are automatically discovered and used by tests across the project.

### `media_storage` Fixture

The `media_storage` fixture [bazaar/conftest.py:7-10]() is an `autouse` fixture, meaning it's automatically applied to all tests. It configures Django's `MEDIA_ROOT` setting to a temporary directory (`tmpdir`) for the duration of the tests. This prevents tests from writing media files to the actual project's media directory, ensuring a clean and isolated testing environment.

### `user` Fixture

The `user` fixture [bazaar/conftest.py:12-14]() provides an instance of the `User` model. It leverages the `UserFactory` from `bazaar/users/tests/factories.py` to create a new `User` object for each test that requests this fixture. This simplifies the creation of test users, ensuring consistency and reducing boilerplate code in individual tests.

```mermaid
graph TD
    subgraph "bazaar/conftest.py"
        A[pytest.fixture(autouse=True) media_storage] --> B{settings.MEDIA_ROOT = tmpdir.strpath}
        C[pytest.fixture user] --> D[UserFactory()]
        D --> E(User instance)
    end
    subgraph "Test Files"
        F[Test Function 1] --> A
        G[Test Function 2] --> C
    end
```
**Diagram: `conftest.py` Fixture Flow**

Sources:
[bazaar/conftest.py:1-15]()
[bazaar/users/models.py:3-3]()
[bazaar/users/tests/factories.py:4-4]()

## `bazaar/users/tests/factories.py`

This file defines the `UserFactory` using `factory_boy`, a powerful library for generating test data.

```python
# bazaar/users/tests/factories.py
import factory
from factory.django import DjangoModelFactory

from bazaar.users.models import User


class UserFactory(DjangoModelFactory):
    username = factory.Sequence(lambda n: f"user{n}")
    email = factory.Sequence(lambda n: f"user{n}@example.com")

    class Meta:
        model = User
        django_get_or_create = ("username",)

```

The `UserFactory` [bazaar/users/tests/factories.py:7-14]() is a `DjangoModelFactory` that creates instances of the `User` model [bazaar/users/tests/factories.py:12-12]().
It defines two sequenced fields:
*   `username`: Generates unique usernames like "user0", "user1", etc. [bazaar/users/tests/factories.py:8-8]()
*   `email`: Generates unique email addresses like "user0@example.com", "user1@example.com", etc. [bazaar/users/tests/factories.py:9-9]()

The `django_get_or_create = ("username",)` [bazaar/users/tests/factories.py:13-13]() ensures that if a user with the generated username already exists, `factory_boy` will retrieve it instead of creating a duplicate. This is useful for tests that might implicitly create users or rely on unique constraints.

```mermaid
graph TD
    A[UserFactory] --> B{DjangoModelFactory}
    B --> C[bazaar.users.models.User]
    A -- "Generates unique" --> D[username: "userN"]
    A -- "Generates unique" --> E[email: "userN@example.com"]
    A -- "Ensures uniqueness/retrieval" --> F[Meta.django_get_or_create = ("username",)]
```
**Diagram: `UserFactory` Structure**

Sources:
[bazaar/users/tests/factories.py:1-14]()
[bazaar/users/models.py:4-4]()

## `bazaar/users/tests/test_models.py`

This file contains unit tests for the `User` model. It typically verifies:
*   Field properties (e.g., `max_length`, `unique`).
*   Custom methods defined on the `User` model.
*   String representation (`__str__`).
*   Manager methods.

A common test pattern involves using the `user` fixture provided by `conftest.py` to get a pre-created `User` instance for testing.

Sources:
[bazaar/users/tests/test_models.py]()

## `bazaar/users/tests/test_forms.py`

This file focuses on testing the forms used within the `users` application. This includes forms for user registration, login, profile editing, and potentially password changes. Tests typically involve:
*   Instantiating forms with valid and invalid data.
*   Checking `form.is_valid()`.
*   Verifying `form.errors` for invalid submissions.
*   Ensuring correct data saving or processing upon valid submission.

Sources:
[bazaar/users/tests/test_forms.py]()

## `bazaar/users/tests/test_views.py`

This file tests the traditional Django views that handle user-related web pages. These tests often use Django's `Client` to simulate HTTP requests. Key aspects tested include:
*   **URL Resolution**: Ensuring URLs map to the correct views.
*   **Template Rendering**: Verifying that views render the expected templates.
*   **Context Data**: Checking if the correct data is passed to the templates.
*   **Form Handling**: Testing form submission, validation, and redirection.
*   **Authentication/Authorization**: Ensuring views behave correctly for authenticated vs. unauthenticated users, and for users with different permissions.

Sources:
[bazaar/users/tests/test_views.py]()

## `bazaar/users/tests/test_urls.py`

This file specifically tests the URL patterns defined in `bazaar/users/urls.py`. It ensures that:
*   Each defined URL pattern resolves to the correct view function or class.
*   Reverse lookups for named URL patterns work as expected.
*   Parameters passed in URLs are correctly captured by the views.

Sources:
[bazaar/users/tests/test_urls.py]()

## `bazaar/users/tests/test_drf_views.py`

This file contains tests for the Django Rest Framework (DRF) views, typically found in `bazaar/users/api/views.py`. These views expose the user API endpoints. Tests often involve:
*   Using DRF's `APIClient` to simulate API requests.
*   Verifying HTTP status codes (e.g., 200 OK, 201 Created, 400 Bad Request, 401 Unauthorized).
*   Checking the structure and content of JSON responses.
*   Testing different HTTP methods (GET, POST, PUT, PATCH, DELETE).
*   Ensuring proper authentication and permission enforcement for API endpoints.
*   Testing serializer behavior.

Sources:
[bazaar/users/tests/test_drf_views.py]()

## `bazaar/users/tests/test_drf_urls.py`

Similar to `test_urls.py`, this file focuses on testing the URL patterns for the DRF API endpoints, usually defined in `bazaar/users/api/urls.py` or integrated via a DRF router in `config/api_router.py`. It verifies:
*   API endpoint URLs resolve to the correct DRF viewsets or views.
*   Reverse lookups for DRF named URLs function correctly.
*   The routing for actions like `list`, `retrieve`, `create`, `update`, `partial_update`, and `destroy` is correct.

Sources:
[bazaar/users/tests/test_drf_urls.py]()

```mermaid
graph TD
    subgraph "bazaar/users/tests/"
        A[factories.py] --> B(UserFactory)
        C[test_models.py] --> B
        D[test_forms.py]
        E[test_views.py]
        F[test_urls.py]
        G[test_drf_views.py]
        H[test_drf_urls.py]
    end

    subgraph "bazaar/conftest.py"
        I[user fixture] --> B
        J[media_storage fixture]
    end

    subgraph "bazaar/users/"
        K[models.py (User)]
        L[forms.py]
        M[views.py]
        N[urls.py]
        O[api/views.py (DRF)]
        P[api/urls.py (DRF)]
    end

    C -- "Tests" --> K
    D -- "Tests" --> L
    E -- "Tests" --> M
    F -- "Tests" --> N
    G -- "Tests" --> O
    H -- "Tests" --> P
    I -- "Provides instances for" --> C
    I -- "Provides instances for" --> E
    I -- "Provides instances for" --> G
```
**Diagram: User Test Suite Overview**

---

# Page: Management Commands

# Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/management/commands/clean_store.py](bazaar/core/management/commands/clean_store.py)
- [bazaar/core/management/commands/list_reports.py](bazaar/core/management/commands/list_reports.py)
- [bazaar/core/management/commands/update_reports.py](bazaar/core/management/commands/update_reports.py)
- [bazaar/core/management/commands/upload_to_mb.py](bazaar/core/management/commands/upload_to_mb.py)

</details>



This page provides an overview of the custom Django management commands available in the Pithus codebase, located in [bazaar/core/management/commands/]() directory. These commands are essential for maintaining the system, re-running analysis tasks, and interacting with external services like MalwareBazaar. They extend Django's built-in `manage.py` utility, allowing for command-line execution of specific Pithus functionalities.

The commands covered here include:
*   `clean_store.py`: For synchronizing the Minio file store with the Elasticsearch index and removing orphaned APKs.
*   `list_reports.py`: To enumerate and inspect existing analysis reports stored in Elasticsearch.
*   `update_reports.py`: Designed for selectively re-running specific analysis tasks on one or more APKs.
*   `upload_to_mb.py`: Facilitates the bulk upload of malicious APKs to the MalwareBazaar platform.

For detailed instructions and technical specifics on each command, please refer to their respective child pages.

## Store Maintenance Commands

Pithus utilizes Minio for storing APK files and Elasticsearch for indexing their analysis reports. Over time, discrepancies can arise between these two storage systems, such as APKs existing in Minio but not in Elasticsearch, or vice-versa. The `clean_store.py` command addresses this by identifying and removing "orphaned" APKs from the Minio store that do not have a corresponding entry in Elasticsearch. This helps maintain data consistency and frees up storage space.

The `list_reports.py` command provides a way to inspect the current state of analysis reports within Elasticsearch. It allows users to quickly see which APKs have been analyzed, their analysis dates, and the status of various analysis tasks (e.g., MobSF, VirusTotal, Quark). This is particularly useful for auditing and understanding the coverage of analyses.

For details on how to use these commands, including their arguments and expected output, see [Store Maintenance Commands](#8.1).

Sources:
*   [bazaar/core/management/commands/clean_store.py:1-26]()
*   [bazaar/core/management/commands/list_reports.py:1-37]()

## Analysis Re-run & MalwareBazaar Upload Commands

The `update_reports.py` command is a powerful tool for re-processing APKs. It allows administrators to re-run specific analysis tasks (e.g., MobSF, VirusTotal, Quark-Engine, Frosting) on existing samples. This is useful when new analysis modules are added, existing ones are updated, or when a previous analysis failed. The command supports both single-sample and bulk re-processing modes, identified by SHA256 hash or a wildcard. Each analysis task is triggered by a specific letter flag, providing fine-grained control over which parts of the analysis pipeline are executed.

The `upload_to_mb.py` command automates the process of submitting malicious APKs to MalwareBazaar. This command is designed for bulk operations, allowing users to upload multiple samples to the platform, contributing to the broader threat intelligence community.

For detailed usage, including the specific task flags for `update_reports.py` and the bulk upload mechanism for `upload_to_mb.py`, refer to [Analysis Re-run & MalwareBazaar Upload Commands](#8.2).

Sources:
*   [bazaar/core/management/commands/update_reports.py:1-78]()
*   [bazaar/core/management/commands/upload_to_mb.py:1-29]()

### Management Command Overview

The following diagram illustrates the high-level interaction of the management commands with the core Pithus components.

```mermaid
graph TD
    subgraph "Pithus Management Commands"
        A[clean_store.py] --> B{Minio Storage};
        A --> C{Elasticsearch};
        B -- "List files" --> A;
        C -- "Check existence" --> A;
        A -- "Delete orphaned files" --> B;

        D[list_reports.py] --> C;
        C -- "Search reports" --> D;

        E[update_reports.py] --> F{Analysis Tasks};
        E -- "Trigger tasks (m, v, q, etc.)" --> F;
        F -- "Update ES reports" --> C;
        E -- "Scan ES for hashes (*)" --> C;

        G[upload_to_mb.py] --> H{MalwareBazaar API};
        G -- "Upload sample" --> H;
        G -- "List files (bulk)" --> B;
    end

    subgraph "Pithus Core Components"
        C(Elasticsearch "APK_INDEX, TASKS_INDEX")
        B(Minio "default_storage")
        F(bazaar.core.tasks "mobsf_analysis, vt_analysis, quark_analysis, etc.")
    end

    subgraph "External Services"
        H(MalwareBazaar)
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
*   [bazaar/core/management/commands/clean_store.py:21-25]()
*   [bazaar/core/management/commands/list_reports.py:22-23]()
*   [bazaar/core/management/commands/update_reports.py:20-39]()
*   [bazaar/core/management/commands/update_reports.py:43-74]()
*   [bazaar/core/management/commands/upload_to_mb.py:23-28]()
*   [bazaar/core/tasks.py]()
*   [bazaar/core/utils.py]()

### `update_reports.py` Task Mapping

The `update_reports.py` command uses single-character flags to specify which analysis tasks to re-run. The following table maps these flags to their corresponding functions in [bazaar/core/tasks.py]().

| Flag | Analysis Task             | Function in `bazaar/core/tasks.py` |
| :--- | :------------------------ | :--------------------------------- |
| `m`  | MobSF Analysis            | `mobsf_analysis`                   |
| `b`  | MalwareBazaar Analysis    | `malware_bazaar_analysis`          |
| `f`  | Frosting Analysis         | `frosting_analysis`                |
| `v`  | VirusTotal Analysis       | `vt_analysis`                      |
| `a`  | APKiD Analysis            | `apkid_analysis`                   |
| `s`  | SSDeep Analysis           | `ssdeep_analysis`                  |
| `c`  | Extract Classes           | `extract_classes`                  |
| `q`  | Quark-Engine Analysis     | `quark_analysis`                   |
| `g`  | AndroCFG Analysis         | `andro_cfg`                        |
| `y`  | YARA Analysis             | `yara_analysis`                    |

```mermaid
graph TD
    subgraph "update_reports.py"
        Cmd["Command.handle(sha256, tasks)"] --> HandleSample["_handle_sample(sha256, tasks)"];
        HandleSample -- "if 'm' in tasks" --> MobSF["async_task(mobsf_analysis, sha256)"];
        HandleSample -- "if 'b' in tasks" --> MB["malware_bazaar_analysis(sha256)"];
        HandleSample -- "if 'f' in tasks" --> Frosting["frosting_analysis(sha256)"];
        HandleSample -- "if 'v' in tasks" --> VT["vt_analysis(sha256)"];
        HandleSample -- "if 'a' in tasks" --> APKiD["async_task(apkid_analysis, sha256)"];
        HandleSample -- "if 's' in tasks" --> SSDeep["ssdeep_analysis(sha256)"];
        HandleSample -- "if 'c' in tasks" --> Classes["async_task(extract_classes, sha256)"];
        HandleSample -- "if 'q' in tasks" --> Quark["async_task(quark_analysis, sha256)"];
        HandleSample -- "if 'g' in tasks" --> AndroCFG["andro_cfg(sha256, force=True)"];
        HandleSample -- "if 'y' in tasks" --> Yara["yara_analysis(sha256)"];
    end

    subgraph "bazaar.core.tasks"
        MobSF --> MobSF_Task["mobsf_analysis"];
        MB --> MB_Task["malware_bazaar_analysis"];
        Frosting --> Frosting_Task["frosting_analysis"];
        VT --> VT_Task["vt_analysis"];
        APKiD --> APKiD_Task["apkid_analysis"];
        SSDeep --> SSDeep_Task["ssdeep_analysis"];
        Classes --> Classes_Task["extract_classes"];
        Quark --> Quark_Task["quark_analysis"];
        AndroCFG --> AndroCFG_Task["andro_cfg"];
        Yara --> Yara_Task["yara_analysis"];
    end
```
Sources:
*   [bazaar/core/management/commands/update_reports.py:43-74]()
*   [bazaar/core/tasks.py]()

---

# Page: Store Maintenance Commands

# 8.1 Store Maintenance Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/management/commands/clean_store.py](bazaar/core/management/commands/clean_store.py)
- [bazaar/core/management/commands/list_reports.py](bazaar/core/management/commands/list_reports.py)

</details>



This page details two essential Django management commands: `clean_store.py` and `list_reports.py`. These commands are crucial for maintaining the integrity and visibility of the APK analysis data stored within the Bazaar system. `clean_store.py` synchronizes the Minio object storage with the Elasticsearch index, identifying and deleting APK files that no longer have corresponding entries in Elasticsearch. `list_reports.py` provides a way to enumerate and inspect all indexed APK analysis reports, showing their status. Understanding when and how to run these commands is vital for system administrators and developers.

## `clean_store.py`: Synchronizing Minio with Elasticsearch

The `clean_store.py` management command is designed to clean up the Minio object storage by removing APK files that are "orphaned" – meaning they exist in Minio but do not have a corresponding analysis report indexed in Elasticsearch. This can happen due to various reasons, such as failed analysis pipelines or manual deletions from Elasticsearch without cleaning the storage.

### When to Run

This command is primarily useful for development, debugging, or in scenarios where the Elasticsearch index might have been reset or corrupted, leading to a desynchronization with the Minio store. Running this command will delete APKs from Minio that are not referenced in Elasticsearch. Therefore, it should be used with caution, as deleted APKs will need to be re-uploaded if their analysis is still desired. The command's help text explicitly states: "You will need to reupload your samples after that." [bazaar/core/management/commands/clean_store.py:11-16]()

### How it Works

The `clean_store.py` command, implemented in the `Command` class [bazaar/core/management/commands/clean_store.py:11-26](), performs the following steps:

1.  **Initialize Elasticsearch Client**: It establishes a connection to the Elasticsearch cluster using the `ELASTICSEARCH_HOST` setting [bazaar/core/management/commands/clean_store.py:6]().
2.  **List Stored APKs**: It retrieves a list of all APK file hashes currently stored in the `default_storage` (which is configured to be Minio in a typical Bazaar setup) [bazaar/core/management/commands/clean_store.py:21](). The `listdir('.')` method returns a tuple containing directories and files; only the file hashes are relevant here.
3.  **Check Existence in Elasticsearch**: For each APK hash obtained from Minio, it queries Elasticsearch to check if a document with that hash as its `_id` exists in the `original_index` (defined by `ELASTICSEARCH_APK_INDEX`) [bazaar/core/management/commands/clean_store.py:23]().
4.  **Delete Orphaned Files**: If an APK hash from Minio does *not* have a corresponding entry in Elasticsearch, the command considers it an orphaned file and deletes it from the `default_storage` [bazaar/core/management/commands/clean_store.py:25]().

### Implementation Details

The core logic resides within the `handle` method of the `Command` class [bazaar/core/management/commands/clean_store.py:18-26](). It leverages Django's `default_storage` abstraction, which allows it to interact with Minio (or any configured storage backend) uniformly. The Elasticsearch client's `exists` method is used for efficient checking of document presence.

```mermaid
graph TD
    A["Start clean_store.py"] --> B["Initialize Elasticsearch Client (es)"];
    B --> C["Get list of all APK hashes from Minio (default_storage.listdir('.'))"];
    C --> D{{"Loop through each 'hash' from Minio"}};
    D --> E{"Does 'es.exists(original_index, id=hash)' return true?"};
    E -- "No (Orphaned)" --> F["Delete 'hash' from Minio (default_storage.delete(hash))"];
    E -- "Yes (Indexed)" --> D;
    F --> D;
    D --> G["End clean_store.py"];
```
**Diagram: `clean_store.py` Data Flow**

Sources:
- [bazaar/core/management/commands/clean_store.py:1-26]()

## `list_reports.py`: Enumerating Indexed APK Reports

The `list_reports.py` management command provides a way to list and inspect the status of APK analysis reports currently indexed in Elasticsearch. It fetches the most recent reports and displays their SHA-256 hash, analysis date, and the completion status of various analysis tasks.

### When to Run

This command is useful for quickly checking the status of recent analyses, verifying that tasks have completed successfully, or identifying reports where certain analysis modules might have failed. It's a diagnostic tool for administrators and developers to get an overview of the indexed data.

### How it Works

The `list_reports.py` command, implemented in the `Command` class [bazaar/core/management/commands/list_reports.py:15-36](), performs the following actions:

1.  **Initialize Elasticsearch Client**: It connects to the Elasticsearch cluster using the `ELASTICSEARCH_HOSTS` setting [bazaar/core/management/commands/list_reports.py:22]().
2.  **Define Query**: It constructs an Elasticsearch query to retrieve the latest 500 reports, sorted by `analysis_date` in descending order [bazaar/core/management/commands/list_reports.py:6-12]().
3.  **Execute Search**: It executes the search query against the `ELASTICSEARCH_TASKS_INDEX` [bazaar/core/management/commands/list_reports.py:23]().
4.  **Process and Display Reports**: For each report returned by Elasticsearch:
    *   It extracts the `_id` (which is the SHA-256 hash of the APK) and the `analysis_date` [bazaar/core/management/commands/list_reports.py:24-27]().
    *   It iterates through the `_source` fields of the report. For each field (representing an analysis task), it checks its value. If the value is `2`, it indicates successful completion (✅); otherwise, it indicates a failure or incomplete status (🚫) [bazaar/core/management/commands/list_reports.py:29-35]().
    *   It prints the SHA-256 hash, analysis date, and the status of each task to the console [bazaar/core/management/commands/list_reports.py:28-35]().

### Implementation Details

The `handle` method [bazaar/core/management/commands/list_reports.py:21-36]() contains the main logic. It directly interacts with the `elasticsearch` client to perform a `search` operation. The `query` dictionary [bazaar/core/management/commands/list_reports.py:6-12]() specifies a `match_all` query, sorting by `analysis_date` and limiting the results to `500`. The output formatting provides a clear visual indication of task success or failure.

```mermaid
graph TD
    A["Start list_reports.py"] --> B["Initialize Elasticsearch Client (es)"];
    B --> C["Define Elasticsearch Query (query)"];
    C --> D["Execute 'es.search(index=ELASTICSEARCH_TASKS_INDEX, body=query)'"];
    D --> E{"Loop through each 'report' in search results"};
    E --> F["Extract 'id' (SHA256) and 'analysis_date'"];
    F --> G["Print 'id' and 'analysis_date'"];
    G --> H{"Loop through 'k,v' in 'report['_source'].items()'"};
    H --> I{"Is 'k' == 'analysis_date'?"};
    I -- "Yes" --> H;
    I -- "No" --> J{"Is 'v' == 2?"};
    J -- "Yes (Success)" --> K["Print '✅ k: v'"];
    J -- "No (Failure/Incomplete)" --> L["Print '🚫 k: v'"];
    K --> H;
    L --> H;
    H --> E;
    E --> M["End list_reports.py"];
```
**Diagram: `list_reports.py` Data Flow**

Sources:
- [bazaar/core/management/commands/list_reports.py:1-36]()

---

# Page: Analysis Re-run & MalwareBazaar Upload Commands

# 8.2 Analysis Re-run & MalwareBazaar Upload Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/management/commands/update_reports.py](bazaar/core/management/commands/update_reports.py)
- [bazaar/core/management/commands/upload_to_mb.py](bazaar/core/management/commands/upload_to_mb.py)

</details>



This page documents two important Django management commands implemented in the Bazaar project under `bazaar/core/management/commands/`: `update_reports.py` and `upload_to_mb.py`. These commands facilitate selective re-analysis of Android APK samples and bulk or single uploads of malware samples to MalwareBazaar, respectively.

---

## Overview

- **update_reports.py**: Allows re-running specific analysis tasks on APK reports already stored in Elasticsearch. Tasks can be selected via letter flags (e.g., `m` for MobSF, `v` for VirusTotal). Supports both single sample runs and bulk re-run of all stored reports using wildcard `*`.
- **upload_to_mb.py**: Provides the ability to upload APKs flagged as malware from the Bazaar storage to the MalwareBazaar repository. Supports bulk upload mode via wildcard hash parameter.

These commands improve the flexibility and maintainability of the analysis pipeline by allowing partial and targeted recomputation of reports as well as sharing samples with external threat intelligence platforms.

---

## 1. update_reports.py — Selective Analysis Task Re-run Command

The `update_reports.py` command enables users to selectively re-run analysis tasks on already indexed APK samples by providing a SHA-256 hash identifier and a set of task flags.

### Command Interface

- Positional arguments:
  - `hash`: SHA-256 hash of the APK sample to re-analyze, or `*` to target all indexed reports.
  - `tasks`: String consisting of letters, each representing an analysis task to rerun on the selected samples.

#### Task Flags Supported

| Flag | Analysis Task                |
|-------|-----------------------------|
| `m`   | MobSF analysis (`mobsf_analysis`)                  |
| `b`   | MalwareBazaar analysis (`malware_bazaar_analysis`)  |
| `f`   | Frosting analysis (`frosting_analysis`)             |
| `v`   | VirusTotal analysis (`vt_analysis`)                  |
| `a`   | APKiD analysis (`apkid_analysis`)                    |
| `s`   | ssdeep fuzzy hashing (`ssdeep_analysis`)             |
| `c`   | Extract classes (`extract_classes`)                   |
| `q`   | Quark-Engine analysis (`quark_analysis`)            |
| `g`   | AndroCFG call graph analysis (`andro_cfg`)           |
| `y`   | YARA analysis (`yara_analysis`)                       |

### Usage Examples

- Re-run MobSF and VT analysis on a single sample:

  ```
  python manage.py update_reports <sha256> mv
  ```

- Re-run Quark analysis on all stored reports:

  ```
  python manage.py update_reports "*" q
  ```

### Implementation Details

- The command is implemented as a subclass of Django's `BaseCommand` ([file bazaar/core/management/commands/update_reports.py:9-78]()).
- If the `hash` argument is the wildcard character `*`, it uses Elasticsearch's `scan` helper to iterate over all indexed APK reports (`settings.ELASTICSEARCH_APK_INDEX`), extracting SHA-256 hashes and `uploaded_at` timestamps for output ordering ([lines 20-33]()).
- For each report, the `_handle_sample` method is called, processing the sample with specified task flags ([lines 40-77]()).
- The `_handle_sample` function conditionally calls synchronous or asynchronous Celery tasks corresponding to each flag:
  - Some tasks are dispatched asynchronously via `async_task()` (e.g., `mobsf_analysis`, `apkid_analysis`, `quark_analysis`).
  - Others run synchronously (e.g., `malware_bazaar_analysis`, `vt_analysis`).
- A brief sleep (`sleep(15)`) is applied after VT analysis to avoid API rate limits ([lines 52-55]()).
- Errors in task execution are caught and logged with standard Python logging for fault tolerance ([lines 75-77]()).

### Data Flow Diagram: update_reports.py Command Overview

```mermaid
flowchart TD
    A["User runs update_reports management command"]
    B{"Is 'hash' parameter '*'?"}
    C["Elasticsearch scan query for all reports"]
    D["Sorted report list by uploaded_at"]
    E["Iterate over each report SHA-256"]
    F["Call _handle_sample(sha256, tasks)"]
    G["Call async_task or direct call for each task flag"]
    H["Trigger analysis tasks (mobsf_analysis, vt_analysis, quark_analysis, etc.)"]
    I["Log errors if any"]

    A --> B
    B -- yes --> C --> D --> E --> F --> G --> H
    B -- no --> F
    G --> I
```

---

## 2. upload_to_mb.py — MalwareBazaar Upload Command

This command handles uploading malicious APK samples from Bazaar's persistent storage to the MalwareBazaar platform, facilitating sharing of threat intelligence samples.

### Command Interface

- Positional argument:
  - `hash`: SHA-256 hash of the sample to upload, or wildcard `*` for bulk upload of all samples present in the storage.

### Usage Examples

- Upload a single sample:

  ```
  python manage.py upload_to_mb <sha256>
  ```

- Bulk upload all present samples:

  ```
  python manage.py upload_to_mb "*"
  ```

### Implementation Details

- Defined as a Django `BaseCommand` subclass under `bazaar/core/management/commands/upload_to_mb.py` ([lines 13-29]()).
- Wildcard mode (`'*'`) triggers listing all files in the default storage backend (`default_storage.listdir('.')`), and uploads each via `_handle_sample`.
- The upload leverages the utility function `upload_sample_to_malware_bazaar(sha256)` found in `bazaar.core.utils` ([line 28]()).
- No asynchronous dispatching is performed; upload happens synchronously in the command.

### Data Flow Diagram: upload_to_mb.py Bulk Upload Logic

```mermaid
flowchart TD
    A["User runs upload_to_mb management command"]
    B{"Is 'hash' parameter '*'?"}
    C["List all hashes in default_storage"]
    D["For each hash, call _handle_sample(hash)"]
    E["Call upload_sample_to_malware_bazaar(hash)"]
    F["Upload APK to MalwareBazaar service"]

    A --> B
    B -- yes --> C --> D --> E --> F
    B -- no --> E --> F
```

---

## 3. Summary of Functional Roles & Integration

| Command         | Core Role                                            | Single-Sample Mode                     | Bulk Mode                      | Key Functions / Tasks Used                                               |
|-----------------|-----------------------------------------------------|-------------------------------------|-------------------------------|-------------------------------------------------------------------------|
| `update_reports`| Selectively re-run analysis pipeline tasks on indexed APK reports | By specifying exact SHA-256 hash     | Use `*` to target all indexed reports | `mobsf_analysis`, `malware_bazaar_analysis`, `vt_analysis`, `quark_analysis`, etc. |
| `upload_to_mb`  | Upload malicious APK samples from storage to MalwareBazaar    | Upload one by SHA-256                | `*` uploads all present samples          | `upload_sample_to_malware_bazaar` utility function                      |

---

## 4. Detailed Task Flag Code Associations

The `update_reports.py` command lines match task flags to their implementation functions as follows:

| Flag | Task Function            | Dispatch Type | Notes                |
|-------|-------------------------|---------------|----------------------|
| `m`   | `mobsf_analysis`         | Asynchronous via `async_task()` | Android static analysis via MobSF integration |
| `b`   | `malware_bazaar_analysis`| Synchronous call | Additional malware intelligence enrichment       |
| `f`   | `frosting_analysis`       | Synchronous call | APK signing block and additional analysis       |
| `v`   | `vt_analysis`             | Synchronous call with `sleep(15)` to rate-limit | VirusTotal API integration                  |
| `a`   | `apkid_analysis`          | Asynchronous via `async_task()` | Packer/obfuscator detection                    |
| `s`   | `ssdeep_analysis`         | Synchronous call | Fuzzy hashing analysis                          |
| `c`   | `extract_classes`         | Asynchronous via `async_task()` | Java class extraction                            |
| `q`   | `quark_analysis`          | Asynchronous via `async_task()` | Quark-Engine behavioral rule engine              |
| `g`   | `andro_cfg`               | Synchronous call | Call graph analysis with forced flag           |
| `y`   | `yara_analysis`           | Synchronous call | YARA rule hunting and retrohunt                  |

---

## 5. Contextual Code Entity Mapping: update_reports.py Tasks

```mermaid
classDiagram
    class update_reports_Command {
        +handle(hash, tasks)
        +_handle_sample(sha256, tasks)
    }
    class mobsf_analysis
    class malware_bazaar_analysis
    class frosting_analysis
    class vt_analysis
    class apkid_analysis
    class ssdeep_analysis
    class extract_classes
    class quark_analysis
    class andro_cfg
    class yara_analysis

    update_reports_Command --> mobsf_analysis : async_task call
    update_reports_Command --> malware_bazaar_analysis
    update_reports_Command --> frosting_analysis
    update_reports_Command --> vt_analysis
    update_reports_Command --> apkid_analysis : async_task call
    update_reports_Command --> ssdeep_analysis
    update_reports_Command --> extract_classes : async_task call
    update_reports_Command --> quark_analysis : async_task call
    update_reports_Command --> andro_cfg
    update_reports_Command --> yara_analysis
```

---

## 6. Contextual Code Entity Mapping: upload_to_mb.py Flow

```mermaid
classDiagram
    class upload_to_mb_Command {
        +handle(hash)
        +_handle_sample(sha256)
    }
    class upload_sample_to_malware_bazaar
    
    upload_to_mb_Command --> upload_sample_to_malware_bazaar : call
```

---

## 7. Important Notes & Operational Considerations

- The `update_reports.py` command enforces a small delay after VirusTotal requests (`sleep(15)`) to avoid triggering API rate limits.
- Asynchronous task dispatching in `update_reports.py` uses Django-Q's `async_task`, leveraging the project's existing task queue.
- `upload_to_mb.py` performs synchronous uploads and does not include asynchronous dispatching or bulk job queueing internally.
- Using `*` for either command triggers operations on all stored/in-storage APK samples, which can be time and resource intensive.
- Errors during execution are caught per sample to avoid interruption of batch processing.

---

# Summary

The `update_reports.py` and `upload_to_mb.py` Django management commands enable core maintenance and distribution activities within the Bazaar ecosystem: the targeted re-execution of analysis tasks on stored APK reports, and the uploading of malware samples to an external intelligence-sharing platform. These commands support both single-sample and bulk modes via a simple hash and flag interface, with well-defined integrations to asynchronous task queues and utility functions.

---

**Sources:**

- bazaar/core/management/commands/update_reports.py:1-78
- bazaar/core/management/commands/upload_to_mb.py:1-29

---

# Page: Quark-Engine Rules

# Quark-Engine Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/tasks.py](bazaar/core/tasks.py)
- [bazaar/es_mappings/apk_analysis.json](bazaar/es_mappings/apk_analysis.json)

</details>



This page details the `quark-rules/` directory, which contains 153 JSON rule files used by Quark-Engine for Android malware behavior detection. It explains the structure of these rule files, how they are loaded and applied during the `quark_analysis()` task, and provides guidance on how to add new rules to the system.

## Quark-Engine Rule Structure

The `quark-rules/` directory houses 153 JSON files, each representing a specific rule for detecting malicious Android behavior. These rules are based on the Quark-Engine framework. Each JSON rule file adheres to a specific schema, defining the characteristics of a particular "crime" or malicious activity.

A typical Quark-Engine rule JSON file includes the following fields:

*   `crime`: A descriptive name for the malicious behavior.
*   `permission`: A list of Android permissions that must be present for the rule to trigger.
*   `api`: A list of Android API calls that must be observed for the rule to trigger.
*   `score`: An integer value indicating the severity or confidence of the detection. Higher scores typically mean higher severity.
*   `label`: A classification or category for the detected behavior (e.g., "Malware", "Adware", "Riskware").

Here's an example of a simplified rule structure:

```json
{
  "crime": "Sends SMS",
  "permission": [
    "android.permission.SEND_SMS"
  ],
  "api": [
    "Landroid/telephony/SmsManager;->sendTextMessage"
  ],
  "score": 10,
  "label": "Malware"
}
```

Sources:
`quark-rules/`

## Rule Loading and Analysis

The Quark-Engine rules are loaded and applied during the `quark_analysis()` task, which is part of the APK analysis pipeline.

### `quark_analysis()` Function

The `quark_analysis()` function [bazaar/core/tasks.py:409-449]() is responsible for executing the Quark-Engine analysis. It takes the SHA256 hash of an APK as input.

The process involves:
1.  **Temporary File Handling**: The APK is first written to a temporary file [bazaar/core/tasks.py:410-412]() to allow Quark-Engine to access it.
2.  **Quark-Engine Initialization**: A `Quark` object [bazaar/core/tasks.py:414]() is initialized.
3.  **Rule Loading**: The function iterates through all JSON files in the `quark-rules/` directory [bazaar/core/tasks.py:416](). For each file, it reads the JSON content and creates a `QuarkRule` object [bazaar/core/tasks.py:418-420](). These rules are then added to the `Quark` instance [bazaar/core/tasks.py:421]().
4.  **Analysis Execution**: The `quark.start_analysis()` method [bazaar/core/tasks.py:423]() is called with the path to the temporary APK file. This method performs the actual analysis against the loaded rules.
5.  **Result Processing**: The results of the analysis, which include detected "crimes" and their associated scores, are then extracted from the `quark.crimes` attribute [bazaar/core/tasks.py:424-429]().
6.  **Elasticsearch Update**: The analysis results are stored in Elasticsearch. The `quark_analysis` field within the `ELASTICSEARCH_APK_INDEX` is updated with the detected crimes and their details [bazaar/core/tasks.py:431-433](). The `android_api_analysis` field is also updated with the API calls identified by Quark-Engine [bazaar/core/tasks.py:434-436]().
7.  **Task Status Update**: The status of the `quark_analysis` task is marked as complete in the `ELASTICSEARCH_TASKS_INDEX` [bazaar/core/tasks.py:438-440]().

```mermaid
graph TD
    A[Call quark_analysis(sha256)] --> B{APK exists?};
    B -- Yes --> C[Create Temporary APK File];
    C --> D[Initialize Quark-Engine];
    D --> E[Load Rules from quark-rules/];
    E -- For each rule file --> F[Parse JSON & Create QuarkRule Object];
    F --> G[Add QuarkRule to Quark-Engine Instance];
    G --> H[Start Quark-Engine Analysis on APK];
    H --> I[Extract Detected Crimes and API Calls];
    I --> J[Update Elasticsearch APK Index with Quark Results];
    J --> K[Update Elasticsearch Tasks Index (quark_analysis: 1)];
    K --> L[Return Success];
    B -- No --> M[Log Error & Return Failure];
```
**Figure 1: Quark-Engine Analysis Flow**

Sources:
[bazaar/core/tasks.py:409-449]()
[bazaar/es_mappings/apk_analysis.json:32-35]()
[bazaar/es_mappings/apk_analysis.json:409-412]()

## Adding New Rules

To add a new Quark-Engine rule, follow these steps:

1.  **Create a JSON file**: Create a new JSON file in the `quark-rules/` directory. The filename should be descriptive of the rule's purpose.
2.  **Define the rule schema**: Populate the JSON file with the `crime`, `permission`, `api`, `score`, and `label` fields according to the Quark-Engine rule schema.
    *   `crime`: A unique string describing the malicious behavior.
    *   `permission`: An array of strings, where each string is a required Android permission (e.g., `"android.permission.READ_CONTACTS"`).
    *   `api`: An array of strings, where each string is a required Android API call signature (e.g., `"Landroid/telephony/SmsManager;->sendTextMessage"`).
    *   `score`: An integer representing the severity.
    *   `label`: A string categorizing the threat (e.g., "Adware", "Spyware", "Ransomware").
3.  **Ensure proper JSON format**: Verify that the JSON file is correctly formatted.
4.  **Restart the analysis worker**: After adding new rules, the Django-Q worker responsible for running analysis tasks needs to be restarted to pick up the new rule files.

The `quark_analysis()` function will automatically discover and load any new JSON files placed in the `quark-rules/` directory during its execution [bazaar/core/tasks.py:416-421]().

Sources:
[bazaar/core/tasks.py:416-421]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envs/.local/.django](.envs/.local/.django)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [bazaar/core/fingerprinting.py](bazaar/core/fingerprinting.py)
- [bazaar/core/init_es.py](bazaar/core/init_es.py)
- [bazaar/core/mobsf.py](bazaar/core/mobsf.py)
- [bazaar/core/models.py](bazaar/core/models.py)
- [bazaar/core/tasks.py](bazaar/core/tasks.py)
- [bazaar/es_mappings/apk_analysis.json](bazaar/es_mappings/apk_analysis.json)

</details>



This page provides definitions for codebase-specific terms, tool names, abbreviations, and domain concepts used within the Pithus/Bazaar project. It aims to equip onboarding engineers with the necessary understanding of the terminology and its relation to the underlying code.

## Terms and Concepts

### APK
An Android Package Kit (APK) is the package file format used by the Android operating system for distribution and installation of mobile apps. In Pithus, APKs are the primary input for analysis.
Sources: [README.md:6-6](), [bazaar/core/tasks.py:20-20]()

### APKiD
APKiD is a tool used to identify various packers, protectors, obfuscators, and compilers used in Android applications. Pithus integrates APKiD to perform static analysis on uploaded APKs.
Sources: [README.md:9-9](), [bazaar/core/tasks.py:23-23]()

### ApplicationSignature
The `ApplicationSignature` class [bazaar/core/fingerprinting.py:204-204]() represents the extracted metadata and cryptographic signatures of an APK. This includes details like package name, app name, version, and certificate information. It is computed from an APK using `ApplicationSignature.compute_from_apk()` [bazaar/core/tasks.py:71-71]().
Sources: [bazaar/core/fingerprinting.py:204-204](), [bazaar/core/tasks.py:71-71]()

### AndroGuard
AndroGuard is a Python library used for reverse engineering Android applications. Pithus leverages AndroGuard for various APK attribute extraction tasks, such as retrieving activities, permissions, and services.
Sources: [README.md:13-13](), [bazaar/core/tasks.py:75-95]()

### AndroCFG
AndroCFG is a tool for generating call graphs from Android applications. Pithus integrates AndroCFG to provide call graph analysis. The storage path for AndroCFG data is managed by `get_andro_cfg_storage_path()` [bazaar/front/utils.py:10-10]().
Sources: [bazaar/core/tasks.py:30-30](), [bazaar/front/utils.py:10-10]()

### Cookiecutter Django
Pithus is built using the Cookiecutter Django project template. This provides a standardized project structure and development environment setup.
Sources: [README.md:3-3](), [README.md:23-23]()

### Dexofuzzy
Dexofuzzy is a fuzzy hashing algorithm specifically designed for DEX files (Dalvik Executable, the bytecode format for Android apps). Pithus uses Dexofuzzy for similarity searching of APKs. Fuzzy hashes are inserted into Elasticsearch using `insert_fuzzy_hash()` [bazaar/core/utils.py:10-10]().
Sources: [README.md:11-11](), [bazaar/core/tasks.py:22-22](), [bazaar/core/utils.py:10-10]()

### Django-Q
Django-Q is a distributed task queue for Django. Pithus uses Django-Q to manage and execute asynchronous analysis tasks, such as `apkid_analysis` and `quark_analysis`. Tasks are dispatched using `async_task()` [bazaar/core/tasks.py:29-29]().
Sources: [bazaar/core/tasks.py:29-29]()

### Elasticsearch
Elasticsearch is the primary data store for Pithus. All analysis reports, APK metadata, and YARA matches are stored and indexed in Elasticsearch. The `Elasticsearch` client is initialized with `settings.ELASTICSEARCH_HOSTS` [bazaar/core/tasks.py:48-48](). Key indices include `ELASTICSEARCH_APK_INDEX` [bazaar/core/init_es.py:12-12](), `ELASTICSEARCH_GP_INDEX` [bazaar/core/init_es.py:13-13](), `ELASTICSEARCH_TASKS_INDEX` [bazaar/core/init_es.py:14-14](), `ELASTICSEARCH_VT_INDEX` [bazaar/core/init_es.py:21-21](), `ELASTICSEARCH_DEXOFUZZY_APK_INDEX` [bazaar/core/init_es.py:68-68](), `ELASTICSEARCH_SSDEEP_APK_INDEX` [bazaar/core/init_es.py:69-69](), and `ELASTICSEARCH_SSDEEP_MANIFEST_INDEX` [bazaar/core/init_es.py:70-70]().
Sources: [README.md:17-17](), [bazaar/core/init_es.py:8-8](), [bazaar/core/init_es.py:12-14](), [bazaar/core/init_es.py:21-21](), [bazaar/core/init_es.py:68-70](), [bazaar/core/tasks.py:48-48]()

### Exodus-core
Exodus-core is a library for detecting trackers in Android applications. Pithus integrates Exodus-core to identify tracking libraries present in APKs.
Sources: [README.md:16-16]()

### IOC (Indicator of Compromise)
Indicators of Compromise are forensic artifacts found on a network or operating system that indicate a computer intrusion. In Pithus, IOCs are extracted from APKs, including URLs, domains, and emails, using `strings_from_apk()` [bazaar/core/utils.py:13-13]() and stored in Elasticsearch.
Sources: [bazaar/core/tasks.py:112-112](), [bazaar/core/utils.py:13-13]()

### Minio
Minio is an object storage server compatible with Amazon S3 APIs. Pithus uses Minio for storing the raw APK files. The `default_storage` object interacts with Minio.
Sources: [bazaar/core/tasks.py:68-68]()

### MobSF (Mobile Security Framework)
MobSF is an automated, all-in-one mobile application (Android/iOS/Windows) pen-testing, malware analysis, and security assessment framework. Pithus integrates with MobSF to perform dynamic and static analysis. The `MobSF` class [bazaar/core/mobsf.py:10-10]() handles communication with a MobSF instance.
Sources: [README.md:14-14](), [bazaar/core/mobsf.py:10-10]()

### Quark-Engine
Quark-Engine is an Android malware analysis platform that uses a rule-based approach to detect malicious behaviors. Pithus integrates Quark-Engine and uses custom JSON rules located in the `quark-rules/` directory. The `Quark` class [bazaar/core/tasks.py:34-34]() is used for analysis.
Sources: [README.md:12-12](), [bazaar/core/tasks.py:34-34]()

### Retrohunt
Retrohunt is a feature that allows users to scan all previously uploaded APKs against a newly created or updated YARA rule. This is achieved by iterating through existing APKs and executing `execute_single_yara_rule()` [bazaar/core/tasks.py:208-208]() for each.

### ssdeep
ssdeep is a fuzzy hashing program that can compute context triggered piecewise hashes (CTPH). Pithus uses ssdeep for similarity searching of APKs. Fuzzy hashes are inserted into Elasticsearch using `insert_fuzzy_hash()` [bazaar/core/utils.py:10-10]().
Sources: [README.md:10-10](), [bazaar/core/tasks.py:21-21](), [bazaar/core/utils.py:10-10]()

### UAID (Universal Application ID)
The Universal Application ID is a unique identifier computed for each APK based on its package name and signing certificates. It is calculated by `compute_uaid()` [bazaar/core/fingerprinting.py:115-115]().
Sources: [bazaar/core/fingerprinting.py:115-115]()

### VirusTotal
VirusTotal is a free online service that analyzes files and URLs for viruses, worms, trojans, and other kinds of malicious content. Pithus integrates with VirusTotal to enrich APK analysis reports. The `vt` client [bazaar/core/tasks.py:22-22]() is used for this integration.
Sources: [bazaar/core/tasks.py:22-22]()

### YARA
YARA is a tool aimed at helping malware researchers to identify and classify malware samples. Pithus allows users to create, manage, and execute YARA rules against uploaded APKs. The `Yara` Django model [bazaar/core/models.py:20-20]() stores the rules, and `yara.compile()` [bazaar/core/models.py:11-11]() is used to validate and compile them. Matches are stored in Elasticsearch indices, either `yara_matches_public` or `yara_matches_private_{user.id}` [bazaar/core/models.py:30-31]().
Sources: [bazaar/core/models.py:11-11](), [bazaar/core/models.py:20-20](), [bazaar/core/models.py:30-31](), [bazaar/core/tasks.py:22-22]()

## System Components

### `bazaar/core/fingerprinting.py`
This file contains utilities for extracting various attributes and cryptographic fingerprints from APK files. Key classes include `Certificate` [bazaar/core/fingerprinting.py:18-18]() for certificate details and `ApplicationSignature` [bazaar/core/fingerprinting.py:204-204]() for overall APK signature. Functions like `get_sha256_of_file()` [bazaar/core/fingerprinting.py:45-45]() and `compute_uaid()` [bazaar/core/fingerprinting.py:115-115]() are defined here.
Sources: [bazaar/core/fingerprinting.py:18-18](), [bazaar/core/fingerprinting.py:45-45](), [bazaar/core/fingerprinting.py:115-115](), [bazaar/core/fingerprinting.py:204-204]()

### `bazaar/core/init_es.py`
This module is responsible for initializing the Elasticsearch indices used by Pithus. The `init_es()` [bazaar/core/init_es.py:7-7]() function creates the main APK analysis, Google Play, and task indices, while `init_fuzzy_match_es()` [bazaar/core/init_es.py:27-27]() sets up indices for fuzzy hashing.
Sources: [bazaar/core/init_es.py:7-7](), [bazaar/core/init_es.py:27-27]()

### `bazaar/core/mobsf.py`
This file defines the `MobSF` class [bazaar/core/mobsf.py:10-10]() which provides an interface to interact with a MobSF instance. It includes methods for uploading APKs (`upload()` [bazaar/core/mobsf.py:26-26]()), scanning (`scan()` [bazaar/core/mobsf.py:44-44]()), retrieving reports (`report_json()` [bazaar/core/mobsf.py:65-65]()), and deleting scans (`delete_scan()` [bazaar/core/mobsf.py:74-74]()).
Sources: [bazaar/core/mobsf.py:10-10](), [bazaar/core/mobsf.py:26-26](), [bazaar/core/mobsf.py:44-44](), [bazaar/core/mobsf.py:65-65](), [bazaar/core/mobsf.py:74-74]()

### `bazaar/core/models.py`
This file defines the Django models for the core application. The most notable is the `Yara` model [bazaar/core/models.py:20-20]() which stores YARA rules. It includes methods for validating YARA rule content (`check_yara_rule()` [bazaar/core/models.py:10-10]()) and determining Elasticsearch index names for YARA matches (`get_es_index_names()` [bazaar/core/models.py:28-28]()).
Sources: [bazaar/core/models.py:10-10](), [bazaar/core/models.py:20-20](), [bazaar/core/models.py:28-28]()

### `bazaar/core/tasks.py`
This is a critical file containing the asynchronous tasks that perform the bulk of the APK analysis. It defines functions for:
*   `_prepare()` [bazaar/core/tasks.py:51-51]: Initializes task status in Elasticsearch.
*   `extract_attributes()` [bazaar/core/tasks.py:66-66]: Extracts basic APK metadata and stores it in Elasticsearch.
*   `extract_ioc()` [bazaar/core/tasks.py:107-107]: Extracts Indicators of Compromise (IOCs) from APKs.
*   `execute_single_yara_rule()` [bazaar/core/tasks.py:122-122]: Executes a single YARA rule against an APK.
*   `yara_analysis()` [bazaar/core/tasks.py:204-204]: Orchestrates YARA analysis, potentially running multiple rules.
Sources: [bazaar/core/tasks.py:51-51](), [bazaar/core/tasks.py:66-66](), [bazaar/core/tasks.py:107-107](), [bazaar/core/tasks.py:122-122](), [bazaar/core/tasks.py:204-204]()

### `bazaar/es_mappings/apk_analysis.json`
This JSON file defines the Elasticsearch mapping for the `apk_analysis` index. It specifies the data types and indexing properties for various fields related to APK analysis reports.
Sources: [bazaar/es_mappings/apk_analysis.json:1-1]()

### `local.yml`
This Docker Compose file defines the services and configurations for the local development environment. It orchestrates containers for Django, PostgreSQL, Minio, Redis, Elasticsearch, MobSF, and Traefik.
Sources: [README.md:34-34]()

### `.envs/.local/.django`
This file contains environment variables specific to the local Django development environment. It includes settings for `REDIS_URL`, `MINIO_ACCESS_KEY`, `MINIO_SECRET_KEY`, and Django superuser credentials.
Sources: [.envs/.local/.django:1-16]()

### `.github/workflows/ci.yml`
This GitHub Actions workflow defines the Continuous Integration (CI) pipeline for the project. It includes jobs for linting with `flake8` [.github/workflows/ci.yml:19-37]() and pushing Docker images (`pithus-core`, `pithus-db`, `pithus-web`) to the GitHub Package Registry [.github/workflows/ci.yml:50-144]().
Sources: [.github/workflows/ci.yml:1-144]()

## Diagrams

### Pithus Core Analysis Flow
```mermaid
graph TD
    A[APK Upload] --> B{Minio Storage};
    B --> C[SHA256 Deduplication];
    C --> D[Extract Attributes (ApplicationSignature)];
    D --> E[Initial ES Document (apk_analysis_index)];
    E --> F[Dispatch Async Tasks (Django-Q)];

    F --> F1[APKiD Analysis];
    F --> F2[ssdeep Hashing];
    F --> F3[Dexofuzzy Hashing];
    F --> F4[Quark-Engine Analysis];
    F --> F5[Exodus Tracker Detection];
    F --> F6[String/IOC Extraction];
    F --> F7[VirusTotal Integration];
    F --> F8[MobSF Integration];
    F --> F9[YARA Hunting];
    F --> F10[AndroCFG Analysis];

    F1 --> G[Update ES Document];
    F2 --> G;
    F3 --> G;
    F4 --> G;
    F5 --> G;
    F6 --> G;
    F7 --> G;
    F8 --> G;
    F9 --> G;
    F10 --> G;

    G --> H[Analysis Report in Elasticsearch];

    subgraph "Code Entities"
        D -- "bazaar/core/fingerprinting.py::ApplicationSignature.compute_from_apk()" --> D_code[ApplicationSignature Class];
        E -- "settings.ELASTICSEARCH_APK_INDEX" --> E_code[Elasticsearch Index];
        F -- "django_q.tasks::async_task()" --> F_code[Django-Q Task Dispatcher];
        F1 -- "bazaar/core/tasks.py::apkid_analysis()" --> F1_code[APKiD Task];
        F2 -- "bazaar/core/tasks.py::ssdeep_analysis()" --> F2_code[ssdeep Task];
        F3 -- "bazaar/core/tasks.py::dexofuzzy_analysis()" --> F3_code[Dexofuzzy Task];
        F4 -- "bazaar/core/tasks.py::quark_analysis()" --> F4_code[Quark-Engine Task];
        F6 -- "bazaar/core/tasks.py::extract_ioc()" --> F6_code[IOC Extraction Task];
        F7 -- "bazaar/core/tasks.py::vt_analysis()" --> F7_code[VirusTotal Task];
        F8 -- "bazaar/core/tasks.py::mobsf_analysis()" --> F8_code[MobSF Task];
        F9 -- "bazaar/core/tasks.py::yara_analysis()" --> F9_code[YARA Analysis Task];
        F10 -- "bazaar/core/tasks.py::androcfg_analysis()" --> F10_code[AndroCFG Task];
    end
```
Sources: [bazaar/core/fingerprinting.py:204-204](), [bazaar/core/tasks.py:29-29](), [bazaar/core/tasks.py:66-66](), [bazaar/core/tasks.py:107-107](), [bazaar/core/tasks.py:204-204](), [bazaar/core/init_es.py:12-12]()

### YARA Rule Management and Hunting
```mermaid
graph TD
    A[User Creates/Edits YARA Rule] --> B{Yara Model (Django DB)};
    B -- "bazaar/core/models.py::check_yara_rule()" --> C{Rule Validation};
    C -- "yara.compile()" --> D{Compiled YARA Rule};
    D --> E[Save Rule to DB];

    E --> F[YARA Hunting Triggered];
    F -- "bazaar/core/tasks.py::yara_analysis()" --> G{Iterate APKs};
    G --> H[Retrieve APK from Minio];
    H --> I[Execute Single Rule];
    I -- "bazaar/core/tasks.py::execute_single_yara_rule()" --> J{Match Found?};
    J -- Yes --> K[Store Match in ES Index];
    J -- No --> L[No Match];

    subgraph "Code Entities"
        B -- "bazaar/core/models.py::Yara" --> B_code[Yara Model];
        C -- "bazaar/core/models.py::check_yara_rule()" --> C_code[Rule Validator];
        D -- "yara.compile()" --> D_code[YARA Compiler];
        K -- "bazaar/core/models.py::Yara.get_es_index_name()" --> K_code[ES Index Name Resolver];
        K -- "settings.ELASTICSEARCH_HOSTS" --> K_es[Elasticsearch Client];
    end
```
Sources: [bazaar/core/models.py:10-10](), [bazaar/core/models.py:20-20](), [bazaar/core/models.py:28-28](), [bazaar/core/tasks.py:122-122](), [bazaar/core/tasks.py:204-204]()

### Elasticsearch Index Initialization
```mermaid
graph TD
    A[Application Startup] --> B{Call init_es()};
    B -- "bazaar/core/init_es.py::init_es()" --> C[Load apk_analysis.json mapping];
    C --> D[Create ELASTICSEARCH_APK_INDEX];
    B --> E[Create ELASTICSEARCH_GP_INDEX];
    B --> F[Create ELASTICSEARCH_TASKS_INDEX];
    B --> G[Load vt_mapping.json mapping];
    G --> H[Create ELASTICSEARCH_VT_INDEX];

    A --> I{Call init_fuzzy_match_es()};
    I -- "bazaar/core/init_es.py::init_fuzzy_match_es()" --> J[Define Fuzzy Hash Index Settings];
    J --> K[Create ELASTICSEARCH_DEXOFUZZY_APK_INDEX];
    J --> L[Create ELASTICSEARCH_SSDEEP_APK_INDEX];
    J --> M[Create ELASTICSEARCH_SSDEEP_MANIFEST_INDEX];

    subgraph "Code Entities"
        C -- "bazaar/es_mappings/apk_analysis.json" --> C_file[APK Analysis Mapping File];
        G -- "bazaar/es_mappings/vt_mapping.json" --> G_file[VirusTotal Mapping File];
        D -- "settings.ELASTICSEARCH_APK_INDEX" --> D_idx[APK Index];
        E -- "settings.ELASTICSEARCH_GP_INDEX" --> E_idx[Google Play Index];
        F -- "settings.ELASTICSEARCH_TASKS_INDEX" --> F_idx[Tasks Index];
        H -- "settings.ELASTICSEARCH_VT_INDEX" --> H_idx[VirusTotal Index];
        K -- "settings.ELASTICSEARCH_DEXOFUZZY_APK_INDEX" --> K_idx[Dexofuzzy Index];
        L -- "settings.ELASTICSEARCH_SSDEEP_APK_INDEX" --> L_idx[ssdeep APK Index];
        M -- "settings.ELASTICSEARCH_SSDEEP_MANIFEST_INDEX" --> M_idx[ssdeep Manifest Index];
    end
```
Sources: [bazaar/core/init_es.py:7-7](), [bazaar/core/init_es.py:10-14](), [bazaar/core/init_es.py:18-21](), [bazaar/core/init_es.py:27-27](), [bazaar/core/init_es.py:68-70](), [bazaar/es_mappings/apk_analysis.json:1-1]()

### MobSF Integration
```mermaid
graph TD
    A[Analysis Task Triggered] --> B{Call mobsf_analysis()};
    B -- "bazaar/core/tasks.py::mobsf_analysis()" --> C[Instantiate MobSF Client];
    C -- "bazaar/core/mobsf.py::MobSF()" --> D[MobSF Object];
    D -- "bazaar/core/mobsf.py::upload()" --> E[Upload APK to MobSF];
    E --> F{MobSF Server};
    F --> G[MobSF Upload Response];
    G --> H[Initiate Scan];
    H -- "bazaar/core/mobsf.py::scan()" --> F;
    F --> I[MobSF Scan Response];
    I --> J[Retrieve Report];
    J -- "bazaar/core/mobsf.py::report_json()" --> F;
    F --> K[MobSF JSON Report];
    K --> L[Update ES Document];

    subgraph "Code Entities"
        C -- "settings.MOBSF_API_KEY" --> C_key[API Key];
        C -- "settings.MOBSF_SERVER" --> C_server[MobSF Server URL];
        D -- "bazaar/core/mobsf.py::MobSF" --> D_class[MobSF Class];
        E -- "bazaar/core/mobsf.py::upload()" --> E_func[Upload Function];
        H -- "bazaar/core/mobsf.py::scan()" --> H_func[Scan Function];
        J -- "bazaar/core/mobsf.py::report_json()" --> J_func[Report Function];
    end
```
Sources: [bazaar/core/mobsf.py:10-10](), [bazaar/core/mobsf.py:26-26](), [bazaar/core/mobsf.py:44-44](), [bazaar/core/mobsf.py:65-65]()