# Page: GhidraSQL Overview

# GhidraSQL Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [VERSION](VERSION)
- [prompts/ghidrasql_agent.md](prompts/ghidrasql_agent.md)

</details>



GhidraSQL is a high-performance SQL interface for Ghidra program databases. It exposes the internal state of a reverse engineering project—including disassembly, decompilation, cross-references, and type systems—as a relational database. This allows security researchers and reverse engineers to perform complex analysis using standard SQL `SELECT` statements and modify the underlying Ghidra database via `UPDATE` operations.

The project bridges the gap between Ghidra's Java-based API and modern data analysis workflows, enabling powerful pattern matching, statistical analysis, and automated annotations without the overhead of writing custom Java scripts or plugins.

### Key Capabilities

*   **Relational Analysis**: Perform complex `JOIN` operations across functions, symbols, and cross-references to identify code patterns.
*   **On-Demand Decompilation**: Access C-like pseudocode and local variable metadata via virtual tables that trigger Ghidra's decompiler as needed [prompts/ghidrasql_agent.md:173-183]().
*   **Write-Back Support**: Rename functions, update signatures, and retype local variables directly through SQL `UPDATE` statements [README.md:147-152]().
*   **Dual-Mode Operation**: Run headlessly for automated CI/CD pipelines or connect to a live Ghidra GUI session for interactive REPL-driven analysis [README.md:102-111]().
*   **Embedded HTTP Server**: Expose the SQL engine as a REST API for programmatic access from external tools [README.md:113-119]().

### High-Level Architecture

GhidraSQL operates as a client-server system where the `ghidrasql` binary acts as a query engine and the `LibGhidraHost` Ghidra extension acts as the data provider.

#### System Component Flow
The following diagram illustrates how a user query traverses the system from the CLI/HTTP interface down to the Ghidra database.

**Diagram: Query Execution Path**
```mermaid
graph TD
    User["User / AI Agent"] -- "SQL Query" --> CLI["ghidrasql CLI / HTTP"]
    
    subgraph "GhidraSQL Process (C++)"
        CLI --> QE["QueryEngine"]
        QE --> TR["TableRegistry (entities_tables.cpp)"]
        TR --> EDS["Entity Derivation & Synthesis (entities_detail.cpp)"]
        EDS --> SRC["Source Abstraction (ghidrasql::Source)"]
    end
    
    subgraph "Ghidra Process (Java)"
        SRC -- "HTTP RPC" --> LGH["LibGhidraHost Extension"]
        LGH --> GDB["Ghidra Program DB"]
    end
```
Sources: [README.md:7-25](), [README.md:157-173]()

### Logical Mapping: SQL to Ghidra Entities

GhidraSQL maps abstract Ghidra concepts into concrete SQL entities. This mapping allows users to treat binary artifacts as rows in a table.

**Diagram: Entity Mapping**
```mermaid
graph LR
    subgraph "SQL Space"
        T1["Table: funcs"]
        T2["Table: xrefs"]
        T3["Table: pseudocode"]
        T4["Table: types"]
    end

    subgraph "Ghidra Entity Space"
        E1["Function (Address, Size, Signature)"]
        E2["Reference (From, To, Type)"]
        E3["Decompiler Result (ClangTokenGroup)"]
        E4["DataType (Structure, Enum, Typedef)"]
    end

    T1 <==> E1
    T2 <==> E2
    T3 <==> E3
    T4 <==> E4
```
Sources: [prompts/ghidrasql_agent.md:7-22](), [README.md:123-155]()

### Major Subsystems

*   **Source Layer**: An abstraction layer that handles communication with the Ghidra backend. The primary implementation is `LibGhidraSource`, which communicates via HTTP RPC to the `LibGhidraHost` extension.
*   **Entity Derivation**: Logic that synthesizes high-level information (like cyclomatic complexity or CFG edges) from raw Ghidra data.
*   **Virtual Table Registry**: Defines the schema for over 50 virtual tables and views, handling the mapping between SQL rows and Ghidra objects.
*   **Query Engine**: Built on top of `libxsql`, this engine manages statement execution, caching, and transaction-like "write-back" lifecycles.

### Next Steps

For a deeper dive into specific areas of GhidraSQL, refer to the following child pages:

*   **[Getting Started & Installation](#1.1)**: Instructions on building the C++ components and installing the Ghidra extension.
*   **[Core Concepts & Terminology](#1.2)**: Definitions of Effective Addresses (EA), Row models, and the "live-source" pattern used for real-time updates.

Sources: [README.md:30-92](), [prompts/ghidrasql_agent.md:32-60]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [install-prompt.md](install-prompt.md)

</details>



This page provides a comprehensive guide to setting up `ghidrasql`, its prerequisites, and its mandatory companion components. `ghidrasql` acts as a SQL bridge to Ghidra, requiring a specialized extension (`LibGhidraHost`) to be installed in the Ghidra environment to facilitate remote procedure calls (RPC).

## Prerequisites

Before beginning the installation, ensure the following dependencies are available in your environment:

| Component | Requirement | Purpose |
| :--- | :--- | :--- |
| **Ghidra** | 12.1+ | The target reverse engineering suite. |
| **JDK** | 21 | Required for Ghidra and the extension build. |
| **C++ Compiler** | C++20 (MSVC 2022, GCC 12+, Clang 15+) | To build the `ghidrasql` binary. |
| **CMake** | 3.20+ | Build system generator. |
| **Gradle** | 8.0+ | Required to build the Ghidra extension. |
| **libghidra** | Latest `main` | Provides the C++ SDK and the Ghidra extension. |

Sources: [README.md:43-50](), [install-prompt.md:13-22]()

---

## Installation Paths

There are two primary ways to install `ghidrasql`: using an **AI-agent-assisted path** (recommended for speed) or a **manual path**.

### 1. AI-Agent Assisted (Recommended)
The repository includes a specialized runbook designed for AI coding agents (e.g., Claude Code, Cursor, Aider). 
1. Point your agent at the file `install-prompt.md`.
2. The agent will follow the self-contained runbook, which includes explicit verification gates for preflight checks, building `libghidra`, and verifying the `ghidrasql` build.

Sources: [README.md:5-17](), [install-prompt.md:1-9]()

### 2. Manual Installation

#### Step A: Clone Repositories
`ghidrasql` depends on the `libghidra` C++ SDK for its communication layer.

```bash
git clone https://github.com/0xeb/libghidra.git
git clone https://github.com/0xeb/ghidrasql.git
```
Sources: [README.md:51-56](), [install-prompt.md:66-71]()

#### Step B: Install the LibGhidraHost Extension
This extension must be installed in your Ghidra distribution to allow `ghidrasql` to query the database.

```bash
cd libghidra/ghidra-extension
gradle installExtension -PGHIDRA_INSTALL_DIR=/path/to/ghidra_dist
```
This command places the extension into `$GHIDRA_INSTALL_DIR/Ghidra/Extensions/LibGhidraHost`.

Sources: [README.md:58-64](), [install-prompt.md:81-89]()

#### Step C: Build Ghidrasql
The build uses CMake. You must point `GHIDRASQL_LIBGHIDRA_DIR` to the `cpp` subdirectory of your `libghidra` clone.

**Windows (MSVC):**
```bash
cd ghidrasql
cmake -B build -G "Visual Studio 17 2022" -DGHIDRASQL_LIBGHIDRA_DIR=../libghidra/cpp
cmake --build build --config Release
```

**Linux/macOS:**
```bash
cd ghidrasql
cmake -B build -DGHIDRASQL_LIBGHIDRA_DIR=../libghidra/cpp -DCMAKE_BUILD_TYPE=Release
cmake --build build -j
```
Sources: [README.md:66-81](), [install-prompt.md:103-119]()

---

## Build System Implementation

The `CMakeLists.txt` manages complex dependency resolution, particularly for `libghidra` and `libxsql`. It prioritizes local checkouts if paths are provided, otherwise it falls back to `FetchContent`.

### Dependency Flow
The following diagram illustrates how the build system resolves the core libraries required to produce the `ghidrasql` binary.

**GhidraSQL Build Dependency Resolution**
```mermaid
graph TD
    subgraph "External Dependencies"
        A["cpp-httplib (v0.16.3)"]
        B["libxsql (v0.0.1)"]
        C["libghidra::client"]
    end

    subgraph "CMake Options"
        D["GHIDRASQL_LIBGHIDRA_DIR"]
        E["GHIDRASQL_LIBXSQL_DIR"]
    end

    D -- "find_package / add_subdirectory" --> C
    E -- "add_subdirectory" --> B
    A -- "FetchContent" --> B
    A -- "FetchContent" --> C
    
    B --> F["ghidrasql binary"]
    C --> F
    
    style F stroke-width:4px
```
Sources: [CMakeLists.txt:14-21](), [CMakeLists.txt:44-53](), [CMakeLists.txt:55-72](), [CMakeLists.txt:79-110]()

### Key Build Options
* `GHIDRASQL_WITH_LIBGHIDRA`: Must be `ON`. `ghidrasql` requires the libghidra C++ source adapters to function. [CMakeLists.txt:14-14](), [CMakeLists.txt:74-77]()
* `XSQL_WITH_THINCLIENT`: Forced to `ON` to ensure the SQL engine can communicate over the network if needed. [CMakeLists.txt:40-40]()
* `GHIDRASQL_STATIC_MSVC_RUNTIME`: Controls whether to link the MSVC runtime statically. [CMakeLists.txt:15-17]()

---

## Running the First Query

Once built, you can run `ghidrasql` in several modes. The most common "first run" is the **Headless One-Shot** mode, which automates the entire Ghidra lifecycle.

### Headless One-Shot Query
This command imports a binary, analyzes it, executes a SQL query, and shuts down.

```bash
ghidrasql --ghidra /path/to/ghidra_dist \
  --binary target.exe \
  --project ./projects --project-name demo \
  -q "SELECT name, address, size FROM funcs ORDER BY size DESC LIMIT 10"
```
Sources: [README.md:83-92]()

### Execution Data Flow
When you execute a query, the data flows from the Ghidra JVM process through the `LibGhidraHost` extension to the `ghidrasql` C++ client.

**Query Execution Flow**
```mermaid
sequenceDiagram
    participant User as "User/CLI"
    participant GSQL as "ghidrasql (C++)"
    participant Host as "LibGhidraHost (Java/Ghidra)"
    participant DB as "Ghidra Program DB"

    User->>GSQL: Executes "SELECT * FROM funcs"
    GSQL->>Host: HTTP POST /rpc (Query Payload)
    Note over Host: LibGhidraHeadlessServer.java handles request
    Host->>DB: Query Program API (FlatProgramAPI)
    DB-->>Host: Return Function objects
    Host-->>GSQL: JSON Encoded Rows
    GSQL->>User: Formatted Table Output
```
Sources: [README.md:110-111](), [install-prompt.md:93-94](), [install-prompt.md:158-179]()

---

## Connection Modes Reference

`ghidrasql` supports connecting to Ghidra in two distinct ways:

| Mode | Flag | Description |
| :--- | :--- | :--- |
| **Headless** | `--ghidra <path>` | `ghidrasql` manages the Ghidra process lifecycle. It starts a headless instance, opens the project, and shuts it down when finished. |
| **Connected** | `--url <url>` | `ghidrasql` connects to an already-running Ghidra instance (either GUI or Headless) that has the `LibGhidraHost` extension active. |

Sources: [README.md:159-164](), [install-prompt.md:24-30]()

---

# Page: Core Concepts & Terminology

# Core Concepts & Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/ghidrasql_agent.md](prompts/ghidrasql_agent.md)
- [src/lib/include/ghidrasql/source.hpp](src/lib/include/ghidrasql/source.hpp)
- [src/lib/src/source.cpp](src/lib/src/source.cpp)

</details>



This page details the foundational concepts and technical abstractions used in GhidraSQL. It bridges the gap between Ghidra's internal Java-based domain model and the relational SQL interface exposed to the user.

## Effective Address (EA)

In GhidraSQL, the **Effective Address (EA)** is the primary identifier for code and data. It is represented as a 64-bit integer (`std::int64_t`) across all models [src/lib/include/ghidrasql/source.hpp:45-110]().

*   **Global Uniqueness:** Within a single program session, an EA uniquely identifies a byte, instruction, or function start.
*   **Relational Joins:** Most virtual tables use EA as a primary or foreign key. For example, `funcs.address` joins with `xrefs.to_ea` or `instructions.address` [src/lib/include/ghidrasql/source.hpp:45-150]().
*   **SQL Representation:** While stored as integers, the CLI and common views often format these as hex strings (e.g., `0x401000`) for readability [prompts/ghidrasql_agent.md:65-70]().

## The Source Abstraction

The `ghidrasql::Source` class is the central abstract interface that decouples the SQL engine from the Ghidra backend [src/lib/include/ghidrasql/source.hpp:313-315]().

### Key Responsibilities
1.  **Data Retrieval:** Provides a suite of `read_*` methods (e.g., `read_functions`, `read_instructions`) that return vectors of Plain Old C++ Objects (POCOs) defined in the `ghidrasql::model` namespace [src/lib/src/source.cpp:23-153]().
2.  **Write-back Contract:** Defines `write_*` methods that allow the SQL engine to propagate `UPDATE` statements back to Ghidra, such as renaming functions or retyping variables [src/lib/include/ghidrasql/source.hpp:415-425]().
3.  **Fallback Logic:** The base class provides default implementations that perform client-side filtering (e.g., `read_function_at` calls `read_functions` and filters the result) if the specific backend does not provide an optimized lookup [src/lib/src/source.cpp:25-39]().

### Row Model
Every virtual table in GhidraSQL corresponds to a struct in the `ghidrasql::model` namespace. These structs are designed to be "flat" to map directly to SQL rows.

| Model Struct | SQL Table | Key Fields |
| :--- | :--- | :--- |
| `FunctionRow` | `funcs` | `address`, `name`, `size`, `signature` |
| `InstructionRow` | `instructions` | `address`, `mnemonic`, `operands`, `bytes` |
| `XrefRow` | `xrefs` | `from_ea`, `to_ea`, `kind`, `is_code` |
| `TypeRow` | `types` | `type_id`, `name`, `kind`, `declaration` |

Sources: [src/lib/include/ghidrasql/source.hpp:44-285](), [src/lib/src/source.cpp:23-85]()

## Freshness Tokens & Invalidation

GhidraSQL uses a "Live-Source" pattern where data is fetched on-demand. To manage performance and consistency, it employs the `SourceFreshnessToken` [src/lib/include/ghidrasql/source.hpp:305-311]().

*   **`modification_number`:** An incrementing counter provided by the Ghidra backend. Any change in the Ghidra database (e.g., a user renames a function in the GUI) increments this number.
*   **`file_version`:** Tracks if the underlying program file has changed or been reopened.
*   **Cache Invalidation:** The `QueryEngine` compares the current token from the `Source` against the cached token. If they mismatch, the virtual table caches are invalidated to ensure the SQL results reflect the "live" state of the Ghidra session.

Sources: [src/lib/include/ghidrasql/source.hpp:305-311]()

## Implementation Mapping

The following diagram illustrates how Natural Language concepts map to specific Code Entities within the GhidraSQL architecture.

### Conceptual to Code Mapping
Title: Concept to Entity Bridge
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Function Information"]
        B["Decompilation"]
        C["Database State"]
    end

    subgraph "Code Entity Space"
        A1["ghidrasql::model::FunctionRow"]
        A2["ghidrasql::Source::read_functions()"]
        
        B1["ghidrasql::model::PseudocodeRow"]
        B2["ghidrasql::Source::read_pseudocode()"]
        
        C1["ghidrasql::SourceFreshnessToken"]
        C2["ghidrasql::model::ProgramInfoRow"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2
```
Sources: [src/lib/include/ghidrasql/source.hpp:44-311](), [src/lib/src/source.cpp:24-154]()

## Data Flow: The Live-Source Pattern

When a user executes a query, data flows from the Ghidra Backend through the Source abstraction into the Virtual Table Registry.

Title: GhidraSQL Data Flow
```mermaid
sequenceDiagram
    participant U as "SQL Query (User/Agent)"
    participant QE as "ghidrasql::QueryEngine"
    participant TR as "ghidrasql::TableRegistry"
    participant S as "ghidrasql::Source (e.g. LibGhidraSource)"
    participant G as "Ghidra (via LibGhidraHost)"

    U->>QE: "SELECT * FROM funcs"
    QE->>S: "get_freshness_token()"
    S->>G: "Request modification_number"
    G-->>S: "Token(mod=42)"
    QE->>TR: "fetch_rows(funcs_table)"
    TR->>S: "read_functions(out_vector)"
    S->>G: "HTTP RPC: getFunctions"
    G-->>S: "JSON Function List"
    S->>S: "Map JSON to model::FunctionRow"
    S-->>TR: "std::vector<FunctionRow>"
    TR-->>QE: "Virtual Table Rows"
    QE-->>U: "SQL Result Set"
```
Sources: [src/lib/include/ghidrasql/source.hpp:313-425](), [prompts/ghidrasql_agent.md:32-60]()

## Key Constraints & Performance
Because GhidraSQL operates on a live analysis engine, certain concepts have strict usage requirements:

1.  **Decompilation Scope:** Tables like `pseudocode` and `decomp_lvars` do not exist as static data. They trigger the Ghidra decompiler. Consequently, queries **must** filter by `func_addr` to avoid attempting to decompile the entire binary [prompts/ghidrasql_agent.md:36-37]().
2.  **Instruction Ranges:** The `instructions` table is virtualized. Scanning it without an `address` range filter can result in massive memory consumption as GhidraSQL attempts to materialize thousands of instruction rows [prompts/ghidrasql_agent.md:38-39]().
3.  **Local IDs:** Variables within a function are identified by a `local_id` (e.g., `local:stack[-0x8]:4`). These are stable only within the context of a specific function decompilation session [prompts/ghidrasql_agent.md:195-198]().

Sources: [prompts/ghidrasql_agent.md:32-60]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/include/ghidrasql/ghidrasql.hpp](src/lib/include/ghidrasql/ghidrasql.hpp)
- [src/lib/include/ghidrasql/source.hpp](src/lib/include/ghidrasql/source.hpp)
- [src/lib/src/entities_tables.cpp](src/lib/src/entities_tables.cpp)

</details>



GhidraSQL is built on a layered architecture that bridges the gap between Ghidra's hierarchical Java API and a relational SQL interface. The system transforms live binary analysis data into a queryable SQLite-compatible format through a series of abstractions and synthesis layers.

### System Architecture Overview

The following diagram illustrates the data flow from the Ghidra process to the end-user interfaces.

**Diagram: High-Level Subsystem Flow**
```mermaid
graph TD
    subgraph "Interface Space"
        CLI["CLI (main.cpp)"]
        HTTP["HttpServer (ghidrasql.hpp)"]
    end

    subgraph "Core Engine Space"
        QE["QueryEngine (ghidrasql.cpp)"]
        XSQL["xsql::Database"]
        TR["TableRegistry (entities_tables.cpp)"]
    end

    subgraph "Data Synthesis Space"
        ED["Entity Derivation (entities_detail.cpp)"]
        SA["Source Abstraction (source.hpp)"]
    end

    subgraph "Ghidra Space"
        LGS["LibGhidraSource (libghidra_source.cpp)"]
        GH["Ghidra (LibGhidraHost)"]
    end

    CLI --> QE
    HTTP --> QE
    QE --> XSQL
    XSQL -- "vtable callbacks" --> TR
    TR -- "synthesizes rows" --> ED
    ED -- "requests raw data" --> SA
    SA -- "concrete impl" --> LGS
    LGS -- "JSON RPC" --> GH
```
Sources: [src/lib/include/ghidrasql/ghidrasql.hpp:48-82](), [src/lib/src/entities_tables.cpp:29-144](), [src/lib/include/ghidrasql/source.hpp:18-303]()

---

### 1. Source Abstraction Layer
The foundation of the system is the `ghidrasql::Source` abstract base class. It defines the contract for reading and writing raw Ghidra entities (Functions, Instructions, Types, etc.) without concern for how they are retrieved. 

*   **LibGhidraSource**: The primary implementation that communicates with a Ghidra instance via the LibGhidraHost extension.
*   **Model Namespace**: Defines POD (Plain Old Data) structures like `FunctionRow`, `InstructionRow`, and `SymbolRow` that act as the exchange format between the backend and the SQL engine.

For details, see [Source Abstraction Layer](#2.1).

Sources: [src/lib/include/ghidrasql/source.hpp:313-435](), [src/lib/include/ghidrasql/source.hpp:18-303]()

---

### 2. Entity Derivation & Data Synthesis
Raw data from the `Source` is often too granular or unstructured for direct SQL mapping. The derivation layer in `entities_detail.cpp` performs complex transformations:
*   **CFG Synthesis**: Converts raw branch instructions into relational `cfg_edges`.
*   **Metrics**: Calculates cyclomatic complexity and instruction density.
*   **FTS Indexing**: Prepares data for full-text search via the `search_index` virtual table.

For details, see [Entity Derivation & Data Synthesis](#2.2).

Sources: [src/lib/src/entities_tables.cpp:8-27]() (Internal headers reference `entities_detail.hpp`)

---

### 3. Virtual Table Registry
The `TableRegistry` is responsible for registering over 50 virtual tables with the underlying `xsql` (SQLite) engine. It maps SQL queries to the appropriate derivation logic and handles:
*   **RowID Encoding**: Schemes like `encode_address_rowid` map 64-bit memory addresses to SQLite row IDs.
*   **Query Scoping**: The `QueryScopeState` class manages temporary caches for expensive operations like decompilation to ensure consistency within a single SQL statement.

For details, see [Virtual Table Registry](#2.3).

**Diagram: Virtual Table Mapping**
```mermaid
graph LR
    subgraph "SQL Space"
        T1["SELECT * FROM funcs"]
        T2["SELECT * FROM pseudocode"]
    end

    subgraph "Code Entity Space"
        TR["TableRegistry"]
        CTD["CachedTableDef"]
        QSS["QueryScopeState"]
    end

    T1 --> TR
    T2 --> TR
    TR --> CTD
    CTD -- "uses" --> QSS
```
Sources: [src/lib/src/entities_tables.cpp:42-66](), [src/lib/src/entities_tables.cpp:124-144]()

---

### 4. SQL Views & Built-in Functions
To simplify complex reverse engineering tasks, Ghidrasql provides pre-defined SQL views and custom functions.
*   **Views**: High-level abstractions like `callgraph_edges` and `function_metrics_scored` that join multiple virtual tables.
*   **Functions**: Custom scalar functions like `decompile(address)` or `rename_local(addr, id, name)` allow users to perform analysis and modifications directly from SQL.

For details, see [SQL Views & Built-in Functions](#2.4).

Sources: [src/lib/include/ghidrasql/ghidrasql.hpp:113-116]()

---

### 5. Interface Layer (CLI & HTTP)
GhidraSQL provides two primary entry points:
*   **CLI**: A REPL environment (using `main.cpp`) for interactive analysis.
*   **HttpServer**: An embedded REST API that allows external tools (like AI agents or web UIs) to execute SQL queries and receive JSON results.

For details, see [CLI & HTTP Server](#4).

Sources: [src/lib/include/ghidrasql/ghidrasql.hpp:138-208]()

---

# Page: Source Abstraction Layer

# Source Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/include/ghidrasql/source.hpp](src/lib/include/ghidrasql/source.hpp)
- [src/lib/src/source.cpp](src/lib/src/source.cpp)

</details>



The Source Abstraction Layer defines the contract between the GhidraSQL query engine and the underlying reverse engineering data source (typically Ghidra). It provides a unified, row-oriented interface that abstracts away the complexities of RPC calls, memory management, and tool-specific APIs.

## Purpose and Scope

The primary goal of this layer is to decouple the SQL virtual table logic from the data retrieval mechanism. By implementing the `ghidrasql::Source` abstract base class, different backends can provide data to the system while reusing the same relational derivation logic (e.g., CFG synthesis, cyclomatic complexity calculation).

### Key Responsibilities:
*   **Data Modeling**: Defining a common language of "Rows" in the `ghidrasql::model` namespace [src/lib/include/ghidrasql/source.hpp:18-310]().
*   **Read/Write Contract**: Providing virtual methods for bulk and address-specific data access [src/lib/src/source.cpp:23-154]().
*   **Freshness Tracking**: Managing `SourceFreshnessToken` to coordinate cache invalidation when the underlying database changes [src/lib/include/ghidrasql/source.hpp:424-432]().
*   **Decompilation Pipeline**: Handling the specialized requirements of retrieving pseudocode and local variables [src/lib/include/ghidrasql/source.hpp:399-408]().

## The Row Model (`ghidrasql::model`)

The `model` namespace contains Plain Old C++ Objects (POD-like structs) that represent the raw data entities returned by a Source. These structs are the building blocks for the virtual tables.

| Struct Name | Primary Fields | Source |
| :--- | :--- | :--- |
| `FunctionRow` | `address`, `name`, `size`, `signature` | [src/lib/include/ghidrasql/source.hpp:44-52]() |
| `InstructionRow` | `address`, `mnemonic`, `operands`, `bytes` | [src/lib/include/ghidrasql/source.hpp:149-156]() |
| `XrefRow` | `from_ea`, `to_ea`, `kind`, `is_code` | [src/lib/include/ghidrasql/source.hpp:117-123]() |
| `TypeRow` | `type_id`, `name`, `kind`, `declaration` | [src/lib/include/ghidrasql/source.hpp:279-285]() |

**Sources:** [src/lib/include/ghidrasql/source.hpp:18-310]()

## Read/Write Interface Contract

The `ghidrasql::Source` class defines a series of `read_*` and `write_*` methods. Most read methods follow a pattern of returning a `bool` (success/failure) and taking a `std::vector<Row>&` as an output parameter.

### Fallback Mechanisms
The base class provides default implementations for address-specific lookups (e.g., `read_function_at`) by performing a bulk read and filtering the results manually [src/lib/src/source.cpp:25-39](). Concrete implementations can override these for better performance if the backend supports targeted queries.

### Write-Back Support
The interface includes methods for modifying the underlying database, such as renaming functions or changing types:
*   `write_rename_function(address, new_name)` [src/lib/include/ghidrasql/source.hpp:415]()
*   `write_create_label(address, name, is_primary)` [src/lib/include/ghidrasql/source.hpp:417]()

**Sources:** [src/lib/include/ghidrasql/source.hpp:330-422](), [src/lib/src/source.cpp:23-154]()

## Source Freshness and Synchronization

To ensure the SQL engine does not serve stale data, the `SourceFreshnessToken` tracks the state of the remote program.

### Freshness Token Components
A token is considered "fresh" if both the `file_version` and `modification_number` match the cached state [src/lib/include/ghidrasql/source.hpp:424-432]().
*   **File Version**: Increments when the file is saved or re-opened.
*   **Modification Number**: Increments with every transaction (rename, retype, etc.) in Ghidra.

**Sources:** [src/lib/include/ghidrasql/source.hpp:424-432]()

## Code Entity Space Mapping

The following diagrams illustrate how the abstract `Source` class bridges the gap between the SQL interface and the concrete implementations.

### Source Inheritance and Interface
This diagram shows how `ghidrasql::Source` acts as the interface for different backend strategies.

```mermaid
classDiagram
    class Source {
        <<abstract>>
        +read_functions(out) bool*
        +read_instructions(out) bool*
        +write_rename_function(ea, name) bool*
        +get_freshness_token() SourceFreshnessToken*
    }
    class LibGhidraSource {
        -libghidra::client client
        +read_functions(out) bool
    }
    class CallbackLiveSource {
        -SourceCallbacks callbacks
        +read_functions(out) bool
    }

    Source <|-- LibGhidraSource
    Source <|-- CallbackLiveSource

    style Source stroke-width:2px
```
**Sources:** [src/lib/include/ghidrasql/source.hpp:330-435]()

### Data Flow: From Source to Model
This diagram shows how raw data from a `Source` implementation is populated into the `model` namespace structs used by the rest of the system.

```mermaid
graph LR
    subgraph "Source Implementations"
        A["LibGhidraSource"]
        B["CallbackLiveSource"]
    end

    subgraph "ghidrasql::model"
        C["FunctionRow"]
        D["InstructionRow"]
        E["SymbolRow"]
    end

    A -- "populates" --> C
    A -- "populates" --> D
    B -- "populates" --> E

    C -- "consumed by" --> F["Entity Derivation"]
    D -- "consumed by" --> F
    E -- "consumed by" --> G["Virtual Tables"]
```
**Sources:** [src/lib/include/ghidrasql/source.hpp:18-310](), [src/lib/src/source.cpp:23-154]()

## Implementations

GhidraSQL provides two primary concrete implementations of the `Source` interface:

### [LibGhidra Live Source](#2.1.1)
The standard implementation used by the CLI and HTTP server. It communicates with the Ghidra process via the `libghidra` RPC client. It handles thread-safe access to the Ghidra API and manages session persistence.

### [Callback Live Source](#2.1.2)
A flexible implementation that allows users to provide data through a set of function pointers or lambdas (`SourceCallbacks`). This is ideal for embedding GhidraSQL into other tools or testing without a live Ghidra instance.

---
**Sources:**
*   [src/lib/include/ghidrasql/source.hpp:18-435]()
*   [src/lib/src/source.cpp:1-154]()

---

# Page: LibGhidra Live Source

# LibGhidra Live Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/lib/src/source_libghidra.cpp](src/lib/src/source_libghidra.cpp)

</details>



The `LibGhidraSource` is the primary concrete implementation of the `ghidrasql::Source` abstract interface. It facilitates "live" interaction with a running Ghidra instance by acting as a bridge between the GhidraSQL query engine and the `LibGhidraHost` extension via HTTP RPC.

## Overview

`LibGhidraSource` translates relational data requests into Remote Procedure Calls (RPCs) using the `libghidra::client`. It handles the complexities of session management, data pagination, and the mapping of Ghidra-specific data structures into the `ghidrasql::model` row formats used by virtual tables.

### Key Characteristics
- **HTTP RPC Backend**: Communicates with the `LibGhidraHost` Ghidra extension using `libghidra::client::HttpClient` [src/lib/src/source_libghidra.cpp:37-47]().
- **Thread Safety**: All public methods are synchronized using a internal `std::mutex` (`mu_`) to ensure safe concurrent access from the SQLite engine [src/lib/src/source_libghidra.cpp:52,58,82]().
- **Automatic Persistence**: Supports an `auto_save_interval` to periodically trigger Ghidra's "Save Program" action during active sessions.
- **Stateless Mapping**: Converts raw RPC response objects (e.g., `libghidra::Function`) into flat relational models (e.g., `model::FunctionRow`) [src/lib/src/source_libghidra.cpp:91-93]().

---

## Data Flow & Architecture

The following diagram illustrates how a request for data (e.g., listing functions) flows from the `LibGhidraSource` through the RPC layer to the Ghidra backend.

### RPC Execution Flow
```mermaid
sequenceDiagram
    participant QE as "QueryEngine"
    participant LS as "LibGhidraSource"
    participant LC as "libghidra::client::HttpClient"
    participant GH as "LibGhidraHost (Ghidra)"

    QE->>LS: read_functions(out)
    activate LS
    LS->>LS: ensure_session_open_locked()
    LS->>LS: paginate_locked()
    loop For each Page
        LS->>LC: ListFunctions(min, max, limit, offset)
        activate LC
        LC->>GH: HTTP POST /ListFunctions
        GH-->>LC: JSON Response (Function list)
        deactivate LC
        LS->>LS: map_function(rpc_row)
        LS->>LS: append to out
    end
    LS-->>QE: return true
    deactivate LS
```
**Sources:** [src/lib/src/source_libghidra.cpp:80-96](), [src/lib/src/source_libghidra.cpp:1095-1115]()

---

## Implementation Details

### Session and Project Management
`LibGhidraSource` maintains the lifecycle of the connection to Ghidra. It distinguishes between a "Project" being open and a specific "Program" (Session) being active.

- `ensure_project_open_locked()`: Verifies that the client can connect to the base URL and that a project context is available [src/lib/src/source_libghidra.cpp:1080-1093]().
- `ensure_session_open_locked()`: Ensures a specific program is loaded. If `options_.program_path` is set, it attempts to open that program automatically if no session is active [src/lib/src/source_libghidra.cpp:1095-1115]().

### Pagination Logic
To prevent memory exhaustion and network timeouts when dealing with large binaries (e.g., 100k+ functions), the source implements a generic `paginate_locked` helper.

| Function | Default Page Size | Implementation Detail |
| :--- | :--- | :--- |
| `read_functions` | 2048 | Uses `ListFunctions` with offset/limit [src/lib/src/source_libghidra.cpp:84-86]() |
| `read_segments` | 256 | Uses `ListMemoryBlocks` [src/lib/src/source_libghidra.cpp:119-120]() |
| `read_symbols` | 4096 | Uses `ListSymbols` [src/lib/src/source_libghidra.cpp:218-220]() |

**Sources:** [src/lib/src/source_libghidra.cpp:84-95](), [src/lib/src/source_libghidra.cpp:1117-1132]()

---

## Code Entity Mapping

This section bridges the gap between the `Source` interface requirements and the internal helper functions that perform the work.

### Mapping Functions
The class uses several private `map_*` functions to transform `libghidra` RPC types into `ghidrasql::model` types.

| Code Entity | Target Model | Source File:Lines |
| :--- | :--- | :--- |
| `map_function` | `model::FunctionRow` | [src/lib/src/source_libghidra.cpp:1016-1033]() |
| `map_symbol` | `model::SymbolRow` | [src/lib/src/source_libghidra.cpp:1035-1052]() |
| `map_type` | `model::TypeRow` | [src/lib/src/source_libghidra.cpp:1054-1065]() |

### Internal Logic Diagram
The following diagram maps high-level concepts to specific code symbols within `source_libghidra.cpp`.

```mermaid
graph TD
    subgraph "Interface Implementation"
        IF["Source Interface"] --> |"read_functions()"| RF["LibGhidraSource::read_functions"]
        IF --> |"write_function()"| WF["LibGhidraSource::write_function"]
    end

    subgraph "Internal State & Helpers"
        RF --> PL["paginate_locked"]
        PL --> MF["map_function"]
        WF --> ESR["ensure_session_open_locked"]
        ESR --> MU["mu_ (std::mutex)"]
    end

    subgraph "External Communication"
        PL --> RPC["client_.ListFunctions"]
        WF --> WRPC["client_.UpdateFunction"]
    end

    subgraph "libghidra::client"
        RPC --> HTTP["HttpClient"]
        WRPC --> HTTP
    end
```
**Sources:** [src/lib/src/source_libghidra.cpp:30-100](), [src/lib/src/source_libghidra.cpp:1016-1033](), [src/lib/src/source_libghidra.cpp:1095-1115]()

---

## Error Handling and Propagation

Errors encountered during HTTP communication or Ghidra-side processing are captured and stored in `last_error_`.

1. **Capture**: The helper `ok_or_record_error_locked` checks the `libghidra::client::Response` object [src/lib/src/source_libghidra.cpp:1147-1157]().
2. **Persistence**: If a response contains an error, the error message is formatted with the calling function name and stored in `last_error_` [src/lib/src/source_libghidra.cpp:1152-1154]().
3. **Propagation**: The SQLite virtual table implementation calls `Source::last_error()` to retrieve the message and set the SQLite error string via `sqlite3_mprintf`.

**Sources:** [src/lib/src/source_libghidra.cpp:51-54](), [src/lib/src/source_libghidra.cpp:1147-1157]()

## Automatic Persistence

The `LibGhidraSource` implements an auto-save mechanism to prevent data loss in the Ghidra project during long-running analysis sessions.

- **Trigger**: During any write operation (e.g., `write_function`), the source checks if `options_.auto_save_interval` (seconds) has elapsed since the last save [src/lib/src/source_libghidra.cpp:1134-1145]().
- **Action**: If the interval has passed, it invokes `client_.SaveProgram()` and updates the `last_auto_save_` timestamp [src/lib/src/source_libghidra.cpp:1141-1144]().

**Sources:** [src/lib/src/source_libghidra.cpp:1134-1145]()

---

# Page: Callback Live Source

# Callback Live Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/src/source_callbacks.cpp](src/lib/src/source_callbacks.cpp)

</details>



The `CallbackLiveSource` is a concrete implementation of the `ghidrasql::Source` abstract base class that enables the integration of custom backends without requiring the developer to subclass `Source`. It acts as a bridge, delegating data retrieval and modification requests to a set of user-defined functional callbacks.

### Purpose and Scope
This implementation is designed for scenarios where the data source is not a remote Ghidra instance (which would use `LibGhidraSource`), but rather an in-process engine, a mock for testing, or a different reverse engineering tool. It provides a standardized way to map external data into the `ghidrasql::model` row formats.

---

### Implementation Overview

The core of this functionality is defined in `src/lib/src/source_callbacks.cpp`. The `CallbackLiveSource` class is marked `final` and stores a `SourceCallbacks` structure containing the function pointers or lambdas used for data operations [[src/lib/src/source_callbacks.cpp:13-17]]().

#### Data Flow: Source to Callbacks
The following diagram illustrates how a call to the `Source` interface is dispatched through `CallbackLiveSource`.

**Diagram: Callback Dispatch Mechanism**
```mermaid
graph TD
    subgraph "Query Engine Space"
        QE["QueryEngine"] -- "calls" --> S["Source::read_functions()"]
    end

    subgraph "CallbackLiveSource (Internal)"
        S -- "delegates" --> CLS["CallbackLiveSource::read_functions()"]
        CLS -- "invokes" --> RT["read_rows helper template"]
        RT -- "executes" --> CB["callbacks_.read_functions"]
    end

    subgraph "External Backend"
        CB -- "fetches data" --> EXT["Custom Logic / External API"]
        EXT -- "returns" --> CB
    end
    
    CB -- "populates" --> VEC["std::vector<model::FunctionRow>"]
```
**Sources:** [[src/lib/src/source_callbacks.cpp:13-25]]()

---

### Key Helper Templates

To reduce boilerplate code, `CallbackLiveSource` utilizes two primary helper templates: `read_rows` and `call_write`.

#### 1. read_rows Template
This template handles the standard pattern of checking if a callback exists and executing it to populate a vector of rows.

*   **Logic**: If the callback is provided, it is executed. If the callback is null, it returns `false`, signaling that the data is unavailable [[src/lib/src/source_callbacks.cpp:218-223]]().
*   **Usage**: Used for bulk read operations like `read_project_files`, `read_functions`, and `read_symbols` [[src/lib/src/source_callbacks.cpp:19-40]]().

#### 2. call_write Template
This template manages write-back operations (INSERT/UPDATE/DELETE).

*   **Logic**: It wraps the execution of a write callback. If the callback is null, it returns `false`, effectively making the virtual table read-only for that specific operation [[src/lib/src/source_callbacks.cpp:226-231]]().
*   **Usage**: Used for operations such as `write_symbol`, `write_function`, and `write_type` [[src/lib/src/source_callbacks.cpp:202-214]]().

---

### Address-Granularity Fallback

A significant feature of `CallbackLiveSource` is its handling of point-queries (queries at a specific address) versus bulk queries.

For functions like `read_function_at`, `read_symbols_at`, and `read_instruction_at`, the implementation follows a specific fallback logic:
1.  **Check Callback**: If a specific "at address" callback is defined (e.g., `callbacks_.read_function_at`), it is called directly [[src/lib/src/source_callbacks.cpp:28-30]]().
2.  **Base Fallback**: If no specific callback is defined, it calls the base `Source::read_X_at` implementation [[src/lib/src/source_callbacks.cpp:31]]().
3.  **Source Logic**: The base `Source` class typically implements "at address" lookups by calling the bulk `read_X` method and filtering the results manually.

This allows backends to provide optimized single-address lookups if their underlying data structure supports it (e.g., an indexed map), while still working correctly if only a bulk fetcher is provided.

**Diagram: Address-Specific Lookup Fallback**
```mermaid
flowchart TD
    START["Call read_symbols_at(address, out)"] --> CHECK_CB{"Is callbacks_.read_symbols_at set?"}
    CHECK_CB -- "Yes" --> EXEC_CB["Execute Custom Callback"]
    CHECK_CB -- "No" --> BASE_FALLBACK["Call Source::read_symbols_at()"]
    
    subgraph "Source Base Class"
        BASE_FALLBACK --> BULK_READ["Call read_symbols()"]
        BULK_READ --> FILTER["Filter vector for address"]
    end
    
    EXEC_CB --> END["Return Result"]
    FILTER --> END
```
**Sources:** [[src/lib/src/source_callbacks.cpp:42-47]](), [[src/lib/src/source_callbacks.cpp:127-132]]()

---

### The SourceCallbacks Structure

The `SourceCallbacks` struct is the configuration object used to instantiate a `CallbackLiveSource`. It contains optional members for every data model supported by GhidraSQL.

| Category | Callback Examples | Model Type |
| :--- | :--- | :--- |
| **Project** | `read_project_files` | `model::ProjectFileRow` |
| **Code** | `read_functions`, `read_instructions` | `model::FunctionRow`, `model::InstructionRow` |
| **Graph** | `read_cfg_edges`, `read_call_edges` | `model::CfgEdgeRow`, `model::CallEdgeRow` |
| **Types** | `read_types`, `read_type_members` | `model::TypeRow`, `model::TypeMemberRow` |
| **Writes** | `write_symbol`, `write_function` | `model::SymbolRow`, `model::FunctionRow` |

**Sources:** [[src/lib/src/source_callbacks.cpp:19-214]]()

### Wiring a Custom Backend

To wire a custom backend, a developer uses the factory function `create_callback_live_source`. This avoids direct instantiation of the internal `CallbackLiveSource` class.

```cpp
// Example Wiring
ghidrasql::SourceCallbacks my_callbacks;
my_callbacks.read_functions = [](std::vector<ghidrasql::model::FunctionRow>& out) {
    // Custom logic to populate 'out'
    return true;
};

auto source = ghidrasql::create_callback_live_source(std::move(my_callbacks));
```
**Sources:** [[src/lib/src/source_callbacks.cpp:236-239]]()

---

### Freshness and Metadata
The `CallbackLiveSource` also provides hooks for session management and cache invalidation:
*   **Freshness**: The `get_freshness_token` callback allows the backend to signal when data has changed, triggering the `QueryEngine` to invalidate its caches [[src/lib/src/source_callbacks.cpp:191-196]]().
*   **Program Info**: The `get_program_info` callback provides metadata about the current binary being analyzed [[src/lib/src/source_callbacks.cpp:184-189]]().

**Sources:** [[src/lib/src/source_callbacks.cpp:184-196]]()

---

# Page: Entity Derivation & Data Synthesis

# Entity Derivation & Data Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/src/entities_detail.cpp](src/lib/src/entities_detail.cpp)
- [src/lib/src/internal/entities_detail.hpp](src/lib/src/internal/entities_detail.hpp)

</details>



The Entity Derivation layer is responsible for transforming raw data retrieved from a `Source` into the structured relational models required by the virtual tables. While some data is mapped directly from the backend, GhidraSQL performs significant "synthesis"—calculating metrics, reconstructing type hierarchies, and deriving control-flow relationships that may not exist as explicit records in the underlying Ghidra database.

## Synthesis Pipeline Overview

The derivation logic is primarily implemented in `entities_detail.cpp`. It acts as a middleware between the `Source` abstraction and the `TableRegistry`. When a query requests a table that is not natively supported by the connected `Source`, or requires enriched data, the derivation functions are invoked to synthesize the missing rows.

### Data Flow Transformation
The following diagram illustrates how raw source data is transformed into high-level entities:

**Entity Transformation Flow**
```mermaid
graph TD
    subgraph "Source Space (Raw Data)"
        S1["source->read_functions()"]
        S2["source->read_instructions()"]
        S3["source->read_blocks()"]
        S4["source->read_cfg_edges()"]
    end

    subgraph "Derivation Logic (entities_detail.cpp)"
        D1["derive_function_metrics_rows()"]
        D2["derive_cfg_edge_rows()"]
        D3["derive_type_rows()"]
        D4["derive_search_index_rows()"]
    end

    subgraph "Code Entity Space (Relational)"
        E1["Table: function_metrics"]
        E2["Table: cfg_edges"]
        E3["Table: types"]
        E4["Table: search_index"]
    end

    S1 --> D1
    S2 --> D1
    S3 --> D1
    D1 --> E1

    S3 --> D2
    S4 --> D2
    D2 --> E2

    S1 --> D4
    S2 --> D4
    D4 --> E4
```
Sources: [src/lib/src/entities_detail.cpp:75-136](), [src/lib/src/internal/entities_detail.hpp:66-120]()

---

## Key Derivation Mechanisms

### 1. Fallback & Merging Logic
GhidraSQL implements a tiered data retrieval strategy. For entities like decompilation local variables (`model::DecompLvarRow`), the system first attempts to read from the primary source. If the source provides incomplete data, it merges it with derived data generated from the decompilation pipeline.

*   **Function:** `merge_decomp_lvar_rows` [src/lib/src/entities_detail.cpp:56-71]()
*   **Behavior:** Uses an `unordered_set` of `local_id` strings to deduplicate rows, ensuring that primary source data takes precedence over synthesized fallback data.

### 2. Control Flow & Graph Synthesis
Many graph-related tables are synthesized by analyzing the relationship between basic blocks and instructions.
*   **CFG Edges:** `derive_cfg_edge_rows` [src/lib/src/internal/entities_detail.hpp:91]() processes raw block transitions to build a relational map of the program's control flow.
*   **Dominators:** `derive_dominator_rows` and `derive_post_dominator_rows` [src/lib/src/internal/entities_detail.hpp:112-113]() synthesize tree structures representing the dominance relationships within functions.

### 3. Type System Reconstruction
Ghidra's type system is often flat or complex to query directly via SQL. The derivation layer reconstructs these into distinct relational tables:
*   **Type Aliases:** `derive_type_alias_rows` [src/lib/src/internal/entities_detail.hpp:81]()
*   **Enums:** `derive_type_enum_rows` and `derive_type_enum_member_rows` [src/lib/src/internal/entities_detail.hpp:83-84]()
*   **Structures/Unions:** `derive_type_member_rows` [src/lib/src/internal/entities_detail.hpp:85]()

### 4. Search & Full-Text Indexing
To support efficient searching, GhidraSQL synthesizes a search index by tokenizing symbols, comments, and strings.
*   **Normalization:** `normalize_search_text` [src/lib/src/internal/entities_detail.hpp:114]() converts text to lowercase and strips non-alphanumeric characters.
*   **Tokenization:** `tokenize_search_text` [src/lib/src/internal/entities_detail.hpp:115]() splits strings into searchable tokens.
*   **Weighting:** `search_domain_weight` [src/lib/src/internal/entities_detail.hpp:116]() assigns importance to different metadata types (e.g., a function name match is weighted higher than a comment match).

---

## Memory & Address Resolution

A critical task of the derivation layer is mapping raw virtual addresses (EA) to logical program structures.

**Address Resolution Logic**
```mermaid
graph LR
    subgraph "Input"
        ADDR["Virtual Address (int64)"]
    end

    subgraph "Resolution Functions (entities_detail.cpp)"
        F1["function_for_address()"]
        F2["segment_name_for_address()"]
        F3["build_segment_ranges()"]
    end

    subgraph "Entities"
        FE["model::FunctionRow"]
        SE["model::SegmentRow"]
    end

    ADDR --> F1
    ADDR --> F2
    F3 --> F2
    F1 --> FE
    F2 --> SE
```

### Key Functions
*   **`build_function_ranges`**: Pre-calculates `FunctionRange` structures (start, end, func_addr) to allow $O(\log N)$ lookup of which function contains a specific address [src/lib/src/internal/entities_detail.hpp:59-60]().
*   **`segment_name_for_address`**: Uses `SegmentRange` objects to resolve which memory segment (e.g., `.text`, `.data`) an address belongs to [src/lib/src/internal/entities_detail.hpp:57-58]().
*   **`normalize_memory_byte_row`**: Ensures that raw memory reads are correctly formatted for SQL output, including ASCII representation synthesis via `memory_ascii_from_value` [src/lib/src/internal/entities_detail.hpp:62-63]().

Sources: [src/lib/src/entities_detail.cpp:29-54](), [src/lib/src/internal/entities_detail.hpp:54-65]()

---

## Complexity & Metrics Synthesis

GhidraSQL synthesizes software engineering metrics that are not natively stored in Ghidra.
*   **Cyclomatic Complexity:** Derived by analyzing the `model::BlockRow` and `model::CfgEdgeRow` counts for a specific function.
*   **Function Prototype Parsing:** Functions like `parse_return_type_from_prototype` and `parse_param_count_from_prototype` [src/lib/src/internal/entities_detail.hpp:42-43]() use string manipulation to extract structured data from Ghidra's raw function signature strings.
*   **Type Compatibility:** Functions such as `type_is_pointer_compat` and `type_is_integral_compat` [src/lib/src/internal/entities_detail.hpp:48-51]() perform heuristic analysis on type names to categorize them for SQL filtering.

Sources: [src/lib/src/internal/entities_detail.hpp:42-51](), [src/lib/src/entities_detail.cpp:75-136]()

---

# Page: Virtual Table Registry

# Virtual Table Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/src/entities_tables.cpp](src/lib/src/entities_tables.cpp)
- [src/lib/src/internal/entities.hpp](src/lib/src/internal/entities.hpp)

</details>



The **Virtual Table Registry** is the central component responsible for defining the relational schema of GhidraSQL and bridging the SQLite virtual table interface with the underlying `Source` data providers. It manages over 50 virtual tables, handles RowID encoding for stable identity tracking, and maintains query-scoped state for expensive operations like decompilation.

## The TableRegistry Class

The `TableRegistry` class [src/lib/src/internal/entities.hpp:23-40]() serves as the orchestrator for all virtual tables. It encapsulates the lifecycle of table definitions and provides mechanisms for global or granular cache invalidation.

### Key Responsibilities
*   **Registration**: Maps C++ table definitions to SQLite virtual tables via the `xsql` library [src/lib/src/entities_tables.cpp:33-33]().
*   **Cache Management**: Tracks `CachedTableDef` instances and allows the `QueryEngine` to invalidate them when the underlying `Source` freshness token changes [src/lib/src/internal/entities.hpp:34-35]().
*   **State Scoping**: Manages `QueryScopeState`, which holds temporary data (like search results or local variables) that must persist for the duration of a single query but should be cleared afterward [src/lib/src/entities_tables.cpp:124-144]().

### Data Flow: Query to Source
The following diagram illustrates how a SQL query traverses the registry to fetch data from Ghidra.

**Registry Data Flow Architecture**
```mermaid
graph TD
    subgraph "SQLite Engine"
        SQL["SELECT * FROM funcs"]
    end

    subgraph "GhidraSQL Registry Layer"
        TR["TableRegistry"]
        CTD["CachedTableDef (funcs)"]
        QS["QueryScopeState"]
    end

    subgraph "Data Synthesis Layer"
        ED["entities_detail.cpp"]
        Source["Source (LibGhidraSource)"]
    end

    SQL --> TR
    TR --> CTD
    CTD -->|Check Cache/Scope| QS
    CTD -->|Fetch/Transform| ED
    ED --> Source
```
Sources: [src/lib/src/internal/entities.hpp:23-40](), [src/lib/src/entities_tables.cpp:124-144]()

## RowID Encoding Schemes

GhidraSQL uses deterministic RowID encoding to provide stable identifiers for rows, which is critical for SQLite's join performance and cursor positioning. Since Ghidra entities (like comments or local variables) often don't have a single unique integer ID, the registry implements several encoding schemes.

### Address-Slot Encoding
Used for entities that exist at a specific address but may have multiple entries (e.g., comments or multiple instructions at one location).
*   **Formula**: `(Address * 16) + SlotIndex` [src/lib/src/entities_tables.cpp:42-44]().
*   **Limit**: Supports up to 16 items per address (defined by `kCommentsPerAddress`).

### Address-Row Encoding
Used for tables with higher density requirements per address.
*   **Formula**: `(Address * 4096) + SlotIndex` [src/lib/src/entities_tables.cpp:55-57]().
*   **Limit**: Supports up to 4,096 items per address (defined by `kRowsPerAddress` [src/lib/src/entities_tables.cpp:40-40]()).

### Stable Type Ordinals
For types and symbols, the registry uses a hashing mechanism to generate a stable 64-bit integer from string identifiers:
*   **Function**: `stable_type_ordinal(const std::string& type_id)` [src/lib/src/internal/entities.hpp:21-21]().

Sources: [src/lib/src/entities_tables.cpp:39-66]()

## QueryScopeState and Expensive Operations

Certain tables, such as `search_index`, `function_locals`, and `decomp_lvars`, require expensive computations or full-function decompilation. To avoid redundant work during a single query (e.g., when joining `funcs` with `decomp_lvars`), the `QueryScopeState` struct caches these results temporarily.

| Component | Cached Data Type | Purpose |
| :--- | :--- | :--- |
| `search_index_rows` | `model::SearchIndexRow` | Stores results of full-text searches to allow pagination/sorting without re-searching [src/lib/src/entities_tables.cpp:101-122](). |
| `function_local_rows` | `model::FunctionLocalRow` | Stores variables for the current function scope [src/lib/src/entities_tables.cpp:126-126](). |
| `decomp_lvar_rows` | `model::DecompLvarRow` | Stores high-level decompiled variables [src/lib/src/entities_tables.cpp:127-127](). |

The `reset_for_table` method allows the engine to clear specific caches when a table is no longer needed in the current context [src/lib/src/entities_tables.cpp:135-143]().

Sources: [src/lib/src/entities_tables.cpp:101-144]()

## Write-Back Lifecycle

GhidraSQL supports `UPDATE` and `DELETE` operations on specific virtual tables (e.g., `funcs`, `symbols`, `types`). The `TableRegistry` facilitates this by routing `xsql` write calls to the `Source` implementation.

### Implementation Pattern
1.  **Validation**: The registry checks if the `Source` is read-only.
2.  **Mapping**: The RowID is decoded to identify the specific Ghidra entity.
3.  **Execution**: The registry calls `source->write_rows(...)` with the updated model object.
4.  **Error Handling**: If a write fails, `report_write_error` captures the detailed message from the Ghidra backend and propagates it to the SQL engine [src/lib/src/entities_tables.cpp:32-37]().

**Write-Back Sequence**
```mermaid
sequenceDiagram
    participant SQL as SQLite Engine
    participant VT as CachedTableDef
    participant TR as TableRegistry
    participant S as Source (LibGhidra)

    SQL->>VT: xUpdate(rowid, new_values)
    VT->>TR: decode_rowid(rowid)
    TR->>S: write_rows(model_data)
    alt Success
        S-->>SQL: SQLITE_OK
    else Failure
        S-->>TR: last_error()
        TR->>SQL: report_write_error()
    end
```
Sources: [src/lib/src/entities_tables.cpp:32-37](), [src/lib/src/internal/entities.hpp:23-40]()

## Table Definition Summary

The registry contains `CachedTableDef` definitions for over 50 tables. Each definition specifies:
*   **Column Schema**: Names and types (INTEGER, TEXT, etc.).
*   **Primary Key**: Usually the encoded RowID.
*   **Filter Logic**: Hints to the optimizer about which columns are efficient for filtering (e.g., `addr` or `func_addr`).

Common table categories include:
*   **Code**: `funcs`, `instructions`, `blocks`, `xref_index` [src/lib/src/entities_tables.cpp]().
*   **Types**: `types`, `type_members`, `type_enums` [src/lib/src/entities_tables.cpp]().
*   **Decompilation**: `pseudocode`, `decomp_lvars`, `function_locals` [src/lib/src/entities_tables.cpp]().

Sources: [src/lib/src/entities_tables.cpp:1-240]()

---

# Page: SQL Views & Built-in Functions

# SQL Views & Built-in Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/src/entities_views.cpp](src/lib/src/entities_views.cpp)
- [src/lib/src/functions.cpp](src/lib/src/functions.cpp)
- [src/lib/src/internal/functions.hpp](src/lib/src/internal/functions.hpp)

</details>



This page documents the relational abstractions and computational extensions provided by GhidraSQL to simplify complex reverse engineering queries. These include pre-built SQL views for common analysis patterns and custom scalar functions that bridge the gap between the SQL engine and the Ghidra decompiler/type system.

## SQL Views

SQL views in GhidraSQL are defined in `entities_views.cpp` [src/lib/src/entities_views.cpp:12-12](). They aggregate data from multiple virtual tables to provide higher-level insights without requiring users to write complex `JOIN` logic.

### Structural & Flow Views

| View Name | Source Tables | Purpose |
| :--- | :--- | :--- |
| `functions` | `funcs` | A simplified alias for the main function table [src/lib/src/entities_views.cpp:14-17](). |
| `callgraph_edges` | `call_edges`, `funcs`, `names` | Maps function addresses to human-readable names for source and destination of calls [src/lib/src/entities_views.cpp:99-110](). |
| `string_refs` | `strings`, `xref_index`, `funcs` | Identifies where specific strings are referenced in the code, including the containing function [src/lib/src/entities_views.cpp:113-124](). |

### Memory & Data Views

These views provide a granular look at the binary's memory layout and byte-level organization.

*   **`memory_layout`**: High-level summary of memory blocks, permissions, and bitness [src/lib/src/entities_views.cpp:20-23]().
*   **`memory_hexdump`**: Formats raw bytes into a hex representation ordered by address [src/lib/src/entities_views.cpp:26-35]().
*   **`memory_byte_detail`**: A complex view using Common Table Expressions (CTE) to aggregate bytes into "items" (e.g., a multi-byte instruction or data structure) [src/lib/src/entities_views.cpp:38-69]().
*   **`typed_data_items`**: Combines `data_items` with `xrefs` to show cross-reference counts for defined data structures [src/lib/src/entities_views.cpp:127-142]().

### Metrics & Scoring

The `function_metrics_scored` view [src/lib/src/entities_views.cpp:245-257]() calculates a "complexity score" for functions. It uses a weighted sum of:
*   **Cyclomatic Complexity**: Weight 1.0.
*   **Instruction Count**: Weight 0.05.
*   **Parameter Count**: Weight 0.5.
*   **Local Variable Count**: Weight 0.2.

**Data Flow: View Registration**

The `ghidrasql::entities::create_entity_views` function is responsible for injecting these definitions into the `xsql::Database`.

```mermaid
graph TD
    subgraph "SQL Engine (xsql::Database)"
        V1["VIEW callgraph_edges"]
        V2["VIEW function_metrics_scored"]
        V3["VIEW string_refs"]
    end

    subgraph "Virtual Tables (entities_tables.cpp)"
        T1["funcs"]
        T2["call_edges"]
        T3["strings"]
        T4["function_metrics"]
    end

    V1 --> T1
    V1 --> T2
    V2 --> T4
    V3 --> T3
    V3 --> T1
```
Sources: [src/lib/src/entities_views.cpp:12-110](), [src/lib/src/entities_views.cpp:245-257]()

---

## Built-in SQL Functions

GhidraSQL registers custom scalar functions via `functions.cpp` [src/lib/src/functions.cpp:25-25](). These functions allow SQL queries to perform tasks like text normalization, scoring, and direct interaction with the Ghidra backend (e.g., renaming variables).

### Search & Scoring Functions

These functions power the `search_index` and `text_index` virtual tables, enabling fuzzy searching across the binary.

*   **`normalize_text(text)`**: Converts text to lowercase and replaces non-alphanumeric characters with spaces [src/lib/src/functions.cpp:47-74]().
*   **`query_score(haystack, query)`**: Calculates a relevance score based on term frequency and position. Exact matches and prefix matches receive higher weights [src/lib/src/functions.cpp:108-135]().
*   **`search_snippet(text, query, radius)`**: Extracts a substring around a search hit to provide context in search results [src/lib/src/functions.cpp:184-234]().

### Decompiler & Mutation Functions

These functions interact with the `Source` abstraction to modify the underlying Ghidra database or retrieve complex decompilation data.

*   **`decompile(address)`**: Triggers the Ghidra decompiler for the function at the given address and returns the C-code string.
*   **`rename_local(func_addr, local_id, new_name)`**: Issues a command to the `Source` to rename a local variable. This function triggers the `MutationCallback` [src/lib/src/functions.cpp:29-33]() to ensure caches are invalidated after the change.

### Implementation of `register_sql_functions`

The `register_sql_functions` call [src/lib/src/internal/functions.hpp:38-41]() maps C++ lambdas to SQL function names within the `xsql` framework.

**Logic Bridge: SQL to Source Mutation**

```mermaid
graph LR
    subgraph "SQL Space"
        SQL["UPDATE apply_name SET name = 'new_name'"]
    end

    subgraph "functions.cpp"
        RENAME["rename_local()"]
        NOTIFY["notify_source_mutation()"]
    end

    subgraph "Source Abstraction"
        SRC["ghidrasql::Source::write_row()"]
        GHIDRA["LibGhidra / HTTP RPC"]
    end

    SQL --> RENAME
    RENAME --> SRC
    SRC --> GHIDRA
    RENAME --> NOTIFY
    NOTIFY -- "Invalidates Cache" --> SQL
```
Sources: [src/lib/src/functions.cpp:29-33](), [src/lib/src/internal/functions.hpp:38-41]()

---

## Type System Helpers

GhidraSQL includes specialized functions for parsing and manipulating C-style type declarations within SQL queries.

*   **`type_strip_cv(decl)`**: Removes `const`, `volatile`, `restrict`, and `mutable` qualifiers from a type string [src/lib/src/functions.cpp:250-254]().
*   **`type_is_pointer(decl)`**: Returns true if the declaration represents a pointer type [src/lib/src/functions.cpp:273-276]().
*   **`type_family(decl)`**: Categorizes types into broad families (e.g., "pointer", "array", "base") to facilitate grouping in SQL [src/lib/src/functions.cpp:286-302]().

### Example: Type Normalization Flow
When a user queries `apply_type_local`, the following logic is applied via triggers and functions:

1.  **Input**: `const char *`
2.  **`type_strip_cv`**: Returns `char *` [src/lib/src/functions.cpp:250-254]().
3.  **`type_is_pointer`**: Returns `1` (True) [src/lib/src/functions.cpp:273-276]().
4.  **`type_family`**: Returns `pointer` [src/lib/src/functions.cpp:286-302]().

Sources: [src/lib/src/functions.cpp:250-302]()

---

# Page: Query Engine

# Query Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/include/ghidrasql/ghidrasql.hpp](src/lib/include/ghidrasql/ghidrasql.hpp)
- [src/lib/src/database.cpp](src/lib/src/database.cpp)

</details>



The `QueryEngine` is the central coordinator of GhidraSQL, responsible for bridging the SQL interface provided by `libxsql` with the domain-specific data provided by a `Source`. It manages the lifecycle of SQL execution, including virtual table registration, result formatting, and complex cache invalidation logic based on "freshness tokens."

## Execution Flow

When a query is submitted to the `QueryEngine`, it follows a structured execution path within the `QueryEngine::Impl` class. The engine ensures that the underlying data is "fresh" before execution and handles both single statements and multi-statement scripts.

1.  **Freshness Check**: Before any query, the engine calls `refresh_if_needed()` to compare the current `SourceFreshnessToken` against the last known state [src/lib/src/database.cpp:63-64]().
2.  **Statement Processing**: For scripts, the engine uses `xsql::collect_statements` to split the input into individual SQL commands [src/lib/src/database.cpp:85-89]().
3.  **Read-Only Detection**: The engine detects if a statement is read-only. If a write operation was previously performed in a batch, the engine may flush a refresh to ensure subsequent reads see the updated state [src/lib/src/database.cpp:99-107]().
4.  **Virtual Table Interaction**: Queries are executed against SQLite virtual tables (implemented via `xsql`) which pull data from the `Source` via the `TableRegistry`.

### System Mapping: SQL to Code Entities

The following diagram illustrates how high-level SQL concepts map to the internal C++ implementation within `ghidrasql`.

**SQL Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language / SQL Space"
        SQL["'SELECT * FROM funcs'"]
        Script["'UPDATE names...; SELECT...'"]
    end

    subgraph "Code Entity Space (QueryEngine::Impl)"
        QE_Query["QueryEngine::Impl::query()"]
        QE_Script["QueryEngine::Impl::execute_script()"]
        Batch["BatchScope"]
        XSQL_DB["xsql::Database"]
    end

    subgraph "Data Source Space"
        Src["ghidrasql::Source"]
        Token["SourceFreshnessToken"]
    end

    SQL --> QE_Query
    Script --> QE_Script
    QE_Script --> Batch
    QE_Query --> XSQL_DB
    QE_Query -- "refresh_if_needed()" --> Token
    XSQL_DB -- "Virtual Table" --> Src
```
**Sources:** [src/lib/src/database.cpp:45-134](), [src/lib/include/ghidrasql/ghidrasql.hpp:48-82]()

---

## Result Formatting

The `QueryEngine` returns results using the `QueryResult` and `Row` structures. These provide a uniform way to access column names and row data regardless of the underlying source.

| Component | Description | Code Reference |
| :--- | :--- | :--- |
| `Row` | A vector of strings representing a single result row. | [src/lib/include/ghidrasql/ghidrasql.hpp:28-33]() |
| `QueryResult` | Contains columns, rows, error messages, and timing metadata. | [src/lib/include/ghidrasql/ghidrasql.hpp:35-46]() |
| `JSON Export` | Helpers to convert results for HTTP/CLI consumption. | [src/lib/include/ghidrasql/ghidrasql.hpp:118-136]() |

**Sources:** [src/lib/src/database.cpp:29-43](), [src/lib/include/ghidrasql/ghidrasql.hpp:28-46]()

---

## Cache Invalidation & Freshness

To maintain performance, GhidraSQL heavily caches data in its virtual tables. However, because the underlying Ghidra database can change (e.g., via the Ghidra UI or a `ghidrasql` write operation), the engine uses a **Freshness Token** mechanism.

*   **Modification Tracking**: The engine tracks `modification_number` and `file_version` [src/lib/src/database.cpp:109-125]().
*   **Batch Scoping**: When executing scripts, the `BatchScope` pattern prevents redundant refreshes between statements, only triggering an invalidation at the end of the batch or when a read follows a write [src/lib/src/database.cpp:96-130]().

For details, see [Cache Invalidation & Freshness](#3.1).

**Sources:** [src/lib/src/database.cpp:96-130](), [src/lib/src/database.cpp:227-240]()

---

## SQL Function Registration

The `QueryEngine` initializes a suite of custom SQL functions that extend SQLite's capabilities to interact directly with Ghidra's analysis engine. These functions are registered during the `init()` phase of the engine implementation.

**Engine Initialization Logic**
```mermaid
graph LR
    subgraph "QueryEngine::Impl::init()"
        direction TB
        Init["init()"]
        RegTables["register_virtual_tables()"]
        RegFuncs["register_sql_functions()"]
        RegViews["register_standard_views()"]
    end

    Init --> RegTables
    Init --> RegFuncs
    Init --> RegViews

    RegFuncs -- "registers" --> decompile["decompile(addr)"]
    RegFuncs -- "registers" --> rename["rename_local(...)"]
    RegFuncs -- "registers" --> save["save_database()"]
```

Key functional categories include:
*   **Decompilation**: Accessing C-code representations of functions.
*   **Analysis**: Triggering re-analysis or parsing declarations.
*   **Persistence**: Manually saving or discarding changes in the Ghidra session.

For a complete list of available functions, see [SQL Function Reference](#3.2).

**Sources:** [src/lib/src/database.cpp:53-54](), [src/lib/include/ghidrasql/ghidrasql.hpp:84-91]()

---

## Sub-pages

*   [Cache Invalidation & Freshness](#3.1) — Deep dive into the `SourceFreshnessToken` and `BatchScope` mechanics.
*   [SQL Function Reference](#3.2) — Complete API reference for custom SQL functions like `decompile()` and `rename_local()`.

---

# Page: Cache Invalidation & Freshness

# Cache Invalidation & Freshness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/include/ghidrasql/source.hpp](src/lib/include/ghidrasql/source.hpp)
- [src/lib/src/database.cpp](src/lib/src/database.cpp)

</details>



The GhidraSQL query engine employs a multi-layered freshness mechanism to ensure that the relational data exposed via SQL accurately reflects the state of the underlying Ghidra program. This is achieved through the `SourceFreshnessToken` system, which tracks both global file versions and granular modification numbers to trigger cache invalidation in the virtual table registry.

## SourceFreshnessToken Mechanism

The `SourceFreshnessToken` is the primary structure used to detect state changes between the SQL engine and the remote Ghidra instance. It is defined in `ghidrasql/source.hpp` and contains two critical fields for determining data staleness.

| Field | Type | Description |
| :--- | :--- | :--- |
| `file_version` | `std::int64_t` | Incremented when the Ghidra program is saved or the underlying domain object version changes. |
| `modification_number` | `std::int64_t` | Incremented for every transaction or modification within Ghidra (e.g., renaming a function, changing a type). |

### Implementation Details
The `QueryEngine::Impl` tracks the state using `last_seen_token_` [src/lib/src/database.cpp:258-258](). Before executing any query, the engine calls `refresh_if_needed()` [src/lib/src/database.cpp:286-302](), which compares the current token from the `Source` against the last seen token.

**Data Flow: Freshness Verification**
1. `QueryEngine::query()` calls `refresh_if_needed()` [src/lib/src/database.cpp:63-63]().
2. `refresh_if_needed()` requests a `SourceFreshnessToken` from the `ghidrasql::Source` [src/lib/src/database.cpp:290-290]().
3. If `token_after->file_version` differs from the cached version, a full invalidation occurs [src/lib/src/database.cpp:293-294]().
4. If only `modification_number` differs, the engine marks the state as needing a refresh [src/lib/src/database.cpp:295-296]().

**Sources:** [src/lib/include/ghidrasql/source.hpp:318-328](), [src/lib/src/database.cpp:286-302]()

## Invalidation Strategies

GhidraSQL utilizes two primary invalidation strategies to balance performance with data consistency: `invalidate_all_tables` and `invalidate_table`.

### Invalidate All (`invalidate_all_tables`)
This is a "heavy" operation that clears all cached data in the `xsql::Database` and resets the virtual table registry. It is triggered when:
* A `file_version` mismatch is detected, indicating the entire program state has fundamentally shifted [src/lib/src/database.cpp:294-294]().
* The `refresh()` method is manually called [src/lib/src/database.cpp:219-219]().
* The underlying `Source` reports a major state change (e.g., program close/open).

### Invalidate Table (`invalidate_table`)
This strategy is more granular and is typically used during write-back operations. When a SQL `UPDATE` or `INSERT` is performed on a specific virtual table, only that table (and its dependent views) is invalidated to ensure subsequent `SELECT` statements see the updated values without re-fetching the entire database state.

**Entity Freshness Logic**
```mermaid
graph TD
    subgraph "QueryEngine::Impl"
        A["query(sql)"] --> B["refresh_if_needed()"]
        B --> C{"Token Changed?"}
        C -- "No" --> D["execute_sql(sql)"]
        C -- "Yes: file_version" --> E["invalidate_all_tables()"]
        C -- "Yes: mod_number" --> F["pending_batch_refresh = true"]
        E --> D
        F --> D
    end
    
    subgraph "ghidrasql::Source"
        G["get_freshness_token()"]
    end
    
    B -. "calls" .-> G
```

**Sources:** [src/lib/src/database.cpp:213-224](), [src/lib/src/database.cpp:286-302]()

## BatchScope Pattern

For multi-statement scripts (e.g., a series of `UPDATE` statements), GhidraSQL uses the `BatchScope` pattern to prevent "thrashing" where the cache is invalidated and rebuilt between every single statement.

### BatchScope Implementation
The `BatchScope` is an RAII class defined within `QueryEngine::Impl` [src/lib/src/database.cpp:227-246](). It sets the `in_batch_` flag, which modifies how the engine handles invalidation.

1. **Detection**: The `execute_script` function instantiates a `BatchScope` [src/lib/src/database.cpp:96-96]().
2. **Deferred Refresh**: If a statement is read-only and a refresh is pending, it flushes the refresh immediately [src/lib/src/database.cpp:105-107]().
3. **Source Change Tracking**: After each statement in the script, the engine compares tokens. If the source changed (via a write operation), it sets `pending_batch_refresh_ = true` [src/lib/src/database.cpp:123-125]().
4. **Final Flush**: Once the `BatchScope` ends or the script completes, a final `flush_batch_refresh()` is performed [src/lib/src/database.cpp:128-130]().

### Statement Read-Only Detection
The engine uses `statement_is_readonly()` to determine if a SQL command might modify the source [src/lib/src/database.cpp:99-103](). Write operations (INSERT/UPDATE/DELETE) automatically trigger the pending refresh state.

**Batch Execution Flow**
```mermaid
sequenceDiagram
    participant S as Script (Multi-stmt)
    participant QE as QueryEngine::Impl
    participant BS as BatchScope
    participant SRC as ghidrasql::Source

    S->>QE: execute_script(sql_text)
    QE->>BS: Instantiate (in_batch_ = true)
    loop for each statement
        QE->>QE: statement_is_readonly()
        QE->>QE: execute_sql(stmt)
        QE->>SRC: Check current_freshness_token()
        Note over QE: If stmt changed SRC, set pending_batch_refresh_
    end
    QE->>QE: flush_batch_refresh()
    BS-->>QE: Destructor (restore flags)
```

**Sources:** [src/lib/src/database.cpp:71-134](), [src/lib/src/database.cpp:227-246]()

---

# Page: SQL Function Reference

# SQL Function Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/ghidrasql_agent.md](prompts/ghidrasql_agent.md)
- [src/lib/src/functions.cpp](src/lib/src/functions.cpp)

</details>



GhidraSQL extends the SQLite query engine with a suite of custom scalar functions designed for binary analysis. these functions bridge the gap between relational data and Ghidra's complex analysis engine, enabling on-demand decompilation, semantic search, and direct modification of the underlying Ghidra database.

The registration of these functions occurs in `src/lib/src/functions.cpp`, where they are bound to the `xsql::Database` instance used by the `QueryEngine` [src/lib/src/functions.cpp:322-386]().

## Decompilation and Code Analysis

These functions allow users to interact with Ghidra's decompiler and code analysis features directly from SQL queries.

### `decompile(address)`
Decompiles the function at the specified effective address (EA) and returns the full C-like pseudocode as a string.

*   **Implementation**: This function uses the `QueryScopeState` to cache decompilation results during a single query execution to prevent redundant processing [src/lib/src/entities_tables.cpp:240-260]().
*   **Usage**:
    ```sql
    SELECT decompile(address) FROM funcs WHERE name = 'main';
    ```

### `parse_decls(text)`
A utility function that normalizes C-style declarations for comparison or indexing. It strips extra whitespace and standardizes formatting [src/lib/src/functions.cpp:47-74]().

### `func_at(address)`
Returns the name of the function located at the given address. This is a helper for making recursive CTE results more readable [prompts/ghidrasql_agent.md:120]().

---

## Data Mutation Functions

These functions provide a mechanism to write back changes to the Ghidra database. When called, they trigger a `MutationCallback` which increments the `SourceFreshnessToken` to ensure the cache is invalidated [src/lib/src/functions.cpp:29-33]().

### `save_database()`
Forces an immediate save of the current Ghidra program. This is useful when `auto_save_interval` is disabled or a critical set of changes has been applied [src/lib/src/functions.cpp:324]().

### `rename_local(func_addr, local_id, new_name)`
Renames a local variable or parameter within a specific function.
*   **Arguments**:
    *   `func_addr`: The entry address of the function.
    *   `local_id`: The unique identifier for the variable (e.g., `stack[-0x8]`).
    *   `new_name`: The desired name.
*   **Data Flow**: The function identifies the variable via `local_id`, which is stable for the duration of the session [prompts/ghidrasql_agent.md:195-196]().

### `retype_local(func_addr, local_id, new_type)`
Changes the data type of a local variable or parameter.
*   **Implementation**: Similar to `rename_local`, it targets a specific `local_id` within the context of `func_addr` [src/lib/src/functions.cpp:35]().

---

## Search and Scoring Helpers

GhidraSQL provides specialized functions for implementing ranked search across symbols, comments, and strings.

### `query_score(haystack, query)`
Calculates a relevance score for a search term within a target string. It rewards exact matches and prefix matches [src/lib/src/functions.cpp:108-135]().

| Feature | Score Bonus |
| :--- | :--- |
| Term occurrence | +1.0 per term |
| Exact phrase match | +5.0 |
| Prefix match (start of string) | +2.0 |

### `search_snippet(text, query, radius)`
Extracts a snippet of text surrounding the first occurrence of a search term.
*   **Radius**: The number of characters to include before and after the hit (min 8, max 512) [src/lib/src/functions.cpp:188-192]().
*   **Usage**:
    ```sql
    SELECT search_snippet(content, 'password', 20) FROM strings WHERE content LIKE '%password%';
    ```

### `search_domain_weight(domain)`
Provides a multiplier for search results based on the data source [src/lib/src/functions.cpp:170-182]().
*   **3.0**: `function`, `symbol`, `signature`
*   **2.0**: `string`, `comment`
*   **1.5**: `type`

---

## Type System Utilities

Functions for manipulating and inspecting Ghidra's type information.

### `type_strip_cv(declaration)`
Removes C/C++ cv-qualifiers (`const`, `volatile`, `restrict`, `mutable`) from a type string [src/lib/src/functions.cpp:250-275]().

### `type_is_pointer(declaration)`
Returns 1 if the type is a pointer, 0 otherwise [src/lib/src/functions.cpp:277-280]().

---

## System Architecture: Function Execution

The following diagram illustrates how a SQL function call like `decompile()` flows from the `QueryEngine` through the `TableRegistry` to the underlying `Source`.

**SQL Function Data Flow**
```mermaid
graph TD
    subgraph "Query Engine Space"
        SQL["SQL: SELECT decompile(0x401000)"] -- "Executes" --> QE["QueryEngine::Impl"]
        QE -- "Lookup" --> FN["Registered Functions (functions.cpp)"]
    end

    subgraph "Logic & State"
        FN -- "Request Data" --> QSS["QueryScopeState (entities_tables.cpp)"]
        QSS -- "Check Cache" --> Cache["Decompilation Cache"]
    end

    subgraph "Source Entity Space"
        Cache -- "Miss" --> SRC["ghidrasql::Source"]
        SRC -- "RPC Call" --> GH["LibGhidraHost (Ghidra Extension)"]
    end

    GH -- "Return Pseudocode" --> SRC
    SRC -- "Populate" --> Cache
    Cache -- "Result" --> SQL
```
**Sources**: [src/lib/src/functions.cpp:322-386](), [src/lib/src/entities_tables.cpp:240-260](), [src/lib/src/query_engine.cpp:10-50]()

---

## Mutation Lifecycle

This diagram tracks the lifecycle of a write operation, such as `rename_local`, showing how it triggers a freshness update.

**Mutation and Freshness Flow**
```mermaid
graph LR
    subgraph "User Interface"
        U["UPDATE decomp_lvars SET name='x'"]
    end

    subgraph "Function Registry"
        RL["rename_local() (functions.cpp)"]
        CB["MutationCallback"]
    end

    subgraph "Source Tracking"
        S["ghidrasql::Source"]
        FT["SourceFreshnessToken"]
    end

    U --> RL
    RL --> CB
    CB --> S
    S -- "Write to Ghidra" --> GH["Ghidra Server"]
    S -- "Increment" --> FT
    FT -- "Invalidate" --> QEC["QueryEngine Cache"]
```
**Sources**: [src/lib/src/functions.cpp:29-33](), [src/lib/src/source.cpp:15-40](), [prompts/ghidrasql_agent.md:195-200]()

---

# Page: CLI & HTTP Server

# CLI & HTTP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/main.cpp](src/cli/main.cpp)
- [src/lib/src/http.cpp](src/lib/src/http.cpp)

</details>



GhidraSQL provides two primary interfaces for interacting with Ghidra data: a versatile **Command-Line Interface (CLI)** and an embedded **HTTP REST API**. These interfaces share a common backend driven by the `QueryEngine`, allowing users to perform complex analysis either manually via a terminal or programmatically through web services.

### Interface Architecture

The system is designed to be flexible in how it connects to Ghidra. The CLI can either launch a headless Ghidra instance or connect to an existing one, while the HTTP server exposes the `QueryEngine` to external tools like AI agents or web dashboards.

#### System Interface Map
The following diagram illustrates how the user-facing components in `main.cpp` and `http.cpp` interact with the core library and the `LibGhidraHost` extension.

```mermaid
graph TD
    subgraph "User Space"
        CLI["ghidrasql binary"]
        WebClient["HTTP Client / AI Agent"]
    end

    subgraph "Interface Layer (src/cli, src/lib/src/http.cpp)"
        REPL["REPL / Interactive Mode"]
        REST["HttpServer (cpp-httplib)"]
    end

    subgraph "Code Entity Space"
        QE["ghidrasql::QueryEngine"]
        SH["libghidra::HeadlessHost"]
        LC["libghidra::HttpRpcClient"]
    end

    CLI --> REPL
    CLI --> REST
    WebClient -- "POST /query" --> REST
    
    REPL -- "executes" --> QE
    REST -- "query_fn" --> QE
    
    QE -- "requests data" --> LC
    REPL -- "manages lifecycle" --> SH
    SH -- "spawns" --> LC
```
**Sources:** [src/cli/main.cpp:47-91](), [src/lib/src/http.cpp:105-139](), [src/lib/src/http.cpp:65-98]()

---

### Command-Line Interface (CLI)

The `ghidrasql` binary is the entry point for most users. It supports two distinct operational modes:

1.  **Headless Mode:** Uses `--ghidra <path>` to locate a Ghidra installation. It automatically manages the lifecycle of a background Ghidra process using `libghidra::HeadlessHost` [src/cli/main.cpp:58-59]().
2.  **Connect Mode:** Uses `--url <url>` to connect to an already running `LibGhidraHost` instance (e.g., inside the Ghidra GUI or a remote server) [src/cli/main.cpp:57]().

The CLI provides an **Interactive REPL** (Read-Eval-Print Loop) with support for multi-line SQL, output formatting (Table or JSON), and special dot-commands for session management.

| Feature | Description | Flags |
| :--- | :--- | :--- |
| **Execution** | Run a single query or a whole `.sql` file. | `-q`, `--query`, `-f`, `--file` |
| **Analysis** | Toggle auto-analysis of imported binaries. | `--analyze`, `--no-analyze` |
| **Persistence** | Control if changes are saved to the Ghidra project. | `--shutdown <save\|discard\|none>` |
| **Formatting** | Switch between human-readable tables and machine-readable JSON. | `--format <table\|json>` |

For a full reference of all flags and REPL commands, see [Command-Line Interface](#4.1).

**Sources:** [src/cli/main.cpp:154-190](), [src/cli/main.cpp:47-84]()

---

### HTTP REST API

GhidraSQL includes an embedded HTTP server (based on `cpp-httplib`) that allows external applications to query Ghidra via a RESTful interface. This is particularly useful for AI agents or custom visualization tools that cannot link directly against C++ libraries.

The server is started via the `--http` flag [src/cli/main.cpp:170](). It provides endpoints for executing SQL, checking system health, and managing the Ghidra backend state.

#### Request/Response Flow
The diagram below shows how an HTTP request is processed through the `HttpServer` and mapped to the `QueryEngine`.

```mermaid
sequenceDiagram
    participant C as External Client
    participant H as ghidrasql::HttpServer
    participant Q as ghidrasql::QueryEngine
    participant S as ghidrasql::Source

    C->>H: POST /query (SQL Body)
    Note over H: active_queries.fetch_add(1)
    H->>Q: execute_query(sql)
    Q->>S: read_rows() / write_rows()
    S-->>Q: Data Results
    Q-->>H: QueryResult object
    H->>H: query_result_to_json()
    Note over H: active_queries.fetch_sub(1)
    H-->>C: JSON Response
```
**Sources:** [src/lib/src/http.cpp:130-140](), [src/lib/src/http.cpp:19-37](), [src/lib/src/http.cpp:169-180]()

#### Key Endpoints
*   `POST /query`: The primary endpoint for executing one or more SQL statements [src/lib/src/http.cpp:73]().
*   `GET /health/deep`: A readiness probe that monitors the `active_queries_` counter and `latest_query_started_at_ms_` to detect if the Ghidra backend is wedged [src/lib/src/http.cpp:169-180]().
*   `GET /status`: Returns server and Ghidra program metadata [src/lib/src/http.cpp:74]().

For detailed documentation on JSON schemas and endpoint behavior, see [HTTP REST API](#4.2).

**Sources:** [src/lib/src/http.cpp:65-98](), [src/lib/src/http.cpp:105-150]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/CMakeLists.txt](src/cli/CMakeLists.txt)
- [src/cli/main.cpp](src/cli/main.cpp)

</details>



The `ghidrasql` CLI is the primary entry point for interacting with Ghidra analysis data via SQL. It supports two distinct operational modes: **Headless Mode**, where it manages a background Ghidra process via `analyzeHeadless`, and **Connect Mode**, where it interfaces with an existing Ghidra instance running the `LibGhidraHost` extension.

### Implementation Overview

The CLI is implemented in `src/cli/main.cpp` and utilizes the `ghidrasql::QueryEngine` to execute SQL statements against virtual tables. It acts as a bridge between the user's terminal (or HTTP requests) and the `ghidrasql::Source` abstraction.

```mermaid
graph TD
    subgraph "CLI Entry [src/cli/main.cpp]"
        A["main()"] --> B["parse_args()"]
        B --> C{"Mode Detection"}
    end

    subgraph "Headless Lifecycle"
        C -- "--ghidra" --> D["libghidra::HeadlessHost"]
        D --> E["Spawn Ghidra Process"]
        E --> F["Wait for RPC Port"]
    end

    subgraph "Connect Lifecycle"
        C -- "--url" --> G["libghidra::Client"]
    end

    F --> H["ghidrasql::LibGhidraSource"]
    G --> H

    H --> I["ghidrasql::QueryEngine"]
    I --> J["REPL / Query / HTTP Server"]

    style A stroke-width:2px
    style I stroke-width:2px
```
**Sources:** [src/cli/main.cpp:40-91](), [src/cli/main.cpp:484-515]()

---

## 1. Operational Modes

### Headless Mode (`--ghidra`)
In this mode, `ghidrasql` manages the lifecycle of a Ghidra process. It uses the `libghidra::HeadlessHost` class to invoke Ghidra's `analyzeHeadless` script with the `LibGhidraHost.java` extension script.

*   **Initialization**: Requires a path to the Ghidra installation directory.
*   **Project Management**: Can create fresh projects (`--fresh`) or open existing ones (`--project`, `--project-name`).
*   **Binary Import**: Supports importing one or more binaries via `--binary`.
*   **Lifecycle**: By default, the host shuts down after the query completes unless `--keep-host` or `--http` is specified.

### Connect Mode (`--url`)
In this mode, `ghidrasql` acts as a thin client connecting to a `LibGhidraHost` instance already running (either in another `ghidrasql` instance or inside the Ghidra GUI).

*   **Endpoint**: Typically `http://127.0.0.1:18080`.
*   **Persistence**: The remote Ghidra instance manages its own project state; `ghidrasql` merely sends queries.

**Sources:** [src/cli/main.cpp:57-58](), [src/cli/main.cpp:493-520]()

---

## 2. CLI Flag Reference

### Connection & Lifecycle
| Flag | Description | Code Entity |
| :--- | :--- | :--- |
| `--ghidra <path>` | Path to Ghidra root. Triggers Headless Mode. | `Args::ghidra` |
| `--url <url>` | URL of a running LibGhidraHost. Triggers Connect Mode. | `Args::url` |
| `--shutdown <mode>` | Action on exit: `save`, `discard`, or `none`. | `Args::shutdown` |
| `--keep-host` | Keep the headless process alive after query execution. | `Args::keep_host` |
| `--max-runtime <n>` | Max seconds the headless host is allowed to run (default 600). | `Args::max_runtime` |
| `--fresh` | Delete existing project files before starting. | `Args::fresh` |

### Program & Project
| Flag | Description | Code Entity |
| :--- | :--- | :--- |
| `--binary <path>` | Binary file to import into the project. | `Args::binary_paths` |
| `--project <dir>` | Directory containing the Ghidra project. | `Args::project` |
| `--project-name <n>` | Name of the Ghidra project. | `Args::project_name` |
| `--program <name>` | The program within the project to open. | `Args::programs` |
| `--no-analyze` | Skip the auto-analysis phase in headless mode. | `Args::analyze` |

### Execution & Output
| Flag | Description | Code Entity |
| :--- | :--- | :--- |
| `-q, --query <sql>` | Execute a single SQL string and exit. | `Args::query` |
| `-f, --file <path>` | Execute a file containing SQL statements. | `Args::sql_file` |
| `-i, --interactive` | Enter the REPL (Read-Eval-Print Loop). | `Args::interactive` |
| `--http` | Start the embedded REST API server. | `Args::serve` |
| `--format <fmt>` | Output format: `table` (default) or `json`. | `Args::format` |

**Sources:** [src/cli/main.cpp:47-91](), [src/cli/main.cpp:154-200]()

---

## 3. Interactive REPL

The REPL provides an interactive environment for exploring Ghidra data. It is implemented using `xsql::Repl` and supports standard SQL as well as special "dot-commands".

### Dot-Commands
The REPL intercepts commands starting with `.` for session management:

*   `.help`: Display help information.
*   `.mode <table|json>`: Change the output formatting.
*   `.headers <on|off>`: Toggle column headers in table mode.
*   `.tables`: List all available virtual tables and views.
*   `.schema <table>`: Show the `CREATE TABLE` statement for a specific table.
*   `.exit` or `.quit`: Terminate the session.

### Signal Handling
The CLI installs a signal handler for `SIGINT` (Ctrl+C).
*   **During Query**: Attempts to interrupt the current SQL execution.
*   **At Prompt**: Clears the current input line.
*   **Double Ctrl+C**: Forces an immediate exit, potentially bypassing clean shutdown if the host is unresponsive.

**Sources:** [src/cli/main.cpp:41-45](), [src/cli/main.cpp:446-480]()

---

## 4. Headless Process Lifecycle

The CLI manages the `libghidra::HeadlessHost` through several states. The `Args::shutdown` parameter determines how the underlying Ghidra Project is treated when the CLI exits.

```mermaid
stateDiagram-v2
    [*] --> Initializing: parse_args()
    Initializing --> Spawning: --ghidra provided
    Spawning --> Ready: LibGhidraHost RPC Up
    Ready --> Executing: SQL Query / REPL
    Executing --> Ready: Query Done
    Ready --> Terminating: Exit Signal / Completion
    
    state Terminating {
        direction LR
        SaveProject --> KillProcess
        DiscardChanges --> KillProcess
        None --> KillProcess
    }
    KillProcess --> [*]
```

### Shutdown Modes
1.  **save** (Default): Calls the `save_database()` SQL function before closing, ensuring analysis results are persisted to the Ghidra project.
2.  **discard**: Closes the program without saving. This is the default if `--readonly` is specified.
3.  **none**: Terminates the process immediately without sending a close command to Ghidra.

**Sources:** [src/cli/main.cpp:187-189](), [src/cli/main.cpp:550-575]()

---

## 5. Output Formats

The CLI supports two primary output formats, handled by the `xsql` result processing logic:

### Table Format (Default)
A human-readable ASCII table. Long strings are truncated for readability unless configured otherwise.
```text
+------------+------------------+----------+
| address    | name             | size     |
+------------+------------------+----------+
| 0x00401234 | main             | 150      |
| 0x00401500 | process_data     | 85       |
+------------+------------------+----------+
```

### JSON Format
A machine-readable array of objects, useful for piping into tools like `jq`.
```json
[
  {"address": "0x00401234", "name": "main", "size": 150},
  {"address": "0x00401500", "name": "process_data", "size": 85}
]
```

**Sources:** [src/cli/main.cpp:84](), [src/cli/main.cpp:172]()

---

# Page: HTTP REST API

# HTTP REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/ghidrasql_agent.md](prompts/ghidrasql_agent.md)
- [src/lib/src/commands.cpp](src/lib/src/commands.cpp)
- [src/lib/src/http.cpp](src/lib/src/http.cpp)

</details>



The GhidraSQL embedded HTTP server provides a RESTful interface for executing SQL queries and managing Ghidra analysis sessions over the network. This allows external tools, IDEs, and AI agents to interact with a live Ghidra instance without direct library linkage.

## Architecture & Implementation

The HTTP server is implemented in `HttpServer` [src/lib/src/http.cpp:15-15]() and leverages `xsql::thinclient::http_query_server` [src/lib/src/http.cpp:119-125]() for the underlying transport. It operates by wrapping a `QueryFn` [src/lib/src/http.cpp:105-105]() which typically points to a `QueryEngine` instance.

### Data Flow: Request to Execution
The following diagram illustrates how an HTTP request is transformed into a database query.

**HTTP Request Lifecycle**
```mermaid
sequenceDiagram
    participant Client as "REST Client"
    participant Srv as "HttpServer (cpp-httplib)"
    participant Wrap as "Query Wrapper"
    participant Engine as "QueryEngine"
    participant Source as "LibGhidraSource"

    Client->>Srv: POST /query (SQL Body)
    Srv->>Wrap: atomic fetch_add(active_queries)
    Wrap->>Engine: execute_script(sql)
    Engine->>Source: Read/Write Virtual Tables
    Source-->>Engine: Row Data
    Engine-->>Wrap: vector<QueryResult>
    Wrap->>Srv: script_results_to_json()
    Srv->>Wrap: atomic fetch_sub(active_queries)
    Srv-->>Client: JSON Response
```
Sources: [src/lib/src/http.cpp:130-140](), [src/lib/src/http.cpp:39-63]()

## Endpoints

### 1. Query Execution
*   **Endpoint:** `POST /query`
*   **Body:** Raw SQL string (supports multiple statements separated by `;`).
*   **Authentication:** Requires `X-Auth-Token` header if `options.auth_token` is set [src/lib/src/http.cpp:124-124]().
*   **Behavior:** Executes the SQL within a `BatchScope` to ensure cache consistency during the request.

### 2. Status & Health
*   **`GET /status`**: Returns JSON containing server uptime, port, and program information via `info_fn_` [src/lib/src/http.cpp:142-150]().
*   **`GET /health`**: Simple liveness probe returning `{"status": "ok"}` [src/lib/src/http.cpp:153-160]().
*   **`GET /health/deep`**: Readiness probe that monitors the query worker thread. It calculates the age of the currently executing query using `latest_query_started_at_ms_` [src/lib/src/http.cpp:169-181](). If a query exceeds `options.deep_health_threshold_ms`, it returns `healthy: false` [src/lib/src/http.cpp:182-192]().

### 3. Session Management
*   **`POST /refresh`**: Calls the `refresh_fn_` to invalidate all internal caches and reload metadata from Ghidra [src/lib/src/http.cpp:215-223]().
*   **`POST /save`**: Equivalent to executing `SELECT save_database()`. Persists changes to the Ghidra `.gpr` project [src/lib/src/http.cpp:65-98]().
*   **`POST /discard`**: Discards unsaved changes in the current Ghidra session.

### 4. Shutdown Lifecycle
*   **`POST /shutdown`**: Initiates an asynchronous shutdown.
*   **`GET /shutdown/status`**: Returns the current `ShutdownPhase`.

| Phase | Description |
| :--- | :--- |
| `idle` | Server is running normally. |
| `http_stopping` | The HTTP listener is closing sockets. |
| `java_exiting` | The underlying Ghidra/Java process is being terminated. |
| `complete` | All resources released. |

Sources: [src/lib/src/http.cpp:75-76](), [src/lib/src/http.cpp:198-213]()

## JSON Data Shapes

### Successful Query Response
The response encapsulates results for one or more statements.

```json
{
  "success": true,
  "statement_count": 1,
  "row_count_total": 2,
  "results": [
    {
      "success": true,
      "columns": ["address", "name"],
      "rows": [
        [4198400, "main"],
        [4198512, "entry"]
      ],
      "row_count": 2,
      "elapsed_ms": 15,
      "partial": false,
      "timed_out": false
    }
  ]
}
```
Sources: [src/lib/src/http.cpp:19-37](), [src/lib/src/http.cpp:39-63]()

## Implementation Detail: Deep Health Monitoring

The server tracks the "Code Entity Space" state of the query worker to detect hangs (e.g., an unbounded decompilation scan).

**Health Monitoring Logic**
```mermaid
graph TD
    Start["GET /health/deep"] --> Active{"active_queries > 0?"}
    Active -- "No" --> Healthy["Status: 200 (Healthy)"]
    Active -- "Yes" --> CalcAge["Age = Now - latest_query_started_at_ms"]
    CalcAge --> Threshold{"Age > Threshold?"}
    Threshold -- "No" --> Healthy
    Threshold -- "Yes" --> Unhealthy["Status: 503 (Unhealthy)"]
    
    subgraph "Code Entities"
        active_queries_["HttpServer::active_queries_"]
        latest_query_started_at_ms_["HttpServer::latest_query_started_at_ms_"]
    end
    
    Active -.-> active_queries_
    CalcAge -.-> latest_query_started_at_ms_
```
Sources: [src/lib/src/http.cpp:169-192]()

## Command Integration
The HTTP server can be controlled via the CLI REPL using the `.http` command group:
*   `.http start`: Starts the server on the configured port [src/lib/src/commands.cpp:79-82]().
*   `.http stop`: Stops the listener [src/lib/src/commands.cpp:83-86]().
*   `.http`: Displays current binding and status [src/lib/src/commands.cpp:75-78]().

Sources: [src/lib/src/commands.cpp:73-95]()

---

# Page: Virtual Table Schema Reference

# Virtual Table Schema Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/ghidrasql_agent.md](prompts/ghidrasql_agent.md)
- [src/lib/src/entities_tables.cpp](src/lib/src/entities_tables.cpp)

</details>



GhidraSQL exposes the internal state and analysis of a Ghidra program through a relational interface consisting of over 50 virtual tables and views. This reference categorizes these entities and provides high-level guidance on their structure and usage.

The schema is implemented in the virtual table registry, which maps Ghidra's object model to SQLite-compatible rows and columns [src/lib/src/entities_tables.cpp:30-144]().

## Code & Disassembly Tables

These tables represent the primary structural components of the binary's code. They cover the hierarchy from individual instructions and basic blocks up to functions and the global call graph.

*   **Core Entities**: `funcs` (or `functions`), `instructions`, and `blocks`.
*   **Relationship Tables**: `xrefs` (cross-references), `cfg_edges` (control flow within functions), and `call_edges` (direct calls).
*   **Optimized Views**: `callgraph_edges`, `callers`, and `callees` are provided for efficient navigation of the program's call hierarchy.

**Performance Note**: Large-scale scans on `instructions` or `xrefs` without address filters can be extremely slow. Always prefer filtering by `address` or `func_addr` [prompts/ghidrasql_agent.md:38-39]().

For details on columns and query patterns, see [Code & Disassembly Tables](#5.1).

## Decompilation Tables

GhidraSQL provides a deep integration with the Ghidra decompiler. Unlike static tables, these are often populated on-demand when a specific function is queried.

*   **Pseudocode**: The `pseudocode` table provides the high-level C-like representation.
*   **Variable Analysis**: `decomp_lvars` and `function_locals` expose the decompiler's view of local variables, parameters, and their storage (registers or stack).
*   **Granular Tokens**: `decomp_tokens` provides a token-by-token breakdown of the pseudocode, including semantic information for every symbol.

**Mandatory Filtering**: Queries against these tables **must** include a `WHERE func_addr = ...` clause to avoid triggering a global decompilation of the entire binary [prompts/ghidrasql_agent.md:36-36]().

For details on variable stability and write-back support, see [Decompilation Tables](#5.2).

## Symbols, Types & Data Tables

This category covers the non-executable portions of the binary and the logical type system reconstructed by Ghidra.

*   **Identification**: `names`, `symbols`, `imports`, and `exports`.
*   **Type System**: `types`, `type_members`, `type_enums`, and `type_unions`. These support CRUD operations to define or modify structures and enums programmatically.
*   **Data & Memory**: `strings`, `data_items`, and `memory_bytes`.

For details on the type system lifecycle and memory mapping, see [Symbols, Types & Data Tables](#5.3).

## Metadata & Analysis Tables

These tables provide context about the Ghidra project, the analysis state, and various annotations added by the user or automated scripts.

*   **Project Context**: `db_info`, `live_meta`, and `project_files`.
*   **Analysis State**: `analysis_passes` and `program_options`.
*   **Annotations**: `bookmarks`, `breakpoints`, `function_tags`, and `comments`.
*   **Search & Metrics**: `search_index` for full-text search and `function_metrics` for complexity analysis (e.g., cyclomatic complexity).

For details on analysis tracking and metrics, see [Metadata & Analysis Tables](#5.4).

## Data Mapping Architecture

The following diagrams illustrate how GhidraSQL bridges the gap between the natural language of reverse engineering and the underlying code entities.

### Logic to Entity Mapping
This diagram shows how user-level concepts map to specific virtual tables in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NL_Func["'Who calls this function?'"]
        NL_Type["'What are the members of this struct?'"]
        NL_Decomp["'Show me the C code'"]
        NL_Strings["'Find all error messages'"]
    end

    subgraph "Code Entity Space (Virtual Tables)"
        V_Callers["callers / callgraph_edges"]
        V_Types["types / type_members"]
        V_Pseudo["pseudocode"]
        V_Strings["strings / string_refs"]
    end

    NL_Func --> V_Callers
    NL_Type --> V_Types
    NL_Decomp --> V_Pseudo
    NL_Strings --> V_Strings

    style V_Callers stroke-dasharray: 5 5
    style V_Types stroke-dasharray: 5 5
    style V_Pseudo stroke-dasharray: 5 5
    style V_Strings stroke-dasharray: 5 5
```

### RowID Encoding Strategy
GhidraSQL uses specific encoding schemes to generate stable `RowID`s for entities that do not have a single unique address, such as comments or decompiler variables [src/lib/src/entities_tables.cpp:42-66]().

```mermaid
graph LR
    subgraph "Encoding Logic"
        direction TB
        E_AddrSlot["encode_address_slot_rowid"]
        E_AddrRow["encode_address_rowid"]
    end

    subgraph "Table Usage"
        T_Comments["comments"]
        T_Lvars["decomp_lvars"]
        T_Params["function_params"]
    end

    E_AddrSlot -- "address * 0x10 + slot" --> T_Comments
    E_AddrRow -- "address * 0x1000 + slot" --> T_Lvars
    E_AddrRow -- "address * 0x1000 + slot" --> T_Params
```

**Sources:**
- [src/lib/src/entities_tables.cpp:39-66]() (RowID encoding constants and functions)
- [src/lib/src/entities_tables.cpp:124-144]() (QueryScopeState for decompiler tables)
- [prompts/ghidrasql_agent.md:32-60]() (Performance rules and table categorization)
- [prompts/ghidrasql_agent.md:173-183]() (Decompilation table examples)

---

# Page: Code & Disassembly Tables

# Code & Disassembly Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/ghidrasql_agent.md](prompts/ghidrasql_agent.md)
- [src/lib/src/entities_tables.cpp](src/lib/src/entities_tables.cpp)

</details>



This section documents the virtual tables and views that expose Ghidra's core disassembly and code analysis data. These tables provide the primary interface for querying functions, instructions, control flow, and cross-references.

## Overview of Code Entities

GhidraSQL transforms the hierarchical and graph-based data structures of Ghidra into a relational format. The primary entities are functions (`funcs`), which contain basic blocks (`blocks`), which in turn contain instructions (`instructions`). Relationships between these entities are expressed through various edge tables and cross-reference indices.

### Entity Relationship Diagram

The following diagram illustrates how natural language concepts map to specific code entities and table names within the `ghidrasql` namespace.

"Code Entity Space Mapping"
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NL_FUNC["Function"]
        NL_INST["Machine Instruction"]
        NL_CFG["Control Flow Graph"]
        NL_XREF["Cross Reference"]
    end

    subgraph "GhidraSQL Table Entities"
        funcs["funcs (model::FunctionRow)"]
        instructions["instructions (model::InstructionRow)"]
        blocks["blocks (model::BasicBlockRow)"]
        cfg_edges["cfg_edges (model::CfgEdgeRow)"]
        xrefs["xrefs (model::XrefRow)"]
        xref_index["xref_index (view)"]
    end

    NL_FUNC --> funcs
    NL_INST --> instructions
    NL_CFG --> blocks
    NL_CFG --> cfg_edges
    NL_XREF --> xrefs
    NL_XREF --> xref_index

    funcs -- "contains" --> blocks
    blocks -- "contains" --> instructions
    xrefs -- "links" --> instructions
```
Sources: [src/lib/src/entities_tables.cpp:30-144](), [prompts/ghidrasql_agent.md:7-23]()

---

## Functions (`funcs`)

The `funcs` table is the central hub for code analysis. It represents the functions identified by Ghidra's analysis engine.

| Column | Type | Description |
| :--- | :--- | :--- |
| `address` | INTEGER | Primary Key (EA). The entry point of the function. |
| `name` | TEXT | The name of the function. Supports `UPDATE`. |
| `signature` | TEXT | Full C-style signature. Supports `UPDATE`. |
| `size` | INTEGER | Total size of the function in bytes. |
| `is_thunk` | BOOLEAN | True if the function is a thunk to another location. |
| `is_external` | BOOLEAN | True if the function is imported from an external library. |
| `body` | TEXT | String representation of the address set comprising the function. |

**Implementation Detail:**
Write operations on `name` or `signature` are handled by `entities::TableRegistry` and propagated back to the `Source` via `Source::write_rows`. For signatures, GhidraSQL parses the C-style string to update parameters and return types.

Sources: [src/lib/src/entities_tables.cpp:32-37](), [prompts/ghidrasql_agent.md:64-70]()

---

## Disassembly & Control Flow

### Instructions (`instructions`)
Provides access to individual machine instructions. 

**Performance Warning:** This table should **always** be filtered by an `address` range to avoid full-program scans which are extremely expensive in Ghidra's API.

| Column | Type | Description |
| :--- | :--- | :--- |
| `address` | INTEGER | Primary Key (EA). |
| `mnemonic` | TEXT | The instruction opcode (e.g., `MOV`, `PUSH`). |
| `operands` | TEXT | The operand string. |
| `bytes` | BLOB | Raw machine code bytes. |

### Basic Blocks & CFG
The `blocks` and `cfg_edges` tables represent the Control Flow Graph (CFG) within functions.

- **`blocks`**: Contains `start_ea`, `end_ea`, and the `func_addr` it belongs to.
- **`cfg_edges`**: Represents jumps and falls-through between blocks. Includes `edge_kind` (e.g., `FALL_THROUGH`, `CONDITIONAL_JUMP`).

Sources: [prompts/ghidrasql_agent.md:38-38](), [src/lib/src/entities_tables.cpp:124-144]()

---

## Cross-References (XREFs)

GhidraSQL provides several ways to query cross-references, optimized for different use cases.

### `xrefs` Table
The raw table containing every reference in the program.
- `from_ea`: Source address.
- `to_ea`: Destination address.
- `is_code`: Boolean indicating if this is a call/jump or data reference.

### `xref_index` View
A performance-optimized view that pre-joins references with their containing functions. This avoids the $O(N \times M)$ cost of manually joining `xrefs` with `funcs` using range checks.

"Xref Data Flow"
```mermaid
graph LR
    subgraph "Ghidra Core"
        G_XREF["ReferenceManager"]
    end

    subgraph "ghidrasql::Source"
        S_XREF["read_rows<XrefRow>"]
    end

    subgraph "SQL Layer"
        V_XREF["xrefs Table"]
        V_IDX["xref_index View"]
    end

    G_XREF --> S_XREF
    S_XREF --> V_XREF
    V_XREF --> V_IDX
    funcs["funcs Table"] --> V_IDX
```
Sources: [prompts/ghidrasql_agent.md:40-47](), [prompts/ghidrasql_agent.md:56-57]()

---

## Call Graph Analysis

The following views are specifically designed for navigating the call graph efficiently.

### `callgraph_edges`
A high-level view providing `src_func_name`, `src_func_addr`, `dst_func_name`, and `dst_func_addr`. It is the preferred way to find callers and callees by name.

### `callers` & `callees`
Specialized views for recursive queries.
- **`callers`**: Given a `func_addr`, returns all functions that call it.
- **`callees`**: Given a `func_addr`, returns all functions called by it.

**Example: Finding a path between two functions**
```sql
WITH RECURSIVE path(current_func, depth, path_str) AS (
    SELECT dst_func_addr, 1, printf('0x%X', dst_func_addr)
    FROM callgraph_edges
    WHERE src_func_addr = 0x401030
    UNION ALL
    SELECT c.dst_func_addr, p.depth + 1, p.path_str || '->' || printf('0x%X', c.dst_func_addr)
    FROM path p
    JOIN callgraph_edges c ON c.src_func_addr = p.current_func
    WHERE p.depth < 5
)
SELECT * FROM path WHERE current_func = 0x401060;
```
Sources: [prompts/ghidrasql_agent.md:50-51](), [prompts/ghidrasql_agent.md:127-147]()

---

## Dominators & Post-Dominators

These tables provide structural analysis of the function graph, useful for identifying loop headers and function exit points.

| Table | Columns | Purpose |
| :--- | :--- | :--- |
| `dominators` | `block_start`, `idom_start` | Immediate dominator for each basic block. |
| `post_dominators` | `block_start`, `ipdom_start` | Immediate post-dominator for each basic block. |

**Query Pattern:**
To find the "exit" block that all paths in a function eventually reach, query the `post_dominators` where the block has no successor.

Sources: [src/lib/src/entities_tables.cpp:124-133]()

---

# Page: Decompilation Tables

# Decompilation Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/ghidrasql_agent.md](prompts/ghidrasql_agent.md)
- [src/lib/src/entities_detail.cpp](src/lib/src/entities_detail.cpp)
- [src/lib/src/entities_tables.cpp](src/lib/src/entities_tables.cpp)

</details>



Decompilation tables provide a structured SQL interface to Ghidra's decompiler output. Unlike static analysis tables (like `funcs` or `instructions`), these tables trigger the Ghidra decompiler on-demand. They expose high-level C-like pseudocode, local variable metadata, and semantic tokens.

## Purpose and Performance Constraints

The decompilation pipeline is computationally expensive. To maintain responsiveness, GhidraSQL enforces a strict filtering requirement: queries against `pseudocode`, `decomp_lvars`, and `decomp_tokens` **must** include a `func_addr` filter in the `WHERE` clause. Failing to do so would force the system to decompile every function in the binary, leading to significant hangs or timeouts [prompts/ghidrasql_agent.md:36-36]().

### Data Flow: Decompilation Request
The following diagram illustrates how a SQL query for pseudocode triggers the underlying Ghidra decompiler through the `Source` abstraction.

**Decompilation Request Pipeline**
```mermaid
graph TD
    subgraph "SQL Space"
        SQL["SELECT text FROM pseudocode WHERE func_addr = 0x401000"]
    end

    subgraph "Query Engine (ghidrasql::QueryEngine)"
        VREG["TableRegistry"]
        QSS["QueryScopeState"]
    end

    subgraph "Source Abstraction (ghidrasql::Source)"
        SRC["LibGhidraSource / CallbackLiveSource"]
        G_RPC["Ghidra RPC (libghidra::client)"]
    end

    subgraph "Ghidra Process"
        DECOMP["Decompiler Interface"]
        PROG["Program Database"]
    end

    SQL --> VREG
    VREG --> QSS
    VREG --> SRC
    SRC --> G_RPC
    G_RPC --> DECOMP
    DECOMP --> PROG
    PROG -- "Raw Pseudocode" --> DECOMP
    DECOMP -- "model::PseudocodeRow" --> SRC
    SRC -- "Row Data" --> VREG
    VREG -- "Result Set" --> SQL
```
Sources: [src/lib/src/entities_tables.cpp:124-144](), [src/lib/src/entities_detail.cpp:29-37](), [prompts/ghidrasql_agent.md:175-183]()

---

## Core Decompilation Tables

### 1. pseudocode
Provides the raw C-like text output from the decompiler for a specific function.
*   **Primary Key:** `func_addr`
*   **Columns:** `func_addr` (int64), `text` (string).
*   **Constraint:** Must filter by `func_addr`.

### 2. decomp_lvars
Exposes the local variables and parameters identified by the decompiler.
*   **Columns:** `func_addr`, `local_id`, `name`, `type`, `storage`, `is_parameter`.
*   **Local ID Stability:** The `local_id` is a source-defined string (e.g., `local:stack[-0x8]:4` or `arg0`) that uniquely identifies a variable within the scope of its function [prompts/ghidrasql_agent.md:195-195]().
*   **Write-Back:** Supports `UPDATE` operations for renaming and retyping variables [prompts/ghidrasql_agent.md:195-198]().

### 3. decomp_tokens
Provides a granular view of the pseudocode, where every symbol (variable, keyword, operator) is a separate row with semantic metadata.
*   **Columns:** `func_addr`, `text`, `kind`, `var_name`, `var_type`, `address`.
*   **Use Case:** Used for semantic analysis, such as finding all locations where a specific variable type is accessed within the pseudocode [prompts/ghidrasql_agent.md:182-182]().

### 4. decomp_comments
Retrieves comments specifically associated with the decompiled view (e.g., PRE, POST, and PLATE comments) [src/lib/src/entities_detail.cpp:97-97]().

---

## Implementation Details

### QueryScopeState and RowID Stability
Because decompilation results can be large and are generated dynamically, GhidraSQL uses a `QueryScopeState` object to cache rows during the lifecycle of a single query. This ensures that `RowID` values remain stable while iterating through a result set, even if the underlying Ghidra state changes [src/lib/src/entities_tables.cpp:124-144]().

The `QueryScopedIndexedRows` template manages the storage and lookup of these temporary rows [src/lib/src/entities_tables.cpp:69-99]().

### RowID Encoding
For tables related to functions and addresses, GhidraSQL uses encoding schemes to generate unique 64-bit RowIDs:
*   **Address-Slot Encoding:** Used for items like comments where multiple rows might exist at one address [src/lib/src/entities_tables.cpp:42-53]().
*   **Address-RowID Encoding:** Used for general entity mapping [src/lib/src/entities_tables.cpp:55-66]().

**Entity Mapping and State Management**
```mermaid
classDiagram
    class QueryScopeState {
        +search_index_rows: QueryScopedSearchRows
        +function_local_rows: QueryScopedIndexedRows
        +decomp_lvar_rows: QueryScopedIndexedRows
        +reset_all()
        +reset_for_table(name: string)
    }

    class QueryScopedIndexedRows~T~ {
        -mu: std::mutex
        -rows: vector~pair~
        -valid: bool
        +store(rows)
        +lookup(rowid, out) bool
        +reset()
    }

    class DecompLvarRow {
        +func_addr: int64
        +local_id: string
        +name: string
        +type: string
        +storage: string
    }

    QueryScopeState --> QueryScopedIndexedRows
    QueryScopedIndexedRows ..> DecompLvarRow : manages
```
Sources: [src/lib/src/entities_tables.cpp:69-99](), [src/lib/src/entities_tables.cpp:124-144]()

---

## Write-Back Operations

GhidraSQL allows modifying the Ghidra database directly via `UPDATE` statements on decompilation tables.

### Renaming and Retyping Locals
The standard workflow for renaming a local variable involves first querying the `local_id` and then issuing an `UPDATE` [prompts/ghidrasql_agent.md:185-200]().

```sql
-- Identify the local_id
SELECT local_id, name FROM decomp_lvars WHERE func_addr = 0x4011F0;

-- Rename the variable
UPDATE decomp_lvars 
SET name = 'configPath' 
WHERE func_addr = 0x4011F0 AND local_id = 'local_stack_8';
```

When an `UPDATE` is performed, the `TableRegistry` routes the request to the `Source` implementation's write methods (e.g., `write_decomp_lvars`). If the underlying source (like `LibGhidraSource`) fails the operation, the error is captured via `report_write_error` and returned to the SQL engine [src/lib/src/entities_tables.cpp:32-37]().

Sources: [src/lib/src/entities_tables.cpp:32-37](), [prompts/ghidrasql_agent.md:185-200]()

---

# Page: Symbols, Types & Data Tables

# Symbols, Types & Data Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/ghidrasql_agent.md](prompts/ghidrasql_agent.md)
- [src/lib/src/entities_detail.cpp](src/lib/src/entities_detail.cpp)
- [src/lib/src/entities_tables.cpp](src/lib/src/entities_tables.cpp)

</details>



This page documents the virtual tables in GhidraSQL that manage the program's symbolic information, data definitions, and the underlying type system. These tables provide a relational interface to Ghidra's symbol table, data manager, and data type manager, supporting both read-only exploration and write-back operations for renaming and retyping.

## Symbol & Name Tables

GhidraSQL distinguishes between generic symbols, specific imports, and exports. The primary table for names is `symbols` (aliased as `names`), which serves as the central repository for all named locations in the program.

### `symbols` (aliased as `names`)
This table represents the Ghidra Symbol Table. It includes function names, labels, and global variables.
*   **Columns**: `address` (EA), `name` (String), `namespace` (String), `is_primary` (Boolean), `type` (String).
*   **Write Support**: Updating the `name` column at a specific `address` triggers a symbol rename in Ghidra via `Source::write_symbol` [src/lib/src/entities_tables.cpp:1152-1175]().

### `imports` & `exports`
These tables provide specialized views into the program's external interface.
*   **`imports`**: Lists external symbols the program depends on. Columns include `address`, `name`, `module` (library name), and `thunk_addr`.
*   **`exports`**: Lists symbols the program provides to other modules. Columns include `address`, `name`, and `ordinal`.

### Symbol Data Flow
The following diagram illustrates how raw symbol data is retrieved from the `Source` and exposed via the virtual table registry.

**Diagram: Symbol Retrieval and Update Lifecycle**
```mermaid
graph TD
    subgraph "SQL Space"
        SQL_UPDATE["UPDATE symbols SET name = 'new_name' WHERE address = 0x123"]
        SQL_SELECT["SELECT * FROM symbols WHERE name LIKE 'FUN_%'"]
    end

    subgraph "GhidraSQL Core"
        VT_REG["TableRegistry (entities_tables.cpp)"]
        SRC_INTF["Source Interface (Source.hpp)"]
    end

    subgraph "Ghidra Backend"
        LIBGHIDRA["LibGhidraSource (libghidra_source.cpp)"]
        GHIDRA_DB["Ghidra Symbol Table"]
    end

    SQL_SELECT --> VT_REG
    VT_REG -- "read_symbols()" --> SRC_INTF
    SRC_INTF -- "HTTP RPC" --> LIBGHIDRA
    LIBGHIDRA -- "getSymbols()" --> GHIDRA_DB

    SQL_UPDATE --> VT_REG
    VT_REG -- "write_symbol(addr, name)" --> SRC_INTF
    SRC_INTF -- "HTTP RPC" --> LIBGHIDRA
    LIBGHIDRA -- "setSymbolName()" --> GHIDRA_DB
```
Sources: [src/lib/src/entities_tables.cpp:1115-1175](), [src/lib/src/entities_detail.cpp:111-111]()

---

## Type System Tables

GhidraSQL exposes the Ghidra Data Type Manager through a set of relational tables. This allows users to query for structures, unions, and enums, as well as their constituent members.

### `types`
The master list of data types available in the program's type manager.
*   **Columns**: `type_id` (Unique ID), `name`, `category` (Path in type manager), `size`, `metatype` (Structure, Enum, Union, etc.).

### `type_members`
Defines the internal layout of structures and unions.
*   **Columns**: `type_id` (Parent type), `offset`, `name`, `member_type_id`, `member_name`.

### `type_enums` & `type_enum_members`
Provides access to enumerated types and their named constants.
*   **Columns (`type_enum_members`)**: `type_id`, `name`, `value`.

### Type System CRUD Lifecycle
The type system supports a complex lifecycle where types can be discovered, renamed, or modified. GhidraSQL maps these to standard SQL DML.

| Operation | SQL Pattern | Internal Function |
| :--- | :--- | :--- |
| **Read Type** | `SELECT * FROM types WHERE name = 'MyStruct'` | `Source::read_types` |
| **Rename Type** | `UPDATE types SET name = 'NewName' WHERE type_id = ...` | `Source::write_type_name` |
| **Modify Member** | `UPDATE type_members SET name = 'field1' WHERE ...` | `Source::write_type_member` |

Sources: [src/lib/src/entities_detail.cpp:176-181](), [src/lib/src/entities_tables.cpp:1420-1450]()

---

## Data & Memory Tables

These tables bridge the gap between raw bytes and semantic data interpretations (strings, pointers, defined data items).

### `strings`
Automatically discovered string literals in the binary.
*   **Columns**: `address`, `content`, `length`, `encoding` (ASCII, UTF-16, etc.).
*   **Implementation**: The `classify_string_encoding` helper is used to normalize encoding strings for efficient filtering [src/lib/src/entities_tables.cpp:149-156]().

### `data_items`
Defined data at specific addresses (e.g., global variables, vtables).
*   **Columns**: `address`, `type` (Data type name), `value` (Formatted string representation), `size`.

### `memory_bytes` & `memory_blocks`
Direct access to the program's memory layout and raw content.
*   **`memory_blocks`**: Lists segments/sections (e.g., `.text`, `.data`) with permissions (`rwx`).
*   **`memory_bytes`**: A virtual table that allows reading raw bytes. **Warning**: This table requires an `address` and `length` filter to avoid scanning the entire memory space.

**Diagram: Memory and Data Entity Mapping**
```mermaid
graph LR
    subgraph "Memory Entities"
        MB["memory_blocks"]
        BY["memory_bytes"]
    end

    subgraph "Data Entities"
        DI["data_items"]
        ST["strings"]
    end

    subgraph "Ghidra Host"
        MEM["MemoryMap"]
        DM["DataManager"]
    end

    MB -- "maps to" --> MEM
    BY -- "reads from" --> MEM
    DI -- "derived from" --> DM
    ST -- "extracted via" --> DM
```
Sources: [src/lib/src/entities_detail.cpp:109-114](), [src/lib/src/entities_tables.cpp:1310-1350]()

---

## RowID Encoding Schemes

To support efficient `UPDATE` operations and SQLite virtual table requirements, GhidraSQL uses specific encoding schemes to generate unique 64-bit `RowID`s from memory addresses and slots.

### Address-Slot Encoding
Used for entities that can have multiple entries at the same address (like comments or local variables).
*   **Formula**: `address * kCommentsPerAddress + slot` [src/lib/src/entities_tables.cpp:42-44]().
*   **Constants**: `kCommentsPerAddress = 0x10` [src/lib/src/entities_tables.cpp:39-39]().

### Address-RowID Encoding
Used for primary code entities like instructions or data items.
*   **Formula**: `address * kRowsPerAddress + slot` [src/lib/src/entities_tables.cpp:55-57]().
*   **Constants**: `kRowsPerAddress = 0x1000` [src/lib/src/entities_tables.cpp:40-40]().

These encodings allow the `TableRegistry` to quickly decode a `RowID` back into a physical memory address during a `WHT_UPDATE` or `WHT_DELETE` operation [src/lib/src/entities_tables.cpp:59-66]().

Sources: [src/lib/src/entities_tables.cpp:39-66]()

---

# Page: Metadata & Analysis Tables

# Metadata & Analysis Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/src/entities_detail.cpp](src/lib/src/entities_detail.cpp)
- [src/lib/src/entities_tables.cpp](src/lib/src/entities_tables.cpp)

</details>



This section documents the virtual tables and views in GhidraSQL that provide high-level metadata about the database state, analysis results, project structure, and performance metrics. These tables serve as the administrative and diagnostic interface for the Ghidra session.

## Implementation Overview

Metadata tables are implemented via the `ghidrasql::entities` namespace, primarily using the `TableRegistry` to map SQL queries to `Source` read operations. Unlike code-heavy tables (like `instructions`), metadata tables often return small, fixed-size datasets or results from background analysis passes.

### Data Flow: Metadata Retrieval
The following diagram illustrates how metadata is synthesized from the underlying `Source` and exposed to the SQL engine.

**Metadata Synthesis Architecture**
```mermaid
graph TD
    subgraph "SQL Engine (xsql)"
        SQL["SELECT * FROM db_info"]
        VTAB["Virtual Table Cursor"]
    end

    subgraph "GhidraSQL Registry"
        TR["TableRegistry (entities_tables.cpp)"]
        CD["CachedTableDef"]
    end

    subgraph "Source Abstraction"
        SRC["ghidrasql::Source"]
        LSRC["LibGhidraSource"]
    end

    SQL --> VTAB
    VTAB --> TR
    TR --> CD
    CD --> SRC
    SRC --> LSRC
    LSRC -- "HTTP RPC" --> GH["Ghidra Headless/GUI"]
```
Sources: [src/lib/src/entities_tables.cpp:29-30](), [src/lib/src/entities_detail.cpp:75-106]()

---

## System & Database Metadata

These tables provide information about the current Ghidra environment, the loaded program, and the capabilities of the SQL interface.

### db_info
Provides a single-row summary of the currently loaded program and its environment.

| Column | Type | Description |
| :--- | :--- | :--- |
| `program_name` | TEXT | The name of the active program in Ghidra. |
| `program_path` | TEXT | Full path to the program within the Ghidra project. |
| `executable_path` | TEXT | Original filesystem path of the imported binary. |
| `processor` | TEXT | Processor architecture (e.g., x86:LE:64:default). |
| `compiler` | TEXT | Detected compiler ID. |
| `creation_date` | TEXT | Date the program was first imported. |
| `ghidra_version` | TEXT | Version of the Ghidra instance. |

Sources: [src/lib/src/entities_tables.cpp:4840-4910]()

### live_meta
Exposes real-time metrics about the GhidraSQL session, including cache status and row counts for all virtual tables. This table is often used for health checks and performance monitoring.

| Column | Type | Description |
| :--- | :--- | :--- |
| `key` | TEXT | The metric name (e.g., `row_counts_json`, `source_type`). |
| `value` | TEXT | The metric value. |

The `row_counts_json` key provides a JSON blob containing the current size of every table in the system, generated by `build_row_counts_json`.

Sources: [src/lib/src/entities_detail.cpp:75-197](), [src/lib/src/entities_tables.cpp:4950-4980]()

### sql_capabilities
Lists the features supported by the current GhidraSQL backend, such as whether it supports writing, decompilation, or advanced type analysis.

Sources: [src/lib/src/entities_detail.cpp:134-134](), [src/lib/src/entities_tables.cpp:5150-5180]()

---

## Analysis & Metrics

These tables expose the results of Ghidra's analysis passes and calculated complexity metrics.

### analysis_passes
Lists all analysis tasks that have been run or are available for the current program.

| Column | Type | Description |
| :--- | :--- | :--- |
| `name` | TEXT | Name of the analysis pass (e.g., "Constant Propagation"). |
| `description` | TEXT | Detailed description of what the pass does. |
| `status` | TEXT | Current status (Enabled/Disabled). |

Sources: [src/lib/src/entities_tables.cpp:4450-4480]()

### function_metrics
Provides quantitative data about functions, useful for identifying complex code or potential vulnerabilities.

| Column | Type | Description |
| :--- | :--- | :--- |
| `func_addr` | INTEGER | Entry address of the function. |
| `cyclomatic_complexity` | INTEGER | Calculated complexity (Edges - Nodes + 2). |
| `instruction_count` | INTEGER | Number of instructions in the function. |
| `basic_block_count` | INTEGER | Number of basic blocks. |
| `external_calls` | INTEGER | Count of calls to imported functions. |

Sources: [src/lib/src/entities_detail.cpp:188-188](), [src/lib/src/entities_tables.cpp:4300-4350]()

---

## Search & Indexing

GhidraSQL provides specialized tables for high-performance text and pattern searching across the program.

### search_index
A virtual table for searching memory for byte patterns or strings. It utilizes `QueryScopeState` to cache search results during the lifetime of a query.

**Search Implementation Detail**
```mermaid
sequenceDiagram
    participant SQL as "SQL Query"
    participant VT as "search_index Table"
    participant QS as "QueryScopeState"
    participant SRC as "Source"

    SQL->>VT: SELECT * FROM search_index WHERE pattern = '48 89 5c'
    VT->>QS: lookup(pattern)
    alt Cache Miss
        VT->>SRC: read_search_index(pattern)
        SRC-->>VT: Results
        VT->>QS: store(results)
    else Cache Hit
        QS-->>VT: Cached Results
    end
    VT-->>SQL: Row Set
```
Sources: [src/lib/src/entities_tables.cpp:101-144](), [src/lib/src/entities_tables.cpp:5000-5050]()

---

## Project & Environment

### project_files
Exposes the hierarchy of the current Ghidra project.

| Column | Type | Description |
| :--- | :--- | :--- |
| `name` | TEXT | File or folder name. |
| `parent_path` | TEXT | Path to the parent folder. |
| `is_program` | INTEGER | Boolean (1 if it is a program, 0 if folder). |
| `is_opened` | INTEGER | Boolean (1 if currently open in Ghidra). |

Sources: [src/lib/src/entities_detail.cpp:107-107](), [src/lib/src/entities_tables.cpp:4400-4440]()

### perf_benchmarks
Documents the execution time of internal GhidraSQL operations and Source RPC calls. This is used to identify bottlenecks in the communication between the C++ client and the Java Ghidra host.

Sources: [src/lib/src/entities_detail.cpp:136-136](), [src/lib/src/entities_tables.cpp:5200-5230]()

### parity_findings
Used primarily during testing and development to track differences between Ghidra's analysis and other tools or previous versions of GhidraSQL.

Sources: [src/lib/src/entities_detail.cpp:135-135](), [src/lib/src/entities_tables.cpp:5100-5140]()

---

## User Annotations

### bookmarks & breakpoints
These tables allow querying and managing user-defined markers in the program. Both support write-back operations (INSERT/DELETE) if the underlying `Source` allows it.

| Table | Primary Columns | Write Support |
| :--- | :--- | :--- |
| `bookmarks` | `address`, `category`, `description` | Yes |
| `breakpoints` | `address`, `enabled`, `type` | Yes |

Sources: [src/lib/src/entities_detail.cpp:128-129](), [src/lib/src/entities_tables.cpp:4600-4680]()

### function_tags
Provides access to the tags assigned to functions.

*   `function_tags`: The definitions of available tags (name, ID).
*   `function_tag_mappings`: The association between specific `func_addr` and a tag.

Sources: [src/lib/src/entities_tables.cpp:4500-4580]()

---

# Page: Build System & CI

# Build System & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [VERSION](VERSION)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/lib/CMakeLists.txt](src/lib/CMakeLists.txt)

</details>



The GhidraSQL build system is centered around **CMake**, providing a cross-platform configuration that manages complex dependencies and platform-specific compiler requirements. The Continuous Integration (CI) pipeline automates the validation and packaging of these builds across Linux, macOS, and Windows.

## Build Architecture Overview

GhidraSQL utilizes CMake (minimum version 3.20) to manage its build process [CMakeLists.txt:1-2](). The system is designed to handle three primary external dependencies: `libxsql` (the SQLite virtual table engine), `libghidra` (the C++ client SDK for Ghidra), and `cpp-httplib` (for networking).

### Dependency Resolution
The build system employs a tiered discovery strategy for its dependencies:
1.  **cpp-httplib**: Explicitly fetched at version `v0.16.3` to ensure compatibility and fix specific Windows threading issues [CMakeLists.txt:44-53]().
2.  **libxsql**: Can be provided via a local path (`GHIDRASQL_LIBXSQL_DIR`), an external subdirectory, or automatically fetched via `FetchContent` from GitHub [CMakeLists.txt:57-72]().
3.  **libghidra**: Discovered via `find_package` or integrated as a subdirectory if the source path is provided via `GHIDRASQL_LIBGHIDRA_DIR` [CMakeLists.txt:79-110]().

### Build Configuration Logic

GhidraSQL Build Flow
```mermaid
graph TD
    subgraph "External Dependencies"
        A["cpp-httplib (v0.16.3)"]
        B["libxsql (SQLite Engine)"]
        C["libghidra (Client SDK)"]
    end

    subgraph "CMake Configuration"
        D["CMakeLists.txt (Root)"]
        E["GHIDRASQL_WITH_LIBGHIDRA"]
        F["GHIDRASQL_STATIC_MSVC_RUNTIME"]
    end

    subgraph "Targets"
        G["ghidrasql (Static Lib)"]
        H["ghidrasql-cli (Binary)"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    E --> G
    G --> H
```
**Sources:** [CMakeLists.txt:1-118](), [src/lib/CMakeLists.txt:1-13]()

---

## CMake Configuration

The build system exposes several critical options to control the compilation environment and feature set. A primary requirement is `GHIDRASQL_WITH_LIBGHIDRA`, which must be enabled as the project currently operates as an API-host for Ghidra [CMakeLists.txt:74-77]().

### Key Build Options
| Option | Default | Description |
| :--- | :--- | :--- |
| `GHIDRASQL_WITH_LIBGHIDRA` | `ON` | Enables libghidra C++ source adapters [CMakeLists.txt:14](). |
| `GHIDRASQL_STATIC_MSVC_RUNTIME` | `${MSVC}` | Forces static linking of the MSVC runtime library (`/MT`) [CMakeLists.txt:15-17](). |
| `GHIDRASQL_LIBGHIDRA_DIR` | `""` | Path to the libghidra C++ SDK tree [CMakeLists.txt:18-19](). |
| `XSQL_WITH_THINCLIENT` | `ON` | Forced ON to ensure libxsql includes networking support [CMakeLists.txt:40](). |

For a deep dive into variable priorities and compiler-specific flags like `/bigobj` [src/lib/CMakeLists.txt:20](), see **[CMake Configuration](#6.1)**.

**Sources:** [CMakeLists.txt:14-40](), [src/lib/CMakeLists.txt:19-21]()

---

## CI/CD Pipeline

The GhidraSQL project uses **GitHub Actions** to maintain high code quality and facilitate rapid releases. The pipeline is defined in `.github/workflows/ci.yml` and triggers on pushes to any branch, pull requests, and version tags [ci.yml:3-9]().

### Matrix Build Strategy
The CI utilizes a build matrix to ensure compatibility across three major platforms:
*   **Linux**: `ubuntu-latest`
*   **macOS**: `macos-latest`
*   **Windows**: `windows-latest`

Each environment performs a full checkout of both `ghidrasql` and `libghidra`, configures the Release build, and executes a "Smoke Test" by running `ghidrasql --version` to verify the binary's basic integrity [ci.yml:24-60]().

### Release Automation
When a version tag (e.g., `v0.0.2`) is pushed, the pipeline automatically:
1.  Collects artifacts from all matrix jobs [ci.yml:77-93]().
2.  Packages them into platform-specific ZIP archives containing the binary and documentation [ci.yml:95-117]().
3.  Creates a **Draft Release** on GitHub with generated release notes [ci.yml:120-131]().

For details on secret management (e.g., `LIBGHIDRA_REPO_TOKEN`) and artifact naming conventions, see **[CI/CD Pipeline](#6.2)**.

**Sources:** [.github/workflows/ci.yml:1-132]()

---

## Build Targets & Artifacts

The build produces two primary outputs:
1.  **ghidrasql (Static Library)**: The core engine containing the SQL virtual table implementations and Ghidra source adapters [src/lib/CMakeLists.txt:1-12]().
2.  **ghidrasql (CLI Binary)**: The executable interface for end-users [src/CMakeLists.txt:2]().

The versioning of these artifacts is controlled by the `VERSION` file at the repository root, which is currently at `0.0.2` [VERSION:1]().

**Sources:** [src/lib/CMakeLists.txt:1-13](), [VERSION:1]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/lib/CMakeLists.txt](src/lib/CMakeLists.txt)

</details>



This page details the CMake build system for GhidraSQL, including configurable options, dependency resolution logic, and the structure of the primary library targets. The build system is designed to handle complex C++20 dependencies and cross-platform requirements, particularly regarding the MSVC runtime on Windows.

## Overview of Build Options

GhidraSQL provides several CMake options to control dependency locations and runtime behavior. These are defined in the root `CMakeLists.txt`.

| Option | Default | Description |
| :--- | :--- | :--- |
| `GHIDRASQL_WITH_LIBGHIDRA` | `ON` | Enables the LibGhidra C++ source adapters. Must be `ON` for the current version [CMakeLists.txt:14-14](), [CMakeLists.txt:74-77](). |
| `GHIDRASQL_STATIC_MSVC_RUNTIME` | `${MSVC}` | On Windows, determines if the static MSVC runtime (`/MT` or `/MTd`) is used [CMakeLists.txt:15-17](). |
| `GHIDRASQL_LIBGHIDRA_DIR` | `""` | Cache path to the `libghidra` C++ SDK or source tree [CMakeLists.txt:18-19](). |
| `GHIDRASQL_LIBXSQL_DIR` | `""` | Cache path to a local `libxsql` checkout, overriding automatic discovery [CMakeLists.txt:20-21](). |

### MSVC Runtime Management
On Windows, the build system enforces consistency between GhidraSQL and its dependencies (like Protobuf) by setting `CMAKE_MSVC_RUNTIME_LIBRARY` [CMakeLists.txt:27-30](). It also forces `protobuf_MSVC_STATIC_RUNTIME` to match the selected runtime to prevent linker conflicts [CMakeLists.txt:32-38]().

## Dependency Discovery Flow

The build system follows a specific order to resolve its three main dependencies: `httplib`, `libxsql`, and `libghidra`.

### 1. cpp-httplib Resolution
GhidraSQL explicitly fetches `cpp-httplib` v0.16.3 via `FetchContent` [CMakeLists.txt:47-52](). This version is preferred over the default versions bundled with dependencies because it contains critical fixes for thread-joining on Windows [CMakeLists.txt:44-45]().

### 2. libxsql Discovery
The system searches for `libxsql` in the following order:
1. **Parent Project**: If `xsql::xsql` is already a defined target [CMakeLists.txt:55-56]().
2. **Manual Path**: If `GHIDRASQL_LIBXSQL_DIR` is provided [CMakeLists.txt:57-60]().
3. **External Submodule**: Checks `external/libxsql/` [CMakeLists.txt:61-63]().
4. **Remote Fetch**: Shallow clones from GitHub if no local version is found [CMakeLists.txt:65-72]().

Note: `XSQL_WITH_THINCLIENT` is forced to `ON` to ensure `libxsql` includes the necessary networking components for GhidraSQL [CMakeLists.txt:40]().

### 3. libghidra Discovery
Discovery of the `libghidra::client` target is attempted through two primary methods:
1. **find_package**: Searches for a pre-installed package using `GHIDRASQL_LIBGHIDRA_DIR` as a hint [CMakeLists.txt:79-96]().
2. **add_subdirectory**: If `find_package` fails, it attempts to locate the `libghidra/cpp` source tree relative to the project root or via `GHIDRASQL_LIBGHIDRA_DIR` and adds it directly to the build [CMakeLists.txt:98-110]().

### Dependency Logic Diagram
The following diagram illustrates the "Natural Language Space" of configuration choices mapped to the "Code Entity Space" of CMake variables and targets.

**GhidraSQL Dependency Resolution Flow**
```mermaid
graph TD
    subgraph "Configuration Input"
        DIR_OPT["GHIDRASQL_LIBGHIDRA_DIR"]
        XSQL_OPT["GHIDRASQL_LIBXSQL_DIR"]
    end

    subgraph "Discovery Logic (CMakeLists.txt)"
        FIND_XSQL{"Find libxsql"}
        FIND_GHIDRA{"Find libghidra::client"}
        FETCH_HTTPLIB["FetchContent(httplib v0.16.3)"]
    end

    subgraph "Code Entity Targets"
        T_XSQL["xsql::xsql"]
        T_GHIDRA["libghidra::client"]
        T_HTTPLIB["httplib::httplib"]
        T_GSQL_LIB["ghidrasql (STATIC)"]
    end

    DIR_OPT --> FIND_GHIDRA
    XSQL_OPT --> FIND_XSQL
    
    FETCH_HTTPLIB --> T_HTTPLIB
    FIND_XSQL -- "add_subdirectory" --> T_XSQL
    FIND_GHIDRA -- "find_package OR add_subdirectory" --> T_GHIDRA
    
    T_XSQL --> T_GSQL_LIB
    T_GHIDRA --> T_GSQL_LIB
    T_HTTPLIB --> T_GHIDRA
```
Sources: [CMakeLists.txt:40-116](), [src/lib/CMakeLists.txt:31-36]()

## The ghidrasql Static Library

The core logic of the project is compiled into a static library named `ghidrasql` [src/lib/CMakeLists.txt:1-12]().

### Source Composition
The library includes the following primary components:
* **Core Logic**: `database.cpp`, `source.cpp` [src/lib/CMakeLists.txt:3-9]().
* **SQL Entities**: `entities_detail.cpp`, `entities_tables.cpp`, `entities_views.cpp` [src/lib/CMakeLists.txt:4-6]().
* **Source Adapters**: `source_libghidra.cpp`, `source_callbacks.cpp` [src/lib/CMakeLists.txt:10-11]().
* **Interface**: `http.cpp`, `commands.cpp`, `functions.cpp` [src/lib/CMakeLists.txt:2-8]().

### Target Configuration
* **Standards**: Requires C++20 [src/lib/CMakeLists.txt:15]().
* **Definitions**: Defines `GHIDRASQL_VERSION` and, if `libghidra` is found, `GHIDRASQL_HAS_LIBGHIDRA` [src/lib/CMakeLists.txt:16-18](), [src/lib/CMakeLists.txt:34]().
* **MSVC Flags**: Adds `/bigobj` on MSVC to handle the large number of template instantiations required by the virtual table registry [src/lib/CMakeLists.txt:19-21]().
* **Linking**: Publicly links against `xsql::xsql` and `libghidra::client` [src/lib/CMakeLists.txt:31-35]().

### Target Architecture Diagram
This diagram maps the logical library components to the physical source files and their relationship to external targets.

**Static Library Composition (Target: ghidrasql)**
```mermaid
graph LR
    subgraph "ghidrasql Static Library"
        direction TB
        subgraph "SQL Engine & Tables"
            E_TAB["entities_tables.cpp"]
            E_DET["entities_detail.cpp"]
            E_VW["entities_views.cpp"]
        end
        subgraph "Source Adapters"
            S_LIBG["source_libghidra.cpp"]
            S_BASE["source.cpp"]
        end
        subgraph "Server & CLI"
            HTTP["http.cpp"]
            CMD["commands.cpp"]
        end
    end

    subgraph "External Targets"
        XSQL["xsql::xsql"]
        GHIDRA_C["libghidra::client"]
    end

    E_TAB -.-> XSQL
    S_LIBG -.-> GHIDRA_C
    T_GSQL["ghidrasql::ghidrasql"] -- "ALIAS" --> ghidrasql
```
Sources: [src/lib/CMakeLists.txt:1-13](), [src/lib/CMakeLists.txt:31-35]()

## Installation
The build system defines installation rules for both the library and its public headers. Headers are installed to `include/ghidrasql/`, specifically providing `ghidrasql.hpp` and `source.hpp` for downstream consumers [src/lib/CMakeLists.txt:43-47](). The library artifact is placed in the standard `lib` directory [src/lib/CMakeLists.txt:38-41]().

Sources: [src/lib/CMakeLists.txt:38-48]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [VERSION](VERSION)

</details>



The GhidraSQL project utilizes GitHub Actions to automate the building, testing, and distribution of the `ghidrasql` CLI tool across major operating systems. The pipeline ensures that every commit and pull request is validated against a multi-platform matrix and provides automated draft releases when version tags are pushed.

### Workflow Configuration

The primary workflow is defined in `.github/workflows/ci.yml` and is triggered on pushes to any branch, creation of version tags (matching `v*` or `V*`), and pull requests [[.github/workflows/ci.yml:3-9]](). To optimize resource usage, the pipeline uses a concurrency group strategy to cancel in-progress runs if a newer commit is pushed to the same reference [[.github/workflows/ci.yml:14-16]]().

### Matrix Build Strategy

The `build-cli` job utilizes a matrix strategy to compile the project on Linux, macOS, and Windows simultaneously [[.github/workflows/ci.yml:19-25]]().

| Name | OS (`runs-on`) | Artifact Name | Binary Path |
| :--- | :--- | :--- | :--- |
| Linux | `ubuntu-latest` | `cli-linux` | `build/bin/ghidrasql` |
| macOS | `macos-latest` | `cli-artifact` | `build/bin/ghidrasql` |
| Windows | `windows-latest` | `cli-windows` | `build/bin/Release/ghidrasql.exe` |

**Sources:** [[.github/workflows/ci.yml:24-37]]()

### Build Implementation Details

For each platform in the matrix, the runner performs the following steps:

1.  **Dependency Acquisition**: The workflow checks out the `ghidrasql` repository and subsequently clones the private `libghidra` dependency into a local subdirectory [[.github/workflows/ci.yml:39-49]]().
2.  **CMake Configuration**: The project is configured using CMake in `Release` mode. The `GHIDRASQL_LIBGHIDRA_DIR` variable is explicitly set to point to the freshly cloned `libghidra/cpp` directory [[.github/workflows/ci.yml:50-54]]().
3.  **Compilation**: The build is executed via `cmake --build`. On Windows, the `--config Release` flag is passed to ensure the MSVC generator uses the correct build type [[.github/workflows/ci.yml:56-57]]().
4.  **Smoke Testing**: A basic sanity check is performed by executing the resulting binary with the `--version` flag. This ensures the binary can load and execute on the target OS environment [[.github/workflows/ci.yml:59-60]]().
5.  **Artifact Preservation**: The compiled binaries are uploaded as GitHub Action artifacts, making them available for the subsequent release job [[.github/workflows/ci.yml:62-66]]().

**Sources:** [[.github/workflows/ci.yml:38-67]]()

### Automated Release Pipeline

When a tag starting with `v` or `V` is pushed, the `publish-draft-release` job is triggered [[.github/workflows/ci.yml:68-70]](). This job depends on the successful completion of the `build-cli` matrix [[.github/workflows/ci.yml:71]]().

#### Data Flow: Artifact to Release

The release job aggregates the platform-specific binaries and packages them into standardized distribution formats.

**Release Packaging Process**
```mermaid
graph TD
    subgraph "Matrix Build Output"
        A["cli-linux artifact"]
        B["cli-macos artifact"]
        C["cli-windows artifact"]
    end

    subgraph "publish-draft-release Job"
        D["Download Artifacts"]
        E["Prepare Release Layout"]
        F["Zip Binaries + README.md"]
        G["softprops/action-gh-release"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H["GitHub Draft Release"]
```
**Sources:** [[.github/workflows/ci.yml:73-131]]()

#### Release Logic and Packaging

The job performs the following sequence to generate the final release:
*   **Downloads**: Retrieves the artifacts produced by the `build-cli` job [[.github/workflows/ci.yml:77-93]]().
*   **Packaging**: Using a bash script, it creates a directory structure for each OS, copies the appropriate binary and the `README.md`, and creates a zip archive named with the pattern `ghidrasql-cli-<os>-<tag>.zip` [[.github/workflows/ci.yml:95-118]]().
*   **Draft Publication**: The `softprops/action-gh-release` action creates a GitHub Release marked as a **Draft**. If the tag contains the string `alpha`, the release is automatically marked as a **Pre-release** [[.github/workflows/ci.yml:120-131]]().

**Sources:** [[.github/workflows/ci.yml:95-131]]()

### Versioning
The version of the project is tracked in a top-level `VERSION` file, which currently defines the version as `0.0.2` [[VERSION:1-1]](). This file serves as the single source of truth for the project versioning, though the CI pipeline dynamically uses the git tag (`GITHUB_REF_NAME`) for naming release artifacts [[.github/workflows/ci.yml:108-116]]().

**Sources:** [[VERSION:1-1]](), [[.github/workflows/ci.yml:108-116]]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/ghidrasql_agent.md](prompts/ghidrasql_agent.md)
- [src/cli/main.cpp](src/cli/main.cpp)
- [src/lib/include/ghidrasql/source.hpp](src/lib/include/ghidrasql/source.hpp)
- [src/lib/src/entities_detail.cpp](src/lib/src/entities_detail.cpp)
- [src/lib/src/entities_tables.cpp](src/lib/src/entities_tables.cpp)
- [src/lib/src/source_libghidra.cpp](src/lib/src/source_libghidra.cpp)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout GhidraSQL. It serves as a technical reference for onboarding engineers to understand the mapping between reverse engineering concepts and the GhidraSQL implementation.

## Core Concepts

### EA (Effective Address)
In GhidraSQL, an **EA** (or `address`) is a 64-bit integer representing a location in the program's virtual memory space. It is the primary key for most tables (e.g., `funcs`, `instructions`, `symbols`).
*   **Implementation**: Represented as `std::int64_t` in C++ models to maintain compatibility with SQLite's signed 64-bit integers.
*   **Sources**: [src/lib/include/ghidrasql/source.hpp:45-45](), [src/lib/include/ghidrasql/source.hpp:150-150]()

### Source
The `Source` is an abstract base class that defines the data-retrieval interface for GhidraSQL. It decouples the SQL query engine from the specific Ghidra backend (e.g., a live Ghidra instance vs. a headless process).
*   **Key Function**: `read_functions`, `read_instructions`, etc.
*   **Implementation**: `ghidrasql::Source` in `source.hpp`.
*   **Sources**: [src/lib/include/ghidrasql/source.hpp:312-315]()

### Row Model
A set of POD (Plain Old Data) structures defined in the `ghidrasql::model` namespace. These structures act as the intermediate data transfer format between the `Source` and the Virtual Tables.
*   **Examples**: `FunctionRow`, `InstructionRow`, `XrefRow`.
*   **Sources**: [src/lib/include/ghidrasql/source.hpp:44-52](), [src/lib/include/ghidrasql/source.hpp:149-156]()

### Freshness Token
A `SourceFreshnessToken` is used to track the state of the underlying Ghidra database. If the token changes (e.g., due to a user renaming a function in the Ghidra UI), the `QueryEngine` invalidates its internal caches.
*   **Components**: `modification_number` (increments on changes) and `file_version`.
*   **Sources**: [src/lib/include/ghidrasql/source.hpp:298-303]()

## System Mapping: Natural Language to Code Entities

The following diagrams bridge the gap between high-level concepts and the specific classes or functions that implement them.

### Data Retrieval Pipeline
This diagram shows how a request for "Functions" moves from a SQL query to the underlying Ghidra RPC client.

```mermaid
graph TD
    subgraph "SQL Space"
        SQL["SELECT * FROM funcs"]
    end

    subgraph "Registry & Table Space"
        VT["CachedTableDef&lt;FunctionRow&gt;"]
        TR["TableRegistry::register_table"]
    end

    subgraph "Source Abstraction"
        SRC["ghidrasql::Source"]
        LGS["LibGhidraSource"]
    end

    subgraph "RPC Space"
        HC["libghidra::client::HttpClient"]
        RPC["ListFunctions"]
    end

    SQL --> VT
    VT --> TR
    TR --> SRC
    SRC --> LGS
    LGS --> HC
    HC --> RPC
```
**Sources**: [src/lib/src/entities_tables.cpp:158-165](), [src/lib/src/source_libghidra.cpp:30-35](), [src/lib/src/source_libghidra.cpp:80-96]()

### Entity Derivation Logic
This diagram illustrates how raw data from the `Source` is synthesized into complex entities like `callgraph_edges`.

```mermaid
graph LR
    subgraph "Raw Source Data"
        R1["read_call_edges()"]
        R2["read_functions()"]
    end

    subgraph "Synthesis Logic (entities_detail.cpp)"
        ED["derive_callgraph_edges"]
        FM["map_function"]
    end

    subgraph "Virtual Table"
        V1["callgraph_edges view"]
    end

    R1 --> ED
    R2 --> ED
    ED --> V1
    FM --> R2
```
**Sources**: [src/lib/src/entities_detail.cpp:75-136](), [src/lib/src/source_libghidra.cpp:98-112]()

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **VTab** | SQLite Virtual Table. GhidraSQL uses these to expose Ghidra data as tables. | [src/lib/src/entities_tables.cpp:32-37]() |
| **RowID** | A unique 64-bit identifier for a row in a virtual table. Often encoded from an EA. | [src/lib/src/entities_tables.cpp:42-44]() |
| **Slot** | A sub-identifier used when multiple rows exist for a single address (e.g., multiple comments at one EA). | [src/lib/src/entities_tables.cpp:39-41]() |
| **QueryScopeState** | A container for data that is cached only for the duration of a single SQL query (e.g., decompilation results). | [src/lib/src/entities_tables.cpp:124-144]() |
| **Headless Mode** | Running Ghidra without a GUI via `analyzeHeadless`. GhidraSQL manages this lifecycle. | [src/cli/main.cpp:58-58](), [src/cli/main.cpp:186-190]() |
| **LibGhidraHost** | The Ghidra extension (Java) that provides the HTTP RPC endpoint for GhidraSQL. | [src/cli/main.cpp:14-15]() |
| **XSQL** | The underlying library used by GhidraSQL to bridge C++ and SQLite virtual tables. | [src/lib/src/entities_tables.cpp:159-159]() |

## RowID Encoding Schemes

GhidraSQL uses specific bit-packing schemes to generate stable `RowID` values for SQLite.

### Address-Slot Encoding
Used for tables where an address can have multiple entries (like `comments` or `decomp_tokens`).
*   **Formula**: `address * 0x10 + slot`
*   **Function**: `encode_address_slot_rowid`
*   **Sources**: [src/lib/src/entities_tables.cpp:42-44]()

### Address-RowID Encoding
Used for general tables to ensure the RowID is derived directly from the Effective Address.
*   **Formula**: `address * 0x1000 + slot`
*   **Function**: `encode_address_rowid`
*   **Sources**: [src/lib/src/entities_tables.cpp:55-57]()

## Data Flow: Write-Back Operations

When an `UPDATE` statement is executed against a virtual table (e.g., `UPDATE funcs SET name = 'new_name' WHERE address = 0x401000`), the following flow occurs:

1.  **SQLite** calls the `xUpdate` method of the virtual table.
2.  **Table Registry** identifies the target `Source`.
3.  **Source Implementation** (e.g., `LibGhidraSource`) translates the update into an RPC call.
4.  **LibGhidraHost** (Java) performs the actual modification in the Ghidra database.
5.  **Freshness Token** is incremented by Ghidra, signaling GhidraSQL to invalidate caches.

**Sources**: [src/lib/src/entities_tables.cpp:32-37](), [src/lib/src/source_libghidra.cpp:51-55](), [prompts/ghidrasql_agent.md:185-200]()