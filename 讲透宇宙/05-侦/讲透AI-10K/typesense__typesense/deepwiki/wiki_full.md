# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [README.md](README.md)
- [SHOWCASE.md](SHOWCASE.md)
- [assets/typesense_books_demo.gif](assets/typesense_books_demo.gif)
- [assets/typesense_logo.svg](assets/typesense_logo.svg)
- [assets/typesense_logo_dark.svg](assets/typesense_logo_dark.svg)
- [assets/typesense_medium.png](assets/typesense_medium.png)
- [cmake/Jemalloc.cmake](cmake/Jemalloc.cmake)
- [include/collection.h](include/collection.h)
- [include/cvt.h](include/cvt.h)
- [include/index.h](include/index.h)
- [src/collection.cpp](src/collection.cpp)
- [src/cvt.cpp](src/cvt.cpp)
- [src/index.cpp](src/index.cpp)
- [test/cvt_test.cpp](test/cvt_test.cpp)

</details>





This document provides a comprehensive introduction to Typesense, covering its purpose, core design principles, and high-level architecture. It serves as the entry point for understanding how Typesense works as a search engine system.

For detailed information about specific subsystems, see [Core Architecture](#2), [API and Request Handling](#3), [Search and Query Features](#4), [Data Structures and Storage](#5), and [System Components](#6).

## What is Typesense

Typesense is a fast, typo-tolerant search engine designed for building delightful search experiences. It provides an open-source alternative to proprietary search services like Algolia and ElasticSearch, with a focus on simplicity and developer experience.

**Key Characteristics:**
- **Fast**: Built in C++ and architected for low-latency (<50ms) instant searches [README.md:73-77]().
- **Typo-tolerant**: Handles typographical errors elegantly out-of-the-box using fuzzy search [README.md:75-75]().
- **Simple**: Designed with smart defaults that "just work" without extensive configuration [DESIGN.md:7-8]().
- **Feature-rich**: Supports text search, filtering, faceting, vector search, geo search, and more [README.md:73-97]().
- **RESTful**: Exposed through a clean RESTful API for direct consumption by web applications [DESIGN.md:43-43]().

Sources: [README.md:1-97](), [DESIGN.md:3-22]()

## High-Level System Architecture

```mermaid
graph TB
    subgraph "Client Applications"
        WebApps["Web Applications"]
        APIClients["API Client Libraries"]
        DirectHTTP["Direct HTTP Clients"]
    end
    
    subgraph "Typesense Server Core"
        HttpServer["HttpServer"]
        
        subgraph "API Layer"
            CoreAPI["core_api.cpp Handlers"]
            AuthManager["AuthManager"]
        end
        
        subgraph "Collection Management"
            CollectionManager["CollectionManager"]
            CollectionEntity["Collection Class (src/collection.cpp)"]
        end
        
        subgraph "Search Engine Core"
            IndexEntity["Index Class (src/index.cpp)"]
            ART["art_tree (String Index)"]
            NumIndex["NumericTrie (Range)"]
            VectorIndex["hnsw_index_t (Vector)"]
            FacetIndex["facet_index_t (Aggs)"]
        end
        
        subgraph "Storage & Persistence"
            StoreEntity["Store Class"]
            RocksDB[("RocksDB Engine")]
        end
    end
    
    subgraph "Distributed System"
        RaftServer["RaftServer"]
        BatchedIndexer["BatchedIndexer"]
    end
    
    WebApps --> HttpServer
    APIClients --> HttpServer
    DirectHTTP --> HttpServer
    
    HttpServer --> CoreAPI
    CoreAPI --> AuthManager
    CoreAPI --> CollectionManager
    
    CollectionManager --> CollectionEntity
    CollectionEntity --> IndexEntity
    
    IndexEntity --> ART
    IndexEntity --> NumIndex
    IndexEntity --> VectorIndex
    IndexEntity --> FacetIndex
    
    CollectionEntity --> StoreEntity
    StoreEntity --> RocksDB
    
    RaftServer --> BatchedIndexer
    BatchedIndexer --> CollectionEntity
```

**Core System Flow:**
1. **Request Processing**: HTTP requests arrive at the server and are routed through handlers with authentication via `AuthManager`.
2. **Collection Management**: `CollectionManager` coordinates access to individual `Collection` instances [src/collection.cpp:14-14]().
3. **Indexing & Search**: Each `Collection` uses an `Index` instance [include/collection.h:14-14]() that orchestrates multiple specialized index structures like `art_tree` for strings [include/index.h:9-9]() and `NumericTrie` for ranges [include/index.h:35-35]().
4. **Persistence**: All data flows through the `Store` abstraction layer [include/index.h:12-12]() to RocksDB for durability.
5. **Distribution**: Optional Raft consensus provides high availability through replication.

Sources: [README.md:73-97](), [src/collection.cpp:61-107](), [src/index.cpp:54-152](), [include/index.h:1-38]()

## Core Design Principles

Typesense's architecture is guided by several key design principles that shape its implementation:

```mermaid
graph LR
    subgraph "Design Philosophy"
        Simplicity["Simplicity<br/>(Smart defaults)"]
        TypoTolerance["Typo Tolerance<br/>(Built-in fuzzy)"]
        InMemory["In-Memory Focus<br/>(Primary data in RAM)"]
        ReadOptimized["Read Optimized<br/>(Search-centric)"]
        Availability["Availability over Consistency<br/>(HA priority)"]
    end
    
    subgraph "Code Implementation"
        ART_Trees["art.h / art.cpp"]
        JSONInput["nlohmann::json (Document)"]
        RocksDB_Storage["RocksDB (Persistence)"]
        RESTful_API["HTTP Handlers"]
        CollectionClass["Collection (src/collection.cpp)"]
        IndexClass["Index (src/index.cpp)"]
    end
    
    Simplicity --> JSONInput
    TypoTolerance --> ART_Trees
    InMemory --> ART_Trees
    ReadOptimized --> RocksDB_Storage
    Availability --> RESTful_API
    CollectionClass --> InMemory
    IndexClass --> TypoTolerance
```

**Key Technical Decisions:**

| Principle | Implementation | Rationale |
|-----------|----------------|-----------|
| **Typo Tolerance** | Adaptive Radix Tree (`art_tree`) [include/index.h:9-9]() | Memory-efficient trie enabling fast prefix and fuzzy matching [DESIGN.md:25-27](). |
| **Simplicity** | Schema-based JSON document indexing | Explicit field configuration with sensible defaults [DESIGN.md:28-29](). |
| **Performance** | In-memory primary structures + disk persistence | Fast reads with RocksDB for durability [DESIGN.md:12-13](). |
| **Search Focus** | RESTful API with search-specific operations | Direct consumption by web apps without complex query languages [DESIGN.md:43-43](). |
| **Availability** | Raft-based clustering [README.md:94-94]() | Eventual consistency preferred over strong consistency during partitions [DESIGN.md:20-21](). |

Sources: [DESIGN.md:3-46](), [include/index.h:54-152]()

## Document Processing Flow

```mermaid
sequenceDiagram
    participant Client
    participant HttpServer
    participant Collection
    participant Index
    participant Store
    
    Note over Client,Store: Document Indexing Process
    
    Client->>HttpServer: POST /collections/{name}/documents
    HttpServer->>Collection: add_document()
    
    par Parallel Index Updates
        Collection->>Index: index string (art_tree)
        Collection->>Index: index numeric (NumericTrie)
        Collection->>Index: index vector (hnsw_index_t)
        Collection->>Index: index facet (facet_index_t)
    end
    
    Collection->>Store: persist to RocksDB
    Store-->>Collection: confirmation
    Collection-->>Client: 201 Created
    
    Note over Client,Store: Search Query Process
    
    Client->>HttpServer: GET /search?q=...
    HttpServer->>Collection: search(search_args)
    
    Collection->>Index: run_search()
    
    par Multi-Index Search
        Index->>Index: art_search (fuzzy/prefix)
        Index->>Index: apply filters (filter_tree)
        Index->>Index: calculate facets
    end
    
    Index-->>Collection: ranked IDs
    Collection->>Store: fetch full document JSON
    Collection-->>Client: search response
```

This sequence shows how documents flow through the system. The `Index` class orchestrates specialized data structures like `art_tree` [include/index.h:76-78]() and `hnsw_index_t` [src/index.cpp:70-72]() to ensure low-latency responses.

Sources: [DESIGN.md:23-46](), [src/index.cpp:54-152](), [include/index.h:137-210]()

## Storage and Persistence Architecture

The storage layer provides a clean abstraction between the search engine and the underlying persistence mechanisms.

**Storage Responsibilities:**
- **Document Storage**: Raw JSON documents persisted for retrieval [DESIGN.md:30-30]().
- **Metadata Storage**: Collection schemas and settings [src/collection.cpp:61-94]().
- **Sequence Management**: Sequential document IDs (`next_seq_id`) for ordering and replication [src/collection.cpp:80-81]().
- **Replication Support**: Write-ahead logs for distributed synchronization via Raft [README.md:94-94]().

Sources: [src/collection.cpp:61-107](), [DESIGN.md:23-46](), [include/index.h:54-60]()

## System Deployment Patterns

Typesense supports multiple deployment configurations:

- **Single Node Deployment**: All components run in a single process. Suitable for development and smaller production workloads [README.md:96-96]().
- **High Availability Cluster**: Raft-based clustering with automatic failover for read operations [README.md:94-94]().
- **Managed Cloud Service**: Typesense Cloud provides managed hosting and scaling [README.md:22-22]().

For setup and configuration details, see [Getting Started](#1.1).

Sources: [README.md:1-100](), [DESIGN.md:44-46]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/deployment.Dockerfile](docker/deployment.Dockerfile)
- [include/INIReader.h](include/INIReader.h)
- [include/cmdline.h](include/cmdline.h)
- [include/tsconfig.h](include/tsconfig.h)
- [src/tsconfig.cpp](src/tsconfig.cpp)
- [test/bad_config.ini](test/bad_config.ini)
- [test/tsconfig_test.cpp](test/tsconfig_test.cpp)
- [test/valid_config.ini](test/valid_config.ini)

</details>



This page covers the initial setup, configuration, and execution of the Typesense server. Typesense is designed to be a single-binary, high-performance search engine that can be configured via environment variables, command-line flags, or an INI configuration file.

## Build and Environment Setup

Typesense uses `cmake` as its primary build system [CMakeLists.txt:1-2](). The project relies on several high-performance libraries including RocksDB for persistence [CMakeLists.txt:68](), H2O for HTTP handling [CMakeLists.txt:67](), and ONNX Runtime for vector embedding support [CMakeLists.txt:64]().

### Local Build Requirements
To build Typesense from source, a C++17 compliant compiler is required [CMakeLists.txt:8](). The build process is orchestrated through `build.sh`, which automates the `cmake` configuration and compilation [build.sh:24-25]().

### Docker Development
For a consistent development environment, Typesense provides a `development.Dockerfile` based on Ubuntu with a pre-configured GCC 10.1.0 toolchain [docker/development.Dockerfile:5-8]().

**Building with Docker:**
The `docker-build.sh` script handles cross-platform builds (amd64 and arm64/graviton2) by mounting the project directory into the development container [docker-build.sh:35-43]().

| Architecture | Docker Image |
| :--- | :--- |
| **amd64** | `typesense/typesense-development:03-JAN-2023-1` |
| **arm64** | `typesense/typesense-development-arm:27-JUN-2022-1` |

Sources: [CMakeLists.txt:1-68](), [build.sh:1-33](), [docker/development.Dockerfile:1-10](), [docker-build.sh:32-43]()

---

## Configuration System

Typesense utilizes a centralized `Config` class (singleton) to manage all server parameters [include/tsconfig.h:11,178](). Configuration is loaded with the following precedence:
1.  **Command-line flags** (via `gflags` and `cmdline.h`) [include/tsconfig.h:4,85]().
2.  **Environment variables** [src/tsconfig.cpp:145]().
3.  **INI Configuration file** [include/tsconfig.h:8]().

### INI Configuration
Typesense uses the `inih` library to parse `.ini` files [include/INIReader.h:7](). A standard configuration file should contain a `[server]` section [test/valid_config.ini:3]().

**Example `typesense.ini`:**
```ini
[server]
data-dir = /var/lib/typesense
api-key = xyz
listen-port = 8108
enable-cors = True
```
Sources: [include/tsconfig.h:11-182](), [include/INIReader.h:7-11](), [test/valid_config.ini:1-16]()

### Environment Variables
Environment variables are prefixed with `TYPESENSE_`. The `Config::load_config_env()` function maps these variables to internal class members [src/tsconfig.cpp:145-188]().

| Variable | Config Member | Default |
| :--- | :--- | :--- |
| `TYPESENSE_DATA_DIR` | `data_dir` | N/A (Required) |
| `TYPESENSE_API_KEY` | `api_key` | N/A (Required) |
| `TYPESENSE_API_PORT` | `api_port` | `8108` |
| `TYPESENSE_LISTEN_ADDRESS`| `api_address` | `0.0.0.0` |
| `TYPESENSE_MAX_MEMORY_RATIO`| `max_memory_ratio`| `1.0` |

Sources: [src/tsconfig.cpp:145-196](), [include/tsconfig.h:115-120]()

---

## System Initialization and Data Flow

The following diagram illustrates how the `Config` entity bridges the gap between external input (Natural Language/Shell) and the internal `typesense-server` logic.

### Configuration Loading Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        A["Shell Command/ENV"] 
        B["typesense.ini File"]
    end

    subgraph "Code Entity Space"
        C["Config::get_instance()"]
        D["Config::load_config_env()"]
        E["INIReader::ini_parse()"]
        F["Config::load_config_cmd_args()"]
        G["Config::load_config_file()"]
    end

    A --> D
    B --> G
    D --> C
    G --> C
    F --> C
    C --> H["typesense-server binary"]
```
Sources: [include/tsconfig.h:178](), [src/tsconfig.cpp:145](), [src/tsconfig.cpp:9](), [include/INIReader.h:41](), [test/tsconfig_test.cpp:42](), [test/tsconfig_test.cpp:89]()

---

## Running the Server

### Docker Execution
The production image is defined in `docker/deployment.Dockerfile`. It exposes port `8108` and uses `SIGINT` for graceful shutdown [docker/deployment.Dockerfile:8-10]().

```bash
docker run -p 8108:8108 -v /tmp/data:/data typesense/typesense:latest \
  --data-dir /data --api-key=xyz
```

### Dynamic Configuration Updates
Certain configuration parameters can be updated at runtime via the API using the `Config::update_config` method, which accepts a JSON request [src/tsconfig.cpp:9](). Supported dynamic fields include:
*   `log-slow-requests-time-ms` [src/tsconfig.cpp:12]()
*   `healthy-read-lag` [src/tsconfig.cpp:39]()
*   `cache-num-entries` [src/tsconfig.cpp:67]()

### Server Lifecycle and Components
The server initialization coordinates multiple subsystems based on the `Config` state.

```mermaid
graph LR
    subgraph "Server Startup (Code Entities)"
        TS["typesense-server"] 
        CFG["Config Object"]
        RDB["RocksDB (Store)"]
        H2O["H2O (HTTP)"]
    end

    TS -->|"1. Initialize"| CFG
    CFG -->|"2. Set db_write_buffer_size (Config::set_db_write_buffer_size)"| RDB
    CFG -->|"3. Set api_port (Config::set_api_port)"| H2O
    RDB -->|"4. Load Collections"| TS
```
Sources: [include/tsconfig.h:155](), [include/tsconfig.h:26](), [docker/deployment.Dockerfile:10](), [include/tsconfig.h:216](), [include/tsconfig.h:250]()

---

## First Steps: Collection Creation

Once the server is running, the first step is creating a Collection. This is handled by the `CollectionManager` (detailed in Section 2.2). The configuration dictates how many collections can be loaded in parallel during startup via `num_collections_parallel_load` [include/tsconfig.h:55]().

**Key Default Constraints:**
*   **Max Per Page:** 250 results [include/tsconfig.h:148]().
*   **Filter Operations:** Default limit of 100 operations in a single `filter_by` clause [include/tsconfig.h:176]().
*   **Indexing Concurrency:** Default is 4 threads [include/tsconfig.h:163]().

Sources: [include/tsconfig.h:55, 148, 163, 176]()

---

# Page: Repository Layout and Contributing

# Repository Layout and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DESIGN.md](DESIGN.md)
- [README.md](README.md)
- [assets/typesense_books_demo.gif](assets/typesense_books_demo.gif)
- [assets/typesense_logo.svg](assets/typesense_logo.svg)
- [assets/typesense_logo_dark.svg](assets/typesense_logo_dark.svg)
- [assets/typesense_medium.png](assets/typesense_medium.png)
- [docker-build.sh](docker-build.sh)
- [docker/development-arm.Dockerfile](docker/development-arm.Dockerfile)
- [docker/development.Dockerfile](docker/development.Dockerfile)

</details>



This page provides a comprehensive tour of the Typesense repository, detailing the purpose and contents of key directories such as `src/`, `include/`, `test/`, `api_tests/`, `tests/`, `benchmark/`, `bazel/`, `cmake/`, `docker/`, and `debian-pkg/`. It also outlines various ways community members can contribute to the project.

## Repository Structure

The Typesense repository is organized to separate source code, build configurations, tests, and deployment artifacts. This structure facilitates development, testing, and packaging.

```mermaid
graph TD
    A[Typesense Repository] --> B[src/ - Core C++ Source]
    A --> C[include/ - C++ Headers]
    A --> D[test/ - C++ Unit Tests]
    A --> E[api_tests/ - API Integration Tests (TypeScript)]
    A --> F[tests/ - Additional Tests (TypeScript)]
    A --> G[benchmark/ - Benchmarking Tools (TypeScript)]
    A --> H[bazel/ - Bazel Build System]
    A --> I[cmake/ - CMake Build System]
    A --> J[docker/ - Docker Configurations]
    A --> K[debian-pkg/ - Debian Packaging]
    A --> L[assets/ - Static Assets]
    A --> M[README.md - Project Overview]
    A --> N[CONTRIBUTING.md - Contribution Guidelines]
    A --> O[DESIGN.md - Design Principles]

    subgraph Core Development
        B --> C
        C --> B
    end

    subgraph Testing
        D --> B
        E --> B
        F --> B
    end

    subgraph Build & Deployment
        I --> B
        I --> C
        H --> B
        H --> C
        J --> I
        K --> I
    end
```

Sources:
- [README.md]()
- [CMakeLists.txt]()
- [docker/development.Dockerfile]()
- [docker/development-arm.Dockerfile]()
- [docker-build.sh]()
- [CONTRIBUTING.md]()
- [DESIGN.md]()
- [.gitignore]()

### `src/` - Core C++ Source

This directory contains the main C++ source files that implement the core logic of the Typesense search engine. This includes the indexing engine, search algorithms, API handlers, and data structures.

The `CMakeLists.txt` file defines several executables that are built from the source files in `src/`:
- `typesense-server`: The main Typesense server application [CMakeLists.txt:142]().
- `search`: A utility executable, likely for specific search operations or testing [CMakeLists.txt:143]().
- `benchmark`: An executable for running performance benchmarks [CMakeLists.txt:144]().
- `typesense-test`: The C++ unit test runner [CMakeLists.txt:145]().

Sources:
- [CMakeLists.txt:142-145]()

### `include/` - C++ Headers

This directory holds all the C++ header files (`.h` or `.hpp`) that define the interfaces for the classes and functions implemented in `src/`. These headers are crucial for modularity and allowing different parts of the codebase to interact. The `CMakeLists.txt` explicitly includes this directory for compilation [CMakeLists.txt:93]().

Sources:
- [CMakeLists.txt:93]()

### `test/` - C++ Unit Tests

This directory contains C++ unit tests, primarily using the Google Test framework. These tests verify the correctness of individual components and functions within the C++ codebase. The `CMakeLists.txt` includes these files when building the `typesense-test` executable [CMakeLists.txt:145]().

Sources:
- [CMakeLists.txt:145]()

### `api_tests/` and `tests/` - API Integration Tests

These directories contain integration tests written in TypeScript. They interact with a running Typesense instance via its API to ensure that the end-to-end functionality works as expected. `api_tests/` likely focuses on core API interactions, while `tests/` might contain broader integration scenarios.

Sources:
- [README.md:71]() (mentions "Build from Source" which implies testing)

### `benchmark/` - Benchmarking Tools

This directory houses tools and scripts for benchmarking Typesense's performance. The `CMakeLists.txt` defines a `benchmark` executable [CMakeLists.txt:144](), which is likely used in conjunction with these tools. The `README.md` also highlights benchmarks as a key feature [README.md:58]().

Sources:
- [CMakeLists.txt:144]()
- [README.md:58]()

### `bazel/` - Bazel Build System

This directory would contain configuration files for the Bazel build system. While `CMakeLists.txt` is the primary build system, Bazel might be used for specific environments or for its advanced caching and dependency management features. The `.gitignore` file includes `/bazel-*` [.gitignore:13](), indicating its presence.

Sources:
- [.gitignore:13]()

### `cmake/` - CMake Build System

This directory contains modular CMake scripts (`.cmake` files) that are included by the main `CMakeLists.txt` file. These scripts help organize the build process, especially for managing external dependencies like H2O, RocksDB, Google Test, and ONNX Runtime [CMakeLists.txt:64-77]().

```mermaid
graph TD
    A[CMakeLists.txt] --> B[cmake/onnxruntime.cmake]
    A --> C[cmake/onnxruntime_ext.cmake]
    A --> D[cmake/For.cmake]
    A --> E[cmake/H2O.cmake]
    A --> F[cmake/RocksDB.cmake]
    A --> G[cmake/GoogleTest.cmake]
    A --> H[cmake/TestResources.cmake]
    A --> I[cmake/Iconv.cmake]
    A --> J[cmake/Jemalloc.cmake]
    A --> K[cmake/s2.cmake]
    A --> L[cmake/lrucache.cmake]
    A --> M[cmake/kakasi.cmake]
    A --> N[cmake/hnsw.cmake]
```

Sources:
- [CMakeLists.txt:64-77]()

### `docker/` - Docker Configurations

This directory contains Dockerfiles and related scripts for building Docker images of Typesense.
- `docker/development.Dockerfile`: Used for building the development environment Docker image for AMD64 architectures [docker/development.Dockerfile:1](). It sets up necessary build tools and dependencies.
- `docker/development-arm.Dockerfile`: Similar to the development Dockerfile but specifically for ARM architectures [docker/development-arm.Dockerfile:1]().
- `docker-build.sh`: A shell script that orchestrates the Docker build process, including building the development image, compiling Typesense, running tests, and packaging the binary [docker-build.sh:41-68]().

Sources:
- [docker/development.Dockerfile:1]()
- [docker/development-arm.Dockerfile:1]()
- [docker-build.sh:41-68]()

### `debian-pkg/` - Debian Packaging

This directory would contain files necessary for creating Debian packages (`.deb`) of Typesense. This typically includes control files, post-installation scripts, and other metadata required for distributing Typesense on Debian-based Linux systems.

Sources:
- [docker-build.sh:71-74]() (commented out section indicates its purpose)

### `assets/` - Static Assets

This directory stores static assets such as images and GIFs used in documentation or the project's README. For example, `typesense_logo_dark.svg` [assets/typesense_logo_dark.svg:1]() and `typesense_books_demo.gif` [assets/typesense_books_demo.gif:1]() are found here.

Sources:
- [assets/typesense_logo_dark.svg:1]()
- [assets/typesense_books_demo.gif:1]()

### `README.md`, `CONTRIBUTING.md`, `DESIGN.md`

These top-level markdown files provide essential information about the project:
- `README.md`: A general overview of Typesense, its features, live demos, and quick links to documentation and community resources [README.md:1-108]().
- `CONTRIBUTING.md`: Guidelines for community contributions, including client libraries, integrations, feature requests, bug reports, tutorials, and showcases [CONTRIBUTING.md:1-27]().
- `DESIGN.md`: Explains the design philosophy and architectural overview of Typesense, covering motivations, core data structures, and high-level components [DESIGN.md:1-45]().

Sources:
- [README.md:1-108]()
- [CONTRIBUTING.md:1-27]()
- [DESIGN.md:1-45]()

## Contributing to Typesense

The Typesense project welcomes contributions from the community. The `CONTRIBUTING.md` file outlines several ways to get involved.

```mermaid
graph TD
    A[Contributor] --> B{Contribution Type}

    B --> C[Client Libraries]
    B --> D[Platform Integrations]
    B --> E[Feature Requests]
    B --> F[Bug Reports]
    B --> G[Tutorials & Articles]
    B --> H[Showcases]
    B --> I[Spread the Word]

    C --> C1[Develop client libraries in new languages]
    D --> D1[Integrate Typesense with CMS/E-commerce platforms]
    E --> E1[Open an issue on GitHub]
    F --> F1[Open an issue on GitHub]
    G --> G1[Write articles/how-tos and share with Typesense team]
    H --> H1[Submit a PR to SHOWCASE.md]
    I --> I1[Share Typesense with others]
    I --> I2[Star the GitHub repo]
```

Sources:
- [CONTRIBUTING.md:1-27]()

### Client Libraries in Additional Languages
Typesense encourages developers to contribute client libraries for programming languages not yet officially supported. Collaboration on architecture is suggested via the Slack Community [CONTRIBUTING.md:5-8]().

### Integrations with Platforms
Contributions that integrate Typesense with various Content Management Systems (CMS) or E-commerce platforms are highly valued, as they provide significant utility to the community [CONTRIBUTING.md:9-11]().

### Feature Requests & Bug Reports
Users are encouraged to open GitHub issues for any bugs encountered or features they would find useful. This feedback directly influences the project's roadmap [CONTRIBUTING.md:13-15]().

### Tutorials
Sharing knowledge through tutorials or articles on how to use Typesense for specific use cases is a great way to contribute. The Typesense team is keen to share such work with the broader community [CONTRIBUTING.md:17-19]().

### Showcases
Developers can showcase their projects built with Typesense by submitting a Pull Request to the `SHOWCASE.md` file [CONTRIBUTING.md:21-24]().

### Spread the Word
Promoting Typesense within relevant communities and starring the GitHub repository are simple yet impactful ways to support the project [CONTRIBUTING.md:26-27]().

Sources:
- [CONTRIBUTING.md:5-27]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/collection.h](include/collection.h)
- [include/collection_manager.h](include/collection_manager.h)
- [include/http_data.h](include/http_data.h)
- [include/http_server.h](include/http_server.h)
- [include/index.h](include/index.h)
- [include/raft_server.h](include/raft_server.h)
- [src/collection.cpp](src/collection.cpp)
- [src/collection_manager.cpp](src/collection_manager.cpp)
- [src/http_server.cpp](src/http_server.cpp)
- [src/index.cpp](src/index.cpp)
- [src/raft_server.cpp](src/raft_server.cpp)
- [src/typesense_server_utils.cpp](src/typesense_server_utils.cpp)
- [test/collection_manager_test.cpp](test/collection_manager_test.cpp)

</details>



This document provides an overview of Typesense's core architectural components and how they work together to deliver fast, typo-tolerant search capabilities. It covers the primary classes and subsystems that form the foundation of the search engine, including the collection management layer, indexing system, and data flow patterns.

## System Overview

Typesense follows a layered architecture where the `CollectionManager` acts as the central orchestrator, managing multiple `Collection` instances. Each collection contains an `Index` that houses specialized data structures for different field types. The system is designed for high-performance in-memory search with persistent storage through RocksDB.

```mermaid
graph TB
    subgraph "Collection Management Layer"
        CM["CollectionManager::get_instance()"]
        Collections["collections<br/>Map<string, shared_ptr<Collection>>"]
    end
    
    subgraph "Document & Schema Layer"
        Coll1["Collection<br/>- search_schema<br/>- fields<br/>- metadata"]
        Coll2["Collection<br/>- search_schema<br/>- fields<br/>- metadata"]
    end
    
    subgraph "Index Layer"
        Idx1["Index<br/>- search_index (ART)<br/>- numerical_index<br/>- vector_index (HNSW)"]
        Idx2["Index<br/>- search_index (ART)<br/>- numerical_index<br/>- vector_index (HNSW)"]
    end
    
    subgraph "Storage Layer"
        Store["Store<br/>(RocksDB Wrapper)"]
        RocksDB[("RocksDB<br/>Persistent Storage")]
    end
    
    subgraph "Distributed Layer"
        Raft["ReplicationState<br/>(braft::Node)"]
        HTTP["HttpServer<br/>(h2o)"]
    end
    
    CM --> Collections
    Collections --> Coll1
    Collections --> Coll2
    
    Coll1 --> Idx1
    Coll2 --> Idx2
    
    CM --> Store
    Coll1 --> Store
    Store --> RocksDB
    
    HTTP --> Raft
    Raft --> CM
```

Sources: [include/collection_manager.h:24-47](), [include/collection.h:92-106](), [include/index.h:54-60](), [src/raft_server.cpp:35-151]()

## Core Components

### Collection Manager
The `CollectionManager` is a singleton class that serves as the central coordinator for all collections. It manages the collection lifecycle, including creation, loading from disk, and deletion. It also holds references to the `AuthManager` for API key validation and the global `ThreadPool`. The `CollectionManager` is responsible for persisting collection metadata and handling symlinks/aliases.

For details, see [Collection Manager](#2.2).

Sources: [include/collection_manager.h:24-57](), [src/collection_manager.cpp:127-167]()

### Collection and Index System
The `Collection` class represents a dataset and its associated schema. It acts as a bridge between the document ingestion pipeline and the underlying `Index`. The `Index` class manages the in-memory data structures, including Adaptive Radix Trees (ART) for text, HNSW graphs for vectors, and NumericTries for range indexing.

For details, see [Collection and Index System](#2.1).

Sources: [src/collection.cpp:73-119](), [src/index.cpp:54-152]()

### Schema Definition and Field Management
Typesense uses a strict but flexible schema system. Fields are defined with types (e.g., `string`, `int32`, `float[]`) and indexing options (e.g., `facet`, `index`, `infix`). The `field` struct and `search_schema` (a `tsl::htrie_map`) manage these definitions. The system supports dynamic fields and nested objects.

For details, see [Schema Definition and Field Management](#2.3).

Sources: [src/collection.cpp:43-52](), [src/collection.cpp:136-148](), [src/collection_manager.cpp:137-167]()

### Server Initialization and Distributed System
The server is built on the `h2o` HTTP library. High availability is achieved via a Raft consensus implementation (`ReplicationState`) using the `braft` library. This ensures that collection metadata and document writes are consistent across a cluster. The `HttpServer` handles incoming requests and routes them to the appropriate `core_api` handlers.

For details, see [Server Initialization and Distributed System](#2.4).

Sources: [src/http_server.cpp:18-47](), [src/raft_server.cpp:35-151](), [src/typesense_server_utils.cpp:81-132]()

## Data Flow Architecture

### Request Processing Flow
This diagram bridges the network layer to the internal search logic.

```mermaid
graph TD
    Client["Client Request"] -- "HTTP" --> H2O["HttpServer::on_accept()"]
    H2O -- "Routing" --> CoreAPI["core_api_handler"]
    CoreAPI -- "Write Op" --> Raft["ReplicationState::apply()"]
    CoreAPI -- "Read Op" --> CM["CollectionManager::get_collection()"]
    
    Raft -- "Commit" --> FSM["ReplicationState::on_apply()"]
    FSM -- "Update" --> Coll["Collection::add()"]
    
    CM --> CollSearch["Collection::search()"]
    CollSearch --> IdxSearch["Index::run_search()"]
```

Sources: [src/http_server.cpp:50-63](), [src/raft_server.cpp:148-151](), [src/collection.cpp:1869-1900]()

### Document Ingestion Flow
This diagram shows how a JSON document is transformed into searchable index entries.

```mermaid
sequenceDiagram
    participant API as Core API
    participant Coll as Collection
    participant Idx as Index
    participant Store as RocksDB
    
    API->>Coll: add_document(json)
    Coll->>Coll: validate_and_flatten()
    Coll->>Store: put(seq_id, json_string)
    Coll->>Idx: index_field_in_memory()
    Idx->>Idx: ART::insert() (Text)
    Idx->>Idx: HNSW::addPoint() (Vector)
    Idx->>Idx: NumericTrie::insert() (Range)
```

Sources: [src/collection.cpp:513-632](), [src/index.cpp:575-698](), [src/index.cpp:89-97]()

## Threading and Concurrency

Typesense uses a shared-nothing architecture for many search operations but relies on specific locks for metadata and sequence ID generation:

| Entity | Lock Type | File |
| :--- | :--- | :--- |
| `CollectionManager` | `std::shared_mutex mutex` | [include/collection_manager.h:28]() |
| `Collection` | `std::shared_mutex mutex` | [include/collection.h:355]() |
| `Index` | `std::shared_mutex mutex` | [include/index.h:6]() |

The `ThreadPool` initialized in `HttpServer` is used to handle concurrent search queries and parallel background indexing tasks. [src/http_server.cpp:25]()

Sources: [src/http_server.cpp:25](), [include/collection_manager.h:28](), [include/collection.h:355](), [include/index.h:6]()

## Storage and Persistence

Typesense uses RocksDB as its persistent backing store. While search is performed in-memory, every write is persisted.

- **Metadata**: Collection schemas and system state are stored with specific key prefixes like `CollectionManager::NEXT_COLLECTION_ID_KEY` (`$CI`) or `Collection::COLLECTION_META_KEY` (e.g., `$CM_collection1`). [include/collection_manager.h:90](), [src/collection.cpp:138-139]()
- **Documents**: Stored as serialized JSON strings indexed by a `sequence_id`. [src/collection.cpp:1745-1800]()
- **Raft Log**: The replication log is persisted to disk to allow for recovery and follower synchronization. [src/raft_server.cpp:108-112]()

Sources: [include/collection_manager.h:90-93](), [src/raft_server.cpp:108-112](), [src/collection.cpp:1745-1800]()

---

# Page: Collection and Index System

# Collection and Index System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TODO.md](TODO.md)
- [include/collection.h](include/collection.h)
- [include/index.h](include/index.h)
- [include/stemmer_manager.h](include/stemmer_manager.h)
- [include/store.h](include/store.h)
- [src/collection.cpp](src/collection.cpp)
- [src/index.cpp](src/index.cpp)
- [src/stemmer_manager.cpp](src/stemmer_manager.cpp)
- [test/collection_specific_more_test.cpp](test/collection_specific_more_test.cpp)
- [test/collection_test.cpp](test/collection_test.cpp)
- [test/index_test.cpp](test/index_test.cpp)
- [test/main.cpp](test/main.cpp)
- [test/store_test.cpp](test/store_test.cpp)

</details>



This document details Typesense's Collection and Index System, which forms the core infrastructure for document storage and retrieval. The `Collection` class manages a logical group of documents with a defined schema, while the `Index` class implements the data structures needed for efficient search operations.

## Architecture Overview

The relationship between collections, indices, and the underlying store is managed through a hierarchical ownership model.

**Core Entity Relationships**
```mermaid
classDiagram
    class Collection {
        -string name
        -uint32_t collection_id
        -atomic~size_t~ num_documents
        -atomic~uint32_t~ next_seq_id
        -vector~field~ fields
        -tsl::htrie_map~char, field~ search_schema
        -Index* index
        -Store* store
        -vector~char~ symbols_to_index
        -vector~char~ token_separators
        +add(string json_str) Option~nlohmann::json~
        +search(search_args) Option~nlohmann::json~
        +get(string id) Option~nlohmann::json~
        +remove_document(string id) void
    }
    
    class Index {
        -spp::sparse_hash_map~string, art_tree*~ search_index
        -spp::sparse_hash_map~string, num_tree_t*~ numerical_index
        -spp::sparse_hash_map~string, NumericTrie*~ range_index
        -spp::sparse_hash_map~string, hnsw_index_t*~ vector_index
        -facet_index_t* facet_index_v4
        -id_list_t* seq_ids
        +batch_memory_index(iter_batch) size_t
        +index_field_in_memory(field, iter_batch) void
        +run_search(search_args) void
    }
    
    class Store {
        -rocksdb::DB* db
        +insert(key, value) bool
        +get(key, value) StoreStatus
        +batch_write(batch) bool
    }
    
    Collection "1" --> "1" Index : owns
    Collection "1" --> "1" Store : uses
```
Sources: [include/collection.h:395-454](), [include/index.h:402-520](), [src/collection.cpp:57-85](), [src/index.cpp:54-148](), [include/store.h:54-130]()

## Collection System

The `Collection` class serves as the primary interface for document operations, coordinating schema enforcement and the document ingestion pipeline.

### Core Responsibilities
1.  **Schema Management**: Maintains the `search_schema` (a `tsl::htrie_map`) for fast field lookup during indexing and search [src/collection.cpp:82-86]().
2.  **Sequence ID Management**: Assigns a monotonic `next_seq_id` to every document, which serves as the internal identifier across all in-memory indices [src/collection.cpp:81-82]().
3.  **Document Processing**: Handles JSON parsing, validation via `validator.h`, and field coercion [src/collection.cpp:19-20]().
4.  **Persistence Orchestration**: Ensures documents are committed to the `Store` (RocksDB) before or during memory indexing [src/collection.cpp:81-82]().

### Document Ingestion Pipeline
When a document is added via `Collection::add`, it undergoes a multi-stage transformation:

```mermaid
sequenceDiagram
    participant API as Collection::add
    participant VAL as Validator
    participant STR as Store (RocksDB)
    participant IDX as Index (In-Memory)
    
    API->>VAL: Validate JSON against search_schema
    VAL-->>API: Validated Document
    API->>API: Assign next_seq_id
    API->>STR: persist(doc_key, doc_json)
    API->>IDX: batch_memory_index(doc_batch)
    IDX->>IDX: tokenize & update ART/Numeric trees
    IDX-->>API: Indexing Complete
```
Sources: [src/collection.cpp:499-619](), [src/index.cpp:575-698]()

## Index System

The `Index` class manages various specialized data structures tailored for different field types and query patterns.

### In-Memory Data Structures
The `Index` constructor initializes specific structures based on the `field` definition [src/index.cpp:54-148]():

| Data Structure | Code Entity | Usage |
| :--- | :--- | :--- |
| **Adaptive Radix Tree** | `art_tree` | String indexing, prefix search, typo tolerance [src/index.cpp:75-78](). |
| **Numeric Tree** | `num_tree_t` | Exact matches for integers and floats [src/index.cpp:94-96](). |
| **Numeric Trie** | `NumericTrie` | Range queries and Geo-spatial (S2) indexing [src/index.cpp:80-81](). |
| **HNSW Graph** | `hnsw_index_t` | Vector/Semantic search via `hnswlib` [src/index.cpp:69-72](). |
| **Facet Index** | `facet_index_t` | High-cardinality aggregation and filtering [src/index.cpp:62](). |
| **Infix Index** | `tsl::htrie_set` | Substring (infix) matching [src/index.cpp:120-128](). |

### Index Initialization Logic
The following diagram maps schema definitions to the internal C++ objects created during `Index` construction:

```mermaid
flowchart TD
    A["Index::Index()"] --> B["Iterate search_schema"]
    B --> C{field.type?}
    
    C -->|"STRING"| D["art_tree_init() -> search_index"]
    C -->|"INT/FLOAT"| E{"range_index?"}
    E -->|"Yes"| F["new NumericTrie() -> range_index"]
    E -->|"No"| G["new num_tree_t() -> numerical_index"]
    
    C -->|"GEOPOINT"| H["new NumericTrie() -> geo_range_index"]
    C -->|"GEOPOLYGON"| H2["new GeoPolygonIndex() -> field_geopolygon_index"]
    C -->|"VECTOR"| I["new hnsw_index_t() -> vector_index"]
    
    D --> J{"field.facet?"}
    J -->|"Yes"| K["facet_index_v4->initialize_facet_indexes()"]
    
    D --> L{"field.infix?"}
    L -->|"Yes"| M["tsl::htrie_set -> infix_index"]
```
Sources: [src/index.cpp:54-148](), [include/index.h:410-483]()

## Search Execution Pipeline

Search requests are processed through `Collection::search`, which populates a `search_args` structure and delegates to `Index::run_search`.

### Search Pipeline Stages
1.  **Query Tokenization**: The raw query string is broken into `token_t` objects using the `Tokenizer` [include/index.h:49-64]().
2.  **Candidate Retrieval**:
    *   **Text**: `art_search` finds matching leaves in the ART tree.
    *   **Vector**: `vector_index` performs nearest neighbor search.
3.  **Filtering**: The `filter_tree_root_guard` (a `filter_node_t`) is applied to exclude document IDs [include/index.h:189-192]().
4.  **Scoring & Ranking**: Documents are scored based on `text_match_type_t` (e.g., `max_score`, `sum_score`) and sorted using `Topster<KV>` [include/index.h:108-112, 179]().
5.  **Faceting**: If requested, `facet_index_v4` computes counts for the filtered result set [include/index.h:193]().

### Search Arguments Entity Mapping
The `search_args` struct acts as the data carrier between the API layer and the core search engine:

```mermaid
classDiagram
    class search_args {
        +vector~query_tokens_t~ field_query_tokens
        +vector~search_field_t~ search_fields
        +vector~sort_by~ sort_fields_std
        +filter_node_t* filter_tree_root_guard
        +vector_query_t& vector_query
        +Topster~KV~* topster
        +facet_query_t facet_query
        +size_t search_cutoff_ms
    }
```
Sources: [include/index.h:137-230]()

## Concurrency Model

Typesense employs a multi-threaded architecture to balance ingestion and search performance:

*   **Read-Write Separation**: `Collection` uses `std::shared_mutex` to allow concurrent searches while protecting schema alterations [include/collection.h:12]().
*   **Search Parallelism**: `Index::run_search` utilizes a `ThreadPool` to parallelize query processing across multiple fields or tokens [src/index.cpp:58-60]().
*   **Circuit Breakers**: Macros like `RETURN_CIRCUIT_BREAKER` monitor `search_cutoff_ms` to prevent long-running queries from exhausting system resources [src/index.cpp:25-41]().

Sources: [src/index.cpp:25-41](), [include/index.h:58-60](), [include/collection.h:12]()

---

# Page: Collection Manager

# Collection Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/collection_manager.h](include/collection_manager.h)
- [include/ratelimit_manager.h](include/ratelimit_manager.h)
- [include/stopwords_manager.h](include/stopwords_manager.h)
- [src/collection_manager.cpp](src/collection_manager.cpp)
- [src/ratelimit_manager.cpp](src/ratelimit_manager.cpp)
- [src/stopwords_manager.cpp](src/stopwords_manager.cpp)
- [test/collection_manager_test.cpp](test/collection_manager_test.cpp)
- [test/ratelimit_test.cpp](test/ratelimit_test.cpp)
- [test/stopwords_manager_test.cpp](test/stopwords_manager_test.cpp)

</details>



The Collection Manager serves as the central orchestrator for all collection-related operations in Typesense. It is a singleton class that manages the complete lifecycle of collections, coordinates search operations across multiple collections, handles authentication and authorization, and maintains persistent metadata. This system acts as the primary interface between the HTTP API layer and the individual Collection instances, ensuring thread-safe access and consistent state management across the entire search engine.

For information about individual collection operations and indexing, see [Collection and Index System](2.1). For schema and field management details, see [Schema Definition and Field Management](2.3).

## Architecture Overview

The Collection Manager operates as a centralized registry and coordinator, maintaining several key data structures and providing thread-safe access to collections throughout the system.

```mermaid
graph TB
    subgraph "HTTP API Layer"
        CoreAPI["CoreAPI<br/>HTTP Request Handlers"]
    end
    
    subgraph "Collection Manager (Singleton)"
        CM["CollectionManager<br/>Central Coordinator"]
        
        subgraph "Core Data Structures"
            Collections["collections<br/>spp::sparse_hash_map&lt;string, shared_ptr&lt;Collection&gt;&gt;"]
            CollectionIDs["collection_id_names<br/>spp::sparse_hash_map&lt;uint32_t, string&gt;"]
            Symlinks["collection_symlinks<br/>spp::sparse_hash_map&lt;string, string&gt;"]
            Presets["preset_configs<br/>spp::sparse_hash_map&lt;string, json&gt;"]
            ReferencedIns["referenced_ins<br/>map&lt;string, map&lt;string, reference_info_t&gt;&gt;"]
        end
        
        subgraph "Management Components"
            AuthMgr["auth_manager<br/>AuthManager"]
            Stopwords["StopwordsManager<br/>Singleton"]
            NextID["next_collection_id<br/>atomic&lt;uint32_t&gt;"]
        end
    end
    
    subgraph "Individual Collections"
        Coll1["Collection Instance 1<br/>Documents & Indexes"]
        Coll2["Collection Instance 2<br/>Documents & Indexes"]
    end
    
    subgraph "Storage Layer"
        Store["store<br/>Store (RocksDB wrapper)"]
        ThreadPool["thread_pool<br/>ThreadPool"]
    end
    
    CoreAPI --> CM
    CM --> Collections
    CM --> CollectionIDs
    CM --> Symlinks
    CM --> Presets
    CM --> ReferencedIns
    CM --> AuthMgr
    CM --> NextID
    
    Collections --> Coll1
    Collections --> Coll2
    
    CM --> Store
    CM --> ThreadPool
    
    Coll1 --> Store
    Coll2 --> Store
    
    style CM stroke-width:2px
    style Collections stroke-dasharray: 5 5
```

**Collection Manager Core Architecture**

Sources: [include/collection_manager.h:26-46](), [src/collection_manager.cpp:20-30]()

## Core Responsibilities

The Collection Manager handles primary areas of functionality through the following key methods:

| Responsibility | Key Methods | Purpose |
|---|---|---|
| **Collection Lifecycle** | `create_collection()`, `drop_collection()`, `load()` | Create, destroy, and restore collections from storage. |
| **Collection Registry** | `get_collection()`, `get_collections()`, `add_to_collections()` | Maintain thread-safe collection registry. |
| **Authentication** | `auth_key_matches()`, `getAuthManager()` | Validate API keys and permissions via `AuthManager`. |
| **Stopwords** | `StopwordsManager::get_instance()` | Manage global and collection-specific stopword sets. |
| **Metadata Management** | Symlinks, presets, references | Handle aliases, search presets, and cross-collection references. |

Sources: [include/collection_manager.h:101-161](), [src/collection_manager.cpp:26-30]()

## Key Components and Data Structures

### Collection Registry and Resolution

The Collection Manager maintains several hash maps for efficient collection access. The `collections` map stores `std::shared_ptr<Collection>` instances [include/collection_manager.h:36]().

```mermaid
graph LR
    subgraph "Collection Resolution Flow"
        Request["API Request<br/>collection='products'"]
        CheckName["Check collections map<br/>(get_collection_unsafe)"]
        CheckAlias["Check collection_symlinks map"]
        GetCollection["Retrieve shared_ptr<Collection>"]
    end
    
    Request --> CheckName
    CheckName -- "Not Found" --> CheckAlias
    CheckAlias -- "Found" --> GetCollection
    CheckName -- "Found" --> GetCollection
```

**Collection Access Resolution**
The resolution logic first checks for direct collection names in the `collections` map, then checks `collection_symlinks` for aliases [include/collection_manager.h:40]().

Sources: [include/collection_manager.h:36-40](), [include/collection_manager.h:127]()

### Authentication Integration

The Collection Manager integrates with `AuthManager` [include/collection_manager.h:34]() to provide access control. It handles both a bootstrap admin key and managed API keys. The `auth_key_matches` method [include/collection_manager.h:147]() is responsible for validating API keys against actions and collections.

Sources: [include/collection_manager.h:34](), [include/collection_manager.h:147](), [test/collection_manager_test.cpp:34]()

## Collection Lifecycle Management

### Collection Creation and Schema Initialization

The `init_collection` method [include/collection_manager.h:105]() is responsible for initializing a collection's schema. It performs extensive normalization on the input JSON, ensuring all fields have default values for optional properties like `optional`, `index`, `locale`, `infix`, `nested`, and `nested_array` [src/collection_manager.cpp:144-166]().

```mermaid
flowchart TD
    Start["create_collection(json)"]
    Normalize["Normalize Field Schema<br/>(Set defaults for optional, index, infix, etc.)"]
    ModelInit["Initialize Embedder Models<br/>(EmbedderManager::validate_and_init_model)"]
    SortCheck["Determine Sortable Fields<br/>(f.is_num_sort_field)"]
    StoreMeta["Persist Meta to Store<br/>(Collection::get_meta_key)"]
    Instance["new Collection(...)"]
    Registry["add_to_collections()"]
    
    Start --> Normalize
    Normalize --> ModelInit
    ModelInit --> SortCheck
    SortMeta["Store Collection Metadata"]
    SortCheck --> StoreMeta
    StoreMeta --> Instance
    Instance --> Registry
```

**Collection Creation and Initialization**

Sources: [src/collection_manager.cpp:127-166](), [include/collection_manager.h:105-109]()

### Stopwords Management

The `StopwordsManager` [include/stopwords_manager.h:31]() is a singleton managed alongside the Collection Manager. It stores stopword configurations in RocksDB with the `STOPWORD_PREFIX` (`$SW`) [include/stopwords_manager.h:47]().

*   **Tokenization**: Stopwords are tokenized during ingestion using `Tokenizer` to ensure they match the search-time tokenization, handling locales and multi-word stopwords [src/stopwords_manager.cpp:65]().
*   **Persistence**: Stopwords are persisted using `store->insert(get_stopword_key(name), json.dump())` [src/stopwords_manager.cpp:53]().
*   **Retrieval**: `get_stopwords()` returns a map of all configured stopwords, while `get_stopword()` retrieves a specific one [include/stopwords_manager.h:57-60]().

Sources: [src/stopwords_manager.cpp:25-74](), [test/stopwords_manager_test.cpp:31-98](), [include/stopwords_manager.h:31](), [include/stopwords_manager.h:47](), [include/stopwords_manager.h:57-60]()

## Metadata Management

### Collection Symlinks (Aliases)

Symlinks allow a single name to point to different underlying collections, facilitating zero-runtime-cost collection swaps. They are stored with the `SYMLINK_PREFIX` (`$SL`) [include/collection_manager.h:91]() in the `collection_symlinks` map [include/collection_manager.h:40](). The manager provides methods to validate, resolve, and rebind references for symlinks [include/collection_manager.h:77-85]().

Sources: [include/collection_manager.h:40](), [include/collection_manager.h:91](), [include/collection_manager.h:77-85]()

### Search Presets

Presets allow users to define reusable search parameters. These are stored with the `PRESET_PREFIX` (`$PS`) [include/collection_manager.h:92]() and maintained in the `preset_configs` map [include/collection_manager.h:42]().

Sources: [include/collection_manager.h:42](), [include/collection_manager.h:92]()

### Synonym and Curation Indices

The Collection Manager coordinates with `SynonymIndexManager` and `CurationIndexManager` to manage query-time expansions and overrides.

*   **Synonyms**: Managed via `SynonymIndexManager` [src/collection_manager.cpp:18](). These are stored with the `$SI` prefix [test/collection_manager_test.cpp:126]().
*   **Curations**: Managed via `CurationIndexManager` [src/collection_manager.cpp:19](). These are stored with the `$OISET` prefix [test/collection_manager_test.cpp:125]().

Sources: [src/collection_manager.cpp:18-19](), [test/collection_manager_test.cpp:125-126]()

## System Startup and Loading

During startup, the `load()` method [include/collection_manager.h:139]() restores the system state from the `Store`.

1.  **Initialize Components**: Initializes `AuthManager`, `StopwordsManager`, `SynonymIndexManager`, and `CurationIndexManager` [test/collection_manager_test.cpp:33-49]().
2.  **Scan Metadata**: Scans the store for collection metadata, symlinks, and presets.
3.  **Parallel Load**: Uses a `ThreadPool` [include/collection_manager.h:32]() to load collection data structures in parallel, ensuring high performance on systems with many collections.

Sources: [include/collection_manager.h:32](), [include/collection_manager.h:139](), [test/collection_manager_test.cpp:33-49]()

---

# Page: Schema Definition and Field Management

# Schema Definition and Field Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/field.h](include/field.h)
- [include/validator.h](include/validator.h)
- [src/field.cpp](src/field.cpp)
- [src/validator.cpp](src/validator.cpp)
- [test/collection_all_fields_test.cpp](test/collection_all_fields_test.cpp)
- [test/collection_nested_fields_test.cpp](test/collection_nested_fields_test.cpp)
- [test/collection_schema_change_test.cpp](test/collection_schema_change_test.cpp)
- [test/collection_vector_search_test.cpp](test/collection_vector_search_test.cpp)

</details>



This document covers Typesense's field definition system, schema validation, type coercion mechanisms, and field management operations. It explains how documents are validated against schemas, how types are enforced or coerced, and how schemas can evolve over time.

For information about collection-level operations and the CollectionManager, see [Collection Manager](). For details about the actual indexing and search data structures, see [Collection and Index System]().

## Field Type System

Typesense supports a comprehensive type system for document fields, defined in the `field_types` namespace. The system distinguishes between singular and array types, with special handling for complex types like objects and geopoints.

### Field Type Constants and Validation

Title: Field Type System Hierarchy
```mermaid
graph TB
    subgraph "field_types Namespace"
        STRING["field_types::STRING"]
        INT32["field_types::INT32"]
        INT64["field_types::INT64"]
        FLOAT["field_types::FLOAT"]
        BOOL["field_types::BOOL"]
        NIL["field_types::NIL"]
        AUTO["field_types::AUTO"]
        GEOPOINT["field_types::GEOPOINT"]
        OBJECT["field_types::OBJECT"]
        IMAGE["field_types::IMAGE"]
        GEOPOLYGON["field_types::GEOPOLYGON"]
    end

    subgraph "Array Types"
        STRING_ARRAY["field_types::STRING_ARRAY"]
        INT32_ARRAY["field_types::INT32_ARRAY"]
        INT64_ARRAY["field_types::INT64_ARRAY"]
        FLOAT_ARRAY["field_types::FLOAT_ARRAY"]
        BOOL_ARRAY["field_types::BOOL_ARRAY"]
        GEOPOINT_ARRAY["field_types::GEOPOINT_ARRAY"]
        OBJECT_ARRAY["field_types::OBJECT_ARRAY"]
    end

    subgraph "Validation Methods"
        IS_ARRAY["field_types::is_array()"]
        IS_STRING_OR_ARRAY["field_types::is_string_or_array()"]
    end

    STRING --> IS_ARRAY
    STRING_ARRAY --> IS_ARRAY
    STRING --> IS_STRING_OR_ARRAY
    STRING_ARRAY --> IS_STRING_OR_ARRAY
```

The field type constants are defined as static string literals that map to internal type checking logic. Methods like `field_types::is_array()` check for the `[]` suffix, while `field_types::is_string_or_array()` checks for `string*`.

**Sources:** [include/field.h:19-49](), [include/field.h:42-48]()

### Field Structure Definition

The core `field` struct encapsulates all field properties and behaviors:

Title: Field Struct Composition
```mermaid
graph TB
    subgraph "struct field Core Members"
        NAME["std::string name"]
        TYPE["std::string type"]
        FACET["bool facet"]
        OPTIONAL["bool optional"]
        INDEX["bool index"]
        LOCALE["std::string locale"]
        SORT["bool sort"]
        INFIX["bool infix"]
        STORE["bool store = true"]
        TRUNCATE_LEN["uint32_t truncate_len = 100"]
        TRACK_MISSING_VALUES["bool track_missing_values = false"]
    end

    subgraph "Nested Object Members"
        NESTED["bool nested"]
        NESTED_ARRAY["int nested_array"]
        VAL_UNKNOWN["static constexpr int VAL_UNKNOWN = 2"]
    end

    subgraph "Vector Field Members"
        NUM_DIM["size_t num_dim"]
        VEC_DIST["vector_distance_type_t vec_dist"]
        EMBED["nlohmann::json embed"]
        HNSW_PARAMS["nlohmann::json hnsw_params"]
    end

    subgraph "Reference Field Members"
        REFERENCE["std::string reference"]
        IS_ASYNC_REF["bool is_async_reference"]
        IS_REF_HELPER["bool is_reference_helper"]
        CASCADE_DELETE["bool cascade_delete = true"]
    end

    subgraph "Numeric/Range Field Members"
        RANGE_INDEX["bool range_index"]
    end

    subgraph "Text Processing Members"
        STEM["bool stem"]
        STEM_DICT["std::string stem_dictionary"]
        STEMMER["std::shared_ptr<Stemmer> stemmer"]
        TOKEN_SEPS["std::vector<char> token_separators"]
        SYMBOLS_IDX["std::vector<char> symbols_to_index"]
    end
```

The `field` struct provides helper methods for type checking and metadata management, such as `is_facet()`, `is_sortable()`, and `has_valid_type()`. It also manages specialized indexing parameters like `truncate_len` for token truncation.

**Sources:** [include/field.h:116-172]()

## Schema Validation and Processing

### JSON to Field Conversion Pipeline

The schema processing pipeline converts JSON field definitions into internal `field` objects through `field::json_field_to_field()` (called by `field::json_fields_to_fields()`):

Title: Schema Ingestion Flow
```mermaid
sequenceDiagram
    participant Client
    participant JSONFieldsToFields as "field::json_fields_to_fields"
    participant JSONFieldToField as "field::json_field_to_field"
    participant AddDefaults as "field::add_default_json_values"
    participant Validation as "Property Validation"
    participant Constructor as "field() Constructor"
    participant RefHelper as "Reference Helper Creation"

    Client->>JSONFieldsToFields: "fields JSON array"
    JSONFieldsToFields->>JSONFieldToField: "each field JSON"
    JSONFieldToField->>AddDefaults: "field JSON"
    AddDefaults->>JSONFieldToField: "JSON with defaults applied"
    JSONFieldToField->>Validation: "validate properties"

    Validation->>Validation: "Check field name not empty"
    Validation->>Validation: "Validate boolean properties"
    Validation->>Validation: "Check type-specific constraints"
    Validation->>Validation: "Validate embed configuration"
    Validation->>Validation: "Check reference format"

    Validation->>Constructor: "validated properties"
    Constructor->>JSONFieldToField: "field object"
    JSONFieldToField->>RefHelper: "if reference field"
    RefHelper->>JSONFieldToField: "reference helper field"
    JSONFieldToField->>JSONFieldsToFields: "field(s) created"
    JSONFieldsToFields->>Client: "vector<field>"
```

**Sources:** [src/field.cpp:107-459]()

### Validation Rules and Constraints

The validation process in `field::json_field_to_field()` enforces numerous constraints:

| Validation Check | Error Condition | Code Reference |
|------------------|-----------------|----------------|
| Field name | Empty name | [src/field.cpp:121-123]() |
| Wildcard constraints | `.*` field must be optional | [src/field.cpp:21-22]() |
| Vector field constraints | Cannot be faceted or sorted if `num_dim > 0` | [src/field.cpp:33-38]() |
| Reference field format | Must be `Collection.field` format | [src/field.cpp:403-424]() |
| Embedding requirements | Must be `float[]` type with valid config | [src/field.cpp:253-311]() |
| Token separators | Must be single character arrays | [src/field.cpp:426-436]()
| `store` property | Must be a boolean | [src/field.cpp:125-128]()
| `truncate_len` property | Must be an unsigned number | [src/field.cpp:161-162]()

**Sources:** [src/field.cpp:107-459](), [src/field.cpp:10-105](), [src/field.cpp:121-123](), [src/field.cpp:125-128](), [src/field.cpp:161-162]()

### Type Coercion and DIRTY_VALUES Handling

Document ingestion uses `validator_t::coerce_element` to handle type mismatches based on the `DIRTY_VALUES` policy:

Title: DIRTY_VALUES Policy Logic
```mermaid
graph TB
    subgraph "enum class DIRTY_VALUES"
        REJECT["REJECT = 1"]
        DROP["DROP = 2"]
        COERCE_OR_REJECT["COERCE_OR_REJECT = 3"]
        COERCE_OR_DROP["COERCE_OR_DROP = 4"]
    end

    subgraph "validator_t Coercion Methods"
        C_STR["coerce_string()"]
        C_INT32["coerce_int32_t()"]
        C_INT64["coerce_int64_t()"]
        C_FLT["coerce_float()"]
        C_BOOL["coerce_bool()"]
        C_GEO["coerce_geopoint()"]
    end

    subgraph "Behavior Examples"
        INT_TO_STRING["123 -> '123' (coercible)"]
        STR_TO_INT["'123' -> 123 (coercible)"]
        ARRAY_TO_SINGULAR["[1,2] -> Error (REJECT)"]
    end

    REJECT --> C_STR
    DROP --> C_STR
    COERCE_OR_REJECT --> INT_TO_STRING
    COERCE_OR_DROP --> STR_TO_INT
```

The `validator_t::coerce_element` function handles type coercion for individual fields within a document. It checks the field's defined type and attempts to convert the document's value if it doesn't match. For array types, it iterates through each element and applies coercion. If coercion fails or is not allowed by the `dirty_values` policy, an error is returned or the field is dropped.

Collections with auto-detection enabled default to `COERCE_OR_REJECT`, while manual schemas default to `REJECT`.

**Sources:** [src/validator.cpp:4-142](), [include/validator.h:22-54](), [test/collection_all_fields_test.cpp:75-89]()

## Dynamic Schema and Wildcard Fields

### Auto-Detection and Dynamic Fields

Typesense supports dynamic schema detection through `field_types::AUTO` and wildcard field patterns:

Title: Dynamic Field Detection Logic
```mermaid
graph TD
    subgraph "field::is_dynamic(name, type)"
        A[Is name a wildcard pattern (e.g., ".*")?] --> B{Is type "auto" or "string*"?}
        B -- Yes --> C[Field is dynamic]
        B -- No --> D[Field is not dynamic]
    end

    subgraph "Document Ingestion Flow"
        E[New field encountered in document] --> F{Does field match existing schema?}
        F -- Yes --> G[Use existing schema definition]
        F -- No --> H{Does field match a wildcard field definition?}
        H -- Yes --> I[Apply wildcard field definition]
        H -- No --> J{Is fallback_field_type "auto"?}
        J -- Yes --> K[Auto-detect type based on value]
        J -- No --> L[Apply fallback_field_type]
    end
```

The `field::is_dynamic()` function determines if a field definition represents a dynamic field, either through a wildcard name (e.g., `".*"`) or by specifying `field_types::AUTO` or `"string*"` as its type. During document ingestion, if a field doesn't explicitly exist in the schema, Typesense attempts to match it against dynamic field definitions or uses the collection's `fallback_field_type` to infer its type.

**Sources:** [src/field.cpp:21-22]()

### Type Auto-Detection Implementation

The `field::get_type()` and `field::get_single_type()` methods implement JSON type introspection during indexing:

| JSON Type | Detected field_types |
|-----------|---------------------|
| `is_string()` | `field_types::STRING` |
| `is_number_float()` | `field_types::FLOAT` |
| `is_number_integer()` | `field_types::INT64` |
| `is_boolean()` | `field_types::BOOL` |
| `is_object()` | `field_types::OBJECT` |

**Sources:** [src/field.cpp:339-384](), [test/collection_all_fields_test.cpp:42-67]()

## Nested Objects and Field Flattening

### Object Field Flattening Implementation

Typesense handles nested objects through `field::flatten_doc()`, which creates searchable flattened fields (e.g., `addr.city`) while preserving the original JSON structure for the document store.

Title: Document Flattening Pipeline
```mermaid
graph TD
    A[Input Document JSON] --> B{field::flatten_doc(doc, search_schema, ...)}
    B --> C{Iterate through document fields}
    C -- If field is OBJECT --> D[Call flatten_obj(current_path, obj_value, ...)]
    C -- If field is OBJECT_ARRAY --> E[Call flatten_array(current_path, array_value, ...)]
    D --> F[Recursively flatten nested objects]
    E --> G[Recursively flatten objects within array]
    F --> H[Add flattened key-value pairs to document]
    G --> H
    H --> I[Add original field name to ".flat" array]
    I --> J[Output Flattened Document JSON]

    subgraph "Example Transformation"
        INPUT_EX["{ 'user': { 'name': 'John', 'address': { 'city': 'NY' } } }"]
        OUTPUT_EX["{ 'user.name': 'John', 'user.address.city': 'NY', '.flat': ['user.name', 'user.address.city'], 'user': { ... } }"]
    end

    INPUT_EX --> B
    J --> OUTPUT_EX
```

The `field::flatten_doc()` function is responsible for taking a document and a schema, then generating flattened versions of nested object fields. It uses `tsl::htrie_map<char, field>` for efficient schema lookup. The process involves recursively traversing objects and arrays, constructing dot-separated field names (e.g., `locations.address.city`), and adding these flattened fields to the document. It also populates a special `".flat"` array with the names of the flattened fields.

**Sources:** [src/field.cpp:461-556](), [src/field.cpp:558-701](), [test/collection_nested_fields_test.cpp:47-102]()

### Nested Array Classification

The `nested_array` property tracks array context during flattening to differentiate between an array of objects and a singular object within an array.

| `nested_array` Value | Constant | Usage |
|-------------------|----------|-------|
| 0 | `false` | Regular field or singular object |
| 1 | `true` | Field inside object array |
| 2 | `field::VAL_UNKNOWN` | Unknown, resolved during document processing |

**Sources:** [include/field.h:134-140]()

## Specialized Field Types

### Vector Fields

Vector fields support similarity search with configurable HNSW parameters. They require `num_dim > 0` and are indexed as `float[]`.

Title: Vector Field Configuration
```mermaid
graph TD
    A[Vector Field Definition] --> B{Type: float[]}
    B --> C{num_dim: > 0 (dimensionality)}
    B --> D{vec_dist: ip | cosine (distance metric)}
    B --> E{hnsw_params: (optional) {M, ef_construction}}
    C & D & E --> F[Vector Indexing]

    subgraph "Validation Constraints"
        F --> G[Cannot be faceted]
        F --> H[Cannot be sortable]
    end
```

The `vector_distance_type_t` enum defines the supported distance metrics (`ip` for inner product, `cosine` for cosine similarity). The `field` struct includes `num_dim` for vector dimensionality, `vec_dist` for the distance metric, and `hnsw_params` for configuring the Hierarchical Navigable Small World (HNSW) index.

**Sources:** [include/field.h:91-98](), [include/field.h:136-138](), [src/field.cpp:315-342](), [test/collection_vector_search_test.cpp:76-89]()

### Cross-Collection Reference Fields

Reference fields create foreign key relationships. Typesense automatically creates a helper field (suffix `_sequence_id`) to store the internal `seq_id` of the referenced document.

Title: Reference Field Architecture
```mermaid
graph TD
    A[User Defines Reference Field] --> B{field.reference: "TargetCollection.target_field"}
    B --> C[is_async_reference: bool (for async backfill)]
    B --> D[cascade_delete: bool (for referential integrity)]

    C --> E[Typesense Internal Processing]
    D --> E

    E --> F[Create Helper Field]
    F --> G[Helper Field Name: original_field_name_sequence_id]
    G --> H[Helper Field Type: INT64 or INT64[]]
    H --> I[Store internal seq_id of referenced document]
```

The `field` struct contains `reference` to specify the target collection and field, `is_async_reference` for asynchronous backfilling of references, and `cascade_delete` to control deletion behavior. Typesense automatically manages the creation and population of the internal helper fields.

**Sources:** [include/field.h:85-86](), [include/field.h:142-150](), [src/field.cpp:449-457]()

## Schema Evolution and Field Management

### Schema Alterations

Collections support dynamic schema changes through `Collection::alter()`. This allows adding new fields or dropping existing ones without a full re-index of the collection.

| Operation | Implementation | Constraints |
|-----------|----------------|-------------|
| Add Field | Append to `search_schema` | Existing docs get default/null values |
| Drop Field | Mark field with `drop: true` | Field is removed from search index |
| Update Field | Partial schema change | Limited to non-breaking changes |

The `Collection::alter()` method processes a JSON payload of schema changes. It validates the new field definitions and updates the collection's internal schema. This allows for flexible schema evolution.

**Sources:** [test/collection_schema_change_test.cpp:38-124](), [src/field.cpp:130-134]()

### Text Processing Configuration

Fields can be configured with custom tokenization and stemming rules:
- `locale`: Determines the `icu::BreakIterator` and normalization logic.
- `symbols_to_index`: Characters treated as tokens instead of separators.
- `token_separators`: Custom characters that split tokens.
- `stem`: Enables language-specific stemming via `StemmerManager`.
- `stem_dictionary`: Specifies a custom stem dictionary.

These properties are part of the `field` struct and are used by the tokenizer and stemmer components during document indexing.

**Sources:** [include/field.h:152-155](), [include/field.h:158-159](), [src/field.cpp:81-86]()

---

# Page: Server Initialization and Distributed System

# Server Initialization and Distributed System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api_tests/tests/alias_async_reference_replay.test.ts](api_tests/tests/alias_async_reference_replay.test.ts)
- [bazel/braft/0002_ipv6.patch](bazel/braft/0002_ipv6.patch)
- [include/batched_indexer.h](include/batched_indexer.h)
- [include/cached_resource_stat.h](include/cached_resource_stat.h)
- [include/housekeeper.h](include/housekeeper.h)
- [include/http_data.h](include/http_data.h)
- [include/http_server.h](include/http_server.h)
- [include/raft_server.h](include/raft_server.h)
- [include/typesense_server_utils.h](include/typesense_server_utils.h)
- [src/batched_indexer.cpp](src/batched_indexer.cpp)
- [src/cached_resource_stat.cpp](src/cached_resource_stat.cpp)
- [src/housekeeper.cpp](src/housekeeper.cpp)
- [src/http_server.cpp](src/http_server.cpp)
- [src/raft_server.cpp](src/raft_server.cpp)
- [src/typesense_server_utils.cpp](src/typesense_server_utils.cpp)
- [test/batched_indexer_test.cpp](test/batched_indexer_test.cpp)
- [test/raft_server_test.cpp](test/raft_server_test.cpp)

</details>



This page details the internals of server startup, the distributed system design based on Raft consensus, and cluster management in Typesense. It describes the `run_server` entry point, the HTTP server routing setup, the Raft log replication and snapshot mechanisms, and follower synchronization for high availability and data consistency.

## 1. Server Startup Process

The Typesense server is initialized by the `run_server()` function in `src/typesense_server_utils.cpp`. This function coordinates the setup of all major components including data stores, thread pools, managers (collection, stopwords, rate limiting, embedding), the HTTP server, and the distributed replication state (`ReplicationState`) which encapsulates Raft logic.

### Startup Flow

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Utils as "typesense_server_utils.cpp"
    participant Config as "Config"
    participant Store as "Store (RocksDB)"
    participant Managers as "Component Managers"
    participant Raft as "ReplicationState (Raft)"
    participant Server as "HttpServer"

    Main->>Utils: run_server(config, version, routes)
    Utils->>Config: Validate data directories
    Utils->>Store: Initialize main Store ("db/")
    Utils->>Store: Initialize meta Store ("meta/")
    Utils->>Store: Initialize analytics Store ("analytics/db/")
    Utils->>Managers: Init CollectionManager, StopwordsManager, RateLimitManager, EmbedderManager
    Utils->>Server: Create HttpServer with ThreadPool
    Utils->>Raft: Create ReplicationState

    Note over Utils: Spawn raft_thread to execute Raft node
    Utils->>Raft: start()
    Raft->>Raft: Initialize braft::Node and load or create snapshot
    Raft->>Managers: init_db (load collections into memory)

    Note over Utils: Start API HTTP server loop
    Utils->>Server: run(&replication_state)
    Server->>Server: Accept HTTP requests and dispatch
```

Sources: [src/typesense_server_utils.cpp:470-756](), [src/raft_server.cpp:35-151](), [src/http_server.cpp:17-64]()

## 2. Configuration and Command Line Options

Initialization options are registered by `init_cmdline_options()` in `src/typesense_server_utils.cpp`. This provides configurability over:

| Category          | Options                                   | Description                          |
|-------------------|-------------------------------------------|------------------------------------|
| Data Storage      | `--data-dir`, `--analytics-dir`           | Paths for document and analytics data storage [src/typesense_server_utils.cpp:84-88]() |
| API Server        | `--api-address`, `--api-port`, `--ssl-certificate`, `--ssl-certificate-key` | HTTP(S) server binding and SSL certificates [src/typesense_server_utils.cpp:93-104]() |
| Distributed Setup | `--nodes`, `--peering-address`, `--peering-port` | Cluster node discovery and internal peering ports [src/typesense_server_utils.cpp:96-99]() |
| Performance       | `--thread-pool-size`, `--max-memory-ratio` | Thread count, memory usage limits [src/typesense_server_utils.cpp:108-118]() |
| Health & Safety   | `--healthy-read-lag`, `--healthy-write-lag` | Thresholds for lag for rejecting stale reads/writes [src/typesense_server_utils.cpp:111-114]() |

These parameters govern startup server behavior including networking, resource constraints, and distributed clustering.

Sources: [src/typesense_server_utils.cpp:81-142]()

## 3. Core Component Initialization

On startup, the system components are initialized in a defined order to guarantee dependencies are resolved.

- `HttpServer` is created with configured listen address, port, SSL certificates, and manages HTTP connection handling using H2O library with support for SSL refresh and metrics refresh timers [src/http_server.cpp:18-48]().
- The `BatchedIndexer` manages application of Raft-committed logs to the document collections in a parallelized manner to maximize concurrency yet ensure data consistency [src/batched_indexer.cpp:8-16]().
- Management components including `CollectionManager`, `StopwordsManager`, and `RateLimitManager` are loaded and initialized in sequence.
- The `ReplicationState` creates and manages the Raft node responsible for log replication and cluster consensus [src/raft_server.cpp:103-150]().

### Component Initialization Dependency Graph

```mermaid
graph TD
    Config["Config validation"] --> Logging["init_root_logger()"]
    Logging --> ThreadPools["ThreadPool creation"]
    ThreadPools --> Stores["Store initialization<br>(primary, meta, analytics)"]
    Stores --> HttpClient["HttpClient::init()"]
    HttpClient --> HttpServer["HttpServer creation"]
    HttpServer --> BatchedIndexer["BatchedIndexer creation"]
    BatchedIndexer --> CollectionManager["CollectionManager::init()"]
    CollectionManager --> StopwordsManager["StopwordsManager::init()"]
    StopwordsManager --> RateLimitManager["RateLimitManager::init()"]
    RateLimitManager --> ReplicationState["ReplicationState creation"]
    ReplicationState --> RaftThread["Spawn raft_thread running braft::Node"]
    RaftThread --> APIServer["HttpServer::run() - start accepting requests"]
```

Sources: [src/typesense_server_utils.cpp:542-722](), [src/http_server.cpp:18-48](), [src/batched_indexer.cpp:9-16]()

## 4. HTTP Server and Routing

The `HttpServer` class encapsulates the HTTP listener, routing infrastructure, SSL setup/refresh, and request dispatch.

- It uses the `h2o` HTTP server library to handle TCP socket listening, SSL, and HTTP/1.x and HTTP/2 protocols [include/http_server.h:118-212]().
- Routes are registered with associated handlers. The catch-all handler `catch_all_handler()` is registered at root `/` to dispatch incoming API requests.
- SSL certificates can be reloaded at runtime on a timer to support live renewal without restarting the server [src/http_server.cpp:81-115]().
- Metrics are refreshed on a timed interval to update application metrics and access logs [src/http_server.cpp:65-79]().
- The server runs an event loop until shutdown and exposes methods to cleanly stop accepting requests [src/http_server.cpp:50-63](), [src/http_server.cpp:129-185]().

Sources: [src/http_server.cpp:1-185](), [include/http_server.h:118-212]()

## 5. Distributed Cluster via Raft Consensus

Typesense achieves high availability and consistency via a Raft-based distributed cluster using the `braft` library abstraction.

### 5.1 The ReplicationState (Raft State Machine)

The `ReplicationState` class inherits `braft::StateMachine` and is the core state machine implementation managing the Raft replication of all state-changing requests [include/raft_server.h:103-213]().

It is responsible for:

- Starting and managing the `braft::Node` which coordinates Raft log replication and leader election [src/raft_server.cpp:35-151]().

- Applying committed log entries representing write requests via the `on_apply()` callback [src/raft_server.cpp:507-540](), which forwards the request for indexing via the `BatchedIndexer`.

- Handling snapshot save/load requests (`on_snapshot_save()`, `on_snapshot_load()`) to enable faster follower synchronization and persistent recovery [src/raft_server.cpp:594-657](), [src/raft_server.cpp:701-737]().

- Triggering leadership state callbacks on leader start/stop events (`on_leader_start()`, `on_leader_stop()`) to manage cluster leadership behavior [src/raft_server.cpp:790-835]().

- Writing requests into Raft log with consensus guarantees via the `write()` method. Followers forward write requests to the leader via HTTP proxy before Raft replication [src/raft_server.cpp:292-350]().

### 5.2 Raft Write Request Flow

1. Incoming write request is received by HTTP server. If node is follower, it forwards the request to leader using the HTTP client forwarder.

2. Leader appends request to Raft log using `ReplicationState::write()`.

3. Once log entry is committed, `on_apply()` callback is triggered.

4. `on_apply()` enqueues the committed request for actual index updating asynchronously via `BatchedIndexer` to avoid blocking Raft threads.

### Raft and BatchedIndexer Interaction

```mermaid
sequenceDiagram
    participant API as "HttpServer"
    participant Raft as "ReplicationState (Raft)"
    participant Indexer as "BatchedIndexer"
    participant Store as "Store (RocksDB)"

    API->>Raft: write(request)
    Note right of Raft: If follower, forward to leader via HttpClient
    Raft->>Raft: Append to Raft log
    Raft->>Raft: Commit entry
    Raft->>Indexer: enqueue(request)
    Indexer->>Store: Apply changes to collections
```

Sources: [src/raft_server.cpp:292-400](), [src/raft_server.cpp:507-543](), [src/batched_indexer.cpp:48-135]()

## 6. Cluster Membership and Node Discovery

The cluster node configuration is handled by `ReplicationState::start()`, which initializes the `braft::Node` with the cluster nodes string.

- Hostname resolution for nodes is performed via `hostname2ipstr()` to allow cluster configurations with hostnames or IPv6 addresses [src/raft_server.cpp:154-210]().

- `to_nodes_config()` builds the Raft cluster node configuration string from the peering endpoint, API port, and nodes file [src/raft_server.cpp:149-160]().

### IPv6 and Dual Stack Support

The `HttpServer::create_listener()` function binds to the configured API listen address and supports both IPv4 and IPv6, including the dual-stack socket mode to accept connections on both address families seamlessly [src/http_server.cpp:128-184]().

### Node Configuration Flow

```mermaid
graph LR
    NodesFile["--nodes config (comma-separated nodes)"] --> Resolution["hostname2ipstr() resolves hostnames"]
    Resolution --> ConfigBuild["to_nodes_config() composes Raft nodes string"]
    ConfigBuild --> RaftInit["braft::Node::init() initializes Raft node"]
```

Sources: [src/raft_server.cpp:149-210](), [src/http_server.cpp:128-184]()

## 7. Snapshot Mechanism for State Persistence

### Purpose

Snapshots prevent indefinite growth of the Raft log, accelerate follower replay, and enable cluster recovery from failures.

### Snapshot Save Flow (`on_snapshot_save()`)

- Invoked periodically or on demand.

- Pauses the `BatchedIndexer` to ensure a consistent state.

- Creates a RocksDB checkpoint of the current store.

- Persists metadata and batched indexer state to snapshot files.

- Responses are asynchronously reported through the snapshot closure for success/failure [src/raft_server.cpp:594-657]().

### Snapshot Load Flow (`on_snapshot_load()`)

- Clears existing store data and loads RocksDB store from snapshot disk files.

- Restores batched indexer state from snapshot.

- Calls `init_db()` to reload the collection metadata into memory.

- Potentially blocks readiness during snapshot load to avoid serving stale or inconsistent reads [src/raft_server.cpp:701-737]().

### Snapshot Directory Structure

```
<raft_dir>/
  |- log/
  |- meta/
  |- snapshot/
      |- <timestamp>/
          |- db_snapshot/         (RocksDB checkpoint files)
          |- analytics_db_snapshot/
          |- bi_state.json        (BatchedIndexer serialized state)
          |- meta_snapshot.json
```

Sources: [src/raft_server.cpp:594-657](), [src/raft_server.cpp:701-737](), [src/batched_indexer.cpp:138-141]()

## 8. Inter-node Communication and HTTP Client Proxying

Typesense nodes communicate internally via HTTP clients:

- The follower nodes forward write requests to the leader node's API port through synchronous HTTP POST calls.

- Streaming responses and Server-Sent Events are supported to facilitate long-polling or streaming data between nodes [src/http_client.cpp:19-121]().

- TLS connections use CA certificates for secure communication, automatically handled by the HTTP client [src/http_client.cpp:181-205]().

Sources: [src/http_client.cpp](), [include/http_client.h]()

---

This detailed analysis of the server initialization and distributed architecture highlights Typesense's approach to combined low-latency HTTP serving with strongly-consistent, Raft-backed cluster state replication. The modular separation of HTTP handling, Raft replication, snapshot management, and indexing provides a robust and scalable foundation for the Typesense distributed search engine.

# Mermaid Diagrams associating system concepts to code entities

```mermaid
graph TB
    subgraph ServerInitialization
        A["run_server() <br>src/typesense_server_utils.cpp"] --> B["HttpServer <br>src/http_server.cpp"]
        A --> C["ReplicationState <br>src/raft_server.cpp"]
        B --> D["ThreadPool <br>src/threadpool.cpp"]
        C --> E["braft::Node <br>braft library"]
        C --> F["BatchedIndexer <br>src/batched_indexer.cpp"]
    end

    style A fill:none,stroke-width:1px
    style B fill:none,stroke-width:1px
    style C fill:none,stroke-width:1px
    style D fill:none,stroke-width:1px
    style E fill:none,stroke-width:1px
    style F fill:none,stroke-width:1px
```

```mermaid
graph TB
    subgraph RaftDistributedSystem
        R1["ReplicationState <br>src/raft_server.cpp"]
        R2["BatchedIndexer <br>src/batched_indexer.cpp"]
        R3["Store (RocksDB) <br>src/store.cpp"]
        R4["HttpServer <br>src/http_server.cpp"]
        R5["HttpClient (for forwarding)"]
        
        R1 -- "writes requests to Raft log" --> R2
        R1 -- "loads snapshots" --> R3
        R4 -- "forwards write requests if follower" --> R5
        R5 -- "calls leader API" --> R4
        R1 -- "coordinates Raft Consensus" --> R4
    end

    style R1 fill:none,stroke-width:1px
    style R2 fill:none,stroke-width:1px
    style R3 fill:none,stroke-width:1px
    style R4 fill:none,stroke-width:1px
    style R5 fill:none,stroke-width:1px
```

---

## Sources

- [src/typesense_server_utils.cpp:470-756]()
- [src/raft_server.cpp:1-151]()
- [src/raft_server.cpp:292-385]()
- [src/raft_server.cpp:507-543]()
- [src/raft_server.cpp:594-657]()
- [src/raft_server.cpp:701-737]()
- [src/http_server.cpp:1-185]()
- [include/http_server.h:118-212]()
- [src/batched_indexer.cpp:8-156]()
- [test/raft_server_test.cpp:28-124]()

---

# Page: API and Request Handling

# API and Request Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/core_api.h](include/core_api.h)
- [include/core_api_utils.h](include/core_api_utils.h)
- [include/http_client.h](include/http_client.h)
- [include/http_proxy.h](include/http_proxy.h)
- [src/core_api.cpp](src/core_api.cpp)
- [src/core_api_utils.cpp](src/core_api_utils.cpp)
- [src/http_client.cpp](src/http_client.cpp)
- [src/http_proxy.cpp](src/http_proxy.cpp)
- [src/main/typesense_server.cpp](src/main/typesense_server.cpp)
- [test/core_api_utils_test.cpp](test/core_api_utils_test.cpp)

</details>



This page covers Typesense's HTTP API infrastructure, including the HTTP server implementation, request routing, authentication, and API endpoint handling. The system is built on the H2O HTTP library and provides a comprehensive REST API for all search engine operations.

For information about the actual search functionality exposed via these APIs, see [Search and Query Features](#4). For details on the collection and schema management behind the APIs, see [Collection and Index System](#2.1).

## HTTP Server Architecture

Typesense uses the H2O HTTP library to implement a high-performance HTTP/1.1 and HTTP/2 server. The `HttpServer` class serves as the main orchestrator for all HTTP operations.

### HTTP Server Architecture
```mermaid
graph TB
    subgraph "HTTP Server Layer"
        HttpServer["HttpServer"]
        h2o_context["h2o_context_t"]
        h2o_config["h2o_globalconf_t"]
        h2o_accept["h2o_accept_ctx_t"]
        message_dispatcher["http_message_dispatcher"]
    end
    
    subgraph "Route Management"
        route_hash_to_path["route_hash_to_path"]
        route_path_struct["route_path"]
        catch_all_handler["catch_all_handler"]
    end
    
    subgraph "Request Processing"
        http_req["http_req"]
        http_res["http_res"]
        h2o_custom_generator["h2o_custom_generator_t"]
    end
    
    subgraph "API Handlers"
        core_api["core_api.cpp handlers"]
        get_search["get_search"]
        post_multi_search["post_multi_search"]
        post_create_collection["post_create_collection"]
    end
    
    HttpServer --> h2o_context
    HttpServer --> h2o_config
    HttpServer --> h2o_accept
    HttpServer --> message_dispatcher
    HttpServer --> route_hash_to_path
    
    route_hash_to_path --> route_path_struct
    route_path_struct --> catch_all_handler
    
    catch_all_handler --> http_req
    catch_all_handler --> http_res
    catch_all_handler --> h2o_custom_generator
    
    h2o_custom_generator --> core_api
    core_api --> get_search
    core_api --> post_multi_search
    core_api --> post_create_collection
```

The `HttpServer` class manages the H2O event loop and handles incoming connections. It maintains SSL contexts for HTTPS support and manages request routing through a hash-based lookup system.

**Sources:** [include/http_server.h:118-164](), [src/core_api.cpp:138-149]()

## Route Definition and Registration

Routes are defined in the `master_server_routes()` function and registered with the HTTP server during initialization. Each route maps to a specific handler function in the core API.

### Route Registration Process
```mermaid
graph LR
    master_server_routes["master_server_routes()"] --> HttpServer_get["server->get()"]
    master_server_routes --> HttpServer_post["server->post()"]
    master_server_routes --> HttpServer_del["server->del()"]
    
    HttpServer_get --> route_path["route_path struct"]
    HttpServer_post --> route_path
    HttpServer_del --> route_path
    
    route_path --> route_hash["route_hash()"]
    route_path --> handler_func["handler function"]
    
    route_hash --> route_hash_to_path_map["route_hash_to_path_map"]
    handler_func --> get_search
    handler_func --> post_multi_search
    handler_func --> post_create_collection
```

Key route examples include:
- `/collections/:collection/documents/search` → `get_search` [src/main/typesense_server.cpp:25-25]()
- `/multi_search` → `post_multi_search` [src/main/typesense_server.cpp:26-26]()
- `/collections/:collection/documents` → `post_add_document` [src/main/typesense_server.cpp:30-30]()
- `/collections` → `post_create_collection` [src/main/typesense_server.cpp:42-42]()

**Sources:** [src/main/typesense_server.cpp:22-151](), [include/core_api.h:14-159]()

## Request and Response Data Structures

The HTTP layer uses specialized data structures to manage request and response state throughout the processing lifecycle.

### Core HTTP Data Structures
```mermaid
graph TB
    subgraph "Request Structure"
        http_req["http_req"]
        h2o_req_t["h2o_req_t* _req"]
        params["params map"]
        embedded_params["embedded_params_vec"]
        body["body string"]
        api_auth_key["api_auth_key"]
    end
    
    subgraph "Response Structure"  
        http_res["http_res"]
        status_code["status_code"]
        content_type["content_type_header"]
        res_body["body"]
        generator["generator atomic"]
    end
    
    subgraph "Route Structure"
        route_path["route_path"]
        http_method["http_method"]
        path_parts["path_parts vector"]
        handler_ptr["handler function pointer"]
        async_req["async_req bool"]
        action["action string"]
    end
    
    http_req --> h2o_req_t
    http_req --> params
    http_req --> embedded_params
    http_req --> body
    http_req --> api_auth_key
    
    http_res --> status_code
    http_res --> content_type
    http_res --> res_body
    http_res --> generator
    
    route_path --> http_method
    route_path --> path_parts
    route_path --> handler_ptr
    route_path --> async_req
    route_path --> action
```

The `http_req` structure encapsulates all request data including parsed parameters, authentication keys, and request body. The `http_res` structure manages response state and supports both synchronous and asynchronous response streaming via `stream_response` [src/core_api.cpp:163-174]().

**Sources:** [include/core_api.h:7-10](), [src/core_api.cpp:56-67](), [src/core_api.cpp:163-174]()

## Authentication System

Authentication is handled through the `handle_authentication()` function which validates API keys against the configured `AuthManager`.

For details, see [Authentication and API Keys](#3.1).

The system supports standard API keys and scoped API keys. The `AuthManager` handles the validation of actions against specific collections [src/auth_manager.cpp:174-209]().

**Sources:** [src/core_api.cpp:92-161](), [src/auth_manager.cpp:174-209](), [include/auth_manager.h:99-164]()

## Request Processing Lifecycle

The request processing lifecycle involves initial HTTP parsing, authentication, and delegation to handlers in `core_api.cpp`.

### Request Processing Flow
```mermaid
sequenceDiagram
    participant Client
    participant HttpServer
    participant authentication["handle_authentication"]
    participant route_handler["API Handler"]
    
    Client->>HttpServer: "HTTP Request"
    HttpServer->>authentication: "handle_authentication()"
    
    alt Authentication Success
        authentication-->>HttpServer: "true"
        HttpServer->>route_handler: "Handler Function (e.g., get_search)"
        route_handler-->>HttpServer: "Response Status/Body"
        HttpServer->>Client: "HTTP Response"
    else Authentication Failure
        authentication-->>HttpServer: "false"
        HttpServer->>Client: "401 Unauthorized"
    end
```

Requests can be deferred using `defer_processing()` to avoid blocking the main event loop for intensive operations [src/core_api.cpp:176-180]().

**Sources:** [src/core_api.cpp:92-161](), [src/core_api.cpp:176-180]()

## Response Caching

Typesense implements an LRU cache for search responses. The `res_cache` in `core_api.cpp` stores `cached_res_t` objects keyed by a hash of the request [src/core_api.cpp:36-36]().

- **Initialization:** `init_api()` sets the cache capacity [src/core_api.cpp:70-72]().
- **Logic:** `use_response_cache()` determines if a request should be cached based on the `use_cache` parameter, explicitly disabling it for conversational searches [src/core_api.cpp:74-85]().

**Sources:** [src/core_api.cpp:36-36](), [src/core_api.cpp:70-85]()

## Conversational Search and RAG

Typesense supports conversational search pipelines that integrate with LLMs for Retrieval-Augmented Generation (RAG). This includes managing conversation history and streaming responses via Server-Sent Events (SSE).

For details, see [Conversational Search and RAG](#3.2).

The `ConversationModel` and `ConversationModelManager` handle LLM interactions (OpenAI, Cloudflare, etc.) and model configuration lifecycle [src/conversation_model.cpp:192-213](), [src/conversation_model_manager.cpp:15-45]().

**Sources:** [src/core_api.cpp:22-24](), [src/main/typesense_server.cpp:123-127]()

## API Endpoint Categories

The core API is organized into several functional categories:

| Category | Handler Functions |
|----------|-------------------|
| **Collections** | `get_collections`, `post_create_collection`, `patch_update_collection`, `del_drop_collection` |
| **Documents** | `get_search`, `post_multi_search`, `post_add_document`, `post_import_documents` |
| **Aliases** | `get_alias`, `put_upsert_alias`, `del_alias` |
| **Keys** | `get_keys`, `post_create_key`, `patch_key`, `del_key` |
| **Conversations** | `post_conversation_model`, `get_conversation_models` |
| **Operations** | `post_snapshot`, `post_clear_cache`, `post_compact_db` |

**Sources:** [include/core_api.h:14-159](), [src/main/typesense_server.cpp:22-151]()

## Asynchronous Utilities

`core_api_utils.cpp` provides helper functions for stateful operations that span multiple batches:
- `stateful_remove_docs`: Handles bulk deletion of documents in batches [src/core_api_utils.cpp:5-68]().
- `stateful_export_docs`: Manages document export with filtering and field pruning [src/core_api_utils.cpp:70-118]().

**Sources:** [src/core_api_utils.cpp:5-118](), [test/core_api_utils_test.cpp:78-212]()

---

# Page: Authentication and API Keys

# Authentication and API Keys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/auth_manager.h](include/auth_manager.h)
- [include/ratelimit_manager.h](include/ratelimit_manager.h)
- [include/stopwords_manager.h](include/stopwords_manager.h)
- [src/auth_manager.cpp](src/auth_manager.cpp)
- [src/http_data.cpp](src/http_data.cpp)
- [src/ratelimit_manager.cpp](src/ratelimit_manager.cpp)
- [src/stopwords_manager.cpp](src/stopwords_manager.cpp)
- [test/auth_manager_test.cpp](test/auth_manager_test.cpp)
- [test/ratelimit_test.cpp](test/ratelimit_test.cpp)
- [test/stopwords_manager_test.cpp](test/stopwords_manager_test.cpp)

</details>



The authentication system in Typesense is managed by the `AuthManager` class, which handles the lifecycle of API keys, validation of requests against specific actions and collections, and the enforcement of scoped (embedded) security parameters.

## Core Authentication Flow

Typesense uses a multi-tiered authentication approach. Every request must provide an API key, typically via the `X-TYPESENSE-API-KEY` header. The system validates this key against three possible categories:
1.  **Bootstrap Key**: A master key provided at server startup for administrative tasks.
2.  **Stored API Keys**: Keys persisted in the underlying `Store` (RocksDB) with specific permissions.
3.  **Scoped API Keys**: HMAC-signed keys that embed search parameters (e.g., filters) directly into the key itself.

### Authentication Process Diagram

The following diagram illustrates how `AuthManager::authenticate` resolves a request's identity and permissions.

**Authentication Sequence**
```mermaid
sequenceDiagram
    participant C as Client
    participant H as HTTP Server (core_api)
    participant AM as AuthManager
    participant S as Store (RocksDB)

    C->>H: Request with API Key
    H->>AM: authenticate(action, collection_keys, params)
    
    alt is Bootstrap Key
        AM-->>H: Return true
    else is Stored Key
        AM->>AM: Look up in api_keys (htrie_map)
        AM->>AM: auth_against_key()
        AM-->>H: Return result
    else is Scoped Key
        AM->>AM: authenticate_parse_params()
        AM->>AM: Verify HMAC signature
        AM->>AM: Extract embedded_params
        AM-->>H: Return true + updated params
    end
    H->>C: 401 Unauthorized (if failed)
```
Sources: [src/auth_manager.cpp:174-207](), [include/auth_manager.h:152-155]()

## API Key Management

API keys are represented by the `api_key_t` struct. This structure defines the granular permissions associated with a key.

### Key Attributes
| Attribute | Description |
| :--- | :--- |
| `id` | Unique numeric identifier. |
| `value` | The actual secret string used for authentication. |
| `actions` | List of allowed operations (e.g., `documents:search`, `collections:create`). |
| `collections` | List of collections the key can access (supports `*` wildcard). |
| `expires_at` | Unix timestamp for key expiration. |

### Persistence and Initialization
During `AuthManager::init`, the system scans the `Store` for keys prefixed with `$KP` and loads them into an in-memory `tsl::htrie_map` for O(1) lookups during request handling. The `next_api_key_id` is also loaded or initialized to manage unique IDs for new keys [src/auth_manager.cpp:17-28]().

The `AuthManager` provides methods for managing API keys:
*   `list_keys()`: Retrieves all stored API keys [src/auth_manager.cpp:50-70]().
*   `get_key(uint32_t id, bool truncate_value)`: Fetches a specific API key by its ID. The `truncate_value` parameter controls whether the full key value is returned or just a prefix [src/auth_manager.cpp:72-97]().
*   `create_key(api_key_t& api_key)`: Generates a new API key, assigns it a unique ID using `get_next_api_key_id()` [src/auth_manager.cpp:107](), and stores it. It prevents conflicts with existing keys or the bootstrap key [src/auth_manager.cpp:99-119]().
*   `remove_key(uint32_t id)`: Deletes an API key by its ID from both the in-memory map and the `Store` [src/auth_manager.cpp:121-139]().
*   `update_key(uint32_t id, api_key_t&& api_key)`: Modifies an existing API key. Note that the key's `value` cannot be updated [src/auth_manager.cpp:141-167]().

Sources: [include/auth_manager.h:13-20](), [src/auth_manager.cpp:9-45]()

## Scoped API Keys and Parameter Embedding

Scoped API Keys allow developers to generate short-lived keys that enforce specific search parameters (like `filter_by`) which cannot be overridden by the client.

### Validation Logic
When `AuthManager::authenticate` encounters a key not present in its memory, it calls `authenticate_parse_params`. This function:
1.  Decodes the scoped key.
2.  Identifies the "parent" API key used to generate the scope.
3.  Validates the HMAC signature of the embedded parameters using the parent key as the secret.
4.  Merges the embedded parameters into the request's `params` map, ensuring they take precedence.

Sources: [src/auth_manager.cpp:202-207](), [include/auth_manager.h:123-124]()

## Rate Limiting and Access Control

The `RateLimitManager` works alongside `AuthManager` to prevent abuse. It supports blocking or throttling based on IP addresses or specific API keys.

### Rate Limit Rules
Rules are defined via `rate_limit_rule_t` and can perform three actions:
*   `allow`: Explicitly permit the request (highest priority).
*   `block`: Permanently or temporarily reject the request.
*   `throttle`: Limit the number of requests per minute/hour.

### Rate Limiting Logic
The system tracks request counts using a `request_counter_t` structure, which maintains rolling windows for minutes and hours. If a threshold is exceeded, the `RateLimitManager` can automatically "ban" an entity for a specified duration.

The `RateLimitManager::is_rate_limited` function [src/ratelimit_manager.cpp:19-139]() is the core of the rate limiting logic. It:
1.  Collects all relevant `rate_limit_rule_t` objects based on the API key and IP address.
2.  Sorts rules by priority.
3.  Applies the highest priority rule:
    *   If `block`, the request is immediately denied.
    *   If `allow`, the request is immediately permitted.
    *   If `throttle`, it checks `request_counter_t` for minute and hour thresholds. If exceeded, the request is denied. It also handles auto-banning if configured.
4.  Updates the `request_counter_t` for the entities involved.

**Rate Limit Entity Space**
```mermaid
graph TD
    subgraph "Code Entity Space"
        RLM["RateLimitManager"]
        RL_RULE_T["rate_limit_rule_t"]
        REQ_COUNTER_T["request_counter_t"]
        RL_STATUS_T["rate_limit_status_t"]
        RL_ENTITY_T["rate_limit_entity_t"]
        RL_ACTION_E["RateLimitAction (enum)"]
        RL_ENTITY_TYPE_E["RateLimitedEntityType (enum)"]
    end

    subgraph "Logic Flow"
        REQ["Incoming Request"] -->|API Key, IP| RLM
        RLM -->|`is_rate_limited` [src/ratelimit_manager.cpp:19-139]()| RLM_INTERNAL
        RLM_INTERNAL -->|Retrieve matching| RL_RULE_T
        RL_RULE_T -->|Defines `action` [include/ratelimit_manager.h:62]()| RL_ACTION_E
        RL_RULE_T -->|Defines `entities` [include/ratelimit_manager.h:63]()| RL_ENTITY_T
        RL_ENTITY_T -->|Specifies `entity_type` [include/ratelimit_manager.h:50]()| RL_ENTITY_TYPE_E
        RLM_INTERNAL -->|If `throttle`, update/check| REQ_COUNTER_T
        REQ_COUNTER_T -->|Tracks `current_requests_count_minute`, `current_requests_count_hour` [include/ratelimit_manager.h:76-77]()| RLM_INTERNAL
        RLM_INTERNAL -->|If threshold exceeded, potentially create| RL_STATUS_T
        RL_STATUS_T -->|Represents a temporary ban (`throttling_to`) [include/ratelimit_manager.h:106]()| RLM_INTERNAL
        RLM_INTERNAL -->> REQ: Allow / Block
```
Sources: [include/ratelimit_manager.h:19-29](), [include/ratelimit_manager.h:75-83](), [src/ratelimit_manager.cpp:19-53]()

## Housekeeping and Expiration

`AuthManager` performs periodic maintenance via `do_housekeeping()`. This involves:
1.  Iterating through the `api_keys` map.
2.  Checking the `expires_at` timestamp against the current system time.
3.  Removing keys that have expired if they are marked for `autodelete`.

Sources: [src/auth_manager.cpp:555](), [include/auth_manager.h:161]()

## Stopwords Management
While not strictly authentication, the `StopwordsManager` is initialized alongside auth components. It manages global or locale-specific stopword lists stored under the `$SW` prefix. These are used during the tokenization phase of search to filter out common words.

The `StopwordsManager` [include/stopwords_manager.h:31]() is a singleton class [include/stopwords_manager.h:49-52]() that manages stopword configurations. It initializes by taking a `Store` pointer [src/stopwords_manager.cpp:4-6]() and provides methods to:
*   `get_stopwords()`: Returns all loaded stopword configurations [src/stopwords_manager.cpp:8-11]().
*   `get_stopword(const std::string& stopword_name, stopword_struct_t& stopwords_struct)`: Retrieves a specific stopword configuration by name [src/stopwords_manager.cpp:13-23]().
*   `upsert_stopword(const std::string& stopword_name, const nlohmann::json& stopwords_json, bool write_to_store)`: Creates or updates a stopword list. It validates the input JSON and tokenizes the stopwords before storing them in an in-memory hash map and optionally in the `Store` [src/stopwords_manager.cpp:25-74]().
*   `delete_stopword(const std::string& stopword_name)`: Removes a stopword list [src/stopwords_manager.cpp:80-95]().
*   `stopword_exists(const std::string &stopword)`: Checks if a stopword list exists [src/stopwords_manager.cpp:102-106]().

Sources: [src/stopwords_manager.cpp:4-6](), [include/stopwords_manager.h:47-54]()

---

# Page: Conversational Search and RAG

# Conversational Search and RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/conversation_manager.h](include/conversation_manager.h)
- [include/conversation_model.h](include/conversation_model.h)
- [include/conversation_model_manager.h](include/conversation_model_manager.h)
- [include/natural_language_search_model.h](include/natural_language_search_model.h)
- [include/natural_language_search_model_manager.h](include/natural_language_search_model_manager.h)
- [src/conversation_manager.cpp](src/conversation_manager.cpp)
- [src/conversation_model.cpp](src/conversation_model.cpp)
- [src/conversation_model_manager.cpp](src/conversation_model_manager.cpp)
- [src/natural_language_search_model.cpp](src/natural_language_search_model.cpp)
- [src/natural_language_search_model_manager.cpp](src/natural_language_search_model_manager.cpp)
- [test/conversation_test.cpp](test/conversation_test.cpp)
- [test/natural_language_search_model_manager_test.cpp](test/natural_language_search_model_manager_test.cpp)
- [test/natural_language_search_model_test.cpp](test/natural_language_search_model_test.cpp)

</details>



Typesense provides a built-in pipeline for Conversational Search and Retrieval-Augmented Generation (RAG). This system integrates with Large Language Models (LLMs) to transform natural language queries into structured search parameters, manage conversation history for multi-turn interactions, and stream real-time answers using Server-Sent Events (SSE).

## 1. Conversational Search Pipeline

The conversational search flow follows a multi-step process that bridges natural language input with the Typesense indexing engine.

### Implementation Flow
1.  **Question Refinement**: If a `conversation_id` is provided, the system retrieves the history and uses an LLM to rewrite the follow-up question into a "standalone question" [include/conversation_model.h:63-65]().
2.  **Context Retrieval**: Typesense performs a standard search using the standalone question to retrieve relevant document snippets (context).
3.  **RAG Execution**: The retrieved context, conversation history, and the user's question are sent to the LLM to generate a final answer [include/conversation_model.h:32-35]().
4.  **History Persistence**: Both the user question and the assistant's generated answer are stored in a specialized "history collection" [src/conversation_manager.cpp:48-54]().

### Data Flow Diagram
The following diagram illustrates the interaction between the API layer and the management classes.

**Conversational Search Component Interaction**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Query"]
        LLM["External LLM (OpenAI/Gemini/etc)"]
    end

    subgraph "Code Entity Space"
        API["core_api.h / handle_search_request"]
        CM["ConversationManager"]
        CMM["ConversationModelManager"]
        Model["ConversationModel / OpenAIConversationModel"]
        HistColl["Collection (History)"]
    end

    User --> API
    API --> CMM
    CMM -- "Get Config" --> Model
    API --> CM
    CM -- "Fetch History" --> HistColl
    CM -- "Rewrite/Answer" --> Model
    Model -- "HTTP Request" --> LLM
    LLM -- "Response" --> Model
    Model -- "Store Interaction" --> CM
    CM --> HistColl
```
Sources: [src/conversation_manager.cpp:8-30](), [include/conversation_model.h:32-35](), [include/conversation_model.h:23-48]()

## 2. Conversation Model Management

The `ConversationModelManager` handles the lifecycle of LLM configurations. Models are stored in the internal `Store` (RocksDB) and cached in memory [src/conversation_model_manager.cpp:34-42]().

### Key Entities
*   **`ConversationModelManager`**: Managers CRUD operations for LLM configurations. It initializes models from the store using the prefix `$CVMP_` [src/conversation_model_manager.cpp:170-172]().
*   **`ConversationModel`**: An abstract base class defining the interface for LLM providers [include/conversation_model.h:23-48]().
*   **Provider Implementations**: Specialized classes like `OpenAIConversationModel`, `CFConversationModel` (Cloudflare), and `GeminiConversationModel` handle provider-specific API formats [include/conversation_model.h:50-108]().

### History Collections
Every conversation model is associated with a `history_collection`. If not specified, Typesense creates a default collection named `ts_conversation_history_<model_id>` [src/conversation_model_manager.cpp:174-176](). This collection uses a fixed schema:
| Field | Type | Role |
| :--- | :--- | :--- |
| `conversation_id` | `string` | Groups messages in a thread |
| `role` | `string` | `user` or `assistant` |
| `message` | `string` | The actual text content |
| `timestamp` | `int32` | Used for sorting history [src/conversation_manager.cpp:109-110]() |

Sources: [src/conversation_model_manager.cpp:5-45](), [src/conversation_model_manager.cpp:182-208](), [include/conversation_model_manager.h:12-46]()

## 3. RAG and Answer Generation

The `ConversationModel` class provides static methods to interact with LLMs for both blocking and streaming responses.

### Answer Generation Logic
The system constructs a prompt containing three segments:
1.  **System Prompt**: Instructions for the LLM.
2.  **Retrieved Context**: The "Data" or "Context" extracted from search results.
3.  **Conversation History**: Previous turns in the chat.

The function `get_answer` orchestrates this by calling provider-specific endpoints like `/v1/chat/completions` for OpenAI [include/conversation_model.h:75-78]().

### Guardrails
Typesense supports an `input_guardrail_prompt`. If configured, the system first sends the user query to the LLM to check against safety or topic guidelines before proceeding with the search [src/conversation_model.cpp:210-212]().

Sources: [src/conversation_model.cpp:192-212](), [include/conversation_model.h:52-58]()

## 4. Real-time Streaming (SSE)

For low-latency user experiences, Typesense supports streaming answers via Server-Sent Events (SSE).

### Streaming Implementation
The `get_answer_stream` method initiates an asynchronous HTTP request to the LLM provider [include/conversation_model.h:32-35](). As chunks arrive from the provider, Typesense parses them and forwards them to the client.

**Streaming Sequence Diagram**
```mermaid
sequenceDiagram
    participant Client
    participant API as "core_api"
    participant CM as "ConversationModel"
    participant LLM as "Remote LLM"

    Client->>API: GET /multi_search (stream=true)
    API->>CM: get_answer_stream()
    CM->>LLM: HTTP POST (stream: true)
    loop Every Chunk
        LLM-->>CM: Data Chunk (JSON)
        CM->>CM: consume_sse_payloads()
        CM-->>Client: data: {"message": "...", "conversation_id": "..."}
    end
    CM->>API: async_res_done_callback()
    API-->>Client: [End of Stream]
```

### SSE Parsing
Typesense handles different streaming formats:
*   **Standard SSE**: Parsed via `consume_sse_payloads`, which looks for `data:` prefixes and handles multi-line buffers [src/conversation_model.cpp:30-89]().
*   **Gemini/Google**: Parsed via `consume_gemini_stream_objects`, which uses a depth-tracking algorithm to extract JSON objects from a stream that may contain nested braces [src/conversation_model.cpp:102-164]().

Sources: [src/conversation_model.cpp:30-89](), [src/conversation_model.cpp:102-182](), [include/conversation_model.h:81-83]()

## 5. Conversation History Management

The `ConversationManager` is responsible for persisting and retrieving chat logs.

### History Truncation
To avoid exceeding LLM context windows, `truncate_conversation` removes the oldest messages from the JSON history array until the total byte size is within the `limit` (default `MAX_TOKENS` is 3000) [src/conversation_manager.cpp:157-174]().

### Multi-turn Logic
When `get_conversation` is called, the manager queries the history collection, filtering by `conversation_id` and sorting by `timestamp` [src/conversation_manager.cpp:109-110](). It handles pagination to reconstruct the full thread if it exceeds 250 messages [src/conversation_manager.cpp:136-151]().

Sources: [src/conversation_manager.cpp:96-154](), [include/conversation_manager.h:15-57]()

---

# Page: Observability: Metrics and Health

# Observability: Metrics and Health

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/app_metrics.h](include/app_metrics.h)
- [include/cached_resource_stat.h](include/cached_resource_stat.h)
- [include/housekeeper.h](include/housekeeper.h)
- [include/logger.h](include/logger.h)
- [include/system_metrics.h](include/system_metrics.h)
- [src/app_metrics.cpp](src/app_metrics.cpp)
- [src/cached_resource_stat.cpp](src/cached_resource_stat.cpp)
- [src/housekeeper.cpp](src/housekeeper.cpp)
- [src/system_metrics.cpp](src/system_metrics.cpp)
- [test/app_metrics_test.cpp](test/app_metrics_test.cpp)
- [test/resources/proc_net_dev.txt](test/resources/proc_net_dev.txt)
- [test/system_metrics_test.cpp](test/system_metrics_test.cpp)

</details>



This page details the observability features within Typesense, focusing on system and application metrics, health checks, housekeeping tasks, and logging. It covers the implementation of `SystemMetrics`, `AppMetrics`, `cached_resource_stat`, and the logging infrastructure. These components provide insights into the Typesense server's performance, resource utilization, and operational status.

## System Metrics (`SystemMetrics`)

The `SystemMetrics` class [include/system_metrics.h:44-204]() is responsible for collecting various system-level statistics, including disk usage, memory usage, CPU utilization, and network I/O. These metrics are crucial for monitoring the health and performance of the Typesense instance.

### Implementation Details

The `SystemMetrics::get()` method [src/system_metrics.cpp:28-92]() is the primary entry point for retrieving system metrics. It populates a `nlohmann::json` object with the collected data.

#### Disk Metrics

Disk usage is obtained using `statvfs()` [src/system_metrics.cpp:31-31]() on the `data_dir_path`. It calculates the total and used disk space in bytes.

#### Memory Metrics

Memory metrics are gathered from several sources:

*   **jemalloc statistics**: If not an ASAN build, `jemalloc`'s `mallctl()` interface is used to retrieve detailed memory statistics such as active, allocated, resident, metadata, mapped, and retained bytes [src/system_metrics.cpp:46-54](). A fragmentation ratio is also calculated [src/system_metrics.cpp:64-67]().
*   **System-wide memory**: On Linux, `sysinfo()` [src/system_metrics.cpp:73-74]() provides total and used system memory, as well as swap space. On macOS, `sysconf()` is used to determine total physical memory [src/system_metrics.cpp:173-175]().
*   **cgroup memory (Linux only)**: The `SystemMetrics::get_cgroup_memory()` method [src/system_metrics.cpp:95-167]() attempts to read container-scoped memory limits and usage from cgroup files (`/proc/self/cgroup`, `/sys/fs/cgroup`). This is particularly useful in containerized environments like Docker or Kubernetes. It supports both cgroups v1 and v2. If a finite cgroup limit is found, it overrides the system-wide total memory for resource checks [src/system_metrics.cpp:177-179]().

#### CPU Metrics (Linux only)

CPU utilization is calculated by reading `/proc/stat` [include/system_metrics.h:115-145]() twice with a short delay (100ms) [include/system_metrics.h:177-178](). The `read_cpu_data()` method [include/system_metrics.h:114-145]() parses the `/proc/stat` file to get raw CPU time counters. The `compute_cpu_stats()` method [include/system_metrics.h:75-104]() then calculates the active and idle percentages for each CPU core and the total CPU.

#### Network Metrics (Linux only)

Network I/O statistics (received and sent bytes) are obtained by parsing `/proc/net/dev` [src/system_metrics.cpp:89-91](). The `linux_get_network_data()` method [include/system_metrics.h:167-167]() handles this parsing.

### `SystemMetrics` Class Diagram

```mermaid
classDiagram
    class SystemMetrics {
        -MALLCTL_STATS_UPDATE_INTERVAL_SECONDS: uint64_t
        -mallctl_stats_last_access: atomic<uint64_t>
        -mallctl_stats: mallctl_stats_t
        -mutex: shared_mutex
        -_get_idle_time(cpu_data_t): size_t
        -get_total_time(cpu_data_t): size_t
        -get_active_time(cpu_data_t): size_t
        -compute_cpu_stats(vector<cpu_data_t>, vector<cpu_data_t>): vector<cpu_stat_t>
        -format_dp(float): string
        -read_cpu_data(vector<cpu_data_t>&)
        -get_cached_mallctl_stats(): mallctl_stats_t
        +get_instance(): SystemMetrics&
        +get_proc_memory_active_bytes(): uint64_t
        +linux_get_network_data(string, uint64_t&, uint64_t&): void
        +get(string, json&): void
        +get_cpu_stats(): vector<cpu_stat_t>
        +get_proc_meminfo(uint64_t&, uint64_t&, uint64_t&, uint64_t&): void
        +get_memory_total_bytes(): uint64_t
        +get_memory_used_bytes(): uint64_t
        +get_cached_jemalloc_unused_memory(): uint64_t
        +get_cgroup_memory(uint64_t&, uint64_t&, string, string): bool
    }
    class cpu_data_t {
        +cpu: string
        +times[NUM_CPU_STATES]: size_t
    }
    class cpu_stat_t {
        +active: string
        +idle: string
    }
    class mallctl_stats_t {
        +memory_mapped_bytes: size_t
        +memory_retained_bytes: size_t
        +memory_active_bytes: size_t
        +memory_metadata_bytes: size_t
    }
    SystemMetrics "1" -- "*" cpu_data_t : "uses"
    SystemMetrics "1" -- "*" cpu_stat_t : "produces"
    SystemMetrics "1" -- "1" mallctl_stats_t : "contains"
```
Sources:
* [include/system_metrics.h:44-204]()
* [src/system_metrics.cpp:28-92]()
* [src/system_metrics.cpp:31-31]()
* [src/system_metrics.cpp:46-54]()
* [src/system_metrics.cpp:64-67]()
* [src/system_metrics.cpp:73-74]()
* [src/system_metrics.cpp:173-175]()
* [src/system_metrics.cpp:95-167]()
* [src/system_metrics.cpp:177-179]()
* [include/system_metrics.h:115-145]()
* [include/system_metrics.h:177-178]()
* [include/system_metrics.h:114-145]()
* [include/system_metrics.h:75-104]()
* [src/system_metrics.cpp:89-91]()
* [include/system_metrics.h:167-167]()

## Application Metrics (`AppMetrics`)

The `AppMetrics` class [include/app_metrics.h:14-92]() collects application-level metrics such as requests per second (RPS) and latency for various operations (search, document writes, imports, deletes). It also tracks cache hit/miss counts and overloaded requests.

### Implementation Details

`AppMetrics` uses two sets of `spp::sparse_hash_map`s: `counts` and `durations` for storing metrics of the last complete window, and `current_counts` and `current_durations` for the current window [include/app_metrics.h:19-22](). This allows for windowed aggregation of metrics.

*   **`increment_count(identifier, count)`**: Increments a counter for a given identifier in the `current_counts` map [include/app_metrics.h:69-72]().
*   **`increment_duration(identifier, duration)`**: Adds a duration to a `TDigest` for a given identifier in the `current_durations` map [include/app_metrics.h:74-77](). `TDigest` is used for approximate percentile calculation.
*   **`window_reset()`**: Swaps the `current_counts`/`current_durations` with `counts`/`durations` and clears the `current_` maps, effectively resetting the current window and making the previous window's data available for reporting [src/app_metrics.cpp:200-222](). This is typically called periodically.
*   **`get(rps_key, latency_key, result)`**: Populates a `nlohmann::json` object with calculated RPS and latency statistics (min, max, 70th, 95th, 99th percentiles) from the `counts` and `durations` maps [src/app_metrics.cpp:21-140]().
*   **Access Logging**: `AppMetrics` also handles access logging. If enabled, it writes formatted access logs to a file specified by `access_log_path` [include/app_metrics.h:36-39](). The `format_access_log()` method [include/app_metrics.h:81-82]() creates a tab-separated log entry.

### `AppMetrics` Class Diagram

```mermaid
classDiagram
    class AppMetrics {
        -mutex: shared_mutex
        -counts: spp.sparse_hash_map<string, uint64_t>*
        -durations: spp.sparse_hash_map<string, TDigest>*
        -current_counts: spp.sparse_hash_map<string, uint64_t>*
        -current_durations: spp.sparse_hash_map<string, TDigest>*
        -access_log_path: string
        -access_log: ofstream
        -AppMetrics()
        -~AppMetrics()
        +SEARCH_LABEL: string
        +DOC_WRITE_LABEL: string
        +IMPORT_LABEL: string
        +DOC_DELETE_LABEL: string
        +OVERLOADED_LABEL: string
        +CACHE_HIT_LABEL: string
        +CACHE_MISS_LABEL: string
        +METRICS_REFRESH_INTERVAL_MS: uint64_t
        +get_instance(): AppMetrics&
        +increment_count(string, uint64_t): void
        +increment_duration(string, uint64_t): void
        +increment_write_metrics(uint64_t, uint64_t): void
        +format_access_log(uint64_t, char*, string, string): string
        +write_access_log(uint64_t, char*, string, string): void
        +flush_access_log(): void
        +window_reset(): void
        +get(string, string, json&): void
    }
    class TDigest {
        // ... methods for adding values and calculating percentiles
    }
    AppMetrics "1" -- "2" spp.sparse_hash_map : "manages counts"
    AppMetrics "1" -- "2" TDigest : "manages durations"
```
Sources:
* [include/app_metrics.h:14-92]()
* [include/app_metrics.h:19-22]()
* [include/app_metrics.h:69-72]()
* [include/app_metrics.h:74-77]()
* [src/app_metrics.cpp:200-222]()
* [src/app_metrics.cpp:21-140]()
* [include/app_metrics.h:36-39]()
* [include/app_metrics.h:81-82]()

## Cached Resource Statistics (`cached_resource_stat_t`)

The `cached_resource_stat_t` class [include/cached_resource_stat.h:9-42]() provides a mechanism to check for sufficient system resources (disk and memory) with a caching layer to avoid frequent, expensive system calls. This is used to prevent the server from accepting new requests if it's running low on resources.

### Implementation Details

*   **`has_enough_resources()`**: This method [src/cached_resource_stat.cpp:7-28]() is the main interface. It checks if the last resource check was within `REFRESH_INTERVAL_SECS` (5 seconds) [include/cached_resource_stat.h:18-18](). If so, it returns the cached status. Otherwise, it calls `get_resource_status()` to perform a fresh check.
*   **`get_resource_status()`**: This private method [src/cached_resource_stat.cpp:31-79]() performs the actual resource checks:
    *   **Disk Usage**: Uses `statvfs()` [src/cached_resource_stat.cpp:37-37]() to get disk total and used bytes for the `data_dir_path`. It returns `OUT_OF_DISK` if the disk usage percentage exceeds `disk_used_max_percentage`.
    *   **Memory Usage**: Uses `SystemMetrics::get_instance().get_memory_total_bytes()` and `get_memory_used_bytes()` [src/cached_resource_stat.cpp:50-51]() to get system memory statistics. It checks if the free memory falls below a minimum threshold, which is either 500MB or `(100 - memory_used_max_percentage)` of total memory, whichever is lower [src/cached_resource_stat.cpp:65-66](). If memory is low, it logs running queries via `HouseKeeper::log_running_queries()` [src/cached_resource_stat.cpp:74-74]() and returns `OUT_OF_MEMORY`.

### `cached_resource_stat_t` Class Diagram

```mermaid
classDiagram
    class cached_resource_stat_t {
        +OK: resource_check_t
        +OUT_OF_DISK: resource_check_t
        +OUT_OF_MEMORY: resource_check_t
        -REFRESH_INTERVAL_SECS: size_t
        -last_checked_ts: atomic<uint64_t>
        -m: mutex
        -resource_status: resource_check_t
        -cached_resource_stat_t()
        -~cached_resource_stat_t()
        -get_resource_status(string, int, int): resource_check_t
        +get_instance(): cached_resource_stat_t&
        +has_enough_resources(string, int, int): resource_check_t
    }
```
Sources:
* [include/cached_resource_stat.h:9-42]()
* [src/cached_resource_stat.cpp:7-28]()
* [include/cached_resource_stat.h:18-18]()
* [src/cached_resource_stat.cpp:31-79]()
* [src/cached_resource_stat.cpp:37-37]()
* [src/cached_resource_stat.cpp:50-51]()
* [src/cached_resource_stat.cpp:65-66]()
* [src/cached_resource_stat.cpp:74-74]()

## Housekeeping (`HouseKeeper`)

The `HouseKeeper` class [include/housekeeper.h:7-69]() runs a background thread that performs periodic maintenance tasks. These tasks include:

*   **Updating system memory usage**: Periodically calls `SystemMetrics::get_instance().get_proc_memory_active_bytes()` [src/housekeeper.cpp:30-30]() to update the `active_memory_used` statistic.
*   **Logging bad queries**: The `log_bad_queries()` method [src/housekeeper.cpp:107-141]() identifies and logs queries that are either long-running or consuming excessive memory (over 1GB difference from when they started). It uses `in_flight_queries` map [include/housekeeper.h:32-32]() to track active requests.
*   **Database compaction**: If enabled, it triggers compaction on the underlying data store via `CollectionManager::get_instance().get_store()->compact_all()` [src/housekeeper.cpp:39-39]().
*   **AuthManager housekeeping**: Calls `CollectionManager::get_instance().getAuthManager().do_housekeeping()` [src/housekeeper.cpp:48-48]() to remove expired API keys.

The `HouseKeeper::run()` method [src/housekeeper.cpp:6-56]() contains the main loop for these tasks, using a `std::condition_variable` to wait for intervals or a quit signal.

### `HouseKeeper` Data Flow for Bad Query Logging

```mermaid
graph TD
    A[HTTP Request Starts] --> B{HouseKeeper::add_req()};
    B --> C{in_flight_queries};
    C -- "Stores req_metadata_t" --> D[req_metadata_t{req, active_memory, already_logged}];
    D -- "active_memory from SystemMetrics" --> E[SystemMetrics::get_proc_memory_active_bytes()];

    F[HouseKeeper::run() Loop] --> G{Periodic Check};
    G -- "Calls" --> H{HouseKeeper::log_bad_queries()};
    H -- "Iterates over" --> C;
    H -- "Gets current memory" --> E;
    H -- "Compares current_memory vs req_metadata_t.active_memory" --> I{Is memory_diff > 1GB OR query_time_elapsed_s > long_req_log_s?};
    I -- "Yes" --> J[LOG(INFO) "Detected bad query"];
    J --> K{req_metadata_t.already_logged = true};

    L[HTTP Request Ends] --> M{HouseKeeper::remove_req()};
    M --> C;
```
Sources:
* [include/housekeeper.h:7-69]()
* [src/housekeeper.cpp:30-30]()
* [src/housekeeper.cpp:107-141]()
* [include/housekeeper.h:32-32]()
* [src/housekeeper.cpp:39-39]()
* [src/housekeeper.cpp:48-48]()
* [src/housekeeper.cpp:6-56]()

## Logging

Typesense uses `glog` for its logging infrastructure [include/logger.h:3-3](). This provides flexible logging capabilities, including different log levels (INFO, WARNING, ERROR, FATAL) and configurable output destinations.

Example usage:
```cpp
LOG(INFO) << "Starting DB compaction.";
LOG(WARNING) << "Disk usage is high: " << disk_used_percentage << "%";
```
Sources:
* [include/logger.h:3-3]()

---

# Page: Search and Query Features

# Search and Query Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/art.h](include/art.h)
- [include/collection.h](include/collection.h)
- [include/index.h](include/index.h)
- [src/art.cpp](src/art.cpp)
- [src/collection.cpp](src/collection.cpp)
- [src/index.cpp](src/index.cpp)
- [test/art_test.cpp](test/art_test.cpp)
- [test/collection_specific_test.cpp](test/collection_specific_test.cpp)

</details>



This page provides a high-level overview of Typesense's search capabilities, including text search, complex filtering, faceting, and vector search. It describes how these subsystems interact within the search pipeline to deliver low-latency, typo-tolerant results.

## Text Search and Fuzzy Matching

Typesense provides sophisticated text search capabilities built on an Adaptive Radix Tree (ART) implementation that supports typo-tolerant fuzzy matching.

### Adaptive Radix Tree (ART) Index
The core text indexing uses an ART data structure (defined in [include/art.h]() and [src/art.cpp]()) that efficiently stores and retrieves string tokens with support for prefix matching and fuzzy search. Each leaf node in the ART tree contains posting lists that store document IDs and token position offsets. The `art_tree_init` function initializes an ART tree [src/art.cpp:137-141](), and `art_insert` adds new values [include/art.h:196-198]().

For details, see [Text Search and ART Index](#4.1).

**Sources:** [src/index.cpp:75-78](), [include/index.h:9-10](), [src/collection.cpp:10-11](), [include/art.h:154](), [src/art.cpp:137-141](), [include/art.h:196-198]()

### Fuzzy Search and Typo Tolerance
Typesense implements edit-distance based fuzzy search (Levenshtein distance) that allows finding matches despite character insertions, deletions, or substitutions. The search parameters `num_typos`, `min_len_1typo`, and `min_len_2typo` control this behavior [include/index.h:146-147](), [include/index.h:165-168](). The `art_fuzzy_recurse` function is central to this operation [src/art.cpp:47-49]().

```mermaid
graph TD
    subgraph "Text Search Execution"
        Q[Query String] --> Tokenizer[Tokenizer]
        Tokenizer --> QueryTokens[Query Tokens]
        QueryTokens --> ART_Lookup[ART Lookup (art_search)]
        ART_Lookup --> Fuzzy_Matching[Fuzzy Matching (art_fuzzy_recurse)]
        Fuzzy_Matching --> PostingList_Intersection[Posting List Intersection]
    end

    subgraph "Scoring & Ranking"
        PostingList_Intersection --> MatchScore[Match Score Calculation]
        MatchScore --> Topster_KV[Topster (KV) Ranking]
    end

    ART_Lookup -- "Calls art_search()" --> art_tree_obj["art_tree (src/art.cpp)"]
    Fuzzy_Matching -- "Calls art_fuzzy_recurse()" --> art_tree_obj
    Tokenizer -- "Uses" --> Tokenizer_Class[Tokenizer (src/tokenizer.cpp)]
    MatchScore -- "Uses" --> MatchScore_Class[match_score (src/match_score.cpp)]
    Topster_KV -- "Uses" --> Topster_Class[Topster<KV> (include/topster.h)]
```

**Sources:** [include/index.h:98-100](), [include/index.h:165-168](), [include/collection.h:84-86](), [src/art.cpp:47-49]()

## Filtering and Boolean Queries

The filtering system provides efficient query evaluation through a sophisticated iterator-based architecture that supports complex boolean expressions.

### Filter Parsing and Execution
Filter queries are parsed into a `filter_node_t` tree structure using a Shunting-yard-like process. The system supports various operators including `EQUALS`, `NOT_EQUALS`, `RANGE_INCLUSIVE`, and `GEO` comparisons. The `filter_node_t` structure is defined in [include/filter.h:93-118]().

For details, see [Filtering and Boolean Queries](#4.2).

**Sources:** [src/filter.cpp:334-376](), [include/filter.h:93-118](), [src/filter_result_iterator.cpp:264-339]()

### Lazy vs. Eager Evaluation
Typesense optimizes filter execution by choosing between lazy iterator-based evaluation and eager materialization based on the `COMPUTE_FILTER_ITERATOR_THRESHOLD`. The `filter_result_iterator_t` class [include/filter_result_iterator.h:174-184]() manages this evaluation.

```mermaid
graph LR
    Filter_Query[Filter Query String] --> Parser[Filter Parser]
    Parser --> filter_node_t_Tree["filter_node_t Tree (include/filter.h)"]
    filter_node_t_Tree --> filter_result_iterator_t_obj["filter_result_iterator_t (include/filter_result_iterator.h)"]

    subgraph "Evaluation Logic"
        filter_result_iterator_t_obj -- "Count < COMPUTE_FILTER_ITERATOR_THRESHOLD" --> Lazy_Iteration[Lazy Iteration]
        filter_result_iterator_t_obj -- "Count >= COMPUTE_FILTER_ITERATOR_THRESHOLD" --> Eager_Materialization[Eager Materialization]
    end
```

**Sources:** [include/filter.h:9-13](), [include/filter_result_iterator.h:174-184](), [src/filter_result_iterator.cpp:825-917]()

## Faceting and Aggregation

Typesense provides faceting capabilities for generating aggregated result counts and statistics. The `facet_index_t` handles the counting of field values across the filtered result set [include/index.h:34]().

### Facet Indexing
Non-string fields and string fields marked as `facet: true` in the schema are indexed in specialized facet structures within the `Index` class. This includes support for range facets and wildcard facets. The `initialize_facet_indexes` function [src/index.cpp:110]() is responsible for setting these up.

For details, see [Faceting and Aggregation](#4.3).

**Sources:** [src/index.cpp:62-63](), [src/index.cpp:109-111](), [include/index.h:34]()

## Vector Search and Embeddings

Typesense supports high-performance vector search using HNSW (Hierarchical Navigable Small World) indexes. This allows for semantic search and similarity matching. The `hnsw_index_t` is used for this purpose [src/index.cpp:70]().

### Hybrid Search
Typesense can combine traditional keyword search with vector search (Hybrid Search). The `rerank_hybrid_matches` parameter [include/index.h:201-202]() controls how these results are merged and ranked. Vector queries are handled by `vector_query_t` [include/index.h:184]().

For details, see [Vector Search and Embeddings](#4.4).

**Sources:** [src/index.cpp:69-73](), [include/index.h:31-32](), [include/index.h:201-202](), [include/index.h:184]()

## Numeric and Range Indexing

Efficient numeric indexing is achieved using `NumericTrie` and `num_tree_t` structures. These support fast range queries and sorting.

### Range Queries
The `range_index` within the `Index` class stores numeric values in a way that allows for efficient `LESS_THAN`, `GREATER_THAN`, and `RANGE_INCLUSIVE` operations. The `NumericTrie` class is instantiated for different numeric types [src/index.cpp:91-92]().

For details, see [Numeric and Range Indexing](#4.5).

**Sources:** [src/index.cpp:89-96](), [include/index.h:35](), [src/filter.h:17-28]()

## Reference Joins and Multi-Collection Queries

Typesense supports cross-collection queries through reference fields, allowing documents in one collection to link to documents in another. This enables join-like operations and multi-collection searches.

### Cross-Collection References
Fields can be defined as references to other collections, enabling `include_fields` expansion to fetch data from referenced documents. The `reference_fields` map in the `Collection` class stores this information [src/collection.cpp:89](). The `reference_index` in `Index` handles the indexing of these references [src/index.cpp:136-137]().

For details, see [Reference Joins and Multi-Collection Queries](#4.6).

**Sources:** [src/collection.cpp:89](), [src/index.cpp:136-137]()

## Search Pipeline Integration

The search pipeline coordinates text matching, filtering, and sorting into a unified execution flow.

### Execution Flow
1.  **Request Parsing**: The `collection_search_args_t` defines all possible search parameters [include/collection.h:83-160]().
2.  **Query Tokenization**: The `Tokenizer` breaks the query string into tokens [src/collection.cpp:13]().
3.  **Index Lookup**: The `Index` performs lookups in ART trees, numeric tries, and HNSW indexes [src/index.cpp:75-96]().
4.  **Result Merging**: `filter_result_iterator_t` and `or_iterator` merge results from different fields and filters [include/index.h:27-28]().
5.  **Ranking**: The `Topster<KV>` structure maintains the top hits based on `match_score` and `sort_by` clauses [include/topster.h]().

```mermaid
graph TD
    subgraph "Collection::search() Pipeline"
        Request[HTTP Request] --> collection_search_args_t_obj["collection_search_args_t (include/collection.h)"]
        collection_search_args_t_obj --> Index_search_call["Index::search (src/index.cpp)"]
        Index_search_call --> Query_Tokens[Tokenization & Query Parsing]
        Query_Tokens --> Posting_Lookups[Index Lookups (ART, NumericTrie, HNSW)]
        Posting_Lookups --> Filter_Intersection[Filter & Boolean Query Evaluation]
        Filter_Intersection --> Topster_Ranking[Scoring & Ranking (Topster<KV>)]
        Topster_Ranking --> Final_Results[Formatted Search Results]
    end

    Posting_Lookups -- "Uses" --> art_tree_obj["art_tree (src/art.cpp)"]
    Posting_Lookups -- "Uses" --> NumericTrie_obj["NumericTrie (include/numeric_range_trie.h)"]
    Posting_Lookups -- "Uses" --> hnsw_index_t_obj["hnsw_index_t (src/index.cpp)"]
    Filter_Intersection -- "Uses" --> filter_result_iterator_t_obj["filter_result_iterator_t (include/filter_result_iterator.h)"]
    Filter_Intersection -- "Uses" --> or_iterator_obj["or_iterator (include/or_iterator.h)"]
    Topster_Ranking -- "Uses" --> sort_index_map["sort_index (src/index.cpp)"]
    Query_Tokens -- "Uses" --> Tokenizer_Class[Tokenizer (src/tokenizer.cpp)]
```

**Sources:** [include/collection.h:83-160](), [include/index.h:137-210](), [src/index.cpp:154-184](), [src/collection.cpp:13](), [src/index.cpp:75-96](), [include/index.h:27-28](), [include/topster.h]()

---

# Page: Text Search and ART Index

# Text Search and ART Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/TestResources.cmake](cmake/TestResources.cmake)
- [include/art.h](include/art.h)
- [include/match_score.h](include/match_score.h)
- [include/synonym_index.h](include/synonym_index.h)
- [include/synonym_index_manager.h](include/synonym_index_manager.h)
- [src/art.cpp](src/art.cpp)
- [src/synonym_index.cpp](src/synonym_index.cpp)
- [src/synonym_index_manager.cpp](src/synonym_index_manager.cpp)
- [test/art_test.cpp](test/art_test.cpp)
- [test/collection_infix_search_test.cpp](test/collection_infix_search_test.cpp)
- [test/collection_specific_test.cpp](test/collection_specific_test.cpp)
- [test/collection_synonyms_test.cpp](test/collection_synonyms_test.cpp)
- [test/match_score_test.cpp](test/match_score_test.cpp)

</details>





This document covers the Adaptive Radix Tree (ART) implementation that forms the core of Typesense's text search capabilities. The ART index is responsible for storing and searching string tokens with support for exact matching, prefix searching, and fuzzy/typo-tolerant search.

For information about numeric field indexing, see [Numeric and Range Indexing](4.5). For vector-based search capabilities, see [Vector Search and Embeddings](4.4).

## Overview

The ART (Adaptive Radix Tree) is a compressed trie data structure that efficiently stores string tokens and enables fast prefix-based and fuzzy searches. In Typesense, each string field in a collection uses an ART tree to index all tokens extracted from that field across all documents.

The implementation provides several key capabilities:
- **Exact token matching** for precise searches.
- **Prefix matching** for autocomplete and partial searches.
- **Fuzzy matching** with configurable edit distance for typo tolerance.
- **Infix search** for matching substrings within tokens.
- **Synonym expansion** for broadening search results.
- **Adaptive node structure** that optimizes memory usage based on branching factor.

## Core Data Structures

### ART Tree Structure

The ART tree uses four different node types that adapt based on the number of children, optimizing both memory usage and search performance.

```mermaid
graph TD
    root["art_tree root"] --> node4["art_node4 (NODE4)<br/>(2-4 children)"]
    root --> node16["art_node16 (NODE16)<br/>(5-16 children)"]
    root --> node48["art_node48 (NODE48)<br/>(17-48 children)"]
    root --> node256["art_node256 (NODE256)<br/>(49-256 children)"]
    
    node4 --> leaf1["art_leaf<br/>posting_list"]
    node16 --> leaf2["art_leaf<br/>posting_list"]
    node48 --> leaf3["art_leaf<br/>posting_list"]
    node256 --> leaf4["art_leaf<br/>posting_list"]
    
    subgraph "Node Evolution"
        small["Few children<br/>NODE4"] --> medium["More children<br/>NODE16"]
        medium --> large["Many children<br/>NODE48"]
        large --> full["Dense children<br/>NODE256"]
    end
```

**Sources:** [include/art.h:18-21](), [include/art.h:44-86](), [src/art.cpp:110-131]()

### Node Types and Adaptive Behavior

| Node Type | Children Range | Memory Layout | Search Method |
|-----------|----------------|---------------|---------------|
| `NODE4` | 2-4 | Linear array of `keys[4]` + `children[4]` | Linear scan |
| `NODE16` | 5-16 | 16-byte key array + children | SIMD comparison (`_mm_cmpeq_epi8`) |
| `NODE48` | 17-48 | 256-byte lookup table + 48 children | Direct lookup via key index |
| `NODE256` | 49-256 | Direct 256-slot array | Direct array indexing |

**Sources:** [include/art.h:55-86](), [src/art.cpp:223-280]()

### Leaf and Posting List Integration

Each `art_leaf` contains a pointer to a posting list (`values`) which stores the document IDs and positional offsets where the token appears.

```mermaid
graph LR
    token["Token: 'typesense'"] --> leaf["art_leaf"]
    leaf --> values["values (void*)"]
    values --> posting["posting_t"]
    posting --> ids["Document IDs"]
    posting --> offsets["Positional Offsets"]
    
    leaf --> meta["max_score: int64_t<br/>key_len: uint32_t"]
```

**Sources:** [include/art.h:101-106](), [src/art.cpp:149-153]()

## Search Operations

### Exact and Prefix Search

Exact search (`art_search`) traverses the tree by comparing the search key against node prefixes and child keys. Prefix search (`art_iter_prefix`) locates the node representing the prefix and then iterates through all reachable leaves.

**Sources:** [include/art.h:213-220](), [include/art.h:246-258]()

### Fuzzy Search with Levenshtein Distance

Fuzzy search (`art_fuzzy_search`) uses a recursive approach (`art_fuzzy_recurse`) to find all tokens within a specific Levenshtein edit distance. It calculates the edit cost dynamically and prunes branches that exceed the `max_cost`.

```mermaid
graph TD
    fstart["art_fuzzy_search"] --> recurse["art_fuzzy_recurse"]
    recurse --> calc["Calculate Edit Distance Row"]
    calc --> prune{"Cost > max_cost?"}
    prune -->|Yes| stop["Prune Branch"]
    prune -->|No| checkleaf{"Is Leaf?"}
    checkleaf -->|Yes| add["Add to Results"]
    checkleaf -->|No| next["Recurse Children"]
    next --> recurse
```

**Sources:** [src/art.cpp:47-49](), [src/art.cpp:1410-1542](), [include/art.h:263-267]()

### Infix Search

Infix search allows matching tokens that contain the query string anywhere within them (not just as a prefix). This is enabled by setting `infix: true` in the field schema. The system checks for the presence of the substring within the ART tree leaves.

**Sources:** [test/collection_infix_search_test.cpp:39-40](), [test/collection_infix_search_test.cpp:62-77](), [test/collection_infix_search_test.cpp:139-152]()

## Synonym Expansion

The `SynonymIndex` manages synonym definitions and performs "synonym reduction" during search. It uses a trie (`synonym_trie_root`) to find matching synonym rules and expands the query tokens accordingly.

### Synonym Processing Flow

```mermaid
sequenceDiagram
    participant Q as Query Pipeline
    participant SIM as SynonymIndexManager
    participant SI as SynonymIndex
    participant ST as synonym_node_t
    
    Q->>SIM: get_synonym_index(index_name)
    SIM->>SI: synonym_reduction(tokens, locale, results, ...)
    SI->>ST: get_synonyms(tokens, num_typos, start_index, ...)
    ST-->>SI: List of synonym_match_t
    SI->>SI: Dynamic Programming Expansion (dp)
    SI-->>Q: results (vector of expanded tokens)
```

**Sources:** [src/synonym_index.cpp:51-123](), [include/synonym_index.h:133-135](), [include/synonym_index.h:111-117](), [src/synonym_index_manager.cpp:54-63]()

## Ranking and Scoring

### Match Score Calculation

The `Match` struct calculates a proximity-based score for documents. It considers:
- **words_present**: Number of query tokens found in the document.
- **distance**: The proximity of tokens within a sliding window (default `WINDOW_SIZE = 10`).
- **exact_match**: Whether tokens appear in the exact order specified.
- **max_offset**: The position of the first match (preferring matches earlier in the document).

```mermaid
graph TD
    subgraph "Match Scoring (match_score.h)"
        M[Match Constructor] --> W[Slide Window over Offsets]
        W --> D[Calculate Displacement]
        D --> B[Update best_num_match & best_displacement]
        B --> Score["get_match_score()"]
    end
    
    Score --> MS["Match Score (uint64_t)"]
    MS --> Rank["Ranker / Topster"]
```

**Sources:** [include/match_score.h:49-68](), [include/match_score.h:129-206](), [include/match_score.h:11-12]()

### Topster Ranking

The `Topster` class is used to maintain the top $N$ results during search. It uses a `KV` (Key-Value) structure to store document IDs and their calculated scores across multiple criteria (match score, custom sorting fields, etc.).

**Sources:** [include/topster.h:20-48](), [include/topster.h:146-154](), [test/topster_test.cpp:7-41]()

## Implementation Details

### Pointer Tagging

To save memory and distinguish between internal nodes and leaves, Typesense uses pointer tagging. A pointer to an `art_leaf` has its least significant bit set to 1.

| Macro | Purpose | Implementation |
|-------|---------|----------------|
| `IS_LEAF(x)` | Check if pointer is a leaf | `((uintptr_t)x & 1)` |
| `SET_LEAF(x)` | Tag a pointer as a leaf | `(void*)((uintptr_t)x \| 1)` |
| `LEAF_RAW(x)` | Get raw pointer (untagged) | `(void*)((uintptr_t)x & ~1)` |

**Sources:** [src/art.cpp:31-33]()

### Tree Maintenance

- **art_tree_init**: Initializes a new tree with a NULL root and size 0.
- **art_tree_destroy**: Recursively traverses the tree and frees all nodes and leaf posting lists.
- **art_insert**: Inserts a document into the tree, potentially splitting nodes or growing them to a larger type (e.g., NODE4 to NODE16).

**Sources:** [src/art.cpp:137-141](), [src/art.cpp:144-200](), [include/art.h:196-196]()

---

# Page: Filtering and Boolean Queries

# Filtering and Boolean Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api_tests/tests/nested_curly_filter.test.ts](api_tests/tests/nested_curly_filter.test.ts)
- [include/filter.h](include/filter.h)
- [include/filter_result_iterator.h](include/filter_result_iterator.h)
- [include/geopolygon_index.h](include/geopolygon_index.h)
- [src/filter.cpp](src/filter.cpp)
- [src/filter_result_iterator.cpp](src/filter_result_iterator.cpp)
- [src/geopolygon_index.cpp](src/geopolygon_index.cpp)
- [test/collection_filtering_test.cpp](test/collection_filtering_test.cpp)
- [test/collection_sorting_test.cpp](test/collection_sorting_test.cpp)
- [test/filter_test.cpp](test/filter_test.cpp)
- [test/geo_filtering_old_test.cpp](test/geo_filtering_old_test.cpp)
- [test/geo_filtering_test.cpp](test/geo_filtering_test.cpp)

</details>



## Purpose and Scope

This document covers Typesense's filtering and boolean query system, which enables complex filtering operations on indexed documents. The system supports various filter types including string matching, numerical comparisons, range queries, geospatial filtering, and cross-collection joins, all combined through boolean operators (AND/OR) to create sophisticated query expressions.

The filtering logic is primarily implemented in `src/filter.cpp`, `src/filter_result_iterator.cpp`, and `src/join.cpp`.

## Filter Query Architecture

The filtering system is built around a tree-based architecture that parses filter expressions into executable query plans. The system transforms textual filter expressions into a tree of `filter_node_t` structures.

```mermaid
graph TD
    FilterQuery["Filter Query String<br/>'age:>25 && (name:John || tags:premium)'"]
    Parser["filter::parse_filter_query()"]
    Tokenizer["filter::tokenize_filter_query()"]
    ShuntingYard["Shunting-yard Algorithm<br/>toPostfix()"]
    TreeBuilder["filter_node_t Tree Builder"]
    
    FilterTree["filter_node_t Tree"]
    IteratorFactory["filter_result_iterator_t Factory"]
    ExecutionPlan["Iterator Execution Plan"]
    
    FilterQuery --> Parser
    Parser --> Tokenizer
    Tokenizer --> ShuntingYard
    ShuntingYard --> TreeBuilder
    TreeBuilder --> FilterTree
    FilterTree --> IteratorFactory
    IteratorFactory --> ExecutionPlan
    
    FilterTree --> AND_Node["AND Node (FILTER_OPERATOR)"]
    FilterTree --> OR_Node["OR Node (FILTER_OPERATOR)"]
    FilterTree --> LeafNode["Leaf filter_node_t (filter_exp)"]
    
    AND_Node --> LeftChild["left (filter_node_t*)"]
    AND_Node --> RightChild["right (filter_node_t*)"]
```

**Sources:** [include/filter.h:93-148](), [src/filter.cpp:412-494](), [src/filter.cpp:511-610]()

### Core Data Structures

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `filter` | Represents a single filter condition (leaf). | `field_name`, `values`, `comparators`, `apply_not_equals`. [include/filter.h:38-91]() |
| `filter_node_t` | A node in the boolean expression tree. | `filter_exp`, `filter_operator` (AND/OR), `left`, `right`. [include/filter.h:93-148]() |
| `filter_result_iterator_t` | Orchestrates the lazy or eager evaluation of the filter tree. | `validity`, `seq_id`, `reference_filter_results`. [include/filter_result_iterator.h:264-479]() |

## Boolean Query Processing

Boolean queries are processed using a recursive tree traversal. The system supports AND and OR operations with proper precedence handling (parentheses).

### AND and OR Implementation
The boolean logic is executed within `filter_result_iterator_t`. Depending on the node type, it uses different strategies:
- **AND Operations**: Implemented via `and_filter_iterators()`. It intersects results from the left and right subtrees. [src/filter_result_iterator.cpp:264-339]()
- **OR Operations**: Implemented via `or_filter_iterators()`. It merges results from both subtrees, ensuring uniqueness. [src/filter_result_iterator.cpp:341-509]()

### Natural Language to Code Mapping: Boolean Logic
```mermaid
graph LR
    UserQuery["User: 'A && B'"]
    ParserNode["filter_node_t<br/>(filter_operator = AND)"]
    CodeEntity["filter_result_iterator_t::and_filter_iterators()"]
    
    UserQuery -- "parsed by" --> ParserNode
    ParserNode -- "executed by" --> CodeEntity
    
    UserQuery2["User: 'A || B'"]
    ParserNode2["filter_node_t<br/>(filter_operator = OR)"]
    CodeEntity2["filter_result_iterator_t::or_filter_iterators()"]
    
    UserQuery2 -- "parsed by" --> ParserNode2
    ParserNode2 -- "executed by" --> CodeEntity2
```
**Sources:** [include/filter.h:30-33](), [src/filter_result_iterator.cpp:264-509]()

## Filter Types and Operations

### Numeric and Range Filtering
Numeric filters support comparison operators extracted via `filter::extract_num_comparator()`.
- **Operators**: `<`, `<=`, `=`, `!=`, `>`, `>=`, and `..` (range). [include/filter.h:25-33]()
- **Implementation**: The system uses `num_tree_t` (a numeric trie) to find matching sequence IDs. [src/filter_result_iterator.cpp:648-823]()

### Geospatial Filtering
Geospatial filters support radius-based searching and geopolygons.
- **Radius**: `field: (lat, lng, radius: 10km)`. [src/filter.cpp:78-157]()
- **Polygon**: `field: (lat1, lng1, lat2, lng2, ...)`. [src/filter.cpp:186-250]()
- **Implementation**: Uses S2 Geometry library (`s2cap`, `s2loop`) for precise region checks. [src/filter_result_iterator.cpp:4-10]()
The `GeoPolygonIndex` class [include/geopolygon_index.h:17-49]() manages the indexing and querying of polygons. `GeoPolygonIndex::addPolygon()` [src/geopolygon_index.cpp:4-47]() adds a polygon to the index, while `GeoPolygonIndex::findContainingPolygonsRecords()` [src/geopolygon_index.cpp:50-88]() finds records whose polygons contain a given point.

### Cross-Collection Join Filters
Typesense supports "Joins" where a document in one collection references another. 
- **Reference Fields**: Defined in schema with a `reference` property. [test/collection_sorting_test.cpp:126-131]()
- **Join Processing**: When filtering on a referenced field, the system first filters the referenced collection, then maps those results back to the main collection using `reference_helper_fields`. [src/filter_result_iterator.cpp:19-34]()
- **Data Structure**: `reference_filter_result_t` stores the mapping of document IDs from the joined collections. [include/filter_result_iterator.h:18-104]()

## Execution and Performance

### Lazy vs. Eager Evaluation
The `filter_result_iterator_t` can operate in two modes:
1. **Lazy**: Iterates through documents one by one using `next()`. This is efficient for large result sets where only the top N hits are needed. [src/filter_result_iterator.cpp:845-917]()
2. **Eager (Pre-computed)**: If the number of results is below `COMPUTE_FILTER_ITERATOR_THRESHOLD`, the system may pre-compute the entire result set into a sorted array for faster intersection with keyword search results. [include/filter.h:9-13](), [src/filter_result_iterator.cpp:954-980]()

### Join Result Merging
When joining multiple collections, the system must intersect or union the reference metadata. This is handled by:
- `reference_filter_result_t::intersect_reference_results()` [src/filter_result_iterator.cpp:44-125]()
- `reference_filter_result_t::and_references()` [src/filter_result_iterator.cpp:127-153]()
- `reference_filter_result_t::or_references()` [src/filter_result_iterator.cpp:155-262]()

### Natural Language to Code Mapping: Data Flow
```mermaid
graph TD
    StringQuery["'price:<100'"]
    Field["field_types::INT32"]
    
    subgraph "Parsing Phase"
        ParseFunc["filter::parse_filter_query()"]
        Comparator["filter::extract_num_comparator()"]
    end
    
    subgraph "Execution Phase"
        Iterator["filter_result_iterator_t"]
        NumericTrie["num_tree_t::iterator_t"]
        PostingList["posting_list_t"]
    end
    
    StringQuery --> ParseFunc
    ParseFunc --> Comparator
    Comparator --> Iterator
    Iterator -- "for numeric" --> NumericTrie
    Iterator -- "for strings" --> PostingList
```
**Sources:** [src/filter.cpp:29-76](), [src/filter_result_iterator.cpp:648-823](), [include/filter_result_iterator.h:264-479]()

## Summary of Key Classes

| Class/Struct | Responsibility |
|--------------|----------------|
| `filter` | Validates values and stores raw filter criteria. [src/filter.cpp:7-27]() |
| `GeoPolygonIndex` | Indexes and queries geographical polygons using S2 Geometry. [include/geopolygon_index.h:17-49]() |
| `or_iterator_t` | A specialized iterator that performs a lazy OR merge across multiple posting list iterators. [include/posting_list.h:10-59]() |
| `reference_filter_result_t` | Manages the document IDs and nested references resulting from a join filter. [include/filter_result_iterator.h:18-104]() |

**Sources:** [src/filter.cpp](), [src/geopolygon_index.cpp](), [src/filter_result_iterator.cpp]()

---

# Page: Faceting and Aggregation

# Faceting and Aggregation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/curation.h](include/curation.h)
- [include/curation_index.h](include/curation_index.h)
- [include/diversity.h](include/diversity.h)
- [include/facet_index.h](include/facet_index.h)
- [include/num_tree.h](include/num_tree.h)
- [include/topster.h](include/topster.h)
- [src/curation.cpp](src/curation.cpp)
- [src/diversity.cpp](src/diversity.cpp)
- [src/facet_index.cpp](src/facet_index.cpp)
- [src/num_tree.cpp](src/num_tree.cpp)
- [test/collection_curation_test.cpp](test/collection_curation_test.cpp)
- [test/collection_faceting_test.cpp](test/collection_faceting_test.cpp)
- [test/collection_grouping_test.cpp](test/collection_grouping_test.cpp)
- [test/collection_optimized_faceting_test.cpp](test/collection_optimized_faceting_test.cpp)
- [test/facet_index_test.cpp](test/facet_index_test.cpp)
- [test/topster_test.cpp](test/topster_test.cpp)
- [test/union_test.cpp](test/union_test.cpp)

</details>



## Purpose and Scope

This document covers Typesense's faceting and aggregation system, which enables drill-down search experiences by computing counts and statistics for field values across search results. The system supports categorical faceting (counting distinct values), numeric aggregation (min, max, avg, sum), and grouped search results for diversity.

## System Architecture

Typesense's faceting system is built around the `facet_index_t` class, which manages two complementary indexing strategies that automatically adapt based on field cardinality and usage patterns.

```mermaid
graph TB
    subgraph "Search Request Flow"
        SearchQuery["Search Query with facet_by parameter"]
        CollectionSearch["Collection::search()"]
        IndexSearch["Index::run_search()"]
        FacetComputation["Facet Intersection & Counting"]
    end
    
    subgraph "Facet Index System"
        FacetIndex["facet_index_t"]
        ValueIndex["Value-based Index<br/>(Low Cardinality)"]
        HashIndex["Hash-based Index<br/>(High Cardinality)"]
        
        subgraph "Value Index Components"
            FValueSeqIds["fvalue_seq_ids<br/>Map[string -> doc_ids]"]
            CountsMultiset["counts multiset<br/>Sorted by frequency"]
            FidFvalues["fid_fvalues<br/>Map[facet_id -> string]"]
        end
        
        subgraph "Hash Index Components"
            SeqIdHashes["seq_id_hashes<br/>posting_list_t"]
            FhashInt64Map["fhash_to_int64_map<br/>For numeric stats"]
        end
    end
    
    SearchQuery --> CollectionSearch
    CollectionSearch --> IndexSearch
    IndexSearch --> FacetComputation
    FacetComputation --> FacetIndex
    
    FacetIndex --> ValueIndex
    FacetIndex --> HashIndex
    
    ValueIndex --> FValueSeqIds
    ValueIndex --> CountsMultiset
    ValueIndex --> FidFvalues
    
    HashIndex --> SeqIdHashes
    HashIndex --> FhashInt64Map
```

Sources: [src/facet_index.cpp:6-12](), [include/facet_index.h:42-130](), [test/collection_faceting_test.cpp:38-73]()

## Core Data Structures

The faceting system centers around several key data structures defined in `include/facet_index.h` that efficiently store and retrieve facet information:

### Facet Index Container

The `facet_index_t` class serves as the main container, managing field-specific facet indexes.

```mermaid
classDiagram
    class facet_index_t {
        -facet_field_map: Map~string, facet_doc_ids_list_t~
        -next_facet_id: atomic_uint32_t
        +initialize(field_name)
        +insert(field_name, fvalue_to_seq_ids, seq_id_to_fvalues)
        +intersect(facet, field, result_ids, found)
        +remove(doc, field, seq_id)
        +handle_index_change(field_name, total_docs, threshold, facet_count)
    }
    
    class facet_doc_ids_list_t {
        +fvalue_seq_ids: Map~string, facet_id_seq_ids_t~
        +fid_fvalues: Map~uint32_t, string~
        +counts: multiset~facet_count_t~
        +seq_id_hashes: posting_list_t*
        +fhash_to_int64_map: Map~uint32_t, int64_t~
        +has_value_index: bool
        +has_hash_index: bool
    }
    
    class facet_count_t {
        +facet_value: string
        +count: uint32_t
        +facet_id: uint32_t
        +operator<(other): bool
    }
    
    class facet_value_id_t {
        +facet_value: string
        +facet_id: uint32_t
    }
    
    facet_index_t --> facet_doc_ids_list_t
    facet_doc_ids_list_t --> facet_count_t
    facet_index_t --> facet_value_id_t
```

Sources: [include/facet_index.h:11-35](), [include/facet_index.h:42-118](), [src/facet_index.cpp:6-12]()

### Adaptive Index Types

The system maintains two index types that can coexist or be used independently based on field characteristics:

| Index Type | Best For | Data Structure | Memory Usage |
|------------|----------|----------------|--------------|
| **Value-based** | Low cardinality fields | `Map[facet_value -> doc_ids]` | Higher for high cardinality |
| **Hash-based** | High cardinality fields | `Map[doc_id -> facet_hashes]` | Lower for high cardinality |

Sources: [include/facet_index.h:87-96](), [src/facet_index.cpp:14-92]()

## Facet Indexing Logic

When documents are added, `facet_index_t::insert` handles the population of both value-based and hash-based indexes.

1.  **Facet ID Generation**: If a facet value doesn't have an ID, `next_facet_id` is incremented to assign one [src/facet_index.cpp:38-40]().
2.  **Value Index Update**: The document's sequence ID is added to the `ids_t` list associated with that facet value [src/facet_index.cpp:70-71]().
3.  **Hash Index Update**: The facet IDs are added to the document's `posting_list_t` entry in `seq_id_hashes` [src/facet_index.cpp:88-90]().
4.  **Numeric Mapping**: For numeric fields, a mapping from `facet_id` to `int64_t` is stored in `fhash_to_int64_map` to support statistics [src/facet_index.cpp:42-45]().

Sources: [src/facet_index.cpp:14-92](), [include/facet_index.h:122-123]()

## Search Integration and Intersection

Facet counts are computed during the search process by intersecting the search result set with facet value sets.

### Intersection Flow

The `facet_index_t::intersect` function (not fully shown in provided snippets but referenced by tests) performs the following:

-   **Categorical Faceting**: Intersects the `result_ids` with the document IDs stored for each facet value in `fvalue_seq_ids`.
-   **Wildcard Queries**: If no filter is present, the system can return pre-computed counts from the `counts` multiset [include/facet_index.h:90]().
-   **Sampling**: To maintain performance on large result sets, Typesense can estimate facet counts by sampling intervals of the result set. This is controlled by parameters like `estimate_facets` and `facet_sample_interval` in the `intersect` function signature [include/facet_index.h:152-160](). The `sampled` flag in the search results indicates if sampling was used [test/collection_faceting_test.cpp:79]().

Sources: [include/facet_index.h:152-160](), [test/collection_faceting_test.cpp:73-95](), [test/collection_optimized_faceting_test.cpp:78-80]()

## Grouping and Result Diversity

Grouping allows collapsing search results based on a specific field, often used for diversity (e.g., showing only 2 products per brand).

### Topster and KV Structures

The `Topster` class and `KV` struct are central to managing grouped hits and ranking.

```mermaid
graph LR
    subgraph "Ranking Entities"
        KV["struct KV"]
        Topster["Topster<KV>"]
        UnionKV["struct Union_KV"]
    end

    subgraph "Grouping Attributes"
        DistinctKey["distinct_key (grouping field)"]
        Scores["scores[3] (primary/secondary rank)"]
        GroupMap["group_kv_map (Topster per group)"]
    end

    KV --> DistinctKey
    KV --> Scores
    Topster --> GroupMap
    UnionKV --|> KV
```

-   **KV**: Stores the document key, `distinct_key` (for grouping), and up to 3 ranking scores [include/topster.h:20-48](). The `distinct_key` is used to identify documents belonging to the same group [include/topster.h:167-169]().
-   **Topster**: A fixed-size heap that maintains the top N results. When grouping is enabled, it uses `group_kv_map` to store a sub-Topster for each group [test/topster_test.cpp:181-237](). The `Topster` constructor can take a `distinct_hits_limit` parameter to control grouping behavior [test/topster_test.cpp:183]().
-   **Stability**: `Topster` ensures stable sorting by using the document key as a tie-breaker [include/topster.h:146-154]().
-   **`Union_KV`**: A specialized `KV` struct used in multi-collection searches, adding `search_index` and `collection_id` to track origin [include/topster.h:172-175]().

Sources: [include/topster.h:20-168](), [include/topster.h:172-201](), [test/topster_test.cpp:7-58](), [test/collection_grouping_test.cpp:65-119](), [test/union_test.cpp:177-188]()

### Diversity

The `diversity_t` struct and `similarity_t` class manage result diversity, ensuring a variety of results are returned, especially when grouping is not explicitly used.

-   **`diversity_t`**: Parses diversity configuration from JSON, defining `similarity_metric` rules [src/diversity.cpp:7-79]().
-   **`similarity_metric_t`**: Specifies a field, method (e.g., `equality`, `jaccard`), and weight for calculating similarity between documents [src/diversity.cpp:75]().
-   **`similarity_t::calculate`**: Computes a similarity score between two documents (`seq_id_i`, `seq_id_j`) based on the configured metrics. It leverages the `facet_index_t`'s hash index (`facet_index_v4->get_facet_hash_index`) to retrieve facet hashes for comparison, especially for `jaccard` similarity [src/diversity.cpp:93-156]().

Sources: [include/diversity.h:10-20](), [src/diversity.cpp:7-79](), [src/diversity.cpp:93-156]()

## Statistics and Aggregation

For numeric fields (INT32, INT64, FLOAT), Typesense computes statistics such as `min`, `max`, `sum`, and `avg`.

-   **Storage**: Numeric values are stringified for the facet index but their raw values are preserved in `fhash_to_int64_map` [src/facet_index.cpp:42-45]().
-   **Range Facets**: The system uses `num_tree_t` (a B-tree like structure) to perform range-based searches and count documents within specific numeric buckets [src/num_tree.cpp:17-44](). The `num_tree_t::iterator_t` allows efficient traversal and filtering of document IDs within numeric ranges [include/num_tree.h:64-106]().
-   **Min/Max Extraction**: `num_tree_t::get_min_max` can quickly identify the range of values present in a result set [include/num_tree.h:62]().

Sources: [src/facet_index.cpp:107-130](), [src/num_tree.cpp:117-188](), [include/num_tree.h:10-62]()

## Synonyms and Curation in Faceting

Faceting results are influenced by query expansion (synonyms) and manual overrides (curation).

-   **Synonym Reduction**: Before faceting, query tokens are expanded using `SynonymIndex::synonym_reduction` to ensure the result set (and thus facet counts) includes all relevant documents [src/synonym_index.cpp:5-85]().
-   **Curation Rules**: Curation rules can explicitly include or exclude document IDs for specific queries. When documents are excluded via curation, they are removed from the result set before facet intersection [test/collection_curation_test.cpp:77-116](). The `CurationIndexManager` manages these rules [test/collection_curation_test.cpp:43-47]().

Sources: [src/curation.cpp:5-81](), [include/curation.h:10-30](), [include/curation_index.h:10-20](), [test/collection_curation_test.cpp:77-116]()

---

# Page: Vector Search and Embeddings

# Vector Search and Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api_tests/tests/embedding.test.ts](api_tests/tests/embedding.test.ts)
- [include/embedder_manager.h](include/embedder_manager.h)
- [include/image_embedder.h](include/image_embedder.h)
- [include/image_processor.h](include/image_processor.h)
- [include/personalization_model.h](include/personalization_model.h)
- [include/personalization_model_manager.h](include/personalization_model_manager.h)
- [include/text_embedder.h](include/text_embedder.h)
- [include/text_embedder_remote.h](include/text_embedder_remote.h)
- [include/text_embedder_tokenizer.h](include/text_embedder_tokenizer.h)
- [include/validator.h](include/validator.h)
- [include/vector_query_ops.h](include/vector_query_ops.h)
- [src/embedder_manager.cpp](src/embedder_manager.cpp)
- [src/image_embedder.cpp](src/image_embedder.cpp)
- [src/image_processor.cpp](src/image_processor.cpp)
- [src/personalization_model.cpp](src/personalization_model.cpp)
- [src/personalization_model_manager.cpp](src/personalization_model_manager.cpp)
- [src/text_embedder.cpp](src/text_embedder.cpp)
- [src/text_embedder_remote.cpp](src/text_embedder_remote.cpp)
- [src/text_embedder_tokenizer.cpp](src/text_embedder_tokenizer.cpp)
- [src/validator.cpp](src/validator.cpp)
- [src/vector_query_ops.cpp](src/vector_query_ops.cpp)
- [test/collection_schema_change_test.cpp](test/collection_schema_change_test.cpp)
- [test/collection_vector_search_test.cpp](test/collection_vector_search_test.cpp)
- [test/personalization_auto_embedding_test.cpp](test/personalization_auto_embedding_test.cpp)
- [test/personalization_model_manager_test.cpp](test/personalization_model_manager_test.cpp)
- [test/personalization_model_test.cpp](test/personalization_model_test.cpp)
- [test/personalization_search_test.cpp](test/personalization_search_test.cpp)
- [test/vector_query_ops_test.cpp](test/vector_query_ops_test.cpp)

</details>





This document covers Typesense's vector search capabilities, including vector field definitions, embedding generation (both local and remote), vector indexing using HNSW, and semantic search operations. Vector search enables similarity-based document retrieval using dense vector representations.

For text-based search operations, see [Text Search and ART Index](#4.1). For general field management and schema definitions, see [Schema Definition and Field Management](#2.3).

## Vector Field Schema and Configuration

Vector fields in Typesense are defined as `float[]` arrays with specific dimensional requirements. The schema supports automatic embedding generation from text fields and various distance metrics for similarity calculations.

### Vector Field Definition

Vector fields are created with the `float[]` type and require a `num_dim` property specifying the vector dimensions. If a dimension mismatch occurs during document ingestion, the `validator_t` will reject the document.

```json
{
  "name": "vec", 
  "type": "float[]", 
  "num_dim": 4,
  "vec_dist": "cosine"
}
```

The `vec_dist` property supports distance metrics including `cosine` (default) and `ip` (inner product). Vector fields can be marked as `optional` and support automatic embedding generation through the `embed` configuration.

**Vector Field Schema Flow**
```mermaid
graph TD
    Schema["Collection Schema Definition"] --> FieldValidation["Field Validation"]
    FieldValidation --> VectorField["Vector Field Creation"]
    VectorField --> NumDimCheck["validator_t::coerce_element (num_dim check)"]
    VectorField --> VecDistConfig["vec_dist Configuration"]
    NumDimCheck --> IndexCreation["HNSW Index Creation"]
    VecDistConfig --> IndexCreation
    
    EmbedConfig["embed Configuration"] --> AutoEmbedding["EmbedderManager::validate_and_init_model"]
    AutoEmbedding --> IndexCreation
    
    IndexCreation --> VectorStorage["Vector Storage in Index"]
```

Sources: [test/collection_vector_search_test.cpp:76-83](), [test/collection_schema_change_test.cpp:38-127](), [src/validator.cpp:108-111](), [src/embedder_manager.cpp:10-30]()

## Embedding Generation System

Typesense supports both local and remote embedding generation. Local embedders use ONNX models with various tokenizers, while remote embedders integrate with external APIs like OpenAI, Google, GCP, and Azure.

### Local Embedding Architecture

The `TextEmbedder` class handles local embedding generation using ONNX Runtime with CUDA support when available. Multiple tokenizer types are supported including BERT, DistilBERT, XLM-RoBERTa, CLIP, and SigLIP.

**Local Embedder Components**
```mermaid
graph TB
    TextEmbedder["TextEmbedder"] --> OnnxSession["Ort::Session"]
    TextEmbedder --> Tokenizer["TextEmbeddingTokenizer"]
    
    Tokenizer --> BertTokenizer["BertTokenizerWrapper"]
    Tokenizer --> DistilbertTokenizer["DistilbertTokenizer"]
    Tokenizer --> XLMRobertaTokenizer["XLMRobertaTokenizer"]
    Tokenizer --> CLIPTokenizer["CLIPTokenizerWrapper"]
    Tokenizer --> SigLIPTokenizer["SigLIPTokenizer"]
    
    OnnxSession --> CUDAProvider["libonnxruntime_providers_shared.so"]
    OnnxSession --> ModelPath["EmbedderManager::get_absolute_model_path"]
    
    TextEmbedder --> EmbedQuery["TextEmbedder::embed_query"]
    TextEmbedder --> EmbedDocuments["TextEmbedder::embed_documents"]
    EmbedQuery --> MeanPooling["TextEmbedder::mean_pooling"]
    EmbedDocuments --> BatchProcessing["TextEmbedder::batch_encode"]
```

Sources: [src/text_embedder.cpp:10-64](), [include/text_embedder.h:12-57](), [src/text_embedder.cpp:136-159]()

### Remote Embedding Architecture

Remote embedders implement the `RemoteEmbedder` interface and handle API communication. The `EmbedderManager` coordinates the lifecycle and validation of these models.

**Remote Embedder System**
```mermaid
graph TB
    RemoteEmbedder["RemoteEmbedder (Abstract)"] --> OpenAIEmbedder["OpenAIEmbedder"]
    RemoteEmbedder --> GoogleEmbedder["GoogleEmbedder"]
    RemoteEmbedder --> GCPEmbedder["GCPEmbedder"]
    RemoteEmbedder --> AzureEmbedder["AzureEmbedder"]
    
    APICall["RemoteEmbedder::call_remote_api"] --> HttpProxy["HttpProxy"]
    HttpProxy --> HttpClient["HttpClient"]
    
    Cache["LRU::Cache<string, embedding_res_t>"] --> CacheManager["RemoteEmbedder::cache"]
    
    OpenAIEmbedder --> APICall
    GoogleEmbedder --> APICall
    GCPEmbedder --> APICall
    AzureEmbedder --> APICall
    
    APICall --> Cache
    
    GCPAuth["GCPEmbedder"] --> ServiceAccount["service_account key"]
    GCPAuth --> OAuthRefresh["access_token / refresh_token"]
```

Sources: [src/text_embedder_remote.cpp:26-65](), [include/text_embedder_remote.h:48-71](), [src/embedder_manager.cpp:32-70]()

## Personalization Models

Typesense introduces specialized models for recommendation and personalized search. These are managed via `PersonalizationModel` and involve separate ONNX sessions for users and items.

**Personalization Architecture**
```mermaid
graph TB
    PM["PersonalizationModel"] --> RS["recommendation_session_"]
    PM --> US["user_session_"]
    PM --> IS["item_session_"]
    
    PM --> EP["PersonalizationModel::embed_recommendations"]
    PM --> EU["PersonalizationModel::embed_user"]
    PM --> EI["PersonalizationModel::embed_item"]
    
    PM --> Valid["PersonalizationModel::validate_model"]
    PM --> Create["PersonalizationModel::create_model"]
```

Sources: [src/personalization_model.cpp:24-62](), [include/personalization_model.h:12-58](), [src/personalization_model.cpp:67-107]()

## Vector Indexing and Storage

Vector fields are indexed using the HNSW (Hierarchical Navigable Small World) algorithm. The system handles vector validation, dimension checking, and index updates during document ingestion.

**Vector Index Operations Flow**
```mermaid
graph TD
    DocumentAdd["Collection::add"] --> FieldValidation["validator_t::coerce_element"]
    FieldValidation --> DimensionCheck["num_dim Validation"]
    DimensionCheck --> VectorIndex["HNSW Vector Index"]
    
    VectorIndex --> IndexUpdate["Index Update"]
    VectorIndex --> GraphResize["Dynamic Graph Resizing"]
    
    EmbeddingGeneration["TextEmbedder::embed_documents"] --> VectorIndex
    
    VectorUpsert["Vector Upsert"] --> VectorIndex
    VectorDelete["Vector Deletion"] --> VectorIndex
```

Sources: [test/collection_vector_search_test.cpp:96-103](), [src/validator.cpp:108-111](), [test/collection_vector_search_test.cpp:744-788]()

## Vector Search and Querying

Vector search supports multiple query types including direct vector queries, document ID-based queries, and hybrid search.

### Vector Query Structure

Vector queries are parsed using `VectorQueryOps` into a `vector_query_t` struct.

```cpp
struct vector_query_t {
    std::string field_name;
    size_t k = 0;
    size_t flat_search_cutoff = 0;
    float distance_threshold = std::numeric_limits<float>::max();
    std::vector<float> values;
    uint32_t seq_id = 0;
    bool query_doc_given = false;
    float alpha = 0.3;
    uint32_t ef = 10;
};
```

**Vector Query Processing Pipeline**
```mermaid
graph LR
    QueryString["Vector Query String"] --> VectorQueryOps["VectorQueryOps::parse_vector_query_str"]
    VectorQueryOps --> VectorQueryStruct["vector_query_t"]
    
    VectorQueryStruct --> DocLookup["coll->doc_id_to_seq_id (if ID given)"]
    DocLookup --> VectorSearch["Vector Search Execution"]
    
    VectorQueryStruct --> VectorSearch
    
    VectorSearch --> HNSWSearch["HNSW Search"]
    VectorSearch --> FlatSearch["Flat Search (if cutoff met)"]
```

Sources: [src/vector_query_ops.cpp:5-147](), [include/vector_query_ops.h:10-35](), [test/collection_vector_search_test.cpp:105-153]()

### Search Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `k` | integer | Number of nearest neighbors to return |
| `flat_search_cutoff` | integer | Threshold for switching to flat search |
| `distance_threshold` | float | Maximum distance for results |
| `alpha` | float | Hybrid search weighting (0.0-1.0) |
| `ef` | integer | HNSW search parameter (entry factor) |
| `id` | string | Use existing document's vector for query |

Sources: [include/vector_query_ops.h:10-35](), [src/vector_query_ops.cpp:149-165]()

## Integration with Collection System

Vector search integrates with Typesense's collection system, supporting filtering and hybrid search.

**Collection Vector Integration**
```mermaid
graph TB
    Collection["Collection"] --> SearchInterface["Collection::search"]
    
    SearchInterface --> VectorQuery["VectorQueryOps::parse_vector_query_str"]
    SearchInterface --> HybridSearch["Hybrid Ranking Logic"]
    
    EmbedderManager["EmbedderManager"] --> TextEmbedder["TextEmbedder"]
    EmbedderManager --> RemoteEmbedder["RemoteEmbedder"]
    
    TextEmbedder --> Collection
    RemoteEmbedder --> Collection
```

Sources: [test/collection_vector_search_test.cpp:105-112](), [src/embedder_manager.cpp:5-30](), [src/text_embedder.cpp:83-133]()

---

# Page: Numeric and Range Indexing

# Numeric and Range Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/geopolygon_index.h](include/geopolygon_index.h)
- [include/numeric_range_trie.h](include/numeric_range_trie.h)
- [src/geopolygon_index.cpp](src/geopolygon_index.cpp)
- [src/numeric_range_trie.cpp](src/numeric_range_trie.cpp)
- [test/geo_filtering_old_test.cpp](test/geo_filtering_old_test.cpp)
- [test/geo_filtering_test.cpp](test/geo_filtering_test.cpp)
- [test/num_tree_test.cpp](test/num_tree_test.cpp)
- [test/numeric_range_trie_test.cpp](test/numeric_range_trie_test.cpp)

</details>



This document covers Typesense's numeric indexing system, which provides efficient range queries on numeric fields through hierarchical structures. The system is built around the `NumericTrie` and `num_tree_t` data structures, enabling fast filtering and faceting for integer, float, and geo-spatial data.

## Purpose and Architecture

Typesense employs two primary structures for numeric indexing depending on the operation:
1.  **`NumericTrie`**: A radix-based trie where each level represents 8 bits of a numeric value. It is optimized for range searches and geo-spatial queries.
2.  **`num_tree_t`**: A `std::map`-backed structure used for exact matches and range queries, often utilized within the filtering and faceting subsystems.

### NumericTrie Structure
The `NumericTrie` handles values by splitting them into positive and negative components, allowing for efficient absolute value storage in the negative trie.

```mermaid
graph TB
    subgraph "NumericTrie [include/numeric_range_trie.h]"
        NT["NumericTrie"]
        NT --> POS["positive_trie (Node*)"]
        NT --> NEG["negative_trie (Node*)"]
        NT --> ML["max_level (char)"]
    end
    
    subgraph "Node [include/numeric_range_trie.h]"
        NODE["Node"]
        NODE --> CHILDREN["children (Node*[256])"]
        NODE --> SEQ_IDS["seq_ids (void*)"]
    end
    
    subgraph "Query Interface [src/numeric_range_trie.cpp]"
        RANGE["search_range()"]
        GREATER["search_greater_than()"]
        LESS["search_less_than()"]
        GEO["search_geopoints()"]
    end
    
    POS --> NODE
    NEG --> NODE
    NT --> RANGE
    NT --> GREATER
    NT --> LESS
    NT --> GEO
```

Sources: [include/numeric_range_trie.h:8-88](), [src/numeric_range_trie.cpp:6-20]()

## NumericTrie Implementation

The `NumericTrie` uses a bit-depth control (typically 4 levels for 32-bit or 8 levels for 64-bit) to index numbers. Each level of the trie corresponds to one byte of the value.

### Range Query Logic
Range queries (`search_range`) traverse the trie to find nodes that fall within the specified bounds. If a range spans from negative to positive, the system performs a search in both `negative_trie` and `positive_trie` and merges the results using `ArrayUtils::or_scalar`.

| Range Case | Execution Logic |
| :--- | :--- |
| `low >= 0` | Search only `positive_trie`. |
| `high < 0` | Search only `negative_trie` (using absolute values). |
| `low < 0 && high >= 0` | Combine `search_less_than(abs(low))` from negative and `search_less_than(high)` from positive. |

Sources: [src/numeric_range_trie.cpp:58-136](), [src/numeric_range_trie.cpp:138-177]()

### Geo-Spatial Indexing
Geopoints are indexed in the `NumericTrie` using 64-bit S2-like cell IDs. 
- **Insertion**: `insert_geopoint` converts the coordinate into a cell ID and inserts it into the `positive_trie`. [src/numeric_range_trie.cpp:34-40]()
- **Search**: `search_geopoints` accepts a list of cell IDs (representing a radius or polygon) and retrieves matching sequence IDs. [src/numeric_range_trie.cpp:42-48]()

## num_tree_t and Exact Filtering

While `NumericTrie` is optimized for ranges, `num_tree_t` provides the backbone for numeric filtering and faceting. It maps an `int64_t` value to a list of document IDs (`void*` pointing to a compressed `ids_t` structure).

```mermaid
graph LR
    subgraph "num_tree_t [test/num_tree_test.cpp]"
        MAP["int64map: std::map&lt;int64_t, void*&gt;"]
    end

    subgraph "Operations [test/num_tree_test.cpp]"
        INSERT["insert()"]
        SEARCH["search(NUM_COMPARATOR)"]
        RANGE_S["range_inclusive_search()"]
    end

    MAP --> INSERT
    MAP --> SEARCH
    MAP --> RANGE_S
```

### Search Comparators
The `num_tree_t::search` function supports standard numeric comparators:
- `EQUALS`: Direct lookup in the map.
- `GREATER_THAN` / `GREATER_THAN_EQUALS`: Uses `lower_bound()` to iterate through all keys greater than the value.
- `LESS_THAN` / `LESS_THAN_EQUALS`: Iterates from `begin()` up to the `lower_bound()`.

Sources: [test/num_tree_test.cpp:19-44]()

## Faceting on Numeric Fields

Faceting for numeric fields is handled by `facet_index_t`. For numeric fields, Typesense can generate facet counts based on unique values or ranges.

### Facet Value Mapping
When numeric fields are faceted, their values are stringified for consistent handling in the `facet_index_t`. 
- `int32`, `int64`, `float`, and `bool` types are converted to strings using `get_stringified_value`. 
- Unique numeric values are assigned a `facet_id` for internal tracking. 

### High Cardinality Management
The system monitors numeric facets for high cardinality. If the number of unique values exceeds a threshold relative to the total document count, the system may optimize or alert via `check_for_high_cardinality`. 

## Geo-Spatial Range Queries

Typesense supports complex geo-filtering including radius-based searches and polygons.

### GeoPoint Filtering
Radius searches are performed by calculating the cell IDs that cover the search circle.
- **Example**: `loc: ([48.85, 2.30], radius: 1 km)`
- The search engine validates coordinates and radius units (km, mi, m). [test/geo_filtering_test.cpp:81-122]()

### Geopolygon Indexing
For non-circular regions, `GeoPolygonIndex` is used. This allows for precise filtering within arbitrary boundaries. The `GeoPolygonIndex` uses the S2 library to represent and query polygons.

```mermaid
graph TD
    subgraph "GeoPolygonIndex [include/geopolygon_index.h]"
        GPI["GeoPolygonIndex"]
        GPI --> INDEXER["indexer: S2RegionTermIndexer*"]
        GPI --> TERM_TO_SEQIDS["termToSeqids: unordered_map<string, void*>"]
        GPI --> SEQID_TO_POLYGONS["seqidToPolygons: unordered_map<uint32_t, vector<unique_ptr<S2Polygon>>>"]
    end

    subgraph "Operations [src/geopolygon_index.cpp]"
        ADD_POLYGON["addPolygon(coordinates, seq_id)"]
        FIND_CONTAINING["findContainingPolygonsRecords(lat, lng)"]
        REMOVE_POLYGON["removePolygon(seq_id)"]
    end

    ADD_POLYGON --> GPI
    FIND_CONTAINING --> GPI
    REMOVE_POLYGON --> GPI

    subgraph "S2 Library Components"
        S2_POLYGON["S2Polygon"]
        S2_LOOP["S2Loop"]
        S2_LATLNG["S2LatLng"]
        S2_POINT["S2Point"]
        S2_REGION_TERM_INDEXER["S2RegionTermIndexer"]
    end

    ADD_POLYGON -- "Uses" --> S2_POLYGON
    ADD_POLYGON -- "Uses" --> S2_LOOP
    ADD_POLYGON -- "Uses" --> S2_LATLNG
    ADD_POLYGON -- "Uses" --> S2_POINT
    INDEXER -- "Uses" --> S2_REGION_TERM_INDEXER
    FIND_CONTAINING -- "Uses" --> S2_LATLNG
    FIND_CONTAINING -- "Uses" --> S2_POINT
    FIND_CONTAINING -- "Uses" --> S2_POLYGON
```
- **`addPolygon`**: Converts a vector of coordinates into an `S2Loop` and then an `S2Polygon`. It then uses `S2RegionTermIndexer` to generate terms for the polygon and stores the `seq_id` in `termToSeqids`. [src/geopolygon_index.cpp:4-47]()
- **`findContainingPolygonsRecords`**: Given a latitude and longitude, it converts them to an `S2Point`. It then uses `S2RegionTermIndexer` to get query terms for the point, looks up candidate `seq_id`s in `termToSeqids`, and finally performs a precise `polygon->Contains(point)` check for validation. [src/geopolygon_index.cpp:50-88]()
- **`removePolygon`**: Removes a polygon and its associated `seq_id` from the index by iterating through its terms and removing the `seq_id` from the corresponding `ids_t` lists. [src/geopolygon_index.cpp:90-112]()

Sources: [include/geopolygon_index.h:17-49](), [src/geopolygon_index.cpp:4-112](), [test/geo_filtering_test.cpp:38-78](), [test/geo_filtering_old_test.cpp:38-78]()

## Performance and Testing

The numeric indexing system is verified through extensive unit tests covering boundary conditions and complex range intersections.

| Test Case | Target | Key Functionality |
| :--- | :--- | :--- |
| `NumericRangeTrieTest` | `NumericTrie` | Validates `search_range` with inclusive/exclusive bounds and cross-zero logic. [test/numeric_range_trie_test.cpp:41-104]() |
| `NumTreeTest` | `num_tree_t` | Tests `insert`, `remove`, and `search` operations with various comparators and iterator functionality. [test/num_tree_test.cpp:5-170]() |
| `GeoFilteringTest` | Geo Subsystem | Tests point-in-radius filtering and error handling for malformed coordinates. [test/geo_filtering_test.cpp:38-130]() |

Sources: [test/numeric_range_trie_test.cpp:41-104](), [test/num_tree_test.cpp:5-170](), [test/geo_filtering_test.cpp:38-130]()

---

# Page: Reference Joins and Multi-Collection Queries

# Reference Joins and Multi-Collection Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/collection.h](include/collection.h)
- [include/index.h](include/index.h)
- [include/join.h](include/join.h)
- [include/topster.h](include/topster.h)
- [src/collection.cpp](src/collection.cpp)
- [src/index.cpp](src/index.cpp)
- [src/join.cpp](src/join.cpp)
- [test/collection_grouping_test.cpp](test/collection_grouping_test.cpp)
- [test/collection_join_test.cpp](test/collection_join_test.cpp)
- [test/topster_test.cpp](test/topster_test.cpp)
- [test/union_test.cpp](test/union_test.cpp)

</details>



This page details how Typesense supports cross-collection reference fields, enabling "join-like" queries, `include_fields` expansion, cascade deletes, asynchronous reference backfill, and multi-collection union searches. These features allow for more complex data modeling and retrieval patterns across different collections.

## Cross-Collection Reference Fields

Typesense allows defining fields in one collection that reference documents in another collection. This establishes a relationship between documents, similar to foreign keys in relational databases.

### Schema Definition
A reference field is defined in the schema by specifying the `reference` property, which points to a field in another collection using the format `CollectionName.FieldName`.

For example, a `Customers` collection might have a `product_id` field that references the `product_id` field in a `Products` collection:
```json
{
  "name": "Customers",
  "fields": [
    {"name": "product_id", "type": "string", "reference": "Products.product_id"},
    {"name": "customer_name", "type": "string"},
    {"name": "product_price", "type": "float"}
  ]
}
```
[test/collection_join_test.cpp:125-133]()

**Constraints on Reference Fields:**
*   Wildcard fields (`product_.*`) cannot be reference fields [test/collection_join_test.cpp:52-53]().
*   Dynamic fields (`.*`) cannot be reference fields [test/collection_join_test.cpp:63-64]().
*   The `reference` value must be a string [test/collection_join_test.cpp:78-79]().
*   The reference string must be in the format `CollectionName.FieldName` [test/collection_join_test.cpp:92-93]().
*   Nested fields (e.g., `Object.object.field`) cannot be reference fields; only top-level fields of an object are allowed [test/collection_join_test.cpp:107-108]().
*   A field cannot reference a field within the same collection [test/collection_join_test.cpp:122-123]().

When a reference field is defined, Typesense automatically adds a hidden helper field named `[field_name]_sequence_id` to the schema. This field is indexed and used internally for efficient lookups during join operations [test/collection_join_test.cpp:149-151]().

### Data Flow for Reference Fields

When a document is added or updated, Typesense processes reference fields to populate these internal helper fields.

1.  **`populate_reference_helper_fields`**: This static method in the `Join` class is responsible for populating the `[field_name]_sequence_id` helper fields.
    *   It iterates through all defined `reference_fields` in the collection's schema [src/join.cpp:77-78]().
    *   For each reference field, it checks if the corresponding value exists in the incoming document [src/join.cpp:91-94]().
    *   If the referenced collection is not found and `is_async_reference` is true, a sentinel value (`Join::reference_helper_sentinel_value`) is stored in the helper field, indicating that the reference needs to be backfilled later [src/join.cpp:117-127]().
    *   If the referenced collection exists, it performs a lookup in the referenced collection to find the `seq_id` of the referenced document. This `seq_id` is then stored in the `[field_name]_sequence_id` helper field of the current document.
    *   Special handling exists for object array reference fields, where `object_array_reference_index` is used [src/index.cpp:143-146]().

**Diagram: Reference Field Population**

```mermaid
graph TD
    A[Document Ingestion] --> B{Has Reference Fields?};
    B -- Yes --> C{Call Join::populate_reference_helper_fields};
    C --> D{Iterate reference_fields in schema};
    D -- For each field --> E{Check if referenced collection exists};
    E -- No, and is_async_reference --> F[Store Join::reference_helper_sentinel_value in helper field];
    E -- No, and not async --> G[Return Error: Referenced collection not found];
    E -- Yes --> H{Lookup referenced document's seq_id in target collection};
    H --> I[Store seq_id in [field_name]_sequence_id helper field];
    I --> J[Document ready for indexing];
    B -- No --> J;
```
Sources:
*   `src/join.cpp`
*   `include/join.h`
*   `src/collection.cpp`
*   `src/index.cpp`

## Join Queries and `include_fields` Expansion

Typesense supports "join-like" behavior through the `include_fields` search parameter. This allows fetching documents from referenced collections and embedding them directly into the search results of the primary collection.

### `include_fields` Parameter
The `include_fields` parameter in a search query can specify fields from referenced collections to be included. The syntax allows for nested inclusions.

Example: `include_fields=product_id.product_name,product_id.product_description` would fetch the `product_name` and `product_description` from the `Products` collection for each `product_id` in the `Customers` collection.

### Data Flow for `include_fields`

1.  **`Collection::search`**: The main search function in `Collection` handles the `include_fields` parameter.
2.  **`Join::initialize_ref_include_exclude_fields_vec`**: This function parses the `include_fields` and `exclude_fields` parameters to build a structured representation (`ref_include_exclude_fields`) for each reference [include/join.h:125-129]().
3.  **`Join::include_references`**: This method is called for each document in the search results.
    *   It iterates through the `reference_filter_results` associated with the document [include/topster.h:37]().
    *   For each reference, it retrieves the `seq_id` from the document's helper field.
    *   It then fetches the referenced document from the target collection using its `seq_id`.
    *   The specified fields from the referenced document are extracted and embedded into the original document's JSON structure.
    *   `Join::prune_ref_doc` is used to filter out fields from the referenced document that are not explicitly included or are explicitly excluded [include/join.h:105-109]().

**Diagram: `include_fields` Expansion**

```mermaid
graph TD
    A[Search Query with include_fields] --> B{Collection::search};
    B --> C{Parse include_fields via Join::initialize_ref_include_exclude_fields_vec};
    C --> D[Execute primary search on Collection A];
    D --> E[Get search results (documents from Collection A)];
    E -- For each document --> F{Call Join::include_references};
    F --> G{Retrieve seq_id from helper field (e.g., product_id_sequence_id)};
    G --> H{Fetch referenced document from Collection B using seq_id};
    H --> I{Apply include/exclude filters via Join::prune_ref_doc};
    I --> J[Embed filtered fields from Collection B into Collection A document];
    J --> K[Return enriched search results];
```
Sources:
*   `src/collection.cpp`
*   `include/collection.h`
*   `src/join.cpp`
*   `include/join.h`
*   `include/topster.h`

## Cascade Deletes

Typesense supports cascade deletes for referenced documents. When a document is deleted, it can trigger the deletion of documents in other collections that reference it.

### Implementation Details
The `Collection::delete_document` method handles cascade deletes.
1.  It identifies all collections that reference the current collection (`referenced_in` map in `Collection` object) [src/collection.cpp:79]().
2.  For each referencing collection, it finds documents that reference the deleted document's ID.
3.  These referencing documents are then deleted, potentially triggering further cascade deletes.
4.  The `cascade_remove_node_t` struct [include/join.h:87-91]() is used to manage the graph of collections and their references during a cascade delete operation, ensuring proper locking and traversal.

## Asynchronous Reference Backfill

When a document is indexed with a reference field pointing to a collection that does not yet exist, or if the referenced document is not found, Typesense can mark this reference for asynchronous backfill.

### Process
1.  During `Join::populate_reference_helper_fields`, if `is_async_reference` is true and the referenced collection/document is unavailable, `Join::reference_helper_sentinel_value` is stored in the helper field [src/join.cpp:117-127]().
2.  These "unresolved" references are tracked.
3.  A background process or a subsequent operation can later attempt to resolve these references by looking up the referenced documents and updating the helper fields. This allows for eventual consistency in reference relationships.

## Multi-Collection Union Search

Typesense allows performing a single search query across multiple collections, effectively creating a union of results.

### `multi_search` Endpoint
The `multi_search` API endpoint is used for this purpose. It takes an array of search requests, each targeting a different collection.

### Data Flow for Union Search

1.  **`CollectionManager::multi_search`**: This method orchestrates the search across multiple collections.
2.  **Individual Collection Searches**: For each search request in the `multi_search` payload, `Collection::search` is called on the respective collection.
3.  **Result Aggregation**: The results from each individual collection search are collected.
4.  **`Union_KV`**: The `Union_KV` struct [include/topster.h:172-179]() extends the base `KV` struct to include `search_index` (identifying the original search request) and `collection_id`. This allows tracking the origin of each document in the aggregated results.
5.  **Global Topster**: A global `Topster` (a priority queue-like structure for managing top results) is used to merge and sort the results from all collections based on their relevance scores and other sorting criteria.
    *   The `Topster` can handle distinct keys across collections if `remove_duplicates` is set [include/topster.h:175]().
6.  **Pagination and Limiting**: Global pagination and limiting parameters (`page`, `per_page`, `offset`, `limit_hits`) are applied to the merged results [include/collection.h:62-67]().

**Diagram: Multi-Collection Union Search**

```mermaid
graph TD
    A[Multi-Search Request] --> B{CollectionManager::multi_search};
    B -- For each search request --> C[Call Collection::search on Collection N];
    C --> D[Collection N Search Results (KV objects)];
    D --> E[Wrap KV objects in Union_KV];
    E --> F[Add Union_KV objects to Global Topster];
    F -- After all collections searched --> G[Global Topster sorts and merges results];
    G --> H[Apply global pagination/limits];
    H --> I[Return aggregated search results];
```
Sources:
*   `src/collection.cpp`
*   `include/collection.h`
*   `src/index.cpp`
*   `include/index.h`
*   `include/topster.h`
*   `test/union_test.cpp`

## Key Classes and Structures

*   **`Collection`** (`include/collection.h`, `src/collection.cpp`): Represents a single collection. Manages its schema, documents, and search operations. Contains `reference_fields` and `referenced_in` maps to track relationships [src/collection.cpp:89-90]().
*   **`Index`** (`include/index.h`, `src/index.cpp`): The core indexing component for a collection. Stores `reference_index` and `object_array_reference_index` for efficient lookup of referenced documents [src/index.cpp:135-146]().
*   **`Join`** (`include/join.h`, `src/join.cpp`): A utility class containing static methods for handling reference field logic, including population, filtering, and cascade deletes.
    *   `populate_reference_helper_fields`: Populates the internal `_sequence_id` fields for references [include/join.h:99-103]().
    *   `include_references`: Expands referenced documents into search results [include/join.h:112-115]().
    *   `reference_info_t`: Stores metadata about a reference field (collection, field, async status, array status) [include/join.h:29-40]().
    *   `update_reference_info_t`: Used during schema updates for reference fields [include/join.h:62-67]().
    *   `ref_include_collection_names_t`: Helps parse nested `include_fields` [include/join.h:69-75]().
    *   `cascade_remove_node_t`: Used to manage the graph of collections during cascade deletes [include/join.h:87-91]().
*   **`KV`** (`include/topster.h`): Represents a key-value pair (document ID and its scores) in search results. Includes `reference_filter_results` to store information about referenced documents [include/topster.h:37]().
*   **`Union_KV`** (`include/topster.h`): Extends `KV` for multi-collection searches, adding `search_index` and `collection_id` to identify the origin of the document [include/topster.h:172-179]().
*   **`Topster`** (`include/topster.h`): A data structure (min-heap or max-heap) used to efficiently maintain the top `N` search results. Used for both single-collection and multi-collection searches.

Sources:
*   `src/collection.cpp`
*   `include/collection.h`
*   `src/index.cpp`
*   `include/index.h`
*   `src/join.cpp`
*   `include/join.h`
*   `include/topster.h`
*   `test/collection_join_test.cpp`
*   `test/union_test.cpp`
*   `test/topster_test.cpp`

---

# Page: Data Structures and Storage

# Data Structures and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TODO.md](TODO.md)
- [include/posting.h](include/posting.h)
- [include/posting_list.h](include/posting_list.h)
- [include/store.h](include/store.h)
- [src/posting.cpp](src/posting.cpp)
- [src/posting_list.cpp](src/posting_list.cpp)
- [test/collection_test.cpp](test/collection_test.cpp)
- [test/main.cpp](test/main.cpp)
- [test/posting_list_test.cpp](test/posting_list_test.cpp)
- [test/store_test.cpp](test/store_test.cpp)

</details>



This document covers Typesense's core data structures for efficient storage and retrieval, focusing on posting lists as the foundation of the inverted index system, along with the persistence layer that provides durable storage. The system employs adaptive data structures that optimize for both memory usage and query performance.

For information about how these data structures integrate with search operations, see [Text Search and ART Index](#4.1). For details about the persistence and distributed storage, see [Storage Layer and Persistence](#5.2).

## Posting Lists: Core Inverted Index Structure

Posting lists form the foundation of Typesense's inverted index, storing mappings from tokens to document IDs and their positions within documents. The system uses adaptive data structures that automatically switch between compact and full representations based on size.

### Posting List Architecture

```mermaid
graph TB
    subgraph "posting_t Interface"
        POSTING_T["posting_t"]
        IS_COMPACT["IS_COMPACT_POSTING()"]
        SET_COMPACT["SET_COMPACT_POSTING()"]
        RAW_PTR["RAW_POSTING_PTR()"]
    end
    
    subgraph "Compact Implementation"
        COMPACT_LIST["compact_posting_list_t"]
        COMPACT_DATA["id_offsets[]"]
        COMPACT_META["length, capacity, ids_length"]
    end
    
    subgraph "Full Implementation" 
        POSTING_LIST["posting_list_t"]
        ROOT_BLOCK["root_block"]
        ID_BLOCK_MAP["id_block_map"]
        BLOCK_CHAIN["block_t chain"]
    end
    
    subgraph "Block Structure"
        BLOCK_T["posting_list_t::block_t"]
        SORTED_IDS["sorted_array ids"]
        OFFSET_INDEX["sorted_array offset_index"]
        OFFSETS_ARRAY["array offsets"]
        NEXT_PTR["block_t* next"]
    end
    
    POSTING_T --> IS_COMPACT
    IS_COMPACT -->|"true"| COMPACT_LIST
    IS_COMPACT -->|"false"| POSTING_LIST
    
    COMPACT_LIST --> COMPACT_DATA
    COMPACT_LIST --> COMPACT_META
    
    POSTING_LIST --> ROOT_BLOCK
    POSTING_LIST --> ID_BLOCK_MAP
    POSTING_LIST --> BLOCK_CHAIN
    
    BLOCK_CHAIN --> BLOCK_T
    BLOCK_T --> SORTED_IDS
    BLOCK_T --> OFFSET_INDEX
    BLOCK_T --> OFFSETS_ARRAY
    BLOCK_T --> NEXT_PTR
```

The `posting_t` class provides a unified interface that automatically manages the transition between compact and full posting list formats based on a threshold of 64 elements (`COMPACT_LIST_THRESHOLD_LENGTH`).
Sources: [include/posting.h:9-12](), [include/posting.h:43-46](), [include/posting_list.h:50-77]()

### Compact Posting Lists

For small token frequencies, Typesense uses `compact_posting_list_t`, which stores data inline in a single memory allocation with format: `num_offsets, offset1..offsetn, id1 | num_offsets, offset1..offsetn, id2`.

```mermaid
graph TB
    subgraph "Compact List Memory Layout"
        HEADER["length, ids_length, capacity"]
        DATA1["num_offsets1, offset1, offset2, id1"]
        DATA2["num_offsets2, offset3, id2"]  
        DATA3["num_offsets3, offset4, offset5, offset6, id3"]
    end
    
    HEADER --> DATA1
    DATA1 --> DATA2
    DATA2 --> DATA3
    
    subgraph "Operations"
        UPSERT["upsert(id, offsets)"]
        ERASE["erase(id)"]
        CONTAINS["contains(id)"]
        TO_FULL["to_full_posting_list()"]
    end
    
    UPSERT -->|"grows beyond threshold"| TO_FULL
```

Key characteristics:
- Maximum 64 elements before conversion to full posting list.
- In-place updates with dynamic memory reallocation using `memmove` and `malloc`.
- Efficient for sparse tokens with few document occurrences.
Sources: [include/posting.h:14-41](), [src/posting.cpp:8-107](), [src/posting.cpp:136-155]()

### Full Posting Lists with Block Structure  

For larger posting lists, the system uses `posting_list_t` with a linked chain of blocks, each containing up to `BLOCK_MAX_ELEMENTS` (default 256) document IDs.

#### Block Structure

Each `posting_list_t::block_t` contains three specialized arrays:

| Array | Purpose | Class Type |
|-------|---------|-------------|
| `ids` | Document IDs | `sorted_array` |
| `offset_index` | Mapping to offset positions | `sorted_array` |
| `offsets` | Token positions within documents | `array` |

Sources: [include/posting_list.h:56-60](), [include/posting.h:46]()

#### Block Management and Splitting

When a block exceeds `BLOCK_MAX_ELEMENTS`, it automatically splits into two blocks to maintain balanced access times.

```mermaid
sequenceDiagram
    participant CLIENT as "Client"
    participant PL as "posting_list_t"
    participant BLOCK as "block_t"
    participant NEW_BLOCK as "new block_t"
    
    CLIENT->>PL: "upsert(id, offsets)"
    PL->>BLOCK: "Check capacity"
    BLOCK-->>PL: "Size >= BLOCK_MAX_ELEMENTS"
    PL->>NEW_BLOCK: "Create new block"
    PL->>PL: "split_block()"
    Note over PL: "Distribute elements evenly"
    PL->>PL: "Update id_block_map"
    PL-->>CLIENT: "Success"
```

The `id_block_map` maintains partial random access by mapping the last ID of each block to the block pointer, enabling efficient `skip_to` operations.
Sources: [include/posting_list.h:122-130](), [src/posting_list.cpp:376-446](), [src/posting_list.cpp:447-498]()

## Posting List Operations

### Insertion and Updates

The `upsert` operation handles both new insertions and updates to existing document IDs. For full posting lists, the system locates the appropriate block using `id_block_map.lower_bound(id)` and handles in-place updates when the offset count remains the same.
Sources: [src/posting.cpp:247-288](), [src/posting_list.cpp:10-137]()

### Iteration and Traversal

The `posting_list_t::iterator_t` provides efficient traversal with decompressed arrays for performance. It caches uncompressed `ids`, `offset_index`, and `offsets` pointers to avoid repeated decompression overhead during tight search loops.
Sources: [include/posting_list.h:79-117](), [src/posting_list.cpp:991-1004]()

## Set Operations on Posting Lists

Posting lists support efficient set operations for query processing, with optimized implementations for intersection and union.

### Intersection Operations

The `intersect` methods provide high-performance AND operations between multiple posting lists. The system uses specialized functions for different list counts, such as `equals2()` and `advance_non_largest2()` for two-list intersections.
Sources: [src/posting_list.cpp:708-756](), [include/posting_list.h:188-195]()

### Filtering and Context Operations

Posting lists integrate with filter results through `result_iter_state_t`. This structure tracks `excluded_result_ids` and `filter_ids` to skip documents that do not match the filter criteria or have been excluded (e.g., in a "NOT" query).
Sources: [include/posting_list.h:13-44](), [src/posting_list.cpp:794-809]()

## ID Lists (id_list_t and ids_t)

Typesense also utilizes `id_list_t` and `ids_t` for storing simple lists of document IDs without positions. These are used for operations like filtering where only document presence is required. Similar to posting lists, these support a compact representation (`compact_id_list_t`) for small sets.
Sources: [include/id_list.h:13-32](), [include/ids_t.h:13-41]()

## Storage Layer and Persistence

Typesense uses RocksDB as its underlying key-value store for persistence. The `Store` class abstracts RocksDB operations, providing methods for batch writes, scans, and Raft-compatible snapshots.

### Storage Abstraction (Store)

```mermaid
graph LR
    subgraph "Persistence Layer"
        STORE["Store"]
        RDB["rocksdb::DB"]
        WAL["Write Ahead Log"]
        BATCH["rocksdb::WriteBatch"]
    end
    
    subgraph "Key Types"
        DOC_KEY["Document Data"]
        SEQ_KEY["Sequence ID"]
        META_KEY["Metadata"]
    end
    
    STORE --> RDB
    STORE --> WAL
    RDB --> DOC_KEY
    RDB --> SEQ_KEY
    RDB --> META_KEY
    STORE -.-> BATCH
```

Key persistence features:
- **Batching**: Uses `rocksdb::WriteBatch` for atomic insertions.
- **Replication Support**: Provides `get_updates_since()` to retrieve WAL entries for follower synchronization.
- **Snapshots**: Supports `create_check_point()` for Raft snapshotting.
Sources: [include/store.h:54-130](), [test/store_test.cpp:6-119](), [TODO.md:99]()

For details on how the storage layer manages Raft logs and snapshots, see [Storage Layer and Persistence](#5.2).

---

# Page: Posting Lists and Inverted Index

# Posting Lists and Inverted Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/array.h](include/array.h)
- [include/array_base.h](include/array_base.h)
- [include/array_utils.h](include/array_utils.h)
- [include/id_list.h](include/id_list.h)
- [include/ids_t.h](include/ids_t.h)
- [include/or_iterator.h](include/or_iterator.h)
- [include/posting.h](include/posting.h)
- [include/posting_list.h](include/posting_list.h)
- [include/sorted_array.h](include/sorted_array.h)
- [src/array.cpp](src/array.cpp)
- [src/array_base.cpp](src/array_base.cpp)
- [src/array_utils.cpp](src/array_utils.cpp)
- [src/id_list.cpp](src/id_list.cpp)
- [src/ids_t.cpp](src/ids_t.cpp)
- [src/or_iterator.cpp](src/or_iterator.cpp)
- [src/posting.cpp](src/posting.cpp)
- [src/posting_list.cpp](src/posting_list.cpp)
- [src/sorted_array.cpp](src/sorted_array.cpp)
- [test/array_test.cpp](test/array_test.cpp)
- [test/array_utils_test.cpp](test/array_utils_test.cpp)
- [test/id_list_test.cpp](test/id_list_test.cpp)
- [test/or_iterator_test.cpp](test/or_iterator_test.cpp)
- [test/posting_list_test.cpp](test/posting_list_test.cpp)
- [test/sorted_array_test.cpp](test/sorted_array_test.cpp)

</details>



This document describes Typesense's implementation of posting lists, which form the core data structure for its inverted index. Posting lists store mappings from terms to document IDs and token positions, enabling efficient text search and phrase queries.

For information about how posting lists integrate with ART trees for string indexing, see [Text Search and ART Index](#4.1). For details on numeric field indexing, see [Numeric and Range Indexing](#4.5).

## Purpose and Architecture

Posting lists in Typesense implement an inverted index where each unique term maps to a list of documents containing that term, along with the positions where the term appears within each document. The implementation uses an adaptive approach with two formats:

- **Compact posting lists** for small term frequencies (≤64 elements).
- **Full posting lists** with block-based organization for larger term frequencies.

This hybrid approach optimizes both memory usage and query performance across different term distribution patterns.

### System Overview

```mermaid
graph TB
    subgraph "Inverted Index Layer"
        ART["ART Tree"] --> PostingWrapper["posting_t wrapper"]
        PostingWrapper --> CompactList["compact_posting_list_t"]
        PostingWrapper --> FullList["posting_list_t"]
    end
    
    subgraph "Document Processing"
        Token["Token: 'laptop'"] --> DocIDs["Doc IDs: [101, 205, 403]"]
        DocIDs --> Positions["Positions: [[1,5], [2], [1,3,7]]"]
    end
    
    subgraph "Storage Formats"
        CompactList --> CompactData["Flat array: [2,1,5,101, 1,2,205, 3,1,3,7,403]"]
        FullList --> BlockChain["Block chain with sorted_arrays"]
    end
    
    subgraph "Query Operations"
        BlockChain --> Iterator["posting_list_t::iterator_t"]
        Iterator --> Merge["merge() operations"]
        Iterator --> Intersect["intersect() operations"]
    end
    
    Token --> PostingWrapper
    Positions --> CompactData
    Positions --> BlockChain
```

Sources: [include/posting.h:43-118](), [include/posting_list.h:50-189](), [src/posting_list.cpp:448-498]()

## Data Structures

### Compact Posting Lists

For small posting lists, Typesense uses `compact_posting_list_t` which stores data in a flat array format to minimize memory overhead.

```mermaid
graph TD
    subgraph "compact_posting_list_t Structure"
        Header["length: 15<br/>ids_length: 3<br/>capacity: 20"]
        Array["id_offsets[] array"]
    end
    
    subgraph "Array Layout"
        Entry1["2,1,5,101"] --> Entry2["1,2,205"]
        Entry2 --> Entry3["3,1,3,7,403"]
    end
    
    subgraph "Entry Format"
        NumOffsets["num_offsets"] --> Offsets["offset1, offset2, ..."]
        Offsets --> DocID["document_id"]
    end
    
    Header --> Array
    Array --> Entry1
    Entry1 -.-> NumOffsets
```

The compact format stores each entry as: `[num_offsets, offset1, offset2, ..., offsetN, document_id]`. This is defined in [include/posting.h:14-21]().

Sources: [include/posting.h:14-41](), [src/posting.cpp:8-107]()

### Full Posting Lists

When posting lists exceed the compact threshold (`COMPACT_LIST_THRESHOLD_LENGTH = 64` [include/posting.h:45]()), they convert to the full `posting_list_t` format with block-based organization.

```mermaid
graph TD
    subgraph "posting_list_t Structure"
        RootBlock["root_block"]
        BlockMap["id_block_map<br/>std::map<last_id_t, block_t*>"]
        MaxElements["BLOCK_MAX_ELEMENTS"]
    end
    
    subgraph "Block Chain"
        Block1["block_t"] --> Block2["block_t"]
        Block2 --> Block3["block_t"]
        Block3 --> BlockN["..."]
    end
    
    subgraph "block_t Contents"
        IDs["sorted_array ids"]
        OffsetIndex["sorted_array offset_index"]
        Offsets["array offsets"]
        Next["block_t* next"]
    end
    
    RootBlock --> Block1
    BlockMap --> Block1
    BlockMap --> Block2
    BlockMap --> Block3
    Block1 -.-> IDs
```

Each `block_t` contains:
- `sorted_array ids`: Document IDs in sorted order [include/posting_list.h:57]().
- `sorted_array offset_index`: Maps from ID index to position in offsets array [include/posting_list.h:58]().
- `array offsets`: Token positions (not necessarily sorted) [include/posting_list.h:59]().
- `block_t* next`: Pointer to next block in chain [include/posting_list.h:62]().

Sources: [include/posting_list.h:56-77](), [src/posting_list.cpp:218-231]()

### ID List and Sorted Arrays

The `id_list_t` is a simplified version of the posting list that only stores IDs without positions [src/id_list.cpp:210-214](). Both structures rely on `sorted_array` for compressed integer storage using Frame-of-Reference (FOR) encoding [src/sorted_array.cpp:12-20]().

The `sorted_array` provides:
- `append(value)`: Adds an ID, re-encoding if out of order [src/sorted_array.cpp:23-41]().
- `indexOf(value)`: Fast lookup using binary search [src/sorted_array.cpp:102-115]().
- `lower_bound_search()`: Core search primitive for skipping [src/sorted_array.cpp:148-174]().

Sources: [src/sorted_array.cpp:5-115](), [src/id_list.cpp:210-261]()

## Core Operations

### Upsert Operations

The posting list supports efficient updates handled by `posting_t::upsert` [include/posting.h:79](), which delegates based on format.

```mermaid
flowchart TD
    Start["upsert(id, offsets)"] --> CheckFormat{"IS_COMPACT_POSTING?"}
    
    CheckFormat -->|Yes| CompactUpsert["compact_posting_list_t::upsert()"]
    CheckFormat -->|No| FullUpsert["posting_list_t::upsert()"]
    
    CompactUpsert --> CheckCapacity{"Capacity sufficient?"}
    CheckCapacity -->|Yes| InlineUpdate["In-place update"]
    CheckCapacity -->|No| CheckThreshold{"Exceeds threshold?"}
    
    CheckThreshold -->|Yes| Convert["Convert to posting_list_t"]
    CheckThreshold -->|No| Expand["Expand compact list"]
    
    Convert --> FullUpsert
    Expand --> InlineUpdate
    
    FullUpsert --> FindBlock["Locate target block"]
    FindBlock --> CheckBlockSize{"Block full?"}
    
    CheckBlockSize -->|No| BlockUpsert["block_t::upsert()"]
    CheckBlockSize -->|Yes| SplitBlock["Split block and upsert"]
    
    BlockUpsert --> UpdateMap["Update id_block_map"]
    SplitBlock --> UpdateMap
```

Sources: [src/posting.cpp:4-107](), [src/posting_list.cpp:10-137](), [src/posting_list.cpp:448-498]()

### Block Management

When blocks exceed `BLOCK_MAX_ELEMENTS` (default 256 [include/posting.h:46]()), the system triggers `split_block` [src/posting_list.cpp:376-446]().

- **Splitting**: Divides a full block into two, updating the `id_block_map` [src/posting_list.cpp:376-446]().
- **Merging**: When elements are removed via `erase`, adjacent blocks may be combined using `merge_adjacent_blocks` to maintain density [src/posting_list.cpp:233-366]().

Sources: [src/posting_list.cpp:376-446](), [src/posting_list.cpp:233-366]()

## Iterator and OR Merge

### Iterator Interface

The `posting_list_t::iterator_t` provides efficient traversal. It uncompresses blocks into local caches for performance during hot loops [include/posting_list.h:91-93]().

- `skip_to(id)`: Uses the `id_block_map` to jump to the relevant block and then performs a binary search within the block [src/id_list.cpp:139-167](), [src/posting_list.cpp:1083-1120]().

Sources: [include/posting_list.h:79-117](), [src/id_list.cpp:33-167](), [src/posting_list.cpp:909-1120]()

### Or Iterator

The `or_iterator_t` takes multiple `posting_list_t::iterator_t` instances and returns a unique, sorted union of IDs [include/or_iterator.h:10-18]().

```mermaid
graph TD
    subgraph "or_iterator_t Operations"
        Next["next()"] --> FindSmallest["advance_smallest()"]
        FindSmallest --> Skip["skip_to(id) on children"]
    end
    
    subgraph "Multi-way Merge"
        Iter1["posting_list_t::iterator_t A (ID: 10)"]
        Iter2["posting_list_t::iterator_t B (ID: 15)"]
        Iter3["posting_list_t::iterator_t C (ID: 10)"]
        Result["Current ID: 10"]
    end
    
    Iter1 --> Result
    Iter3 --> Result
```

The `or_iterator_t::advance_smallest()` function is responsible for advancing the iterators to find the next smallest unique ID across all contained posting lists [src/or_iterator.cpp:120-144]().

Sources: [src/or_iterator.cpp:99-144](), [include/or_iterator.h:10-59]()

## Merge and Intersection Operations

### Intersection Logic

Typesense provides specialized intersection logic for AND queries.

- **Two-way Intersection**: Optimized via `at_end2`, `equals2`, and `advance_non_largest2` [src/or_iterator.cpp:15-32](), [src/or_iterator.cpp:81-93]().
- **Block Intersector**: The `block_intersector_t` optimizes multi-list intersections by sorting posting lists by their block counts, processing the rarest terms first [include/posting.h:48-74](). The `posting_t::block_intersector_t::intersect` method [include/posting.h:122-137]() uses iterators to perform the intersection.

Sources: [src/or_iterator.cpp:4-93](), [include/posting.h:48-74](), [include/posting.h:122-137]()

### Result State Management

The `result_iter_state_t` structure [include/posting_list.h:13-44]() manages the state of filtering and exclusion during iteration, allowing the engine to skip document IDs that are already excluded or don't match active filters. The `or_iterator_t::take_id` function [src/or_iterator.cpp:173-216]() uses this state to determine if an ID should be included in the final result.

Sources: [include/posting_list.h:13-44](), [src/or_iterator.cpp:173-216]()

## Array Utilities

The `ArrayUtils` class provides low-level scalar operations for sorted arrays:
- `and_scalar`: Standard intersection [src/array_utils.cpp:4-37]().
- `or_scalar`: Union with duplicate removal [src/array_utils.cpp:40-103]().
- `exclude_scalar`: Set difference [src/array_utils.cpp:105-152]().
- `skip_index_to_id`: Efficiently finds the index of an ID in a sorted array, or the insertion point if not found [src/array_utils.cpp:154-181]().

Sources: [src/array_utils.cpp:4-181]()

---

# Page: Storage Layer and Persistence

# Storage Layer and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TODO.md](TODO.md)
- [api_tests/tests/alias_async_reference_replay.test.ts](api_tests/tests/alias_async_reference_replay.test.ts)
- [bazel/braft/0002_ipv6.patch](bazel/braft/0002_ipv6.patch)
- [include/batched_indexer.h](include/batched_indexer.h)
- [include/file_utils.h](include/file_utils.h)
- [include/store.h](include/store.h)
- [include/threadpool.h](include/threadpool.h)
- [src/batched_indexer.cpp](src/batched_indexer.cpp)
- [src/file_utils.cpp](src/file_utils.cpp)
- [test/batched_indexer_test.cpp](test/batched_indexer_test.cpp)
- [test/collection_test.cpp](test/collection_test.cpp)
- [test/main.cpp](test/main.cpp)
- [test/raft_server_test.cpp](test/raft_server_test.cpp)
- [test/store_test.cpp](test/store_test.cpp)

</details>



## Purpose and Scope

The Storage Layer and Persistence system provides a unified abstraction over RocksDB for durable data storage in Typesense. This layer handles document persistence, metadata storage, Write-Ahead Logging (WAL), replication support, and storage optimization features. The `Store` class serves as the primary interface between Typesense's in-memory data structures and the underlying RocksDB key-value store.

For information about the in-memory data structures that use this storage layer, see [Posting Lists and Inverted Index](#5.1). For details about how collections and indexes coordinate with storage, see [Collection and Index System](#2.1).

## Storage Architecture Overview

The storage layer is built around a single `Store` class that wraps RocksDB functionality and provides Typesense-specific features like replication support and batch operations. It is utilized by the `CollectionManager` for metadata and the `BatchedIndexer` for persisting incoming Raft log entries.

```mermaid
graph TB
    subgraph "Application Layer"
        CollectionManager["CollectionManager"]
        Collection["Collection"]
        BatchedIndexer["BatchedIndexer"]
        Analytics["AnalyticsManager"]
    end
    
    subgraph "Storage Abstraction Layer"
        Store["Store Class"]
        UInt64AddOperator["UInt64AddOperator<br/>(Merge Operator)"]
        WriteBatch["rocksdb::WriteBatch"]
    end
    
    subgraph "RocksDB Layer"
        RocksDB["RocksDB Engine"]
        WAL["Write-Ahead Log"]
        SSTFiles["SST Files"]
        MemTable["MemTable"]
    end
    
    subgraph "File System"
        StateDir["State Directory"]
        CheckPoints["Checkpoint Files"]
        Snapshots["Snapshot Files"]
    end
    
    CollectionManager --> Store
    Collection --> Store
    BatchedIndexer --> Store
    Analytics --> Store
    
    Store --> UInt64AddOperator
    Store --> WriteBatch
    Store --> RocksDB
    
    RocksDB --> WAL
    RocksDB --> SSTFiles
    RocksDB --> MemTable
    
    RocksDB --> StateDir
    Store --> CheckPoints
    Store --> Snapshots
```

Sources: [include/store.h:54-130](), [include/store.h:28-43](), [src/batched_indexer.cpp:8-16]()

## Store Class Interface

The `Store` class provides a comprehensive interface for storage operations, with methods designed specifically for Typesense's search engine requirements.

```mermaid
graph TB
    subgraph "Store Class Methods"
        subgraph "Basic Operations"
            Insert["insert(key, value)"]
            Get["get(key, value)"]
            Remove["remove(key)"]
            Contains["contains(key)"]
        end
        
        subgraph "Batch Operations"
            BatchWrite["batch_write(WriteBatch)"]
            Increment["increment(key, value)"]
        end
        
        subgraph "Scanning Operations"
            Scan["scan(prefix, upper_bound)"]
            ScanFill["scan_fill(start, end, values)"]
            GetIterator["get_iterator()"]
        end
        
        subgraph "Replication Support"
            GetUpdatesSince["get_updates_since(seq_num, max_updates)"]
            GetLatestSeqNumber["get_latest_seq_number()"]
        end
        
        subgraph "Management Operations"
            Flush["flush()"]
            CompactAll["compact_all()"]
            CreateCheckPoint["create_check_point(path)"]
            DeleteRange["delete_range(begin, end)"]
            Reload["reload(clear_state, snapshot_path)"]
        end
    end
    
    subgraph "RocksDB Operations"
        RocksDBPut["rocksdb::DB::Put()"]
        RocksDBGet["rocksdb::DB::Get()"]
        RocksDBDelete["rocksdb::DB::Delete()"]
        RocksDBWrite["rocksdb::DB::Write()"]
        RocksDBNewIterator["rocksdb::DB::NewIterator()"]
        RocksDBFlush["rocksdb::DB::Flush()"]
    end
    
    Insert --> RocksDBPut
    Get --> RocksDBGet
    Remove --> RocksDBDelete
    BatchWrite --> RocksDBWrite
    Scan --> RocksDBNewIterator
    GetIterator --> RocksDBNewIterator
    Flush --> RocksDBFlush
```

Sources: [include/store.h:84-129](), [src/store.cpp:66-120]()

## RocksDB Configuration and Options

The `Store` class configures RocksDB with specific options optimized for search engine workloads, including write buffer management, compression (Snappy), and WAL settings.

| Configuration Parameter | Default Value | Purpose |
|------------------------|---------------|---------|
| `write_buffer_size` | 4 MB | Controls memory usage for write operations [src/store.cpp:11]() |
| `max_write_buffer_number` | 2 | Limits number of write buffers [src/store.cpp:12]() |
| `max_log_file_size` | 4 MB | Maximum size for WAL files [src/store.cpp:16]() |
| `keep_log_file_num` | 5 | Number of WAL files to retain [src/store.cpp:17]() |
| `wal_ttl_secs` | 24 hours | TTL for WAL entries [src/store.cpp:23]() |
| `wal_size_mb` | 1024 MB | Maximum WAL size [src/store.cpp:24]() |
| `disable_wal` | true | WAL disabled for master writes (Raft's WAL is used) [src/store.cpp:28]() |

The `Store` constructor initializes these parameters:

```cpp
Store(const std::string & state_dir_path,
      const size_t wal_ttl_secs = 24*60*60,
      const size_t wal_size_mb = 1024,
      bool disable_wal = true,
      int32_t ttl=0,
      size_t write_buffer_size = 4*1048576,
      size_t max_write_buffer_number = 2,
      size_t max_log_file_size = 4*1048576,
      size_t keep_log_file_num = 5);
```

Sources: [include/store.h:72-80](), [src/store.cpp:3-32]()

## Persistence Features

### Merge Operations

The storage layer implements a custom `UInt64AddOperator` that enables atomic increment operations for analytics counters and other numeric aggregations.

```mermaid
graph LR
    subgraph "Merge Operation Flow"
        ClientIncrement["Store::increment(key, value)"]
        MergeOperator["UInt64AddOperator::Merge"]
        ExistingValue["Existing Value<br/>(Deserialized)"]
        NewValue["New Value<br/>(Serialized Sum)"]
        RocksDBMerge["rocksdb::DB::Merge()"]
    end
    
    ClientIncrement --> RocksDBMerge
    RocksDBMerge --> MergeOperator
    MergeOperator --> ExistingValue
    MergeOperator --> NewValue
```

The merge operator deserializes existing values using `StringUtils::deserialize_uint32_t`, performs addition, and serializes the result back to storage atomically.

Sources: [include/store.h:28-43](), [src/store.cpp:152-155]()

### Checkpoints and Snapshots

The `Store` class supports creating consistent snapshots for backup and Raft log compaction through RocksDB's checkpoint functionality.

```cpp
rocksdb::Status create_check_point(rocksdb::Checkpoint** checkpoint_ptr, 
                                   const std::string& db_snapshot_path);
```

This enables point-in-time recovery and efficient data transfer between nodes in a distributed setup. The `reload` function can then restore a store from a specific snapshot path.

Sources: [include/store.h:114](), [src/store.cpp:218-223](), [src/store.cpp:193-214]()

## BatchedIndexer and Log Persistence

The `BatchedIndexer` coordinates the persistence of committed log entries from the Raft consensus layer. It enqueues requests, serializes them to the `Store`, and then processes them using a thread pool.

```mermaid
sequenceDiagram
    participant Raft as "Raft Write Thread"
    participant BI as "BatchedIndexer"
    participant ST as "Store"
    participant TP as "Worker Threads"

    Raft->>BI: enqueue(req, res)
    BI->>ST: insert(request_chunk_key, req->to_json())
    BI->>BI: Check if req is complete
    BI->>TP: Dispatch req->start_ts to worker queue
    TP->>ST: scan(req_key_prefix)
    TP->>TP: Execute Request Handler
```

- **Prefixing**: Requests are stored with keys prefixed by `RAFT_REQ_LOG_PREFIX` (e.g., `$RL_`) and the request timestamp. [include/batched_indexer.h:141](), [src/batched_indexer.cpp:87-92]()
- **Chunking**: Large requests are split into chunks and stored sequentially to handle partial JSON documents. [include/batched_indexer.h:22-23](), [src/batched_indexer.cpp:76-84]()
- **Request State Management**: The `BatchedIndexer` maintains a `req_res_map` to track the state of ongoing requests, including their chunks, completion status, and associated HTTP request/response objects. This map is crucial for handling streaming requests and ensuring all parts of a request are processed. [include/batched_indexer.h:77]()
- **Serialization and Deserialization**: The `BatchedIndexer` can serialize its internal state (including `req_res_map`) to JSON and load it back. This is vital for Raft snapshots and restarts, allowing the indexer to resume processing from a consistent state. [include/batched_indexer.h:162-164](), [src/batched_indexer.cpp:96-100]()
- **Dependency Management**: The `BatchedIndexer` handles dependencies between requests, especially for operations involving aliases or references. It uses `reference_q` and `collection_request_tails` to ensure requests are processed in the correct order, preventing race conditions and maintaining data integrity. [include/batched_indexer.h:65-71](), [src/batched_indexer.cpp:106-127]()

Sources: [src/batched_indexer.cpp:49-144](), [include/batched_indexer.h:11-145](), [test/raft_server_test.cpp:75-129](), [test/batched_indexer_test.cpp:130-172]()

## Replication and Write-Ahead Logging

### Sequence-Based Replication

The storage layer provides replication support through sequence number tracking and WAL replay capabilities via `GetUpdatesSince`.

```mermaid
sequenceDiagram
    participant Primary as "Primary Store"
    participant Replica as "Replica Store"
    participant WAL as "RocksDB WAL"
    
    Note over Primary,WAL: Write Operation
    Primary->>WAL: Write operation logged (if disable_wal=false)
    Primary->>Primary: get_latest_seq_number()
    
    Note over Primary,Replica: Replication Flow
    Replica->>Primary: get_updates_since(last_seq_num, max_updates)
    Primary->>WAL: Read TransactionLogIterator since sequence
    Primary->>Replica: Return std::vector of serialized WriteBatches
    Replica->>Replica: Apply WriteBatch via Store::batch_write()
```

The `get_updates_since()` method retrieves incremental changes from a specific sequence number using `rocksdb::TransactionLogIterator`, enabling efficient replication.

Sources: [src/store.cpp:162-214](), [test/store_test.cpp:6-119]()

### WAL Management

Write-Ahead Logging configuration:
- WAL entries are retained for 24 hours by default (`wal_ttl_secs`). [src/store.cpp:23]()
- The replica uses native RocksDB WAL, while the master typically disables it to use Raft's log. [src/store.cpp:28]()
- If requested sequence numbers are too old, `get_updates_since` returns an error indicating WAL expiration. [src/store.cpp:189-196]()

Sources: [src/store.cpp:162-214](), [test/store_test.cpp:121-140]()

## Storage Operations and Patterns

### Range Operations

The storage layer provides several scanning and range operation methods:

- `scan()`: Returns a `rocksdb::Iterator` positioned at a prefix. [src/store.cpp:121-130]()
- `scan_fill()`: Bulk retrieval of values into a vector for a given range. [src/store.cpp:138-150]()
- `delete_range()`: Efficient deletion of key ranges using `db->DeleteRange`. [src/store.cpp:225-228]()
- `compact_range()`: Manual compaction of specific key ranges. [src/store.cpp:230-233]()

### Thread Safety

The `Store` class uses a shared mutex (`std::shared_mutex`) to protect the RocksDB handle assignment (during `reload` or `close`) while allowing concurrent read/write operations on the underlying DB handle, which is itself thread-safe.

```cpp
mutable std::shared_mutex mutex;
```

Sources: [include/store.h:64](), [src/store.cpp:67](), [src/store.cpp:100]()

## Error Handling and Status Management

The storage layer defines custom status codes for operation results:

```cpp
enum StoreStatus {
    FOUND,
    NOT_FOUND,
    ERROR
};
```

The `get()` method returns `StoreStatus` to distinguish between missing keys and actual errors, enabling proper error handling in higher-level components like the `CollectionManager`.

Sources: [include/store.h:45-49](), [src/store.cpp:99-113]()

---

# Page: System Components

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/analytics_manager.h](include/analytics_manager.h)
- [include/string_utils.h](include/string_utils.h)
- [src/analytics_manager.cpp](src/analytics_manager.cpp)
- [src/string_utils.cpp](src/string_utils.cpp)
- [test/analytics_manager_test.cpp](test/analytics_manager_test.cpp)
- [test/string_utils_test.cpp](test/string_utils_test.cpp)

</details>





This document covers the supporting system components in Typesense that provide analytics functionality, text processing utilities, and system maintenance. These components serve the core search engine by handling event tracking, data analysis, string manipulation, and resource monitoring.

For information about core search functionality, see [Search and Query Features](#4). For storage-related components, see [Data Structures and Storage](#5).

## Analytics Manager System

The `AnalyticsManager` is a singleton class that provides comprehensive analytics capabilities for tracking search behavior, document interactions, and query patterns. It manages analytics rules, processes events, and handles data persistence across distributed nodes. It interacts with `DocAnalytics` and `SearchAnalytics` to process different types of events and persists them to a dedicated analytics store.

For details, see [Analytics and Event Management](#6.1).

### Analytics Manager Architecture

```mermaid
graph TB
    subgraph "External Events"
        ClientEvents["Client Events<br/>(via HTTP API)"]
        InternalEvents["Internal Events<br/>(search_internal_event_t)"]
    end
    
    subgraph "AnalyticsManager"
        AM["AnalyticsManager::get_instance()"]
        RulesMap["rules_map<br/>(std::unordered_map)"]
        EventCache["external_events_cache<br/>(LRU::Cache)"]
        RateLimit["analytics_minute_rate_limit"]
    end
    
    subgraph "Analytics Processors"
        DA["DocAnalytics::get_instance()"]
        SA["SearchAnalytics::get_instance()"]
    end
    
    subgraph "Storage Layer"
        MainStore["Store (Main DB)"]
        AnalyticsStore["Store (Analytics DB)"]
    end
    
    subgraph "Replication"
        Raft["ReplicationState (Raft Server)"]
    end
    
    ClientEvents --> AM
    InternalEvents --> AM
    AM --> RulesMap
    AM --> EventCache
    AM --> DA
    AM --> SA
    
    DA --> MainStore
    SA --> MainStore
    AM --> AnalyticsStore
    AM --> Raft
    AM -- "persist_db_events()" --> Raft
    AM -- "persist_analytics_db_events()" --> Raft
```

Sources: [include/analytics_manager.h:24-55](), [src/analytics_manager.cpp:11-109](), [src/analytics_manager.cpp:111-160]()

## String Processing Utilities

The `StringUtils` class provides a comprehensive set of string manipulation and validation functions essential for search operations, query parsing, and data processing. It utilizes ICU for Unicode normalization.

For details, see [String Processing and Utilities](#6.2).

### String Utilities Organization

```mermaid
graph TB
    subgraph "StringUtils Class"
        SU["StringUtils"]
        NFKD["icu::Normalizer2"]
    end
    
    subgraph "Parsing Functions"
        Split["split()"]
        ParseQS["parse_query_string()"]
        SplitBT["split_list_with_backticks()"]
        SplitFacet["split_facet()"]
    end
    
    subgraph "Validation Functions"
        IntVal["is_integer()"]
        FloatVal["is_float()"]
        UInt32Val["is_uint32_t()"]
        UInt64Val["is_uint64_t()"]
        Int64Val["is_int64_t()"]
        PositiveIntVal["is_positive_integer()"]
    end
    
    subgraph "Encoding & Crypto"
        URL["url_decode()"]
        B64["base64_encode()"]
        Hash["hash_sha256()"]
        HMAC["hmac()"]
        Str2Hex["str2hex()"]
    end

    subgraph "Manipulation"
        Trim["trim()"]
        Join["join()"]
        ReplaceAll["replace_all()"]
        EraseChar["erase_char()"]
        UnicodeNFKD["unicode_nfkd()"]
    end
    
    SU --> Split
    SU --> ParseQS
    SU --> SplitBT
    SU --> SplitFacet
    SU --> IntVal
    SU --> FloatVal
    SU --> UInt32Val
    SU --> UInt64Val
    SU --> Int64Val
    SU --> PositiveIntVal
    SU --> URL
    SU --> B64
    SU --> Hash
    SU --> HMAC
    SU --> Str2Hex
    SU --> Trim
    SU --> Join
    SU --> ReplaceAll
    SU --> EraseChar
    SU --> UnicodeNFKD
    NFKD --> SU
```

Sources: [include/string_utils.h:19-388](), [src/string_utils.cpp:1-210]()

## System Utilities and Housekeeping

Beyond analytics and strings, Typesense includes components for system health monitoring and background maintenance.

### HouseKeeper and Resource Monitoring

The `HouseKeeper` manages background tasks such as database compaction, auth key expiration, and monitoring in-flight queries. It works with `cached_resource_stat_t` to ensure the system does not exceed resource limits.

| Component | Responsibility | Key Methods |
|-----------|----------------|-------------|
| `HouseKeeper` | Background maintenance and query logging | `run()`, `log_bad_queries()`, `add_req()` |
| `cached_resource_stat_t` | Monitoring disk and memory usage | `has_enough_resources()`, `get_resource_status()` |
| `SystemMetrics` | Fetching OS-level metrics | `get_proc_memory_active_bytes()`, `get_memory_used_bytes()` |

```mermaid
graph LR
    subgraph "Maintenance Loop"
        HK["HouseKeeper::run()"]
        Compaction["Store::compact_all()"]
        AuthHK["AuthManager::do_housekeeping()"]
    end
    
    subgraph "Resource Guard"
        CRS["cached_resource_stat_t"]
        Metrics["SystemMetrics"]
    end
    
    HK --> Compaction
    HK --> AuthHK
    HK --> CRS
    CRS --> Metrics
    HK -- "logs bad queries if" --> CRS
```

Sources: [src/housekeeper.cpp:6-56](), [src/cached_resource_stat.cpp:7-28](), [include/housekeeper.h:7-69]()

### Performance and Threading Considerations

Both analytics and string processing components are designed for high-throughput operations:

- **AnalyticsManager** uses shared mutexes (`std::shared_mutex`) for concurrent read access and exclusive write access during event processing [include/analytics_manager.h:26-27]().
- **Rate limiting** prevents analytics event flooding using an LRU cache with configurable limits [src/analytics_manager.cpp:176-196]().
- **Housekeeping** runs on a dedicated thread, performing resource-intensive tasks like compaction based on configurable intervals [src/housekeeper.cpp:36-44]().
- **Unicode processing** is thread-safe using ICU normalizer instances initialized during `StringUtils` construction [src/string_utils.cpp:13-16]().

Sources: [src/analytics_manager.cpp:59-109](), [src/housekeeper.cpp:16-55](), [include/string_utils.h:22-24]()

---

# Page: Analytics and Event Management

# Analytics and Event Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api_tests/tests/analytics.test.ts](api_tests/tests/analytics.test.ts)
- [api_tests/tests/migrate.test.ts](api_tests/tests/migrate.test.ts)
- [include/analytics_manager.h](include/analytics_manager.h)
- [include/count_min_sketch.h](include/count_min_sketch.h)
- [include/loglogbeta.h](include/loglogbeta.h)
- [include/search_analytics.h](include/search_analytics.h)
- [src/analytics_manager.cpp](src/analytics_manager.cpp)
- [src/search_analytics.cpp](src/search_analytics.cpp)
- [test/analytics_manager_test.cpp](test/analytics_manager_test.cpp)

</details>



This document covers Typesense's analytics and event management system, which provides comprehensive tracking and analysis of search behavior, document interactions, and user activities. The system enables collection of both automated search analytics and custom user events, with configurable rules for aggregation and storage.

For information about search operations and query processing, see [Search and Query Features](#4). For details about data persistence mechanisms, see [Storage Layer and Persistence](#5.2).

## Purpose and Overview

The analytics system in Typesense serves two primary functions:

1.  **Automatic search analytics** - Captures search queries, popular queries, and no-hits queries without manual event sending.
2.  **Custom event tracking** - Allows applications to send custom events for document clicks, user interactions, and business-specific metrics.

The system is built around a flexible rule-based architecture where administrators define analytics rules that specify what events to track, how to aggregate them, and where to store the results.

**Core Architecture Overview**

```mermaid
graph TB
    subgraph "Analytics System"
        AM["AnalyticsManager<br/>(Central Orchestrator)"]
        DA["DocAnalytics<br/>(Document Events)"]
        SA["SearchAnalytics<br/>(Search Events)"]
    end

    subgraph "Rule Management"
        Rules["rules_map<br/>(Rule Registry)"]
        RuleTypes["Rule Types:<br/>• counter<br/>• popular_queries<br/>• nohits_queries<br/>• log"]
    end

    subgraph "Event Sources"
        ExtEvents["External Events<br/>(HTTP API)"]
        IntEvents["Internal Events<br/>(Search Operations)"]
        SearchReqs["Search Requests<br/>(Automatic Capture)"]
    end

    subgraph "Storage & Persistence"
        MainStore["Store<br/>(Rules & Metadata)"]
        AnalyticsStore["analytics_store<br/>(Event Data)"]
        Collections["Destination Collections<br/>(Aggregated Data)"]
    end

    ExtEvents --> AM
    IntEvents --> AM
    SearchReqs --> SA

    AM --> DA
    AM --> SA
    AM --> Rules

    DA --> MainStore
    SA --> MainStore
    AM --> AnalyticsStore
    AM --> Collections

    Rules --> RuleTypes
```

Sources: [src/analytics_manager.cpp:1-109](), [include/analytics_manager.h:1-87]()

## Core Components

### AnalyticsManager

The `AnalyticsManager` class serves as the central coordinator for all analytics functionality. It implements the singleton pattern and orchestrates both document and search analytics.

**Key Responsibilities:**
- Rule management (create, update, delete analytics rules) via `create_rule` [include/analytics_manager.h:69]() and `remove_rule` [include/analytics_manager.h:74]().
- Event processing and routing via `add_external_event` [include/analytics_manager.h:63]().
- Rate limiting for external events using `external_events_cache` [include/analytics_manager.h:38]().
- Periodic persistence of analytics data through `persist_db_events` [src/analytics_manager.cpp:11]() and `persist_analytics_db_events` [src/analytics_manager.cpp:111]().
- Integration with the distributed Raft system to sync events to the leader [src/analytics_manager.cpp:21-36]().

The manager maintains several critical data structures:

| Component | Type | Purpose |
|-----------|------|---------|
| `rules_map` | `std::unordered_map<std::string, std::string>` | Maps rule names to types ("doc" or "search") [include/analytics_manager.h:39]() |
| `rules` | `std::unordered_map<std::string, nlohmann::json>` | Stores complete rule configurations [include/analytics_manager.h:40]() |
| `external_events_cache` | `LRU::Cache<std::string, external_event_cache_t>` | Rate limiting cache for external events [include/analytics_manager.h:38]() |
| `doc_analytics` | `DocAnalytics&` | Document analytics processor [include/analytics_manager.h:36]() |
| `search_analytics` | `SearchAnalytics&` | Search analytics processor [include/analytics_manager.h:37]() |

Sources: [include/analytics_manager.h:24-87](), [src/analytics_manager.cpp:11-160]()

### DocAnalytics and SearchAnalytics

These specialized components handle event processing for their respective domains:

-   **DocAnalytics** - Processes document interaction events (clicks, views, etc.).
-   **SearchAnalytics** - Processes search-related events (queries, popular searches, etc.). It includes logic for checking rule types like `POPULAR_QUERIES_TYPE` and `NO_HIT_QUERIES_TYPE` [src/search_analytics.cpp:55-61]().

Both components maintain in-memory event buffers that are periodically flushed to persistent storage through the `AnalyticsManager`.

Sources: [include/analytics_manager.h:36-37](), [src/search_analytics.cpp:55-139]()

## Rule System

The analytics system is built around configurable rules that define what events to track and how to process them. Rules are defined using JSON configuration and stored persistently.

### Rule Types

**Event Processing Flow by Rule Type**

```mermaid
graph TD
    subgraph "External Events"
        API["HTTP API<br/>/analytics/events"]
        ClientEvent["Client Event<br/>{name, data}"]
    end

    subgraph "Internal Events"
        SearchOp["Search Operation"]
        AutoCapture["Automatic Capture<br/>(if enabled)"]
    end

    subgraph "Rule Processing"
        RuleMatch["Rule Matching<br/>rules_map[event_name]"]
        DocRule["Doc Rule<br/>(click, view, etc.)"]
        SearchRule["Search Rule<br/>(search queries)"]
    end

    subgraph "Rule Types"
        Counter["counter<br/>(increment field values)"]
        PopularQueries["popular_queries<br/>(aggregate search terms)"]
        NoHitsQueries["nohits_queries<br/>(track failed searches)"]
        Log["log<br/>(store raw events)"]
    end

    subgraph "Output"
        CounterUpdate["Document Field Updates<br/>(e.g., popularity++)"]
        QueryAggregation["Query Aggregation<br/>(query counts)"]
        EventStorage["Event Storage<br/>(raw event logs)"]
    end

    API --> ClientEvent
    ClientEvent --> RuleMatch
    SearchOp --> AutoCapture
    AutoCapture --> RuleMatch

    RuleMatch --> DocRule
    RuleMatch --> SearchRule

    DocRule --> Counter
    DocRule --> Log
    SearchRule --> PopularQueries
    SearchRule --> NoHitsQueries
    SearchRule --> Log

    Counter --> CounterUpdate
    PopularQueries --> QueryAggregation
    NoHitsQueries --> QueryAggregation
    Log --> EventStorage
```

Sources: [src/search_analytics.cpp:55-61](), [test/analytics_manager_test.cpp:84-140]()

### Rule Configuration

Each rule requires specific configuration parameters, validated during creation in `create_rule` [include/analytics_manager.h:69]().

**Common Rule Fields:**
- `name` - Unique identifier for the rule.
- `type` - Rule type (counter, popular_queries, nohits_queries, log).
- `collection` - Source collection being monitored.
- `event_type` - Type of events to capture (search, click, view, etc.).
- `rule_tag` - Optional grouping tag for rules.

**Type-Specific Parameters:**

| Rule Type | Required Params | Optional Params |
|-----------|-----------------|-----------------|
| `counter` | `counter_field` | `weight` [test/analytics_manager_test.cpp:100-110]() |
| `popular_queries` | `destination_collection` | `limit`, `capture_search_requests` [test/analytics_manager_test.cpp:84-95]() |
| `nohits_queries` | `destination_collection` | `limit`, `capture_search_requests` [test/analytics_manager_test.cpp:115-125]() |
| `log` | none | `capture_search_requests`, `meta_fields` [test/analytics_manager_test.cpp:130-136]() |

Sources: [test/analytics_manager_test.cpp:58-140](), [src/search_analytics.cpp:98-136]()

## Event Processing Flow

### External Event Processing

External events are submitted via HTTP API and processed through the `add_external_event` method:

**External Event Flow**

```mermaid
sequenceDiagram
    participant Client
    participant HttpAPI
    participant AM as "AnalyticsManager"
    participant RateLimit as "Rate Limiting"
    participant RuleEngine as "Rule Engine"
    participant DA as "DocAnalytics"
    participant SA as "SearchAnalytics"
    participant Store as "Storage"

    Client->>HttpAPI: POST /analytics/events
    HttpAPI->>AM: add_external_event(client_ip, event_data)

    AM->>RateLimit: Check rate limit<br/>external_events_cache
    RateLimit-->>AM: Rate limit OK

    AM->>AM: Validate event structure<br/>(name, data fields)
    AM->>RuleEngine: Look up rule<br/>rules_map[event_name]
    RuleEngine-->>AM: Rule type (doc/search)

    alt Doc Event
        AM->>DA: add_event(client_ip, event_data)
        DA->>DA: Process document interaction
        DA-->>AM: Success
    else Search Event
        AM->>SA: add_event(client_ip, event_data)
        SA->>SA: Process search analytics
        SA-->>AM: Success
    end

    AM-->>HttpAPI: Event processed
    HttpAPI-->>Client: 200 OK

    Note over AM,Store: Periodic flush
    AM->>Store: persist_db_events()
    AM->>Store: persist_analytics_db_events()
```

Sources: [src/search_analytics.cpp:77-139](), [include/analytics_manager.h:63]()

### Rate Limiting

The system implements IP-based rate limiting to prevent abuse using the `external_events_cache` [include/analytics_manager.h:38]():

-   **Rate limit**: Configurable per minute via `analytics_minute_rate_limit` [include/analytics_manager.h:31]().
-   **Window**: 60-second sliding window defined by `EVENTS_RATE_LIMIT_SEC` [src/analytics_manager.cpp:9]().
-   **Cache**: LRU cache storing IP addresses and event counts [include/analytics_manager.h:38]().

Sources: [src/analytics_manager.cpp:9](), [include/analytics_manager.h:31-38]()

### Internal Event Processing

Internal events are generated automatically during search operations when rules have `capture_search_requests: true`. These are handled by `SearchAnalytics::add_internal_event` [src/search_analytics.cpp:141]().

```mermaid
graph LR
    SearchRequest["Search Request<br/>(with analytics headers)"] --> SearchEngine["Search Engine"]
    SearchEngine --> ResultAnalysis["Result Analysis"]
    ResultAnalysis --> InternalEvent["search_internal_event_t"]
    InternalEvent --> SearchAnalytics["SearchAnalytics<br/>.add_internal_event()"]
    SearchAnalytics --> QueryCompaction["Query Compaction<br/>(compact_all_user_queries)"]
    QueryCompaction --> PersistentStorage["Persistent Storage"]
```

Sources: [src/search_analytics.cpp:141-174](), [src/analytics_manager.cpp:73]()

## Data Persistence and Storage

### In-Memory Buffers

Events are initially stored in memory for performance:
-   **Doc events**: Stored in `DocAnalytics` until periodic flush.
-   **Search events**: Stored in `SearchAnalytics` with query compaction via `compact_all_user_queries` [src/analytics_manager.cpp:73]().
-   **Flush interval**: Configurable via `Config::get_instance().get_analytics_flush_interval()` [src/analytics_manager.cpp:90]().

### Persistent Storage

**Storage Architecture**

```mermaid
graph TB
    subgraph "Analytics Data Flow"
        MemoryBuffers["In-Memory Event Buffers<br/>• doc_analytics<br/>• search_analytics"]
        FlushTrigger["Flush Trigger<br/>• persist_db_events<br/>• persist_analytics_db_events"]
        Persistence["Persistence Layer"]
    end

    subgraph "Storage Destinations"
        MainStore["Store<br/>(RocksDB)<br/>• Rule definitions"]
        AnalyticsStore["Analytics Store<br/>(RocksDB)<br/>• Raw event data"]
        DestCollections["Destination Collections<br/>• Aggregated counters"]
    end

    subgraph "Raft Integration"
        RaftServer["ReplicationState<br/>(Raft consensus)"]
        LeaderSync["Leader Synchronization<br/>HttpClient::post_response"]
    end

    MemoryBuffers --> FlushTrigger
    FlushTrigger --> Persistence

    Persistence --> MainStore
    Persistence --> AnalyticsStore
    Persistence --> DestCollections

    Persistence --> RaftServer
    RaftServer --> LeaderSync
```

**Storage Operations:**

1.  **Rule persistence**: Rules are stored in the main store using `ANALYTICS_RULE_PREFIX` (`$NAR`) [include/analytics_manager.h:49]().
2.  **Event aggregation**: `serialize_as_docs` prepares counter events for import into destination collections [src/search_analytics.cpp:24-53]().
3.  **Raft synchronization**: The system identifies the leader URL and sends aggregated events via `HttpClient::post_response` [src/analytics_manager.cpp:21-29]().
4.  **Truncation**: `limit_to_top_k` maintains collection size by deleting documents beyond the configured limit [src/analytics_manager.cpp:39-57]().

Sources: [src/analytics_manager.cpp:11-160](), [src/search_analytics.cpp:24-53](), [include/analytics_manager.h:49-50]()

## System Metrics and App Metrics

In addition to user-defined analytics, Typesense tracks internal system and application performance metrics.

### SystemMetrics
The `SystemMetrics` class collects hardware-level data:
-   **CPU**: Active and idle percentages per core [include/system_metrics.h:171-185]().
-   **Memory**: Resident, active, and allocated bytes using `jemalloc` stats [src/system_metrics.cpp:43-62]().
-   **Disk**: Total and used bytes for the data directory [src/system_metrics.cpp:29-35]().
-   **Network**: Received and sent bytes from `/proc/net/dev` [src/system_metrics.cpp:88-91]().

Sources: [src/system_metrics.cpp:28-93](), [include/system_metrics.h:44-195]()

### AppMetrics
The `AppMetrics` class tracks API-level performance:
-   **Operation Counters**: Counts for `search`, `write`, `import`, and `delete` operations [include/app_metrics.h:51-54]().
-   **Latency**: Durations for operations, including min, max, and percentiles (70th, 95th, 99th) calculated using `TDigest` [src/app_metrics.cpp:25-36]().
-   **Cache**: Hit and miss ratios for the search cache [src/app_metrics.cpp:62-64]().

Sources: [src/app_metrics.cpp:4-142](), [include/app_metrics.h:14-88]()

---

# Page: String Processing and Utilities

# String Processing and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/kakasi.cmake](cmake/kakasi.cmake)
- [include/japanese_localizer.h](include/japanese_localizer.h)
- [include/option.h](include/option.h)
- [include/stemmer_manager.h](include/stemmer_manager.h)
- [include/string_utils.h](include/string_utils.h)
- [include/tokenizer.h](include/tokenizer.h)
- [src/japanese_localizer.cpp](src/japanese_localizer.cpp)
- [src/stemmer_manager.cpp](src/stemmer_manager.cpp)
- [src/string_utils.cpp](src/string_utils.cpp)
- [src/tokenizer.cpp](src/tokenizer.cpp)
- [test/collection_locale_test.cpp](test/collection_locale_test.cpp)
- [test/collection_specific_more_test.cpp](test/collection_specific_more_test.cpp)
- [test/string_utils_test.cpp](test/string_utils_test.cpp)
- [test/tokenizer_test.cpp](test/tokenizer_test.cpp)

</details>



This page covers Typesense's string manipulation infrastructure, including low-level utility functions, encoding/decoding, the tokenization pipeline, and language-specific processing.

## String Utilities

The `StringUtils` class provides a suite of static methods for common string operations used throughout the engine, from parsing query strings to cryptographic hashing.

### Core Utility Functions

| Function | Description | Source |
|:---|:---|:---|
| `split()` | Splits a string based on a delimiter with options for trimming and keeping empty values. | [include/string_utils.h:33-69]() |
| `split_list_with_backticks()` | Special split for comma-separated lists that ignores commas inside backticks (e.g., in field names). | [include/string_utils.h:71-93]() |
| `url_decode()` | Decodes URL-encoded strings, converting `%XX` to characters and `+` to spaces. | [include/string_utils.h:133-155]() |
| `trim()` | Removes leading and trailing spaces from a string. | [include/string_utils.h:110-122]() |
| `hash_sha256()` | Computes a SHA-256 hash and returns it as a hex string. | [src/string_utils.cpp:78-83]() |
| `hmac()` | Generates a SHA-256 HMAC digest, used for scoped API keys. | [src/string_utils.cpp:55-64]() |
| `unicode_nfkd()` | Normalizes strings using the Unicode NFKD (Normalization Form Compatibility Decomposition) instance. | [src/string_utils.cpp:193-207]() |

### Query String Parsing
The `StringUtils::parse_query_string` function handles HTTP query parameters. It specifically supports un-encoded `&&` markers frequently used in the `filter_by` parameter.

Sources: [src/string_utils.cpp:85-144](), [include/string_utils.h:19-122]()

## Tokenization Pipeline

Tokenization is the process of breaking text into searchable units. The `Tokenizer` class handles this by combining character-type analysis with the ICU (International Components for Unicode) library for complex scripts.

### Tokenization Flow

```mermaid
graph TD
    "InputText" --> "Tokenizer::init()"
    "Tokenizer::init()" --> "JapaneseLocalizer::normalize()"
    "Tokenizer::init()" --> "TransliteratorPool::acquire()"
    "TransliteratorPool::acquire()" --> "icu::BreakIterator::createWordInstance()"
    
    subgraph "Iteration Loop"
        "Tokenizer::next()" --> "icu::BreakIterator::next()"
        "icu::BreakIterator::next()" --> "Stemmer::stem()"
        "Stemmer::stem()" --> "Normalization"
        "Normalization" --> "TokenOutput"
    end
```

Sources: [src/tokenizer.cpp:38-90](), [src/tokenizer.cpp:110-167]()

### Character Streaming Modes
The tokenizer classifies characters into three streams to determine boundaries:
1.  **INDEX**: Alphanumeric characters or symbols defined in `symbols_to_index`.
2.  **SEPARATE**: Spaces, newlines, or characters defined in `separators`.
3.  **SKIP**: Punctuation and other characters that are discarded.

Sources: [include/tokenizer.h:56-60](), [src/tokenizer.cpp:246-352]()

## Language-Specific Processing

Typesense provides specialized handling for languages that do not use whitespace for word boundaries or require script transformation.

### Locale Handlers

| Locale | Processing Logic | Code Entity |
|:---|:---|:---|
| **zh** (Chinese) | Traditional to Simplified transliteration via ICU. | `TransliteratorPool` [src/tokenizer.cpp:45-60]() |
| **ja** (Japanese) | Normalization using `JapaneseLocalizer` (Kakasi-based) and word segmentation. | `JapaneseLocalizer` [src/tokenizer.cpp:62-64]() |
| **ko** (Korean) | NFKD normalization to decompose Hangul Jamo. | `icu::Normalizer2` [src/tokenizer.cpp:115-125]() |
| **th** (Thai) | NFKC normalization and removal of Thai-specific punctuation. | `icu::Normalizer2` [src/tokenizer.cpp:142-158]() |
| **Cyrillic** | Transliteration to Latin-ASCII for improved matching across scripts. | `TransliteratorPool` [src/tokenizer.cpp:126-141]() |

Sources: [src/tokenizer.cpp:43-167](), [include/japanese_localizer.h:1-10]()

## Stemming and Dictionaries

The `StemmerManager` coordinates word stemming to increase search recall by reducing words to their base forms (e.g., "running" to "run").

### Stemming Architecture

```mermaid
graph LR
    "Tokenizer" -- "stem()" --> "Stemmer"
    "Stemmer" -- "lookup" --> "LRU::Cache"
    "Stemmer" -- "if_missing" --> "CustomDictionary"
    "Stemmer" -- "fallback" --> "libstemmer(Snowball)"
    
    subgraph "StemmerManager"
        "CustomDictionary"
        "libstemmer(Snowball)"
    end
```

Sources: [src/stemmer_manager.cpp:20-41](), [include/stemmer_manager.h:12-30]()

### Custom Stemming Dictionaries
Users can define custom root mappings. These are stored in the persistent `Store` and managed by `StemmerManager`.
- **Upsert**: `StemmerManager::upsert_stemming_dictionary` [src/stemmer_manager.cpp:101-143]()
- **Lookup**: `StemmerManager::get_normalized_word` [src/stemmer_manager.cpp:158-174]()

## System Resource Monitoring

String processing, particularly for large documents, is memory-intensive. Typesense includes utilities to monitor resources and prevent system exhaustion.

### Resource Utilities
- **`cached_resource_stat_t`**: Periodically checks disk and memory usage. It triggers warnings or halts ingestion if `memory_used_max_percentage` is exceeded. [src/cached_resource_stat.cpp:7-28]()
- **`HouseKeeper`**: A background thread that monitors "bad queries" (long-running or high-memory) and logs their metadata to help debug processing bottlenecks. [src/housekeeper.cpp:107-140]()

Sources: [src/cached_resource_stat.cpp:30-79](), [include/housekeeper.h:7-69]()

---

# Page: Curation, Synonyms and Stopwords

# Curation, Synonyms and Stopwords

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api_tests/src/cli.ts](api_tests/src/cli.ts)
- [api_tests/tests/curation_sets.test.ts](api_tests/tests/curation_sets.test.ts)
- [api_tests/tests/synonym_sets.test.ts](api_tests/tests/synonym_sets.test.ts)
- [include/curation.h](include/curation.h)
- [include/curation_index.h](include/curation_index.h)
- [include/curation_index_manager.h](include/curation_index_manager.h)
- [include/diversity.h](include/diversity.h)
- [include/ratelimit_manager.h](include/ratelimit_manager.h)
- [include/stopwords_manager.h](include/stopwords_manager.h)
- [include/synonym_index.h](include/synonym_index.h)
- [include/synonym_index_manager.h](include/synonym_index_manager.h)
- [src/curation.cpp](src/curation.cpp)
- [src/curation_index_manager.cpp](src/curation_index_manager.cpp)
- [src/diversity.cpp](src/diversity.cpp)
- [src/ratelimit_manager.cpp](src/ratelimit_manager.cpp)
- [src/stopwords_manager.cpp](src/stopwords_manager.cpp)
- [src/synonym_index.cpp](src/synonym_index.cpp)
- [src/synonym_index_manager.cpp](src/synonym_index_manager.cpp)
- [test/collection_curation_test.cpp](test/collection_curation_test.cpp)
- [test/collection_synonyms_test.cpp](test/collection_synonyms_test.cpp)
- [test/ratelimit_test.cpp](test/ratelimit_test.cpp)
- [test/stopwords_manager_test.cpp](test/stopwords_manager_test.cpp)

</details>



This page details the relevance tuning subsystems within Typesense, specifically focusing on curation sets (overrides and pinning), synonym sets and their management, stopwords, and result diversity. These features allow users to fine-tune search results to better match their specific needs and improve the search experience.

## Curation Sets

Curation sets provide a powerful mechanism to override or pin search results for specific queries. This allows administrators to manually influence the order and content of search results, ensuring that certain documents always appear at the top, or are excluded entirely, for particular search terms.

A curation rule is defined by a `curation_t` struct [include/curation.h:14-34](). It includes a `rule` that specifies the query and match type, and can contain `includes` (documents to pin), `excludes` (documents to remove), `filter_by` (additional filters), `sort_by` (custom sorting), `remove_matched_tokens` (to remove query tokens from search), `replace_query` (to replace the original query), and `metadata`.

The `curation_t::parse` function [src/curation.cpp:5-167]() is responsible for validating and parsing a JSON representation of a curation rule into a `curation_t` object. It checks for the presence and correct types of various fields like `rule`, `includes`, `excludes`, `filter_by`, `remove_matched_tokens`, `filter_curated_hits`, and `stop_processing`.

Curation rules can match queries in two ways:
*   `MATCH_EXACT`: The query must exactly match the rule's query.
*   `MATCH_CONTAINS`: The query must contain the rule's query as a substring.

The `CurationIndexManager` [include/curation_index_manager.h:19-55]() is a singleton responsible for managing `CurationIndex` instances. It provides methods to `upsert_curation_item`, `delete_curation_item`, and `get_curation_item` for specific curation indices. Each collection can be associated with one or more curation indices.

When a search query is processed, the `Collection` [test/collection_curation_test.cpp:52]() checks if any active curation rules apply. If a rule matches, it modifies the search results based on the `includes` and `excludes` defined in the rule. Included documents are placed at specified positions, and excluded documents are removed.

### Curation Data Flow

The following diagram illustrates the data flow for managing curation rules:

```mermaid
graph TD
    A[User/API Request] --> B{API Endpoint: /collections/:collection_name/curations};
    B --> C{HTTP Handler};
    C --> D[curation_t::parse];
    D -- Validated JSON --> E[CurationIndexManager::upsert_curation_item];
    E -- Calls --> F[CurationIndex::add_curation];
    F -- Persists to --> G[Store (RocksDB)];
    G -- Key Prefix --> H["$CR_<index_name>_<curation_id>"];
    E -- On Load --> I[CurationIndexManager::load_curation_indices];
    I -- Reads from --> G;
    I -- Populates --> J[CurationIndex in-memory];

    subgraph Search Query Processing
        K[Search Query] --> L[Collection::search];
        L --> M[CurationIndexManager::get_curation_index];
        M --> N[CurationIndex::get_curation_rules];
        N -- Applies rules --> O[Modify Search Results];
    end
```
Sources:
*   [include/curation.h:14-34]()
*   [src/curation.cpp:5-167]()
*   [include/curation_index_manager.h:19-55]()
*   [test/collection_curation_test.cpp:52]()

## Synonyms

Synonyms allow users to define alternative terms for existing words or phrases, expanding the search scope without requiring users to try multiple keywords. Typesense supports both one-way and two-way synonyms.

A synonym definition is represented by the `synonym_t` struct [include/synonym_index.h:12-46](). It contains:
*   `id`: Unique identifier for the synonym.
*   `root`: The primary term(s) for the synonym.
*   `synonyms`: A list of alternative terms.
*   `locale`: The language locale for the synonym.
*   `symbols`: Special characters to be indexed.

The `synonym_t::parse` function [test/collection_synonyms_test.cpp:74]() handles the parsing of JSON into a `synonym_t` object, including validation for required fields and data types.

The `SynonymIndex` class [include/synonym_index.h:127-190]() manages a collection of synonyms. It uses an `art_tree` (Adaptive Radix Tree) named `synonym_trie_root` [include/synonym_index.h:135]() for efficient lookup of synonyms during tokenization. The `synonym_reduction` method [src/synonym_index.cpp:51-131]() is crucial for expanding or reducing query tokens based on defined synonyms. This method uses dynamic programming (`dp` vector) to find all possible synonym expansions for a given sequence of tokens.

The `SynonymIndexManager` [include/synonym_index_manager.h:19-60]() is a singleton that manages multiple `SynonymIndex` instances, typically one per collection. It provides methods to `add_synonym_index`, `get_synonym_index`, and `remove_synonym_index`.

### Synonym Data Flow

The following diagram illustrates the data flow for managing synonym sets:

```mermaid
graph TD
    A[User/API Request] --> B{API Endpoint: /collections/:collection_name/synonyms};
    B --> C{HTTP Handler};
    C --> D[synonym_t::parse];
    D -- Validated JSON --> E[SynonymIndexManager::add_synonym_index];
    E -- Calls --> F[SynonymIndex::add_synonym];
    F -- Adds to --> G[synonym_trie_root (ART)];
    F -- Persists to --> H[Store (RocksDB)];
    H -- Key Prefix --> I["$NCY_<index_name>_<synonym_id>"];
    E -- On Load --> J[SynonymIndexManager::load_synonym_indices];
    J -- Reads from --> H;
    J -- Populates --> G;

    subgraph Search Query Processing
        K[Search Query Tokens] --> L[SynonymIndex::synonym_reduction];
        L -- Uses --> G;
        L -- Generates --> M[Expanded/Reduced Query Tokens];
    end
```
Sources:
*   [include/synonym_index.h:12-46]()
*   [test/collection_synonyms_test.cpp:74]()
*   [include/synonym_index.h:127-190]()
*   [include/synonym_index.h:135]()
*   [src/synonym_index.cpp:51-131]()
*   [include/synonym_index_manager.h:19-60]()

## Stopwords

Stopwords are common words (e.g., "the", "a", "is") that are often filtered out from search queries to improve relevance and performance. Typesense allows users to define custom stopword lists.

The `stopword_struct_t` [include/stopwords_manager.h:10-29]() holds the definition of a stopword set, including its `id`, a `sparse_hash_set` of `stopwords`, and its `locale`.

The `StopwordsManager` [include/stopwords_manager.h:31-67]() is a singleton responsible for managing stopword configurations. It provides methods like `init`, `get_stopwords`, `get_stopword`, `upsert_stopword`, and `delete_stopword`.
The `upsert_stopword` method [src/stopwords_manager.cpp:25-74]() parses the incoming JSON, tokenizes the provided stopwords using `Tokenizer` [src/stopwords_manager.cpp:65](), and stores them in an in-memory `sparse_hash_map` called `stopword_configs` [include/stopwords_manager.h:32](). It also persists these configurations to the `Store` [src/stopwords_manager.cpp:53-56]().

During search query processing, the `Tokenizer` [src/stopwords_manager.cpp:65]() uses the `StopwordsManager` to identify and remove stopwords from the query before indexing or searching.

### Stopword Data Flow

```mermaid
graph TD
    A[User/API Request] --> B{API Endpoint: /stopwords};
    B --> C{HTTP Handler};
    C --> D[StopwordsManager::upsert_stopword];
    D -- Validates JSON --> E[Tokenizer::tokenize];
    E -- Tokenized Stopwords --> F[stopword_configs (in-memory)];
    D -- Persists to --> G[Store (RocksDB)];
    G -- Key Prefix --> H["$SW_<stopword_name>"];
    D -- On Init --> I[StopwordsManager::init];
    I -- Reads from --> G;
    I -- Populates --> F;

    subgraph Search Query Processing
        J[Raw Search Query] --> K[Tokenizer];
        K -- Consults --> F;
        K -- Removes Stopwords --> L[Processed Search Query];
    end
```
Sources:
*   [include/stopwords_manager.h:10-29]()
*   [include/stopwords_manager.h:31-67]()
*   [src/stopwords_manager.cpp:25-74]()
*   [src/stopwords_manager.cpp:65]()
*   [include/stopwords_manager.h:32]()
*   [src/stopwords_manager.cpp:53-56]()

## Result Diversity

Result diversity aims to prevent search results from being too homogeneous, especially when many documents share similar characteristics. It ensures a broader range of relevant results are presented to the user.

The `diversity_t` struct [include/diversity.h:14-42]() defines how diversity is calculated. It includes:
*   `lambda`: A parameter controlling the trade-off between relevance and diversity.
*   `limit`: The number of diverse results to return.
*   `similarity_equation`: A vector of `similarity_metric_t` [include/diversity.h:28-36]() objects, each specifying a field, a `similarity_methods` (e.g., `equality`, `jaccard`, `vector_distance`), and a `weight`.

The `diversity_t::parse` function [src/diversity.cpp:7-80]() parses the JSON configuration for diversity settings, validating the structure and values of the `similarity_metric` array.

The `similarity_t::calculate` method [include/diversity.h:51-55]() computes the similarity between two documents based on the configured `diversity_t` rules. It uses various indices like `sort_index`, `facet_index_v4`, and `vector_index` to retrieve field values and calculate similarity scores. For `equality` and `jaccard` methods, it leverages the `facet_index_v4` [src/diversity.cpp:101]() to compare facet hashes of documents.

### Diversity Calculation

The `similarity_t::calculate` function [src/diversity.cpp:93-156]() iterates through each `similarity_metric` defined in the `diversity_t` object.
*   For `equality` and `jaccard` methods, it retrieves facet hashes for the specified field from the `facet_index_v4` [src/diversity.cpp:101-141]().
    *   `equality`: If the facet hashes are identical, the similarity is 1; otherwise, it's 0.
    *   `jaccard`: Calculates the Jaccard similarity coefficient based on the intersection and union of facet hashes [src/diversity.cpp:143-156]().
*   For `vector_distance` (not fully shown in provided code), it would typically use the `vector_index` to compute the distance between document vectors.

The overall similarity is a weighted sum of individual metric similarities.

Sources:
*   [include/diversity.h:14-42]()
*   [src/diversity.cpp:7-80]()
*   [include/diversity.h:51-55]()
*   [src/diversity.cpp:93-156]()
*   [src/diversity.cpp:101]()
*   [src/diversity.cpp:143-156]()

---

# Page: Development and Build

# Development and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelversion](.bazelversion)
- [.gitignore](.gitignore)
- [BUILD](BUILD)
- [CMakeLists.txt](CMakeLists.txt)
- [WORKSPACE](WORKSPACE)
- [bazel/whisper.BUILD](bazel/whisper.BUILD)
- [bazel/whisper.patch](bazel/whisper.patch)
- [build.sh](build.sh)
- [cmake/For.cmake](cmake/For.cmake)
- [cmake/GoogleTest.cmake](cmake/GoogleTest.cmake)
- [cmake/H2O.cmake](cmake/H2O.cmake)
- [cmake/RocksDB.cmake](cmake/RocksDB.cmake)
- [docker-build.sh](docker-build.sh)
- [docker/development-arm.Dockerfile](docker/development-arm.Dockerfile)
- [docker/development.Dockerfile](docker/development.Dockerfile)
- [include/vq_model.h](include/vq_model.h)
- [include/vq_model_manager.h](include/vq_model_manager.h)
- [src/aq_model.cpp](src/aq_model.cpp)

</details>



This document covers Typesense's build system configuration, Docker-based development environment, and compilation processes. It focuses on the CMake and Bazel build configurations, dependency management, and containerized build infrastructure that enables reproducible builds across different platforms.

For information about the runtime server initialization and distributed system setup, see [Server Initialization and Distributed System](#2.4). Detailed information on build configurations and testing can be found in the child pages:
- [Build Configuration and Docker](#7.1)
- [Testing Infrastructure](#7.2)
- [Benchmark Suite](#7.3)

## Build System Architecture

Typesense primarily uses a CMake-based build system for local and containerized development, while leveraging Bazel for CI/CD pipelines. Docker containers are used to ensure reproducible environments across different platforms.

### Build Orchestration Overview

```mermaid
graph TB
    subgraph "CI/CD Pipeline (Bazel)"
        GitHubActions[".github/workflows/tests.yml"]
        BazelBuild["Bazel Build Engine"]
        ProtobufDeps["@com_google_protobuf"]
        GitHubActions --> BazelBuild
        BazelBuild --> ProtobufDeps
    end

    subgraph "Development Orchestration (CMake)"
        DockerBuild["docker-build.sh"]
        BuildSh["build.sh"]
        DevImage["typesense-development<br/>(x86_64)"]
        ArmImage["typesense-development-arm<br/>(ARM64)"]
        DockerBuild --> DevImage
        DockerBuild --> ArmImage
    end
    
    subgraph "Build System"
        MainCMake["CMakeLists.txt"]
        CMakeModules["cmake/*.cmake"]
        BuildTargets["Targets: typesense-server, search, benchmark, typesense-test"]
        MainCMake --> CMakeModules
        MainCMake --> BuildTargets
    end
    
    subgraph "Outputs"
        ServerBin["typesense-server"]
        TestBin["typesense-test"]
        ServerBin --> DeployDocker["deployment.Dockerfile"]
    end

    BazelBuild --> ServerBin
    DevImage --> MainCMake
    ArmImage --> MainCMake
    BuildSh --> MainCMake
    BuildTargets --> ServerBin
    BuildTargets --> TestBin
```

**Sources:** [CMakeLists.txt:1-145](), [docker-build.sh:1-76](), [BUILD:1-13]()

## CMake Configuration

The `CMakeLists.txt` file manages compilation flags, static linking requirements, and external dependencies. It enforces C++17 and strictly uses static libraries (`.a`) to ensure the resulting binary is portable.

### Compilation Settings
The build system configures optimized release builds and debug configurations:
- **Release:** `-std=c++17 -O2 -g -DNDEBUG` [CMakeLists.txt:8-8]()
- **Debug:** `-std=c++17 -O0 -g` [CMakeLists.txt:9-9]()
- **Static Linking:** `SET(CMAKE_FIND_LIBRARY_SUFFIXES .a)` [CMakeLists.txt:60-61]()

### Main Build Targets
The system defines four primary executables:
| Target | Source Entry Point | Purpose |
|--------|--------------------|---------|
| `typesense-server` | `src/main/typesense_server.cpp` | The core search engine server [CMakeLists.txt:142-142]() |
| `search` | `src/main/main.cpp` | CLI tool for local search testing [CMakeLists.txt:143-143]() |
| `benchmark` | `src/main/benchmark.cpp` | Performance benchmarking utility [CMakeLists.txt:144-144]() |
| `typesense-test` | `test/*.cpp` | Unit and integration test suite [CMakeLists.txt:145-145]() |

For more details on specific CMake modules and dependency flags, see [Build Configuration and Docker](#7.1).

## Docker Development Environment

Typesense provides specialized Dockerfiles to bootstrap a development environment with all necessary toolchains (GCC 10) and pre-compiled static dependencies like RocksDB, OpenSSL, and ICU.

### Development Containers
- **x86_64:** Uses `typesense/ubuntu-12-04-gcc:v10.1.0` as a base to ensure compatibility with older GLIBC versions [docker/development.Dockerfile:5-5]().
- **ARM64:** Uses `gcc:10.3.0-buster` for Graviton and other ARM-based builds [docker/development-arm.Dockerfile:5-5]().

### Build Scripts
- `build.sh`: A wrapper for local CMake builds [build.sh:1-33]().
- `docker-build.sh`: Orchestrates builds inside the development containers, supporting architecture detection and deployment image creation [docker-build.sh:35-60]().

**Sources:** [docker/development.Dockerfile:1-101](), [docker/development-arm.Dockerfile:1-93](), [docker-build.sh:1-76]()

## Testing Infrastructure

The development environment includes a robust testing infrastructure ranging from low-level C++ unit tests to high-level API integration tests.

### Test Components
1. **C++ Unit Tests:** Built as the `typesense-test` target using GoogleTest [CMakeLists.txt:145-145]().
2. **API Integration Tests:** A Bun-based TypeScript suite that manages Typesense server lifecycles, cluster formation, and Raft leader election [api_tests/src/manager.ts:22-158]().
3. **CI/CD:** GitHub Actions automate the Bazel build and execution of both unit and API tests [ .github/workflows/tests.yml:61-192]().

```mermaid
graph LR
    subgraph "Test Execution"
        GTest["GoogleTest (C++)"]
        BunTest["Bun Test (TS)"]
    end

    subgraph "Orchestration"
        ProcessManager["TypesenseProcessManager"]
        BazelTest["bazel test //:typesense-test"]
    end

    subgraph "Infrastructure"
        TEI["Text Embeddings Inference (Docker)"]
        RaftCluster["Multi-node Raft Cluster"]
    end

    BazelTest --> GTest
    BunTest --> ProcessManager
    ProcessManager --> RaftCluster
    ProcessManager --> TEI
```

For details on test patterns, benchmark suites, and CI workflows, see [Testing Infrastructure](#7.2).

**Sources:** [api_tests/src/manager.ts:22-158](), [BUILD:182-211](), [api_tests/tests/tei-integration.test.ts:66-182]()

---

# Page: Build Configuration and Docker

# Build Configuration and Docker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.bazelversion](.bazelversion)
- [.gitignore](.gitignore)
- [BUILD](BUILD)
- [CMakeLists.txt](CMakeLists.txt)
- [WORKSPACE](WORKSPACE)
- [bazel/curl.BUILD](bazel/curl.BUILD)
- [bazel/foreign_cc.patch](bazel/foreign_cc.patch)
- [bazel/onnx.patch](bazel/onnx.patch)
- [bazel/onnx_ext.patch](bazel/onnx_ext.patch)
- [bazel/onnxruntime.BUILD](bazel/onnxruntime.BUILD)
- [bazel/onnxruntime_extensions.BUILD](bazel/onnxruntime_extensions.BUILD)
- [bazel/rocksdb.BUILD](bazel/rocksdb.BUILD)
- [bazel/whisper.BUILD](bazel/whisper.BUILD)
- [bazel/whisper.patch](bazel/whisper.patch)
- [build.sh](build.sh)
- [ci_build.sh](ci_build.sh)
- [ci_build_v2.sh](ci_build_v2.sh)
- [cmake/For.cmake](cmake/For.cmake)
- [cmake/GoogleTest.cmake](cmake/GoogleTest.cmake)
- [cmake/H2O.cmake](cmake/H2O.cmake)
- [cmake/RocksDB.cmake](cmake/RocksDB.cmake)
- [cmake/hnsw.cmake](cmake/hnsw.cmake)
- [cmake/onnx.patch](cmake/onnx.patch)
- [cmake/onnx_ext.patch](cmake/onnx_ext.patch)
- [cmake/onnxruntime.cmake](cmake/onnxruntime.cmake)
- [cmake/onnxruntime_ext.cmake](cmake/onnxruntime_ext.cmake)
- [debian-pkg/generate_deb_rpm.sh](debian-pkg/generate_deb_rpm.sh)
- [debian-pkg/gpu_generate_deb_rpm.sh](debian-pkg/gpu_generate_deb_rpm.sh)
- [debian-pkg/typesense-gpu-deps/DEBIAN/control](debian-pkg/typesense-gpu-deps/DEBIAN/control)
- [debian-pkg/typesense-server/DEBIAN/conffiles](debian-pkg/typesense-server/DEBIAN/conffiles)
- [debian-pkg/typesense-server/DEBIAN/control](debian-pkg/typesense-server/DEBIAN/control)
- [debian-pkg/typesense-server/DEBIAN/postinst](debian-pkg/typesense-server/DEBIAN/postinst)
- [debian-pkg/typesense-server/DEBIAN/preinst](debian-pkg/typesense-server/DEBIAN/preinst)
- [debian-pkg/typesense-server/etc/systemd/system/typesense-server.service](debian-pkg/typesense-server/etc/systemd/system/typesense-server.service)
- [debian-pkg/typesense-server/etc/typesense/typesense-server.ini](debian-pkg/typesense-server/etc/typesense/typesense-server.ini)
- [docker-build.sh](docker-build.sh)
- [docker/bazel_dev.Dockerfile](docker/bazel_dev.Dockerfile)
- [docker/debugger.Dockerfile](docker/debugger.Dockerfile)
- [docker/development-arm.Dockerfile](docker/development-arm.Dockerfile)
- [docker/development-macos-entrypoint.sh](docker/development-macos-entrypoint.sh)
- [docker/development-macos.Dockerfile](docker/development-macos.Dockerfile)
- [docker/development.Dockerfile](docker/development.Dockerfile)
- [include/vq_model.h](include/vq_model.h)
- [include/vq_model_manager.h](include/vq_model_manager.h)
- [publish_release.sh](publish_release.sh)
- [src/aq_model.cpp](src/aq_model.cpp)
- [test/http_client_pool_test.cpp](test/http_client_pool_test.cpp)

</details>



This document covers the build system configuration, dependency management, and Docker-based development environment for Typesense. It explains the dual build systems (CMake and Bazel), external dependency handling, Docker development containers, and automated CI/CD pipelines.

## Build System Overview

Typesense primarily uses **Bazel** for its modern CI/CD and production builds, while maintaining **CMake** for legacy support and specific development workflows. Both systems are designed for static linking to ensure deployment portability.

### Bazel Build Configuration
The Bazel configuration is defined in the `WORKSPACE` and `BUILD` files. It manages dependencies as discrete external repositories, often fetching them directly from GitHub and applying custom patches.

```mermaid
graph TD
    Workspace["WORKSPACE<br/>Dependency Definitions"]
    BuildFile["BUILD<br/>Target Definitions"]
    
    subgraph "Core Targets"
        ServerTarget["cc_binary: typesense-server"]
        SearchTarget["cc_binary: search"]
        BenchTarget["cc_binary: benchmark"]
        TestTarget["cc_test: typesense-test"]
    end
    
    subgraph "Dependency Groups"
        CommonDeps["cc_library: common_deps"]
        LinuxDeps["cc_library: linux_deps"]
        Headers["cc_library: headers"]
    end
    
    Workspace --> ServerTarget
    Workspace --> TestTarget
    
    BuildFile --> Headers
    Headers --> CommonDeps
    CommonDeps --> ServerTarget
    CommonDeps --> SearchTarget
    CommonDeps --> BenchTarget
    CommonDeps --> TestTarget
    
    LinuxDeps --> ServerTarget
```
Sources: [WORKSPACE:1-206](), [BUILD:1-211]()

### CMake Configuration Structure
The legacy build configuration is defined in `CMakeLists.txt`. It enforces static linking by setting `CMAKE_FIND_LIBRARY_SUFFIXES` to `.a` [CMakeLists.txt:60-61]().

| Feature | CMake Implementation | Bazel Implementation |
|---------|----------------------|----------------------|
| **C++ Standard** | `set(CMAKE_CXX_FLAGS "-std=c++17")` [CMakeLists.txt:8]() | `build --cxxopt="-std=c++17"` [.bazelrc:4]() |
| **Optimization** | `-O2 -g -DNDEBUG` [CMakeLists.txt:8]() | `copts = ["-O2", "-g"]` [BUILD:81-88]() |
| **Versioning** | `TYPESENSE_VERSION` cache var [CMakeLists.txt:27]() | `--define=TYPESENSE_VERSION` [.bazelrc:3]() |

Sources: [CMakeLists.txt:8](), [CMakeLists.txt:27](), [CMakeLists.txt:60-61](), [BUILD:81-88](), [.bazelrc:3-4]()

## Dependency Management

Typesense manages a complex set of external dependencies. In CMake, these are downloaded and built via modules in `cmake/*.cmake`. In Bazel, they are defined as `http_archive` or `new_git_repository` in `WORKSPACE`.

### Key External Dependencies
- **H2O**: High-performance HTTP server [cmake/H2O.cmake:3-4](). The CMake module downloads and builds H2O from its GitHub repository [cmake/H2O.cmake:8-15]().
- **RocksDB**: Persistent storage engine [cmake/RocksDB.cmake:3-4](). The CMake module downloads and builds RocksDB [cmake/RocksDB.cmake:8-15]().
- **Raft (braft/brpc)**: Distributed consensus and RPC framework. Bazel fetches `brpc` from `https://github.com/apache/brpc.git` [WORKSPACE:35-42]() and `braft` from `https://github.com/baidu/braft.git` [WORKSPACE:103-111]().
- **ONNX Runtime**: ML inference engine for vector embeddings. CMake includes `cmake/onnxruntime.cmake` and `cmake/onnxruntime_ext.cmake` [CMakeLists.txt:64-65](). Bazel fetches `onnx_runtime` from `https://github.com/microsoft/onnxruntime` [WORKSPACE:45-52]() and `onnx_runtime_extensions` from `https://github.com/microsoft/onnxruntime-extensions` [WORKSPACE:61-67]().
- **HNSWLib**: Vector index for approximate nearest neighbor search [cmake/hnsw.cmake:3-4](). Bazel fetches `hnsw` from `https://github.com/typesense/hnswlib.git` [WORKSPACE:187-191]().

### Storage Engine Configuration (RocksDB)
RocksDB is configured for high performance with several features disabled to minimize the binary footprint (e.g., BZIP, ZSTD, and NUMA support are disabled) [cmake/RocksDB.cmake:24-34](). Snappy compression is explicitly enabled via `add_definitions(-DSNAPPY)` [CMakeLists.txt:35]().

Sources: [CMakeLists.txt:35](), [CMakeLists.txt:64-65](), [cmake/H2O.cmake:3-4](), [cmake/H2O.cmake:8-15](), [cmake/RocksDB.cmake:3-4](), [cmake/RocksDB.cmake:8-15](), [cmake/RocksDB.cmake:24-34](), [cmake/hnsw.cmake:3-4](), [WORKSPACE:35-42](), [WORKSPACE:45-52](), [WORKSPACE:61-67](), [WORKSPACE:103-111](), [WORKSPACE:187-191]()

## Docker Development Environment

Typesense provides specialized Docker images to provide a consistent toolchain (GCC 10+) across platforms.

### Development Container Architecture
The `docker/development.Dockerfile` builds a complete environment starting from a custom Ubuntu base.

```mermaid
graph TD
    Base["Base: typesense/ubuntu-12-04-gcc:v10.1.0"]
    
    subgraph "Toolchain"
        Binutils["Binutils 2.36"]
        CMake["CMake 3.22.0"]
        GCC["GCC 10.1.0"]
    end
    
    subgraph "Pre-built Libraries"
        SSL["OpenSSL 1.1.1l"]
        ICU["ICU 68.2"]
        Protobuf["Protobuf 3.11.4"]
        GLog["GLog 0.6.0"]
    end
    
    Base --> Toolchain
    Toolchain --> SSL
    SSL --> ICU
    ICU --> Protobuf
    Protobuf --> GLog
```
Sources: [docker/development.Dockerfile:5-70]()

### Build Scripts
- `build.sh`: Local CMake-based build script [build.sh:1-33](). It cleans build directories and then invokes `cmake` to configure and build `typesense-server` and `typesense-test` targets [build.sh:12-25]().
- `docker-build.sh`: Orchestrates CMake builds inside the `typesense-development` container [docker-build.sh:41-43](). It handles cleaning, CMake configuration, and building the `typesense-server` target within a Docker container [docker-build.sh:13-43]().
- `ci_build_v2.sh`: The modern Bazel-based build script used in CI/CD pipelines [ci_build_v2.sh:48-50](). This script first builds protobuf dependencies, then optionally `whisper` with CUDA, and finally the main Typesense targets using Bazel [ci_build_v2.sh:36-49]().

Sources: [build.sh:1-33](), [build.sh:12-25](), [docker-build.sh:13-43](), [docker-build.sh:41-43](), [docker/development.Dockerfile:5-70](), [ci_build_v2.sh:36-49](), [ci_build_v2.sh:48-50]()

## Packaging and CI/CD

The final stage of the build process involves packaging the static binary into various formats.

### Binary Packaging
Release binaries are packaged as `.tar.gz` files containing the `typesense-server` binary and an MD5 checksum [docker-build.sh:62-68]().
- **Naming Convention**: `typesense-server-${TYPESENSE_VERSION}-${OS_FAMILY}-${ARCH_NAME}.tar.gz` [ci_build_v2.sh:63]().
- For CUDA builds, additional GPU dependencies like `libonnxruntime_providers_cuda.so` and `libwhisper_cuda_shared.so` are packaged into a separate `typesense-gpu-deps` tarball [ci_build_v2.sh:71-78]().

### Linux Distributions (DEB/RPM)
The script `debian-pkg/generate_deb_rpm.sh` handles the creation of Debian and Red Hat packages.
1. **DEB**: Created using `dpkg-deb` [debian-pkg/generate_deb_rpm.sh:57-58](). The script copies the `typesense-server` binary into the appropriate directory structure for the DEB package [debian-pkg/generate_deb_rpm.sh:45-46]().
2. **RPM**: Generated by converting the DEB package using `alien` and then running `rpmbuild` with a modified `.spec` file to handle GLIBC dependencies [debian-pkg/generate_deb_rpm.sh:64-98](). The `.spec` file is patched to correctly define `_use_internal_dependency_generator` and `__find_requires` [debian-pkg/generate_deb_rpm.sh:89-90]().

### Deployment Images
Deployment images are minimal, containing only the compiled binary and necessary configuration files. They are built using `docker/deployment.Dockerfile` [docker-build.sh:57-60]().

```mermaid
graph LR
    Binary["typesense-server binary"]
    Config["typesense-server.ini"]
    DockerFile["deployment.Dockerfile"]
    
    Binary --> Image["typesense/typesense:latest"]
    Config --> Image
    DockerFile --> Image
```
Sources: [docker-build.sh:57-60](), [docker-build.sh:62-68](), [ci_build_v2.sh:63](), [ci_build_v2.sh:71-78](), [debian-pkg/generate_deb_rpm.sh:45-46](), [debian-pkg/generate_deb_rpm.sh:57-58](), [debian-pkg/generate_deb_rpm.sh:64-98](), [debian-pkg/generate_deb_rpm.sh:89-90](), [debian-pkg/typesense-server/etc/typesense/typesense-server.ini:1-9]()

## Advanced Build Options

The build system supports several specialized configurations:
- **Sanitizers**: Thread sanitizer can be enabled via `USE_SANTINIZER` in CMake [CMakeLists.txt:7-19]().
- **Address Sanitizer (ASAN)**: Supported in Bazel via the `asan_mode` config setting [BUILD:176-178](). It adds `-fsanitize=address` and `-fno-omit-frame-pointer` compiler options [BUILD:165-168]().
- **CUDA Support**: Bazel builds can include GPU support via `--with-cuda`, which triggers the inclusion of `libonnxruntime_providers_cuda.so` [ci_build_v2.sh:18-20](). This is managed by the `cuda_home_repository` rule in `WORKSPACE` [WORKSPACE:4-6]().
- **Jemalloc**: Memory allocator configuration, including support for 16KB page sizes (`--with-jemalloc-lg-page16`) [ci_build_v2.sh:24-27](). This is controlled by the `enable_jemalloc_lg_page16` define [ci_build_v2.sh:25]().

Sources: [CMakeLists.txt:7-19](), [BUILD:165-168](), [BUILD:176-178](), [WORKSPACE:4-6](), [ci_build_v2.sh:18-20](), [ci_build_v2.sh:24-27](), [ci_build_v2.sh:25]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [api_tests/.env.example](api_tests/.env.example)
- [api_tests/.gitignore](api_tests/.gitignore)
- [api_tests/README.md](api_tests/README.md)
- [api_tests/bun.lock](api_tests/bun.lock)
- [api_tests/package.json](api_tests/package.json)
- [api_tests/src/constants.ts](api_tests/src/constants.ts)
- [api_tests/src/index.ts](api_tests/src/index.ts)
- [api_tests/src/manager.ts](api_tests/src/manager.ts)
- [api_tests/src/request.ts](api_tests/src/request.ts)
- [api_tests/tests/collections.test.ts](api_tests/tests/collections.test.ts)
- [api_tests/tests/conversation.test.ts](api_tests/tests/conversation.test.ts)
- [api_tests/tests/reference_cascade_delete_concurrent.test.ts](api_tests/tests/reference_cascade_delete_concurrent.test.ts)
- [api_tests/tests/reference_cluster_follower_node_restart.test.ts](api_tests/tests/reference_cluster_follower_node_restart.test.ts)
- [api_tests/tests/tei-integration.test.ts](api_tests/tests/tei-integration.test.ts)
- [test/collection_operations_test.cpp](test/collection_operations_test.cpp)
- [test/documents.jsonl](test/documents.jsonl)

</details>



The Typesense testing infrastructure is a multi-layered system designed to ensure correctness, reliability, and performance across different environments. It spans from low-level C++ unit tests to high-level API integration tests and automated performance benchmarks.

## 1. C++ Unit Tests

The core search engine logic, including data structures like the ART tree and the BatchedIndexer, is validated using a C++ testing suite. These tests are executed via Bazel.

*   **Execution**: Tests are run using the command `bazel test --cache_test_results=no --test_output=all //:typesense-test --test_timeout=900` [ .github/workflows/tests.yml:62-62 ]().
*   **Coverage**: Includes critical components such as the `CollectionOperationsTest` class [ test/collection_operations_test.cpp:9-10 ]() which tests operations like incrementing integer fields [ test/collection_operations_test.cpp:38-117 ]() and creating fields via optional operations [ test/collection_operations_test.cpp:119-156 ]().
*   **CI Integration**: The main test workflow builds the `typesense-server` binary and then runs the C++ test suite with a 15-minute timeout [ .github/workflows/tests.yml:56-62 ]().

**Sources:** [ .github/workflows/tests.yml:56-62 ](), [ test/collection_operations_test.cpp:9-156 ]()

---

## 2. API Integration Tests (TypeScript/Bun)

The API integration tests verify the end-to-end behavior of the Typesense HTTP API. These tests are written in TypeScript and executed using the Bun runtime.

### 2.1 Test Lifecycle and Phases
The `TypesenseTestRunner` manages the execution of tests across different server states (Phases) to ensure data persistence and cluster stability [ api_tests/src/index.ts:4-187 ]().

| Phase | Description |
| :--- | :--- |
| `SINGLE_FRESH` | Tests against a single, newly started node [ api_tests/src/index.ts:126-134 ](). |
| `SINGLE_RESTARTED` | Tests after a single node has been stopped and restarted [ api_tests/src/index.ts:136-144 ](). |
| `SINGLE_SNAPSHOT` | Tests after creating and restoring from a snapshot [ api_tests/src/index.ts:146-155 ](). |
| `MULTI_FRESH` | Tests against a 3-node Raft cluster [ api_tests/src/index.ts:157-165 ](). |
| `MULTI_RESTARTED` | Tests after all nodes in a multi-node cluster have been stopped and restarted [ api_tests/src/index.ts:167-175 ](). |
| `MULTI_SNAPSHOT` | Tests after creating a snapshot on the leader and restoring it across all nodes in a multi-node cluster [ api_tests/src/index.ts:177-185 ](). |
| `NO_PHASE` | Tests where the lifecycle of the Typesense server is entirely managed by the test itself [ api_tests/src/index.ts:117-124 ](). |

The phases within a given path (single-node or multi-node) run sequentially, with later phases reusing data from previous ones. Single-node and multi-node paths run in parallel to optimize build time [ api_tests/README.md:16-17 ]().

### 2.2 Process Management
The `TypesenseProcessManager` in the `api_tests` directory handles the lifecycle of the `typesense-server` binaries during testing [ api_tests/src/manager.ts:22-260 ]().

*   **Cluster Orchestration**: It configures 3-node clusters using ports `5108`, `6108`, and `7108` [ api_tests/src/manager.ts:28-32 ]().
*   **Leader Election**: It triggers manual leader election via the `/operations/vote` endpoint during cluster setup [ api_tests/src/manager.ts:181-190 ]().
*   **Cleanup**: It ensures data directories (e.g., `typesense-data-1`) are wiped between runs unless specifically testing persistence [ api_tests/src/manager.ts:52-69 ]().
*   **Request Helpers**: Provides `fetchSingleNode` [ api_tests/src/request.ts:3-13 ]() and `fetchMultiNode` [ api_tests/src/request.ts:27-37 ]() functions to simplify API calls, automatically injecting the API key and handling multi-node consistency checks [ api_tests/README.md:141-162 ]().

### 2.3 Integration Test Flow
```mermaid
graph TD
    subgraph "TypesenseTestRunner [api_tests/src/index.ts]"
        A["run(filters, testFile)"] --> B["cleanDataDirs()"]
        A --> C["singleServerTests(filters, testFile)"]
        A --> D["multiServerTests(filters, testFile)"]
        A --> E["noPhase(filters, testFile)"]
        A --> F["shutdown()"]

        subgraph "Single Server Tests"
            C --> C1["singleFresh(filters, testFile)"]
            C1 --> C1a["manager.startSingleNode()"]
            C1a --> C1b["runPhaseTests(Phases.SINGLE_FRESH, ...)"]
            C --> C2["singleRestarted(filters, testFile)"]
            C2 --> C2a["manager.restartSingleNode()"]
            C2a --> C2b["runPhaseTests(Phases.SINGLE_RESTARTED, ...)"]
            C --> C3["singleSnapshot(filters, testFile)"]
            C3 --> C3a["manager.createSnapshot(8108)"]
            C3a --> C3b["manager.restartSingleNode()"]
            C3b --> C3c["runPhaseTests(Phases.SINGLE_SNAPSHOT, ...)"]
        end

        subgraph "Multi Server Tests"
            D --> D1["multiFresh(filters, testFile)"]
            D1 --> D1a["manager.startMultiNode()"]
            D1a --> D1b["runPhaseTests(Phases.MULTI_FRESH, ...)"]
            D --> D2["multiRestarted(filters, testFile)"]
            D2 --> D2a["manager.restartMultiNode()"]
            D2a --> D2b["runPhaseTests(Phases.MULTI_RESTARTED, ...)"]
            D --> D3["multiSnapshot(filters, testFile)"]
            D3 --> D3a["manager.createSnapshot(5108)"]
            D3a --> D3b["manager.restartMultiNode()"]
            D3b --> D3c["runPhaseTests(Phases.MULTI_SNAPSHOT, ...)"]
        end

        E --> E1["runPhaseTests(Phases.NO_PHASE, ...)"]

        subgraph "runPhaseTests(phase, pattern, testFile)"
            H["bun test --test-name-pattern pattern testFile"]
            G, C1b, C2b, C3c, D1b, D2b, D3c, E1 --> H
        end
    end
```
**Sources:** [ api_tests/src/index.ts:4-187 ](), [ api_tests/src/manager.ts:22-190 ](), [ api_tests/README.md:16-17 ](), [ api_tests/src/request.ts:3-37 ](), [ api_tests/README.md:141-162 ]()

---

## 3. Benchmark Infrastructure

Typesense uses a dedicated benchmarking tool (`ts-cli`) located in the `benchmark/` directory. It uses **k6** to drive load and **InfluxDB/Grafana** for telemetry.

### 3.1 Architecture
The benchmark suite compares two different versions (commit hashes) of Typesense to detect performance regressions [ benchmark/src/commands/benchmark.ts:247-265 ]().

*   **K6Benchmarks**: Orchestrates the execution of load tests using Docker Compose [ benchmark/src/services/k6.ts:43-69 ]().
*   **TypesenseProcessManager**: A specialized manager for the benchmark environment that handles starting/stopping binaries on specific ports (e.g., 8108, 7108, 9107) [ benchmark/src/services/typesense-process.ts:152-176 ]().
*   **Reproduction Service**: If a benchmark fails (exceeds latency thresholds), this service generates a `reproduction-guide.md` containing `curl` commands and dataset links to help developers reproduce the slow queries [ benchmark/src/services/reproduction.ts:12-22 ]().

### 3.2 Scenario Configuration
Benchmarks are defined with strict failure thresholds for P95 latency [ benchmark/src/commands/benchmark.ts:95-188 ]().

| Scenario | 50 VU Threshold | 100 VU Threshold |
| :--- | :--- | :--- |
| `just_q` | 7ms | 7ms |
| `filter_simple` | 200ms | 200ms |
| `facet` | 1500ms | 1500ms |
| `group` | 6000ms | 6000ms |

### 3.3 Benchmark Data Flow
```mermaid
graph LR
    subgraph "Benchmark CLI [benchmark/src/commands/benchmark.ts]"
        CLI["ts-cli benchmark"] --> PM["TypesenseProcessManager"]
        CLI --> K6["K6Benchmarks"]
        PM --> B1["Binary A (Base)"]
        PM --> B2["Binary B (Current)"]
        K6 --> DOCKER["docker-compose run k6"]
        DOCKER --> B1
        DOCKER --> B2
        DOCKER --> INFLUX["InfluxDB"]
    end
```
**Sources:** [ benchmark/src/commands/benchmark.ts:95-265 ](), [ benchmark/src/services/k6.ts:43-117 ](), [ benchmark/src/services/typesense-process.ts:152-176 ](), [ benchmark/src/services/reproduction.ts:12-121 ]()

---

## 4. Continuous Integration (CI)

The testing infrastructure is orchestrated via GitHub Actions.

### 4.1 Test Workflow (`tests.yml`)
This workflow runs on every push and pull request [ .github/workflows/tests.yml:1-3 ]().
1.  **Build**: Compiles the server using Bazel [ .github/workflows/tests.yml:56-56 ]().
2.  **Unit Tests**: Runs C++ tests [ .github/workflows/tests.yml:62-62 ]().
3.  **API Tests**: Downloads the built artifact and runs the Bun-based integration tests [ .github/workflows/tests.yml:85-191 ]().
4.  **TEI Integration**: Includes steps to start a Text-Embeddings-Inference (TEI) container to test vector embedding features [ .github/workflows/tests.yml:176-181 ](). This is demonstrated in `tei-integration.test.ts` [ api_tests/tests/tei-integration.test.ts:66-96 ](), which creates a collection with TEI embedding and performs vector searches [ api_tests/tests/tei-integration.test.ts:145-181 ]().

### 4.2 Benchmark Workflow (`benchmark-testing.yml`)
Runs on a schedule (every 12 hours) or manually [ .github/workflows/benchmark-testing.yml:4-6 ]().
1.  **Binary Acquisition**: Downloads the binary from the latest successful `tests.yml` run and the one prior to it [ .github/workflows/benchmark-testing.yml:86-103 ]().
2.  **Comparison**: Executes the `ts-cli benchmark` command to compare the two binaries [ .github/workflows/benchmark-testing.yml:167-168 ]().
3.  **Persistence**: Uploads InfluxDB data as an artifact to track performance over time [ .github/workflows/benchmark-testing.yml:179-188 ]().

**Sources:** [ .github/workflows/tests.yml:1-191 ](), [ api_tests/tests/tei-integration.test.ts:66-181 ](), [ .github/workflows/benchmark-testing.yml:1-188 ]()

---

# Page: Benchmark Suite

# 7.3. Benchmark Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmark-testing.yml](.github/workflows/benchmark-testing.yml)
- [benchmark/docker-compose.yml](benchmark/docker-compose.yml)
- [benchmark/eslint.config.mjs](benchmark/eslint.config.mjs)
- [benchmark/grafana-dashboard.yaml](benchmark/grafana-dashboard.yaml)
- [benchmark/grafana-datasource.yaml](benchmark/grafana-datasource.yaml)
- [benchmark/influxdb.generated.conf](benchmark/influxdb.generated.conf)
- [benchmark/package-lock.json](benchmark/package-lock.json)
- [benchmark/package.json](benchmark/package.json)
- [benchmark/pnpm-lock.yaml](benchmark/pnpm-lock.yaml)
- [benchmark/src/benchmarks/search.ts](benchmark/src/benchmarks/search.ts)
- [benchmark/src/commands/benchmark.ts](benchmark/src/commands/benchmark.ts)
- [benchmark/src/commands/install.ts](benchmark/src/commands/install.ts)
- [benchmark/src/global.ts](benchmark/src/global.ts)
- [benchmark/src/index.ts](benchmark/src/index.ts)
- [benchmark/src/services/container.ts](benchmark/src/services/container.ts)
- [benchmark/src/services/docker.ts](benchmark/src/services/docker.ts)
- [benchmark/src/services/fs.ts](benchmark/src/services/fs.ts)
- [benchmark/src/services/git.ts](benchmark/src/services/git.ts)
- [benchmark/src/services/k6.ts](benchmark/src/services/k6.ts)
- [benchmark/src/services/openai-mock.ts](benchmark/src/services/openai-mock.ts)
- [benchmark/src/services/reproduction.ts](benchmark/src/services/reproduction.ts)
- [benchmark/src/services/typesense-dir.ts](benchmark/src/services/typesense-dir.ts)
- [benchmark/src/services/typesense-process.ts](benchmark/src/services/typesense-process.ts)
- [benchmark/src/utils/execa.ts](benchmark/src/utils/execa.ts)
- [benchmark/src/utils/package-info.ts](benchmark/src/utils/package-info.ts)
- [benchmark/test/entrypoint.test.ts](benchmark/test/entrypoint.test.ts)
- [benchmark/test/package-info.test.ts](benchmark/test/package-info.test.ts)
- [benchmark/tsup.config.ts](benchmark/tsup.config.ts)
- [src/main/benchmark.cpp](src/main/benchmark.cpp)
- [src/main/main.cpp](src/main/main.cpp)

</details>



The `benchmark/` directory houses a TypeScript CLI tool designed for comprehensive benchmarking of Typesense. This tool orchestrates k6-based load generation, manages Typesense process and container lifecycles, facilitates reproduction runs, and integrates with Grafana/InfluxDB for data visualization.

## Purpose and Scope

The primary purpose of the benchmark suite is to:
*   **Measure Performance:** Quantify Typesense's performance under various load conditions, including indexing and search operations.
*   **Identify Regressions:** Automatically detect performance degradations between different Typesense versions or commits.
*   **Reproduce Issues:** Provide a structured way to reproduce performance-related issues with detailed steps and configurations.
*   **Visualize Metrics:** Offer dashboards for real-time and historical performance analysis using Grafana and InfluxDB.

The suite focuses on end-to-end benchmarking, from setting up Typesense instances to running load tests and collecting metrics.

## Architecture and Data Flow

The benchmark suite is a Node.js application written in TypeScript, leveraging several external tools and services.

```mermaid
graph TD
    A[User CLI: `ts-cli benchmark`] --> B{Commander.js}
    B --> C[Benchmark Command Handler]
    C --> D[FilesystemService]
    C --> E[GitService]
    C --> F[TypesenseProcessManager]
    C --> G[K6Benchmarks]
    C --> H[ReproductionService]
    C --> I[InfluxDB]
    G --> J[Docker Compose]
    J --> K[k6 Load Generator]
    J --> L[InfluxDB]
    J --> M[Grafana]
    K --> N[Typesense Instance (under test)]
    N --> L
    L --> I
    I --> C
    H --> O[Reproduction Guide (Markdown)]
    M --> P[Grafana Dashboards]

    subgraph Benchmark CLI (TypeScript)
        B
        C
        D
        E
        F
        G
        H
        I
    end

    subgraph External Services
        J
        K
        L
        M
        N
        O
        P
    end

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
    style J fill:#fcf,stroke:#333,stroke-width:2px
    style K fill:#fcf,stroke:#333,stroke-width:2px
    style L fill:#fcf,stroke:#333,stroke-width:2px
    style M fill:#fcf,stroke:#333,stroke-width:2px
    style N fill:#fcf,stroke:#333,stroke-width:2px
    style O fill:#fcf,stroke:#333,stroke-width:2px
    style P fill:#fcf,stroke:#333,stroke-width:2px
```
**Diagram: Benchmark Suite Architecture and Data Flow**
Sources: [benchmark/src/commands/benchmark.ts:1-32](), [benchmark/src/index.ts:1-32]()

1.  **User Interaction**: The user initiates benchmarks via the `ts-cli benchmark` command [benchmark/src/index.ts:22]().
2.  **Command Parsing**: `commander.js` parses the CLI arguments and options [benchmark/src/index.ts:13]().
3.  **Benchmark Command Handler**: The `benchmark` command handler [benchmark/src/commands/benchmark.ts:22]() orchestrates the entire process.
4.  **Filesystem Management**: `FilesystemService` [benchmark/src/services/fs.ts:15]() handles directory creation, cleanup, and dataset management.
5.  **Git Operations**: `GitService` manages cloning and checking out specific Typesense commits.
6.  **Typesense Orchestration**: `TypesenseProcessManager` [benchmark/src/services/typesense-process.ts:152]() starts, stops, and manages Typesense server processes, potentially building them from source or using pre-built binaries.
7.  **k6 Load Generation**: `K6Benchmarks` [benchmark/src/services/k6.ts:43]() executes k6 scripts to generate load against the Typesense instances.
8.  **Docker Integration**: `docker-compose` [benchmark/docker-compose.yml]() is used to spin up supporting services like InfluxDB and Grafana.
9.  **Metrics Collection**: k6 sends metrics directly to InfluxDB [benchmark/src/services/k6.ts:109-114]().
10. **Data Analysis**: The `benchmark` command handler queries InfluxDB to retrieve and analyze benchmark results [benchmark/src/commands/benchmark.ts:700-704]().
11. **Reporting**: Results are formatted and displayed in the console, and a reproduction guide can be generated by `ReproductionService` [benchmark/src/services/reproduction.ts:12]().
12. **Visualization**: Grafana dashboards [benchmark/grafana-dashboard.yaml]() provide a visual representation of the collected metrics.

## Key Components and Implementation Details

### CLI Entrypoint

The main entry point for the benchmark CLI is `benchmark/src/index.ts` [benchmark/src/index.ts:1-32](). It uses `commander.js` to define the `benchmark` and `install` commands.

```typescript
// benchmark/src/index.ts
import { Command } from "commander";
import { benchmark } from "@/commands/benchmark";
import { install } from "@/commands/install";

function main() {
  const program = new Command()
    .name("Typesense CLI")
    .description("Utilities for Typesense. Benchmark versions, build and install versions, run integration tests, etc.")
    .version("1.0.0", "-v, --version", "output the current version")
    .enablePositionalOptions(true)
    .passThroughOptions(true)
    .helpCommand(true);

  program.addCommand(install);
  program.addCommand(benchmark);

  if (process.argv.length <= 2) {
    program.help();
  }

  program.parse(process.argv);
}

main();
```
Sources: [benchmark/src/index.ts:1-32]()

### Benchmark Command (`benchmark/src/commands/benchmark.ts`)

This is the core command that orchestrates the benchmarking process. It handles:
*   **Configuration Loading**: Loads benchmark configuration, including failure thresholds for various scenarios [benchmark/src/commands/benchmark.ts:73-238]().
*   **Option Parsing**: Parses command-line options such as `containerName`, `imageName`, `typesenseGitUrl`, `commitHashes`, `binaries`, `apiKey`, `batchSize`, and `duration` [benchmark/src/commands/benchmark.ts:240-261]().
*   **Service Initialization**: Initializes various services like `ServiceContainer`, `TypesenseProcessManager`, `K6Benchmarks`, and `ReproductionService` [benchmark/src/commands/benchmark.ts:21-25]().
*   **Typesense Instance Management**: Manages the lifecycle of Typesense instances, including starting, stopping, and restarting processes for different commits [benchmark/src/commands/benchmark.ts:300-304]().
*   **k6 Execution**: Triggers k6 benchmarks for both indexing and searching [benchmark/src/commands/benchmark.ts:490-500]().
*   **Metrics Retrieval and Analysis**: Connects to InfluxDB to fetch performance metrics (e.g., p95 latency) and compares them between different Typesense versions [benchmark/src/commands/benchmark.ts:700-704]().
*   **Reporting**: Displays benchmark results in a formatted table and generates a reproduction guide if failures occur [benchmark/src/commands/benchmark.ts:790-800]().

The `benchmark` command supports comparing two different Typesense binaries or commits. It runs benchmarks for the "old" version, then the "new" version, and compares the results.

```mermaid
graph TD
    A[CLI Command `ts-cli benchmark`] --> B{Parse Options}
    B --> C[Load Config]
    C --> D[Initialize Services]
    D --> E[Setup Working Directory]
    E --> F{Has `binaries` option?}
    F -- Yes --> G[Use provided binaries]
    F -- No --> H[Clone Typesense Git Repo]
    H --> I[Checkout Old Commit]
    I --> J[Build Old Binary]
    J --> K[Start Old Typesense Process]
    K --> L[Run K6 Indexing Benchmark (Old)]
    L --> M[Run K6 Search Benchmark (Old)]
    M --> N[Stop Old Typesense Process]
    N --> O[Checkout New Commit]
    O --> P[Build New Binary]
    P --> Q[Start New Typesense Process]
    Q --> R[Run K6 Indexing Benchmark (New)]
    R --> S[Run K6 Search Benchmark (New)]
    S --> T[Stop New Typesense Process]
    T --> U[Fetch Metrics from InfluxDB]
    U --> V[Compare Results]
    V --> W[Display Report]
    W --> X{Failures?}
    X -- Yes --> Y[Generate Reproduction Guide]
    X -- No --> Z[Success]

    subgraph Typesense Orchestration
        K
        Q
    end

    subgraph K6 Load Generation
        L
        M
        R
        S
    end

    subgraph Data Analysis
        U
        V
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
    style J fill:#ccf,stroke:#333,stroke-width:2px
    style K fill:#ccf,stroke:#333,stroke-width:2px
    style L fill:#ccf,stroke:#333,stroke-width:2px
    style M fill:#ccf,stroke:#333,stroke-width:2px
    style N fill:#ccf,stroke:#333,stroke-width:2px
    style O fill:#ccf,stroke:#333,stroke-width:2px
    style P fill:#ccf,stroke:#333,stroke-width:2px
    style Q fill:#ccf,stroke:#333,stroke-width:2px
    style R fill:#ccf,stroke:#333,stroke-width:2px
    style S fill:#ccf,stroke:#333,stroke-width:2px
    style T fill:#ccf,stroke:#333,stroke-width:2px
    style U fill:#ccf,stroke:#333,stroke-width:2px
    style V fill:#ccf,stroke:#333,stroke-width:2px
    style W fill:#ccf,stroke:#333,stroke-width:2px
    style X fill:#ccf,stroke:#333,stroke-width:2px
    style Y fill:#ccf,stroke:#333,stroke-width:2px
    style Z fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: Benchmark Command Execution Flow**
Sources: [benchmark/src/commands/benchmark.ts:240-800]()

### Typesense Process Manager (`benchmark/src/services/typesense-process.ts`)

The `TypesenseProcessManager` class [benchmark/src/services/typesense-process.ts:152]() is responsible for managing local Typesense server processes.
*   **`TypesenseProcessController`**: Represents a single running Typesense instance [benchmark/src/services/typesense-process.ts:45-150](). It wraps a `ChildProcess` and provides methods for disposal and event handling.
*   **Process Lifecycle**: Handles starting (`startProcess` [benchmark/src/services/typesense-process.ts:260-309]()), stopping (`stopProcess` [benchmark/src/services/typesense-process.ts:196-206]()), and restarting (`restartProcess` [benchmark/src/services/typesense-process.ts:178-193]()) Typesense instances.
*   **Configuration**: Generates Typesense configuration files and data directories for each instance [benchmark/src/services/typesense-process.ts:311-330]().
*   **Health Checks**: Waits for Typesense instances to become healthy before proceeding with benchmarks [benchmark/src/services/typesense-process.ts:332-350]().
*   **Cluster Management**: Supports running multiple Typesense nodes, though the current benchmark setup often focuses on single-node performance. `nodeToPortMap` defines default ports for multiple nodes [benchmark/src/services/typesense-process.ts:172-176]().
*   **Exit Handling**: Registers global exit handlers to ensure all Typesense processes are gracefully terminated [benchmark/src/services/typesense-process.ts:490-566]().

### k6 Benchmarks (`benchmark/src/services/k6.ts`)

The `K6Benchmarks` class [benchmark/src/services/k6.ts:43]() integrates with k6 for load generation.
*   **`performSearchBenchmark()`**: Executes k6 scripts for search operations [benchmark/src/services/k6.ts:71-77]().
*   **`performIndexingBenchmark()`**: Executes k6 scripts for indexing operations, including creating the collection and importing data [benchmark/src/services/k6.ts:79-87]().
*   **`executeK6Benchmark()`**: A private method that runs the k6 command using `docker-compose run k6` [benchmark/src/services/k6.ts:90-117](). It passes environment variables (`API_KEY`, `PORT`, `COLLECTION_NAME`, `DURATION`, `BATCH_SIZE`, `COMMIT_HASH`) to the k6 script [benchmark/src/services/k6.ts:197-210]().
*   **Collection Schema**: Defines the `COLLECTION_SCHEMA` used for benchmarking, which includes fields like `album_name`, `country`, `genres`, etc. [benchmark/src/services/k6.ts:48-63]().
*   **Dataset**: Specifies the `DATASET_URL` for the musicbrainz dataset used in benchmarks [benchmark/src/services/k6.ts:47]().
*   **Result Handling**: Parses k6 output to check for successful checks and reports errors or warnings [benchmark/src/services/k6.ts:129-195]().

The k6 scripts themselves are located in `benchmark/src/benchmarks/`. For example, `benchmark/src/benchmarks/search.ts` defines various search scenarios.

### Reproduction Service (`benchmark/src/services/reproduction.ts`)

The `ReproductionService` [benchmark/src/services/reproduction.ts:12]() generates a Markdown file (`reproduction-guide.md`) that details the steps to reproduce benchmark failures.
*   **`generateReproductionFile()`**: Takes failing and passing benchmark results, commit hash, and API key to construct the guide [benchmark/src/services/reproduction.ts:13-22]().
*   **`generateScenariosMarkdown()`**: Formats individual benchmark scenarios, including search parameters and `curl` commands, for easy reproduction [benchmark/src/services/reproduction.ts:33-82]().
*   **`formatSearchParams()`**: Converts search parameters into a URL-encoded query string [benchmark/src/services/reproduction.ts:24-30]().
*   The guide includes `curl` commands for creating the collection, importing data, and executing specific search queries, making it straightforward to replicate the exact conditions of a benchmark run.

### Docker Compose (`benchmark/docker-compose.yml`)

The `docker-compose.yml` file [benchmark/docker-compose.yml]() defines the services required for the benchmark environment:
*   **`influxdb`**: A time-series database for storing k6 metrics.
*   **`grafana`**: A data visualization tool connected to InfluxDB to display benchmark results.
*   **`k6`**: The load generation tool, configured to send metrics to InfluxDB.

The `benchmark-testing.yml` GitHub Actions workflow [benchmark/.github/workflows/benchmark-testing.yml:1-201]() uses `docker compose up -d` to start these services before running benchmarks.

### InfluxDB and Grafana Integration

*   **InfluxDB**: k6 is configured to output metrics directly to InfluxDB [benchmark/influxdb.generated.conf](). The `benchmark` command then queries this database to retrieve historical and current performance data [benchmark/src/commands/benchmark.ts:700-704]().
*   **Grafana**: Pre-configured Grafana dashboards [benchmark/grafana-dashboard.yaml]() are provided to visualize the metrics stored in InfluxDB. This allows for easy monitoring and comparison of performance trends over time. The `grafana-datasource.yaml` [benchmark/grafana-datasource.yaml]() configures Grafana to connect to the InfluxDB service.

### CI/CD Integration (`.github/workflows/benchmark-testing.yml`)

The `benchmark-testing.yml` GitHub Actions workflow [benchmark/.github/workflows/benchmark-testing.yml:1-201]() automates benchmark runs.
*   **Trigger**: Scheduled to run periodically (`cron: '0 */12 * * *'`) and can be manually triggered (`workflow_dispatch`) [benchmark/.github/workflows/benchmark-testing.yml:4-7]().
*   **Binary Acquisition**: Downloads Typesense server binaries from previous successful `tests.yml` workflow runs for comparison [benchmark/.github/workflows/benchmark-testing.yml:86-103]().
*   **Environment Setup**: Sets up Node.js, installs dependencies, and builds the benchmark CLI [benchmark/.github/workflows/benchmark-testing.yml:143-157]().
*   **Docker Services**: Starts InfluxDB and Grafana using `docker compose up -d` [benchmark/.github/workflows/benchmark-testing.yml:131]().
*   **Benchmark Execution**: Runs the `ts-cli benchmark` command, comparing the downloaded binaries [benchmark/.github/workflows/benchmark-testing.yml:159-169]().
*   **Artifact Upload**: Uploads the InfluxDB data directory as an artifact, allowing for persistence and further analysis [benchmark/.github/workflows/benchmark-testing.yml:179-186]().

Sources:
- [benchmark/.github/workflows/benchmark-testing.yml:1-201]()
- [benchmark/docker-compose.yml]()
- [benchmark/grafana-dashboard.yaml]()
- [benchmark/grafana-datasource.yaml]()
- [benchmark/influxdb.generated.conf]()
- [benchmark/package.json:1-79]()
- [benchmark/pnpm-lock.yaml:1-132]()
- [benchmark/src/benchmarks/search.ts]()
- [benchmark/src/commands/benchmark.ts:1-1073]()
- [benchmark/src/commands/install.ts]()
- [benchmark/src/global.ts]()
- [benchmark/src/index.ts:1-32]()
- [benchmark/src/services/container.ts]()
- [benchmark/src/services/docker.ts]()
- [benchmark/src/services/fs.ts:15-239]()
- [benchmark/src/services/git.ts]()
- [benchmark/src/services/k6.ts:43-237]()
- [benchmark/src/services/openai-mock.ts]()
- [benchmark/src/services/reproduction.ts:12-120]()
- [benchmark/src/services/typesense-dir.ts]()
- [benchmark/src/services/typesense-process.ts:1-566]()
- [benchmark/src/utils/execa.ts:1-21]()
- [benchmark/src/utils/package-info.ts]()
- [benchmark/test/entrypoint.test.ts]()
- [benchmark/test/package-info.test.ts]()
- [benchmark/tsup.config.ts]()
- [src/main/benchmark.cpp:1-202]()
- [src/main/main.cpp:1-91]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/art.h](include/art.h)
- [include/collection.h](include/collection.h)
- [include/field.h](include/field.h)
- [include/filter.h](include/filter.h)
- [include/filter_result_iterator.h](include/filter_result_iterator.h)
- [include/index.h](include/index.h)
- [src/art.cpp](src/art.cpp)
- [src/collection.cpp](src/collection.cpp)
- [src/field.cpp](src/field.cpp)
- [src/filter.cpp](src/filter.cpp)
- [src/filter_result_iterator.cpp](src/filter_result_iterator.cpp)
- [src/index.cpp](src/index.cpp)
- [test/art_test.cpp](test/art_test.cpp)
- [test/collection_all_fields_test.cpp](test/collection_all_fields_test.cpp)
- [test/collection_filtering_test.cpp](test/collection_filtering_test.cpp)
- [test/collection_nested_fields_test.cpp](test/collection_nested_fields_test.cpp)
- [test/collection_sorting_test.cpp](test/collection_sorting_test.cpp)
- [test/collection_specific_test.cpp](test/collection_specific_test.cpp)
- [test/filter_test.cpp](test/filter_test.cpp)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the Typesense engine. It serves as a technical reference for engineers to map natural language concepts to their specific implementations in the C++ source code.

## Core System Entities

### Collection
The top-level organizational unit in Typesense, analogous to a table in a relational database. A `Collection` contains a schema, metadata, and an `Index` instance that manages the actual document data.
*   **Implementation**: Defined in `Collection` class [include/collection.h:61-145]().
*   **Data Flow**: When a document is added via `Collection::add` [src/collection.cpp:106-121](), it is validated, assigned a `seq_id`, and then passed to the internal `Index` for structural indexing.
*   **Key Files**: `src/collection.cpp`(), `include/collection.h`().

### Index
The engine that manages the in-memory data structures for a specific collection. It coordinates multiple specialized sub-indexes (ART, HNSW, Numeric Tries) to provide search, filter, and sort capabilities.
*   **Implementation**: `Index` class [include/index.h:54-152]().
*   **Role**: Acts as the primary orchestrator for search execution through the `Index::search` method [src/index.cpp:1-24]().
*   **Key Files**: `src/index.cpp`(), `include/index.h`().

### CollectionManager
A singleton orchestrator responsible for the lifecycle of all collections in the system. It handles collection creation, loading from disk, and schema updates.
*   **Implementation**: `CollectionManager` class [src/collection_manager.cpp:22-30]().
*   **Key Functions**: `init_collection` [src/collection_manager.cpp:26-30]() (initializes a collection from metadata) and `create_collection` [src/collection_manager.cpp:174-175]().
*   **Key Files**: `src/collection_manager.cpp`(), `include/collection_manager.h`().

## Indexing & Search Terms

### ART (Adaptive Radix Tree)
The primary data structure used for indexing string fields to support prefix search and typo tolerance.
*   **Implementation**: `art_tree` [include/art.h:9-10]().
*   **Usage**: Initialized for every string field in `Index::Index` [src/index.cpp:75-78]().
*   **Key Files**: `src/art.cpp`(), `include/art.h`().

### HNSW (Hierarchical Navigable Small World)
The graph-based index used for high-performance vector (nearest neighbor) searches.
*   **Implementation**: `hnsw_index_t` [src/index.cpp:70-71]().
*   **Usage**: Managed within the `vector_index` map in the `Index` class [include/index.h:32]().
*   **Key Files**: `src/index.cpp`(), `include/vector_query_ops.h`().

### Posting List
A list of document identifiers (specifically `seq_id`s) associated with a particular token or term. Typesense uses an optimized `posting_list_t` that supports compression and efficient merging.
*   **Implementation**: `posting_list_t` [include/posting_list.h:22]().
*   **Data Structure**: Uses `id_list_t` for storing the actual sequence IDs [include/id_list.h:28]().
*   **Key Files**: `src/posting_list.cpp`(), `include/posting_list.h`().

### seq_id (Sequence ID)
An internal, monotonically increasing `uint32_t` assigned to every document within a collection. All internal indexes (ART, Numeric Tries, etc.) store `seq_id`s rather than the user-provided string `id`.
*   **Reference**: Managed by `next_seq_id` in `Collection` [src/collection.cpp:61-81]().

## Mapping: Natural Language to Code Entities

The following diagram bridges high-level search concepts to the specific classes and functions that implement them.

**Search Execution Pipeline**
```mermaid
graph TD
    subgraph "API Layer"
        A["HTTP Request"] --> B["HttpServer::on_accept"]
        B --> C["core_api::handle_search"]
    end

    subgraph "Orchestration"
        C --> D["Collection::search"]
        D --> E["search_args (Struct)"]
    end

    subgraph "Index Execution"
        E --> F["Index::search"]
        F --> G["art_search (Text)"]
        F --> H["NumericTrie::find (Filters)"]
        F --> I["hnswlib::searchKnn (Vectors)"]
    end

    subgraph "Result Processing"
        G & H & I --> J["Topster::insert (Ranking)"]
        J --> K["Collection::get_documents_json"]
    end
```
Sources: [src/http_server.cpp:49-62](), [include/index.h:137-210](), [src/index.cpp:64-97](), [src/collection.cpp:106-121]()

## Data Structures & Domain Concepts

### Field & Schema
The `field` struct defines the properties of a document attribute, such as its type, whether it is faceted, or if it should be indexed for infix search.
*   **Implementation**: `field` struct [include/field.h:116-174]().
*   **Field Types**: Supported types include `STRING`, `INT32`, `FLOAT`, `GEOPOINT`, and their array counterparts [include/field.h:19-39]().
*   **Key Files**: `src/field.cpp`(), `include/field.h`().

### Filter Tree
A recursive structure used to represent complex boolean filter expressions (e.g., `(a AND b) OR c`).
*   **Implementation**: `filter_node_t` [include/filter.h:157]().
*   **Execution**: Evaluated using the `filter_result_iterator_t` to lazily or eagerly fetch matching `seq_id`s [src/filter_result_iterator.cpp:1-18]().
*   **Key Files**: `src/filter.cpp`(), `src/filter_result_iterator.cpp`().

### Facet Index
Specialized structures used to compute counts for field values during search. Typesense uses a combination of `facet_index_t` and `facet_map_t`.
*   **Implementation**: `facet_index_t` [include/facet_index.h:62]().
*   **Initialization**: Triggered if a field has `facet: true` in the schema [src/index.cpp:109-112]().
*   **Key Files**: `src/facet_index.cpp`(), `include/facet_index.h`().

### Store
The persistence abstraction layer, primarily wrapping RocksDB, used to store the raw document JSON and Raft logs.
*   **Implementation**: `Store` class [include/store.h:12]().
*   **Usage**: Injected into `Collection` and `Index` during initialization [src/collection.cpp:81]().

## System Components

**Collection & Index Initialization**
```mermaid
graph LR
    subgraph "System Startup"
        Start["run_server"] --> CM["CollectionManager::load"]
    end

    subgraph "Object Graph"
        CM --> COLL["Collection Object (Collection)"]
        COLL --> IDX["Index Object (Index)"]
        IDX --> ART["art_tree (Text Index)"]
        IDX --> NT["NumericTrie (Range Index)"]
        IDX --> HNSW["hnsw_index_t (Vector Index)"]
        COLL --> ST["Store (RocksDB)"]
    end
```
Sources: [src/collection_manager.cpp:26-30](), [src/index.cpp:54-97](), [src/collection.cpp:61-94]()

### Raft Server
The component handling distributed consensus and replication across multiple Typesense nodes.
*   **Implementation**: `RaftServer` class [src/raft_server.cpp:11]().
*   **Role**: Ensures that collection metadata and document writes are consistent across the cluster.
*   **Key Files**: `src/raft_server.cpp`(), `include/raft_server.h`().

### HTTP Server
The H2O-based server that handles incoming REST API requests.
*   **Implementation**: `HttpServer` class [src/http_server.cpp:17-47]().
*   **Handler**: Uses `catch_all_handler` to route requests to the `core_api` layer [src/http_server.cpp:28]().
*   **Key Files**: `src/http_server.cpp`(), `include/http_server.h`().

### Topster
A template class used for maintaining the "Top K" results during search, handling the ranking and sorting logic.
*   **Implementation**: `Topster<KV>` [include/topster.h:179]().
*   **Usage**: Used in `search_args` to collect hits from different index lookups [include/index.h:179-180]().