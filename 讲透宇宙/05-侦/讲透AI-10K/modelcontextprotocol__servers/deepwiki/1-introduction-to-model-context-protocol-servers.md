<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/servers · page 1 Introduction to Model Context Protocol Servers · fetched 2026-11-19 -->

# Introduction to Model Context Protocol Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.npmrc](.npmrc)
- [ADDITIONAL.md](ADDITIONAL.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)

</details>



## Purpose and Scope

This document provides an overview of the `modelcontextprotocol/servers` repository, which serves as a collection of **reference implementations** for the Model Context Protocol (MCP). This page introduces the repository's purpose, explains the distinction between reference servers and production servers, and contextualizes how these implementations fit into the broader MCP ecosystem.

For detailed information about the MCP protocol architecture and primitives, see [MCP Protocol and Architecture](#1.1). For specifics on individual reference servers, see [Reference Servers Overview](#2). For guidance on contributing to this repository, see [Development and Contribution](#3).

## Repository Overview

The `modelcontextprotocol/servers` repository maintains a small, curated set of reference server implementations that demonstrate MCP features and SDK usage patterns. These servers are **educational examples** designed to help developers understand how to build their own MCP servers, not production-ready solutions meant for direct deployment [README.md:8-11](), [SECURITY.md:7-9]().

### Code Entity to System Mapping

The following diagram maps high-level repository concepts to specific code entities and file structures.

```mermaid
graph TB
    subgraph "Natural Language Space"
        TS_Servers["TypeScript Reference Servers"]
        PY_Servers["Python Reference Servers"]
        Monorepo["Monorepo Management"]
    end

    subgraph "Code Entity Space"
        subgraph "src/ (Source Root)"
            Everything["@modelcontextprotocol/server-everything<br/>(src/everything/package.json)"]
            Filesystem["@modelcontextprotocol/server-filesystem<br/>(src/filesystem/package.json)"]
            Memory["@modelcontextprotocol/server-memory<br/>(src/memory/package.json)"]
            SeqThink["@modelcontextprotocol/server-sequentialthinking<br/>(src/sequentialthinking/package.json)"]
            Git["mcp-server-git<br/>(src/git/)"]
            Fetch["mcp-server-fetch<br/>(src/fetch/)"]
            Time["mcp-server-time<br/>(src/time/)"]
        end

        subgraph "Root Configuration"
            RootPkg["package.json<br/>(workspaces: ['src/*'])"]
            Lockfile["package-lock.json"]
        end
    end

    TS_Servers --- Everything
    TS_Servers --- Filesystem
    TS_Servers --- Memory
    TS_Servers --- SeqThink
    PY_Servers --- Git
    PY_Servers --- Fetch
    PY_Servers --- Time
    Monorepo --- RootPkg
    Monorepo --- Lockfile
```
Sources: [README.md:29-35](), [README.md:29-35]()

**Repository Contents Summary**

| Component | Location | Purpose |
|-----------|----------|---------|
| **Active TypeScript Servers** | `src/everything/`, `src/filesystem/`, `src/memory/`, `src/sequentialthinking/` | Reference implementations using TypeScript SDK [README.md:29-34]() |
| **Active Python Servers** | `src/git/`, `src/fetch/`, `src/time/` | Reference implementations using Python SDK [README.md:30-35]() |
| **Documentation** | `README.md`, `CONTRIBUTING.md`, `SECURITY.md` | Repository documentation and policies |
| **Development Infrastructure** | `package.json`, `.github/` | CI/CD and monorepo workspace configuration |

## Reference Implementations vs Production Servers

A critical distinction exists between the **reference servers** maintained in this repository and **production servers** that should be published to the [MCP Server Registry](https://registry.modelcontextprotocol.io/).

### Reference Server Characteristics

Reference servers in this repository are:

- **Educational tools** that demonstrate MCP SDK usage patterns [README.md:9-11](), [SECURITY.md:7-9]()
- **Protocol showcases** illustrating how to implement Tools, Resources, Prompts, and Roots [CONTRIBUTING.md:18-18]()
- **Simplified implementations** meant to inspire the community rather than provide highly opinionated features [CONTRIBUTING.md:20-22]()
- **Maintained by the MCP steering group** as part of the official MCP project [README.md:6-7]()

### Contribution Policy

The repository has a selective contribution policy that reinforces its role as a reference collection:

**Accepted Contributions:**
- **Bug fixes**: Resolving issues in existing reference servers [CONTRIBUTING.md:16-16]()
- **Usability improvements**: Enhancing ergonomics for humans and agents [CONTRIBUTING.md:17-17]()
- **Feature demonstrations**: Enhancements that illustrate protocol features like Resources, Prompts, or Roots [CONTRIBUTING.md:18-18]()

**Rejected Contributions:**
- **New server implementations**: These should be published to the Registry instead [CONTRIBUTING.md:23-24](), [.github/pull_request_template.md:7-9]()
- **Server listings in README**: The README no longer lists third-party servers [CONTRIBUTING.md:8-11]()

Sources: [CONTRIBUTING.md:1-24](), [.github/pull_request_template.md:1-44]()

## The MCP Ecosystem

The reference servers exist within a broader ecosystem of MCP components, including SDKs, clients, and the Registry.

### Ecosystem Integration

The following diagram illustrates how the code entities in this repository interact with the broader protocol ecosystem via standard transports.

```mermaid
graph LR
    subgraph "MCP Client Space"
        Claude["Claude Desktop"]
        Config["mcpServers Configuration"]
    end

    subgraph "Transport Layer"
        STDIO["stdio"]
        SSE["sse"]
        HTTP["streamableHttp"]
    end

    subgraph "Reference Server Code"
        EveryMain["@modelcontextprotocol/server-everything"]
        FSMain["@modelcontextprotocol/server-filesystem"]
        GitPkg["mcp-server-git"]
        TimePkg["mcp-server-time"]
    end

    Config -.->|"Spawns `npx @modelcontextprotocol/server-everything`"| EveryMain
    Config -.->|"Spawns `npx @modelcontextprotocol/server-filesystem`"| FSMain
    Config -.->|"Spawns `uvx mcp-server-git`"| GitPkg
    Config -.->|"Spawns `uvx mcp-server-time`"| TimePkg

    EveryMain --- STDIO
    EveryMain --- SSE
    EveryMain --- HTTP
    FSMain --- STDIO
    GitPkg --- STDIO
    TimePkg --- STDIO
```
Sources: [README.md:58-130]()

### SDK Support

The repository demonstrates usage of the official TypeScript and Python SDKs, but MCP supports a wide range of programming languages [README.md:12-23]():

| Language | SDK Reference / Dependency |
|----------|---------------|
| **TypeScript** | `@modelcontextprotocol/sdk` |
| **Python** | `python-mcp-sdk` |
| **Others** | C#, Go, Java, Kotlin, PHP, Ruby, Rust, Swift |

### Reference Servers as Educational Resources

The active reference servers serve specific educational purposes:

**Educational/Protocol Demonstration Servers:**
- **Everything** (`src/everything/`) - Comprehensive demonstration of all MCP protocol features including stdio, SSE, and streamableHttp transports [README.md:29-29]().
- **Sequential Thinking** (`src/sequentialthinking/`) - Demonstrates dynamic problem-solving through thought sequences [README.md:34-34]().

**Practical Utility Servers:**
- **Filesystem** (`src/filesystem/`) - Secure file operations with configurable access controls [README.md:31-31]().
- **Git** (`src/git/`) - Tools to read, search, and manipulate Git repositories [README.md:32-32]().
- **Fetch** (`src/fetch/`) - Web content fetching and conversion for LLM usage [README.md:30-30]().
- **Memory** (`src/memory/`) - Knowledge graph-based persistent memory system [README.md:33-33]().
- **Time** (`src/time/`) - Time and timezone conversion capabilities [README.md:35-35]().

Sources: [README.md:29-35]()

### Archived Servers

Previously maintained reference servers (e.g., AWS KB Retrieval, Brave Search, GitHub, GitLab, PostgreSQL, Slack, SQLite) have been moved to the [`servers-archived`](https://github.com/modelcontextprotocol/servers-archived) repository. These are no longer actively maintained here as many have been replaced by official or community-maintained versions [README.md:37-53]().

## Repository Structure and Organization

The repository is managed as a monorepo using npm workspaces for TypeScript projects.

### TypeScript Monorepo Structure

The root `package.json` defines the `workspaces` that include all sub-projects in `src/*`.

- **Build Orchestration**: Root scripts allow building all workspaces simultaneously using `npm run build --workspaces`.
- **Dependency Management**: Shared overrides for packages like `hono` and `qs` are managed at the root to ensure consistency across reference servers.

For detailed information on the build systems and development workflows, see [Repository Structure and Package Management](#1.2).

## Next Steps

This introduction provides context for understanding the reference servers. To dive deeper:

- **Understand MCP fundamentals**: See [MCP Protocol and Architecture](#1.1)
- **Explore repository organization**: See [Repository Structure and Package Management](#1.2)
- **Learn about specific servers**: See [Reference Servers Overview](#2)
- **Contribute to the repository**: See [Contribution Guidelines and Review Process](#3.1)

---

