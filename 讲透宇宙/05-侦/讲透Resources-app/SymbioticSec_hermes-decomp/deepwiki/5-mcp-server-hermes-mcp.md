<!-- source: DeepWiki mcp.deepwiki.com · repo SymbioticSec/hermes-decomp · page 5 MCP Server: hermes-mcp · fetched 2026-11-16 -->

# MCP Server: hermes-mcp

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp-mcp/Cargo.toml](crates/hbc-decomp-mcp/Cargo.toml)
- [crates/hbc-decomp-mcp/src/server/mod.rs](crates/hbc-decomp-mcp/src/server/mod.rs)
- [crates/hbc-decomp/Cargo.toml](crates/hbc-decomp/Cargo.toml)
- [docs/MCP.md](docs/MCP.md)

</details>



The `hermes-mcp` crate provides a Model Context Protocol (MCP) server implementation that exposes the Hermes decompiler's capabilities to AI assistants such as Claude, Cursor, and ChatGPT. By providing a structured interface for loading bytecode files, performing cross-reference searches, and generating high-level JavaScript, it enables AI agents to perform deep reverse engineering tasks on React Native applications.

The server is built on top of the `rmcp` framework and wraps the core `hbc-decomp` library [crates/hbc-decomp-mcp/Cargo.toml:14-15]().

## System Architecture Overview

The server operates by managing a session state that tracks a `LoadedFile`. It utilizes a composition pattern where different tool groups (analysis vs. write-path) are merged into a single `ToolRouter` [crates/hbc-decomp-mcp/src/server/mod.rs:1-7]().

### Connection and Transport
The server supports two primary transport mechanisms:
*   **Stdio**: The default mode for local integration with desktop AI clients [docs/MCP.md:30-30]().
*   **HTTP**: A streamable HTTP server (Axum-based) where each connection receives an isolated session [docs/MCP.md:31-39]().

### Session State
State is managed via the `HermesService` struct, which uses a `Mutex` to synchronize access to the currently loaded bytecode file [crates/hbc-decomp-mcp/src/server/mod.rs:28-31]().

```mermaid
graph TD
    subgraph "Natural Language Space (AI Assistant)"
        A["AI Prompt: 'Decompile the entry point'"]
    end

    subgraph "Code Entity Space (hermes-mcp)"
        B["rmcp::ServerHandler"]
        C["HermesService"]
        D["ToolRouter"]
        E["LoadedFile"]
        F["hbc_decomp::PipelineContext"]
    end

    A -->|MCP Request| B
    B --> C
    C --> D
    D -->|Tool Execution| E
    E -->|Lazy Init| F
    F -->|Result| A
```
Sources: [crates/hbc-decomp-mcp/src/server/mod.rs:20-39](), [docs/MCP.md:43-65]()

## Build and Configuration

The MCP server is a standalone binary within the workspace.

### Compilation
To build the server binary:
```bash
cargo build --release -p hbc-decomp-mcp
```
The resulting binary is located at `target/release/hermes-mcp` [docs/MCP.md:9-11]().

### Configuration (Stdio)
For AI clients like Claude Desktop, the server is configured in the `mcpServers` section of the client configuration file [docs/MCP.md:13-25]().

| Transport | Command / Configuration |
| :--- | :--- |
| **Stdio** | `hermes-mcp` |
| **HTTP (Default)** | `hermes-mcp --transport http` (127.0.0.1:8744) |
| **HTTP (Custom)** | `hermes-mcp --transport http --host 0.0.0.0 --port 9000` |

Sources: [docs/MCP.md:27-37](), [crates/hbc-decomp-mcp/Cargo.toml:9-11]()

## Core Capabilities

The server exposes a wide array of tools categorized into analysis, structural inspection, and bytecode modification.

### Tool Categories
1.  **File Management**: Tools like `load_file` and `file_info` initialize the session and provide metadata about the HBC version and header [docs/MCP.md:45-46]().
2.  **Decompilation**: Ranging from `decompile_function` (fast) to `decompile_module` (full quality with IPA and ESM reconstruction) [docs/MCP.md:47-50]().
3.  **Structural Analysis**: Tools for inspecting the `callgraph`, `xref_search`, and `list_modules` to understand the bundle architecture [docs/MCP.md:53-57]().
4.  **Low-level Inspection**: Access to raw `disassemble` output, `get_ir_json`, and internal tables via `dump_table` [docs/MCP.md:51-63]().

### Lazy Initialization and Caching
The server employs lazy initialization for the `PipelineContext`. The full analysis pipeline is only triggered when a tool requiring high-level IR (like `decompile_function_full`) is invoked [crates/hbc-decomp-mcp/src/server/mod.rs:71-87](). To improve performance across restarts, it utilizes `.hdcache` files to store analysis results on disk [crates/hbc-decomp-mcp/src/server/mod.rs:75-82]().

```mermaid
sequenceDiagram
    participant AI as AI Assistant
    participant S as HermesService
    participant L as LoadedFile
    participant P as PipelineContext

    AI->>S: load_file(path)
    S->>L: Initialize (No Pipeline)
    L-->>AI: Success
    AI->>S: decompile_function_full(id)
    S->>L: ensure_pipeline()
    L->>P: build_cached(bytecode, .hdcache)
    P-->>L: Context Ready
    L->>AI: JavaScript Output
```
Sources: [crates/hbc-decomp-mcp/src/server/mod.rs:41-87](), [docs/MCP.md:45-48]()

## Detailed Documentation

For deeper technical details on the server's internal mechanics and a full reference of available tools, see the following child pages:

*   **[MCP Server Architecture and Session Management](#5.1)**: Details the `HermesService` implementation, `Mutex` concurrency, and the lazy pipeline lifecycle.
*   **[MCP Tools Reference](#5.2)**: A complete list of all tools, their parameters, and their specific roles in the reverse engineering workflow.

---

