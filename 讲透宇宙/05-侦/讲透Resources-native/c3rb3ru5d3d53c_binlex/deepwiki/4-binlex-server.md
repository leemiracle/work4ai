<!-- source: DeepWiki mcp.deepwiki.com · repo c3rb3ru5d3d53c/binlex · page 4 Binlex Server · fetched 2026-11-16 -->

# Binlex Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compose.remote.yml](compose.remote.yml)
- [compose.yml](compose.yml)
- [crates/binlex_tools/binlex-web/src/includes/web_test.inc.rs](crates/binlex_tools/binlex-web/src/includes/web_test.inc.rs)
- [docker/binlex-mcp.Dockerfile](docker/binlex-mcp.Dockerfile)
- [docker/binlex-python.Dockerfile](docker/binlex-python.Dockerfile)
- [docker/binlex-server.Dockerfile](docker/binlex-server.Dockerfile)
- [docker/binlex-web.Dockerfile](docker/binlex-web.Dockerfile)
- [src/server/analyze.rs](src/server/analyze.rs)
- [xtask/Cargo.toml](xtask/Cargo.toml)

</details>



The Binlex Server ecosystem provides a scalable infrastructure for storing, indexing, and querying binary genetic traits and vector embeddings. It moves beyond simple CLI extraction to provide a persistent search engine for code similarity, featuring a web-based interface, an extensible processor framework, and integration with Large Language Models (LLMs) via the Model Context Protocol (MCP).

For details on how to deploy these components, see [Server Setup](#4.1).

## Architecture Overview

The server architecture is composed of three primary services coordinated via Docker Compose: `binlex-server` (the backend processing engine), `binlex-web` (the frontend and relational store), and `binlex-mcp` (the LLM integration layer).

```mermaid
graph TD
    subgraph "Binlex Server Ecosystem"
        WEB["binlex-web"] -- "REST API" --> SRV["binlex-server"]
        MCP["binlex-mcp"] -- "REST API" --> SRV
        
        subgraph "binlex-server [Rust]"
            PROC["Processor Framework"]
            EMB["LLVM Embedding Engine"]
        end

        subgraph "binlex-web [Rust/SQL]"
            LDB[("LocalDB (SQLite)")]
            VDB[("LanceDB (Vectors)")]
        end
    end

    USER["Web Browser"] --> WEB
    LLM["LLM (via Claude/etc)"] --> MCP
```

Sources:
- [compose.yml:1-52]()
- [docker/binlex-server.Dockerfile:1-82]()
- [docker/binlex-web.Dockerfile:1-70]()

## Core Services

### binlex-server
The core backend service responsible for heavy lifting: disassembly, control flow graph (CFG) construction, and trait extraction. It hosts the **Processor Framework**, allowing plugins to intercept analysis events (e.g., `instruction`, `block`, `function`) to generate metadata or embeddings.

*   **Listen Port:** 5000 (default) [docker/binlex-server.Dockerfile:75-75]()
*   **Key Responsibility:** Executing `AnalyzeRequest` payloads to produce `AnalyzeResponse` containing CFGs and vectors [src/server/analyze.rs:16-19]().
*   **Embedding Support:** Primarily utilizes LLVM-based embeddings for instruction and block similarity [src/server/analyze.rs:162-171]().

### binlex-web
The user-facing search portal and data persistence layer. It manages the long-term storage of analyzed samples and provides a "Query Assistant" interface for searching the vector space.

*   **Listen Port:** 8000 (default) [docker/binlex-web.Dockerfile:61-61]()
*   **Databases:** Combines **LanceDB** for high-performance vector similarity search and **SQLite** (LocalDB) for relational metadata like tags and comments [crates/binlex_tools/binlex-web/src/includes/web_test.inc.rs:47-54]().
*   **Corpus Management:** Organizes data into logical groups like `goodware`, `malware`, or custom project sets [docker/binlex-web.Dockerfile:69-69]().

### binlex-mcp
An implementation of the **Model Context Protocol**, allowing AI agents (like Claude Desktop) to interact with the Binlex ecosystem. It provides "skills" that let an LLM request binary analysis, search for similar functions, or explain code traits directly.

*   **Listen Port:** 3000 (default) [docker/binlex-mcp.Dockerfile:158-158]()
*   **Skills:** Located in `/opt/binlex-mcp/skills`, these define the tools available to the LLM [docker/binlex-mcp.Dockerfile:154-154]().

## Data Analysis Flow

The following diagram bridges the **Natural Language Space** (User/LLM requests) to the **Code Entity Space** (the internal Rust structures and routes).

```mermaid
sequenceDiagram
    participant U as User / LLM
    participant W as binlex-web
    participant S as binlex-server
    participant A as analyze::execute

    U->>W: Upload Sample / Search Query
    W->>S: POST /analyze (AnalyzeRequest)
    S->>A: execute(&Configuration, AnalyzeRequest)
    Note over A: Magic::new(&data)
    A->>A: analyze_pe / analyze_elf
    Note over A: Graph::new(Architecture, Configuration)
    A-->>S: AnalyzeResponse (CFG + Vectors)
    S-->>W: JSON Payload
    W->>W: LocalIndex::graph (LanceDB)
```

Sources:
- [src/server/analyze.rs:16-85]()
- [crates/binlex_tools/binlex-web/src/includes/web_test.inc.rs:23-37]()

## Component Relationship

The server components interact through a strictly defined set of Rust traits and DTOs (Data Transfer Objects).

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Backend Engine** | `binlex-server` | Hosts the `analyze::execute` logic [src/server/analyze.rs:16-19]() |
| **Vector Storage** | `LocalIndex` | Manages LanceDB collections for `Instruction`, `Block`, and `Function` [crates/binlex_tools/binlex-web/src/includes/web_test.inc.rs:19-37]() |
| **Relational Store** | `LocalDB` | Stores non-vector data like `Attributes` and `Collection` types [crates/binlex_tools/binlex-web/src/includes/web_test.inc.rs:51-54]() |
| **Processor API** | `Processor` | Trait for extending analysis (e.g., `binlex-processor-llvm`) [docker/binlex-server.Dockerfile:33-44]() |

## Detailed Subsystems

*   **[Vector Database](#4.2)**: Deep dive into how `LanceDB` handles high-dimensional embeddings and how the `LocalDB` (SQLite) tracks sample metadata and user annotations.
*   **[Processor Framework](#4.3)**: Details on the `Processor` and `GraphProcessor` traits, lifecycle hooks, and how to deploy custom analysis plugins in the `binlex-server` container.

Sources:
- [src/server/analyze.rs:173-208]()
- [docker/binlex-server.Dockerfile:76-81]()
- [compose.yml:1-52]()

---

