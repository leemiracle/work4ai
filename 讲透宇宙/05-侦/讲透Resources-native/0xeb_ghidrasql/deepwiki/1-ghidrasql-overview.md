<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/ghidrasql · page 1 GhidraSQL Overview · fetched 2026-11-16 -->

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

