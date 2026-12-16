<!-- source: DeepWiki mcp.deepwiki.com · repo LSPosed/dexsql-release · page 2 Using DexSQL · fetched 2026-11-16 -->

# Using DexSQL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/install-dexsql/SKILL.md](skills/install-dexsql/SKILL.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the interfaces exposed by the `dexsql` binary, including its command-line query execution engine and its Model Context Protocol (MCP) server integration. DexSQL allows direct querying of Android APK and DEX binaries using standard SQL semantics without requiring a full JVM environment or heavy GUI decompilers.

For detailed technical references, refer to the child pages:
- [CLI and SQL Query Model](#2.1)
- [MCP Server Integration](#2.2)
- [install-dexsql Skill](#2.3)

Sources: [README.md:7-12](), [README.md:30-47]()

---

## CLI and SQL Query Model

The `dexsql` binary features a command-line interface via `dexsql query` that allows direct evaluation of SQL queries against Android binaries. Inputs are parsed using parameters such `--input`, `--sql`, and `--interactive`. The underlying database schema exposes relational views over Android DEX structures, including `classes`, `methods`, `strings`, `method_strings`, and `calls`.

```mermaid
graph TD
    UserCLI["dexsql query --input --sql"] --> QueryEngine["Query Engine"]
    QueryEngine --> ClassesTable["classes"]
    QueryEngine --> MethodsTable["methods"]
    QueryEngine --> StringsTable["strings"]
    QueryEngine --> CallsTable["calls"]
    QueryEngine --> SmaliOutput["Smali Output Generation"]

    subgraph "Code Entity Space"
        ClassesTable
        MethodsTable
        StringsTable
        CallsTable
    end

    subgraph "Natural Language Space"
        UserCLI
        QueryEngine
        SmaliOutput
    end
```

For comprehensive documentation on table schemas, query syntax, interactive modes, and Smali code generation, see [CLI and SQL Query Model](#2.1).

Sources: [README.md:13-18]()

---

## MCP Server Integration

DexSQL acts as an MCP server when invoked via `dexsql mcp`, communicating over standard input/output (`stdio`). It can be configured in AI clients using an `mcpServers` JSON block or Codex TOML configuration files. The server exposes tools such as `open_dataset`, `query`, and `decode`. It is distributed via universal bundles (`.mcpb`) and registered under the official MCP registry identifier `org.lsposed/dexsql`.

```mermaid
graph LR
    AIClient["AI Client"] -->|stdio MCP| ServerBinary["dexsql mcp"]
    ServerBinary --> ToolOpen["open_dataset"]
    ServerBinary --> ToolQuery["query"]
    ServerBinary --> ToolDecode["decode"]

    subgraph "Code Entity Space"
        ServerBinary
        ToolOpen
        ToolQuery
        ToolDecode
    end

    subgraph "Natural Language Space"
        AIClient
    end
```

For configuration schemas, transport details, and tool specifications, see [MCP Server Integration](#2.2).

Sources: [README.md:30-68]()

---

## install-dexsql Skill

The `install-dexsql` skill automates binary acquisition, cryptographic verification (SHA-256), client configuration, and connectivity validation for AI agents. Defined via metadata in `skills/install-dexsql/SKILL.md`, it detects the host architecture, fetches prebuilt executables from releases, verifies digests, registers absolute paths in client configurations, and tests the MCP handshake (`tools/list`).

```mermaid
graph TD
    Agent["AI Agent Skill"] --> Detect["Detect OS and Architecture"]
    Detect --> Download["Download Release Binary"]
    Download --> Verify["Verify SHA-256 Checksum"]
    Verify --> Configure["Configure Client JSON/TOML"]
    Configure --> Validate["Validate tools/list Handshake"]

    subgraph "Code Entity Space"
        Detect
        Download
        Verify
        Configure
        Validate
    end
```

For step-by-step installation mechanics, error handling, and client configuration paths, see [install-dexsql Skill](#2.3).

Sources: [skills/install-dexsql/SKILL.md:1-128]()

---

