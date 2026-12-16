<!-- source: DeepWiki mcp.deepwiki.com · repo bl4ckr0ss3/knife · page 5 Front Ends · fetched 2026-11-16 -->

# Front Ends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/main.rs](src/main.rs)
- [src/mcp.rs](src/mcp.rs)
- [src/tui/mod.rs](src/tui/mod.rs)

</details>



This page provides a high-level overview of the three primary interfaces available for interacting with the `knife` analysis engine: the Command-Line Interface (CLI), the Terminal Workstation (TUI), and the Model Context Protocol (MCP) server. Each front end offers a distinct way to access and utilize the powerful analysis capabilities of `knife`, catering to different user needs and integration scenarios.

For detailed information on each front end, please refer to their respective child pages.

## Command-Line Interface (CLI)

The Command-Line Interface (`knife`) is the most direct way to interact with the `knife` engine. It provides a rich set of subcommands for performing various analyses and operations on binary files. Users can specify global flags to control output format (e.g., `--json`), specify an annotation database (`--db`), or provide a PDB file for symbol resolution (`--pdb`). The CLI is designed for scripting, quick lookups, and integrating `knife` into automated workflows.

For details, see [Command-Line Interface](#5.1).

```mermaid
graph TD
    A[User/Script] -->|Invokes `knife` command| B(src/main.rs::Cli)
    B --> C{Global Flags?}
    C -- "--json" --> D[JSON Output]
    C -- "--db PATH" --> E[Load Annotation DB]
    C -- "--pdb PATH" --> F[Load PDB Symbols]
    B --> G{Subcommand?}
    G -- "info" --> H[Triage Report]
    G -- "dis" --> I[Disassembly]
    G -- "pseudo" --> J[Pseudocode]
    G -- "name" --> K[Annotate Address]
    G -- "tui" --> L[Launch TUI]
    H,I,J,K --> M[Analysis Engine]
    M --> N[Output Results]
    D,N --> O[Terminal/Pipe]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#cfc,stroke:#333,stroke-width:2px
    style E fill:#cfc,stroke:#333,stroke-width:2px
    style F fill:#cfc,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#cfc,stroke:#333,stroke-width:2px
    style I fill:#cfc,stroke:#333,stroke-width:2px
    style J fill:#cfc,stroke:#333,stroke-width:2px
    style K fill:#cfc,stroke:#333,stroke-width:2px
    style L fill:#cfc,stroke:#333,stroke-width:2px
    style M fill:#ffc,stroke:#333,stroke-width:2px
    style N fill:#cfc,stroke:#333,stroke-width:2px
    style O fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [src/main.rs:21-44](), [src/main.rs:46-206]()

## Terminal Workstation (TUI)

The Terminal User Interface (TUI) provides an interactive, full-screen workstation experience within the terminal. It is built using `ratatui` and offers a dynamic environment for exploring binary files, navigating code, and applying annotations. The TUI features multiple panes for functions, listings, cross-references, and more, allowing users to fluidly switch between different views and analysis results. It supports an event loop for user input and can run background analysis threads for a responsive experience.

For details, see [Terminal Workstation (TUI)](#5.2).

```mermaid
graph TD
    A[User Input] --> B(ratatui::crossterm::event)
    B --> C(src/tui/mod.rs::App)
    C --> D{Event Loop}
    D -- "Key/Mouse Event" --> E[Command Dispatch]
    E --> F[Navigation/Filtering]
    E --> G[Annotation/Edit]
    F,G --> H[Analysis Engine]
    H --> I[Session State (db::Db)]
    I --> J[Background Analysis Threads]
    J --> K[Updated Analysis Results]
    K --> L(src/tui/render.rs)
    L --> M[Terminal Display]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#cfc,stroke:#333,stroke-width:2px
    style F fill:#cfc,stroke:#333,stroke-width:2px
    style G fill:#cfc,stroke:#333,stroke-width:2px
    style H fill:#ffc,stroke:#333,stroke-width:2px
    style I fill:#ffc,stroke:#333,stroke-width:2px
    style J fill:#ffc,stroke:#333,stroke-width:2px
    style K fill:#cfc,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [src/tui/mod.rs:156-159](), [src/tui/mod.rs:165-169]()

## MCP Server and Tool Catalog

The Model Context Protocol (MCP) server (`knife mcp`) provides a JSON-RPC 2.0 interface over standard I/O (stdio). This allows external agents or clients to programmatically interact with the `knife` analysis engine. The server maintains a session cache for the currently analyzed binary, enabling efficient repeated calls without re-analyzing the entire file. It also includes a shared tool catalog (`src/tools.rs`) that defines the available analysis operations, categorized as read-only or write operations. The MCP server is designed for integration into larger systems, such as automated analysis platforms or custom reverse engineering tools.

For details, see [MCP Server and Tool Catalog](#5.3).

```mermaid
graph TD
    A[MCP Client (e.g., ARGUS)] -->|JSON-RPC 2.0 over stdio| B(src/mcp.rs::run)
    B --> C{Request Parsing}
    C --> D{Method Dispatch}
    D -- "initialize" --> E[Handshake/Protocol Info]
    D -- "tools/list" --> F[Tool Catalog (src/tools.rs)]
    D -- "tools/call" --> G{Tool Execution}
    G --> H[Session Cache (src/mcp.rs::Server::cache)]
    H --> I[Analysis Engine]
    I --> J[Annotation DB (db::Db)]
    J --> K[Updated Session State]
    G --> L[JSON-RPC Response]
    L --> M[MCP Client]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#cfc,stroke:#333,stroke-width:2px
    style F fill:#cfc,stroke:#333,stroke-width:2px
    style G fill:#cfc,stroke:#333,stroke-width:2px
    style H fill:#ffc,stroke:#333,stroke-width:2px
    style I fill:#ffc,stroke:#333,stroke-width:2px
    style J fill:#ffc,stroke:#333,stroke-width:2px
    style K fill:#cfc,stroke:#333,stroke-width:2px
    style L fill:#cfc,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [src/mcp.rs:1-14](), [src/mcp.rs:84-100]()

---

