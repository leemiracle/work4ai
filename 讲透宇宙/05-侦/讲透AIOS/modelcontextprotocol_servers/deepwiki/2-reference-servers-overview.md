<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/servers · page 2 Reference Servers Overview · fetched 2026-11-16 -->

# Reference Servers Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [ADDITIONAL.md](ADDITIONAL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [src/everything/README.md](src/everything/README.md)
- [src/fetch/README.md](src/fetch/README.md)
- [src/filesystem/README.md](src/filesystem/README.md)
- [src/git/README.md](src/git/README.md)
- [src/memory/README.md](src/memory/README.md)
- [src/sequentialthinking/README.md](src/sequentialthinking/README.md)
- [src/time/README.md](src/time/README.md)

</details>



This document provides a comprehensive overview of the seven reference server implementations maintained in the `modelcontextprotocol/servers` repository. These servers serve as canonical demonstrations of MCP protocol features, showcasing how the protocol can be implemented across different use cases and programming languages.

## Purpose and Scope

Reference servers in this repository are **maintained by the MCP steering group** and serve as educational implementations that demonstrate protocol features. They are not intended to be comprehensive production systems, but rather focused examples that illustrate specific capabilities of the Model Context Protocol [README.md:8-11](). The repository maintains a deliberately small set of seven servers to prevent sprawl, with all other server implementations directed to the [MCP Registry](https://registry.modelcontextprotocol.io/) [README.md:5-6]().

**Sources**: [README.md:1-11](), [README.md:25-36](), [CONTRIBUTING.md:13-25]()

## Reference Server Catalog

The repository contains seven active reference servers spanning different domains and implementation languages:

| Server | Language | Package Name | Primary Purpose |
|--------|----------|--------------|-----------------|
| **Everything** | TypeScript | `@modelcontextprotocol/server-everything` | Comprehensive protocol feature demonstration [README.md:29]() |
| **Filesystem** | TypeScript | `@modelcontextprotocol/server-filesystem` | Secure file operations with Roots protocol [README.md:31]() |
| **Memory** | TypeScript | `@modelcontextprotocol/server-memory` | Knowledge graph-based persistent memory [README.md:33]() |
| **Sequential Thinking** | TypeScript | `@modelcontextprotocol/server-sequential-thinking` | Iterative reasoning framework [README.md:34]() |
| **Fetch** | Python | `mcp-server-fetch` | Web content retrieval and Markdown conversion [README.md:30]() |
| **Git** | Python | `mcp-server-git` | Repository automation and search [README.md:32]() |
| **Time** | Python | `mcp-server-time` | Timezone and time conversion [README.md:35]() |

> **Note**: While many servers are TypeScript-based, `Fetch`, `Git`, and `Time` are implemented in Python [README.md:30-35]().

For detailed documentation on specific servers, see:
- [Everything Server](#2.1) — The comprehensive testing tool for client developers.
- [Filesystem Server](#2.2) — Secure file operations using the Roots protocol.
- [Git Server](#2.3) — Python-based repository automation.
- [Fetch Server](#2.4) — Web content retrieval with HTML-to-Markdown conversion.
- [Memory, Time, and Sequential Thinking Servers](#2.5) — Specialized utility servers for persistent knowledge, time conversion, and reflective reasoning.

**Sources**: [README.md:25-36]()

## Protocol Feature Coverage

The reference servers collectively demonstrate all major MCP protocol capabilities. The following diagram shows how protocol features are distributed across servers:

### MCP Protocol Feature Distribution Across Reference Servers

```mermaid
graph TB
    subgraph Protocol["MCP Protocol Features"]
        Tools["Tools<br/>(Callable Functions)"]
        Resources["Resources<br/>(Readable Data)"]
        Prompts["Prompts<br/>(Templated Instructions)"]
        Roots["Roots<br/>(Dynamic Access Control)"]
        Logging["Logging<br/>(Status Notifications)"]
        Sampling["Sampling<br/>(LLM Integration)"]
    end
    
    subgraph TypeScript["TypeScript Servers"]
        Everything["server-everything"]
        Filesystem["server-filesystem"]
        Memory["server-memory"]
        Sequential["server-sequential-thinking"]
    end
    
    subgraph Python["Python Servers"]
        Fetch["server-fetch"]
        Git["server-git"]
        Time["server-time"]
    end
    
    Tools --> Everything
    Tools --> Filesystem
    Tools --> Memory
    Tools --> Sequential
    Tools --> Fetch
    Tools --> Git
    Tools --> Time
    
    Resources --> Everything
    Resources --> Filesystem
    Resources --> Memory
    
    Prompts --> Everything
    Prompts --> Fetch
    
    Roots --> Everything
    Roots --> Filesystem
    Roots --> Git
    
    Logging --> Everything
    
    Sampling --> Everything
```

**Sources**: [README.md:25-36](), [CONTRIBUTING.md:15-18](), [src/filesystem/README.md:12-16]()

### Feature Implementation Matrix

| Feature | everything | filesystem | memory | sequential | fetch | git | time |
|---------|-----------|------------|--------|------------|-------|-----|------|
| **Tools** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| **Resources** | ✓ | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ |
| **Prompts** | ✓ | ✗ | ✗ | ✗ | ✓ | ✗ | ✗ |
| **Roots** | ✓ | ✓ | ✗ | ✗ | ✗ | ✓ | ✗ |
| **Logging** | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ |
| **Sampling** | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ |

The **everything** server is unique in implementing all protocol features, serving as the comprehensive protocol reference [src/everything/README.md:10](). The **Roots** protocol is specifically highlighted in contributing guidelines as an underutilized feature needing better demonstration, which is why it appears in the filesystem and git servers [CONTRIBUTING.md:18]().

**Sources**: [CONTRIBUTING.md:18](), [src/everything/README.md:10-14](), [src/filesystem/README.md:12-16]()

## Implementation Architecture

Reference servers are built using official MCP SDKs. TypeScript servers typically use the `@modelcontextprotocol/sdk`, while Python servers leverage the `mcp` Python SDK [README.md:12-23]().

### Reference Server Implementation Stack

```mermaid
graph TB
    subgraph SDKs["MCP SDK Foundation"]
        TS_SDK["TypeScript SDK"]
        PY_SDK["Python SDK"]
    end
    
    subgraph TS_Servers["TypeScript Server Implementations"]
        TS_Everything["server-everything<br/>(Comprehensive Demo)"]
        TS_Filesystem["server-filesystem<br/>(File Operations)"]
        TS_Memory["server-memory<br/>(Knowledge Graph)"]
        TS_Sequential["server-sequential-thinking<br/>(Problem Solving)"]
    end
    
    subgraph PY_Servers["Python Server Implementations"]
        PY_Fetch["server-fetch<br/>(Web Scraping)"]
        PY_Git["server-git<br/>(Repo Management)"]
        PY_Time["server-time<br/>(Time Conversion)"]
    end
    
    subgraph Primitives["MCP Primitives"]
        Tool_Call["Tool Call<br/>(e.g., read_text_file, git_status)"]
        Resource_Read["Resource Read<br/>(e.g., knowledge-graph)"]
        Prompt_Get["Prompt Get<br/>(e.g., fetch prompt)"]
    end
    
    TS_SDK --> TS_Everything
    TS_SDK --> TS_Filesystem
    TS_SDK --> TS_Memory
    TS_SDK --> TS_Sequential
    
    PY_SDK --> PY_Fetch
    PY_SDK --> PY_Git
    PY_SDK --> PY_Time
    
    TS_Filesystem -.-> Tool_Call
    TS_Memory -.-> Resource_Read
    PY_Fetch -.-> Prompt_Get
```

**Sources**: [README.md:12-23](), [src/filesystem/README.md:71](), [src/memory/README.md:132](), [src/fetch/README.md:24](), [src/git/README.md:15]()

## Server Characteristics

### TypeScript Reference Servers
All TypeScript servers share common build patterns using `npm` and `typescript`. They are tested using `vitest` as mandated by the contribution guidelines [CONTRIBUTING.md:28]().

- **everything**: Implements `stdio`, `sse`, and `streamableHttp` transports [src/everything/README.md:118-136]().
- **filesystem**: Focuses on secure file access through `allowedDirectories` and the Roots protocol [src/filesystem/README.md:14-31]().
- **memory**: Manages `entities`, `relations`, and `observations` in a local knowledge graph stored in a JSONL file [src/memory/README.md:7-51]().
- **sequential-thinking**: Manages stateful reasoning sequences with support for `branching` and `revisions` [src/sequentialthinking/README.md:7-11]().

**Sources**: [CONTRIBUTING.md:28](), [src/everything/README.md:10](), [src/filesystem/README.md:1-12](), [src/memory/README.md:1-5]()

### Python Reference Servers
Python servers use the `uv` package manager for execution via `uvx` [README.md:65]().

- **fetch**: Provides tools for web content retrieval, ensuring `robots.txt` compliance via `protego` and converting HTML to markdown [src/fetch/README.md:5-12]().
- **git**: Integrates with local Git repositories to provide `git_status`, `git_diff`, and `git_commit` capabilities [src/git/README.md:7-11]().
- **time**: Provides current time retrieval and conversion using IANA timezone names [src/time/README.md:5]().

**Sources**: [README.md:65](), [src/fetch/README.md:1-12](), [src/git/README.md:1-11](), [src/time/README.md:1-5]()

## Archived Reference Servers

The following servers were previously part of the reference collection but have been moved to the [servers-archived](https://github.com/modelcontextprotocol/servers-archived) repository. They were archived because they were either replaced by official vendor implementations (e.g., Brave Search) or were highly opinionated and better suited for community maintenance [README.md:37-53]().

- **Search/Cloud**: AWS KB Retrieval, Brave Search, Google Drive, Google Maps.
- **Databases**: PostgreSQL, Redis, SQLite.
- **Dev/Communication**: EverArt, GitHub, GitLab, Puppeteer, Sentry, Slack.

**Sources**: [README.md:37-53](), [CONTRIBUTING.md:20-21]()

## Contribution Policy

The steering group is highly selective about changes to reference servers:
- **Accepted**: Bug fixes, usability improvements, and enhancements demonstrating underutilized protocol features (e.g., Roots support) [CONTRIBUTING.md:15-18]().
- **Redirected**: New server implementations are not accepted; authors are encouraged to publish to the [MCP Server Registry](https://github.com/modelcontextprotocol/registry) [CONTRIBUTING.md:23-24]().

**Sources**: [CONTRIBUTING.md:1-25](), [.github/pull_request_template.md:7-9]()

---

