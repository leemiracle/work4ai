# Page: Introduction to Model Context Protocol Servers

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

# Page: MCP Protocol and Architecture

# MCP Protocol and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [ADDITIONAL.md](ADDITIONAL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [src/everything/docs/architecture.md](src/everything/docs/architecture.md)
- [src/everything/tools/index.ts](src/everything/tools/index.ts)

</details>



## Purpose and Scope

This document explains the foundational architecture of the Model Context Protocol (MCP), including the server-client communication model, transport mechanisms, and the core capability primitives (Tools, Resources, Prompts, Roots). It covers how MCP servers expose capabilities to Large Language Model (LLM) clients through a standardized JSON-RPC protocol.

For information about specific reference server implementations, see **Reference Servers Overview**. For details about building and contributing to servers, see **Development and Contribution**. For integration with specific MCP clients, see **Client Configuration**.

**Sources:** [README.md:1-11]()

## MCP Protocol Fundamentals

The Model Context Protocol is a **JSON-RPC-based protocol** that enables bidirectional communication between LLM applications (clients) and context providers (servers). MCP standardizes how AI assistants discover and interact with external data sources, tools, and services. [README.md:3]()

### Protocol Specification

The MCP protocol is formally specified and versioned. Reference implementations in this repository demonstrate protocol features including:

- **Core specification version:** 2025-03-26 (latest)
- **Deprecated versions:** 2024-11-05 (HTTP+SSE transport deprecated)
- **Message format:** JSON-RPC 2.0 [README.md:3]()
- **Bidirectional communication:** Both client and server can initiate requests

**Sources:** [README.md:3]()

### Design Principles

MCP servers are designed as **reference implementations** intended to demonstrate MCP features and SDK usage, not as production-ready solutions. [README.md:9-11]() This repository contains educational examples that showcase:

- SDK usage patterns for multiple languages (C#, Go, Java, Kotlin, PHP, Python, Ruby, Rust, Swift, TypeScript) [README.md:14-23]()
- Security best practices including access control and validation [README.md:9-11]()
- Proper implementation of all MCP primitives [CONTRIBUTING.md:15-18]()

**Sources:** [README.md:9-11](), [README.md:14-23](), [CONTRIBUTING.md:15-18]()

## Server-Client Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        Client["LLM Client<br/>(Claude Desktop, VS Code, Zed)"]
    end
    
    subgraph "Transport Layer"
        Transport["Transport Mechanism"]
        stdio["stdio Transport<br/>(Local processes)"]
sse["HTTP+SSE Transport<br/>(Deprecated)"]
streamable["Streamable HTTP Transport<br/>(Network, spec 2025-03-26)"]
        
        Transport --> stdio
        Transport --> sse
        Transport --> streamable
    end
    
    subgraph "Protocol Layer"
        JSONRPC["JSON-RPC 2.0 Messages"]
        Initialize["initialize request"]
        Capabilities["Server capabilities exchange"]
        Lifecycle["Connection lifecycle"]
        
        JSONRPC --> Initialize
        JSONRPC --> Capabilities
        JSONRPC --> Lifecycle
    end
    
    subgraph "Server Layer"
        McpServer["MCP Server Instance<br/>(@modelcontextprotocol/sdk/server/mcp.js)"]
        ServerImpl["Server Implementation<br/>(Everything, Filesystem, Memory, etc.)"]
        
        McpServer --> ServerImpl
    end
    
    subgraph "Backend Layer"
        Backend["Backend Systems<br/>(Filesystem, memory.jsonl, APIs)"]
    end
    
    Client <--> Transport
    Transport <--> JSONRPC
    JSONRPC <--> McpServer
    ServerImpl --> Backend
```

**Diagram: MCP Protocol Stack and Communication Layers**

The MCP architecture follows a layered model where clients communicate with servers through a transport abstraction layer. The protocol layer handles JSON-RPC message exchange, while server implementations interact with backend systems.

**Sources:** [README.md:3]()

### Transport Mechanisms

MCP supports multiple transport mechanisms for different deployment scenarios:

| Transport | Use Case | Connection Type | Status |
|-----------|----------|-----------------|--------|
| **stdio** | Local process communication | Standard input/output streams | Active (recommended) |
| **HTTP+SSE** | Network communication (legacy) | HTTP with Server-Sent Events | Deprecated |
| **Streamable HTTP** | Network communication (modern) | HTTP with streaming | Active |

#### stdio Transport

The `stdio` transport is the default and most common mechanism, used for local MCP server processes:

- **Communication:** JSON-RPC messages over stdin/stdout
- **Configuration:** Command-line invocation (e.g., `npx @modelcontextprotocol/server-memory`) [README.md:60-63]()
- **Use case:** Claude Desktop, local development [README.md:80-90]()

Example client configuration for stdio:
```json
{
  "command": "npx",
  "args": ["-y", "@modelcontextprotocol/server-memory"]
}
```

**Sources:** [README.md:60-63](), [README.md:80-90]()

#### Streamable HTTP Transport

The modern network transport introduced in protocol version 2025-03-26:

- **Communication:** HTTP requests with streaming response bodies
- **Endpoint:** Servers expose HTTP endpoints for client connections
- **Use case:** Remote servers, cloud deployments

**Sources:** [ADDITIONAL.md:10]()

### Connection Lifecycle

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "MCP Server"
    
    Client->>Server: "initialize request"
    Note over Client,Server: "Client sends protocol version,<br/>supported capabilities"
    
    Server->>Client: "initialize response"
    Note over Client,Server: "Server responds with<br/>capabilities, protocol version"
    
    Client->>Server: "initialized notification"
    Note over Client,Server: "Handshake complete"
    
    rect rgb(240, 240, 240)
        Note over Client,Server: "Active Session"
        Client->>Server: "tools/list, resources/list,<br/>prompts/list requests"
        Server->>Client: "Capability listings"
        
        Client->>Server: "tools/call, resources/read<br/>requests"
        Server->>Client: "Operation results"
        
        Server->>Client: "notifications (optional)<br/>progress, log messages"
    end
    
    Client->>Server: "shutdown request (optional)"
    Server->>Client: "shutdown response"
    
    Note over Client,Server: "Connection closed"
```

**Diagram: MCP Connection Lifecycle and Message Flow**

The connection lifecycle follows a handshake pattern where capabilities are negotiated during initialization, followed by an active session where clients can invoke server capabilities.

**Sources:** [src/everything/docs/architecture.md:20-22]()

## Core Capabilities: The Four Primitives

MCP servers expose up to four core capability types. Each primitive serves a distinct purpose in the LLM interaction model.

```mermaid
graph TB
    subgraph "MCP Server"
        Server["McpServer<br/>(@modelcontextprotocol/sdk/server/mcp.js)"]
        
        subgraph "Core Capabilities"
            Tools["Tools<br/>(registerTools)"]
            Resources["Resources<br/>(registerResources)"]
            Prompts["Prompts<br/>(registerPrompts)"]
            Roots["Roots<br/>(registerGetRootsListTool)"]
        end
        
        Server --> Tools
        Server --> Resources
        Server --> Prompts
        Server --> Roots
    end
    
    subgraph "Client Discovery"
        List["Capability Discovery"]
        ToolsList["tools/list"]
        ResourcesList["resources/list"]
        PromptsList["prompts/list"]
        RootsList["roots/list"]
        
        List --> ToolsList
        List --> ResourcesList
        List --> PromptsList
        List --> RootsList
    end
    
    subgraph "Client Invocation"
        Call["Capability Invocation"]
        ToolsCall["tools/call"]
        ResourcesRead["resources/read"]
        PromptsGet["prompts/get"]
        
        Call --> ToolsCall
        Call --> ResourcesRead
        Call --> PromptsGet
    end
    
    List --> Server
    Server --> Call
    
    Tools -.-> ToolsCall
    Resources -.-> ResourcesRead
    Prompts -.-> PromptsGet
```

**Diagram: MCP Core Capabilities and Client Interaction Pattern**

**Sources:** [README.md:11](), [src/everything/tools/index.ts:26-39](), [src/everything/tools/index.ts:45-46]()

### Tools: Executable Functions

**Tools** are functions that LLMs can invoke to perform actions. They represent the primary mechanism for agents to interact with external systems.

#### Characteristics

- **Function-like interface:** Tools accept structured input parameters and return results
- **Type validation:** Input schemas define expected parameter types
- **Annotations:** Tools can include metadata like `readOnlyHint`, `idempotentHint`, or `destructiveHint` for UI rendering
- **Execution model:** Synchronous or asynchronous execution with result or error response

#### Examples from Reference Servers

| Server | Tool Example | Purpose |
|--------|--------------|---------|
| **Everything** | `echo` | Returns the input message [src/everything/tools/index.ts:27]() |
| **Everything** | `get-sum` | Calculates the sum of two numbers [src/everything/tools/index.ts:33]() |
| **Everything** | `get-env` | Retrieves environment variables [src/everything/tools/index.ts:29]() |

**Sources:** [src/everything/tools/index.ts:26-39]()

### Resources: Data Sources

**Resources** are URI-addressable data sources that servers expose for read access. Unlike tools, resources represent passive data that can be retrieved.

#### Characteristics

- **URI-based addressing:** Each resource has a unique URI
- **Read semantics:** Resources are retrieved via `resources/read` requests
- **MIME types:** Resources specify content types (e.g., `image/png`, `application/json`)
- **Change Notifications:** Servers can emit `notifications/resources/updated` for specific URIs

**Sources:** [src/everything/tools/index.ts:30-31]()

### Prompts: Reusable Templates

**Prompts** are pre-defined message templates that clients can retrieve and use to structure LLM interactions. They enable servers to provide domain-specific conversation patterns.

#### Characteristics

- **Message templates:** Pre-formatted conversation structures
- **Parameter support:** Prompts can accept arguments for customization
- **Guided workflows:** Encode expert knowledge into reusable templates

**Sources:** [src/everything/docs/architecture.md:20-22]()

### Roots: Access Control Boundaries

**Roots** define the workspace or filesystem boundaries that a server can access. They provide security scoping for file-based operations.

#### Characteristics

- **Directory list:** Servers declare allowed base directories
- **Dynamic updates:** Clients can notify server of root changes via `notifications/roots/list_changed`
- **Security model:** Servers validate all paths against allowed roots

#### Roots Protocol Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "MCP Server"
    
    Client->>Server: "initialize request (capabilities.roots: true)"
    Server->>Client: "initialize response"
    
    Client->>Server: "roots/list request"
    Server->>Client: "roots/list response<br/>['/path/to/project']"
    
    Note over Server: "Server sets allowedDirectories<br/>to client roots"
    
    Client->>Server: "notifications/roots/list_changed"
    Server->>Client: "roots/list request (updated)"
    Client->>Server: "roots/list response<br/>['/new/path']"
    
    Note over Server: "Server replaces ALL<br/>allowed directories"
```

**Diagram: Roots Protocol Flow**

The Roots protocol enables clients to manage server access permissions dynamically, with servers enforcing path validation against the current root list.

**Sources:** [src/everything/tools/index.ts:46]()

## Optional Features

Beyond the four core primitives, MCP defines optional features that servers can implement for advanced capabilities.

### Sampling: LLM Interaction Requests

**Sampling** allows servers to request LLM completions from the client. This enables servers to perform AI-assisted operations where the server acts as the orchestrator. [src/everything/tools/index.ts:49]()

**Sources:** [src/everything/tools/index.ts:49]()

### Elicitation: Requesting User Input

**Elicitation** allows servers to request specific information or confirmation from the user via the client. This is crucial for interactive workflows and gathering necessary context. [src/everything/tools/index.ts:47-48]()

**Sources:** [src/everything/tools/index.ts:47-48]()

### Tasks: Bidirectional Operations

The experimental **Tasks API** (SEP-1686) enables bidirectional tasks, where the server can send requests that the client executes as tasks. This supports more complex, asynchronous workflows. [src/everything/tools/index.ts:50-54]()

**Sources:** [src/everything/tools/index.ts:50-54]()

## Security and Validation

MCP servers must implement appropriate security controls for their domain. Reference implementations demonstrate security patterns.

### Reference Implementations and Security

The servers in this repository are **reference implementations** intended to demonstrate MCP features and SDK usage. They are not production-ready solutions. Developers should evaluate their own security requirements and implement appropriate safeguards based on their specific threat model and use case. [README.md:9-11]()

This repository is **not** eligible for security vulnerability reporting. Security issues in MCP SDKs should be reported through the [GitHub Security Advisory process](https://docs.github.com/en/code-security/security-advisories/guidance-on-reporting-and-writing-information-about-vulnerabilities/privately-reporting-a-security-vulnerability) in the relevant SDK repository. [SECURITY.md:6-19]()

**Sources:** [README.md:9-11](), [SECURITY.md:6-19]()

## SDK Integration

MCP servers are typically built using language-specific SDKs that handle protocol implementation details:

| Language | SDK Reference |
|----------|-------------|
| C# | [C# MCP SDK](https://github.com/modelcontextprotocol/csharp-sdk) [README.md:14]() |
| Go | [Go MCP SDK](https://github.com/modelcontextprotocol/go-sdk) [README.md:15]() |
| Java | [Java MCP SDK](https://github.com/modelcontextprotocol/java-sdk) [README.md:16]() |
| Kotlin | [Kotlin MCP SDK](https://github.com/modelcontextprotocol/kotlin-sdk) [README.md:17]() |
| PHP | [PHP MCP SDK](https://github.com/modelcontextprotocol/php-sdk) [README.md:18]() |
| Python | [Python MCP SDK](https://github.com/modelcontextprotocol/python-sdk) [README.md:19]() |
| Ruby | [Ruby MCP SDK](https://github.com/modelcontextprotocol/ruby-sdk) [README.md:20]() |
| Rust | [Rust MCP SDK](https://github.com/modelcontextprotocol/rust-sdk) [README.md:21]() |
| Swift | [Swift MCP SDK](https://github.com/modelcontextprotocol/swift-sdk) [README.md:22]() |
| TypeScript | [TypeScript MCP SDK](https://github.com/modelcontextprotocol/typescript-sdk) [README.md:23]() |

**Sources:** [README.md:14-23]()

---

# Page: Repository Structure and Package Management

# Repository Structure and Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/everything/package.json](src/everything/package.json)
- [src/fetch/uv.lock](src/fetch/uv.lock)
- [src/filesystem/package.json](src/filesystem/package.json)
- [src/git/uv.lock](src/git/uv.lock)
- [src/memory/package.json](src/memory/package.json)
- [src/sequentialthinking/package.json](src/sequentialthinking/package.json)
- [src/time/uv.lock](src/time/uv.lock)
- [tsconfig.json](tsconfig.json)

</details>



This document describes the monorepo architecture, workspace configuration, package organization, and dependency management for the MCP servers repository. It covers how TypeScript and Python servers are structured as independent packages within a shared repository, and how the build and publishing systems coordinate across them.

For information about the CI/CD pipeline and release automation, see [Build and Release Pipeline](#3.3). For details on individual server implementations, see [Reference Servers Overview](#2).

## Monorepo Architecture

The repository follows a **monorepo pattern** using npm workspaces to manage multiple independent server packages. Each server is both a workspace member and a standalone distributable package.

### Workspace Configuration

The root [package.json:11-13]() defines the workspace pattern:

```json
"workspaces": [
  "src/*"
]
```

This configuration instructs npm to treat every directory under `src/` as a workspace member. The root package itself is marked as `"private": true` in [package.json:3]() and serves only as a workspace orchestrator—it is never published to npm.

**Directory Structure**

```
@modelcontextprotocol/servers/
├── package.json              # Root workspace coordinator (private)
├── package-lock.json         # Unified dependency lockfile
├── tsconfig.json             # Root TypeScript configuration
├── src/
│   ├── everything/           # TypeScript server
│   │   ├── package.json
│   │   ├── src/
│   │   └── dist/
│   ├── filesystem/           # TypeScript server
│   │   ├── package.json
│   │   └── ...
│   ├── memory/               # TypeScript server
│   │   └── ...
│   ├── sequentialthinking/   # TypeScript server
│   │   └── ...
│   ├── fetch/                # Python server (external to npm workspaces)
│   │   ├── pyproject.toml
│   │   └── uv.lock
│   │   └── ...
│   ├── git/                  # Python server (external to npm workspaces)
│   │   ├── pyproject.toml
│   │   └── uv.lock
│   │   └── ...
│   └── time/                 # Python server (external to npm workspaces)
│       ├── pyproject.toml
│       └── uv.lock
│       └── ...
└── .github/
    └── workflows/            # CI/CD automation
```

Sources: [package.json:1-13](), [package-lock.json:6-12](), [tsconfig.json:1-14]()

### Workspace Member Resolution

The npm workspace system creates symbolic links in `node_modules/` that resolve to actual workspace directories.

**Workspace Member Resolution via Symbolic Links**

```mermaid
graph LR
    subgraph "node_modules/"
        FS["@modelcontextprotocol/server-filesystem"]
        EVERYTHING["@modelcontextprotocol/server-everything"]
        MEMORY["@modelcontextprotocol/server-memory"]
        SEQ["@modelcontextprotocol/server-sequential-thinking"]
    end
    
    subgraph "src/"
        FS_SRC["filesystem/"]
        EVERYTHING_SRC["everything/"]
        MEMORY_SRC["memory/"]
        SEQ_SRC["sequentialthinking/"]
    end
    
    FS -->|"symlink"| FS_SRC
    EVERYTHING -->|"symlink"| EVERYTHING_SRC
    MEMORY -->|"symlink"| MEMORY_SRC
    SEQ -->|"symlink"| SEQ_SRC
```

The [package-lock.json:7-20]() lists these packages as direct dependencies of the root, while the internal structure of `package-lock.json` handles the symlinking of local paths to the `@modelcontextprotocol/` namespace.

Sources: [package.json:11-13](), [package-lock.json:14-19]()

## Package Naming Conventions

The repository uses different naming conventions for TypeScript and Python packages to align with each ecosystem's standards. Additionally, all servers define protocol-level identifiers separate from their package names.

### TypeScript Packages (npm)

TypeScript servers are published to npm under the **scoped namespace** `@modelcontextprotocol/`:

| Server Directory | npm Package Name | mcpName Identifier | Registry |
|-----------------|------------------|-------------------|----------|
| `src/everything/` | `@modelcontextprotocol/server-everything` | `io.github.modelcontextprotocol/server-everything` | npm |
| `src/filesystem/` | `@modelcontextprotocol/server-filesystem` | `io.github.modelcontextprotocol/server-filesystem` | npm |
| `src/memory/` | `@modelcontextprotocol/server-memory` | `io.github.modelcontextprotocol/server-memory` | npm |
| `src/sequentialthinking/` | `@modelcontextprotocol/server-sequential-thinking` | `io.github.modelcontextprotocol/server-sequential-thinking` | npm |

Example from [src/filesystem/package.json:2-6]():

```json
{
  "name": "@modelcontextprotocol/server-filesystem",
  "version": "0.6.3",
  "description": "MCP server for filesystem access",
  "license": "SEE LICENSE IN LICENSE",
  "mcpName": "io.github.modelcontextprotocol/server-filesystem"
}
```

### Python Packages (PyPI)

Python servers are published to PyPI with the **prefix** `mcp-server-`:

| Server Directory | PyPI Package Name | Registry |
|-----------------|-------------------|----------|
| `src/fetch/` | `mcp-server-fetch` | PyPI |
| `src/git/` | `mcp-server-git` | PyPI |
| `src/time/` | `mcp-server-time` | PyPI |

Sources: [src/filesystem/package.json:2-6](), [src/everything/package.json:2-6](), [src/memory/package.json:2-6](), [src/sequentialthinking/package.json:2-6]()

### MCP Protocol Identifiers (mcpName)

Each server package defines an **`mcpName`** field that serves as its protocol-level identifier. This field is distinct from the package name and follows a reverse-domain notation pattern for uniqueness.

**Purpose of mcpName**

The `mcpName` field:
- Identifies the server implementation at the MCP protocol level.
- Enables server discovery and registration in the MCP Registry.
- Provides a stable identifier independent of package registry naming conventions.
- Follows the pattern: `io.github.modelcontextprotocol/server-{name}`.

**Package Names vs Protocol Identifiers**

```mermaid
graph LR
    subgraph "Package Names"
        NPM1["@modelcontextprotocol/server-filesystem"]
        NPM2["@modelcontextprotocol/server-everything"]
    end
    
    subgraph "Protocol Identifiers"
        MCP1["io.github.modelcontextprotocol/server-filesystem"]
        MCP2["io.github.modelcontextprotocol/server-everything"]
    end
    
    subgraph "MCP Registry"
        REGISTRY["registry.modelcontextprotocol.io"]
    end
    
    NPM1 -.->|"contains"| MCP1
    NPM2 -.->|"contains"| MCP2
    
    MCP1 -->|"registered as"| REGISTRY
    MCP2 -->|"registered as"| REGISTRY
```

All TypeScript servers declare this field in their `package.json`. For example, [src/everything/package.json:6]() and [src/memory/package.json:6]().

Sources: [src/filesystem/package.json:6](), [src/everything/package.json:6](), [src/memory/package.json:6](), [src/sequentialthinking/package.json:6]()

## Root Package Structure

The root [package.json:1-31]() serves as the workspace coordinator and defines cross-cutting build scripts.

### Root Package Manifest

Key characteristics:
- **`"private": true`**: Prevents accidental publication of the root package ([package.json:3]()).
- **`"workspaces"`**: Defines the glob pattern for workspace discovery ([package.json:11-13]()).
- **Workspace dependencies**: TypeScript servers are listed with wildcard (`*`) version specifiers ([package.json:21-26]()).
- **Aggregate scripts**: Commands that execute across all workspaces using `--workspaces` flag ([package.json:15-20]()).
- **Overrides**: Enforces specific versions of shared transitive dependencies like `hono` and `qs` ([package.json:27-30]()).

### Workspace Build Orchestration

```mermaid
graph TB
    ROOT["npm run build<br/>(root)"]
    
    subgraph "Workspace Scripts"
        BUILD_FS["npm run build<br/>--workspace=@modelcontextprotocol/server-filesystem"]
        BUILD_EVERYTHING["npm run build<br/>--workspace=@modelcontextprotocol/server-everything"]
        BUILD_MEMORY["npm run build<br/>--workspace=@modelcontextprotocol/server-memory"]
        BUILD_SEQ["npm run build<br/>--workspace=@modelcontextprotocol/server-sequential-thinking"]
    end
    
    subgraph "Individual Build Tasks"
        TSC_FS["tsc && shx chmod +x dist/*.js"]
        TSC_EVERYTHING["tsc && shx cp -r docs dist/ && shx chmod +x dist/*.js"]
        TSC_MEMORY["tsc && shx chmod +x dist/*.js"]
        TSC_SEQ["tsc && shx chmod +x dist/*.js"]
    end
    
    ROOT -->|"--workspaces"| BUILD_FS
    ROOT -->|"--workspaces"| BUILD_EVERYTHING
    ROOT -->|"--workspaces"| BUILD_MEMORY
    ROOT -->|"--workspaces"| BUILD_SEQ
    
    BUILD_FS --> TSC_FS
    BUILD_EVERYTHING --> TSC_EVERYTHING
    BUILD_MEMORY --> TSC_MEMORY
    BUILD_SEQ --> TSC_SEQ
```

The `npm run build --workspaces` command in [package.json:16]() executes the `build` script defined in each workspace's package.json.

Sources: [package.json:15-20](), [src/everything/package.json:22](), [src/filesystem/package.json:22]()

## Server Package Structure

Each server package is self-contained with its own manifest, dependencies, and build configuration.

### TypeScript Server Package Structure

TypeScript servers follow a consistent pattern exemplified by the filesystem server in [src/filesystem/package.json:1-42]():

**Package Manifest Components**

Key fields:
- **`"type": "module"`**: Declares the package as ESM ([src/filesystem/package.json:14]()).
- **`"bin"`**: Defines executable entry point ([src/filesystem/package.json:15-17]()).
- **`"files"`**: Specifies published distribution files ([src/filesystem/package.json:18-20]()).
- **`"prepare"`**: Lifecycle hook that runs before `npm publish` ([src/filesystem/package.json:23]()).
- **MCP SDK dependency**: All servers depend on `@modelcontextprotocol/sdk` ([src/filesystem/package.json:28]()).

### TypeScript Build Pipeline

```mermaid
graph LR
    SRC["src/*.ts"]
    TSC["tsc<br/>(TypeScript Compiler)"]
    DIST["dist/*.js"]
    CHMOD["shx chmod +x dist/*.js"]
    BIN["Executable Binary<br/>mcp-server-filesystem"]
    
    SRC --> TSC
    TSC --> DIST
    DIST --> CHMOD
    CHMOD --> BIN
    
    PREPARE["npm prepare<br/>lifecycle hook"]
    PREPARE -.->|"triggers"| TSC
```

The build script in [src/filesystem/package.json:22]() performs compilation and file permission adjustments. The `everything` server also copies documentation into the distribution folder during build [src/everything/package.json:22]().

Sources: [src/filesystem/package.json:21-25](), [src/everything/package.json:21-23]()

## Dependency Management

The monorepo uses a unified dependency resolution strategy through the shared [package-lock.json:1-5]().

### Workspace Dependency Graph

```mermaid
graph TB
    ROOT["Root Package<br/>@modelcontextprotocol/servers<br/>(private)"]
    
    FS["@modelcontextprotocol/server-filesystem"]
    EVERYTHING["@modelcontextprotocol/server-everything"]
    MEMORY["@modelcontextprotocol/server-memory"]
    SEQ["@modelcontextprotocol/server-sequential-thinking"]
    
    SDK["@modelcontextprotocol/sdk"]
    
    ROOT -->|"workspace dependency<br/>version: *"| FS
    ROOT -->|"workspace dependency<br/>version: *"| EVERYTHING
    ROOT -->|"workspace dependency<br/>version: *"| MEMORY
    ROOT -->|"workspace dependency<br/>version: *"| SEQ
    
    FS -->|"runtime dependency<br/>^1.30.0"| SDK
    EVERYTHING -->|"runtime dependency"| SDK
    MEMORY -->|"runtime dependency"| SDK
    SEQ -->|"runtime dependency"| SDK
```

The root package declares dependencies on workspace members with wildcard version specifiers (`"*"`) in [package.json:21-26]().

### Shared vs. Package-Specific Dependencies

| Dependency Type | Location | Purpose | Example |
|----------------|----------|---------|---------|
| **Workspace dependencies** | Root `package.json` | Development orchestration | `@modelcontextprotocol/server-*: "*"` |
| **Core SDK** | Each server's `package.json` | MCP protocol implementation | `@modelcontextprotocol/sdk: "^1.30.0"` |
| **Server-specific runtime** | Each server's `package.json` | Unique functionality | `jszip: "^3.10.1"` (everything) |
| **Server-specific dev** | Each server's `devDependencies` | Build/test tools | `vitest: "^4.1.8"` |

Sources: [package.json:21-26](), [src/filesystem/package.json:27-42](), [src/everything/package.json:32-39](), [src/sequentialthinking/package.json:27-31]()

## Build System Integration

The root package provides workspace-wide build, watch, and publish commands.

### Build Commands

| Command | Purpose | Scope |
|---------|---------|-------|
| `npm run build` | Compile all workspaces | Root + all workspaces |
| `npm run watch` | Watch-mode compilation | Root + all workspaces |
| `npm run publish-all` | Publish to npm | TypeScript workspaces only |
| `npm run link-all` | Symlink for local development | All workspaces |

Defined in [package.json:15-20]().

### Testing Infrastructure

TypeScript servers use **vitest** for unit and integration testing. Test commands are defined per-workspace. For example, [src/filesystem/package.json:25]():

```json
"scripts": {
  "test": "vitest run --coverage"
}
```

The servers include vitest dependencies in their `devDependencies`. For instance, [src/memory/package.json:30-36]():

```json
"devDependencies": {
  "@types/node": "^22",
  "@vitest/coverage-v8": "^4.1.8",
  "shx": "^0.4.0",
  "typescript": "^5.6.2",
  "vitest": "^4.1.8"
}
```

Sources: [src/filesystem/package.json:25](), [src/memory/package.json:30-36]()

### Language-Specific Organization

The repository maintains separation between TypeScript and Python servers while sharing the same structural patterns.

- **TypeScript Servers**: Located in `src/everything/`, `src/filesystem/`, `src/memory/`, and `src/sequentialthinking/`. They use `package.json` and are managed via npm workspaces [package.json:11-13]().
- **Python Servers**: (e.g., fetch, git, time) use Python-native package management (`uv` and `uv.lock` files) and are not managed by npm workspaces, though they reside in the same `src/` directory. Each Python server has its own `uv.lock` file, such as [src/fetch/uv.lock:1-9]() for the fetch server, [src/git/uv.lock:1-9]() for the git server, and [src/time/uv.lock:1-9]() for the time server. They are recommended to be run via `uvx`.

Sources: [package.json:11-31](), [src/everything/package.json:1-48](), [src/filesystem/package.json:1-42](), [src/memory/package.json:1-37](), [src/sequentialthinking/package.json:1-40](), [src/fetch/uv.lock:1-9](), [src/git/uv.lock:1-9](), [src/time/uv.lock:1-9]()

---

# Page: Reference Servers Overview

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

# Page: Everything Server

# Everything Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everything/AGENTS.md](src/everything/AGENTS.md)
- [src/everything/docs/architecture.md](src/everything/docs/architecture.md)
- [src/everything/docs/extension.md](src/everything/docs/extension.md)
- [src/everything/docs/how-it-works.md](src/everything/docs/how-it-works.md)
- [src/everything/docs/instructions.md](src/everything/docs/instructions.md)
- [src/everything/docs/startup.md](src/everything/docs/startup.md)
- [src/everything/tools/index.ts](src/everything/tools/index.ts)

</details>



## Purpose and Scope

The Everything Server is a comprehensive reference implementation of the Model Context Protocol (MCP) that demonstrates all protocol features. It serves as a testing and learning tool for MCP client developers, showcasing tools, resources, prompts, sampling, elicitation, tasks, and all supported transport mechanisms. This server is explicitly **not** intended for production use—its purpose is educational and demonstrative.

For information about practical utility servers, see [Reference Servers Overview](#2). For protocol fundamentals, see [MCP Protocol and Architecture](#1.1).

**Sources:** [src/everything/docs/architecture.md:15-18](), [src/everything/docs/instructions.md:3-5]()

---

## Overview

The Everything Server is a TypeScript-based MCP server located in `src/everything/` that exercises all MCP protocol features. It demonstrates:

- **All MCP Primitives**: Tools (20 total), Resources (dynamic templates, static files, session-scoped), Prompts (4 types).
- **All Transport Types**: stdio, SSE, and Streamable HTTP.
- **Advanced Features**: Tasks API (SEP-1686), bidirectional tasks, sampling requests, elicitation, progress notifications.
- **Multi-Client Support**: Session management with per-session state tracking for logging and resource subscriptions.
- **Resource Subscriptions**: Simulated update notifications for subscribed resources.

The server uses a modular architecture with a factory pattern to create server instances and register capabilities conditionally based on client features.

**Sources:** [src/everything/docs/architecture.md:13-28](), [src/everything/server/index.ts:35-118](), [src/everything/tools/index.ts:1-55](), [src/everything/docs/features.md:1-65]()

---

## Architecture and Entry Points

### High-Level Component Organization

```mermaid
graph TB
    CLI["index.ts<br/>CLI Entry Point<br/>Transport Selection"]
    
    subgraph "Transport Layer"
        Stdio["transports/stdio.ts<br/>StdioServerTransport<br/>Single client"]
        SSE["transports/sse.ts<br/>SSEServerTransport<br/>Multi-client via Express"]
        StreamHttp["transports/streamableHttp.ts<br/>StreamableHTTPServerTransport<br/>Multi-client with event store"]
    end
    
    subgraph "Server Factory"
        Factory["server/index.ts<br/>createServer()<br/>Returns {server, cleanup}"]
    end
    
    subgraph "Registration Modules"
        Tools["tools/index.ts<br/>registerTools()<br/>registerConditionalTools()"]
        Resources["resources/index.ts<br/>registerResources()"]
        Prompts["prompts/index.ts<br/>registerPrompts()"]
    end
    
    subgraph "Feature Implementations"
        ToolFiles["tools/*.ts<br/>Individual tool files<br/>20 total tools"]
        ResourceFiles["resources/*.ts<br/>files.ts (static)<br/>templates.ts (dynamic)<br/>session.ts (ephemeral)<br/>subscriptions.ts"]
        PromptFiles["prompts/*.ts<br/>simple.ts<br/>args.ts<br/>completions.ts<br/>resource.ts"]
    end
    
    subgraph "Support Modules"
        Logging["server/logging.ts<br/>stopSimulatedLogging()"]
        Roots["server/roots.ts<br/>syncRoots()"]
    end
    
    CLI -->|"stdio arg"| Stdio
    CLI -->|"sse arg"| SSE
    CLI -->|"streamableHttp arg"| StreamHttp
    
    Stdio --> Factory
    SSE --> Factory
    StreamHttp --> Factory
    
    Factory --> Tools
    Factory --> Resources
    Factory --> Prompts
    Factory -.->|"Post-init"| Roots
    
    Tools --> ToolFiles
    Resources --> ResourceFiles
    Prompts --> PromptFiles
    
    ToolFiles -.-> Logging
    ToolFiles -.-> ResourceFiles
```

**Sources:** [src/everything/docs/architecture.md:19-23](), [src/everything/server/index.ts:1-15](), [src/everything/AGENTS.md:30-43](), [src/everything/docs/structure.md:10-64]()

### Server Initialization Flow

```mermaid
sequenceDiagram
    participant CLI as "index.ts"
    participant Transport as "Transport Module"
    participant Factory as "createServer()"
    participant SDK as "McpServer"
    participant Reg as "Registration Functions"
    
    CLI->>CLI: Parse CLI args (stdio|sse|streamableHttp)
    CLI->>Transport: Import selected transport module
    
    Transport->>Factory: Call createServer()
    
    Factory->>SDK: new McpServer({capabilities, serverInfo})
    Factory->>SDK: Load server instructions via readInstructions()
    
    Factory->>Reg: registerTools(server)
    Reg->>SDK: server.registerTool(...) x12
    
    Factory->>Reg: registerResources(server)
    Reg->>SDK: server.registerResource(...)
    
    Factory->>Reg: registerPrompts(server)
    Reg->>SDK: server.registerPrompt(...)
    
    Factory->>SDK: setSubscriptionHandlers(server)
    
    Factory-->>Transport: Return {server, cleanup}
    
    Transport->>SDK: server.connect(transport)
    
    SDK->>SDK: Initialize handshake
    SDK->>Factory: oninitialized callback
    Factory->>Reg: registerConditionalTools(server)
    Note over Factory,Reg: Tools requiring client<br/>capabilities registered here
    
    Factory->>Roots: syncRoots(server, sessionId)
    
    SDK-->>Transport: Ready for requests
```

**Sources:** [src/everything/docs/startup.md:1-69](), [src/everything/server/index.ts:35-104](), [src/everything/tools/index.ts:40-55]()

---

## Transport Mechanisms

The Everything Server supports three transport types, selected via CLI argument to `index.ts`. For detailed documentation, see [Transport Implementations](#2.1.3).

### Transport Comparison

| Transport | CLI Argument | Module | Multi-Client | Entry Point |
|-----------|--------------|--------|--------------|-------------|
| **stdio** | `stdio` (default) | `transports/stdio.ts` | No | Single process |
| **SSE** | `sse` | `transports/sse.ts` | Yes (Express) | `GET /sse`, `POST /message` |
| **Streamable HTTP** | `streamableHttp` | `transports/streamableHttp.ts` | Yes (Express + Event Store) | `/mcp` (POST/GET/DELETE) |

**Sources:** [src/everything/docs/startup.md:10-46](), [src/everything/index.ts:42]()

### Resumability in Streamable HTTP
The `streamableHttp` transport implements an `InMemoryEventStore` [src/everything/transports/streamableHttp.ts:11-37]() to handle session resumability, allowing clients to replay missed events using a `Last-Event-ID` header [src/everything/transports/streamableHttp.ts:153-158]().

**Sources:** [src/everything/transports/streamableHttp.ts:11-37](), [src/everything/transports/streamableHttp.ts:153-162]()

---

## Server Factory Pattern

The `createServer()` function in [src/everything/server/index.ts:35-118]() implements a factory pattern that constructs and configures the `McpServer` instance. For details on the internal architecture, see [Architecture and Design Patterns](#2.1.1).

### Capabilities Declaration

The server declares extensive MCP capabilities including experimental Tasks:

```typescript
capabilities: {
  tools: { listChanged: true },
  prompts: { listChanged: true },
  resources: { subscribe: true, listChanged: true },
  logging: {},
  tasks: {
    list: {},
    cancel: {},
    requests: { tools: { call: {} } },
  },
}
```

**Sources:** [src/everything/server/index.ts:53-74]()

---

## Tools and Features

The Everything Server registers a total of 20 distinct tools (12 unconditional, 8 conditional). For a comprehensive reference, see [Tools and Features Reference](#2.1.2).

### Tool Registration Categories

- **Unconditional Tools**: 12 tools registered at startup including `echo`, `get-sum`, `get-env`, and `trigger-long-running-operation` [src/everything/tools/index.ts:26-39]().
- **Conditional Tools**: 8 tools registered after the `oninitialized` handshake, depending on client capabilities such as `get-roots-list`, `trigger-sampling-request`, and the experimental `simulate-research-query` [src/everything/tools/index.ts:45-55]().

### Advanced Features

The server demonstrates advanced MCP features like progress notifications, sampling, and elicitation. For technical details, see [Advanced Features (Tasks, Sampling, Elicitation)](#2.1.4).

| Feature | Implementation Detail |
|---------|-----------------------|
| **Tasks API** | Uses `InMemoryTaskStore` and `InMemoryTaskMessageQueue` [src/everything/server/index.ts:40-41]() |
| **Sampling** | `trigger-sampling-request` and `trigger-sampling-request-async` tools [src/everything/tools/index.ts:49,53]() |
| **Elicitation** | `trigger-elicitation-request` and `trigger-url-elicitation` tools [src/everything/tools/index.ts:47,48]() |
| **Progress** | `trigger-long-running-operation` tool [src/everything/tools/index.ts:38]() |

**Sources:** [src/everything/server/index.ts:39-78](), [src/everything/tools/index.ts:45-55](), [src/everything/docs/features.md:22-30]()

---

## Extension Points

The Everything Server is designed for easy extension:

- **Adding Tools**: Create a file in `src/everything/tools/` and wire it into `registerTools` or `registerConditionalTools` in `src/everything/tools/index.ts` [src/everything/AGENTS.md:38]().
- **Adding Resources**: Implement in `src/everything/resources/` and update `registerResources` in `src/everything/resources/index.ts` [src/everything/AGENTS.md:39]().
- **Adding Prompts**: Implement in `src/everything/prompts/` and update `registerPrompts` in `src/everything/prompts/index.ts` [src/everything/AGENTS.md:40]().

**Sources:** [src/everything/AGENTS.md:30-52](), [src/everything/docs/extension.md:1-23]()

---

# Page: Architecture and Design Patterns

# Architecture and Design Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everything/AGENTS.md](src/everything/AGENTS.md)
- [src/everything/__tests__/tools.test.ts](src/everything/__tests__/tools.test.ts)
- [src/everything/docs/extension.md](src/everything/docs/extension.md)
- [src/everything/docs/how-it-works.md](src/everything/docs/how-it-works.md)
- [src/everything/docs/instructions.md](src/everything/docs/instructions.md)
- [src/everything/docs/startup.md](src/everything/docs/startup.md)
- [src/everything/docs/structure.md](src/everything/docs/structure.md)
- [src/everything/index.ts](src/everything/index.ts)
- [src/everything/prompts/index.ts](src/everything/prompts/index.ts)
- [src/everything/prompts/resource.ts](src/everything/prompts/resource.ts)
- [src/everything/resources/index.ts](src/everything/resources/index.ts)
- [src/everything/server/index.ts](src/everything/server/index.ts)
- [src/everything/tools/trigger-url-elicitation.ts](src/everything/tools/trigger-url-elicitation.ts)
- [src/everything/transports/streamableHttp.ts](src/everything/transports/streamableHttp.ts)

</details>



This document describes the architectural patterns and design principles of the Everything Server. It covers the server factory pattern, modular component organization, registration mechanisms, session management, and extension points. For information about specific features and capabilities exposed by the server, see [Tools and Features Reference](#2.1.2). For transport-specific implementations, see [Transport Implementations](#2.1.3).

## Purpose and Design Philosophy

The Everything Server serves as a comprehensive reference implementation demonstrating all Model Context Protocol features. Its architecture prioritizes:

- **Modularity**: Components (tools, prompts, resources) are organized in separate modules with consistent registration patterns [src/everything/docs/architecture.md:19-23]().
- **Extensibility**: Well-defined extension points allow adding new capabilities without modifying core infrastructure [src/everything/docs/architecture.md:42]().
- **Multi-client support**: Session management enables multiple concurrent client connections, demonstrating per-session data tracking like resource subscriptions [src/everything/docs/architecture.md:25-28]().
- **Capability negotiation**: Conditional registration adapts to client capabilities discovered during initialization [src/everything/server/index.ts:94-104]().

The server is intentionally designed as a teaching tool, with clear separation of concerns and patterns that developers can replicate in their own MCP servers.

Sources: [src/everything/docs/architecture.md:13-28](), [src/everything/server/index.ts:94-104]()

## Overall Component Architecture

The Everything Server follows a layered architecture with clear separation between transport handling, server core, and feature implementations:

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["index.ts<br/>CLI launcher"]
    end
    
    subgraph "Transport Layer"
        StdioTransport["stdio.ts<br/>StdioServerTransport"]
        SSETransport["sse.ts<br/>SSEServerTransport<br/>Express endpoints"]
        HTTPTransport["streamableHttp.ts<br/>StreamableHTTPServerTransport"]
    end
    
    subgraph "Server Core"
        Factory["server/index.ts<br/>createServer()<br/>McpServer instance"]
        Instructions["docs/instructions.md<br/>Server instructions"]
        Capabilities["Declared capabilities:<br/>tools, logging, prompts<br/>resources, tasks"]
    end
    
    subgraph "Feature Registration"
        ToolsReg["tools/index.ts<br/>registerTools()<br/>registerConditionalTools()"]
        PromptsReg["prompts/index.ts<br/>registerPrompts()"]
        ResourcesReg["resources/index.ts<br/>registerResources()"]
        SubscriptionsReg["resources/subscriptions.ts<br/>setSubscriptionHandlers()"]
    end
    
    subgraph "Individual Features"
        Tools["tools/*.ts<br/>20+ tool implementations"]
        Prompts["prompts/*.ts<br/>4 prompt implementations"]
        Resources["resources/*.ts<br/>Static + dynamic resources"]
    end
    
    subgraph "Session Management"
        Logging["server/logging.ts<br/>stopSimulatedLogging()"]
        Session["resources/session.ts<br/>Session-scoped resources"]
        Roots["server/roots.ts<br/>syncRoots()"]
        Tasks["InMemoryTaskStore<br/>InMemoryTaskMessageQueue"]
    end
    
    CLI --> StdioTransport
    CLI --> SSETransport
    CLI --> HTTPTransport
    
    StdioTransport --> Factory
    SSETransport --> Factory
    HTTPTransport --> Factory
    
    Factory --> Instructions
    Factory --> Capabilities
    Factory --> ToolsReg
    Factory --> PromptsReg
    Factory --> ResourcesReg
    Factory --> SubscriptionsReg
    
    ToolsReg --> Tools
    PromptsReg --> Prompts
    ResourcesReg --> Resources
    
    Factory --> Logging
    Factory --> Session
    Factory --> Roots
    Factory --> Tasks
```

**Diagram: Component hierarchy and initialization flow**

This architecture enables transport-agnostic server implementation where the same core server factory (`createServer()`) works with stdio, SSE, and HTTP transports. Each transport manages its own connection lifecycle while delegating feature implementation to the shared server core.

Sources: [src/everything/docs/architecture.md:13-28](), [src/everything/docs/structure.md:10-64](), [src/everything/index.ts:1-42](), [src/everything/server/index.ts:35-118]()

## Server Factory Pattern

The server factory pattern centralizes server creation and configuration in `src/everything/server/index.ts`. The `createServer()` function returns a configured `McpServer` instance along with lifecycle callbacks:

```mermaid
graph LR
    subgraph "Factory Function"
        CreateServer["createServer()"]
    end
    
    subgraph "Server Configuration"
        McpInstance["new McpServer()"]
        CapDeclare["Declare capabilities:<br/>tools, logging, prompts<br/>resources, tasks"]
        LoadInstructions["readInstructions()<br/>docs/instructions.md"]
    end
    
    subgraph "Registration Phase"
        RegTools["registerTools(server)"]
        RegResources["registerResources(server)"]
        RegPrompts["registerPrompts(server)"]
        SetSubs["setSubscriptionHandlers(server)"]
    end
    
    subgraph "Return Value"
        ServerObj["ServerFactoryResponse<br/>{ server, cleanup }"]
    end
    
    subgraph "Post-Initialization"
        OnInit["server.oninitialized handler"]
        CondTools["registerConditionalTools(server)"]
        SyncRoots["syncRoots(server, sessionId)"]
    end
    
    CreateServer --> McpInstance
    McpInstance --> CapDeclare
    CapDeclare --> LoadInstructions
    LoadInstructions --> RegTools
    RegTools --> RegResources
    RegResources --> RegPrompts
    RegPrompts --> SetSubs
    SetSubs --> ServerObj
    
    ServerObj --> OnInit
    OnInit --> CondTools
    OnInit --> SyncRoots
```

**Diagram: Server factory initialization sequence**

The factory returns a `ServerFactoryResponse` containing:

| Component | Type | Purpose |
|-----------|------|---------|
| `server` | `McpServer` | Configured MCP server instance with task stores and capabilities [src/everything/server/index.ts:46-79]() |
| `cleanup` | `(sessionId?: string) => void` | Function to stop logging, resource updates, and clean up task store timers [src/everything/server/index.ts:109-117]() |

The `oninitialized` hook performs post-handshake setup like registering conditional tools and syncing roots after a short delay to ensure the client is ready to receive requests [src/everything/server/index.ts:94-104]().

Sources: [src/everything/server/index.ts:35-118](), [src/everything/docs/structure.md:120-125]()

## Modular Component Registration

Each feature type (tools, prompts, resources) follows a consistent registration pattern with a central orchestrator and individual feature modules:

```mermaid
graph TB
    subgraph "Tools Registration Pattern"
        ToolsIndex["tools/index.ts<br/>registerTools()"]
        ToolModules["Individual tool files:<br/>echo.ts, get-sum.ts,<br/>trigger-sampling-request.ts..."]
        ToolRegister["Each exports<br/>registerXTool(server)"]
    end
    
    subgraph "Prompts Registration Pattern"
        PromptsIndex["prompts/index.ts<br/>registerPrompts()"]
        PromptModules["Individual prompt files:<br/>simple.ts, args.ts,<br/>completions.ts, resource.ts"]
        PromptRegister["Each exports<br/>registerXPrompt(server)"]
    end
    
    subgraph "Resources Registration Pattern"
        ResourcesIndex["resources/index.ts<br/>registerResources()"]
        ResourceModules["Individual resource files:<br/>files.ts, templates.ts"]
        ResourceRegister["Each exports<br/>registerXResources(server)"]
    end
    
    subgraph "SDK Registration APIs"
        ToolAPI["server.registerTool(...)"]
        PromptAPI["server.registerPrompt(...)"]
        ResourceAPI["server.registerResource(...)<br/>server.registerResourceTemplate(...)"]
    end
    
    ToolsIndex --> ToolModules
    ToolModules --> ToolRegister
    ToolRegister --> ToolAPI
    
    PromptsIndex --> PromptModules
    PromptModules --> PromptRegister
    PromptRegister --> PromptAPI
    
    ResourcesIndex --> ResourceModules
    ResourceModules --> ResourceRegister
    ResourceRegister --> ResourceAPI
```

**Diagram: Registration pattern across component types**

This pattern provides several benefits:

- **Consistency**: All feature types follow the same organizational structure [src/everything/docs/structure.md:10-60]().
- **Discoverability**: Central index files (`tools/index.ts`, `prompts/index.ts`, `resources/index.ts`) provide complete feature listings [src/everything/tools/index.ts:1-39](), [src/everything/prompts/index.ts:1-17](), [src/everything/resources/index.ts:1-15]().
- **Isolation**: Individual feature files are self-contained with their own schemas, handlers, and registration logic [src/everything/prompts/resource.ts:23-93]().
- **Extensibility**: New features are added by creating a file and importing it in the index [src/everything/docs/extension.md:10-23]().

Sources: [src/everything/tools/index.ts:1-55](), [src/everything/prompts/index.ts:1-17](), [src/everything/resources/index.ts:1-15](), [src/everything/docs/structure.md:10-60]()

## Conditional Tool Registration

Some tools require client capabilities that aren't known until after the initialization handshake. The server implements a two-phase registration pattern:

```mermaid
graph TB
    subgraph "Initial Registration"
        CreateServer["createServer() called"]
        RegStandard["registerTools(server)<br/>Registers core tools"]
    end
    
    subgraph "Client Connection"
        Transport["Transport connects"]
        Initialize["Client sends initialize request"]
        Handshake["Capabilities exchanged"]
        OnInit["server.oninitialized handler fires"]
    end
    
    subgraph "Conditional Registration"
        RegConditional["registerConditionalTools(server)"]
        
        RootsCheck["registerGetRootsListTool"]
        SamplingCheck["registerTriggerSamplingRequestTool<br/>registerTriggerSamplingRequestAsyncTool"]
        ElicitCheck["registerTriggerElicitationRequestTool<br/>registerTriggerUrlElicitationTool<br/>registerTriggerElicitationRequestAsyncTool"]
        TasksCheck["registerSimulateResearchQueryTool"]
    end
    
    CreateServer --> RegStandard
    RegStandard --> Transport
    Transport --> Initialize
    Initialize --> Handshake
    Handshake --> OnInit
    OnInit --> RegConditional
    
    RegConditional --> RootsCheck
    RegConditional --> SamplingCheck
    RegConditional --> ElicitCheck
    RegConditional --> TasksCheck
```

**Diagram: Conditional tool registration flow**

The split between `registerTools()` and `registerConditionalTools()` is defined in `src/everything/tools/index.ts`:

| Registration Phase | Tools Examples | Dependency |
|-------------------|-------|------------|
| Initial | `echo`, `get-env`, `get-sum`, `trigger-long-running-operation` | None [src/everything/tools/index.ts:26-39]() |
| Conditional | `get-roots-list` | Roots capability [src/everything/tools/index.ts:46]() |
| Conditional | `trigger-sampling-request`, `trigger-sampling-request-async` | Sampling capability [src/everything/tools/index.ts:49-53]() |
| Conditional | `trigger-elicitation-request`, `trigger-url-elicitation` | Elicitation capability [src/everything/tools/index.ts:47-48]() |
| Conditional | `simulate-research-query` | Tasks API support [src/everything/tools/index.ts:51]() |

This ensures that tools are only exposed when the client can support their required capabilities [src/everything/tools/index.ts:41-44]().

Sources: [src/everything/tools/index.ts:22-55](), [src/everything/server/index.ts:94-98]()

## Session Management Architecture

The server supports multiple concurrent clients through session-scoped state management, particularly in SSE and Streamable HTTP transports:

```mermaid
graph TB
    subgraph "Transport Layer"
        StdioT["stdio.ts<br/>Single session"]
        SSET["sse.ts<br/>transports: Map<sessionId, transport>"]
        HTTPT["streamableHttp.ts<br/>transports: Map<sessionId, transport>"]
    end
    
    subgraph "Session-Scoped State"
        LoggingState["logging.ts<br/>loggingIntervals: Map<sessionId, interval>"]
        SubscriptionState["subscriptions.ts<br/>subscribedUris: Map<uri, Set<sessionId>>"]
        SessionResources["session.ts<br/>sessionResources: Map<uri, resource>"]
        TaskState["InMemoryTaskStore<br/>Tracks tasks per session"]
    end
    
    subgraph "Lifecycle Management"
        Cleanup["cleanup(sessionId?)"]
        
        StopLogging["stopSimulatedLogging(sessionId)"]
        StopUpdates["stopSimulatedResourceUpdates(sessionId)"]
        TaskCleanup["taskStore.cleanup()"]
    end
    
    StdioT --> Cleanup
    SSET --> Cleanup
    HTTPT --> Cleanup
    
    Cleanup --> StopLogging
    Cleanup --> StopUpdates
    Cleanup --> TaskCleanup
    
    StopLogging --> LoggingState
    StopUpdates --> SubscriptionState
    TaskCleanup --> TaskState
```

**Diagram: Session management and state isolation**

Session management follows these principles:

1. **Transport-managed identity**: Each transport determines session tracking. Streamable HTTP uses an `InMemoryEventStore` and a map of session IDs to transports [src/everything/transports/streamableHttp.ts:54-57]().
2. **State isolation**: Per-session state is stored in `Map` structures keyed by `sessionId`.
3. **Lifecycle hooks**: The `cleanup(sessionId?)` function ensures proper resource disposal when sessions end by stopping intervals and cleaning up task timers [src/everything/server/index.ts:109-117]() [src/everything/server/index.ts:109-117]().
4. **Resumability**: Streamable HTTP implements an `EventStore` to allow clients to replay events after a reconnection using `last-event-id` [src/everything/transports/streamableHttp.ts:11-37]().

Sources: [src/everything/server/index.ts:107-118](), [src/everything/transports/streamableHttp.ts:11-134](), [src/everything/docs/architecture.md:25-28]()

## Component Organization by Feature Type

The server organizes implementations into primary feature directories:

### Tools Directory Structure

`src/everything/tools/` contains executable function implementations [src/everything/docs/structure.md:39-59]():

| File | Tool Name | Purpose |
|------|-----------|---------|
| `echo.ts` | `echo` | Simple input validation and response demo [src/everything/__tests__/tools.test.ts:46-80]() |
| `get-env.ts` | `get-env` | Process environment access demo [src/everything/__tests__/tools.test.ts:157-185]() |
| `trigger-long-running-operation.ts` | `trigger-long-running-operation` | Progress notification demo [src/everything/docs/structure.md:56]() |
| `simulate-research-query.ts` | `simulate-research-query` | Experimental Tasks API demo [src/everything/docs/structure.md:51]() |
| `trigger-url-elicitation.ts` | `trigger-url-elicitation` | URL elicitation via request or error path [src/everything/tools/trigger-url-elicitation.ts:80-156]() |

### Prompts Directory Structure

`src/everything/prompts/` contains template implementations [src/everything/docs/structure.md:23-28]():

| File | Prompt Name | Features Demonstrated |
|------|-------------|----------------------|
| `simple.ts` | `simple-prompt` | Basic prompt with no arguments [src/everything/docs/structure.md:106-107]() |
| `args.ts` | `args-prompt` | Argument handling in prompt templates [src/everything/docs/structure.md:108-109]() |
| `completions.ts` | `completable-prompt` | SDK `completable` helper for auto-complete [src/everything/docs/structure.md:110-111]() |
| `resource.ts` | `resource-prompt` | Embedding dynamic resources in prompts [src/everything/prompts/resource.ts:23-93]() |

### Resources Directory Structure

`src/everything/resources/` contains data source implementations [src/everything/docs/structure.md:29-34]():

| File | Resources | Pattern |
|------|-----------|---------|
| `files.ts` | `demo://resource/static/document/*` | Static file-based resources from `docs/` [src/everything/docs/structure.md:125-128]() |
| `templates.ts` | `demo://resource/dynamic/*` | URI template-driven dynamic resources [src/everything/docs/structure.md:119-124]() |
| `session.ts` | `demo://resource/session/*` | Dynamically registered session-scoped resources [src/everything/docs/how-it-works.md:33-37]() |

Sources: [src/everything/docs/structure.md:23-59](), [src/everything/docs/how-it-works.md:31-37]()

## Extension Points

The architecture provides three well-defined extension points for adding new capabilities:

```mermaid
graph LR
    subgraph "Extension Pattern"
        NewFeature["New Feature Implementation"]
        ExportReg["Export registerX(server) function"]
        UpdateIndex["Import and call in index.ts"]
        ServerFactory["Server factory calls registrations"]
    end
    
    subgraph "Tool Extension"
        NewTool["Create tools/new-tool.ts"]
        ToolExport["export registerNewTool(server)"]
        ToolIndex["Import in tools/index.ts"]
        ToolReg["Called from registerTools()"]
    end
    
    subgraph "Prompt Extension"
        NewPrompt["Create prompts/new-prompt.ts"]
        PromptExport["export registerNewPrompt(server)"]
        PromptIndex["Import in prompts/index.ts"]
        PromptReg["Called from registerPrompts()"]
    end
    
    subgraph "Resource Extension"
        NewResource["Create resources/new-resource.ts"]
        ResourceExport["export registerNewResource(server)"]
        ResourceIndex["Import in resources/index.ts"]
        ResourceReg["Called from registerResources()"]
    end
    
    NewFeature --> ExportReg
    ExportReg --> UpdateIndex
    UpdateIndex --> ServerFactory
    
    NewTool --> ToolExport
    ToolExport --> ToolIndex
    ToolIndex --> ToolReg
    
    NewPrompt --> PromptExport
    PromptExport --> PromptIndex
    PromptIndex --> PromptReg
    
    NewResource --> ResourceExport
    ResourceExport --> ResourceIndex
    ResourceIndex --> ResourceReg
```

**Diagram: Extension points and registration flow**

Extension follows a three-step process:

1. **Create feature file**: Add a new file in the appropriate directory (e.g., `src/everything/tools/`) [src/everything/docs/structure.md:11]().
2. **Implement registration function**: Export a `registerX(server)` function that uses the SDK's registration APIs (e.g., `server.registerPrompt` [src/everything/docs/extension.md:17]()).
3. **Wire into index**: Import and call the registration function from the appropriate index file (e.g., `tools/index.ts` [src/everything/tools/index.ts:26-38]()).

Sources: [src/everything/tools/index.ts:1-55](), [src/everything/prompts/index.ts:1-17](), [src/everything/resources/index.ts:1-15]()

## Design Principles Summary

The Everything Server architecture embodies several key design principles:

| Principle | Implementation | Benefit |
|-----------|---------------|---------|
| **Factory Pattern** | `createServer()` centralizes configuration [src/everything/server/index.ts:35-118]() | Single source of truth for server creation |
| **Module Registration** | `registerTools()`, `registerPrompts()`, etc. [src/everything/tools/index.ts:26-38]() | Consistent extension pattern across feature types |
| **Capability Negotiation** | `registerConditionalTools()` after initialization [src/everything/server/index.ts:94-98]() | Adapts to client capabilities |
| **Session Isolation** | `Map` structures keyed by `sessionId` [src/everything/transports/streamableHttp.ts:54-57]() | Supports both single and multi-client scenarios |
| **Transport Abstraction** | Dynamic import based on CLI argument [src/everything/index.ts:7-35]() | Same server core works with stdio, SSE, HTTP |
| **Lifecycle Management** | `cleanup()` callback for session termination [src/everything/server/index.ts:109-117]() | Prevents resource leaks and dangling timers |

Sources: [src/everything/docs/architecture.md:13-28](), [src/everything/server/index.ts:35-118](), [src/everything/index.ts:1-42]()

---

# Page: Tools and Features Reference

# Tools and Features Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everything/prompts/args.ts](src/everything/prompts/args.ts)
- [src/everything/prompts/completions.ts](src/everything/prompts/completions.ts)
- [src/everything/prompts/simple.ts](src/everything/prompts/simple.ts)
- [src/everything/resources/files.ts](src/everything/resources/files.ts)
- [src/everything/resources/session.ts](src/everything/resources/session.ts)
- [src/everything/resources/templates.ts](src/everything/resources/templates.ts)
- [src/everything/tools/echo.ts](src/everything/tools/echo.ts)
- [src/everything/tools/get-annotated-message.ts](src/everything/tools/get-annotated-message.ts)
- [src/everything/tools/get-env.ts](src/everything/tools/get-env.ts)
- [src/everything/tools/get-resource-links.ts](src/everything/tools/get-resource-links.ts)
- [src/everything/tools/get-resource-reference.ts](src/everything/tools/get-resource-reference.ts)
- [src/everything/tools/get-structured-content.ts](src/everything/tools/get-structured-content.ts)
- [src/everything/tools/get-sum.ts](src/everything/tools/get-sum.ts)
- [src/everything/tools/get-tiny-image.ts](src/everything/tools/get-tiny-image.ts)
- [src/everything/tools/gzip-file-as-resource.ts](src/everything/tools/gzip-file-as-resource.ts)
- [src/everything/tools/toggle-simulated-logging.ts](src/everything/tools/toggle-simulated-logging.ts)
- [src/everything/tools/toggle-subscriber-updates.ts](src/everything/tools/toggle-subscriber-updates.ts)

</details>



## Purpose and Scope

This page provides a comprehensive reference for all tools, prompts, and resources exposed by the Everything Server. It documents the registration patterns, input schemas, and behavior of each feature. For architectural patterns and server organization, see [Architecture and Design Patterns](2.1.1). For details on Tasks, Sampling, and Elicitation implementations, see [Advanced Features](2.1.4).

## Tools Overview

The Everything Server exposes a variety of tools demonstrating the breadth of MCP capabilities. These range from simple utility functions to complex, multi-step operations involving resource registration and client callbacks.

### Tool Registration Architecture

```mermaid
graph TB
    ServerFactory["McpServer<br/>sdk/server/mcp.js"]
    RegisterTools["registerTools(server)<br/>tools/index.ts"]
    ConditionalRegistration["registerConditionalTools(server)<br/>tools/index.ts"]
    
    subgraph "Standard Registration"
        Echo["registerEchoTool<br/>src/everything/tools/echo.ts"]
        GetSum["registerGetSumTool<br/>src/everything/tools/get-sum.ts"]
        GetEnv["registerGetEnvTool<br/>src/everything/tools/get-env.ts"]
        GetImage["registerGetTinyImageTool<br/>src/everything/tools/get-tiny-image.ts"]
        GetAnnotated["registerGetAnnotatedMessageTool<br/>src/everything/tools/get-annotated-message.ts"]
        GetStructured["registerGetStructuredContentTool<br/>src/everything/tools/get-structured-content.ts"]
        GetResourceLinks["registerGetResourceLinksTool<br/>src/everything/tools/get-resource-links.ts"]
        GetResourceRef["registerGetResourceReferenceTool<br/>src/everything/tools/get-resource-reference.ts"]
        GzipFile["registerGZipFileAsResourceTool<br/>src/everything/tools/gzip-file-as-resource.ts"]
        LongRunning["registerTriggerLongRunningOperationTool<br/>src/everything/tools/trigger-long-running-operation.ts"]
        ToggleLogging["registerToggleSimulatedLoggingTool<br/>src/everything/tools/toggle-simulated-logging.ts"]
        ToggleUpdates["registerToggleSubscriberUpdatesTool<br/>src/everything/tools/toggle-subscriber-updates.ts"]
    end
    
    subgraph "Conditional Registration<br/>(Capability Gated)"
        GetRoots["registerGetRootsListTool<br/>src/everything/tools/get-roots-list.ts"]
        TriggerSampling["registerTriggerSamplingRequestTool<br/>src/everything/tools/trigger-sampling-request.ts"]
        TriggerElicit["registerTriggerElicitationRequestTool<br/>src/everything/tools/trigger-elicitation-request.ts"]
        TriggerUrlElicit["registerTriggerUrlElicitationTool<br/>src/everything/tools/trigger-url-elicitation.ts"]
        SimulateResearch["registerSimulateResearchQueryTool<br/>src/everything/tools/simulate-research-query.ts"]
        SamplingAsync["registerTriggerSamplingRequestAsyncTool<br/>src/everything/tools/trigger-sampling-request-async.ts"]
        ElicitAsync["registerTriggerElicitationRequestAsyncTool<br/>src/everything/tools/trigger-elicitation-request-async.ts"]
    end
    
    RegisterTools --> Echo
    RegisterTools --> GetSum
    RegisterTools --> GetEnv
    RegisterTools --> GetImage
    RegisterTools --> GetAnnotated
    RegisterTools --> GetStructured
    RegisterTools --> GetResourceLinks
    RegisterTools --> GetResourceRef
    RegisterTools --> GzipFile
    RegisterTools --> LongRunning
    RegisterTools --> ToggleLogging
    RegisterTools --> ToggleUpdates
    
    ConditionalRegistration --> GetRoots
    ConditionalRegistration --> TriggerSampling
    ConditionalRegistration --> TriggerElicit
    ConditionalRegistration --> TriggerUrlElicit
    ConditionalRegistration --> SimulateResearch
    ConditionalRegistration --> SamplingAsync
    ConditionalRegistration --> ElicitAsync
```

Sources: [src/everything/tools/index.ts:26-55]()

## Complete Tools Reference

| Tool Name | Input Schema | Purpose | File Location |
|-----------|-------------|---------|---------------|
| `echo` | `message: string` | Basic echo demonstration with Zod validation | [src/everything/tools/echo.ts:11-22]() |
| `get-sum` | `a: number, b: number` | Calculates sum of two numbers | [src/everything/tools/get-sum.ts:12-23]() |
| `get-env` | None | Returns all process environment variables as JSON | [src/everything/tools/get-env.ts:5-17]() |
| `get-tiny-image` | None | Returns tiny PNG MCP logo as `image` content | [src/everything/tools/get-tiny-image.ts:9-20]() |
| `get-annotated-message` | `messageType: "error"\|"success"\|"debug", includeImage?: boolean` | Demonstrates annotated content with priority/audience | [src/everything/tools/get-annotated-message.ts:18-30]() |
| `get-structured-content` | `location: "New York"\|"Chicago"\|"Los Angeles"` | Demonstrates `structuredContent` with `outputSchema` | [src/everything/tools/get-structured-content.ts:23-36]() |
| `get-resource-links` | `count: number (1-10)` | Returns multiple `resource_link` items | [src/everything/tools/get-resource-links.ts:22-34]() |
| `get-resource-reference` | `resourceType: "Text"\|"Blob", resourceId: number` | Returns concrete `resource` content block | [src/everything/tools/get-resource-reference.ts:26-37]() |
| `gzip-file-as-resource` | `name: string, data: string (URL), outputType?: "resourceLink"\|"resource"` | Fetches, compresses, registers as session resource | [src/everything/tools/gzip-file-as-resource.ts:44-56]() |
| `toggle-simulated-logging` | None | Starts/stops random-level logging for session | [src/everything/tools/toggle-simulated-logging.ts:9-20]() |
| `toggle-subscriber-updates` | None | Starts/stops resource update notifications | [src/everything/tools/toggle-subscriber-updates.ts:9-20]() |
| `trigger-url-elicitation` | `errorPath: boolean, elicitationId: string` | Tests URL-mode elicitation and error handling | [src/everything/tools/trigger-url-elicitation.ts:13-21]() |
| `simulate-research-query` | `topic: string, ambiguous: boolean` | Demonstrates experimental Tasks API (SEP-1686) | [src/everything/tools/simulate-research-query.ts:13-21]() |

### Basic Demonstration Tools

**`echo`** - Validates input using `EchoSchema` [src/everything/tools/echo.ts:6-8]() and returns the message prefixed with "Echo: ". The tool is registered by `registerEchoTool` [src/everything/tools/echo.ts:33-40]().
Sources: [src/everything/tools/echo.ts:6-8](), [src/everything/tools/echo.ts:33-40]()

**`get-sum`** - Validates two numeric inputs `a` and `b` using `GetSumSchema` [src/everything/tools/get-sum.ts:6-9]() and returns their mathematical sum. The tool is registered by `registerGetSumTool` [src/everything/tools/get-sum.ts:38-51]().
Sources: [src/everything/tools/get-sum.ts:6-9](), [src/everything/tools/get-sum.ts:38-51]()

**`get-env`** - Retrieves `process.env` and returns it as a stringified JSON block. The tool is registered by `registerGetEnvTool` [src/everything/tools/get-env.ts:28-39]().
Sources: [src/everything/tools/get-env.ts:28-39]()

**`get-tiny-image`** - Returns a small PNG MCP logo as an `image` content block. The image data is stored in `MCP_TINY_IMAGE` [src/everything/tools/get-tiny-image.ts:5-6](). The tool is registered by `registerGetTinyImageTool` [src/everything/tools/get-tiny-image.ts:33-52]().
Sources: [src/everything/tools/get-tiny-image.ts:5-6](), [src/everything/tools/get-tiny-image.ts:33-52]()

### Content and Annotation Tools

**`get-annotated-message`** - Uses the `annotations` field in `ContentBlock` to provide metadata. For example, `error` types receive a priority of `1.0` and an audience of `["user", "assistant"]`. The tool is registered by `registerGetAnnotatedMessageTool` [src/everything/tools/get-annotated-message.ts:44-95]().
Sources: [src/everything/tools/get-annotated-message.ts:44-95]()

**`get-structured-content`** - Returns weather data for a selected city. It provides both a `content` array (for backward compatibility) and a `structuredContent` object that follows the `GetStructuredContentOutputSchema` [src/everything/tools/get-structured-content.ts:16-20](). The tool is registered by `registerGetStructuredContentTool` [src/everything/tools/get-structured-content.ts:52-92]().
Sources: [src/everything/tools/get-structured-content.ts:16-20](), [src/everything/tools/get-structured-content.ts:52-92]()

### Resource Interaction Tools

**`get-resource-reference`** - Fetches a specific resource by ID and type using templates from `src/everything/resources/templates.ts`, then returns a content block of type `resource`. The `resourceType` can be `RESOURCE_TYPE_TEXT` or `RESOURCE_TYPE_BLOB` [src/everything/resources/templates.ts:10-11](). The tool is registered by `registerGetResourceReferenceTool` [src/everything/tools/get-resource-reference.ts:55-104]().
Sources: [src/everything/tools/get-resource-reference.ts:10-11](), [src/everything/tools/get-resource-reference.ts:55-104]()

**`get-resource-links`** - Dynamically generates `resource_link` content blocks. It alternates between text and blob resource URIs based on whether the resource ID is even or odd, using `textResourceUri` [src/everything/resources/templates.ts:118-119]() and `blobResourceUri` [src/everything/resources/templates.ts:126-127](). The tool is registered by `registerGetResourceLinksTool` [src/everything/tools/get-resource-links.ts:47-86]().
Sources: [src/everything/resources/templates.ts:118-119](), [src/everything/resources/templates.ts:126-127](), [src/everything/tools/get-resource-links.ts:47-86]()

**`gzip-file-as-resource`** - A complex tool that fetches data from a URL, compresses it using Node.js `zlib.gzipSync` [src/everything/tools/gzip-file-as-resource.ts:92](), and then uses `registerSessionResource` [src/everything/tools/gzip-file-as-resource.ts:101-106]() to make the result available for the remainder of the session. It supports returning either a `resourceLink` or a full `resource` object. The tool is registered by `registerGZipFileAsResourceTool` [src/everything/tools/gzip-file-as-resource.ts:73-126]().
Sources: [src/everything/tools/gzip-file-as-resource.ts:92](), [src/everything/tools/gzip-file-as-resource.ts:101-106](), [src/everything/tools/gzip-file-as-resource.ts:73-126]()

## Conditional Tool Registration

The Everything Server registers specialized tools conditionally, typically based on client capabilities established during initialization.

```mermaid
graph LR
    subgraph "Capability Check"
        CapRoots["roots"]
        CapSampling["sampling"]
        CapElicitation["elicitation"]
        CapTasks["experimental tasks"]
    end

    subgraph "Registered Tool"
        ToolRoots["get-roots-list"]
        ToolSampling["trigger-sampling-request"]
        ToolElicitation["trigger-elicitation-request"]
        ToolResearch["simulate-research-query"]
        ToolAsyncSampling["trigger-sampling-request-async"]
    end

    CapRoots --> ToolRoots
    CapSampling --> ToolSampling
    CapElicitation --> ToolElicitation
    CapTasks --> ToolResearch
    CapTasks --> ToolAsyncSampling
```

This logic is implemented in `registerConditionalTools`, which handles tools for roots, sampling, elicitation, and experimental task-based research.
Sources: [src/everything/tools/index.ts:45-55]()

### Bidirectional Task Tools
The server supports tools that trigger tasks executed by the *client*.
- **`trigger-sampling-request-async`**: Sends a sampling request to the client with task metadata. The server then polls the client's `tasks/get` endpoint until completion.
- **`trigger-elicitation-request-async`**: Sends an elicitation request that the client handles as a background task, allowing for long-running user input collection.

Sources: [src/everything/tools/trigger-sampling-request-async.ts:40-51](), [src/everything/tools/trigger-elicitation-request-async.ts:40-55]()

## Prompts Reference

The Everything Server exposes several prompts to demonstrate interaction patterns:

| Prompt Name | Arguments | Purpose | File Location |
|-------------|-----------|---------|---------------|
| `simple-prompt` | None | Basic static prompt | [src/everything/prompts/simple.ts]() |
| `args-prompt` | `city, state` | Prompt with required and optional arguments | [src/everything/prompts/args.ts]() |
| `completable-prompt` | `department, name` | Demonstrates argument autocompletion | [src/everything/prompts/completions.ts]() |
| `resource-prompt` | `resourceType, resourceId` | Embeds dynamic resources in messages | [src/everything/prompts/resource.ts]() |

## Resources Architecture

The Everything Server provides a mix of static, dynamic, and session-scoped resources.

### Resource Templates

Dynamic resources are defined in `src/everything/resources/templates.ts`, which provides helpers for generating text and binary resources.

- **`textResource`**: Generates a plaintext resource object [src/everything/resources/templates.ts:86-92]().
- **`blobResource`**: Generates a binary blob resource object [src/everything/resources/templates.ts:101-111]().

These resources are registered with the server using `server.registerResource` [src/everything/resources/templates.ts:168-190]() and `server.registerResource` [src/everything/resources/templates.ts:192-206]().
Sources: [src/everything/resources/templates.ts:86-92](), [src/everything/resources/templates.ts:101-111](), [src/everything/resources/templates.ts:168-190](), [src/everything/resources/templates.ts:192-206]()

### Session-Scoped Resources

Session resources are ephemeral and registered during tool execution (e.g., by `gzip-file-as-resource`).

- **Registration**: `registerSessionResource` (from `src/everything/resources/session.ts`) adds the resource to the server and returns a `resourceLink`.
- **URI Pattern**: Generated via `getSessionResourceURI(name)` [src/everything/resources/session.ts:6-8]().
- **Storage**: Managed per-session to ensure isolation.

Sources: [src/everything/resources/session.ts:6-8](), [src/everything/tools/gzip-file-as-resource.ts:94-106]()

## Resource Subscriptions and Notifications

The server supports resource tracking and simulated updates to demonstrate the subscription model.

```mermaid
graph TD
    Client["Client Session"]
    SubMap["Subscription State"]
    UpdateSim["Simulation Loop<br/>resources/subscriptions.ts"]
    Notify["notifications/resources/updated"]

    Client -- "Call Tool" --> ToggleTool["toggle-subscriber-updates"]
    ToggleTool -- "sessionId" --> UpdateSim
    UpdateSim -- "If active" --> Notify
    Notify -- "Push" --> Client
```

- **`toggle-subscriber-updates`**: This tool enables a 5-second pace loop that sends `notifications/resources/updated` for any resources the client is currently subscribed to via `beginSimulatedResourceUpdates` [src/everything/tools/toggle-subscriber-updates.ts:53](). The tool is registered by `registerToggleSubscriberUpdatesTool` [src/everything/tools/toggle-subscriber-updates.ts:40-63]().
Sources: [src/everything/tools/toggle-subscriber-updates.ts:53](), [src/everything/tools/toggle-subscriber-updates.ts:40-63]()

- **`toggle-simulated-logging`**: Similarly, this tool toggles a loop that sends random-leveled logs to the client using `beginSimulatedLogging` [src/everything/tools/toggle-simulated-logging.ts:50](). The tool is registered by `registerToggleSimulatedLoggingTool` [src/everything/tools/toggle-simulated-logging.ts:37-60]().
Sources: [src/everything/tools/toggle-simulated-logging.ts:50](), [src/everything/tools/toggle-simulated-logging.ts:37-60]()

---

# Page: Transport Implementations

# Transport Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everything/resources/subscriptions.ts](src/everything/resources/subscriptions.ts)
- [src/everything/server/index.ts](src/everything/server/index.ts)
- [src/everything/server/logging.ts](src/everything/server/logging.ts)
- [src/everything/transports/sse.ts](src/everything/transports/sse.ts)
- [src/everything/transports/stdio.ts](src/everything/transports/stdio.ts)
- [src/everything/transports/streamableHttp.ts](src/everything/transports/streamableHttp.ts)

</details>



This document explains the three transport mechanisms implemented by the `everything` server: **stdio**, **SSE** (Server-Sent Events), and **Streamable HTTP**. These transports demonstrate different communication patterns for Model Context Protocol (MCP) interactions, ranging from simple process-based communication to sophisticated HTTP-based sessions with resumability.

## Overview

The `everything` server implements all three MCP transport mechanisms to serve as a comprehensive reference for protocol capabilities. Each transport provides different tradeoffs between complexity, deployment flexibility, and feature support:

| Transport | Protocol | Session Management | Resumability | Primary Use Case |
|-----------|----------|-------------------|--------------|------------------|
| **stdio** | Standard I/O streams | Single session lifecycle | No | Local process integration (e.g., Claude Desktop) |
| **SSE** | HTTP + Server-Sent Events | Multiple concurrent sessions | No | Web-based clients with bidirectional communication |
| **Streamable HTTP** | HTTP POST/GET/DELETE | Multiple sessions with event store | Yes | Production deployments requiring connection resilience |

The transport implementations share a common server factory `createServer()` defined in [src/everything/server/index.ts:35-118](). This factory returns an `McpServer` instance along with a `cleanup` function to handle session-scoped resource teardown.

**Sources:** [src/everything/server/index.ts:35-118](), [src/everything/transports/stdio.ts:1-33](), [src/everything/transports/sse.ts:1-77](), [src/everything/transports/streamableHttp.ts:1-204]()

## Server Factory and Lifecycle

The `createServer` function initializes the core MCP logic, including tool registration, resource handlers, and task management.

```mermaid
graph TD
    subgraph "Server Factory: createServer()"
        [Init] --> [Reg]
        [Reg] --> [Sub]
        [Sub] --> [OnInit]
        
        [Init] ["Initialize McpServer<br/>(name, version, capabilities)"]
        [Reg] ["Register Components:<br/>Tools, Resources, Prompts"]
        [Sub] ["setSubscriptionHandlers()"]
        [OnInit] ["server.server.oninitialized handler"]
    end

    subgraph "Cleanup Lifecycle"
        [StopLog] --> [StopRes]
        [StopRes] --> [TaskClean]
        
        [StopLog] ["stopSimulatedLogging(sessionId)"]
        [StopRes] ["stopSimulatedResourceUpdates(sessionId)"]
        [TaskClean] ["taskStore.cleanup()"]
    end

    [OnInit] -.->|"sessionId available"| [Sync]
    [OnInit] -.->|"register"| [Cond]
    
    [Sync] ["syncRoots(server, sessionId)"]
    [Cond] ["registerConditionalTools(server)"]
```
**Diagram: The `createServer` factory and its associated cleanup lifecycle**

- **Post-Initialization**: The `oninitialized` hook [src/everything/server/index.ts:94-104]() handles tasks that require client capability knowledge, such as `registerConditionalTools` [src/everything/server/index.ts:97]() and `syncRoots` [src/everything/server/index.103]().
- **Cleanup**: The `cleanup` function [src/everything/server/index.ts:109-117]() stops simulated logging [src/everything/server/logging.ts:75-82]() and resource updates [src/everything/resources/subscriptions.ts:164-168]() specifically for the provided `sessionId`. It also triggers `taskStore.cleanup()` to clear timers [src/everything/server/index.ts:114]().

**Sources:** [src/everything/server/index.ts:94-117](), [src/everything/server/logging.ts:75-82](), [src/everything/resources/subscriptions.ts:164-168]()

## stdio Transport

The **stdio** transport provides the simplest implementation, communicating through standard input/output streams. It is the primary transport for local integrations where the client launches the server as a child process.

```mermaid
sequenceDiagram
    participant Process as "OS Process"
    participant Main as "main()"
    participant Transport as "StdioServerTransport"
    participant Server as "McpServer (via createServer)"

    Process->>Main: Execute node stdio.js
    Main->>Transport: new StdioServerTransport()
    Main->>Server: createServer()
    Main->>Server: server.connect(transport)
    Process->>Main: SIGINT (Ctrl+C)
    Main->>Server: server.server.close()
    Main->>Server: cleanup()
    Main->>Process: exit(0)
```
**Diagram: Lifecycle of the stdio transport from process start to SIGINT**

Key implementation details:
- **Initialization**: Creates a `StdioServerTransport` [src/everything/transports/stdio.ts:16]() and connects it to the server instance [src/everything/transports/stdio.ts:20]().
- **Cleanup**: Uses `process.on("SIGINT", ...)` [src/everything/transports/stdio.ts:23-27]() to ensure the server is closed and resource intervals are cleared before the process exits.

**Sources:** [src/everything/transports/stdio.ts:15-33]()

## SSE Transport

The **SSE** transport implements bidirectional communication over HTTP. It uses Server-Sent Events for server-to-client notifications and standard POST requests for client-to-server messages.

### Session Management
The implementation uses a `Map<string, SSEServerTransport>` [src/everything/transports/sse.ts:20-23]() to track active client sessions, where the key is the `transport.sessionId`.

| Endpoint | Method | Role | Logic |
|----------|--------|------|-------|
| `/sse` | `GET` | Session Init | Creates `SSEServerTransport`, calls `server.connect()`, and stores in map [src/everything/transports/sse.ts:26-56](). |
| `/message`| `POST` | Message Inbound | Retrieves transport from map using `sessionId` query param and calls `handlePostMessage()` [src/everything/transports/sse.ts:59-71](). |

### Lifecycle
When a client disconnects, the `server.server.onclose` handler [src/everything/transports/sse.ts:49-54]() triggers:
1. Removal of the transport from the `transports` map [src/everything/transports/sse.ts:52]().
2. Invocation of the `cleanup(sessionId)` function to stop intervals [src/everything/transports/sse.ts:53]().

**Sources:** [src/everything/transports/sse.ts:19-71]()

## Streamable HTTP Transport

The **Streamable HTTP** transport is the most advanced implementation, featuring session resumability through an event store and a unified endpoint structure.

### Event Store and Resumability
It implements an `InMemoryEventStore` [src/everything/transports/streamableHttp.ts:11-37]() to persist events for specific streams.
- **storeEvent**: Assigns a `randomUUID` to each message and stores it [src/everything/transports/streamableHttp.ts:15-19]().
- **replayEventsAfter**: Replays missed messages if a client reconnects with a `last-event-id` header [src/everything/transports/streamableHttp.ts:21-36]().

### Unified Routing
Unlike the SSE transport, Streamable HTTP uses a single `/mcp` path with different HTTP methods:

```mermaid
graph LR
    subgraph "Streamable HTTP Endpoints"
        [POST] ["POST /mcp"]
        [GET] ["GET /mcp"]
        [DELETE] ["DELETE /mcp"]
    end

    subgraph "Code Entities"
        [SHT] ["StreamableHTTPServerTransport"]
        [ES] ["InMemoryEventStore"]
        [MAP] ["transports Map"]
    end

    [POST] -->|"New Session"| [SHT]
    [POST] -->|"Message"| [MAP]
    [GET] -->|"Establish SSE"| [MAP]
    [GET] -->|"Resumability"| [ES]
    [DELETE] -->|"Terminate"| [MAP]
```
**Diagram: Streamable HTTP routing mapped to internal code entities**

- **POST /mcp**: If no `mcp-session-id` header is present, it initializes a new `StreamableHTTPServerTransport` with an `onsessioninitialized` callback [src/everything/transports/streamableHttp.ts:71-85]().
- **GET /mcp**: Used to establish the SSE stream [src/everything/transports/streamableHttp.ts:137-162](). It checks for the `last-event-id` header [src/everything/transports/streamableHttp.ts:153]() to handle reconnection.
- **DELETE /mcp**: Explicitly terminates a session by calling `transport.handleRequest` with the DELETE method [src/everything/transports/streamableHttp.ts:165-198]().

**Sources:** [src/everything/transports/streamableHttp.ts:11-198]()

## Summary of Transport Classes

| Class | Source File | Responsibility |
|-------|-------------|----------------|
| `StdioServerTransport` | `@modelcontextprotocol/sdk/server/stdio.js` | Handles `stdin`/`stdout` JSON-RPC streams [src/everything/transports/stdio.ts:3](). |
| `SSEServerTransport` | `@modelcontextprotocol/sdk/server/sse.js` | Manages SSE connection and POST message delegation [src/everything/transports/sse.ts:1](). |
| `StreamableHTTPServerTransport` | `@modelcontextprotocol/sdk/server/streamableHttp.js` | Advanced HTTP transport with resumability support [src/everything/transports/streamableHttp.ts:2](). |
| `InMemoryEventStore` | [src/everything/transports/streamableHttp.ts:11]() | Stores and replays events for Streamable HTTP [src/everything/transports/streamableHttp.ts:11](). |

**Sources:** [src/everything/transports/stdio.ts:3-16](), [src/everything/transports/sse.ts:1-40](), [src/everything/transports/streamableHttp.ts:2-11]()

---

# Page: Advanced Features (Tasks, Sampling, Elicitation)

# Advanced Features (Tasks, Sampling, Elicitation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everything/docs/features.md](src/everything/docs/features.md)
- [src/everything/server/roots.ts](src/everything/server/roots.ts)
- [src/everything/tools/get-roots-list.ts](src/everything/tools/get-roots-list.ts)
- [src/everything/tools/simulate-research-query.ts](src/everything/tools/simulate-research-query.ts)
- [src/everything/tools/trigger-elicitation-request-async.ts](src/everything/tools/trigger-elicitation-request-async.ts)
- [src/everything/tools/trigger-elicitation-request.ts](src/everything/tools/trigger-elicitation-request.ts)
- [src/everything/tools/trigger-long-running-operation.ts](src/everything/tools/trigger-long-running-operation.ts)
- [src/everything/tools/trigger-sampling-request-async.ts](src/everything/tools/trigger-sampling-request-async.ts)
- [src/everything/tools/trigger-sampling-request.ts](src/everything/tools/trigger-sampling-request.ts)

</details>



This document covers the Everything Server's implementation of advanced MCP protocol features that enable bidirectional communication between servers and clients. These features extend beyond the basic tool/resource/prompt primitives to support server-initiated requests, long-running operations, and complex workflows.

The primary advanced features are:
- **Sampling**: Server requests LLM to generate text.
- **Elicitation**: Server requests user input through structured dialogs or URLs.
- **Tasks (SEP-1686)**: Asynchronous operations with status tracking and progress updates.
- **Roots Protocol**: Dynamic discovery of client-side workspace directories.

---

## Sampling Requests

Sampling enables MCP servers to request LLM text generation from the client. The server sends a prompt to the client, which executes it against the LLM and returns the generated response. This allows servers to leverage LLM capabilities during tool execution.

### Capability Detection

Sampling tools are conditionally registered based on client capabilities:

```typescript
const clientCapabilities = server.server.getClientCapabilities() || {};
const clientSupportsSampling: boolean =
  clientCapabilities.sampling !== undefined;
```
Sources: [src/everything/tools/trigger-sampling-request.ts:47-49]()

### Synchronous Sampling

The `trigger-sampling-request` tool demonstrates basic sampling without task support:

| Parameter | Type | Description |
|-----------|------|-------------|
| `prompt` | string | The prompt to send to the LLM |
| `maxTokens` | number | Maximum tokens to generate (default: 100) |

**Request Structure:**

```typescript
const request: CreateMessageRequest = {
  method: "sampling/createMessage",
  params: {
    messages: [
      {
        role: "user",
        content: {
          type: "text",
          text: `Resource ${name} context: ${prompt}`,
        },
      },
    ],
    systemPrompt: "You are a helpful test server.",
    maxTokens,
    temperature: 0.7,
  },
};
```
Sources: [src/everything/tools/trigger-sampling-request.ts:61-77]()

The request is sent using `extra.sendRequest()` and awaits the synchronous response:

```typescript
const result = await extra.sendRequest(
  request,
  CreateMessageResultSchema
);
```
Sources: [src/everything/tools/trigger-sampling-request.ts:80-83]()

### Sampling Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "Everything Server"
    participant LLM as "Language Model"
    
    Client->>Server: "tools/call" ("trigger-sampling-request")
    
    Note over Server: "Check getClientCapabilities().sampling"
    
    Server->>Client: "sampling/createMessage" ({messages, systemPrompt, maxTokens})
    
    Client->>LLM: "Execute prompt"
    LLM-->>Client: "Generated text"
    
    Client-->>Server: "CreateMessageResult" ({role, content, model})
    
    Server-->>Client: "CallToolResult" (Formatted LLM response)
```
Sources: [src/everything/tools/trigger-sampling-request.ts:45-97]()

---

## Elicitation Requests

Elicitation enables servers to request structured input from users through dialog forms or browser-based URL flows.

### Capability Detection

Elicitation tools check client capabilities before registration:

```typescript
const clientCapabilities = server.server.getClientCapabilities() || {};
const clientSupportsElicitation: boolean =
  clientCapabilities.elicitation !== undefined;
```
Sources: [src/everything/tools/trigger-elicitation-request.ts:41-43]()

### Elicitation Schema

The Everything Server demonstrates comprehensive field types in its elicitation schema:

| Field Type | JSON Schema Type | Purpose |
|------------|-----------------|---------|
| String | `type: "string"` | Text input |
| Boolean | `type: "boolean"` | Checkbox agreement |
| Integer | `type: "integer"` | Numeric input with `minimum`/`maximum` |
| Number | `type: "number"` | Floating-point input |
| Email | `format: "email"` | Email validation |
| URI | `format: "uri"` | URL/URI validation |
| Date | `format: "date"` | Date picker |
| Single-select Enum | `enum: [...]` | Dropdown selection |
| Multi-select Enum | `type: "array", items: {enum: [...]}` | Multi-checkbox |
| Titled Enum | `oneOf: [{const, title}, ...]` | Labeled options |

Sources: [src/everything/tools/trigger-elicitation-request.ts:59-168]()

### URL Elicitation (Error Path vs Request Path)

The `trigger-url-elicitation` tool demonstrates two ways to direct users to a browser:

1.  **Request Path**: Sends `elicitation/create` with `mode: "url"` and awaits completion. [src/everything/docs/features.md:26]()
2.  **Error Path**: Throws `UrlElicitationRequiredError` (MCP error `-32042`). This signals the client to handle a prerequisite URL before retrying the tool call. [src/everything/docs/features.md:26]()

### Elicitation Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "Everything Server"
    participant User as "End User"
    
    Client->>Server: "tools/call" ("trigger-elicitation-request")
    
    Server->>Client: "elicitation/create" ({message, requestedSchema})
    
    Client->>User: "Display form dialog"
    
    User-->>Client: "Fill form and submit"
    
    Client-->>Server: "ElicitResult" ({action, content?})
    
    alt "action === accept"
        Server-->>Client: "Return user data"
    else "action === decline / cancel"
        Server-->>Client: "User declined/cancelled"
    end
```
Sources: [src/everything/tools/trigger-elicitation-request.ts:47-168](), [src/everything/docs/features.md:25-26]()

---

## Tasks API (SEP-1686)

The Tasks API enables long-running operations that don't block tool execution. Instead of returning immediate results, task-enabled tools return a `taskId` that clients poll for status updates.

### Task Lifecycle

```mermaid
stateDiagram-v2
    [*] --> working: "Client calls tools/call with task=true"
    
    working --> input_required: "Server needs user input"
    working --> completed: "Processing complete"
    working --> failed: "Error occurred"
    working --> cancelled: "Client cancels"
    
    input_required --> working: "Input received"
    
    completed --> [*]: "Client calls tasks/result"
    failed --> [*]: "Terminal state"
    cancelled --> [*]: "Terminal state"
```
Sources: [src/everything/tools/simulate-research-query.ts:84-159]()

### Demo Tool: simulate-research-query

The `simulate-research-query` tool demonstrates the complete task lifecycle with multi-stage processing.

**Background Processing:**
The `runResearchProcess` function manages state transitions. If clarification is needed, it sends an `elicitation/create` request with `{ relatedTask: { taskId } }`. This queues the request in the task message queue, which is delivered through the `tasks/result` stream when the client calls it during an `input_required` state.
Sources: [src/everything/tools/simulate-research-query.ts:87-119]()

### Implementation Components
The server advertises task support via specific capabilities and utilizes specialized store classes for lifecycle management:
*   **Capabilities**: `tasks.list`, `tasks.cancel`, `tasks.requests.tools.call`. [src/everything/docs/features.md:63]()
*   **Task Store**: `InMemoryTaskStore` handles task state and metadata. [src/everything/docs/features.md:64]()
*   **Message Queue**: `InMemoryTaskMessageQueue` manages bidirectional requests associated with tasks. [src/everything/docs/features.md:65]()

---

## Bidirectional Tasks

MCP Tasks are bidirectional: both servers and clients can act as task executors.

### Task Direction Matrix

| Direction | Request Type | Task Executor | Demo Tool |
|-----------|--------------|---------------|-----------|
| Client → Server | `tools/call` | Server | `simulate-research-query` |
| Server → Client | `sampling/createMessage` | Client | `trigger-sampling-request-async` |
| Server → Client | `elicitation/create` | Client | `trigger-elicitation-request-async` |

Sources: [src/everything/tools/trigger-sampling-request-async.ts:43-50](), [src/everything/tools/trigger-elicitation-request-async.ts:31-37]()

### Server-to-Client Task Flow

When the server sends a request with task metadata, the client can execute it asynchronously:

1.  **Server sends request**: Includes `params.task` with a `ttl`. [src/everything/tools/trigger-sampling-request-async.ts:75-82]()
2.  **Client returns CreateTaskResult**: Server validates the response using a union of the direct result and the task object. [src/everything/tools/trigger-sampling-request-async.ts:102-122]()
3.  **Server polls client**: Server calls `tasks/get` on the client until a terminal status is reached. [src/everything/tools/trigger-sampling-request-async.ts:159-168]()
4.  **Server retrieves result**: Server calls `tasks/result` on the client. [src/everything/tools/trigger-sampling-request-async.ts:209-218]()

---

## Roots Protocol

The Roots protocol allows servers to discover workspace directories or filesystem roots provided by the client.

### Implementation: syncRoots

The `syncRoots` function in `roots.ts` manages the synchronization lifecycle:
- Checks for `clientCapabilities.roots`. [src/everything/server/roots.ts:32-33]()
- Sets up a notification handler for `RootsListChangedNotificationSchema`. [src/everything/server/roots.ts:78-81]()
- Caches roots in a `Map<string | undefined, Root[]>` keyed by `sessionId`. [src/everything/server/roots.ts:8-11]()

### Roots Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "Everything Server"
    participant RootsMap as "roots (Map)"
    
    Server->>Client: "listRoots()"
    Client-->>Server: "{ roots: Root[] }"
    Server->>RootsMap: "set(sessionId, roots)"
    
    Note over Client, Server: "Client adds a new folder to workspace"
    
    Client->>Server: "notifications/roots/list_changed"
    Server->>Client: "listRoots()"
    Client-->>Server: "Updated roots list"
    Server->>RootsMap: "set(sessionId, roots)"
```
Sources: [src/everything/server/roots.ts:31-90](), [src/everything/tools/get-roots-list.ts:37-49]()

---

## Code Entity Mapping

| Code Entity | Location | Purpose |
|-------------|----------|---------|
| `registerTriggerSamplingRequestTool` | [src/everything/tools/trigger-sampling-request.ts:45]() | Sync sampling registration |
| `registerTriggerElicitationRequestTool` | [src/everything/tools/trigger-elicitation-request.ts:39]() | Sync elicitation registration |
| `registerTriggerSamplingRequestAsyncTool` | [src/everything/tools/trigger-sampling-request-async.ts:51]() | Async sampling (Client task) |
| `registerTriggerElicitationRequestAsyncTool` | [src/everything/tools/trigger-elicitation-request-async.ts:40]() | Async elicitation (Client task) |
| `runResearchProcess` | [src/everything/tools/simulate-research-query.ts:55]() | Background research task logic |
| `syncRoots` | [src/everything/server/roots.ts:31]() | Roots protocol synchronization |
| `registerTriggerLongRunningOperationTool` | [src/everything/tools/trigger-long-running-operation.ts:42]() | Progress notification demo |
| `registerTriggerUrlElicitationTool` | [src/everything/docs/features.md:26]() | URL elicitation & error path demo |

Sources: [src/everything/tools/trigger-sampling-request.ts](), [src/everything/tools/trigger-elicitation-request.ts](), [src/everything/tools/trigger-sampling-request-async.ts](), [src/everything/tools/trigger-elicitation-request-async.ts](), [src/everything/tools/simulate-research-query.ts](), [src/everything/server/roots.ts](), [src/everything/tools/trigger-long-running-operation.ts](), [src/everything/docs/features.md]()

---

# Page: Filesystem Server

# Filesystem Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everything/README.md](src/everything/README.md)
- [src/filesystem/README.md](src/filesystem/README.md)
- [src/filesystem/__tests__/startup-validation.test.ts](src/filesystem/__tests__/startup-validation.test.ts)
- [src/filesystem/index.ts](src/filesystem/index.ts)
- [src/filesystem/tsconfig.json](src/filesystem/tsconfig.json)
- [src/memory/README.md](src/memory/README.md)
- [src/sequentialthinking/README.md](src/sequentialthinking/README.md)

</details>



The Filesystem Server is a TypeScript-based MCP reference implementation that provides secure file and directory operations with dynamic access control. It demonstrates best practices for implementing security boundaries in MCP servers through path validation and integration with the MCP Roots protocol. This server is part of the practical utility servers category, providing real functionality while serving as a reference for security patterns.

For implementation details of specific filesystem tools, see [Filesystem Tools Reference](#2.2.2). For the underlying security mechanisms, see [Security Model and Access Control](#2.2.1).

Sources: [src/filesystem/index.ts:1-148](), [src/filesystem/README.md:1-5]()

## Server Architecture

The Filesystem Server follows the standard MCP server pattern with a modular architecture that separates concerns between tool registration, security validation, and protocol handling.

### Core Components

```mermaid
graph TB
    subgraph "Server Entry Point"
        Entry["index.ts<br/>Main Server Module"]
        Args["Command-line Arguments<br/>process.argv"]
        InitDirs["Initial Allowed Directories<br/>allowedDirectories array"]
    end
    
    subgraph "MCP Server Framework"
        McpServer["McpServer<br/>@modelcontextprotocol/sdk"]
        Transport["StdioServerTransport<br/>stdio communication"]
        ToolRegistry["Tool Registration<br/>server.registerTool()"]
    end
    
    subgraph "Core Modules"
        Lib["lib.ts<br/>Core Operations"]
        PathUtils["path-utils.ts<br/>normalizePath, expandHome"]
        RootsUtils["roots-utils.ts<br/>getValidRootDirectories"]
    end
    
    subgraph "Security Layer"
        Validate["validatePath()<br/>Security validation"]
        SetAllowed["setAllowedDirectories()<br/>Global state management"]
    end
    
    subgraph "Filesystem Operations"
        Read["readFileContent()<br/>readFileAsBase64Stream()"]
        Write["writeFileContent()<br/>applyFileEdits()"]
        Dir["Directory Operations<br/>fs.readdir, fs.mkdir"]
        Search["searchFilesWithValidation()"]
        Stats["getFileStats()"]
    end
    
    subgraph "Roots Protocol"
        RootsHandler["RootsListChangedNotificationSchema<br/>Notification Handler"]
        UpdateRoots["updateAllowedDirectoriesFromRoots()<br/>Dynamic updates"]
        OnInit["server.oninitialized<br/>Initial roots fetch"]
    end
    
    Entry --> Args
    Args --> InitDirs
    Entry --> McpServer
    McpServer --> Transport
    McpServer --> ToolRegistry
    
    ToolRegistry --> Validate
    Validate --> Lib
    Lib --> PathUtils
    
    ToolRegistry --> Read
    ToolRegistry --> Write
    ToolRegistry --> Dir
    ToolRegistry --> Search
    ToolRegistry --> Stats
    
    InitDirs --> SetAllowed
    SetAllowed --> Validate
    
    McpServer --> RootsHandler
    McpServer --> OnInit
    RootsHandler --> UpdateRoots
    OnInit --> UpdateRoots
    UpdateRoots --> RootsUtils
    UpdateRoots --> SetAllowed
```

The server architecture consists of several layers:

- **Server Entry Point**: Handles command-line argument parsing and initial directory setup [src/filesystem/index.ts:32-90]().
- **MCP Framework**: Provides protocol implementation through `McpServer` and `StdioServerTransport` [src/filesystem/index.ts:3-4, 163-168]().
- **Security Layer**: Centralizes path validation and allowed directory management via `setAllowedDirectories` [src/filesystem/index.ts:28, 93]().
- **Core Modules**: Implements filesystem operations and utility functions across multiple files [src/filesystem/index.ts:15-29]().
- **Roots Protocol**: Handles dynamic directory updates from MCP clients using `RootsListChangedNotificationSchema` [src/filesystem/index.ts:7]().

Sources: [src/filesystem/index.ts:1-168](), [src/filesystem/README.md:14-62]()

## Allowed Directories and Access Control

The server implements a dual-mode access control system where allowed directories can be configured via command-line arguments or dynamically through the MCP Roots protocol. All filesystem operations are restricted to paths within these allowed directories.

### Directory Configuration Flow

```mermaid
graph TB
    subgraph "Startup Phase"
        Args["Command-line Args<br/>process.argv.slice(2)"]
        ExpandHome["expandHome()<br/>~/ expansion"]
        Resolve["path.resolve()<br/>fs.realpath()"]
        NormPath["normalizePath()<br/>Standardization"]
        InitArray["allowedDirectories: string[]<br/>Initial state"]
    end
    
    subgraph "Initialization Phase"
        ClientInit["Client Initialize Request<br/>capabilities.roots"]
        CheckRoots{"Client Supports<br/>Roots?"}
        ListRoots["server.listRoots()<br/>Request client roots"]
        ValidateRoots["getValidRootDirectories()<br/>Validate root URIs"]
        UpdateAllowed["updateAllowedDirectoriesFromRoots()<br/>Replace allowed dirs"]
    end
    
    subgraph "Runtime Phase"
        RootsChanged["roots/list_changed<br/>Notification"]
        RootsHandler["RootsListChangedNotificationSchema<br/>Handler"]
        RequestRoots["server.listRoots()<br/>Fetch updated roots"]
        DynamicUpdate["updateAllowedDirectoriesFromRoots()<br/>Runtime replacement"]
    end
    
    subgraph "Validation Layer"
        SetGlobal["setAllowedDirectories()<br/>lib.ts global state"]
        ValidatePath["validatePath(path)<br/>Security check"]
        Operations["File Operations<br/>read/write/list/etc"]
    end
    
    Args --> ExpandHome
    ExpandHome --> Resolve
    Resolve --> NormPath
    NormPath --> InitArray
    InitArray --> SetGlobal
    
    ClientInit --> CheckRoots
    CheckRoots -->|Yes| ListRoots
    CheckRoots -->|No| SetGlobal
    ListRoots --> ValidateRoots
    ValidateRoots --> UpdateAllowed
    UpdateAllowed --> SetGlobal
    
    RootsChanged --> RootsHandler
    RootsHandler --> RequestRoots
    RequestRoots --> ValidateRoots
    ValidateRoots --> DynamicUpdate
    DynamicUpdate --> SetGlobal
    
    SetGlobal --> ValidatePath
    ValidatePath --> Operations
```

### Command-line Configuration

Allowed directories are specified as positional arguments when starting the server [src/filesystem/index.ts:32-39]():

```typescript
const args = process.argv.slice(2);
// Usage: mcp-server-filesystem [allowed-directory] [additional-directories...]
```

Each directory undergoes normalization:
1. **Home expansion**: `~` is expanded to the user's home directory via `expandHome()` [src/filesystem/index.ts:47]().
2. **Absolute resolution**: Relative paths are resolved to absolute paths [src/filesystem/index.ts:49]().
3. **Symlink resolution**: Symlinks are resolved to real paths for security using `fs.realpath` [src/filesystem/index.ts:53](). This handles platform-specific behaviors, such as macOS `/tmp` resolving to `/private/tmp` [src/filesystem/index.ts:43-57]().
4. **Path normalization**: Paths are normalized to a standard format via `normalizePath` [src/filesystem/index.ts:49, 54]().

The server validates that all directories exist and are accessible at startup via `fs.stat` [src/filesystem/index.ts:70-82]().

### Roots Protocol Integration

When a client supports the Roots protocol, the server's behavior changes:

1. **Initial Roots Fetch**: On initialization, the server requests roots from the client.
2. **Complete Replacement**: Client-provided roots completely replace any command-line directories [src/filesystem/README.md:27]().
3. **Dynamic Updates**: The server handles `notifications/roots/list_changed` and refetches roots [src/filesystem/README.md:49-50]().

If the server starts without command-line directories and the client doesn't support roots (or provides empty roots), the server will throw an error during initialization [src/filesystem/README.md:29]().

Sources: [src/filesystem/index.ts:32-93](), [src/filesystem/README.md:14-62]()

## Security Validation

All filesystem operations pass through the `validatePath()` function, which enforces security boundaries by validating that requested paths fall within allowed directories.

### Path Validation Mechanism

```mermaid
graph TB
    subgraph "Tool Invocation"
        ToolCall["Tool Call<br/>e.g., read_text_file"]
        PathArg["args.path<br/>User-provided path"]
    end
    
    subgraph "Path Validation"
        Validate["validatePath(path)<br/>Security check"]
        ExpandUser["expandHome()<br/>Expand ~/"]
        AbsPath["path.resolve()<br/>Make absolute"]
        RealPath["fs.realpath()<br/>Resolve symlinks"]
        NormPath["normalizePath()<br/>Standardize format"]
        
        CheckAllowed{"Path within<br/>allowedDirectories?"}
        Authorized["Return validated path"]
        SecurityError["Throw Error<br/>'Access denied'"]
    end
    
    subgraph "Global State"
        AllowedDirs["allowedDirectories: string[]<br/>lib.ts global"]
    end
    
    subgraph "Filesystem Operation"
        FsOperation["fs.readFile()<br/>fs.writeFile()<br/>etc."]
        Success["Return result"]
    end
    
    ToolCall --> PathArg
    PathArg --> Validate
    Validate --> ExpandUser
    ExpandUser --> AbsPath
    AbsPath --> RealPath
    RealPath --> NormPath
    NormPath --> CheckAllowed
    
    AllowedDirs --> CheckAllowed
    
    CheckAllowed -->|Within allowed| Authorized
    CheckAllowed -->|Outside allowed| SecurityError
    
    Authorized --> FsOperation
    FsOperation --> Success
```

The validation process implements defense-in-depth by resolving symbolic links to prevent traversal attacks and performing boundary checks against the `allowedDirectories` array. Every tool handler invokes `validatePath()` before performing operations [src/filesystem/index.ts:192]().

Sources: [src/filesystem/index.ts:15-29, 192](), [src/filesystem/README.md:56-62]()

## Tool Implementation Pattern

The server registers filesystem tools following a consistent pattern with Zod schema validation and comprehensive error handling.

### Tool Registration Architecture

```mermaid
graph TB
    subgraph "Schema Definitions"
        ReadSchema["ReadTextFileArgsSchema<br/>z.object()"]
        WriteSchema["WriteFileArgsSchema<br/>z.object()"]
        EditSchema["EditFileArgsSchema<br/>z.object()"]
        DirSchema["ListDirectoryArgsSchema<br/>z.object()"]
        SearchSchema["SearchFilesArgsSchema<br/>z.object()"]
    end
    
    subgraph "Tool Registration"
        Register["server.registerTool()"]
        ToolName["Tool name string"]
        Metadata["Tool metadata<br/>title, description"]
        InputSchema["inputSchema<br/>Zod schema.shape"]
        OutputSchema["outputSchema<br/>Zod schema"]
        Annotations["annotations<br/>readOnlyHint, etc."]
        Handler["Handler function<br/>async (args) => result"]
    end
    
    subgraph "Handler Implementation"
        ValidateCall["validatePath(args.path)<br/>Security check"]
        CoreOp["Core Operation<br/>readFileContent()<br/>writeFileContent()<br/>etc."]
        Format["Format Result<br/>content: [{type, text}]<br/>structuredContent"]
        Return["Return CallToolResult"]
    end
    
    subgraph "Error Handling"
        TryCatch["try/catch blocks"]
        ErrorFormat["Error message<br/>instanceof Error check"]
    end
    
    ReadSchema --> Register
    WriteSchema --> Register
    EditSchema --> Register
    DirSchema --> Register
    SearchSchema --> Register
    
    Register --> ToolName
    Register --> Metadata
    Register --> InputSchema
    Register --> OutputSchema
    Register --> Annotations
    Register --> Handler
    
    Handler --> ValidateCall
    ValidateCall --> CoreOp
    CoreOp --> Format
    Format --> Return
    
    Handler --> TryCatch
    TryCatch --> ErrorFormat
```

### Example: read_text_file Tool

The `read_text_file` tool demonstrates the standard pattern:

1. **Schema Definition** [src/filesystem/index.ts:96-100]():
   - `path`: string (required)
   - `tail`: optional number for last N lines
   - `head`: optional number for first N lines

2. **Tool Registration** [src/filesystem/index.ts:213-227]():
   - Comprehensive description and input schema using `ReadTextFileArgsSchema`.
   - Includes `readOnlyHint: true` annotation.

3. **Handler Implementation** [src/filesystem/index.ts:191-211]():
   - Path validation via `validatePath()`.
   - Mutual exclusion check for head/tail.
   - Conditional operation (full read vs. `tailFile` vs. `headFile`).
   - Returns both `content` (array) and `structuredContent` (object) to ensure schema compliance for clients [src/filesystem/index.ts:208-209]().

Sources: [src/filesystem/index.ts:96-227](), [src/filesystem/README.md:69-77]()

## Tool Categories and Operations

The server's tools are organized into functional categories:

### Read Operations

| Tool | Purpose | Key Features |
|------|---------|-------------|
| `read_text_file` | Read file as text | Supports `head`/`tail` parameters [src/filesystem/index.ts:191-211](). |
| `read_media_file` | Read binary files | Base64 encoding; detects image/audio MIME types [src/filesystem/index.ts:173-186, 230-272](). |
| `read_multiple_files` | Batch file reading | Uses `ReadMultipleFilesArgsSchema` [src/filesystem/index.ts:106-111](). |
| `get_file_info` | File metadata | Returns size, times, and permissions [src/filesystem/index.ts:404-416](). |

### Write Operations

| Tool | Purpose | Key Features |
|------|---------|-------------|
| `write_file` | Create/overwrite file | Uses `writeFileContent` [src/filesystem/index.ts:300-313](). |
| `edit_file` | Selective edits | Supports `dryRun` for diff previews [src/filesystem/index.ts:316-340](). |

### Directory Operations

| Tool | Purpose | Key Features |
|------|---------|-------------|
| `create_directory` | Create directory | Idempotent directory creation [src/filesystem/index.ts:343-356](). |
| `list_directory` | List contents | Basic directory listing with type prefixes [src/filesystem/index.ts:359-372](). |
| `list_directory_with_sizes` | List with sizes | Sorting by name or size; summary statistics [src/filesystem/index.ts:375-392](). |
| `directory_tree` | Recursive tree | JSON structure with exclusion patterns [src/filesystem/index.ts:419-432](). |

### File Management Operations

| Tool | Purpose | Key Features |
|------|---------|-------------|
| `move_file` | Move/rename | Source and destination validation [src/filesystem/index.ts:395-401](). |
| `search_files` | Pattern search | Glob matching via `searchFilesWithValidation` [src/filesystem/index.ts:435-448](). |

Sources: [src/filesystem/index.ts:15-448](), [src/filesystem/README.md:67-177]()

## Tool Annotations

The server implements MCP ToolAnnotations to provide clients with semantic hints about tool behavior [src/filesystem/README.md:178-206]().

### Annotation Semantics

```mermaid
graph LR
    subgraph "Read-Only Tools"
        ReadOnly["readOnlyHint: true<br/>No state changes"]
        ReadTools["read_text_file<br/>read_media_file<br/>read_multiple_files<br/>list_directory<br/>list_directory_with_sizes<br/>directory_tree<br/>search_files<br/>get_file_info<br/>list_allowed_directories"]
    end
    
    subgraph "Write Tools - Idempotent"
        Idempotent["idempotentHint: true<br/>Safe to retry"]
        IdempTools["create_directory<br/>write_file"]
    end
    
    subgraph "Write Tools - Non-Idempotent"
        NonIdemp["idempotentHint: false<br/>May fail on retry"]
        NonIdempTools["edit_file<br/>move_file"]
    end
    
    subgraph "Destructive Operations"
        Destructive["destructiveHint: true<br/>Data loss possible"]
        DestructTools["write_file<br/>edit_file"]
    end
    
    ReadOnly --> ReadTools
    Idempotent --> IdempTools
    NonIdemp --> NonIdempTools
    Destructive --> DestructTools
```

The mapping ensures clients can distinguish read-only tools from write-capable tools and understand which operations are destructive or idempotent [src/filesystem/README.md:180-187]().

Sources: [src/filesystem/README.md:178-206]()

## Binary File Handling

The server implements stream-based binary file reading for efficient memory usage when handling media files.

### Base64 Stream Encoding

The `readFileAsBase64Stream()` function provides memory-efficient binary file handling [src/filesystem/index.ts:173-186]():

```mermaid
graph LR
    subgraph "Stream Processing"
        File["File on Disk"]
        Stream["createReadStream(filePath)"]
        Chunks["Buffer[] chunks"]
        Concat["Buffer.concat(chunks)"]
        Encode["toString('base64')"]
        Result["Base64 String"]
    end
    
    subgraph "Event Handlers"
        DataEvent["'data' event<br/>Accumulate chunk"]
        EndEvent["'end' event<br/>Resolve promise"]
        ErrorEvent["'error' event<br/>Reject promise"]
    end
    
    File --> Stream
    Stream --> DataEvent
    DataEvent --> Chunks
    Stream --> EndEvent
    Chunks --> Concat
    Concat --> Encode
    Encode --> Result
    Stream --> ErrorEvent
```

The `read_media_file` tool uses this function to return base64-encoded data with MIME type detection. It handles image and audio files specifically, falling back to an embedded `resource` for other types to ensure compliance with the MCP content-block schema [src/filesystem/README.md:78-83]().

Sources: [src/filesystem/index.ts:173-186](), [src/filesystem/README.md:78-83]()

## Configuration and Deployment

The server can be deployed using Docker or npm/npx with appropriate directory configuration.

### Deployment Methods

1. **Command-line Arguments**: Specify allowed directories as positional arguments when starting the server [src/filesystem/README.md:19-22]().
2. **MCP Roots**: Dynamically update allowed directories via client roots [src/filesystem/README.md:24-32]().

The server validates directory accessibility on startup and will exit with an error if ALL specified directories are inaccessible [src/filesystem/index.ts:85-88]().

Sources: [src/filesystem/index.ts:84-88](), [src/filesystem/README.md:14-62](), [src/filesystem/__tests__/startup-validation.test.ts:76-85]()

---

# Page: Security Model and Access Control

# Security Model and Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [src/filesystem/__tests__/directory-tree.test.ts](src/filesystem/__tests__/directory-tree.test.ts)
- [src/filesystem/__tests__/path-utils.test.ts](src/filesystem/__tests__/path-utils.test.ts)
- [src/filesystem/__tests__/path-validation.test.ts](src/filesystem/__tests__/path-validation.test.ts)
- [src/filesystem/__tests__/roots-utils.test.ts](src/filesystem/__tests__/roots-utils.test.ts)
- [src/filesystem/path-utils.ts](src/filesystem/path-utils.ts)
- [src/filesystem/path-validation.ts](src/filesystem/path-validation.ts)
- [src/filesystem/roots-utils.ts](src/filesystem/roots-utils.ts)

</details>



## Overview

The Filesystem Server implements a defense-in-depth security architecture that controls file system access for LLM clients. The security model enforces:

- **Directory access control** via `allowedDirectories` (configured through command-line or the MCP Roots protocol).
- **Path validation** through `validatePath()` with normalization and boundary checking [src/filesystem/lib.ts:99-140]().
- **Symlink resolution** via `fs.realpath()` to prevent escape attacks [src/filesystem/lib.ts:116-121]().
- **Atomic operations** using `{flag: 'wx'}` and atomic rename to prevent race conditions [src/filesystem/lib.ts:161-185]().
- **Cross-platform path handling** through `normalizePath()` and `expandHome()` [src/filesystem/path-utils.ts:39-112,119-124]().

**Sources:** [src/filesystem/index.ts:1-168](), [src/filesystem/lib.ts:1-200](), [src/filesystem/path-utils.ts:1-124]()

## Security Architecture Overview

**Diagram: Filesystem Security Validation Pipeline**

```mermaid
graph TD
    subgraph "Client Request Processing"
        RequestedPath["Requested Path"] --> expandHome["expandHome()"]
        expandHome --> pathResolve["path.resolve()"]
    end
    
    subgraph "Path Validation Pipeline"
        pathResolve --> normalizePath["normalizePath()"]
        normalizePath --> isPathWithinAllowed["isPathWithinAllowedDirectories()"]
        isPathWithinAllowed --> PathAllowed{Path in<br/>allowedDirectories?}
        PathAllowed -->|No| AccessDenied["throw Error:<br/>Access outside allowed"]
        PathAllowed -->|Yes| fsRealpath["fs.realpath()"]
    end
    
    subgraph "Symlink Resolution and Final Validation"
        fsRealpath --> FileExists{File Exists?}
        FileExists -->|Yes| CheckRealpath["Validate realpath<br/>against allowedDirectories"]
        FileExists -->|No| CheckParent["Validate parent<br/>directory realpath"]
        CheckRealpath --> TargetAllowed{Target in<br/>allowedDirectories?}
        CheckParent --> ParentAllowed{Parent in<br/>allowedDirectories?}
        TargetAllowed -->|No| SymlinkDenied["throw Error:<br/>Symlink target denied"]
        TargetAllowed -->|Yes| ReturnRealPath["Return validated<br/>real path"]
        ParentAllowed -->|No| ParentDenied["throw Error:<br/>Parent outside allowed"]
        ParentAllowed -->|Yes| ReturnOriginalPath["Return validated<br/>original path"]
    end
    
    subgraph "File Operations Layer"
        ReturnRealPath --> AtomicOps["Atomic Operations"]
        ReturnOriginalPath --> AtomicOps
        AtomicOps --> WriteWithFlag["writeFile({flag: 'wx'})"]
        AtomicOps --> AtomicRename["fs.rename() for overwrites"]
    end
```

The security pipeline consists of four stages: (1) path normalization, (2) boundary validation against `allowedDirectories`, (3) symlink resolution with `fs.realpath()`, and (4) atomic file operations.

**Sources:** [src/filesystem/lib.ts:99-140](), [src/filesystem/lib.ts:161-185](), [src/filesystem/path-validation.ts:5-86]()

## Directory Access Control

The security model enforces whitelist-based access control through the `allowedDirectories` state. All filesystem operations validate paths against this list before execution.

### Access Control Initialization Methods

The server supports two methods for configuring `allowedDirectories`:

| Method | Priority | Dynamic Updates | Configuration Point |
|--------|----------|-----------------|-------------------|
| Command-line arguments | Initial setup | No | [src/filesystem/index.ts:32-90]() |
| MCP Roots protocol | Runtime | Yes via `RootsListChangedNotificationSchema` | [src/filesystem/index.ts:16, 712-733]() |

During startup, the server resolves symlinks for provided arguments to ensure validation against "real" paths [src/filesystem/index.ts:51-60](). It also filters for accessible directories, exiting if none are valid [src/filesystem/index.ts:70-88]().

**Sources:** [src/filesystem/index.ts:32-93](), [src/filesystem/roots-utils.ts:52-77]()

### Global State Management

The `allowedDirectories` array is maintained in `lib.ts` as a module-level variable [src/filesystem/lib.ts:11]() and accessed through these functions:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `setAllowedDirectories(dirs)` | Replace `allowedDirectories` array | [src/filesystem/lib.ts:14-16]() |
| `getAllowedDirectories()` | Retrieve current whitelist | [src/filesystem/lib.ts:19-21]() |
| `validatePath(requestedPath)` | Validate path and return real path | [src/filesystem/lib.ts:99-140]() |

The `setAllowedDirectories()` function is called at three key points:
1. Initial setup from command-line arguments [src/filesystem/index.ts:93]().
2. After initial roots fetch during `oninitialized` [src/filesystem/index.ts:725]().
3. On runtime updates via `roots/list_changed` notification [src/filesystem/index.ts:706]().

**Sources:** [src/filesystem/lib.ts:11-21](), [src/filesystem/index.ts:93, 706, 725]()

### Directory Boundary Enforcement

The `isPathWithinAllowedDirectories()` function enforces boundaries by checking if the normalized path is within the allowed list [src/filesystem/path-validation.ts:50-86]().

**Diagram: Path Boundary Validation in isPathWithinAllowedDirectories()**

```mermaid
graph TD
    InputPath["Input Path (normalizedPath)"] --> CheckLoop["isPathWithinAllowedDirectories(normalizedPath, allowedDirectories)"]
    CheckLoop --> ForLoop["for (const allowedDir of allowedDirectories)"]
    ForLoop --> NormalizeAllowedDir["path.resolve(path.normalize(allowedDir))"]
    NormalizeAllowedDir --> IsAbsoluteAllowed{Is allowedDir absolute?}
    IsAbsoluteAllowed -->|No| SkipInvalidAllowedDir["Skip (throw Error)"]
    IsAbsoluteAllowed -->|Yes| ExactMatch{normalizedPath ===<br/>normalizedDir?}
    ExactMatch -->|Yes| Allowed["Return true"]
    ExactMatch -->|No| RootDirCheck{normalizedDir === path.sep?}
    RootDirCheck -->|Yes| PathStartsWithSep{normalizedPath.startsWith(path.sep)?}
    PathStartsWithSep -->|Yes| Allowed
    PathStartsWithSep -->|No| NextDir["Continue to next allowedDir"]
    RootDirCheck -->|No| WindowsDriveCheck{On Windows AND<br/>normalizedDir is drive root (e.g., C:\)?}
    WindowsDriveCheck -->|Yes| DriveMatch{normalizedPath on same drive<br/>AND starts with normalizedDir?}
    DriveMatch -->|Yes| Allowed
    DriveMatch -->|No| NextDir
    WindowsDriveCheck -->|No| PrefixCheck{normalizedPath.startsWith(<br/>normalizedDir + path.sep)?}
    
    PrefixCheck -->|Yes| Allowed
    PrefixCheck -->|No| NextDir
    NextDir --> ForLoop
    ForLoop --> NoMatch{All directories<br/>checked?}
    NoMatch -->|Yes| Denied["Return false"]
```

**Validation Examples:**

| Input Path | Allowed Directory | Result | Validation Logic |
|------------|------------------|--------|------------------|
| `/home/user/project/src/file.js` | `/home/user/project` | ✓ Allowed | `normalizedPath.startsWith(normalizedDir + path.sep)` |
| `/home/user/project` | `/home/user/project` | ✓ Allowed | `normalizedPath === normalizedDir` |
| `/home/user/project2` | `/home/user/project` | ✗ Denied | Prefix vulnerability check (missing separator) |
| `C:\Users\project\file.txt` | `C:\Users\project` | ✓ Allowed | `normalizedPath.startsWith(normalizedDir + path.sep)` (on Windows) |
| `C:\` | `C:\` | ✓ Allowed | `normalizedPath === normalizedDir` (on Windows) |
| `C:\Users\file.txt` | `C:\` | ✓ Allowed | `normalizedPath` on same drive and starts with `normalizedDir` (on Windows) |

**Sources:** [src/filesystem/path-validation.ts:50-86](), [src/filesystem/lib.ts:108-111](), [src/filesystem/__tests__/path-validation.test.ts:63-70, 144-153]()

## Cross-Platform Path Normalization

The `path-utils.ts` module handles the complexities of cross-platform path normalization, including special handling for Windows, Unix, and WSL (Windows Subsystem for Linux) environments.

### `normalizePath()` Function

The `normalizePath()` function [src/filesystem/path-utils.ts:39-112]() performs several crucial steps:
1.  **Removes surrounding quotes and whitespace** [src/filesystem/path-utils.ts:41]().
2.  **Preserves WSL paths** (e.g., `/mnt/c/`) as they are valid Linux paths even on Windows [src/filesystem/path-utils.ts:46-53, 97-103]().
3.  **Converts Unix-style Windows paths** (e.g., `/c/`) to Windows format (e.g., `C:\`) *only if* running on Windows [src/filesystem/path-utils.ts:61-63, 106-110]().
4.  **Normalizes backslashes** and handles UNC paths (`\\server\share`) [src/filesystem/path-utils.ts:66-78]().
5.  **Uses Node's `path.normalize`** for `.` and `..` segment resolution [src/filesystem/path-utils.ts:87]().
6.  **Ensures drive letters are capitalized** on Windows [src/filesystem/path-utils.ts:98-99]().
7.  **Converts forward slashes to backslashes** on Windows for consistency [src/filesystem/path-utils.ts:106-108]().

### `convertToWindowsPath()` Function

This helper function [src/filesystem/path-utils.ts:9-32]() specifically focuses on converting paths to Windows format when appropriate:
-   It explicitly **leaves WSL paths unchanged** [src/filesystem/path-utils.ts:11-15]().
-   It converts Unix-style Windows paths (`/c/`) to `C:\` format, but only when `process.platform === 'win32'` [src/filesystem/path-utils.ts:19-23]().
-   It ensures standard Windows paths use backslashes [src/filesystem/path-utils.ts:26-28]().

### `expandHome()` Function

The `expandHome()` function [src/filesystem/path-utils.ts:119-124]() expands `~/` or `~` to the user's home directory, providing convenience while maintaining security by resolving to an absolute path.

**Sources:** [src/filesystem/path-utils.ts:9-32, 39-112, 119-124](), [src/filesystem/__tests__/path-utils.test.ts:5-62, 65-170]()

## MCP Roots Protocol Integration

The Filesystem Server implements the MCP Roots protocol, enabling clients to dynamically provide the list of directories the server is permitted to access.

### Roots Protocol Workflow

**Diagram: MCP Roots Protocol Sequence**

```mermaid
sequenceDiagram
    participant Client
    participant Server as "Filesystem Server<br/>(index.ts)"
    participant State as "allowedDirectories<br/>(lib.ts)"
    
    Note over Client,State: Initialization Phase
    Client->>Server: initialize request
    Server->>Server: oninitialized callback
    Server->>Client: listRoots() request
    Client-->>Server: response: {roots: Root[]}
    Server->>Server: getValidRootDirectories(roots)
    Server->>State: setAllowedDirectories(validDirs)
    
    Note over Client,State: Runtime Updates
    Client->>Server: roots/list_changed notification
    Server->>Client: listRoots() request
    Client-->>Server: response: {roots: Root[]}
    Server->>State: setAllowedDirectories(validDirs)
```

**Sources:** [src/filesystem/index.ts:699-733](), [src/filesystem/roots-utils.ts:52-77]()

### Roots Processing and Validation

The `getValidRootDirectories` function in `roots-utils.ts` converts root URI specifications into normalized, validated directory paths [src/filesystem/roots-utils.ts:52-77]().

| Component | Implementation | Role |
|-----------|----------------|------|
| `parseRootUri` | [src/filesystem/roots-utils.ts:13-25]() | Converts `file://` URIs or plain paths to absolute paths, expanding `~` and resolving symlinks via `fs.realpath()`. |
| `fs.realpath` | [src/filesystem/roots-utils.ts:20]() | Resolves symlinks in the root definition for security, ensuring the canonical path is used. |
| `fs.stat` | [src/filesystem/roots-utils.ts:65]() | Verifies the path exists and is a directory, preventing non-directory roots. |
| `formatDirectoryError` | [src/filesystem/roots-utils.ts:34-40]() | Provides consistent error logging for invalid roots. |

**Sources:** [src/filesystem/roots-utils.ts:13-77](), [src/filesystem/__tests__/roots-utils.test.ts:8-81]()

## Path Validation Pipeline

The `validatePath()` function implements a multi-stage validation pipeline. Each tool calls this before file operations to prevent traversal and symlink attacks.

**Diagram: validatePath() Multi-Stage Pipeline**

```mermaid
flowchart TD
    subgraph "Stage 1: Path Normalization"
        UserInput["User Input Path"] --> ExpandHome["expandHome()"]
        ExpandHome --> PathResolve["path.resolve() / resolveRelativePath...()"]
        PathResolve --> NormalizePath["normalizePath()"]
    end
    
    subgraph "Stage 2: Boundary Validation"
        NormalizePath --> CheckBoundaries["isPathWithinAllowedDirectories()"]
        CheckBoundaries --> WithinBoundaries{Path matches any<br/>allowed directory?}
        WithinBoundaries -->|No| Error1["throw Error: Access denied"]
        WithinBoundaries -->|Yes| ProceedToRealpath["Proceed to realpath resolution"]
    end
    
    subgraph "Stage 3: Symlink Resolution"
        ProceedToRealpath --> FsRealpath["fs.realpath(absolute)"]
        FsRealpath --> FileExists{File/directory<br/>exists?}
        FileExists -->|Yes| ValidateTarget["Check normalizedReal against allowed"]
        FileExists -->|No| ValidateParent["Check normalizedParent against allowed"]
    end
    
    subgraph "Stage 4: Final Validation"
        ValidateTarget --> TargetAllowed{Target in<br/>allowed?}
        ValidateParent --> ParentDirAllowed{Parent in<br/>allowed?}
        TargetAllowed -->|No| Error2["throw Error: Symlink target denied"]
        TargetAllowed -->|Yes| ReturnRealPath["Return realPath"]
        ParentDirAllowed -->|No| Error3["throw Error: Parent denied"]
        ParentDirAllowed -->|Yes| ReturnOriginalPath["Return absolute"]
    end
```

**Sources:** [src/filesystem/lib.ts:99-140](), [src/filesystem/lib.ts:76-96]()

## Attack Prevention Mechanisms

### Path Traversal Protection
The `normalizePath` function standardizes separators and resolves `..` segments using Node's `path.normalize` [src/filesystem/path-utils.ts:39-112](). Boundary checks in `isPathWithinAllowedDirectories` use a trailing separator check (`path.sep`) to prevent "prefix vulnerabilities" (e.g., `/home/user/project2` matching `/home/user/project`) [src/filesystem/path-validation.ts:80-82](). Null bytes (`\x00`) are also explicitly rejected in paths to prevent injection attacks [src/filesystem/path-validation.ts:23-25, 47-49]().

### Symlink Attack Prevention
The server resolves symlinks using `fs.realpath()` during validation [src/filesystem/lib.ts:116](). If the resolved path points outside `allowedDirectories`, access is denied [src/filesystem/lib.ts:118-120](). For new files, the server validates the parent directory's real path [src/filesystem/lib.ts:126-133](). This ensures that even if a symlink is created within an allowed directory, it cannot be used to access content outside the allowed scope.

### Race Condition Protection (TOCTOU)
The `writeFileContent` function implements a two-phase atomic write [src/filesystem/lib.ts:161-185]():
1. It first attempts to write with the `wx` flag (exclusive creation) [src/filesystem/lib.ts:165](). This fails if the file already exists, preventing accidental overwrites.
2. If the file exists (`EEXIST`), it writes to a random temporary file [src/filesystem/lib.ts:171-173]().
3. It then uses `fs.rename()` to atomically replace the target file [src/filesystem/lib.ts:174](). This ensures that the file is either fully written or not at all, preventing partial writes or corrupted files due to race conditions.

**Sources:** [src/filesystem/lib.ts:161-185](), [src/filesystem/path-utils.ts:39-112](), [src/filesystem/path-validation.ts:23-25, 47-49, 50-86]()

---

# Page: Filesystem Tools Reference

# Filesystem Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/filesystem/__tests__/directory-tree.mcp-sdk.test.ts](src/filesystem/__tests__/directory-tree.mcp-sdk.test.ts)
- [src/filesystem/__tests__/lib.test.ts](src/filesystem/__tests__/lib.test.ts)
- [src/filesystem/__tests__/nested-parents.test.ts](src/filesystem/__tests__/nested-parents.test.ts)
- [src/filesystem/__tests__/startup-validation.test.ts](src/filesystem/__tests__/startup-validation.test.ts)
- [src/filesystem/__tests__/structured-content.test.ts](src/filesystem/__tests__/structured-content.test.ts)
- [src/filesystem/__tests__/unicode-paths.test.ts](src/filesystem/__tests__/unicode-paths.test.ts)
- [src/filesystem/index.ts](src/filesystem/index.ts)
- [src/filesystem/lib.ts](src/filesystem/lib.ts)
- [src/filesystem/tsconfig.json](src/filesystem/tsconfig.json)

</details>



This document provides a complete reference for all tools exposed by the Filesystem Server. Each tool's input schemas, output formats, annotations, and implementation details are documented here.

For an overview of the Filesystem Server's purpose and architecture, see [Filesystem Server](#2.2). For details on security validation and access control mechanisms, see [Security Model and Access Control](#2.2.1).

## Tool Categories and Organization

The Filesystem Server exposes 14 tools organized into functional categories. All tools enforce path validation through `validatePath()` and operate only within allowed directories.

```mermaid
graph TB
    subgraph "Read Operations"
        read_text_file["read_text_file<br/>Text content with optional head/tail"]
        read_media_file["read_media_file<br/>Base64 encoded binary data"]
        read_multiple_files["read_multiple_files<br/>Batch read with error handling"]
        read_file_deprecated["read_file<br/>(Deprecated)"]
    end
    
    subgraph "Write Operations"
        write_file["write_file<br/>Create or overwrite file"]
        edit_file["edit_file<br/>Pattern-based edits with diff"]
    end
    
    subgraph "Directory Operations"
        create_directory["create_directory<br/>Recursive directory creation"]
        list_directory["list_directory<br/>Basic listing"]
        list_directory_with_sizes["list_directory_with_sizes<br/>Detailed listing with sorting"]
        directory_tree["directory_tree<br/>Recursive JSON structure"]
        move_file["move_file<br/>Move or rename"]
    end
    
    subgraph "Search and Metadata"
        search_files["search_files<br/>Glob pattern search"]
        get_file_info["get_file_info<br/>File metadata"]
        list_allowed_directories["list_allowed_directories<br/>Access control info"]
    end
    
    Client["MCP Client"] --> read_text_file
    Client --> write_file
    Client --> create_directory
    Client --> search_files
    
    read_text_file --> validatePath["validatePath function"]
    write_file --> validatePath
    create_directory --> validatePath
    
    validatePath --> allowedDirectories["allowedDirectories array<br/>Security boundary"]
```
Sources: [src/filesystem/index.ts:188-684](), [src/filesystem/README.md:67-177]()

## Tool Registration Pattern

All tools follow a consistent registration pattern using the MCP SDK's `McpServer` class and `registerTool` method with Zod schema validation.

```mermaid
graph LR
    subgraph "Tool Definition Pattern"
        ToolName["Tool Name<br/>(e.g., 'read_text_file')"]
        Metadata["Metadata Object<br/>title, description<br/>inputSchema, outputSchema<br/>annotations"]
        Handler["Handler Function<br/>async (args) => CallToolResult"]
    end
    
    subgraph "Schema Validation"
        ZodSchema["Zod Schema<br/>(e.g., ReadTextFileArgsSchema)"]
        TypeInference["TypeScript Type<br/>z.infer<typeof Schema>"]
    end
    
    subgraph "Execution Flow"
        validatePath_call["validatePath(args.path)"]
        Operation["File System Operation<br/>(fs.readFile, fs.writeFile, etc.)"]
        Response["CallToolResult<br/>content + structuredContent"]
    end
    
    McpServer["server.registerTool()"] --> ToolName
    ToolName --> Metadata
    ToolName --> Handler
    
    ZodSchema --> Metadata
    ZodSchema --> TypeInference
    TypeInference --> Handler
    
    Handler --> validatePath_call
    validatePath_call --> Operation
    Operation --> Response
```
Each tool registration follows this pattern from [src/filesystem/index.ts:213-247]():
- Define Zod schema (e.g., `ReadTextFileArgsSchema`) [src/filesystem/index.ts:96-100]()
- Register with `server.registerTool(name, metadata, handler)` [src/filesystem/index.ts:213]()
- Handler validates path, performs operation, returns structured result [src/filesystem/index.ts:191-211]()

Sources: [src/filesystem/index.ts:96-161](), [src/filesystem/index.ts:213-247]()

## Read-Only Tools

### read_text_file

Reads complete file contents as UTF-8 text with optional line range filtering.

**Input Schema:** [src/filesystem/index.ts:96-100]()
```typescript
{
  path: string,
  tail?: number,  // Returns last N lines
  head?: number   // Returns first N lines
}
```

**Behavior:**
- Cannot specify both `head` and `tail` simultaneously [src/filesystem/index.ts:194-196]()
- Always treats file as text regardless of extension [src/filesystem/README.md:77]()
- If `tail` specified, calls `tailFile(validPath, args.tail)` [src/filesystem/index.ts:200]()
- If `head` specified, calls `headFile(validPath, args.head)` [src/filesystem/index.ts:202]()
- Otherwise, calls `readFileContent(validPath)` [src/filesystem/index.ts:204]()

**Annotations:** `readOnlyHint: true` [src/filesystem/index.ts:225]()

**Implementation:** [src/filesystem/index.ts:191-211](), [src/filesystem/index.ts:213-227]()

### read_media_file

Reads binary files (images, audio) and returns Base64-encoded data with MIME type detection.

**Input Schema:** [src/filesystem/index.ts:102-104]()
```typescript
{
  path: string
}
```

**MIME Type Mapping:** [src/filesystem/index.ts:267-272]()
| Extension | MIME Type |
|-----------|-----------|
| `.png` | `image/png` |
| `.jpg`, `.jpeg` | `image/jpeg` |
| `.gif` | `image/gif` |
| `.webp` | `image/webp` |
| `.mp3` | `audio/mpeg` |
| `.wav` | `audio/wav` |
| `.ogg` | `audio/ogg` |
| `.flac` | `audio/flac` |
| Other | `application/octet-stream` |

**Output Type:** `"image"`, `"audio"`, or `"resource"` (fallback for arbitrary binary data) [src/filesystem/index.ts:267-272](), [src/filesystem/README.md:85]().

**Implementation Details:**
- Uses `readFileAsBase64Stream()` for memory-efficient streaming [src/filesystem/index.ts:173-186]()
- Reads file as buffers, concatenates, then encodes to Base64 [src/filesystem/index.ts:180-182]()
- Returns content item with `{ type, data, mimeType }` [src/filesystem/index.ts:275]()

Sources: [src/filesystem/index.ts:173-186](), [src/filesystem/index.ts:229-279](), [src/filesystem/README.md:80-87]()

### read_multiple_files

Batch reads multiple files with per-file error handling.

**Input Schema:** [src/filesystem/index.ts:106-111]()
```typescript
{
  paths: string[]  // Minimum 1 path required
}
```

**Behavior:**
- Processes all paths with `Promise.all()` [src/filesystem/index.ts:297]()
- Individual file failures don't stop overall operation [src/filesystem/README.md:91]()
- Failed reads return error message in format: `${filePath}: Error - ${errorMessage}` [src/filesystem/index.ts:308]()
- Successful reads return: `${filePath}:\n${content}\n` [src/filesystem/index.ts:305]()
- Results joined with `\n---\n` separator [src/filesystem/index.ts:312]()

**Use Case:** Efficient for analyzing or comparing multiple files simultaneously.

**Implementation:** [src/filesystem/index.ts:281-318]()

Sources: [src/filesystem/index.ts:281-318](), [src/filesystem/README.md:88-92]()

### read_file (Deprecated)

Deprecated alias for `read_text_file`. Uses identical handler function `readTextFileHandler`.

**Migration:** Use `read_text_file` instead.

Sources: [src/filesystem/index.ts:191-211](), [src/filesystem/index.ts:213-227]()

## Write Operations

### write_file

Creates new file or completely overwrites existing file.

**Input Schema:** [src/filesystem/index.ts:113-116]()
```typescript
{
  path: string,
  content: string
}
```

**Behavior:**
- Validates path, then calls `writeFileContent(validPath, args.content)` [src/filesystem/index.ts:337]()
- No confirmation prompt for overwrites [src/filesystem/README.md:94]()
- Employs atomic rename or exclusive creation flags to prevent symlink attacks [src/filesystem/lib.ts:163-180]().

**Annotations:** 
- `readOnlyHint: false` [src/filesystem/index.ts:340]()
- `idempotentHint: true` (same args produce same result) [src/filesystem/index.ts:341]()
- `destructiveHint: true` (overwrites existing files) [src/filesystem/index.ts:342]()

**Warning:** Use with caution as it silently overwrites existing files.

Sources: [src/filesystem/index.ts:320-344](), [src/filesystem/README.md:93-98](), [src/filesystem/lib.ts:161-185]()

### edit_file

Performs pattern-based edits with search-and-replace operations and optional diff preview.

**Input Schema:** [src/filesystem/index.ts:118-127]()
```typescript
{
  path: string,
  edits: Array<{
    oldText: string,  // Must match exactly
    newText: string   // Replacement text
  }>,
  dryRun?: boolean  // Default: false
}
```

**Features:**
- Line-based and multi-line content matching [src/filesystem/README.md:102]()
- Whitespace normalization with indentation preservation [src/filesystem/README.md:103]()
- Multiple simultaneous edits with correct positioning [src/filesystem/README.md:104]()
- Git-style diff output with context [src/filesystem/README.md:106]()
- Preview changes with `dryRun: true` [src/filesystem/README.md:107]()

**Best Practice:** Always use `dryRun: true` first to preview changes before applying. [src/filesystem/README.md:115]()

**Implementation:**
- Calls `applyFileEdits(validPath, args.edits, args.dryRun)` [src/filesystem/index.ts:367]()
- Returns detailed diff showing changes made [src/filesystem/index.ts:368]()

**Annotations:**
- `readOnlyHint: false` [src/filesystem/index.ts:369]()
- `idempotentHint: false` (re-applying can fail or double-apply) [src/filesystem/index.ts:370]()
- `destructiveHint: true` [src/filesystem/index.ts:371]()

Sources: [src/filesystem/index.ts:346-373](), [src/filesystem/README.md:99-116]()

## Directory Operations

### create_directory

Creates directory with recursive parent creation.

**Input Schema:** [src/filesystem/index.ts:129-131]()
```typescript
{
  path: string
}
```

**Behavior:**
- Validates path, then calls `fs.mkdir(validPath, { recursive: true })` [src/filesystem/index.ts:392]()
- Succeeds silently if directory already exists [src/filesystem/README.md:121]()
- Creates all parent directories as needed [src/filesystem/README.md:120]()

**Annotations:**
- `idempotentHint: true` (re-creating same directory is no-op) [src/filesystem/index.ts:397]()
- `destructiveHint: false` (doesn't destroy existing data) [src/filesystem/index.ts:398]()

Sources: [src/filesystem/index.ts:375-399](), [src/filesystem/README.md:117-122]()

### list_directory

Basic directory listing with file/directory type indicators.

**Input Schema:** [src/filesystem/index.ts:133-135]()
```typescript
{
  path: string
}
```

**Output Format:** [src/filesystem/README.md:124]()
```
[FILE] filename.txt
[DIR] subdirectory
```

**Implementation:**
- Reads with `fs.readdir(validPath, { withFileTypes: true })` [src/filesystem/index.ts:418]()
- Maps entries to formatted strings with `[FILE]` or `[DIR]` prefix [src/filesystem/index.ts:420]()

Sources: [src/filesystem/index.ts:401-427](), [src/filesystem/README.md:123-126]()

### list_directory_with_sizes

Enhanced directory listing with file sizes and sorting options.

**Input Schema:** [src/filesystem/index.ts:137-140]()
```typescript
{
  path: string,
  sortBy?: "name" | "size"  // Default: "name"
}
```

**Output Includes:**
- Entry name with type indicator [src/filesystem/README.md:128]()
- File size (human-readable format via `formatSize()`) [src/filesystem/index.ts:484]()
- Summary statistics: total files, directories, combined size [src/filesystem/README.md:133]()

**Sorting:**
- `"name"`: Alphabetical by name (default) [src/filesystem/index.ts:471]()
- `"size"`: Descending by size [src/filesystem/index.ts:474-475]()

**Implementation Details:**
- Retrieves stats for each entry with `Promise.all()` [src/filesystem/index.ts:450]()
- Calculates totals: files, directories, combined size [src/filesystem/index.ts:489-491]()
- Formats sizes using `formatSize()` helper [src/filesystem/index.ts:484]()

Sources: [src/filesystem/index.ts:429-506](), [src/filesystem/README.md:127-134]()

### directory_tree

Generates recursive JSON tree structure of directory contents.

**Input Schema:** [src/filesystem/index.ts:142-145]()
```typescript
{
  path: string,
  excludePatterns?: string[]  // Glob patterns
}
```

**Output Structure:** [src/filesystem/README.md:157-162]()
```typescript
interface TreeEntry {
  name: string,
  type: "file" | "directory",
  children?: TreeEntry[]  // Only for directories
}
```

**Exclusion Pattern Matching:**
- Supports glob patterns with `minimatch` [src/filesystem/index.ts:541-547]()
- Patterns can match exact names, paths, or use wildcards [src/filesystem/README.md:155]()
- Applies to both files and directories

**Output Format:** JSON with 2-space indentation [src/filesystem/index.ts:569]()

Sources: [src/filesystem/index.ts:508-576](), [src/filesystem/README.md:151-164]()

### move_file

Moves or renames files and directories.

**Input Schema:** [src/filesystem/index.ts:147-150]()
```typescript
{
  source: string,
  destination: string
}
```

**Behavior:**
- Validates both source and destination paths [src/filesystem/index.ts:595-596]()
- Calls `fs.rename(validSourcePath, validDestPath)` [src/filesystem/index.ts:597]()
- Fails if destination already exists [src/filesystem/README.md:140]()
- Works across directories and for simple renaming [src/filesystem/README.md:136]()

**Annotations:**
- `idempotentHint: false` (repeating usually errors) [src/filesystem/index.ts:603]()
- `destructiveHint: false` (move operation, not deletion) [src/filesystem/index.ts:604]()

Sources: [src/filesystem/index.ts:578-605](), [src/filesystem/README.md:135-141]()

## Search and Metadata Tools

### search_files

Recursively searches for files/directories matching glob patterns.

**Input Schema:** [src/filesystem/index.ts:152-156]()
```typescript
{
  path: string,
  pattern: string,  // Glob pattern (e.g., "*.txt", "**/*.js")
  excludePatterns?: string[]
}
```

**Pattern Syntax:**
- `*.ext`: Match files in current directory [src/filesystem/README.md:148]()
- `**/*.ext`: Match files in all subdirectories [src/filesystem/README.md:148]()
- Glob-style pattern matching via `minimatch` [src/filesystem/index.ts:14]()

**Implementation:**
- Calls `searchFilesWithValidation(validPath, args.pattern, allowedDirectories, { excludePatterns })` [src/filesystem/index.ts:627]()
- Returns full paths to matches, or "No matches found" [src/filesystem/index.ts:628]()

Sources: [src/filesystem/index.ts:607-634](), [src/filesystem/README.md:142-150]()

### get_file_info

Retrieves detailed file/directory metadata.

**Input Schema:** [src/filesystem/index.ts:158-160]()
```typescript
{
  path: string
}
```

**Returned Information:** [src/filesystem/README.md:169-174]()
- Size
- Creation time
- Modified time
- Access time
- Type (file/directory)
- Permissions

**Implementation:**
- Calls `getFileStats(validPath)` [src/filesystem/index.ts:653]()
- Formats as key-value pairs [src/filesystem/index.ts:654-656]()

Sources: [src/filesystem/index.ts:636-662](), [src/filesystem/README.md:165-175]()

### list_allowed_directories

Returns current allowed directories for the server.

**Input Schema:** None (empty object)

**Output:** [src/filesystem/index.ts:678-681]()
```
Allowed directories:
/path/to/allowed/dir1
/path/to/allowed/dir2
```

**Use Case:** Understanding access boundaries before attempting file operations.

**Implementation:** Simply returns `allowedDirectories` array joined with newlines [src/filesystem/index.ts:678]()

Sources: [src/filesystem/index.ts:664-684](), [src/filesystem/README.md:176-181]()

## Tool Annotations Summary

The server sets MCP `ToolAnnotations` to communicate tool behavior characteristics to clients.

| Tool | readOnlyHint | idempotentHint | destructiveHint | Notes |
|------|--------------|----------------|-----------------|-------|
| `read_text_file` | `true` | – | – | Pure read operation |
| `read_media_file` | `true` | – | – | Pure read operation |
| `read_multiple_files` | `true` | – | – | Pure read operation |
| `read_file` (deprecated) | `true` | – | – | Pure read operation |
| `list_directory` | `true` | – | – | Pure read operation |
| `list_directory_with_sizes` | `true` | – | – | Pure read operation |
| `directory_tree` | `true` | – | – | Pure read operation |
| `search_files` | `true` | – | – | Pure read operation |
| `get_file_info` | `true` | – | – | Pure read operation |
| `list_allowed_directories` | `true` | – | – | Pure read operation |
| `create_directory` | `false` | `true` | `false` | Re-creating same directory is no-op |
| `write_file` | `false` | `true` | `true` | Overwrites existing files without warning |
| `edit_file` | `false` | `false` | `true` | Re-applying edits can fail or double-apply |
| `move_file` | `false` | `false` | `false` | Move/rename only; repeat usually errors |

**Annotation Semantics:**
- `readOnlyHint: true` – Tool does not modify filesystem state [src/filesystem/README.md:187]()
- `idempotentHint: true` – Safe to retry with same arguments (same result) [src/filesystem/README.md:188]()
- `destructiveHint: true` – May overwrite or heavily mutate existing data [src/filesystem/README.md:189]()

Note: `idempotentHint` and `destructiveHint` are only meaningful when `readOnlyHint` is `false` (per MCP specification).

Sources: [src/filesystem/index.ts:194-663](), [src/filesystem/README.md:182-209]()

## Schema Validation Flow

```mermaid
graph TB
    ClientRequest["Client Tool Call<br/>{name, arguments}"]
    
    subgraph "MCP SDK Validation Layer"
        ZodValidation["Zod Schema Validation<br/>(e.g., ReadTextFileArgsSchema.parse)"]
        TypeError["Type Error<br/>Invalid arguments"]
    end
    
    subgraph "Handler Execution"
        Handler["Tool Handler Function<br/>async (args: z.infer<Schema>)"]
        PathValidation["validatePath(args.path)"]
        SecurityError["Security Error<br/>Path outside allowed directories"]
        Operation["File System Operation"]
        OperationError["Operation Error<br/>(ENOENT, EACCES, etc.)"]
        Success["CallToolResult<br/>content + structuredContent"]
    end
    
    ClientRequest --> ZodValidation
    ZodValidation -->|Invalid| TypeError
    ZodValidation -->|Valid| Handler
    Handler --> PathValidation
    PathValidation -->|Unauthorized| SecurityError
    PathValidation -->|Authorized| Operation
    Operation -->|Error| OperationError
    Operation -->|Success| Success
    
    Success --> ClientResponse["Client receives structured result"]
    TypeError --> ClientResponse
    SecurityError --> ClientResponse
    OperationError --> ClientResponse
```

**Validation Stages:**

1. **Schema Validation** [src/filesystem/index.ts:96-160]()
   - Zod validates argument types and constraints.
   - Example: `ReadTextFileArgsSchema` ensures `path` is string, `head`/`tail` are optional numbers [src/filesystem/index.ts:96-100]().

2. **Path Validation** [src/filesystem/index.ts:192](), [src/filesystem/index.ts:249]()
   - `validatePath()` checks against `allowedDirectories`.
   - Resolves symlinks and normalizes paths [src/filesystem/index.ts:45-67]().
   - Handles Unicode path equivalency and ambiguity [src/filesystem/lib.ts:100-138](), [src/filesystem/__tests__/unicode-paths.test.ts:20-48]().
   - Allows creation of paths with multiple missing ancestors [src/filesystem/__tests__/nested-parents.test.ts:25-28]().
   - Throws error if path escapes allowed boundaries.

3. **Operation Execution**
   - Calls Node.js `fs` module functions or library helpers like `readFileContent` [src/filesystem/index.ts:22]().
   - Handles filesystem errors (permission denied, file not found, etc.).

Sources: [src/filesystem/index.ts:96-161](), [src/filesystem/index.ts:191-211](), [src/filesystem/index.ts:45-67](), [src/filesystem/lib.ts:100-138](), [src/filesystem/__tests__/unicode-paths.test.ts:20-48](), [src/filesystem/__tests__/nested-parents.test.ts:25-28]()

## Common Response Patterns

All tools return `CallToolResult` with consistent structure:

```typescript
{
  content: [
    { type: "text", text: string }
    // OR for media
    { type: "image" | "audio" | "resource", data: string, mimeType: string }
  ],
  structuredContent: { content: string }
}
```

**Text Response Example** [src/filesystem/index.ts:207-210]():
```typescript
return {
  content: [{ type: "text" as const, text: content }],
  structuredContent: { content }
};
```

**Media Response Example** [src/filesystem/index.ts:274-277]():
```typescript
return {
  content: [{ type: "image", data: base64String, mimeType: "image/png" }],
  structuredContent: { content: "Successfully read media file" }
};
```

Both `content` and `structuredContent` fields are included for compatibility with different MCP client implementations. To ensure compliance with specific client schemas, `structuredContent.content` is returned as a string rather than an array [src/filesystem/__tests__/structured-content.test.ts:11-17]().

Sources: [src/filesystem/index.ts:207-210](), [src/filesystem/index.ts:274-277](), [src/filesystem/index.ts:313-316](), [src/filesystem/__tests__/structured-content.test.ts:11-17]()

---

# Page: Git Server

# Git Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fetch/README.md](src/fetch/README.md)
- [src/git/README.md](src/git/README.md)
- [src/git/pyproject.toml](src/git/pyproject.toml)
- [src/time/README.md](src/time/README.md)

</details>



## Purpose and Scope

The Git Server provides Model Context Protocol tools for reading, searching, and manipulating Git repositories programmatically via LLMs. This server is implemented in Python and demonstrates secure repository operations with path validation and command injection prevention [src/git/README.md:1-10]().

This document covers the server's architecture, Python implementation, and high-level overview of its capabilities. For detailed information on:
- Individual Git operations and tools, see [Git Operations and Tools](#2.3.1)
- Security mechanisms and validation, see [Security and Path Validation](#2.3.2)
- Repository discovery patterns, see [Repository Discovery and Roots](#2.3.3)

For other reference servers (Filesystem, Fetch, etc.), see [Reference Servers Overview](#2).

**Sources:** [src/git/README.md:1-10]()

## Architecture Overview

The Git Server is built on the MCP Python SDK and provides 12 Git operation tools through a unified server interface [src/git/README.md:15-101](). The architecture follows a command-pattern dispatch model where tool invocations are validated, routed to appropriate Git operations, and return structured results.

### Server Component Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        Main["main()<br/>mcp_server_git:main"]
        CLI["CLI Parser<br/>Click commands"]
    end
    
    subgraph "Server Core<br/>server.py"
        Serve["serve(repository)<br/>Async server function"]
        Server["Server('mcp-git')<br/>MCP Server instance"]
        ListTools["@server.list_tools()<br/>Tool registration"]
        CallTool["@server.call_tool()<br/>Tool dispatch handler"]
    end
    
    subgraph "Tool Definitions<br/>src/mcp_server_git/server.py"
        Models["Pydantic Models<br/>GitStatus, GitDiff,<br/>GitCommit, etc."]
        Enum["GitTools Enum<br/>Tool name constants"]
    end
    
    subgraph "Git Operations<br/>src/mcp_server_git/server.py"
        StatusOp["git_status(repo)"]
        DiffOp["git_diff(repo, target)"]
        CommitOp["git_commit(repo, msg)"]
        BranchOp["git_create_branch(repo)"]
        ShowOp["git_show(repo, rev)"]
        Others["+ 7 more operations"]
    end
    
    subgraph "Security Layer<br/>src/mcp_server_git/server.py"
        Validate["validate_repo_path()<br/>Path validation"]
        InjectionCheck["BadName rejection<br/>Flag injection prevention"]
    end
    
    subgraph "External Dependencies"
        GitPython["gitpython.Repo<br/>Git command wrapper"]
        MCP_SDK["mcp.Server<br/>Protocol implementation"]
    end
    
    Main --> CLI
    CLI --> Serve
    Serve --> Server
    Server --> ListTools
    Server --> CallTool
    ListTools --> Models
    CallTool --> Validate
    CallTool --> GitPython
    Validate --> StatusOp
    Validate --> DiffOp
    DiffOp --> InjectionCheck
    StatusOp --> GitPython
    DiffOp --> GitPython
    CommitOp --> GitPython
    Server --> MCP_SDK
```

**Sources:** [src/git/pyproject.toml:30-30](), [src/git/README.md:15-101]()

### Tool Dispatch Flow

```mermaid
graph LR
    subgraph "Client Request"
        Client["LLM/MCP Client<br/>Tool invocation"]
    end
    
    subgraph "Server Handler<br/>call_tool()"
        Extract["Extract repo_path<br/>from arguments"]
        ValidatePath["validate_repo_path()<br/>Check against allowed"]
        InitRepo["git.Repo(repo_path)<br/>Initialize GitPython"]
        Match["match name:<br/>GitTools enum"]
    end
    
    subgraph "Operation Functions"
        F1["git_status()"]
        F2["git_diff()"]
        F3["git_commit()"]
        F4["git_branch()"]
        Fn["..."]
    end
    
    subgraph "Response"
        TextContent["TextContent<br/>type='text'<br/>text=result"]
    end
    
    Client --> Extract
    Extract --> ValidatePath
    ValidatePath -->|Valid| InitRepo
    ValidatePath -->|Invalid| Error["ValueError<br/>Security error"]
    InitRepo --> Match
    Match --> F1
    Match --> F2
    Match --> F3
    Match --> F4
    Match --> Fn
    F1 --> TextContent
    F2 --> TextContent
    F3 --> TextContent
    TextContent --> Client
```

**Sources:** [src/git/README.md:15-101]()

## Python Implementation

### Technology Stack

The Git Server is a standalone Python package using modern Python tooling [src/git/pyproject.toml:1-40]():

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Package Manager | `uv` | Dependency resolution and virtual environment management |
| Git Operations | `gitpython` (3.1.50+) | Git command execution and repository interaction [src/git/pyproject.toml:19-19]() |
| CLI Framework | `click` (8.1.7+) | Command-line argument parsing [src/git/pyproject.toml:18-18]() |
| Schema Validation | `pydantic` (2.0.0+) | Tool input schema definitions [src/git/pyproject.toml:21-21]() |
| MCP Protocol | `mcp` (1.29.0+) | MCP server implementation [src/git/pyproject.toml:20-20]() |
| Type Checking | `pyright` | Static type analysis [src/git/pyproject.toml:37-37]() |
| Linting | `ruff` | Code quality and formatting [src/git/pyproject.toml:37-37]() |
| Testing | `pytest` | Unit and integration tests [src/git/pyproject.toml:37-37]() |

**Sources:** [src/git/pyproject.toml:1-40]()

### Entry Point and Server Initialization

The server is packaged as a Python module with a CLI entry point defined in `pyproject.toml` [src/git/pyproject.toml:30-30]().

```mermaid
graph TD
    subgraph "Installation Methods"
        UVX["uvx mcp-server-git"]
        PIP["python -m mcp_server_git"]
        Module["import mcp_server_git"]
    end
    
    subgraph "Entry Point Flow<br/>mcp_server_git:main"
        Main["main()"]
        ClickCMD["@click.command()"]
        RepoArg["--repository argument<br/>Optional[Path]"]
    end
    
    subgraph "Server Lifecycle"
        ValidateRepo["Validate repository<br/>if provided"]
        CreateServer["Server('mcp-git')"]
        RegisterHandlers["Register @decorators:<br/>list_tools()<br/>call_tool()"]
        StdioTransport["stdio_server()<br/>Transport layer"]
        RunServer["server.run()"]
    end
    
    UVX --> Main
    PIP --> Main
    Module --> Main
    Main --> ClickCMD
    ClickCMD --> RepoArg
    RepoArg --> ValidateRepo
    ValidateRepo --> CreateServer
    CreateServer --> RegisterHandlers
    RegisterHandlers --> StdioTransport
    StdioTransport --> RunServer
```

**Sources:** [src/git/pyproject.toml:30-30]()

### Key Dependencies

The server depends on the `gitpython` library which wraps Git command-line operations [src/git/pyproject.toml:19-19]():

```mermaid
graph TB
    subgraph "MCP Server Git"
        ServerPy["src/mcp_server_git/server.py<br/>serve() function"]
        Operations["Git operation functions<br/>git_status(), git_diff(), etc."]
    end
    
    subgraph "GitPython Library"
        GitRepo["git.Repo<br/>Repository abstraction"]
        GitIndex["repo.index<br/>Staging area operations"]
        GitGit["repo.git<br/>Direct command execution"]
        GitCommit["repo.commit()<br/>Commit objects"]
        RevParse["repo.rev_parse()<br/>Reference validation"]
    end
    
    subgraph "Git Binary"
        GitCLI["git command-line tool<br/>Actual Git operations"]
    end
    
    ServerPy --> GitRepo
    Operations --> GitRepo
    Operations --> GitIndex
    Operations --> GitGit
    Operations --> GitCommit
    Operations --> RevParse
    GitRepo --> GitCLI
    GitGit --> GitCLI
    GitIndex --> GitCLI
```

**Sources:** [src/git/pyproject.toml:19-19]()

## Tool Capabilities

The Git Server exposes 12 tools organized into functional categories [src/git/README.md:15-101](). Each tool accepts a `repo_path` parameter and additional operation-specific arguments.

### Status and Inspection Tools

| Tool | Description |
|------|-------------|
| `git_status` | Shows the working tree status [src/git/README.md:18-21]() |
| `git_log` | Shows the commit logs with optional date filtering [src/git/README.md:65-73]() |
| `git_show` | Shows the contents of a commit [src/git/README.md:88-92]() |
| `git_branch` | List Git branches with filtering [src/git/README.md:94-101]() |

### Diff Tools

| Tool | Description | Context Lines |
|------|-------------|---------------|
| `git_diff_unstaged` | Shows changes in working directory not yet staged [src/git/README.md:23-29]() | Default: 3 [src/git/README.md:27-27]() |
| `git_diff_staged` | Shows changes that are staged for commit [src/git/README.md:31-35]() | Default: 3 [src/git/README.md:34-34]() |
| `git_diff` | Shows differences between branches or commits [src/git/README.md:37-43]() | Default: 3 [src/git/README.md:42-42]() |

### Modification Tools

| Tool | Description |
|------|-------------|
| `git_add` | Adds file contents to the staging area [src/git/README.md:52-58]() |
| `git_reset` | Unstages all staged changes [src/git/README.md:60-63]() |
| `git_commit` | Records changes to the repository [src/git/README.md:45-50]() |

### Branch Management Tools

| Tool | Description |
|------|-------------|
| `git_create_branch` | Creates a new branch [src/git/README.md:74-80]() |
| `git_checkout` | Switches branches [src/git/README.md:82-86]() |

For detailed documentation of each tool's parameters, return values, and usage patterns, see [Git Operations and Tools](#2.3.1).

**Sources:** [src/git/README.md:15-101]()

## Security Model Overview

The Git Server implements defense-in-depth security with two primary mechanisms. For comprehensive security documentation including test cases for path traversal and injection attacks, see [Security and Path Validation](#2.3.2).

### Repository Path Validation

The `validate_repo_path()` function ensures all operations stay within the configured repository boundary.

```mermaid
graph TD
    ToolCall["Tool invocation<br/>with repo_path"]
    
    GetPath["Extract repo_path<br/>from arguments"]
    
    CheckConfig{"allowed_repository<br/>configured?"}
    
    Resolve["Resolve paths:<br/>repo_path.resolve()<br/>allowed.resolve()"]
    
    RelativeTo["Check:<br/>repo.relative_to(allowed)"]
    
    Valid["Valid path<br/>Continue to Git operation"]
    
    Invalid["ValueError:<br/>'outside allowed repository'"]
    
    NoRestriction["No restriction<br/>Continue to Git operation"]
    
    ToolCall --> GetPath
    GetPath --> CheckConfig
    CheckConfig -->|Yes| Resolve
    CheckConfig -->|No| NoRestriction
    Resolve --> RelativeTo
    RelativeTo -->|Success| Valid
    RelativeTo -->|Fails| Invalid
```

**Sources:** [src/git/README.md:137-138]() (implied by `--repository` argument)

### Command Injection Prevention

Operations that accept Git references (`git_diff`, `git_checkout`) reject inputs starting with `-` to prevent flag injection attacks [src/git/README.md:40-40](), even if malicious refs exist in the repository.

```mermaid
graph LR
    DiffCall["git_diff(repo, target)"]
    
    CheckDash{"target.startswith('-')?"}
    
    RevParse["repo.rev_parse(target)<br/>Validate ref exists"]
    
    Execute["repo.git.diff(target)<br/>Execute command"]
    
    ErrorDash["BadName:<br/>'cannot start with -'"]
    
    ErrorInvalid["BadName:<br/>'invalid ref'"]
    
    DiffCall --> CheckDash
    CheckDash -->|Yes| ErrorDash
    CheckDash -->|No| RevParse
    RevParse -->|Valid| Execute
    RevParse -->|Invalid| ErrorInvalid
```

**Sources:** [src/git/README.md:40-40]()

## Repository Discovery

The Git Server supports dual-mode repository discovery, allowing repositories to be specified either at server startup via command-line arguments or dynamically discovered via the MCP Roots protocol.

### Discovery Modes

| Mode | Configuration | Use Case |
|------|---------------|----------|
| Command-line | `--repository /path/to/repo` | Single repository server instances [src/git/README.md:137-138]() |
| Client Roots | MCP `list_roots()` request | Multi-repository workspaces |

### Discovery Flow

```mermaid
graph TD
    ToolInvoke["Tool invocation"]
    
    ListRepos["list_repos()<br/>Gather allowed repos"]
    
    ByCmd["by_commandline()<br/>Return [repository] if set"]
    
    ByRoots["by_roots()<br/>Check client capability"]
    
    ClientCap{"Client supports<br/>RootsCapability?"}
    
    ListRootsReq["session.list_roots()<br/>Request from client"]
    
    FilterGit["Filter roots:<br/>Try git.Repo(path)<br/>Keep valid Git repos"]
    
    Combine["Combine:<br/>[*root_repos, *cmd_repos]"]
    
    Validate["validate_repo_path()<br/>Against allowed list"]
    
    ToolInvoke --> ListRepos
    ListRepos --> ByCmd
    ListRepos --> ByRoots
    ByRoots --> ClientCap
    ClientCap -->|Yes| ListRootsReq
    ClientCap -->|No| Empty["Return []"]
    ListRootsReq --> FilterGit
    FilterGit --> Combine
    ByCmd --> Combine
    Combine --> Validate
```

For detailed documentation on roots protocol integration, workspace handling, and configuration examples, see [Repository Discovery and Roots](#2.3.3).

**Sources:** [src/git/README.md:137-138]()

## Build and Deployment

### Package Management

The Git Server uses `uv` as the recommended package manager for dependency resolution and virtual environment management [src/git/README.md:105-108](). The project is configured with:

- **Package definition:** [src/git/pyproject.toml:1-40]()
- **Build system:** `hatchling` backend [src/git/pyproject.toml:33-34]()

### Installation Methods

| Method | Command | Use Case |
|--------|---------|----------|
| uvx (recommended) | `uvx mcp-server-git --repository /path` | Development and quick testing [src/git/README.md:131-140]() |
| pip | `pip install mcp-server-git` | System-wide installation [src/git/README.md:110-115]() |
| Docker | `docker run mcp/git` | Containerized deployment [src/git/README.md:144-156]() |

**Sources:** [src/git/README.md:103-175]()

### Client Configuration

The server integrates with MCP clients via stdio transport. Example configurations:

**Claude Desktop (uvx):**
```json
{
  "mcpServers": {
    "git": {
      "command": "uvx",
      "args": ["mcp-server-git", "--repository", "path/to/git/repo"]
    }
  }
}
```
**Sources:** [src/git/README.md:131-140]()

**VS Code (Docker):**
```json
"mcpServers": {
  "git": {
    "command": "docker",
    "args": ["run", "--rm", "-i", "--mount", "type=bind,src=/Users/username,dst=/Users/username", "mcp/git"]
  }
}
```
**Sources:** [src/git/README.md:144-156]()

**Sources:** [src/git/README.md:126-175]()

### Testing and Quality Assurance

The server includes a comprehensive test suite.

Test execution:
```bash
# Run tests with uv
cd src/git
uv run pytest
```

**Sources:** [src/git/pyproject.toml:39-42]()

---

# Page: Git Operations and Tools

# Git Operations and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/git/src/mcp_server_git/server.py](src/git/src/mcp_server_git/server.py)
- [src/git/tests/test_server.py](src/git/tests/test_server.py)

</details>



This document provides a comprehensive reference for the Git server's 12 tools that enable Large Language Models to perform Git repository operations through the Model Context Protocol. The Git server is implemented in Python using the `gitpython` library and provides controlled access to Git functionality for repository interaction and automation.

For information about security and path validation, see page 2.3.2. For repository discovery and the MCP Roots protocol, see page 2.3.3.

## Git Tools Architecture

The Git server exposes 12 distinct tools that correspond to common Git operations. Each tool is implemented as a three-layer architecture: Pydantic models for input validation and schema generation, Python implementation functions that execute Git operations via GitPython, and MCP Tool definitions that expose the functionality to LLM clients.

### Git Tools Overview

```mermaid
graph TB
    subgraph "MCP Server Layer"
        SERVER["Server('mcp-git')"]
        LIST_TOOLS["list_tools()"]
        CALL_TOOL["call_tool()"]
    end
    
    subgraph "Tool Definitions Layer"
        STATUS_TOOL["git_status Tool"]
        DIFF_UNSTAGED_TOOL["git_diff_unstaged Tool"]
        DIFF_STAGED_TOOL["git_diff_staged Tool"]
        DIFF_TOOL["git_diff Tool"]
        COMMIT_TOOL["git_commit Tool"]
        ADD_TOOL["git_add Tool"]
        RESET_TOOL["git_reset Tool"]
        LOG_TOOL["git_log Tool"]
        CREATE_BRANCH_TOOL["git_create_branch Tool"]
        CHECKOUT_TOOL["git_checkout Tool"]
        SHOW_TOOL["git_show Tool"]
        BRANCH_TOOL["git_branch Tool"]
    end
    
    subgraph "Pydantic Schema Models"
        GitStatus["GitStatus"]
        GitDiffUnstaged["GitDiffUnstaged"]
        GitDiffStaged["GitDiffStaged"]
        GitDiff["GitDiff"]
        GitCommit["GitCommit"]
        GitAdd["GitAdd"]
        GitReset["GitReset"]
        GitLog["GitLog"]
        GitCreateBranch["GitCreateBranch"]
        GitCheckout["GitCheckout"]
        GitShow["GitShow"]
        GitBranch["GitBranch"]
    end
    
    subgraph "Implementation Functions"
        git_status_func["git_status()"]
        git_diff_unstaged_func["git_diff_unstaged()"]
        git_diff_staged_func["git_diff_staged()"]
        git_diff_func["git_diff()"]
        git_commit_func["git_commit()"]
        git_add_func["git_add()"]
        git_reset_func["git_reset()"]
        git_log_func["git_log()"]
        git_create_branch_func["git_create_branch()"]
        git_checkout_func["git_checkout()"]
        git_show_func["git_show()"]
        git_branch_func["git_branch()"]
    end
    
    LIST_TOOLS --> STATUS_TOOL
    LIST_TOOLS --> DIFF_UNSTAGED_TOOL
    LIST_TOOLS --> DIFF_STAGED_TOOL
    LIST_TOOLS --> DIFF_TOOL
    LIST_TOOLS --> COMMIT_TOOL
    LIST_TOOLS --> ADD_TOOL
    LIST_TOOLS --> RESET_TOOL
    LIST_TOOLS --> LOG_TOOL
    LIST_TOOLS --> CREATE_BRANCH_TOOL
    LIST_TOOLS --> CHECKOUT_TOOL
    LIST_TOOLS --> SHOW_TOOL
    LIST_TOOLS --> BRANCH_TOOL
    
    STATUS_TOOL --> GitStatus
    DIFF_UNSTAGED_TOOL --> GitDiffUnstaged
    DIFF_STAGED_TOOL --> GitDiffStaged
    DIFF_TOOL --> GitDiff
    COMMIT_TOOL --> GitCommit
    ADD_TOOL --> GitAdd
    RESET_TOOL --> GitReset
    LOG_TOOL --> GitLog
    CREATE_BRANCH_TOOL --> GitCreateBranch
    CHECKOUT_TOOL --> GitCheckout
    SHOW_TOOL --> GitShow
    BRANCH_TOOL --> GitBranch
    
    CALL_TOOL --> git_status_func
    CALL_TOOL --> git_diff_unstaged_func
    CALL_TOOL --> git_diff_staged_func
    CALL_TOOL --> git_diff_func
    CALL_TOOL --> git_commit_func
    CALL_TOOL --> git_add_func
    CALL_TOOL --> git_reset_func
    CALL_TOOL --> git_log_func
    CALL_TOOL --> git_create_branch_func
    CALL_TOOL --> git_checkout_func
    CALL_TOOL --> git_show_func
    CALL_TOOL --> git_branch_func
```

Sources: [src/git/src/mcp_server_git/server.py:348-456](), [src/git/src/mcp_server_git/server.py:23-93]()

### Tool Execution Flow

```mermaid
graph TD
    LLM_REQUEST["LLM Tool Request"]
    CALL_TOOL_HANDLER["call_tool() handler"]
    REPO_PATH_EXTRACT["Extract repo_path from arguments"]
    REPO_VALIDATION["validate_repo_path(repo_path)"]
    GIT_REPO_INIT["git.Repo(repo_path)"]
    TOOL_MATCH["Pattern match on tool name"]
    FUNCTION_CALL["Execute implementation function"]
    TEXT_CONTENT["Return TextContent"]
    
    subgraph "GitTools Enum Constants"
        STATUS_ENUM["GitTools.STATUS"]
        DIFF_UNSTAGED_ENUM["GitTools.DIFF_UNSTAGED"]
        DIFF_STAGED_ENUM["GitTools.DIFF_STAGED"]
        DIFF_ENUM["GitTools.DIFF"]
        COMMIT_ENUM["GitTools.COMMIT"]
        ADD_ENUM["GitTools.ADD"]
        RESET_ENUM["GitTools.RESET"]
        LOG_ENUM["GitTools.LOG"]
        CREATE_BRANCH_ENUM["GitTools.CREATE_BRANCH"]
        CHECKOUT_ENUM["GitTools.CHECKOUT"]
        SHOW_ENUM["GitTools.SHOW"]
        BRANCH_ENUM["GitTools.BRANCH"]
    end
    
    LLM_REQUEST --> CALL_TOOL_HANDLER
    CALL_TOOL_HANDLER --> REPO_PATH_EXTRACT
    REPO_PATH_EXTRACT --> REPO_VALIDATION
    REPO_VALIDATION --> GIT_REPO_INIT
    GIT_REPO_INIT --> TOOL_MATCH
    TOOL_MATCH --> STATUS_ENUM
    TOOL_MATCH --> DIFF_UNSTAGED_ENUM
    TOOL_MATCH --> DIFF_STAGED_ENUM
    TOOL_MATCH --> DIFF_ENUM
    TOOL_MATCH --> COMMIT_ENUM
    TOOL_MATCH --> ADD_ENUM
    TOOL_MATCH --> RESET_ENUM
    TOOL_MATCH --> LOG_ENUM
    TOOL_MATCH --> CREATE_BRANCH_ENUM
    TOOL_MATCH --> CHECKOUT_ENUM
    TOOL_MATCH --> SHOW_ENUM
    TOOL_MATCH --> BRANCH_ENUM
    STATUS_ENUM --> FUNCTION_CALL
    DIFF_UNSTAGED_ENUM --> FUNCTION_CALL
    DIFF_STAGED_ENUM --> FUNCTION_CALL
    DIFF_ENUM --> FUNCTION_CALL
    COMMIT_ENUM --> FUNCTION_CALL
    ADD_ENUM --> FUNCTION_CALL
    RESET_ENUM --> FUNCTION_CALL
    LOG_ENUM --> FUNCTION_CALL
    CREATE_BRANCH_ENUM --> FUNCTION_CALL
    CHECKOUT_ENUM --> FUNCTION_CALL
    SHOW_ENUM --> FUNCTION_CALL
    BRANCH_ENUM --> FUNCTION_CALL
    FUNCTION_CALL --> TEXT_CONTENT
```

Sources: [src/git/src/mcp_server_git/server.py:421-544](), [src/git/src/mcp_server_git/server.py:96-109]()

## Repository Status and Information Tools

### git_status

Shows the working tree status of a Git repository, including modified files, staged changes, and untracked files.

**Parameters:**
- `repo_path` (string): Path to Git repository

**Implementation:** [src/git/src/mcp_server_git/server.py:111-112]()
**Model:** [src/git/src/mcp_server_git/server.py:23-24]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:350-354]()

**Returns:** Current status of working directory as formatted text output.

Sources: [src/git/README.md:15-21](), [src/git/tests/test_server.py:138-142]()

### git_log

Shows the commit history with configurable number of entries and optional timestamp filtering.

**Parameters:**
- `repo_path` (string): Path to Git repository
- `max_count` (number, optional): Maximum number of commits to show (default: 10)
- `start_timestamp` (string, optional): Start timestamp for filtering commits. Accepts ISO 8601 format, relative dates (e.g., '2 weeks ago'), or absolute dates.
- `end_timestamp` (string, optional): End timestamp for filtering commits.

**Implementation:** [src/git/src/mcp_server_git/server.py:159-181]()
**Model:** [src/git/src/mcp_server_git/server.py:50-60]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:386-389]()

**Returns:** Array of commit entries with hash, author, date, and message.

**Timestamp Filtering Behavior:** When timestamp parameters are provided, the implementation uses `since` and `until` arguments for `repo.iter_commits` [src/git/src/mcp_server_git/server.py:167-170](). The output is formatted to include commit hash, author, date, and message [src/git/src/mcp_server_git/server.py:173-180]().

Sources: [src/git/README.md:65-72](), [src/git/src/mcp_server_git/server.py:159-181]()

### git_show

Shows the complete contents of a specific commit including metadata and changes.

**Parameters:**
- `repo_path` (string): Path to Git repository
- `revision` (string): The revision (commit hash, branch name, tag) to show

**Implementation:** [src/git/src/mcp_server_git/server.py:238-259]()
**Model:** [src/git/src/mcp_server_git/server.py:71-73]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:400-404]()

**Returns:** Contents of the specified commit with diff information.

**Implementation Details:** For commits with parents, generates diff against the first parent [src/git/src/mcp_server_git/server.py:246-247](). For initial commits, diffs against `git.NULL_TREE` [src/git/src/mcp_server_git/server.py:249-250]().

Sources: [src/git/README.md:87-92](), [src/git/tests/test_server.py:17-17]()

## Diff and Change Inspection Tools

### git_diff_unstaged

Shows changes in the working directory that are not yet staged for commit.

**Parameters:**
- `repo_path` (string): Path to Git repository  
- `context_lines` (number, optional): Number of context lines to show (default: 3)

**Implementation:** [src/git/src/mcp_server_git/server.py:114-115]()
**Model:** [src/git/src/mcp_server_git/server.py:26-28]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:355-359]()

Sources: [src/git/README.md:23-28](), [src/git/tests/test_server.py:144-152]()

### git_diff_staged

Shows changes that are staged for commit but not yet committed.

**Parameters:**
- `repo_path` (string): Path to Git repository
- `context_lines` (number, optional): Number of context lines to show (default: 3)

**Implementation:** [src/git/src/mcp_server_git/server.py:117-118]()
**Model:** [src/git/src/mcp_server_git/server.py:30-32]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:360-364]()

Sources: [src/git/README.md:30-35](), [src/git/tests/test_server.py:158-167]()

### git_diff

Shows differences between branches or commits.

**Parameters:**
- `repo_path` (string): Path to Git repository
- `target` (string): Target branch or commit to compare with
- `context_lines` (number, optional): Number of context lines to show (default: 3)

**Implementation:** [src/git/src/mcp_server_git/server.py:120-126]()
**Model:** [src/git/src/mcp_server_git/server.py:34-37]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:365-369]()

Sources: [src/git/README.md:37-43](), [src/git/tests/test_server.py:173-186]()

## Staging and Commit Tools

### git_add

Adds file contents to the staging area for the next commit.

**Parameters:**
- `repo_path` (string): Path to Git repository
- `files` (string[]): Array of file paths to stage

**Implementation:** [src/git/src/mcp_server_git/server.py:132-153]()
**Model:** [src/git/src/mcp_server_git/server.py:43-45]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:375-379]()

**Security Invariants:** The implementation performs path validation to ensure resolved paths are within the repository root to prevent path traversal [src/git/src/mcp_server_git/server.py:139-150](). It also uses `--` to prevent files starting with `-` from being interpreted as options [src/git/src/mcp_server_git/server.py:152]().

Sources: [src/git/README.md:52-57](), [src/git/tests/test_server.py:89-111]()

### git_reset

Unstages all staged changes, removing them from the staging area without affecting the working directory.

**Parameters:**
- `repo_path` (string): Path to Git repository

**Implementation:** [src/git/src/mcp_server_git/server.py:155-157]()
**Model:** [src/git/src/mcp_server_git/server.py:47-48]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:380-384]()

Sources: [src/git/README.md:59-63](), [src/git/src/mcp_server_git/server.py:155-157]()

### git_commit

Records changes to the repository with a commit message.

**Parameters:**
- `repo_path` (string): Path to Git repository
- `message` (string): Commit message

**Implementation:** [src/git/src/mcp_server_git/server.py:128-130]()
**Model:** [src/git/src/mcp_server_git/server.py:39-41]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:370-374]()

Sources: [src/git/README.md:45-50](), [src/git/tests/test_server.py:187-195]()

## Branch Management Tools

### git_branch

Lists Git branches with various filtering options.

**Parameters:**
- `repo_path` (string): Path to Git repository
- `branch_type` (string): Whether to list local branches ('local'), remote branches ('remote') or all branches ('all')
- `contains` (string, optional): The commit SHA that branch should contain
- `not_contains` (string, optional): The commit SHA that branch should NOT contain

**Implementation:** [src/git/src/mcp_server_git/server.py:261-287]()
**Model:** [src/git/src/mcp_server_git/server.py:77-93]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:406-411]()

**Implementation Details:** Uses pattern matching to construct git branch command arguments. Maps 'local' to no flag, 'remote' to `-r`, and 'all' to `-a` [src/git/src/mcp_server_git/server.py:265-271]().

Sources: [src/git/README.md:94-101](), [src/git/tests/test_server.py:47-88]()

### git_create_branch

Creates a new branch from an optional base branch or the current active branch.

**Parameters:**
- `repo_path` (string): Path to Git repository
- `branch_name` (string): Name of the new branch
- `base_branch` (string, optional): Base branch to create from (defaults to current branch)

**Implementation:** [src/git/src/mcp_server_git/server.py:183-190]()
**Model:** [src/git/src/mcp_server_git/server.py:62-65]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:391-394]()

Sources: [src/git/README.md:74-80](), [src/git/src/mcp_server_git/server.py:183-190]()

### git_checkout

Switches to a different branch in the repository.

**Parameters:**
- `repo_path` (string): Path to Git repository
- `branch_name` (string): Name of branch to checkout

**Implementation:** [src/git/src/mcp_server_git/server.py:214-219]()
**Model:** [src/git/src/mcp_server_git/server.py:67-69]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:395-399]()

Sources: [src/git/README.md:81-86](), [src/git/tests/test_server.py:35-46]()

## Tool Reference Table

| Tool Name | Purpose | Required Parameters | Optional Parameters |
|-----------|---------|-------------------|-------------------|
| `git_status` | Show working tree status | `repo_path` | None |
| `git_diff_unstaged` | Show unstaged changes | `repo_path` | `context_lines` |
| `git_diff_staged` | Show staged changes | `repo_path` | `context_lines` |
| `git_diff` | Compare branches/commits | `repo_path`, `target` | `context_lines` |
| `git_commit` | Record changes | `repo_path`, `message` | None |
| `git_add` | Stage files | `repo_path`, `files` | None |
| `git_reset` | Unstage changes | `repo_path` | None |
| `git_log` | Show commit history | `repo_path` | `max_count`, `start_timestamp`, `end_timestamp` |
| `git_create_branch` | Create new branch | `repo_path`, `branch_name` | `base_branch` |
| `git_checkout` | Switch branches | `repo_path`, `branch_name` | None |
| `git_show` | Show commit contents | `repo_path`, `revision` | None |
| `git_branch` | List branches | `repo_path`, `branch_type` | `contains`, `not_contains` |

Sources: [src/git/README.md:15-101](), [src/git/src/mcp_server_git/server.py:348-456]()

## Constants and Configuration

The Git server uses several important constants:

- `DEFAULT_CONTEXT_LINES = 3`: Default number of context lines for diff operations [src/git/src/mcp_server_git/server.py:21]()
- `GitTools` enum: Defines all tool names as string constants [src/git/src/mcp_server_git/server.py:96-109]()

Sources: [src/git/src/mcp_server_git/server.py:21](), [src/git/src/mcp_server_git/server.py:96-109]()

---

# Page: Security and Path Validation

# Security and Path Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/git/src/mcp_server_git/server.py](src/git/src/mcp_server_git/server.py)
- [src/git/tests/test_server.py](src/git/tests/test_server.py)

</details>



This document covers the security architecture of the Git server, specifically focusing on repository path validation, command injection protection, and path traversal prevention. The Git server implements defense-in-depth security to prevent unauthorized repository access and Git command injection attacks.

For information about repository discovery and the Roots protocol, see [Repository Discovery and Roots](#2.3.3). For details about Git operations and tools, see [Git Operations and Tools](#2.3.1).

## Overview of Security Model

The Git server implements three primary security mechanisms:

1.  **Repository Path Validation**: Ensures all Git operations occur only within an allowed repository path, preventing directory traversal and unauthorized repository access.
2.  **Command Injection Protection**: Prevents malicious Git references (branches, tags, commits) or parameters from being interpreted as command-line flags by validating prefixes (hyphen-check) and using command delimiters (`--`).
3.  **Path Traversal Prevention (CVE-2026-27735)**: Specifically for the `git_add` tool, ensuring that file paths provided for staging do not resolve outside the repository working tree.

These mechanisms work together to provide defense-in-depth security even when the server is exposed to untrusted inputs from LLMs or when used in conjunction with other MCP servers (such as the Filesystem server) that could potentially manipulate Git repository metadata.

Sources: [src/git/src/mcp_server_git/server.py:120-165](), [src/git/src/mcp_server_git/server.py:222-240](), [src/git/README.md:1-13]()

## Security Validation Flow

```mermaid
graph TB
    subgraph "Tool Invocation"
        ToolCall["call_tool()<br/>[server.py:381-492]"]
        ExtractPath["Extract repo_path<br/>from arguments<br/>[server.py:383]"]
    end
    
    subgraph "Path Validation"
        ValidatePath["validate_repo_path()<br/>[server.py:222-240]"]
        ResolveRepo["resolved_repo =<br/>repo_path.resolve()"]
        ResolveAllowed["resolved_allowed =<br/>allowed_repository.resolve()"]
        CheckRelative["resolved_repo.relative_to()<br/>resolved_allowed"]
        PathError["ValueError:<br/>'outside allowed repository'"]
    end
    
    subgraph "Command Injection Protection"
        CreateRepo["repo = git.Repo(repo_path)<br/>[server.py:389]"]
        ToolMatch["match tool name<br/>[server.py:391-492]"]
        GitOp["Git Operation Function<br/>(git_diff, git_checkout, etc.)"]
        CheckDash["Check if ref/timestamp<br/>startswith('-')"]
        RevParse["repo.rev_parse(ref)<br/>Validates ref exists"]
        InjectionError["BadName / ValueError:<br/>'cannot start with -'"]
    end
    
    subgraph "Execution"
        GitCmd["Execute Git Command"]
        ReturnResult["Return TextContent"]
    end
    
    ToolCall --> ExtractPath
    ExtractPath --> ValidatePath
    ValidatePath --> ResolveRepo
    ResolveRepo --> ResolveAllowed
    ResolveAllowed --> CheckRelative
    CheckRelative -->|Outside| PathError
    CheckRelative -->|Inside| CreateRepo
    CreateRepo --> ToolMatch
    ToolMatch --> GitOp
    GitOp --> CheckDash
    CheckDash -->|Starts with '-'| InjectionError
    CheckDash -->|Valid| RevParse
    RevParse -->|Invalid ref| InjectionError
    RevParse -->|Valid ref| GitCmd
    GitCmd --> ReturnResult
```

**Diagram: Security validation flow from tool invocation to execution**

Sources: [src/git/src/mcp_server_git/server.py:381-492](), [src/git/src/mcp_server_git/server.py:222-240](), [src/git/src/mcp_server_git/server.py:123-126]()

## Repository Path Validation

### validate_repo_path Function

The `validate_repo_path` function [src/git/src/mcp_server_git/server.py:222-240]() ensures that all repository operations are constrained to an allowed repository path. This prevents LLMs or malicious actors from accessing arbitrary repositories on the filesystem.

**Key Implementation Details:**

| Aspect | Implementation | Location |
| :--- | :--- | :--- |
| Function Signature | `validate_repo_path(repo_path: Path, allowed_repository: Path \| None)` | [src/git/src/mcp_server_git/server.py:222]() |
| No Restriction Mode | If `allowed_repository is None`, validation is skipped | [src/git/src/mcp_server_git/server.py:224-225]() |
| Path Resolution | Both paths resolved with `.resolve()` to handle symlinks | [src/git/src/mcp_server_git/server.py:228-232]() |
| Validation Method | Uses `relative_to()` to check containment | [src/git/src/mcp_server_git/server.py:235-240]() |
| Error Type | Raises `ValueError` with descriptive message | [src/git/src/mcp_server_git/server.py:238-240]()

Sources: [src/git/src/mcp_server_git/server.py:222-240]()

### Integration with Tool Handler

Path validation occurs at the beginning of every tool invocation in the `call_tool` handler [src/git/src/mcp_server_git/server.py:381-492]():

```python
@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    repo_path = Path(arguments["repo_path"])
    
    # Validate repo_path is within allowed repository
    validate_repo_path(repo_path, repository)
    
    # For all commands, we need an existing repo
    repo = git.Repo(repo_path)
    # ... tool execution continues
```

The `repository` parameter is set during server initialization from the command-line argument `--repository` or may be `None` if no restriction is configured [src/git/src/mcp_server_git/server.py:272-282]().

Sources: [src/git/src/mcp_server_git/server.py:381-389](), [src/git/src/mcp_server_git/server.py:272-282]()

## Command Injection Protection

### Hyphen-Check Mechanism

Git commands that accept references (branches, tags, commits) or time filters are vulnerable to command injection if the input starts with `-` and is interpreted as a command-line flag. The Git server implements defense-in-depth protection by rejecting these prefixes.

#### Protected Functions

*   **`git_diff`**: Rejects `target` starting with `-` [src/git/src/mcp_server_git/server.py:123-124]().
*   **`git_create_branch`**: Rejects `branch_name` or `base_branch` starting with `-` [src/git/src/mcp_server_git/server.py:185-188]().
*   **`git_checkout`**: Rejects `branch_name` starting with `-` [src/git/src/mcp_server_git/server.py:202-203]().
*   **`git_log`**: Rejects `start_timestamp` or `end_timestamp` starting with `-` [src/git/src/mcp_server_git/server.py:161-165]().

Sources: [src/git/src/mcp_server_git/server.py:123-124](), [src/git/src/mcp_server_git/server.py:185-188](), [src/git/src/mcp_server_git/server.py:202-203](), [src/git/src/mcp_server_git/server.py:161-165]()

### Path Traversal Prevention (CVE-2026-27735)

The `git_add` function [src/git/src/mcp_server_git/server.py:132-153]() implements a specific fix for path traversal. It validates that each file path provided for staging resolves within the repository's working tree [src/git/src/mcp_server_git/server.py:136-150]().

```python
def git_add(repo: git.Repo, files: list[str]) -> str:
    # ...
    repo_root = Path(repo.working_dir).resolve()
    for f in files:
        try:
            resolved = (repo_root / f).resolve()
        except (OSError, RuntimeError):
            raise ValueError(f"Invalid path: '{f}'")
        try:
            resolved.relative_to(repo_root)
        except ValueError:
            raise ValueError(f"Path '{f}' is outside the repository '{repo_root}'")
    # Use '--' to prevent files starting with '-' from being interpreted as options
    repo.git.add("--", *files)
```

Additionally, it uses the `--` delimiter to prevent file names starting with `-` from being interpreted as flags [src/git/src/mcp_server_git/server.py:152]().

Sources: [src/git/src/mcp_server_git/server.py:132-153](), [src/git/tests/test_server.py:112-126]()

## Defense in Depth Strategy

### Protection Against Filesystem Manipulation

The command injection protection is designed to work even if an attacker can manipulate Git repository metadata through other means (e.g., writing malicious refs directly to `.git/refs/heads/`).

```mermaid
graph TB
    subgraph "Attack Scenario"
        Attacker["Attacker via<br/>Filesystem Access"]
        WriteRef["Write .git/refs/heads/<br/>--output=evil.txt"]
        RefExists["Malicious ref<br/>now exists"]
    end
    
    subgraph "Git Server Protection"
        CallTool["git_diff called<br/>with target='--output=evil.txt'"]
        CheckPrefix["if target.startswith('-'):<br/>[server.py:123]"]
        RaiseBadName["raise BadName()<br/>Attack blocked"]
        NoRevParse["repo.rev_parse()<br/>never called"]
    end
    
    subgraph "Result"
        NoExecution["Git command<br/>never executed"]
        NoFileCreated["evil.txt not created"]
    end
    
    Attacker --> WriteRef
    WriteRef --> RefExists
    RefExists -.->|"Malicious ref exists<br/>but validation prevents use"| CallTool
    CallTool --> CheckPrefix
    CheckPrefix --> RaiseBadName
    RaiseBadName --> NoRevParse
    NoRevParse --> NoExecution
    NoExecution --> NoFileCreated
```

**Diagram: Defense-in-depth protection against filesystem-based ref manipulation**

Sources: [src/git/src/mcp_server_git/server.py:120-126](), [src/git/tests/test_server.py:386-425]()

### Two-Layer Validation

| Layer | Function | Purpose | Location |
| :--- | :--- | :--- | :--- |
| **Layer 1** | Prefix Check | Reject inputs starting with `-` immediately | [src/git/src/mcp_server_git/server.py:123]() |
| **Layer 2** | `repo.rev_parse()` | Verify ref exists in repository (for refs) | [src/git/src/mcp_server_git/server.py:125]() |

Sources: [src/git/src/mcp_server_git/server.py:120-126](), [src/git/src/mcp_server_git/server.py:199-206]()

## Security Testing

The Git server includes comprehensive security tests in [src/git/tests/test_server.py]().

### Path Validation and Traversal Tests

| Test | Purpose | Location |
| :--- | :--- | :--- |
| `test_validate_repo_path_exact_match` | Verify exact match passes validation | [src/git/tests/test_server.py:262-266]() |
| `test_validate_repo_path_outside_allowed` | Verify rejection of paths outside allowed repo | [src/git/tests/test_server.py:278-287]() |
| `test_git_add_rejects_path_traversal` | Verify `../` traversal in `git add` is blocked (CVE-2026-27735) | [src/git/tests/test_server.py:112-126]() |
| `test_git_add_rejects_absolute_path_outside` | Verify absolute paths outside repo are blocked in `git add` | [src/git/tests/test_server.py:127-137]() |

### Command Injection Tests

| Test | Purpose | Location |
| :--- | :--- | :--- |
| `test_git_diff_rejects_flag_injection` | Verify rejection of malicious flags in diff | [src/git/tests/test_server.py:318-328]() |
| `test_git_checkout_rejects_flag_injection` | Verify rejection of malicious flags in checkout | [src/git/tests/test_server.py:330-340]() |
| `test_git_create_branch_rejects_flag_injection` | Verify rejection of malicious flags in branch creation | [src/git/tests/test_server.py:342-352]() |
| `test_git_log_rejects_flag_injection` | Verify rejection of malicious flags in log timestamps | [src/git/tests/test_server.py:354-384]() |
| `test_git_diff_rejects_malicious_refs` | Verify defense-in-depth against filesystem attacks | [src/git/tests/test_server.py:386-409]() |

Sources: [src/git/tests/test_server.py:112-425]()

---

# Page: Repository Discovery and Roots

# Repository Discovery and Roots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/git/.gitignore](src/git/.gitignore)
- [src/git/.python-version](src/git/.python-version)
- [src/git/LICENSE](src/git/LICENSE)
- [src/git/src/mcp_server_git/__init__.py](src/git/src/mcp_server_git/__init__.py)
- [src/git/src/mcp_server_git/__main__.py](src/git/src/mcp_server_git/__main__.py)
- [src/git/src/mcp_server_git/server.py](src/git/src/mcp_server_git/server.py)
- [src/git/tests/test_server.py](src/git/tests/test_server.py)

</details>



The Git MCP server implements a dual-mode repository discovery strategy to balance security with flexibility. It can operate on a specific repository path provided at startup or dynamically discover repositories through the MCP Roots protocol.

## Discovery Mechanisms

The server determines which Git repositories it can interact with using two primary methods: command-line arguments and client-provided roots.

### 1. Command-line Initialization
When the server starts via the `main` entry point defined in `src/mcp_server_git/__init__.py`, it accepts an optional `--repository` (or `-r`) argument [src/git/src/mcp_server_git/__init__.py:7-10](). If provided, this path is passed to the `serve()` function and stored in the server instance to be used as the primary target for Git operations [src/git/src/mcp_server_git/__init__.py:21-21]().

### 2. MCP Roots Protocol Integration
The server leverages the MCP Roots capability to support dynamic workspaces. This allows the server to interact with repositories that the client (e.g., an IDE like VS Code or the Claude Desktop app) has explicitly granted access to.

*   **Capability Declaration:** The server imports `RootsCapability` and `ListRootsResult` from `mcp.types` to handle these interactions [src/git/src/mcp_server_git/server.py:11-12]().
*   **Dynamic Listing:** During tool execution, the server checks if the client supports roots. If so, it calls `session.list_roots()` to retrieve the current set of allowed workspace paths [src/git/src/mcp_server_git/server.py:509]().

**Sources:** [src/git/src/mcp_server_git/__init__.py:7-21](), [src/git/src/mcp_server_git/server.py:11-12](), [src/git/src/mcp_server_git/server.py:509]()

## Path Validation and Security

To prevent unauthorized filesystem access, every tool invocation that specifies a `repo_path` undergoes strict validation via the `validate_repo_path` function [src/git/src/mcp_server_git/server.py:499]().

### Validation Workflow
1.  **Normalization:** The input path is converted to an absolute, resolved `Path` object to handle symlinks and relative paths [src/git/src/mcp_server_git/server.py:500]().
2.  **Root Checking:** The path must either:
    *   Match the repository path provided at server startup via the `--repository` flag [src/git/src/mcp_server_git/server.py:503-504]().
    *   Be contained within one of the directories returned by the client via the `list_roots()` call [src/git/src/mcp_server_git/server.py:508-514]().
3.  **Git Verification:** Even if the path is within an allowed root, the server verifies it is a valid Git repository by attempting to initialize a `git.Repo` object. If the path is not a repository, `git.exc.InvalidGitRepositoryError` is raised [src/git/src/mcp_server_git/server.py:516-518]().

### Bridge: Natural Language to Code Entities (Discovery)

```mermaid
graph TD
    subgraph "Natural Language Space"
        USER_REQ["User: 'Show status of /project/repo'"]
    end

    subgraph "Code Entity Space"
        TOOL_CALL["git_status(repo: git.Repo)"]
        VAL_FUNC["validate_repo_path(path: str, session: ServerSession)"]
        LIST_ROOTS["session.list_roots()"]
        STARTUP_PATH["self.repository (from CLI main)"]
        GIT_REPO["git.Repo(path)"]
    end

    USER_REQ --> TOOL_CALL
    TOOL_CALL --> VAL_FUNC
    VAL_FUNC -- "Check CLI Arg" --> STARTUP_PATH
    VAL_FUNC -- "Check MCP Protocol" --> LIST_ROOTS
    VAL_FUNC -- "Verify .git exists" --> GIT_REPO
```

**Sources:** [src/git/src/mcp_server_git/server.py:499-518](), [src/git/src/mcp_server_git/server.py:111-112](), [src/git/src/mcp_server_git/__init__.py:21-21]()

## Data Flow: Tool Dispatch with Roots

The following diagram illustrates how a tool request flows from the client, through the root validation logic, into the underlying `GitPython` library.

### Bridge: Natural Language to Code Entities (Data Flow)

```mermaid
sequenceDiagram
    participant Client
    participant Server as "mcp_server_git.server"
    participant MCP as "mcp.server.session.ServerSession"
    participant Git as "git.Repo"

    Client->>Server: Call "git_status" {repo_path: "/work/repo"}
    Server->>Server: validate_repo_path("/work/repo", session)
    
    alt Is Startup Repository
        Server->>Server: Path Matches CLI Arg (self.repository)
    else Is in Client Roots
        Server->>MCP: list_roots()
        MCP-->>Server: ListRootsResult(roots=[Root(uri="file:///work")])
        Note over Server: Verify path is sub-directory of root
    end

    Server->>Git: Repo("/work/repo")
    Git-->>Server: repo_instance
    Server->>Server: git_status(repo_instance)
    Server->>Git: repo.git.status()
    Git-->>Server: "On branch main..."
    Server-->>Client: ToolResponse("On branch main...")
```

**Sources:** [src/git/src/mcp_server_git/server.py:499-518](), [src/git/src/mcp_server_git/server.py:111-112](), [src/git/src/mcp_server_git/__init__.py:21-21]()

## Implementation Details

### Key Classes and Functions

| Entity | Role |
| :--- | :--- |
| `validate_repo_path` | The central security gatekeeper. It resolves paths and ensures the requested path is within the allowed boundary (either the CLI-defined path or a Client Root) [src/git/src/mcp_server_git/server.py:499-518](). |
| `ListRootsResult` | The MCP type returned by the client containing allowed workspace URIs [src/git/src/mcp_server_git/server.py:11-12](). |
| `git.Repo` | The GitPython class used to wrap the validated path and perform operations [src/git/src/mcp_server_git/server.py:16-16](). |
| `GitStatus`, `GitLog`, etc. | Pydantic models that require a `repo_path` string, which is then passed to validation [src/git/src/mcp_server_git/server.py:23-60](). |

**Sources:** [src/git/src/mcp_server_git/server.py:11-518]()

### Workspace Handling
If a client provides multiple roots, the Git server treats all of them as valid parent directories. This allows a single MCP Git server instance to manage multiple repositories across different workspace folders (e.g., in a multi-root VS Code workspace). The server iterates through all roots returned by the client to find a match for the requested repository path [src/git/src/mcp_server_git/server.py:508-514]().

**Sources:** [src/git/src/mcp_server_git/server.py:508-514]()

---

# Page: Fetch Server

# Fetch Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fetch/LICENSE](src/fetch/LICENSE)
- [src/fetch/README.md](src/fetch/README.md)
- [src/fetch/pyproject.toml](src/fetch/pyproject.toml)
- [src/fetch/src/mcp_server_fetch/__init__.py](src/fetch/src/mcp_server_fetch/__init__.py)
- [src/fetch/src/mcp_server_fetch/__main__.py](src/fetch/src/mcp_server_fetch/__main__.py)
- [src/fetch/src/mcp_server_fetch/server.py](src/fetch/src/mcp_server_fetch/server.py)
- [src/fetch/tests/__init__.py](src/fetch/tests/__init__.py)
- [src/fetch/tests/test_server.py](src/fetch/tests/test_server.py)
- [src/git/README.md](src/git/README.md)
- [src/time/README.md](src/time/README.md)

</details>



## Purpose and Scope

The Fetch Server is a Python-based MCP reference implementation that provides web content retrieval capabilities for LLMs. It fetches web pages, converts HTML to simplified Markdown format, and handles content truncation for manageable consumption by language models. The server implements both autonomous fetching (with robots.txt compliance) and user-initiated fetching patterns.

For filesystem operations, see [Filesystem Server](2.2). For Git repository access, see [Git Server](2.3).

**Sources:** [src/fetch/README.md:1-5](), [src/fetch/src/mcp_server_fetch/server.py:186-192]()

## Architecture Overview

```mermaid
graph TB
    subgraph "MCP Server Interface"
        Server["Server('mcp-fetch')"]
        StdioTransport["stdio_server()"]
    end
    
    subgraph "Tool/Prompt Handlers"
        ListTools["@server.list_tools()"]
        CallTool["@server.call_tool()"]
        ListPrompts["@server.list_prompts()"]
        GetPrompt["@server.get_prompt()"]
    end
    
    subgraph "Core Functions"
        FetchURL["fetch_url()"]
        CheckRobots["check_may_autonomously_fetch_url()"]
        ExtractContent["extract_content_from_html()"]
        GetRobotsTxt["get_robots_txt_url()"]
    end
    
    subgraph "External Dependencies"
        HTTPX["httpx.AsyncClient"]
        Readabilipy["readabilipy.simple_json"]
        Markdownify["markdownify.markdownify()"]
        Protego["Protego.parse()"]
    end
    
    subgraph "Data Models"
        FetchModel["Fetch(BaseModel)"]
    end
    
    Server --> ListTools
    Server --> CallTool
    Server --> ListPrompts
    Server --> GetPrompt
    
    CallTool --> CheckRobots
    CallTool --> FetchURL
    GetPrompt --> FetchURL
    
    CheckRobots --> GetRobotsTxt
    CheckRobots --> HTTPX
    CheckRobots --> Protego
    
    FetchURL --> HTTPX
    FetchURL --> ExtractContent
    
    ExtractContent --> Readabilipy
    ExtractContent --> Markdownify
    
    CallTool -.validates with.-> FetchModel
    
    Server --> StdioTransport
```

**Diagram: Fetch Server Component Architecture**

The server follows a standard MCP architecture with a stdio transport layer. It exposes one tool (`fetch`) and one prompt (also named `fetch`), which share core functionality but differ in robots.txt enforcement.

**Sources:** [src/fetch/src/mcp_server_fetch/server.py:193-288](), [src/fetch/src/mcp_server_fetch/server.py:8-19]()

## Server Initialization and Entry Point

```mermaid
graph LR
    subgraph "serve() Function Parameters"
        CustomUA["custom_user_agent: str | None"]
        IgnoreRobots["ignore_robots_txt: bool"]
        ProxyURL["proxy_url: str | None"]
    end
    
    subgraph "User Agent Selection"
        UAAutonomous["DEFAULT_USER_AGENT_AUTONOMOUS<br/>'ModelContextProtocol/1.0 (Autonomous;...'"]
        UAManual["DEFAULT_USER_AGENT_MANUAL<br/>'ModelContextProtocol/1.0 (User-Specified;...'"]
    end
    
    subgraph "Server Lifecycle"
        CreateServer["Server('mcp-fetch')"]
        RegisterHandlers["Register tools/prompts"]
        StdioLoop["stdio_server() context manager"]
    end
    
    CustomUA --> UAAutonomous
    CustomUA --> UAManual
    
    CreateServer --> RegisterHandlers
    RegisterHandlers --> StdioLoop
```

**Diagram: Server Initialization Flow**

The `serve()` function at [src/fetch/src/mcp_server_fetch/server.py:181-288]() is the main entry point. It accepts three optional parameters for customization:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `custom_user_agent` | `str \| None` | Override default user agent | `None` |
| `ignore_robots_txt` | `bool` | Bypass robots.txt checks | `False` |
| `proxy_url` | `str \| None` | HTTP proxy URL | `None` |

The server maintains two distinct user agent strings:
- **Autonomous**: Used when the tool is invoked by the LLM [src/fetch/src/mcp_server_fetch/server.py:23]().
- **Manual**: Used when the prompt is invoked by the user [src/fetch/src/mcp_server_fetch/server.py:24]().

**Sources:** [src/fetch/src/mcp_server_fetch/server.py:181-195](), [src/fetch/src/mcp_server_fetch/server.py:23-24]()

## Tools and Prompts

### Fetch Tool

```mermaid
graph TB
    subgraph "Fetch Tool Schema (Pydantic)"
        URL["url: AnyUrl<br/>Required"]
        MaxLen["max_length: int<br/>Default: 5000<br/>Range: 1-999999"]
        StartIdx["start_index: int<br/>Default: 0<br/>Min: 0"]
        Raw["raw: bool<br/>Default: False"]
    end
    
    subgraph "Tool Invocation Flow"
        ValidateArgs["Validate with Fetch(**arguments)"]
        CheckRobotsTxt["check_may_autonomously_fetch_url()<br/>if not ignore_robots_txt"]
        FetchContent["fetch_url(url, user_agent_autonomous)"]
        TruncateContent["Apply start_index & max_length"]
        AddContinuation["Add continuation prompt if truncated"]
        ReturnText["Return TextContent"]
    end
    
    URL --> ValidateArgs
    MaxLen --> ValidateArgs
    StartIdx --> ValidateArgs
    Raw --> ValidateArgs
    
    ValidateArgs --> CheckRobotsTxt
    CheckRobotsTxt --> FetchContent
    FetchContent --> TruncateContent
    TruncateContent --> AddContinuation
    AddContinuation --> ReturnText
```

**Diagram: Fetch Tool Parameter Schema and Execution Flow**

The `fetch` tool is defined at [src/fetch/src/mcp_server_fetch/server.py:197-207]() and implemented at [src/fetch/src/mcp_server_fetch/server.py:223-255](). It uses the `Fetch` Pydantic model [src/fetch/src/mcp_server_fetch/server.py:151-178]() for parameter validation.

**Key Features:**
- **Pagination Support**: The `start_index` parameter enables chunked reading of large web pages [src/fetch/src/mcp_server_fetch/server.py:164-171]().
- **Content Truncation**: Automatically truncates content to `max_length` characters [src/fetch/src/mcp_server_fetch/server.py:240-244]().
- **Continuation Prompts**: When content is truncated, appends instructions for fetching more with the appropriate `start_index` [src/fetch/src/mcp_server_fetch/server.py:248-252]().
- **Raw HTML Option**: The `raw` parameter bypasses HTML-to-Markdown conversion [src/fetch/src/mcp_server_fetch/server.py:172-178]().

**Sources:** [src/fetch/src/mcp_server_fetch/server.py:151-178](), [src/fetch/src/mcp_server_fetch/server.py:197-255]()

### Fetch Prompt

The `fetch` prompt provides an alternative interface for user-initiated web page retrieval at [src/fetch/src/mcp_server_fetch/server.py:209-221]() and [src/fetch/src/mcp_server_fetch/server.py:257-284]().

**Differences from Tool:**

| Aspect | Tool (`call_tool`) | Prompt (`get_prompt`) |
|--------|-------------------|----------------------|
| User Agent | `user_agent_autonomous` | `user_agent_manual` |
| robots.txt Check | ✓ Enforced (unless `ignore_robots_txt`) | ✗ Skipped |
| Parameters | Full `Fetch` schema | Only `url` |
| Error Handling | Raises `McpError` | Returns error in `PromptMessage` |
| Use Case | LLM-autonomous fetching | User-directed fetching |

**Sources:** [src/fetch/src/mcp_server_fetch/server.py:209-284]()

## Content Processing Pipeline

```mermaid
graph TB
    subgraph "fetch_url() - Lines 111-148"
        StartFetch["Input: url, user_agent, force_raw, proxy_url"]
        HTTPRequest["httpx.AsyncClient.get()<br/>30 second timeout<br/>follow_redirects=True"]
        CheckStatus["Status >= 400?"]
        GetResponse["response.text"]
        DetectHTML["is_page_html:<br/>Check content-type or<br/>'&lt;html' in first 100 chars"]
        NeedConvert["force_raw == False<br/>and is_page_html?"]
        ExtractHTML["extract_content_from_html()"]
        ReturnRaw["Return raw content<br/>with prefix message"]
        ReturnMD["Return markdown<br/>empty prefix"]
    end
    
    subgraph "extract_content_from_html() - Lines 27-45"
        ReadabiliParse["readabilipy.simple_json_from_html_string()<br/>use_readability=True"]
        CheckContent["ret['content'] exists?"]
        MarkdownConvert["markdownify.markdownify()<br/>heading_style=ATX"]
        ErrorMsg["Return '&lt;error&gt;Page failed to be simplified&lt;/error&gt;'"]
    end
    
    StartFetch --> HTTPRequest
    HTTPRequest --> CheckStatus
    CheckStatus -->|Error| ReturnRaw
    CheckStatus -->|OK| GetResponse
    GetResponse --> DetectHTML
    DetectHTML --> NeedConvert
    NeedConvert -->|Yes| ExtractHTML
    NeedConvert -->|No| ReturnRaw
    ExtractHTML --> ReadabiliParse
    ReadabiliParse --> CheckContent
    CheckContent -->|Yes| MarkdownConvert
    CheckContent -->|No| ErrorMsg
    MarkdownConvert --> ReturnMD
    ErrorMsg --> ReturnMD
```

**Diagram: HTML Fetching and Markdown Conversion Pipeline**

The content processing pipeline consists of two main functions:

### `fetch_url()` Function

Located at [src/fetch/src/mcp_server_fetch/server.py:111-148](), this function:

1. **HTTP Fetching**: Uses `httpx.AsyncClient` with a 30-second timeout and redirect following [src/fetch/src/mcp_server_fetch/server.py:121-126]().
2. **Error Handling**: Returns errors for HTTP status >= 400 as `McpError` exceptions [src/fetch/src/mcp_server_fetch/server.py:129-133]().
3. **Content-Type Detection**: Determines if content is HTML by checking [src/fetch/src/mcp_server_fetch/server.py:137-140]():
   - HTTP `content-type` header for `text/html`.
   - Presence of `<html` in first 100 characters.
   - Empty `content-type` (assumes HTML by default).
4. **Conditional Conversion**: Bypasses conversion if `force_raw=True` or content is non-HTML [src/fetch/src/mcp_server_fetch/server.py:142-148]().

### `extract_content_from_html()` Function

Located at [src/fetch/src/mcp_server_fetch/server.py:27-45](), this function:

1. **HTML Simplification**: Uses `readabilipy.simple_json.simple_json_from_html_string()` with Mozilla Readability algorithm to extract main content [src/fetch/src/mcp_server_fetch/server.py:36-38]().
2. **Markdown Conversion**: Uses `markdownify.markdownify()` with ATX-style headings (`#`, `##`, etc.) [src/fetch/src/mcp_server_fetch/server.py:41-44]().
3. **Graceful Failure**: Returns error message if simplification fails [src/fetch/src/mcp_server_fetch/server.py:39-40]().

**Sources:** [src/fetch/src/mcp_server_fetch/server.py:27-45](), [src/fetch/src/mcp_server_fetch/server.py:111-148]()

## robots.txt Compliance System

```mermaid
graph TB
    subgraph "check_may_autonomously_fetch_url() - Lines 66-108"
        Input["Input: url, user_agent, proxy_url"]
        GetRobotsURL["get_robots_txt_url(url)"]
        FetchRobots["httpx GET robots.txt<br/>follow_redirects=True"]
        CheckStatusCode["HTTP Status?"]
        Status401_403["401/403: Assume forbidden<br/>Raise McpError"]
        Status4xx["Other 4xx: Allow<br/>Return success"]
        RemoveComments["Strip lines starting with '#'"]
        ParseProtego["Protego.parse(processed_robot_txt)"]
        CheckCanFetch["robot_parser.can_fetch(url, user_agent)"]
        Forbidden["Raise McpError with<br/>robots.txt content"]
        Allowed["Return success"]
    end
    
    subgraph "get_robots_txt_url() - Lines 48-63"
        ParseURL["urlparse(url)"]
        ReconstructBase["urlunparse((scheme, netloc,<br/>'/robots.txt', '', '', ''))"]
    end
    
    Input --> GetRobotsURL
    GetRobotsURL --> ParseURL
    ParseURL --> ReconstructBase
    ReconstructBase --> FetchRobots
    FetchRobots --> CheckStatusCode
    CheckStatusCode -->|401/403| Status401_403
    CheckStatusCode -->|Other 4xx| Status4xx
    CheckStatusCode -->|2xx/3xx| RemoveComments
    RemoveComments --> ParseProtego
    ParseProtego --> CheckCanFetch
    CheckCanFetch -->|Forbidden| Forbidden
    CheckCanFetch -->|Allowed| Allowed
```

**Diagram: robots.txt Checking and Enforcement Flow**

### Autonomous Fetching Protection

The `check_may_autonomously_fetch_url()` function at [src/fetch/src/mcp_server_fetch/server.py:66-108]() implements a security layer that:

1. **Constructs robots.txt URL**: Uses `get_robots_txt_url()` [src/fetch/src/mcp_server_fetch/server.py:48-63]() to build the robots.txt URL from scheme and netloc only.
2. **Fetches robots.txt**: Makes an HTTP request with the autonomous user agent [src/fetch/src/mcp_server_fetch/server.py:75-81]().
3. **Handles HTTP Status Codes**:
   - **401/403**: Treats as explicit denial, raises `McpError` suggesting user try manual fetch [src/fetch/src/mcp_server_fetch/server.py:87-91]().
   - **Other 4xx**: Treats as "no robots.txt", allows fetching [src/fetch/src/mcp_server_fetch/server.py:92-93]().
   - **2xx/3xx**: Parses robots.txt content [src/fetch/src/mcp_server_fetch/server.py:94]().
4. **Preprocesses Content**: Strips comment lines starting with `#` [src/fetch/src/mcp_server_fetch/server.py:95-97]().
5. **Parses with Protego**: Uses the `protego` library (Google's robots.txt parser) [src/fetch/src/mcp_server_fetch/server.py:98]().
6. **Enforces Rules**: Calls `can_fetch()` with the target URL and user agent [src/fetch/src/mcp_server_fetch/server.py:99-108]().

### Error Messages

When robots.txt denies access, the error message at [src/fetch/src/mcp_server_fetch/server.py:100-108]() includes:
- The robots.txt URL.
- The user agent being used.
- The full robots.txt content.
- Guidance to use the manual fetch prompt.

**Sources:** [src/fetch/src/mcp_server_fetch/server.py:48-108](), [src/fetch/src/mcp_server_fetch/server.py:234-235]()

## Content Truncation and Pagination

```mermaid
graph LR
    subgraph "Truncation Logic - Lines 240-254"
        OriginalLen["original_length = len(content)"]
        CheckStartIndex["start_index >= original_length?"]
        NoMoreContent["Return '&lt;error&gt;No more content&lt;/error&gt;'"]
        Slice["content[start_index:start_index+max_length]"]
        CheckEmpty["truncated_content empty?"]
        CalculateRemaining["remaining = original_length -<br/>(start_index + actual_length)"]
        CheckNeedsContinuation["actual_length == max_length<br/>AND remaining > 0?"]
        AddPrompt["Append continuation prompt<br/>with next start_index"]
        Return["Return TextContent"]
    end
    
    OriginalLen --> CheckStartIndex
    CheckStartIndex -->|Yes| NoMoreContent
    CheckStartIndex -->|No| Slice
    Slice --> CheckEmpty
    CheckEmpty -->|Yes| NoMoreContent
    CheckEmpty -->|No| CalculateRemaining
    CalculateRemaining --> CheckNeedsContinuation
    CheckNeedsContinuation -->|Yes| AddPrompt
    CheckNeedsContinuation -->|No| Return
    AddPrompt --> Return
    NoMoreContent --> Return
```

**Diagram: Content Truncation and Continuation Logic**

The pagination system at [src/fetch/src/mcp_server_fetch/server.py:240-254]() enables incremental reading of large web pages:

### Pagination Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `max_length` | `int` | Maximum characters per response (default: 5000) [src/fetch/src/mcp_server_fetch/server.py:155-163]() |
| `start_index` | `int` | Character offset to start reading (default: 0) [src/fetch/src/mcp_server_fetch/server.py:164-171]() |

### Continuation Mechanism

When content exceeds `max_length`, the server:
1. Calculates `next_start = start_index + actual_content_length` [src/fetch/src/mcp_server_fetch/server.py:248]().
2. Appends an error-tagged instruction if content remains [src/fetch/src/mcp_server_fetch/server.py:249-252]():
   ```
   <error>Content truncated. Call the fetch tool with a start_index of {next_start} to get more content.</error>
   ```

This allows LLMs to autonomously request subsequent chunks by invoking the tool again with the specified `start_index`.

**Sources:** [src/fetch/src/mcp_server_fetch/server.py:240-254]()

## Configuration and Customization

### Command-Line Arguments

The server supports three configuration options passed to the `serve()` function, parsed in the `main()` entry point [src/fetch/src/mcp_server_fetch/__init__.py:4-21]():

```mermaid
graph LR
    subgraph "Configuration Options"
        UserAgent["--user-agent=VALUE<br/>Override both user agent strings"]
        IgnoreRobots["--ignore-robots-txt<br/>Disable robots.txt checks"]
        ProxyURL["--proxy-url=VALUE<br/>HTTP proxy for all requests"]
    end
    
    subgraph "Default User Agents"
        DefaultAuto["DEFAULT_USER_AGENT_AUTONOMOUS<br/>'ModelContextProtocol/1.0 (Autonomous;...'"]
        DefaultManual["DEFAULT_USER_AGENT_MANUAL<br/>'ModelContextProtocol/1.0 (User-Specified;...'"]
    end
    
    UserAgent -.overrides.-> DefaultAuto
    UserAgent -.overrides.-> DefaultManual
    
    ProxyURL -.used by.-> HTTPXClient["httpx.AsyncClient(proxies=proxy_url)"]
```

**Diagram: Configuration Options and Their Effects**

### User Agent Customization

From [src/fetch/README.md:157-169](), user agents can be customized:

```json
{
  "command": "uvx",
  "args": ["mcp-server-fetch", "--user-agent=MyCustomBot/1.0"]
}
```

Default user agents are defined at [src/fetch/src/mcp_server_fetch/server.py:23-24]():
- **Autonomous**: `ModelContextProtocol/1.0 (Autonomous; +https://github.com/modelcontextprotocol/servers)`
- **Manual**: `ModelContextProtocol/1.0 (User-Specified; +https://github.com/modelcontextprotocol/servers)`

### robots.txt Override

To disable robots.txt checking entirely [src/fetch/README.md:151-155]():

```json
{
  "command": "uvx",
  "args": ["mcp-server-fetch", "--ignore-robots-txt"]
}
```

### Proxy Configuration

To route all HTTP requests through a proxy [src/fetch/README.md:171-173]():

```json
{
  "command": "uvx",
  "args": ["mcp-server-fetch", "--proxy-url=http://proxy.example.com:8080"]
}
```

The proxy URL is passed directly to `httpx.AsyncClient` at [src/fetch/src/mcp_server_fetch/server.py:75]() and [src/fetch/src/mcp_server_fetch/server.py:119]().

**Sources:** [src/fetch/README.md:149-173](), [src/fetch/src/mcp_server_fetch/server.py:181-195](), [src/fetch/src/mcp_server_fetch/__init__.py:12-18]()

## Dependencies and External Libraries

```mermaid
graph TB
    subgraph "Core MCP Dependencies"
        MCPServer["mcp>=1.1.3<br/>Server framework"]
        MCPTypes["mcp.types<br/>Tool, Prompt, TextContent, etc."]
        MCPExceptions["mcp.shared.exceptions<br/>McpError"]
        MCPStdio["mcp.server.stdio<br/>stdio_server()"]
    end
    
    subgraph "HTTP Client"
        HTTPX["httpx>=0.27<br/>Async HTTP client"]
    end
    
    subgraph "HTML Processing"
        Readabilipy["readabilipy>=0.2.0<br/>Mozilla Readability algorithm"]
        Markdownify["markdownify>=0.13.1<br/>HTML to Markdown converter"]
    end
    
    subgraph "robots.txt Handling"
        Protego["protego>=0.3.1<br/>Google robots.txt parser"]
    end
    
    subgraph "Schema Validation"
        Pydantic["pydantic>=2.0.0<br/>Data validation"]
    end
    
    subgraph "Legacy Dependency"
        Requests["requests>=2.32.3<br/>(unused in current code)"]
    end
    
    FetchServer["Fetch Server"] --> MCPServer
    FetchServer --> HTTPX
    FetchServer --> Readabilipy
    FetchServer --> Markdownify
    FetchServer --> Protego
    FetchServer --> Pydantic
```

**Diagram: Fetch Server Dependency Graph**

### Key Dependencies

| Package | Version | Purpose | Usage Location |
|---------|---------|---------|----------------|
| `mcp` | ≥1.1.3 | MCP protocol implementation | [src/fetch/src/mcp_server_fetch/server.py:7-19]() |
| `httpx` | ≥0.27 | Async HTTP requests | [src/fetch/src/mcp_server_fetch/server.py:71](), [src/fetch/src/mcp_server_fetch/server.py:117]() |
| `readabilipy` | ≥0.2.0 | HTML content extraction | [src/fetch/src/mcp_server_fetch/server.py:36]() |
| `markdownify` | ≥0.13.1 | HTML→Markdown conversion | [src/fetch/src/mcp_server_fetch/server.py:41]() |
| `protego` | ≥0.3.1 | robots.txt parsing | [src/fetch/src/mcp_server_fetch/server.py:98]() |
| `pydantic` | ≥2.0.0 | Parameter validation | [src/fetch/src/mcp_server_fetch/server.py:151]() |

**Note:** The `requests` dependency appears in [src/fetch/pyproject.toml:25]() but is not used in the core logic; all HTTP operations use `httpx`.

**Sources:** [src/fetch/pyproject.toml:18-26](), [src/fetch/src/mcp_server_fetch/server.py:1-21]()

## Security Considerations

### Security Warning

The README prominently displays a security caution at [src/fetch/README.md:11-12]():

> [!CAUTION]
> This server can access local/internal IP addresses and may represent a security risk. Exercise caution when using this MCP server to ensure this does not expose any sensitive data.

### Security Features

1. **robots.txt Enforcement**: Prevents autonomous access to disallowed pages [src/fetch/src/mcp_server_fetch/server.py:99-108]().
2. **User Agent Distinction**: Separates autonomous from user-directed fetching [src/fetch/src/mcp_server_fetch/server.py:194-195]().
3. **Content-Type Validation**: Validates responses before processing [src/fetch/src/mcp_server_fetch/server.py:137-140]().
4. **Error Message Safety**: Sanitizes error messages in XML-like tags (`<error>`, `<useragent>`, `<url>`, `<robots>`) [src/fetch/src/mcp_server_fetch/server.py:100-108]().
5. **Timeout Protection**: 30-second timeout on HTTP requests prevents hanging connections [src/fetch/src/mcp_server_fetch/server.py:125]().

### Security Limitations

The server does **not** implement:
- IP address filtering (can access internal networks).
- URL scheme validation (limited to HTTP/HTTPS by httpx).
- Rate limiting.
- Response size limits (only post-processing truncation).

**Sources:** [src/fetch/README.md:11-12](), [src/fetch/src/mcp_server_fetch/server.py:66-148]()

## Error Handling Patterns

### MCP Error Codes

The server uses MCP error codes from [src/fetch/src/mcp_server_fetch/server.py:17-18]():

| Code | Usage | Location |
|------|-------|----------|
| `INVALID_PARAMS` | Parameter validation failures | [src/fetch/src/mcp_server_fetch/server.py:228](), [src/fetch/src/mcp_server_fetch/server.py:232](), [src/fetch/src/mcp_server_fetch/server.py:260]() |
| `INTERNAL_ERROR` | HTTP errors, robots.txt issues | [src/fetch/src/mcp_server_fetch/server.py:83-133]() |

### Error Response Patterns

```python
# Parameter validation error
raise McpError(ErrorData(code=INVALID_PARAMS, message=str(e)))

# HTTP failure
raise McpError(ErrorData(code=INTERNAL_ERROR, message=f"Failed to fetch {url}: {e!r}"))

# robots.txt denial
raise McpError(ErrorData(
    code=INTERNAL_ERROR,
    message=f"The sites robots.txt ({robot_txt_url}), specifies that autonomous fetching..."
))
```

### Prompt Error Handling

Unlike the tool handler, the prompt handler at [src/fetch/src/mcp_server_fetch/server.py:264-276]() catches `McpError` exceptions and returns them as `PromptMessage` content instead of raising them.

**Sources:** [src/fetch/src/mcp_server_fetch/server.py:224-284]()

## Windows Compatibility

The README notes a Windows-specific configuration requirement at [src/fetch/README.md:177-217](). On Windows systems, the `PYTHONIOENCODING` environment variable should be set to `utf-8` to prevent timeout issues:

```json
{
  "mcpServers": {
    "fetch": {
      "command": "uvx",
      "args": ["mcp-server-fetch"],
      "env": {
        "PYTHONIOENCODING": "utf-8"
      }
    }
  }
}
```

This addresses character encoding issues in the stdio transport on Windows.

**Sources:** [src/fetch/README.md:177-217]()

---

# Page: Memory, Time, and Sequential Thinking Servers

# Memory, Time, and Sequential Thinking Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memory/__tests__/atomic-save.test.ts](src/memory/__tests__/atomic-save.test.ts)
- [src/memory/__tests__/delete-reporting.test.ts](src/memory/__tests__/delete-reporting.test.ts)
- [src/memory/__tests__/file-path.test.ts](src/memory/__tests__/file-path.test.ts)
- [src/memory/__tests__/knowledge-graph.test.ts](src/memory/__tests__/knowledge-graph.test.ts)
- [src/memory/__tests__/search-nodes-schema.test.ts](src/memory/__tests__/search-nodes-schema.test.ts)
- [src/memory/__tests__/server-version.test.ts](src/memory/__tests__/server-version.test.ts)
- [src/memory/index.ts](src/memory/index.ts)
- [src/memory/tsconfig.json](src/memory/tsconfig.json)
- [src/memory/version.ts](src/memory/version.ts)
- [src/memory/vitest.config.ts](src/memory/vitest.config.ts)
- [src/sequentialthinking/__tests__/input-schema.test.ts](src/sequentialthinking/__tests__/input-schema.test.ts)
- [src/sequentialthinking/__tests__/server-version.test.ts](src/sequentialthinking/__tests__/server-version.test.ts)
- [src/sequentialthinking/index.ts](src/sequentialthinking/index.ts)
- [src/sequentialthinking/version.ts](src/sequentialthinking/version.ts)
- [src/time/pyproject.toml](src/time/pyproject.toml)
- [src/time/src/mcp_server_time/server.py](src/time/src/mcp_server_time/server.py)
- [src/time/test/time_server_test.py](src/time/test/time_server_test.py)

</details>



## Purpose and Scope

This document provides a technical overview of three specialized reference servers: the Memory server (knowledge graph persistence), the Time server (timezone operations), and the Sequential Thinking server (structured problem-solving). These servers illustrate how MCP can enable different types of context management and reasoning patterns.

The Memory server provides a persistent knowledge base for LLMs to store and retrieve information across sessions. The Time server offers utility for temporal reasoning and timezone conversion. The Sequential Thinking server provides a framework for dynamic, reflective problem-solving through a structured sequence of thoughts.

Sources: [src/memory/README.md:1-5](), [src/time/pyproject.toml:4-5](), [src/sequentialthinking/README.md:1-4]()

## Memory Server

### Purpose and Data Model
The Memory server implements a knowledge graph structure using entities, relations, and observations. It allows an LLM to build a long-term memory of a user's preferences, history, and relationships.

- **Entities**: Nodes in the graph representing unique identifiers (e.g., "John_Smith") with a type and associated observations [src/memory/index.ts:68-72]().
- **Relations**: Directed edges between entities describing interactions in active voice (e.g., "works_at") [src/memory/index.ts:74-78]().
- **Observations**: Atomic strings of information attached to specific entities [src/memory/README.md:35-42]().

### Implementation and Data Flow
The server uses a `KnowledgeGraphManager` class to handle I/O operations against a JSONL file [src/memory/index.ts:86-87](). The `KnowledgeGraphManager` serializes all read-modify-write graph mutations behind a single queue using `withLock` to prevent data corruption from concurrent writes [src/memory/index.ts:90-107](). It also implements atomic writes by writing to a temporary file and then renaming it, ensuring data integrity even if the process is interrupted [src/memory/index.ts:177-180]().

```mermaid
graph TD
    subgraph "Code Entity Space: Memory Server"
        McpServer["McpServer Instance"]
        KGManager["KnowledgeGraphManager"]
        Store["memory.jsonl"]
        
        subgraph "Tools (src/memory/index.ts)"
            create_entities["create_entities"]
            create_relations["create_relations"]
            add_observations["add_observations"]
            read_graph["read_graph"]
            search_nodes["search_nodes"]
        end
    end

    subgraph "Natural Language Space"
        User["User: 'Remember John is a dev'"]
        LLM["LLM reasoning"]
    end

    LLM -->|"Call create_entities"| create_entities
    create_entities --> KGManager
    KGManager -->|"Atomic Write (temp file + rename)"| Store
    LLM -->|"Call read_graph"| read_graph
    read_graph --> KGManager
    KGManager -->|"fs.readFile"| Store
```
**Diagram: Memory Server Data Flow**
Sources: [src/memory/index.ts:109-160](), [src/memory/index.ts:162-180](), [src/memory/README.md:58-129](), [src/memory/__tests__/atomic-save.test.ts:1-21]()

### Persistence and Resource Notifications
The server defaults to storing data in `memory.jsonl` located in the server's directory [src/memory/index.ts:15](). It includes a migration utility `ensureMemoryFilePath` that automatically converts legacy `memory.json` files to the newer JSONL format [src/memory/index.ts:29-62](). The `expandHome` function handles tilde expansion for `MEMORY_FILE_PATH` environment variable, allowing users to specify paths relative to their home directory [src/memory/index.ts:22-27]().

Notably, the server exposes the knowledge graph as a resource at `memory://knowledge-graph` [src/memory/README.md:132](). Mutation tools like `create_entities` or `add_observations` emit `notifications/resources/updated` for this URI, allowing subscribed clients to receive live updates of graph changes [src/memory/README.md:136]().

Sources: [src/memory/index.ts:15](), [src/memory/index.ts:22-27](), [src/memory/index.ts:29-62](), [src/memory/__tests__/file-path.test.ts:169-192]()

## Time Server

### Purpose
The Time server is a Python-based MCP implementation that provides tools for retrieving current time and converting time between IANA timezones. It automatically detects the system's local timezone using the `tzlocal` library [src/time/src/mcp_server_time/server.py:7-10]().

### Tool Reference
The server exposes two primary tools defined in the `TimeTools` enum [src/time/src/mcp_server_time/server.py:17-20]():
1. `get_current_time`: Returns the ISO-8601 formatted time, day of the week, and DST status for a given IANA timezone via the `TimeResult` model [src/time/src/mcp_server_time/server.py:61-71]().
2. `convert_time`: Calculates the difference between two timezones for a specific clock time (HH:MM) using `TimeConversionResult` [src/time/src/mcp_server_time/server.py:73-120]().

### System Architecture
```mermaid
graph LR
    subgraph "Code Entity Space: Time Server"
        TimeServerClass["class TimeServer"]
        ServeFunc["serve() function"]
        TimeToolsEnum["TimeTools enum"]
        TimeResultModel["TimeResult (Pydantic)"]
        TimeConversionResultModel["TimeConversionResult (Pydantic)"]
        
        subgraph "MCP Integration"
            ListToolsDecorator["@server.list_tools()"]
            CallToolDecorator["@server.call_tool()"]
        end
    end

    subgraph "External Dependencies"
        ZoneInfoLib["zoneinfo.ZoneInfo (IANA DB)"]
        TzLocalLib["tzlocal.get_localzone_name (System TZ)"]
    end

    CallToolDecorator --> TimeServerClass
    TimeServerClass --> ZoneInfoLib
    ServeFunc --> TzLocalLib
    TimeServerClass -.-> TimeResultModel
    TimeServerClass -.-> TimeConversionResultModel
    ListToolsDecorator --> TimeToolsEnum
    ListToolsDecorator --> TimeResultModel
    ListToolsDecorator --> TimeConversionResultModel
```
**Diagram: Time Server Architecture**
Sources: [src/time/src/mcp_server_time/server.py:17-20](), [src/time/src/mcp_server_time/server.py:22-33](), [src/time/src/mcp_server_time/server.py:41-50](), [src/time/src/mcp_server_time/server.py:53-58](), [src/time/src/mcp_server_time/server.py:60-71](), [src/time/src/mcp_server_time/server.py:73-120](), [src/time/src/mcp_server_time/server.py:123-180]()

## Sequential Thinking Server

### Purpose
The Sequential Thinking server provides a single tool, `sequentialthinking`, designed to scaffold complex reasoning. It allows the LLM to explicitly state its thought process, revise previous thoughts, and branch into alternative hypotheses [src/sequentialthinking/index.ts:25-82]().

### Thought Management Logic
The server tracks a sequence of thoughts via the `SequentialThinkingServer` class (implemented in `lib.ts`). Each thought can be a linear progression or a non-linear branch/revision [src/sequentialthinking/index.ts:24](), [src/sequentialthinking/index.ts:110](). The `processThought` method of `SequentialThinkingServer` handles the logic for managing the thought history and branching [src/sequentialthinking/index.ts:110]().

**Key Parameters for Reasoning:**
- `thoughtNumber` & `totalThoughts`: Tracks progress and allows dynamic adjustment of the reasoning depth [src/sequentialthinking/index.ts:87-88]().
- `isRevision` & `revisesThought`: Allows the model to correct earlier assumptions [src/sequentialthinking/index.ts:89-90]().
- `branchFromThought` & `branchId`: Enables exploration of multiple solution paths [src/sequentialthinking/index.ts:91-92]().
- `nextThoughtNeeded`: A boolean indicating if further thinking steps are required [src/sequentialthinking/index.ts:86](). This parameter is handled by a `coercedBoolean` Zod schema to correctly parse string representations of booleans [src/sequentialthinking/index.ts:9-17]().

### Configuration and Logging
The server supports a `DISABLE_THOUGHT_LOGGING` environment variable. When set to `true`, the server suppresses the logging of thought information to stderr [src/sequentialthinking/README.md:130]().

### Tool Interaction Flow
```mermaid
sequenceDiagram
    participant LLM as "Claude / LLM"
    participant Tool as "sequentialthinking tool"
    participant Lib as "SequentialThinkingServer (lib.ts)"
    
    LLM->>Tool: Call sequentialthinking(thought="Initial analysis", nextThoughtNeeded=true, thoughtNumber=1, totalThoughts=5)
    Tool->>Lib: processThought(args)
    Lib-->>Tool: { thoughtNumber: 1, totalThoughts: 5, nextThoughtNeeded: true, branches: [], thoughtHistoryLength: 1 }
    Tool-->>LLM: JSON Response (Structured Content)
    
    Note over LLM, Lib: ... several steps later ...
    
    LLM->>Tool: Call sequentialthinking(isRevision=true, revisesThought=1, thought="Correction...", nextThoughtNeeded=true, thoughtNumber=6, totalThoughts=6)
    Tool->>Lib: processThought(args)
    Lib-->>LLM: Updated thought history & branch info
```
**Diagram: Sequential Thinking Process**
Sources: [src/sequentialthinking/index.ts:9-17](), [src/sequentialthinking/index.ts:24](), [src/sequentialthinking/index.ts:83-107](), [src/sequentialthinking/index.ts:110](), [src/sequentialthinking/README.md:15-30]()

## Build and Deployment Summary

### TypeScript Servers (Memory, Sequential Thinking)
These servers use `npm` and `tsc` for builds.
- **Build**: Both use `McpServer` from the SDK and target Node.js [src/memory/index.ts:3](), [src/sequentialthinking/index.ts:3]().
- **Testing**: Memory uses `vitest` for graph logic verification [src/memory/__tests__/knowledge-graph.test.ts:1-5](). Sequential Thinking uses `vitest` to verify history tracking and branching [src/sequentialthinking/__tests__/lib.test.ts:1-2]().
- **Transport**: Both use `StdioServerTransport` [src/memory/index.ts:4](), [src/sequentialthinking/index.ts:4]().
- **Version Management**: Both servers derive their `SERVER_VERSION` from their respective `package.json` files, ensuring consistency [src/memory/version.ts:1-10](), [src/sequentialthinking/version.ts:1-10]().

### Python Server (Time)
The Time server uses the `uv` build system and `hatchling` backend [src/time/pyproject.toml:33-35]().
- **Dependencies**: `mcp`, `pydantic`, `tzdata`, `tzlocal` [src/time/pyproject.toml:19-24]().
- **Entry Point**: `mcp-server-time` script mapped to `mcp_server_time:main` [src/time/pyproject.toml:31]().

Sources: [src/memory/index.ts:1-10](), [src/sequentialthinking/index.ts:1-10](), [src/time/pyproject.toml:1-43](), [src/memory/version.ts:1-10](), [src/sequentialthinking/version.ts:1-10]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [ADDITIONAL.md](ADDITIONAL.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [src/filesystem/__tests__/directory-tree.test.ts](src/filesystem/__tests__/directory-tree.test.ts)
- [src/filesystem/__tests__/roots-utils.test.ts](src/filesystem/__tests__/roots-utils.test.ts)
- [src/filesystem/roots-utils.ts](src/filesystem/roots-utils.ts)

</details>



This document provides an overview of the development practices and contribution workflows for the MCP servers repository. It covers the strategic contribution policy, automated build and release pipeline, and quality standards for maintaining reference implementations.

For detailed contribution guidelines and acceptance criteria, see [Contribution Guidelines and Review Process](#3.1). For documentation of the build toolchains, see [Build Systems (TypeScript and Python)](#3.2). For details on the CI/CD workflows, see [Build and Release Pipeline](#3.3). For testing requirements and quality assurance practices, see [Testing and Quality Assurance](#3.4).

## Purpose and Scope

The MCP servers repository maintains a small, curated set of **reference implementations** that demonstrate the Model Context Protocol. As stated in [README.md:8-9](), these servers are "intended as **reference implementations** to demonstrate MCP features and SDK usage. They are meant to serve as educational examples for developers building their own MCP servers, not as production-ready solutions."

The development process is designed to:

- Maintain high-quality, maintainable reference servers.
- Prioritize demonstrations of underutilized MCP protocol features (Resources, Prompts, Roots).
- Automate versioning, testing, and publishing workflows via [.github/workflows/release.yml]().
- Redirect new server implementations to the broader ecosystem.

**This is not a general-purpose server collection.** The repository explicitly states at [README.md:5-6](): "The repository served by this README is dedicated to housing just the small number of reference servers maintained by the MCP steering group."

New server implementations must be published to the [MCP Registry](https://registry.modelcontextprotocol.io/) instead, following the [quickstart guide](https://github.com/modelcontextprotocol/registry/blob/main/docs/modelcontextprotocol-io/quickstart.mdx).

**Sources**: [README.md:1-9](), [CONTRIBUTING.md:1-24]()

## Contribution Policy

### Contribution Types and Acceptance Criteria

**What We Accept**
The repository accepts three types of contributions per [CONTRIBUTING.md:15-18]():
1. **Bug fixes** — "Help us squash those pesky bugs."
2. **Usability improvements** — "Making servers easier to use for humans and agents."
3. **Enhancements that demonstrate MCP protocol features** — Contributions that "help reference servers better illustrate underutilized aspects of the MCP protocol beyond just Tools, such as Resources, Prompts, or Roots."

**What We're Selective About**
Per [CONTRIBUTING.md:20-21](), the repository is "more selective about" other new features, especially if they're "not crucial to the server's core purpose or are highly opinionated."

**What We Don't Accept**
The repository explicitly rejects two contribution types:
1. **New server implementations** — Per [CONTRIBUTING.md:23-24](), these should be published to the MCP Server Registry instead.
2. **Server listings in README** — Per [CONTRIBUTING.md:8-9](), the repository is "**no longer accepting PRs** to add server links to the README."

### Contribution Decision Flow

```mermaid
graph TD
    START["Contribution<br/>Submitted"]
    
    TYPE{"Type?"}
    
    START --> TYPE
    
    TYPE -->|"New Server"| REJECT_SERVER["Rejected<br/>CONTRIBUTING.md:23-24"]
    TYPE -->|"README Listing"| REJECT_LISTING["Rejected<br/>CONTRIBUTING.md:8-9"]
    TYPE -->|"Enhancement"| CATEGORY
    
    REJECT_SERVER --> REGISTRY["Redirect to<br/>MCP Registry"]
    REJECT_LISTING --> REGISTRY
    
    CATEGORY{"Category?"}
    
    CATEGORY -->|"Bug Fix"| ACCEPTED["Likely Accepted<br/>CONTRIBUTING.md:16"]
    CATEGORY -->|"Usability"| ACCEPTED["Likely Accepted<br/>CONTRIBUTING.md:17"]
    CATEGORY -->|"MCP Protocol Feature"| ACCEPTED["Likely Accepted<br/>CONTRIBUTING.md:18"]
    CATEGORY -->|"Other Feature"| SELECTIVE["Selective Review<br/>CONTRIBUTING.md:20-21"]
    
    ACCEPTED --> PR_TEMPLATE["Use PR Template<br/>.github/pull_request_template.md"]
    SELECTIVE --> PR_TEMPLATE
    
    PR_TEMPLATE --> CHECKLIST["Satisfy Checklist:<br/>• Protocol knowledge<br/>• Security practices<br/>• README updates<br/>• LLM testing<br/>• Error handling"]
    
    CHECKLIST --> LANG{"Language?"}
    
    LANG -->|"TypeScript"| TS_TEST["vitest tests<br/>CONTRIBUTING.md:28"]
    LANG -->|"Python"| PY_TEST["pytest tests"]
    
    TS_TEST --> REVIEW["PR Review"]
    PY_TEST --> REVIEW
    
    REVIEW --> MERGE["Merge to main"]
    MERGE --> CI_RUN["CI Validation<br/>.github/workflows/typescript.yml<br/>.github/workflows/python.yml"]
```

**Sources**: [CONTRIBUTING.md:1-40](), [.github/pull_request_template.md:1-44](), [README.md:1-9]()

## Development Workflow

### Pull Request Template
The repository provides a comprehensive pull request template at [.github/pull_request_template.md]() that guides contributors through the submission process, requiring details on motivation, testing, and potential breaking changes [.github/pull_request_template.md:16-23]().

### Testing Framework Requirements
Per [CONTRIBUTING.md:27-28](), "When adding or configuring tests for servers implemented in TypeScript, use **vitest** as the test framework."

**TypeScript Servers**:
- Framework: `vitest` [CONTRIBUTING.md:28]()
- Build: `npm run build` [.github/workflows/typescript.yml:71]()
- Install: `npm ci` [.github/workflows/typescript.yml:67]()

**Python Servers**:
- Package manager: `uv` [.github/workflows/python.yml:39]()
- Type checking: `pyright` [.github/workflows/python.yml:89]()
- Testing: `pytest` [.github/workflows/python.yml:63]()

### Local Validation Flow

```mermaid
graph TB
    DEV["Developer<br/>Makes Changes"]
    
    DEV --> LANG{"Language?"}
    
    LANG -->|"TypeScript"| TS_VALIDATE["Local Validation"]
    LANG -->|"Python"| PY_VALIDATE["Local Validation"]
    
    TS_VALIDATE --> TS_INSTALL["npm ci"]
    TS_INSTALL --> TS_BUILD["npm run build"]
    TS_BUILD --> TS_TEST["npm test (vitest)"]
    
    PY_VALIDATE --> PY_SYNC["uv sync --frozen"]
    PY_SYNC --> PY_TYPE["uv run pyright"]
    PY_TYPE --> PY_TEST["uv run pytest"]
    
    TS_TEST --> CHECK_PASS{"All Pass?"}
    PY_TEST --> CHECK_PASS
    
    CHECK_PASS -->|"Yes"| SUBMIT_PR["Submit PR"]
    CHECK_PASS -->|"No"| FIX["Fix Issues"]
    FIX --> DEV
```

**Sources**: [CONTRIBUTING.md:26-28](), [.github/pull_request_template.md:32-41](), [.github/workflows/typescript.yml:42-48](), [.github/workflows/python.yml:46-63]()

## Build and Release Automation

The repository uses an automated release system with date-based versioning (CalVer) triggered manually by maintainers via `workflow_dispatch` [RELEASING.md:7-17]().

### Release Pipeline Architecture

```mermaid
graph TB
    TRIGGER["workflow_dispatch<br/>release.yml"]
    
    subgraph "Metadata & Detection"
        GEN_VERSION["scripts/release.py<br/>generate-version"]
        DETECT_PKG["scripts/release.py<br/>find_changed_packages"]
    end
    
    subgraph "Verification & Publishing"
        GUARD["Double-Publish Guard<br/>(Check Registry)"]
        RUN_TESTS["npm test / uv run pytest"]
        PUBLISH["Trusted Publishing<br/>(OIDC)"]
    end
    
    TRIGGER --> GEN_VERSION
    GEN_VERSION --> DETECT_PKG
    DETECT_PKG --> GUARD
    GUARD --> RUN_TESTS
    RUN_TESTS --> PUBLISH
    
    PUBLISH -->|"npm"| NPM_REG["@modelcontextprotocol/*"]
    PUBLISH -->|"PyPI"| PYPI_REG["mcp-server-*"]
```

### Release Process Details
- **Trusted Publishing**: Authentication uses OIDC trusted publishing on both npm and PyPI; no registry tokens are stored [RELEASING.md:9-12]().
- **Versioning**: Uses Calendar Versioning (CalVer) generated by `gen_version()` (e.g., `2026.7.4`) [scripts/release.py:124-127]().
- **Change Detection**: A package is considered changed if any `.py`, `.ts`, or `.md` file in its directory has been modified since the last release tag [RELEASING.md:16](), [scripts/release.py:118-119]().
- **Failures**: Failed matrix jobs can be re-run individually using `gh run rerun <run-id> --failed` [RELEASING.md:27-29]().
- **Automation Script**: The `scripts/release.py` script handles version generation, matrix creation, and package updates for both `NpmPackage` and `PyPiPackage` types [scripts/release.py:63-102]().

**Sources**: [RELEASING.md:1-49](), [.github/workflows/release.yml](), [scripts/release.py:1-215]()

## Quality Standards and Security

### Security Model
The servers are reference implementations and not production-ready solutions [SECURITY.md:7-9](). Security vulnerabilities in the SDKs should be reported through the GitHub Security Advisory process in the relevant SDK repository [SECURITY.md:14-18]().

### PR Checklist Requirements
All contributions must satisfy the checklist in [.github/pull_request_template.md:32-41](), including:
- Adherence to MCP security best practices.
- Updated server READMEs.
- Successful testing with an LLM client.
- Documented environment variables and configuration options.

**Sources**: [SECURITY.md:1-21](), [.github/pull_request_template.md:32-41]()

---
For details on specific topics, see the following child pages:
- [Contribution Guidelines and Review Process](#3.1)
- [Build Systems (TypeScript and Python)](#3.2)
- [Build and Release Pipeline](#3.3)
- [Testing and Quality Assurance](#3.4)

---

# Page: Contribution Guidelines and Review Process

# Contribution Guidelines and Review Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/readme-pr-check.yml](.github/workflows/readme-pr-check.yml)
- [.mcp.json](.mcp.json)
- [ADDITIONAL.md](ADDITIONAL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)

</details>



**Purpose**: This document defines the contribution policy, acceptance criteria, review process, and requirements for submitting changes to the MCP reference servers repository. It explains what types of contributions are accepted, how they are reviewed, and the workflow for getting changes merged.

**Scope**: Covers contribution guidelines for bug fixes, usability improvements, and MCP protocol feature demonstrations. For information about publishing new servers to the broader ecosystem, see [MCP Registry and Community Servers](#5.1). For information about the repository's educational mission and reference implementation purpose, see [Introduction to Model Context Protocol Servers](#1).

## Contribution Policy Overview

The repository maintains a **selective acceptance policy** that reflects its transition from a comprehensive server catalog to a focused set of reference implementations. The policy prioritizes contributions that improve educational value and demonstrate MCP protocol capabilities.

### Contribution Decision Flow

```mermaid
flowchart TD
    PR["Pull Request Submitted"]
    Type{Contribution Type?}
    
    NewServer["New Server Implementation"]
    ServerListing["Server Listing/Link"]
    BugFix["Bug Fix"]
    Usability["Usability Improvement"]
    MCPFeature["MCP Protocol Feature Demo"]
    OtherFeature["Other Feature Addition"]
    Docs["Documentation Change"]
    
    RegistryRedirect["❌ Rejected<br/>Redirect to MCP Registry"]
    AutoReject["❌ Auto-rejected<br/>README no longer maintains listings"]
    BugReview["✓ Review for correctness<br/>and test coverage"]
    UsabilityReview["✓ Review for human/agent<br/>usability improvements"]
    MCPReview["✓ Review for protocol<br/>demonstration value"]
    FeatureReview["⚠ Selective Review<br/>Must align with core purpose"]
    DocsReview["⚠ Selective Review<br/>Prefer ergonomic improvements"]
    
    Accepted["✓ Accepted"]
    Rejected["❌ Rejected"]
    
    PR --> Type
    Type -->|"New server in src/"| NewServer
    Type -->|"Add to README list"| ServerListing
    Type -->|"Fixes issue"| BugFix
    Type -->|"Improves UX"| Usability
    Type -->|"Demonstrates Resources/Prompts/Roots"| MCPFeature
    Type -->|"Adds functionality"| OtherFeature
    Type -->|"Updates docs"| Docs
    
    NewServer --> RegistryRedirect
    ServerListing --> AutoReject
    
    BugFix --> BugReview
    Usability --> UsabilityReview
    MCPFeature --> MCPReview
    OtherFeature --> FeatureReview
    Docs --> DocsReview
    
    BugReview --> Accepted
    UsabilityReview --> Accepted
    MCPReview --> Accepted
    FeatureReview -->|"Core to server purpose"| Accepted
    FeatureReview -->|"Not core/too opinionated"| Rejected
    DocsReview -->|"Ergonomic improvement"| Accepted
    DocsReview -->|"Documents pain points<br/>or vendor-specific"| Rejected
```

**Sources**: [CONTRIBUTING.md:1-40]()

## Accepted Contribution Types

### 1. Bug Fixes

Bug fixes are **always welcome** and receive expedited review. Contributors should:

- Identify the specific issue being resolved
- Include test cases demonstrating the bug and fix
- Document any breaking changes to existing behavior

**Example scenarios**:
- Path validation errors in [src/filesystem/path-utils.js]() or [src/filesystem/roots-utils.ts]()
- Security vulnerabilities like flag injection or path traversal in [src/git/]()
- Memory leaks in resource notifications
- Transport cleanup failures in [src/everything/]()

### 2. Usability Improvements

Improvements that make servers easier to use for **both humans and AI agents** are accepted. This includes:

- Better error messages with actionable guidance (e.g., [src/filesystem/roots-utils.ts]())
- Clearer tool annotations for LLM understanding
- Improved configuration validation
- Enhanced logging and debugging output

**Example**: Adding Roots support to the filesystem server demonstrates a usability improvement that also showcases an underutilized MCP feature [CONTRIBUTING.md:15-19]().

### 3. MCP Protocol Feature Demonstrations

Contributions that help reference servers better illustrate **underutilized aspects of the MCP protocol** are encouraged, particularly:

- **Resources**: Data sources and URI-based content access
- **Prompts**: Template workflows with arguments and completions
- **Roots**: Access control and workspace scoping, as seen in [src/filesystem/roots-utils.ts]()
- **Sampling**: LLM-to-LLM communication patterns
- **Tasks**: Asynchronous operation tracking (SEP-1686)

These contributions are prioritized because they enhance the educational mission of reference servers [README.md:8-11]().

**Sources**: [CONTRIBUTING.md:15-22](), [README.md:8-11]()

## Rejected Contribution Types

### New Server Implementations

New server implementations are **explicitly rejected** [CONTRIBUTING.md:23-25]() and redirected to the MCP Server Registry:

```mermaid
flowchart LR
    Dev["Developer with<br/>New Server Idea"]
    PR["Creates PR to<br/>servers repository"]
    Template["PR Template Shows<br/>Rejection Notice"]
    Registry["MCP Server Registry<br/>registry.modelcontextprotocol.io"]
    Quickstart["Follow Quickstart Guide<br/>modelcontextprotocol/registry"]
    
    Dev --> PR
    PR --> Template
    Template -->|"Redirects to"| Registry
    Registry --> Quickstart
    
    Template -.->|"Closes PR with<br/>Registry link"| PR
```

**Rationale**: The repository has shifted from maintaining a comprehensive catalog to focusing on a small set of reference implementations [README.md:5-9](). The broader ecosystem is better served by the centralized Registry [CONTRIBUTING.md:21-25]().

### Server Listings in README

PRs attempting to add server links to [README.md]() are **auto-rejected** by GitHub Actions [.github/workflows/readme-pr-check.yml:12-58](). The README no longer contains a list of third-party MCP servers [CONTRIBUTING.md:8-11]().

### Non-Core Feature Additions

Features that are not crucial to a server's core purpose or are highly opinionated are **selectively reviewed** [CONTRIBUTING.md:20-22](). This maintains the reference servers as minimal, focused examples.

**Sources**: [CONTRIBUTING.md:8-25](), [.github/pull_request_template.md:5-9](), [.github/workflows/readme-pr-check.yml:12-58]()

## Pull Request Requirements

### PR Template Checklist

The pull request template [.github/pull_request_template.md:1-44]() enforces a comprehensive checklist:

| Requirement Category | Checklist Items |
|---------------------|----------------|
| **Protocol Understanding** | Read MCP Protocol Documentation |
| **Security** | Follow MCP security best practices |
| **Documentation** | Update server README accordingly |
| **Testing** | Test with LLM client, ensure all tests pass |
| **Code Quality** | Follow style guidelines, add error handling |
| **Configuration** | Document environment variables and options |

### Required PR Information

```mermaid
flowchart TB
    PRSubmit["Pull Request Submission"]
    
    subgraph "Required Sections"
        Desc["Description<br/>Brief overview of changes"]
        ServerDetails["Server Details<br/>- Which server modified<br/>- What aspects changed"]
        Motivation["Motivation and Context<br/>- Why is change needed<br/>- Problem being solved"]
        Testing["Testing Details<br/>- LLM client used<br/>- Scenarios tested"]
        Breaking["Breaking Changes<br/>- Configuration updates needed<br/>- Backward compatibility"]
    end
    
    subgraph "Change Type"
        ChangeType["Types of Changes<br/>- Bug fix<br/>- New feature<br/>- Breaking change<br/>- Documentation"]
    end
    
    subgraph "Implementation Details"
        Context["Additional Context<br/>- Implementation notes<br/>- Design decisions"]
    end
    
    PRSubmit --> Desc
    PRSubmit --> ServerDetails
    PRSubmit --> Motivation
    PRSubmit --> Testing
    PRSubmit --> Breaking
    PRSubmit --> ChangeType
    PRSubmit --> Context
```

**Sources**: [.github/pull_request_template.md:1-44]()

### Testing Requirements

#### TypeScript Servers

For servers in `src/everything/`, `src/filesystem/`, `src/memory/`, and `src/sequentialthinking/`:

- **Test framework**: `vitest` (required) [CONTRIBUTING.md:26-28]()
- **LLM client testing**: Manual verification with an LLM client is required [.github/pull_request_template.md:37-37]()

#### Python Servers

For servers in `src/git/`, `src/fetch/`, and `src/time/`:

- **Test framework**: `pytest`
- **Package Manager**: `uv` is recommended for ease of use and setup [README.md:66-70]()
- **Type checking**: `pyright`
- **Linting**: `ruff`
- **LLM client testing**: Manual verification required [.github/pull_request_template.md:37-37]()

**Sources**: [CONTRIBUTING.md:26-28](), [.github/pull_request_template.md:19-21](), [README.md:66-70]()

## Review Process

### Automated Verification

The repository uses GitHub Actions to automate several parts of the review process:

1.  **README Protection**: The `readme-pr-check.yml` workflow [.github/workflows/readme-pr-check.yml:1-111]() automatically flags PRs that only modify the `README.md`, prompting the user to confirm they are not adding a new server.
2.  **Claude Code Integration**: The `claude.yml` workflow [.github/workflows/claude.yml:1-49]() allows maintainers to trigger `Claude Code` for automated code reviews.
3.  **MCP Docs Lookups**: Claude uses the `mcp-docs` server [.mcp.json:3-7]() to access latest protocol documentation during reviews [.github/workflows/claude.yml:47-49]().

### Review Stages

```mermaid
flowchart TB
    PROpen["PR Opened"]
    
    AutoCheck["Automated Checks<br/>- GitHub Actions CI<br/>- Build verification<br/>- README check"]
    
    InitialReview{Initial Review}
    
    TypeCheck["Type Classification<br/>- Bug fix: Fast track<br/>- Usability: Standard review<br/>- MCP feature: Deep review<br/>- Other: Selective"]
    
    TechReview["Technical Review<br/>- Code quality<br/>- Test coverage<br/>- Security practices<br/>- Error handling"]
    
    ValueReview["Educational Value Review<br/>- Demonstrates MCP patterns<br/>- Maintains focus<br/>- Avoids complexity creep"]
    
    Changes{Changes Requested?}
    Revision["Contributor Revisions"]
    
    Approval["✓ Approved"]
    Merge["Merged to main"]
    
    Reject["❌ Rejected<br/>With explanation"]
    
    PROpen --> AutoCheck
    AutoCheck -->|"Pass"| InitialReview
    AutoCheck -->|"Fail"| Revision
    
    InitialReview -->|"Fits policy"| TypeCheck
    InitialReview -->|"Doesn't fit policy"| Reject
    
    TypeCheck --> TechReview
    TechReview --> ValueReview
    
    ValueReview --> Changes
    Changes -->|"Yes"| Revision
    Revision --> TechReview
    
    Changes -->|"No"| Approval
    Approval --> Merge
```

**Sources**: [.github/workflows/readme-pr-check.yml:1-111](), [.github/workflows/claude.yml:1-49](), [CONTRIBUTING.md:15-25]()

## Coding Guidelines

The `claude.yml` workflow includes specific instructions for Claude, which serve as coding guidelines for contributors:

### TypeScript Style
- **ES Modules**: Must use `.js` extensions in import paths.
- **Validation**: Use **Zod** schemas for tool input validation.
- **Naming**: Use verb-first tool names (e.g., `get-file-info`).
- **Node.js**: Targets Node 22.

### Python Style
- **Type Hints**: Enforced via `pyright`.
- **Async**: Use async/await patterns, particularly for I/O bound tasks like in the fetch server.
- **Version**: Minimum Python >= 3.10.

### Security Standards
All servers must implement:
- **Input validation**: Before executing operations.
- **Path validation**: Prevents traversal (e.g., `parseRootUri` in [src/filesystem/roots-utils.ts]()).
- **Tool Hints**: Set `readOnlyHint`, `idempotentHint`, and `destructiveHint` as per MCP spec.

**Sources**: [.github/workflows/claude.yml:47-49](), [src/filesystem/roots-utils.ts]()

---

# Page: Build Systems (TypeScript and Python)

# Build Systems (TypeScript and Python)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/everything/package.json](src/everything/package.json)
- [src/everything/tsconfig.json](src/everything/tsconfig.json)
- [src/fetch/uv.lock](src/fetch/uv.lock)
- [src/filesystem/package.json](src/filesystem/package.json)
- [src/git/pyproject.toml](src/git/pyproject.toml)
- [src/git/uv.lock](src/git/uv.lock)
- [src/memory/package.json](src/memory/package.json)
- [src/sequentialthinking/package.json](src/sequentialthinking/package.json)
- [src/time/uv.lock](src/time/uv.lock)

</details>



This document describes the build toolchains used for compiling, testing, and packaging the MCP reference servers. The repository maintains two parallel build systems: npm-based tooling for TypeScript servers and uv-based tooling for Python servers. Each ecosystem uses language-specific package managers, compilers, test frameworks, and type checkers to ensure code quality and distribution readiness.

## TypeScript Build System

The TypeScript servers utilize npm workspaces to manage a monorepo structure where multiple packages share dependencies and build configurations.

### Workspace Configuration

The root `package.json` defines the monorepo structure using npm workspaces [package.json:11-13]():

```json
"workspaces": [
  "src/*"
]
```

This configuration treats each directory under `src/` as an independent npm package while allowing shared dependency resolution. The workspace includes:

- `@modelcontextprotocol/server-everything` - [src/everything/package.json:2]()
- `@modelcontextprotocol/server-filesystem` - [src/filesystem/package.json:2]()
- `@modelcontextprotocol/server-memory` - [src/memory/package.json:2]()
- `@modelcontextprotocol/server-sequential-thinking` - [src/sequentialthinking/package.json:2]()

Sources: [package.json:11-13](), [package-lock.json:1-20]()

### TypeScript Compiler Configuration

Each TypeScript server defines a `build` script that invokes the TypeScript compiler (`tsc`) to transpile source code to JavaScript. The build process involves:

1.  **Compilation**: Runs `tsc` to compile TypeScript files to `dist/`. The project targets ES2022/Node16 modules [src/everything/package.json:14]().
2.  **Asset copying**: Uses `shx cp` to copy non-TypeScript assets like documentation [src/everything/package.json:22]().
3.  **Permissions**: Applies `shx chmod +x` to make entry point scripts executable [src/filesystem/package.json:22]().

Example build script from `server-everything` [src/everything/package.json:22]():
```json
"build": "tsc && shx cp -r docs dist/ && shx chmod +x dist/*.js"
```

The `shx` package provides cross-platform shell command compatibility [src/everything/package.json:44]().

Sources: [src/everything/package.json:21-31](), [src/filesystem/package.json:21-26]()

### Build Scripts and npm Scripts

All TypeScript servers implement a consistent set of npm scripts:

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `tsc && shx chmod +x dist/*.js` | Compile TypeScript and make entry points executable |
| `prepare` | `npm run build` | Lifecycle hook that runs before package packing/publishing |
| `watch` | `tsc --watch` | Continuous compilation during development |
| `test` | `vitest run --coverage` | Execute test suite with V8 coverage |

Sources: [src/filesystem/package.json:21-26](), [src/memory/package.json:21-26](), [src/sequentialthinking/package.json:21-26]()

### Dependency Management

TypeScript servers share a common dependency on the MCP SDK [src/everything/package.json:33]():

```json
"dependencies": {
  "@modelcontextprotocol/sdk": "^1.30.0"
}
```

The root `package-lock.json` manages version resolution across all workspace packages [package-lock.json:1-20](). Development dependencies include `vitest` for testing and `typescript` for type checking [src/filesystem/package.json:39-40](). Node 22 is the standard runtime for CI and publishing [.github/workflows/release.yml:178]().

Sources: [src/everything/package.json:32-48](), [src/filesystem/package.json:27-42](), [package-lock.json:1-20](), [.github/workflows/release.yml:178]()

## Python Build System

Python servers use modern Python packaging tools centered around `uv` for fast, reliable dependency management and isolated environment execution.

### Package Manager: uv

The Python build pipeline in GitHub Actions uses `uv` for dependency installation and environment management [.github/workflows/python.yml:38-40](). It provides:

- **Fast dependency resolution**: Used via `uv sync` [.github/workflows/python.yml:48]().
- **Deterministic installs**: Using `--frozen` or `--locked` flags to respect lockfiles [.github/workflows/python.yml:48, 85]().
- **Isolated execution**: Using `uv run` for tests and type checking [.github/workflows/python.yml:63, 89]().
- **Build Backend**: Uses `hatchling` as the build backend defined in `pyproject.toml` [src/git/pyproject.toml:32-34]().

Sources: [.github/workflows/python.yml:36-91](), [src/git/pyproject.toml:32-34]()

### Type Checking and Testing

Python servers utilize `pyright` for static type checking and `pytest` for unit testing. These are executed within the `uv` environment during CI [.github/workflows/python.yml:63, 89]():

- **Pyright**: Validates type safety via `uv run --frozen pyright` [.github/workflows/python.yml:89]().
- **Pytest**: Executes the test suite via `uv run pytest` [.github/workflows/python.yml:63]().
- **Ruff**: Included in `dev-dependencies` for linting and formatting [src/git/pyproject.toml:37]().

The CI workflow dynamically detects Python packages by searching for `pyproject.toml` files in the `src/` directory [.github/workflows/python.yml:23-26]().

Sources: [.github/workflows/python.yml:12-62](), [.github/workflows/python.yml:85-88](), [src/git/pyproject.toml:37-43]()

## Build System Architecture

Title: Build System Component Architecture
```mermaid
graph TB
    subgraph "TypeScript Ecosystem"
        npm["npm<br/>Package Manager"]
        tsc["tsc<br/>TypeScript Compiler"]
        vitest["vitest<br/>Test Framework"]
        coverage["coverage-v8<br/>Code Coverage"]
        
        package_json["package.json<br/>Configuration"]
        package_lock["package-lock.json<br/>Dependency Lock"]
        
        src_ts["src/*.ts<br/>TypeScript Source"]
        dist_js["dist/*.js<br/>Compiled Output"]
        
        npm --> package_json
        npm --> package_lock
        package_json --> tsc
        src_ts --> tsc
        tsc --> dist_js
        
        package_json --> vitest
        vitest --> coverage
        src_ts --> vitest
    end
    
    subgraph "Python Ecosystem"
        uv["uv<br/>Package Manager"]
        pyright["pyright<br/>Type Checker"]
        pytest["pytest<br/>Test Framework"]
        hatchling["hatchling<br/>Build Backend"]
        
        pyproject["pyproject.toml<br/>Configuration"]
        
        src_py["src/*.py<br/>Python Source"]
        dist_whl["dist/*.whl<br/>Wheel Package"]
        
        uv --> pyproject
        pyproject --> pytest
        pyproject --> pyright
        pyproject --> hatchling
        
        src_py --> uv
        uv --> dist_whl
        
        src_py --> pytest
        src_py --> pyright
    end
    
    subgraph "Shared Infrastructure"
        github["GitHub Actions<br/>CI/CD Workflows"]
    end
    
    dist_js --> github
    dist_whl --> github
```
Sources: [package.json:11-19](), [src/everything/package.json:21-31](), [.github/workflows/python.yml:1-98](), [.github/workflows/typescript.yml:1-70](), [src/git/pyproject.toml:32-34]()

## Build Process Workflows

Title: Build Process Workflows (Natural Language to Code)
```mermaid
graph LR
    subgraph "TypeScript Build Flow"
        TS_Install["npm ci<br/>Install dependencies"]
        TS_Compile["npm run build<br/>tsc compiler"]
        TS_Test["npm test<br/>vitest runner"]
        TS_Output["dist/index.js<br/>JavaScript artifact"]
        
        TS_Install --> TS_Compile
        TS_Compile --> TS_Test
        TS_Test --> TS_Output
    end
    
    subgraph "Python Build Flow"
        PY_Install["uv sync<br/>Sync dependencies"]
        PY_Check["uv run pyright<br/>Static analysis"]
        PY_Test["uv run pytest<br/>Unit tests"]
        PY_Build["uv build<br/>Build backend"]
        PY_Output["dist/*.whl<br/>Wheel artifact"]
        
        PY_Install --> PY_Check
        PY_Check --> PY_Test
        PY_Test --> PY_Build
        PY_Build --> PY_Output
    end
```
Sources: [.github/workflows/typescript.yml:42-69](), [.github/workflows/python.yml:46-91](), [src/filesystem/package.json:21-26]()

## Build Commands Reference

### TypeScript Commands (via npm)

| Command | Description | Implementation Detail |
|---------|-------------|-----------------------|
| `npm install` | Install workspace dependencies | [package.json:11-13]() |
| `npm run build` | Build all workspace packages | [package.json:16]() |
| `npm test` | Run vitest suite with coverage | [src/everything/package.json:30]() |
| `npm run watch` | Incremental compilation | [src/filesystem/package.json:24]() |

Sources: [package.json:15-20](), [src/everything/package.json:21-31](), [src/filesystem/package.json:21-26]()

### Python Commands (via uv)

| Command | Description | CI Usage |
|---------|-------------|----------|
| `uv sync --frozen` | Install locked dependencies | [.github/workflows/python.yml:48]() |
| `uv run pytest` | Execute test suite | [.github/workflows/python.yml:63]() |
| `uv run pyright` | Static type checking | [.github/workflows/python.yml:89]() |
| `uv build` | Package wheel/sdist via hatchling | [.github/workflows/python.yml:91]() |

Sources: [.github/workflows/python.yml:46-91](), [src/git/pyproject.toml:32-34]()

## CI/CD Integration

The build systems are orchestrated by GitHub Actions. The `detect-packages` job in both workflows dynamically identifies servers to build based on the presence of configuration files:

- **TypeScript Detection**: Searches for `package.json` files while ignoring `node_modules` [.github/workflows/typescript.yml:24]().
- **Python Detection**: Searches for `pyproject.toml` files in the `src/` directory [.github/workflows/python.yml:25]().

The workflows ensure that every push and pull request undergoes full installation, testing, and building to maintain the integrity of the reference implementations [RELEASING.md:16-18](). The release process also uses a `scripts/release.py` script to generate versions and matrix configurations for publishing [.github/workflows/release.yml:33-63]().

Sources: [.github/workflows/typescript.yml:1-72](), [.github/workflows/python.yml:1-99](), [RELEASING.md:1-20](), [.github/workflows/release.yml:33-63]()

---

# Page: Build and Release Pipeline

# Build and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/typescript.yml](.github/workflows/typescript.yml)
- [RELEASING.md](RELEASING.md)
- [scripts/release.py](scripts/release.py)

</details>



This document describes the automated build and release infrastructure for the MCP servers repository. The pipeline implements continuous integration (CI) for all pull requests and main branch commits, and continuous deployment (CD) via manually triggered releases. The system uses GitHub Actions workflows for orchestration and custom Python scripts for version management.

For information about testing requirements and quality assurance, see [3.4 Testing and Quality Assurance](). For details on Docker image configuration, see [4.2 Docker Deployment]().

## Pipeline Architecture

The repository implements three GitHub Actions workflows that collectively manage the build, test, and release lifecycle:

1.  **Python Workflow** - CI for Python packages in [.github/workflows/python.yml:1-99]().
2.  **TypeScript Workflow** - CI for TypeScript packages in [.github/workflows/typescript.yml:1-72]().
3.  **Release Workflow** - Automated release orchestration in [.github/workflows/release.yml:1-200]().

Each workflow uses dynamic package detection to discover and process servers independently, enabling parallel execution and granular control over the build pipeline.

### High-Level Workflow Orchestration

Title: Workflow Orchestration Data Flow
```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request"]
        PUSH["Push to main"]
        MANUAL["workflow_dispatch<br/>(Manual Trigger)"]
    end
    
    subgraph "CI Workflows"
        PY_CI[".github/workflows/python.yml"]
        TS_CI[".github/workflows/typescript.yml"]
        
        PY_DETECT["detect-packages job<br/>Find pyproject.toml"]
        PY_TEST["test job<br/>uv sync + pytest"]
        PY_BUILD["build job<br/>pyright + uv build"]
        
        TS_DETECT["detect-packages job<br/>Find package.json"]
        TS_TEST["test job<br/>npm ci + npm test"]
        TS_BUILD["build job<br/>npm ci + npm run build"]
    end
    
    subgraph "CD Release Workflow"
        RELEASE[".github/workflows/release.yml"]
        
        CREATE_META["create-metadata job<br/>scripts/release.py"]
        UPDATE_PKG["update-packages job<br/>Version bump + git tag"]
        PUBLISH_PY["publish-pypi job<br/>Parallel matrix"]
        PUBLISH_NPM["publish-npm job<br/>Parallel matrix"]
    end
    
    subgraph "Distribution"
        NPM["npm Registry<br/>OIDC Trusted Publishing"]
        PYPI["PyPI Registry<br/>OIDC Trusted Publishing"]
        GH_TAGS["Git Tags<br/>CalVer vYYYY.M.D"]
    end
    
    PR --> PY_CI
    PR --> TS_CI
    PUSH --> PY_CI
    PUSH --> TS_CI
    
    MANUAL --> RELEASE
    
    PY_CI --> PY_DETECT
    PY_DETECT --> PY_TEST
    PY_TEST --> PY_BUILD
    
    TS_CI --> TS_DETECT
    TS_DETECT --> TS_TEST
    TS_TEST --> TS_BUILD
    
    RELEASE --> CREATE_META
    CREATE_META --> UPDATE_PKG
    UPDATE_PKG --> PUBLISH_PY
    UPDATE_PKG --> PUBLISH_NPM
    
    PUBLISH_NPM --> NPM
    PUBLISH_PY --> PYPI
    UPDATE_PKG --> GH_TAGS
```

**Sources:** [.github/workflows/release.yml:1-200](), [.github/workflows/python.yml:1-99](), [.github/workflows/typescript.yml:1-72](), [RELEASING.md:5-20]()

## Package Detection and Matrix Strategy

The pipeline automatically discovers packages by scanning the `src/` directory for configuration files. This enables the monorepo to scale without manual workflow updates as servers are added or removed.

### Detection Mechanism

**Python Package Detection:**
The `detect-packages` job in [.github/workflows/python.yml:14-26]() searches for `pyproject.toml` files:
```bash
find . -name pyproject.toml -exec dirname {} \; | sed 's/^\.\///' | jq -R -s -c 'split("\n")[:-1]'
```

**TypeScript Package Detection:**
The `detect-packages` job in [.github/workflows/typescript.yml:14-25]() searches for `package.json` files:
```bash
find . -name package.json -not -path "*/node_modules/*" -exec dirname {} \; | sed 's/^\.\///' | jq -R -s -c 'split("\n")[:-1]'
```

### Matrix Strategy Implementation

The matrix strategy enables parallel execution of test, build, and publish jobs. Each package runs independently with `fail-fast: false` ([.github/workflows/release.yml:110](), [.github/workflows/release.yml:162]()) to ensure one package failure doesn't block others.

Title: Matrix Expansion and Parallel Execution
```mermaid
graph LR
    subgraph "Detection Phase"
        FIND["find command<br/>searches src/"]
        JQ["jq processing<br/>JSON array output"]
    end
    
    subgraph "Matrix Expansion"
        OUTPUT["GitHub Actions output<br/>packages=['fetch', 'git', 'time']"]
        STRATEGY["strategy.matrix.package<br/>fromJson(...)"]
    end
    
    subgraph "Parallel Execution"
        JOB1["Job: Build fetch"]
        JOB2["Job: Build git"]
        JOB3["Job: Build time"]
    end
    
    FIND --> JQ
    JQ --> OUTPUT
    OUTPUT --> STRATEGY
    STRATEGY --> JOB1
    STRATEGY --> JOB2
    STRATEGY --> JOB3
```

**Sources:** [.github/workflows/python.yml:14-33](), [.github/workflows/typescript.yml:14-31](), [.github/workflows/release.yml:109-113]()

## Python CI Workflow

The Python workflow ([.github/workflows/python.yml]()) implements a pipeline for Python-based servers using `uv`.

### Test and Build Jobs
1.  **Dependency Installation:** Uses `uv sync --frozen --all-extras --dev` ([.github/workflows/python.yml:48]()).
2.  **Test Detection:** Checks for `tests/`, `test/`, or `pytest` in `pyproject.toml` ([.github/workflows/python.yml:50-59]()).
3.  **Type Checking:** Executes `uv run --frozen pyright` ([.github/workflows/python.yml:89]()).
4.  **Distribution:** Runs `uv build` to generate wheel and sdist ([.github/workflows/python.yml:93]()).

**Sources:** [.github/workflows/python.yml:1-99]()

## TypeScript CI Workflow

The TypeScript workflow ([.github/workflows/typescript.yml]()) manages npm packages.

### Test and Build Jobs
1.  **Dependency Installation:** Runs `npm ci` ([.github/workflows/typescript.yml:44]()).
2.  **Test Execution:** Runs `npm test --if-present` ([.github/workflows/typescript.yml:48]()).
3.  **Build Execution:** Compiles packages via `npm run build` ([.github/workflows/typescript.yml:71]()).

**Sources:** [.github/workflows/typescript.yml:1-72]()

## Automated Release Pipeline

The release workflow ([.github/workflows/release.yml]()) orchestrates the release process when manually triggered via `workflow_dispatch`.

### Version Generation and Change Detection
The process uses [scripts/release.py]() to manage versioning:
- **CalVer Versioning:** `gen_version()` creates versions in `YYYY.M.D` format ([scripts/release.py:124-127]()).
- **Change Detection:** `has_changes()` checks for `.py`, `.ts`, or `.md` file modifications relative to the last release tag using `git diff --name-only` ([scripts/release.py:104-121]()).
- **Package Selection:** `find_changed_packages()` yields packages that require updates based on detected changes ([scripts/release.py:130-136]()).

### Package Metadata & Versioning Logic

Title: Release Script Class Relationships
```mermaid
classDiagram
    class Package {
        <<interface>>
        +path: Path
        +package_name() str
        +update_version(version: Version)
    }
    class NpmPackage {
        +path: Path
        +package_name()
        +update_version(version)
    }
    class PyPiPackage {
        +path: Path
        +package_name()
        +update_version(version)
    }
    Package <|.. NpmPackage
    Package <|.. PyPiPackage

    class ReleaseScript {
        +gen_version() Version
        +has_changes(path, git_hash) bool
        +find_changed_packages(directory, git_hash)
        +update_packages(directory, git_hash)
    }
```

- **NpmPackage:** Updates `version` in `package.json` using `json.load` ([scripts/release.py:70-76]()).
- **PyPiPackage:** Updates `project.version` in `pyproject.toml` using `tomlkit` to preserve formatting, then runs `uv lock` to synchronize ([scripts/release.py:91-101]()).

**Sources:** [scripts/release.py:54-136](), [RELEASING.md:16-18]()

## Release Execution Workflow

The release process follows a strictly ordered sequence of jobs:

1.  **create-metadata:** Determines the `last-release` hash ([.github/workflows/release.yml:23]()), generates the new version ([.github/workflows/release.yml:33]()), and produces matrix arrays for npm and PyPI packages that have changes ([.github/workflows/release.yml:50-63]()).
2.  **update-packages:** Runs `update-packages` in the release script ([.github/workflows/release.yml:85]()), commits changes, and creates/pushes a new git tag ([.github/workflows/release.yml:100-102]()).
3.  **publish-pypi / publish-npm:** Parallel jobs that checkout the newly created tag and build/publish changed packages ([.github/workflows/release.yml:106-200]()).
    - `publish-npm` includes a safety check using `npm view` to verify if the version already exists on the registry ([.github/workflows/release.yml:190-198]()).
    - `publish-pypi` uses `skip-existing: true` as a safety guard ([.github/workflows/release.yml:156]()).

**Sources:** [.github/workflows/release.yml:7-200](), [scripts/release.py:144-211](), [RELEASING.md:5-20]()

## Distribution Channels

The pipeline uses OIDC trusted publishing for both registries, removing the need for long-lived secrets.

| Channel | Naming Convention | Auth Mechanism |
| :--- | :--- | :--- |
| **npm** | `@modelcontextprotocol/*` | OIDC Trusted Publishing + Provenance ([RELEASING.md:11]()) |
| **PyPI** | `mcp-server-*` | OIDC Trusted Publishing via `pypa/gh-action-pypi-publish` ([RELEASING.md:12]()) |
| **GitHub** | `vYYYY.M.D` tags | GITHUB_TOKEN ([.github/workflows/release.yml:71]()) |

**Sources:** [RELEASING.md:9-12](), [.github/workflows/release.yml:116](), [.github/workflows/release.yml:169]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everything/__tests__/prompts.test.ts](src/everything/__tests__/prompts.test.ts)
- [src/everything/__tests__/registrations.test.ts](src/everything/__tests__/registrations.test.ts)
- [src/everything/__tests__/resources.test.ts](src/everything/__tests__/resources.test.ts)
- [src/everything/__tests__/server.test.ts](src/everything/__tests__/server.test.ts)
- [src/everything/vitest.config.ts](src/everything/vitest.config.ts)
- [src/filesystem/vitest.config.ts](src/filesystem/vitest.config.ts)
- [src/memory/__tests__/resource.test.ts](src/memory/__tests__/resource.test.ts)
- [src/sequentialthinking/__tests__/lib.test.ts](src/sequentialthinking/__tests__/lib.test.ts)
- [src/sequentialthinking/lib.ts](src/sequentialthinking/lib.ts)
- [src/sequentialthinking/tsconfig.json](src/sequentialthinking/tsconfig.json)
- [src/sequentialthinking/vitest.config.ts](src/sequentialthinking/vitest.config.ts)

</details>



## Purpose and Scope

This document covers the testing strategies, quality assurance processes, and validation patterns used across the MCP reference servers repository. It focuses on the technical implementation of tests, test infrastructure, and security validation. For information about the build pipeline that runs these tests, see [Build and Release Pipeline](#3.3).

The repository maintains two parallel testing ecosystems corresponding to its TypeScript and Python implementations. Each ecosystem uses language-appropriate testing frameworks, coverage tools, and type checking systems while maintaining consistent quality standards.

---

## Testing Strategy Overview

The testing strategy bridges the gap between high-level protocol requirements and low-level code implementations, ensuring that both TypeScript and Python servers adhere to the Model Context Protocol specifications.

### Natural Language to Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Requirements"
        NL_Tool["Tool Execution Safety"]
        NL_Path["Path Access Control"]
        NL_Proto["Protocol Compliance"]
        NL_Thought["Sequential Thinking Logic"]
    end

    subgraph "Code Entity Space (TypeScript)"
        TS_Vitest["vitest"]
        TS_McpServer["McpServer Class"]
        TS_Register["registerTool()"]
        TS_Validate["validatePath()"]
        TS_SeqThink["SequentialThinkingServer.processThought()"]
    end

    subgraph "Code Entity Space (Python)"
        PY_Pytest["pytest"]
        PY_Server["mcp.server.Server"]
        PY_Validate["validate_repo_path()"]
        PY_Injection["BadName Exception"]
    end

    NL_Tool --> TS_Register
    NL_Tool --> PY_Injection
    NL_Path --> TS_Validate
    NL_Path --> PY_Validate
    NL_Proto --> TS_McpServer
    NL_Proto --> PY_Server
    NL_Thought --> TS_SeqThink
```

**Sources:** [src/git/src/mcp_server_git/server.py:4-14](), [src/everything/__tests__/registrations.test.ts:19-46](), [src/filesystem/index.ts:192-192](), [src/sequentialthinking/lib.ts:52-98]()

---

## TypeScript Testing Infrastructure

### Vitest Configuration

TypeScript servers use `vitest` as their primary test runner. The infrastructure supports mocking the `McpServer` class to validate tool registration and handler behavior without requiring full transport initialization.

**Mocking Pattern for MCP Servers:**
The `everything` server uses a factory-style mock to capture registered handlers for unit testing:
[src/everything/__tests__/registrations.test.ts:5-17]()

```typescript
function createMockServer() {
  return {
    registerTool: vi.fn(),
    registerPrompt: vi.fn(),
    registerResource: vi.fn(),
    server: {
      getClientCapabilities: vi.fn(() => ({})),
      setRequestHandler: vi.fn(),
    },
    sendLoggingMessage: vi.fn(),
    sendResourceUpdated: vi.fn(),
  } as unknown as McpServer;
}
```

Each TypeScript server has its own `vitest.config.ts` [src/everything/vitest.config.ts:1-14](), [src/filesystem/vitest.config.ts:1-14](), [src/sequentialthinking/vitest.config.ts:1-14]() which defines test globals, environment, and coverage settings. For example, the `everything` server's configuration includes:
```typescript
export default defineConfig({
  test: {
    globals: true,
    environment: 'node',
    include: ['**/__tests__/**/*.test.ts'],
    coverage: {
      provider: 'v8',
      include: ['**/*.ts'],
      exclude: ['**/__tests__/**', '**/dist/**'],
    },
  },
});
```
This ensures that tests are run in a Node.js environment, only `.test.ts` files within `__tests__` directories are included, and coverage reports are generated for TypeScript files, excluding test and build artifacts.

**Sources:** [src/everything/__tests__/registrations.test.ts:5-17](), [src/everything/__tests__/prompts.test.ts:9-21](), [src/everything/vitest.config.ts:1-14](), [src/filesystem/vitest.config.ts:1-14](), [src/sequentialthinking/vitest.config.ts:1-14]()

### Test Categories

| Category | Description | Key Files |
|----------|-------------|-----------|
| **Integration Tests** | Validates full tool lifecycle and `structuredContent` schema compliance. | [src/filesystem/__tests__/structured-content.test.ts:18-170]() |
| **Registration Tests** | Ensures tools/prompts/resources are correctly registered with the server. | [src/everything/__tests__/registrations.test.ts:19-152]() |
| **Resource Tests** | Validates URI templates and content generation for dynamic resources. | [src/everything/__tests__/resources.test.ts:27-170]() |
| **Prompt Tests** | Validates prompt message generation and argument handling. | [src/everything/__tests__/prompts.test.ts:23-179]() |
| **Sequential Thinking** | Validates thought history, branching, and revision logic in `SequentialThinkingServer`. | [src/sequentialthinking/__tests__/lib.test.ts:28-227]() |
| **Memory Resource Tests** | Validates knowledge graph resource registration and subscription handling. | [src/memory/__tests__/resource.test.ts:10-96]() |

**Sources:** [src/filesystem/__tests__/structured-content.test.ts:18-170](), [src/everything/__tests__/registrations.test.ts:19-152](), [src/everything/__tests__/resources.test.ts:27-170](), [src/everything/__tests__/prompts.test.ts:23-179](), [src/sequentialthinking/__tests__/lib.test.ts:28-227](), [src/memory/__tests__/resource.test.ts:10-96]()

---

## Python Testing Infrastructure

### Pytest Configuration

Python servers use `pytest` with `pytest-asyncio` for handling asynchronous MCP server operations. Configuration is managed via `pyproject.toml` [src/fetch/pyproject.toml:42-44]().

**Test Discovery and Environment:**
- **Git Server:** Uses `git.Repo.init` within fixtures to create isolated test environments [src/git/tests/test_server.py:22-33]().
- **Fetch Server:** Uses `unittest.mock.AsyncMock` to simulate HTTP responses and robots.txt parsing [src/fetch/tests/test_server.py:94-111]().

### Integration Mapping

```mermaid
graph LR
    subgraph "Testing Logic"
        Fixture["test_repository fixture"]
        Mock["AsyncMock(httpx.AsyncClient)"]
    end

    subgraph "Server Implementation"
        GitFunc["git_checkout()"]
        FetchFunc["check_may_autonomously_fetch_url()"]
    end

    subgraph "Validation"
        Assert1["assert 'Switched to' in result"]
        Assert2["pytest.raises(McpError)"]
    end

    Fixture --> GitFunc --> Assert1
    Mock --> FetchFunc --> Assert2
```

**Sources:** [src/git/tests/test_server.py:35-41](), [src/fetch/tests/test_server.py:112-129]()

---

## Security and Quality Assurance Patterns

### 1. Path Validation and Normalization
The `filesystem` server employs rigorous path validation to prevent directory traversal. It resolves symlinks and maintains a global list of allowed directories.

**Implementation Logic:**
- Resolving symlinks during startup to ensure real paths are known [src/filesystem/index.ts:51-54]().
- Using `validatePath()` within tool handlers to enforce boundaries [src/filesystem/index.ts:192-192]().
- Rejection of path traversal attempts in the `git` server using `relative_to` for boundary checks [src/git/src/mcp_server_git/server.py:136-150]().

**Sources:** [src/filesystem/index.ts:45-94](), [src/git/tests/test_server.py:112-126](), [src/git/src/mcp_server_git/server.py:136-150]()

### 2. Flag Injection Protection
The `git` server implements defense-in-depth by rejecting any input starting with `-` for targets and timestamps, preventing malicious flag injection into underlying git commands.

**Implementation Site:**
[src/git/src/mcp_server_git/server.py:123-124]()
```python
if target.startswith("-"):
    raise BadName(f"Invalid target: '{target}' - cannot start with '-'")
```

**Sources:** [src/git/src/mcp_server_git/server.py:123-126](), [src/git/src/mcp_server_git/server.py:162-165]()

### 3. Compliance Testing (Robots.txt)
The `fetch` server includes specialized tests for autonomous fetching compliance. It validates that the server correctly interprets `robots.txt` using the `protego` parser [src/fetch/pyproject.toml:22-22]().

**Test Scenarios:**
- Allows fetching when `robots.txt` returns 404 [src/fetch/tests/test_server.py:95-111]().
- Blocks fetching when `robots.txt` returns 401/403 [src/fetch/tests/test_server.py:113-147]().
- Blocks fetching when `Disallow: /` is present [src/fetch/tests/test_server.py:168-185]().

**Sources:** [src/fetch/tests/test_server.py:91-186](), [src/fetch/pyproject.toml:18-26]()

### 4. Media Content Block Validation
Following Issue #4029, integration tests ensure that specifically the `read_media_file` tool returns valid MCP content blocks (type `text`, `image`, or `audio`) rather than generic `blob` types which are not in the MCP union [src/filesystem/__tests__/structured-content.test.ts:164-183]().

---

## Static Analysis and Type Checking

The repository enforces strict type safety across both languages to catch errors before runtime.

| Language | Tool | Configuration |
|----------|------|---------------|
| **TypeScript** | `tsc` | Uses `NodeNext` module resolution and extends base config [src/filesystem/tsconfig.json:1-18](). |
| **Python** | `pyright` | Integrated via `uv` dev-dependencies for static type checking [src/fetch/pyproject.toml:40-40](). |
| **Linting** | `ruff` | Used in Python projects for code style and linting [src/fetch/pyproject.toml:40-40](). |

**Sources:** [src/filesystem/tsconfig.json:1-18](), [src/sequentialthinking/tsconfig.json:1-14](), [src/fetch/pyproject.toml:40-40]()

---

## Summary of Testing Tools

| Tool | Purpose | Source Reference |
|------|---------|------------------|
| `vitest` | TypeScript test runner | [src/everything/__tests__/registrations.test.ts:1]() |
| `pytest` | Python test runner | [src/fetch/pyproject.toml:40]() |
| `pytest-asyncio` | Async support for Python tests | [src/fetch/pyproject.toml:40]() |
| `httpx` | Async HTTP client used in tests | [src/fetch/tests/test_server.py:100]() |
| `vi` (vitest) | Mocking and spying in TypeScript | [src/everything/__tests__/registrations.test.ts:1]() |
| `zod` | Schema validation and input parsing | [src/filesystem/index.ts:13-13]() |

**Sources:** [src/fetch/pyproject.toml:39-41](), [src/everything/__tests__/registrations.test.ts:1-17](), [src/filesystem/__tests__/structured-content.test.ts:1-8](), [src/filesystem/index.ts:95-161]()

---

# Page: Integration and Deployment

# Integration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [ADDITIONAL.md](ADDITIONAL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)

</details>



This document describes how to integrate MCP servers with client applications and deploy them in various runtime environments. It covers configuration formats, installation methods, transport mechanisms, and deployment patterns for the reference servers in this repository.

For details on configuring specific clients (Claude Desktop, VS Code, Zed), see [Client Configuration](#4.1). For Docker-specific deployment strategies including image builds and volume mapping, see [Docker Deployment](#4.2).

## Configuration Format and Structure

MCP servers are integrated with client applications through JSON configuration files that specify the server execution command, arguments, and environment variables. 

### Configuration Schema

```mermaid
graph TD
    subgraph ConfigFiles["Configuration File Locations"]
        Claude["claude_desktop_config.json<br/>(Claude Desktop)"]
        VSCode["settings.json / mcp.json<br/>(VS Code)"]
        Zed["settings.json<br/>(Zed Editor)"]
    end
    
    subgraph ConfigStructure["Configuration Structure"]
        McpServers["mcpServers: {}<br/>(Standard Key)"]
        
        ServerConfig["Server Configuration Object"]
        Command["command: string<br/>(e.g., 'npx', 'uvx', 'cmd')"]
        Args["args: string[]<br/>(e.g., ['-y', '@modelcontextprotocol/server-memory'])"]
        Env["env?: Record<string, string><br/>(e.g., {'GITHUB_PERSONAL_ACCESS_TOKEN': '...'})"]
    end
    
    Claude --> McpServers
    VSCode --> McpServers
    Zed --> McpServers
    
    McpServers --> ServerConfig
    
    ServerConfig --> Command
    ServerConfig --> Args
    ServerConfig --> Env
    
    subgraph ServerIdentity["Server Execution"]
        Npx["npx (TypeScript)<br/>[README.md:58-63]()"]
        Uvx["uvx (Python)<br/>[README.md:65-75]()"]
        Docker["docker run<br/>(e.g., src/git/Dockerfile)"]
    end
    
    Command -.->|"executes via"| Npx
    Command -.->|"executes via"| Uvx
    Command -.->|"executes via"| Docker
```

**Sources**: [README.md:80-135]()

### Client-Specific Configuration Patterns

The configuration is typically placed in a `mcpServers` object [README.md:84-91](). On Windows, `npx` commands must be wrapped with `cmd /c` to execute correctly within the shell environment [README.md:93-104]().

| Client | Configuration Access | Example Command |
|--------|---------------------|-----------------|
| Claude Desktop | `~/Library/Application Support/Claude/claude_desktop_config.json` | `npx`, `uvx`, or `docker` |
| VS Code | MCP Extension Settings | `npx` or `uvx` |
| Zed | `settings.json` | `npx` or `uvx` |

**Sources**: [README.md:80-104](), [README.md:134-135]()

## Installation and Execution Methods

Reference servers support multiple execution patterns depending on their implementation language (TypeScript or Python). TypeScript-based servers use `npx` for zero-install execution [README.md:58](), while Python servers utilize `uvx` or `pip` [README.md:65-75]().

### Execution Pattern Mapping

```mermaid
graph TD
    subgraph "Language Implementation"
        TS["TypeScript Servers<br/>(Everything, Memory, etc.)"]
        PY["Python Servers<br/>(Git, Fetch, Time)"]
    end
    
    subgraph "Execution Commands"
        NPX_CMD["command: 'npx'<br/>args: ['-y', '@modelcontextprotocol/server-{name}']"]
        UVX_CMD["command: 'uvx'<br/>args: ['mcp-server-{name}']"]
        PIP_CMD["command: 'python'<br/>args: ['-m', 'mcp_server_{name}']"]
    end
    
    TS --> NPX_CMD
    PY --> UVX_CMD
    PY --> PIP_CMD
    
    subgraph "Process Runtime"
        STDIO["stdio Transport<br/>(Default)"]
    end
    
    NPX_CMD --> STDIO
    UVX_CMD --> STDIO
    PIP_CMD --> STDIO
```

**Sources**: [README.md:57-75](), [README.md:108-131]()

## Docker Deployment

Many reference servers include a `Dockerfile` for containerized execution. This ensures a consistent environment for Python-based servers like `git`, `fetch`, and `time` [src/git/Dockerfile:1-39](), [src/time/Dockerfile:1-39](), [src/fetch/Dockerfile:1-36]().

### Docker Runtime Architecture

```mermaid
graph TD
    subgraph "Build Stage (uv)"
        UV["ghcr.io/astral-sh/uv<br/>(e.g., src/git/Dockerfile:2)"]
        Sync["uv sync --locked<br/>(e.g., src/git/Dockerfile:17)"]
    end
    
    subgraph "Final Image"
        Runtime["python:3.12-slim<br/>(e.g., src/git/Dockerfile:25)"]
        Venv["/app/.venv<br/>(e.g., src/git/Dockerfile:33)"]
        Path["PATH='/app/.venv/bin:$PATH'<br/>(e.g., src/git/Dockerfile:36)"]
        Entry["ENTRYPOINT ['mcp-server-X']<br/>(e.g., src/git/Dockerfile:39)"]
    end
    
    UV --> Sync
    Sync --> Venv
    Venv --> Runtime
    Runtime --> Path
    Path --> Entry
```

**Sources**: [src/git/Dockerfile:1-39](), [src/time/Dockerfile:1-39](), [src/fetch/Dockerfile:1-36]()

### Deployment Considerations

Containerized servers often require host resource access via bind mounts or specific environment variables.

| Server | Configuration Requirement | Docker Consideration |
|--------|---------------------------|----------------------|
| **Git** | `--repository <path>` | Requires bind mount for host repo [README.md:116-118]() |
| **Filesystem** | `<allowed-directories>` | Requires volume mapping for access [README.md:111-114]() |
| **Time** | `LOCAL_TIMEZONE` env | Set via `ENV` or `--local-timezone` [src/time/Dockerfile:35-39]() |
| **Fetch** | Network Access | Standard container networking [src/fetch/Dockerfile:36]() |

## Testing and Quality Assurance

When integrating or contributing to reference servers, testing should follow the established framework for each language:

*   **TypeScript**: Use `vitest` as the primary test framework for modern ESM support [CONTRIBUTING.md:28]().
*   **Python**: Standard testing utilizes `pytest`, often managed via `uv` [src/git/Dockerfile:17]().
*   **Manual Testing**: Developers should verify changes with an LLM client (e.g., Claude Desktop) to ensure proper tool discovery and execution [README.md:19-20](), [.github/pull_request_template.md:37]().

**Sources**: [CONTRIBUTING.md:26-29](), [.github/pull_request_template.md:37-39]()

---

# Page: Client Configuration

# Client Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/readme-pr-check.yml](.github/workflows/readme-pr-check.yml)
- [.mcp.json](.mcp.json)
- [src/everything/README.md](src/everything/README.md)
- [src/fetch/README.md](src/fetch/README.md)
- [src/filesystem/README.md](src/filesystem/README.md)
- [src/git/README.md](src/git/README.md)
- [src/memory/README.md](src/memory/README.md)
- [src/sequentialthinking/README.md](src/sequentialthinking/README.md)
- [src/time/README.md](src/time/README.md)

</details>



## Purpose and Scope

This document describes how to configure MCP clients (Claude Desktop, VS Code, Zed, Zencoder) to connect to reference servers. It covers configuration file formats, execution methods (`npx`, `uvx`, `pip`, `docker`), transport mechanisms, and platform-specific considerations.

The reference servers provided in this repository are intended for educational purposes and demonstrate the versatility of the Model Context Protocol [README.md:9-11]().

## Configuration File Structure

MCP clients use JSON configuration files to specify server connections. The configuration defines how to launch and communicate with MCP servers, typically using the `stdio` transport.

### Claude Desktop Configuration

Claude Desktop uses `claude_desktop_config.json` located at:
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

The configuration follows this structure [src/git/README.md:133-139]():

```json
{
  "mcpServers": {
    "server-name": {
      "command": "executable",
      "args": ["arg1", "arg2"],
      "env": {
        "KEY": "value"
      }
    }
  }
}
```

### VS Code Configuration

VS Code supports two configuration methods:

**Method 1: User Configuration (Recommended)**
- Add the configuration to your user-level MCP configuration file. Open the Command Palette (`Ctrl + Shift + P`) and run `MCP: Open User Configuration`. [src/everything/README.md:62-63]()

**Method 2: Workspace Configuration**
- Add the configuration to a file called `.vscode/mcp.json` in your workspace. This allows sharing the configuration with others. [src/everything/README.md:66-67]()
- Note: The top-level `"mcp"` key is needed when using the `mcp.json` file. [src/fetch/README.md:117-117]()

### Zed Configuration

Zed uses `settings.json` with a `context_servers` section [src/time/README.md:101-112]():

```json
"context_servers": [
  "mcp-server-time": {
    "command": "uvx",
    "args": ["mcp-server-time"]
  }
],
```
[src/time/README.md:107-113]()

### Zencoder Configuration

Zencoder uses a UI-based workflow to add custom servers [src/time/README.md:177-182]():
1. Go to the Zencoder menu (...)
2. Select `Agent Tools`
3. Click `Add Custom MCP`
4. Provide the name and server configuration.

**Configuration File Locations and Structure**

```mermaid
graph TD
    subgraph "Client Configuration Files"
        Claude["Claude Desktop<br/>claude_desktop_config.json<br/>~/Library/Application Support/Claude/<br/>%APPDATA%\Claude"]
        VSCode["VS Code<br/>User Settings (JSON)<br/>Workspace: .vscode/mcp.json"]
        Zed["Zed<br/>settings.json<br/>context_servers section"]
        Zencoder["Zencoder<br/>UI-based configuration<br/>Agent Tools menu"]
    end
    
    subgraph "Configuration Structure"
        ClaudeFormat["mcpServers:<br/>- command<br/>- args<br/>- env"]
        VSCodeFormat["mcp.servers:<br/>- command<br/>- args"]
        ZedFormat["context_servers:<br/>- command<br/>- args"]
        ZencoderFormat["JSON object:<br/>- command<br/>- args"]
    end
    
    Claude --> ClaudeFormat
    VSCode --> VSCodeFormat
    Zed --> ZedFormat
    Zencoder --> ZencoderFormat
```

Sources: [src/git/README.md:133-140](), [src/everything/README.md:62-67](), [src/fetch/README.md:117-117](), [src/time/README.md:107-113](), [src/time/README.md:177-182]()

## Execution Methods

Reference servers support multiple execution methods. TypeScript-based servers can be used directly with `npx`, while Python-based servers are recommended to be run with `uvx`.

### Execution Method Overview

| Method | Package Manager | Use Case | Typical Command |
|--------|----------------|----------|----------------|
| **npx** | npm (Node.js) | TypeScript servers, no installation | `npx -y @modelcontextprotocol/server-*` |
| **uvx** | uv (Python) | Python servers, no installation | `uvx mcp-server-*` |
| **pip** | pip (Python) | Python servers, persistent install | `python -m mcp_server_*` |
| **docker** | Docker | Isolated execution, all servers | `docker run -i --rm mcp/*` |

### npx (Node Package eXecute)

Used for TypeScript-based servers like `Everything`, `Memory`, `Filesystem`, and `Sequential Thinking`. The `-y` flag is used to skip the installation prompt [src/everything/README.md:26-26]().

**Example: Everything Server**
```json
{
  "mcpServers": {
    "everything": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-everything"
      ]
    }
  }
}
```
[src/everything/README.md:21-31]()

**Windows Wrapper:** On Windows, `npx` should be wrapped with `cmd /c` [src/everything/README.md:40-40]().

```json
{
  "mcpServers": {
    "everything": {
      "command": "cmd",
      "args": [
        "/c",
        "npx",
        "-y",
        "@modelcontextprotocol/server-everything"
      ]
    }
  }
}
```
[src/everything/README.md:38-49]()

### uvx (uv Package eXecute)

Recommended for Python-based servers like `Git`, `Fetch`, and `Time`. `uvx` is part of the `uv` toolchain and allows running Python tools in ephemeral environments [src/git/README.md:105-108]().

**Example: Git Server**
```json
"git": {
  "command": "uvx",
  "args": ["mcp-server-git", "--repository", "path/to/git/repo"]
}
```
[src/git/README.md:133-140]()

### pip (Python Package Installer)

For Python servers, `pip` can be used for a persistent installation. After installation, the server can be run as a Python module.

**Example: Git Server**
```json
"git": {
  "command": "python",
  "args": ["-m", "mcp_server_git", "--repository", "path/to/git/repo"]
}
```
[src/git/README.md:162-167]()

### Docker Execution

Provides process isolation. Requires the `-i` (interactive) flag to maintain the `stdio` connection and `--rm` to clean up the container [src/git/README.md:151-153]().

**Volume Mounts:** For servers like `Git` or `Memory`, host directories must be mounted into the container using `type=bind` or `-v` to persist data or access local files [src/git/README.md:152-152](), [src/memory/README.md:152-152]().

**Example: Git Server**
```json
"git": {
  "command": "docker",
  "args": ["run", "--rm", "-i", "--mount", "type=bind,src=/Users/username,dst=/Users/username", "mcp/git"]
}
```
[src/git/README.md:149-154]()

**Example: Memory Server with persistent volume**
```json
{
  "mcpServers": {
    "memory": {
      "command": "docker",
      "args": ["run", "-i", "-v", "claude-memory:/app/dist", "--rm", "mcp/memory"]
    }
  }
}
```
[src/memory/README.md:148-156]()

**Execution Method Process Flow**

```mermaid
graph LR
    Client["MCP Client<br/>claude_desktop_config.json"]
    
    subgraph "Execution Layer"
        NPX["npx<br/>Node Package Execute"]
        UVX["uvx<br/>uv Package Execute"]
        Python["python -m<br/>Installed Package"]
        Docker["docker run<br/>Container Runtime"]
    end
    
    subgraph "Server Processes"
        TSServer["TypeScript Server<br/>@modelcontextprotocol/server-*"]
        PyServer["Python Server<br/>mcp_server_*"]
        ContainerServer["Containerized Server<br/>mcp/*"]
    end
    
    Client -->|"command: npx"| NPX
    Client -->|"command: uvx"| UVX
    Client -->|"command: python"| Python
    Client -->|"command: docker"| Docker
    
    NPX --> TSServer
    UVX --> PyServer
    Python --> PyServer
    Docker --> ContainerServer
    
    TSServer -->|stdio| Client
    PyServer -->|stdio| Client
    ContainerServer -->|stdio| Client
```

Sources: [src/everything/README.md:21-49](), [src/git/README.md:105-167](), [src/memory/README.md:148-156]()

## Transport Mechanisms

MCP servers communicate with clients using different transport protocols. Standard reference implementations primarily use `stdio`.

### stdio Transport (Default)

Standard input/output transport is the default for reference servers. It enables local process communication where the client starts the server as a child process and communicates via `stdin` and `stdout`.

### HTTP and SSE Transports

The **Everything Server** demonstrates multiple transport mechanisms beyond `stdio`, including `SSE` (Server-Sent Events) and `Streamable HTTP`.

- **SSE**: Allows the server to push events to the client [src/everything/README.md:96-96]().
- **Streamable HTTP**: Uses standard HTTP for JSON-RPC message exchange [src/everything/README.md:104-104]().

**Transport Mechanism Architecture**

```mermaid
graph TD
    subgraph "Client Process"
        Client["MCP Client<br/>Claude Desktop, VS Code"]
    end
    
    subgraph "stdio Transport"
        StdioClient["Client stdio handler"]
        StdioServer["Server stdio handler"]
        Process["Server Process<br/>stdin/stdout"]
        
        Client --> StdioClient
        StdioClient <-->|"JSON-RPC<br/>stdin/stdout"| Process
        Process --> StdioServer
    end
    
    subgraph "HTTP Transports"
        HttpClient["HTTP Client"]
        SSE["SSE Transport<br/>Server-Sent Events"]
        StreamableHTTP["Streamable HTTP<br/>JSON-RPC over HTTP"]
        HttpServer["HTTP Server<br/>Port binding required"]
        
        Client --> HttpClient
        HttpClient <-->|"HTTP"| SSE
        HttpClient <-->|"HTTP"| StreamableHTTP
        SSE --> HttpServer
        StreamableHTTP --> HttpServer
    end
```

Sources: [src/everything/README.md:96-104]()

## Server-Specific Configuration

### Filesystem Server

The Filesystem server requires a list of allowed directories as command-line arguments or dynamically via Roots [src/filesystem/README.md:21-24]().

```bash
mcp-server-filesystem /path/to/dir1 /path/to/dir2
```
[src/filesystem/README.md:23-24]()

When configured in a client, this would look like:
```json
"filesystem": {
  "command": "npx",
  "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/allowed/files"]
}
```

### Git Server

Requires the `--repository` flag to point to a local Git repo [src/git/README.md:137-137]().

### Fetch Server

The Fetch server supports several customization arguments:
- `--ignore-robots-txt`: Disables `robots.txt` compliance [src/fetch/README.md:156-157]().
- `--user-agent`: Customizes the User-Agent header [src/fetch/README.md:171-171]().
- `--proxy-url`: Configures a proxy for web requests [src/fetch/README.md:175-175]().

### Memory Server

The Memory server can be configured using the `MEMORY_FILE_PATH` environment variable to specify the path to the JSONL file for memory storage [src/memory/README.md:204-204]().

```json
"env": {
  "MEMORY_FILE_PATH": "/path/to/custom/memory.jsonl"
}
```
[src/memory/README.md:204-206]()

### Sequential Thinking Server

Logging of thought information can be disabled by setting the `DISABLE_THOUGHT_LOGGING` environment variable to `true` [src/sequentialthinking/README.md:130-130]().

### Time Server

Allows overriding the detected system timezone using the `--local-timezone` argument [src/time/README.md:197-197]().

```json
{
  "command": "python",
  "args": ["-m", "mcp_server_time", "--local-timezone=America/New_York"]
}
```
[src/time/README.md:201-204]()

## Platform-Specific Configuration

### Windows Environment Variables

On Windows, Python-based servers (like `Fetch`) may require the `PYTHONIOENCODING` variable to prevent timeout issues related to character encoding [src/fetch/README.md:179-197]().

```json
"env": {
  "PYTHONIOENCODING": "utf-8"
}
```
[src/fetch/README.md:190-192]()

### Windows Command Wrapping

For all `npx`-based entries on Windows, change the `"command"` to `"cmd"` and prepend `"/c", "npx"` to the `args` array [src/everything/README.md:40-40]().

## Debugging Configuration

### MCP Inspector

The `MCP Inspector` is a developer tool used to test and debug MCP servers independently of a full client.

**For `uvx` (Python):**
```bash
npx @modelcontextprotocol/inspector uvx mcp-server-fetch
```
[src/fetch/README.md:224-224]()

**For `npx` (TypeScript):**
```bash
npx @modelcontextprotocol/inspector npx -y @modelcontextprotocol/server-memory
```

Sources: [src/filesystem/README.md:21-24](), [src/git/README.md:137-137](), [src/fetch/README.md:156-175](), [src/memory/README.md:204-206](), [src/sequentialthinking/README.md:130-130](), [src/time/README.md:197-204](), [src/fetch/README.md:179-197](), [src/everything/README.md:40-40](), [src/fetch/README.md:224-224]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everything/Dockerfile](src/everything/Dockerfile)
- [src/fetch/Dockerfile](src/fetch/Dockerfile)
- [src/filesystem/Dockerfile](src/filesystem/Dockerfile)
- [src/git/Dockerfile](src/git/Dockerfile)
- [src/memory/Dockerfile](src/memory/Dockerfile)
- [src/sequentialthinking/Dockerfile](src/sequentialthinking/Dockerfile)
- [src/time/Dockerfile](src/time/Dockerfile)

</details>



This document covers Docker-specific deployment patterns for MCP servers, including multi-stage build architecture, volume mounting for persistent storage, and container execution. For general client configuration including Docker usage examples, see [Client Configuration](#4.1).

## Overview

Reference servers provide Docker images published to the `mcp/*` registry namespace. Python-based servers (`git`, `fetch`, `time`) and TypeScript servers (`everything`, `filesystem`, `memory`, `sequentialthinking`) all support Docker deployment. All Docker images follow a consistent multi-stage build pattern optimized for layer caching and minimal image size.

The Docker deployment strategy addresses:
- Dependency isolation and reproducibility.
- Bind mount patterns for filesystem access (Git server, Filesystem server).
- Persistent storage requirements (Memory server).
- System-level dependencies (Git server requires `git` and `git-lfs` binaries).
- Environment variable configuration (Time server).
- Consistent stdio transport over `docker run -i`.

Docker deployment trades startup overhead for environment consistency. Unlike `npx`/`uvx` execution, Docker containers provide frozen dependency versions and no conflicts with host system packages.

Sources: [src/git/Dockerfile:1-39](), [src/filesystem/Dockerfile:1-25](), [src/time/Dockerfile:1-39]()

## Multi-Stage Build Architecture

All Python and TypeScript server Dockerfiles implement a multi-stage build pattern to separate the build environment from the lean runtime environment.

### Python Multi-Stage Builds (uv)

Python servers use `uv` for high-performance dependency management and bytecode compilation.

**Python Build Pipeline (uv)**
```mermaid
graph TB
    subgraph "Stage 1: Builder [ghcr.io/astral-sh/uv:python3.12-bookworm-slim]"
        UV_IMAGE["uv base image"]
        LOCKFILE["uv.lock + pyproject.toml"]
        DEPS_INSTALL["uv sync --locked --no-install-project --no-dev --no-editable"]
        PROJECT_CODE["ADD . /app"]
        PROJECT_INSTALL["uv sync --locked --no-dev --no-editable"]
        VENV[".venv with compiled bytecode"]
        
        UV_IMAGE --> LOCKFILE
        LOCKFILE --> DEPS_INSTALL
        DEPS_INSTALL --> PROJECT_CODE
        PROJECT_CODE --> PROJECT_INSTALL
        PROJECT_INSTALL --> VENV
    end
    
    subgraph "Stage 2: Runtime [python:3.12-slim-bookworm]"
        SLIM_IMAGE["Python slim base"]
        COPY_LOCAL["COPY --from=uv /root/.local"]
        COPY_VENV["COPY --from=uv /app/.venv"]
        SYSTEM_DEPS["Optional: apt-get install git"]
        PATH_CONFIG["ENV PATH=/app/.venv/bin:PATH"]
        ENTRYPOINT["ENTRYPOINT [mcp-server-git]"]
        
        SLIM_IMAGE --> COPY_LOCAL
        COPY_LOCAL --> COPY_VENV
        COPY_VENV --> SYSTEM_DEPS
        SYSTEM_DEPS --> PATH_CONFIG
        PATH_CONFIG --> ENTRYPOINT
    end
    
    VENV -.->|"copied to"| COPY_VENV
```

**Key Optimizations:**
- **Dependency Caching**: Dependencies are installed using `--mount=type=cache,target=/root/.cache/uv` [src/git/Dockerfile:14-17]().
- **Bytecode Compilation**: `UV_COMPILE_BYTECODE=1` pre-compiles Python bytecode for faster startup [src/git/Dockerfile:8-9]().
- **Separation of Concerns**: The runtime image does not contain the `uv` binary or build tools, only the `.venv` and necessary system libraries [src/git/Dockerfile:25-39]().

### TypeScript Multi-Stage Builds (Node.js)

TypeScript servers follow a similar pattern using `node:alpine` images to minimize footprint.

**TypeScript Build Pipeline (npm)**
```mermaid
graph TB
    subgraph "Stage 1: Builder [node:22.12-alpine]"
        TS_BASE["node alpine image"]
        TS_CONFIG["COPY tsconfig.json"]
        NPM_INSTALL["npm install (dev deps)"]
        PROD_DEPS["npm ci --omit-dev"]
        DIST_DIR["/app/dist (transpiled JS)"]
        
        TS_BASE --> TS_CONFIG
        TS_CONFIG --> NPM_INSTALL
        NPM_INSTALL --> PROD_DEPS
        PROD_DEPS --> DIST_DIR
    end
    
    subgraph "Stage 2: Release [node:22-alpine]"
        REL_BASE["node alpine image"]
        COPY_DIST["COPY --from=builder /app/dist"]
        COPY_PKG["COPY --from=builder /app/package.json"]
        COPY_LOCK["COPY --from=builder /app/package-lock.json"]
        NPM_CI_PROD["npm ci --omit-dev"]
        RUN_NODE["ENTRYPOINT [node, dist/index.js]"]
        
        REL_BASE --> COPY_DIST
        COPY_DIST --> COPY_PKG
        COPY_PKG --> COPY_LOCK
        COPY_LOCK --> NPM_CI_PROD
        NPM_CI_PROD --> RUN_NODE
    end
    
    DIST_DIR -.->|"copied to"| COPY_DIST
```

**Key Implementation Details:**
- **Build Context**: The `tsconfig.json` is copied from the root to the `/tsconfig.json` path in the builder stage [src/filesystem/Dockerfile:6]().
- **Production Pruning**: The builder stage performs an `npm ci --omit-dev` to ensure only runtime dependencies are passed to the release stage [src/filesystem/Dockerfile:10]().
- **Minimal Runtime**: The release stage only contains the transpiled `dist` folder and production `node_modules` [src/filesystem/Dockerfile:17-23]().

Sources: [src/git/Dockerfile:1-39](), [src/filesystem/Dockerfile:1-25](), [src/memory/Dockerfile:1-24](), [src/sequentialthinking/Dockerfile:1-24]()

## System Dependencies and Environment

Some servers require specific system-level binaries or configuration injected into the container.

### System Binaries (Git Server)
The Git server requires `git` and `git-lfs` to perform repository operations. These are installed in the runtime stage to keep the image functional:
- `apt-get update && apt-get install -y git git-lfs` [src/git/Dockerfile:27]()
- `git lfs install --system` [src/git/Dockerfile:28]()

### Environment Variables (Time Server)
The Time server uses environment variables to set the default timezone, which is then passed as a command-line argument in the `ENTRYPOINT`:
- `ENV LOCAL_TIMEZONE=${LOCAL_TIMEZONE:-"UTC"}` [src/time/Dockerfile:39]()
- `ENTRYPOINT ["mcp-server-time", "--local-timezone", "${LOCAL_TIMEZONE}"]` [src/time/Dockerfile:42]()

Sources: [src/git/Dockerfile:27-28](), [src/time/Dockerfile:39-42]()

## Volume Mounting Patterns

Docker servers use two distinct mounting patterns depending on access requirements:

### Named Volumes for Persistent Storage
The Memory server uses named Docker volumes for its `memory.jsonl` knowledge graph database. The server writes to its working directory, so the volume must be mapped to the path where the application is running (typically `/app/dist` for TypeScript servers).

**Claude Desktop Configuration Example:**
```json
{
  "mcpServers": {
    "memory": {
      "command": "docker",
      "args": ["run", "-i", "-v", "claude-memory:/app/dist", "--rm", "mcp/memory"]
    }
  }
}
```

### Bind Mounts for Repository Access
The Git server requires bind mounts to access host filesystem repositories. The bind mount pattern must map host paths to identical container paths so that absolute paths provided by the client remain valid inside the container.

**Bind Mount Mapping Diagram**
```mermaid
graph TB
    subgraph "Host Filesystem"
        HOST_REPO["/Users/dev/project-x"]
    end
    
    subgraph "Docker Container [mcp/git]"
        CONTAINER_REPO["/Users/dev/project-x"]
        VALIDATE["validate_repo_path()"]
        GIT_LIB["git.Repo()"]
        
        CONTAINER_REPO --> VALIDATE
        VALIDATE --> GIT_LIB
    end
    
    HOST_REPO -.->|"--mount type=bind"| CONTAINER_REPO
    
    subgraph "MCP Tool Call"
        ARG["repo_path: '/Users/dev/project-x'"]
    end
    
    ARG --> VALIDATE
```

The `validate_repo_path()` function in the Git server ensures the requested path is accessible within the container's environment.

Sources: [src/git/Dockerfile:38-39](), [src/memory/Dockerfile:24](), [src/filesystem/Dockerfile:25]()

## Container Execution Reference

All MCP reference servers use standard `ENTRYPOINT` or `CMD` patterns to ensure they start the MCP server process immediately upon `docker run`.

| Server | Base Image | Entrypoint / Command | File |
| :--- | :--- | :--- | :--- |
| **Git** | `python:3.12-slim-bookworm` | `["mcp-server-git"]` | [src/git/Dockerfile:41]() |
| **Fetch** | `python:3.12-slim-bookworm` | `["mcp-server-fetch"]` | [src/fetch/Dockerfile:39]() |
| **Time** | `python:3.12-slim-bookworm` | `["mcp-server-time", "--local-timezone", "${LOCAL_TIMEZONE}"]` | [src/time/Dockerfile:42]() |
| **Filesystem** | `node:22-alpine` | `["node", "/app/dist/index.js"]` | [src/filesystem/Dockerfile:25]() |
| **Memory** | `node:22-alpine` | `["node", "dist/index.js"]` | [src/memory/Dockerfile:24]() |
| **Everything** | `node:22-alpine` | `["node", "dist/index.js"]` | [src/everything/Dockerfile:22]() |
| **Sequential Thinking** | `node:22-alpine` | `["node", "dist/index.js"]` | [src/sequentialthinking/Dockerfile:24]() |

### Execution via Stdio
When running via Docker, the client must use the `-i` (interactive) flag to keep `stdin` open, as MCP communication occurs over standard input/output:
`docker run -i --rm mcp/everything` [src/everything/Dockerfile:22]()

Sources: [src/git/Dockerfile:41](), [src/filesystem/Dockerfile:25](), [src/everything/Dockerfile:22](), [src/fetch/Dockerfile:39](), [src/time/Dockerfile:42](), [src/memory/Dockerfile:24](), [src/sequentialthinking/Dockerfile:24]()

---

# Page: MCP Ecosystem

# MCP Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [ADDITIONAL.md](ADDITIONAL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)

</details>



This page provides an overview of the broader Model Context Protocol (MCP) ecosystem beyond the reference server implementations maintained in this repository. It describes the MCP Registry for server discovery, the multi-language SDK ecosystem, MCP-compatible clients, and the relationship between reference servers and community-contributed servers.

## Ecosystem Architecture

The MCP ecosystem consists of several interconnected components that enable AI agents to interact with external tools and data sources through a standardized protocol.

```mermaid
graph TB
    subgraph "Discovery and Distribution"
        Registry["MCP Server Registry<br/>registry.modelcontextprotocol.io<br/>200+ published servers"]
        NPM["npm Registry<br/>@modelcontextprotocol/*<br/>TypeScript packages"]
        PyPI["PyPI Registry<br/>mcp package<br/>Python packages"]
    end
    
    subgraph "Development Infrastructure"
        SDKs["MCP SDKs<br/>10 languages:<br/>TypeScript, Python, Go, C#,<br/>Java, Kotlin, PHP,<br/>Ruby, Rust, Swift"]
        RefServers["Reference Servers<br/>modelcontextprotocol/servers<br/>7 active servers"]
    end
    
    subgraph "Runtime Environment"
        Clients["MCP Clients<br/>Claude Desktop<br/>VS Code<br/>Zed<br/>Zencoder"]
        Servers["MCP Servers<br/>Reference + Community<br/>200+ implementations"]
    end
    
    subgraph "Backend Systems"
        Resources["External Systems<br/>Databases, APIs,<br/>File systems, Git repos,<br/>Web content, etc."]
    end
    
    SDKs -->|"Build"| RefServers
    SDKs -->|"Build"| Servers
    
    RefServers -->|"Publish to"| Registry
    Servers -->|"Publish to"| Registry
    
    RefServers -->|"Publish to"| NPM
    RefServers -->|"Publish to"| PyPI
    
    Clients -->|"Discover via"| Registry
    Clients -->|"Install from"| NPM
    Clients -->|"Install from"| PyPI
    Clients -->|"Execute via stdio/SSE"| Servers
    
    Servers -->|"Access"| Resources
    
    Registry -.->|"Links to"| NPM
    Registry -.->|"Links to"| PyPI
```

**Diagram: MCP Ecosystem Component Relationships**

Sources: [README.md:1-23](), [README.md:55-132]()

The ecosystem operates on a hub-and-spoke model where the MCP Registry serves as the central discovery mechanism, SDKs provide standardized implementation frameworks, and clients connect to servers that expose backend system capabilities through the MCP protocol.

## MCP Server Registry

The MCP Server Registry at `registry.modelcontextprotocol.io` is the official directory for discovering MCP servers. As of the repository's current state, it hosts over 200 published servers ranging from official integrations maintained by companies to community-contributed implementations [README.md:6]().

```mermaid
graph LR
    subgraph "Server Development"
        Dev["Developer<br/>Creates MCP Server"]
        Impl["Server Implementation<br/>Built with SDK"]
        Package["Package<br/>npm or PyPI"]
    end
    
    subgraph "Registry Publication"
        PR["Pull Request<br/>modelcontextprotocol/registry<br/>quickstart.mdx process"]
        Review["Registry Review<br/>Validation and merge"]
        Listed["Listed Server<br/>registry.modelcontextprotocol.io"]
    end
    
    subgraph "Discovery and Usage"
        Browse["User Browses<br/>registry.modelcontextprotocol.io"]
        Client["MCP Client<br/>Claude Desktop, etc."]
        Install["Install and Configure<br/>npx/uvx/docker"]
    end
    
    Dev --> Impl
    Impl --> Package
    Package --> PR
    PR --> Review
    Review --> Listed
    
    Listed --> Browse
    Browse --> Client
    Client --> Install
```

**Diagram: Server Publication and Discovery Flow**

Sources: [README.md:6](), [CONTRIBUTING.md:8-11]()

### Registry vs. Reference Repository

The repository at `modelcontextprotocol/servers` has shifted its focus from maintaining a comprehensive server catalog to providing a small set of reference implementations.

- [README.md:5-6]() explicitly states: "If you are looking for a list of MCP servers, you can browse published servers on the MCP Registry. The repository served by this README is dedicated to housing just the small number of reference servers maintained by the MCP steering group."
- [CONTRIBUTING.md:8-9]() clarifies the policy: "The README no longer contains a list of third-party MCP servers — that list has been retired in favor of the MCP Server Registry."
- [.github/pull_request_template.md:5-9]() includes a prominent notice: "We are no longer accepting PRs to add servers to the README. Instead, please publish your server to the MCP Server Registry."

For details, see [MCP Registry and Community Servers](#5.1).

## MCP SDKs

The MCP protocol is implemented through official SDKs in ten programming languages, enabling developers to build servers in their preferred technology stack.

### SDK Ecosystem

| Language | Repository | Package Manager | Primary Use Case |
|----------|-----------|-----------------|------------------|
| TypeScript | `modelcontextprotocol/typescript-sdk` | npm: `@modelcontextprotocol/sdk` | Node.js servers, reference implementations |
| Python | `modelcontextprotocol/python-sdk` | PyPI: `mcp` | Python servers, async operations |
| Go | `modelcontextprotocol/go-sdk` | Go modules | High-performance servers |
| C# | `modelcontextprotocol/csharp-sdk` | NuGet | .NET ecosystem integration |
| Java | `modelcontextprotocol/java-sdk` | Maven/Gradle | Enterprise Java applications |
| Kotlin | `modelcontextprotocol/kotlin-sdk` | Maven/Gradle | Android and multiplatform |
| PHP | `modelcontextprotocol/php-sdk` | Composer | Web application servers |
| Ruby | `modelcontextprotocol/ruby-sdk` | RubyGems | Ruby application integration |
| Rust | `modelcontextprotocol/rust-sdk` | Cargo | Systems programming, performance |
| Swift | `modelcontextprotocol/swift-sdk` | Swift Package Manager | iOS/macOS integration |

Sources: [README.md:13-23]()

### SDK Usage in Reference Servers

The reference servers demonstrate SDK usage patterns by utilizing the core `mcp` (Python) and `@modelcontextprotocol/sdk` (TypeScript) packages.

```mermaid
graph TB
    subgraph "TypeScript Servers"
        TS_Everything["Everything<br/>src/everything/<br/>@modelcontextprotocol/sdk"]
        TS_Filesystem["Filesystem<br/>src/filesystem/<br/>@modelcontextprotocol/sdk"]
        TS_Memory["Memory<br/>src/memory/<br/>@modelcontextprotocol/sdk"]
        TS_SeqThink["Sequential Thinking<br/>src/sequentialthinking/<br/>@modelcontextprotocol/sdk"]
    end
    
    subgraph "Python Servers"
        PY_Git["Git<br/>src/git/<br/>mcp"]
        PY_Fetch["Fetch<br/>src/fetch/<br/>mcp"]
        PY_Time["Time<br/>src/time/<br/>mcp"]
    end
    
    TS_SDK["@modelcontextprotocol/sdk<br/>TypeScript SDK"]
    PY_SDK["mcp<br/>Python SDK"]
    
    TS_SDK --> TS_Everything
    TS_SDK --> TS_Filesystem
    TS_SDK --> TS_Memory
    TS_SDK --> TS_SeqThink
    
    PY_SDK --> PY_Git
    PY_SDK --> PY_Fetch
    PY_SDK --> PY_Time
```

**Diagram: SDK Dependencies in Reference Servers**

Sources: [README.md:25-35]()

## Community Server Ecosystem

The MCP ecosystem includes a diverse collection of community-contributed servers and high-level frameworks. These external resources simplify building MCP servers and clients across various languages and platforms [ADDITIONAL.md:3-5]().

### Community Frameworks and Resources
- **Frameworks**: Tools like `Anubis MCP` (Elixir), `FastMCP` (TypeScript), `mxcp` (Python), and `Spring AI MCP` (Java) provide higher-level abstractions for server development [ADDITIONAL.md:9-32]().
- **Client Libraries**: Community-built clients like `Runbear` (No-code for Slack/Teams) and `MCP CLI Client` facilitate protocol consumption [ADDITIONAL.md:34-43]().
- **Curated Lists**: Several "Awesome" lists (e.g., by `punkpeye`, `wong2`, `appcypher`) maintain community-vetted collections of servers [ADDITIONAL.md:49-53]().

### Publishing Guidelines

The [CONTRIBUTING.md:8-11]() and [CONTRIBUTING.md:20-24]() establish clear guidelines for contributing to the ecosystem:

- **New servers**: Publish to the MCP Registry rather than submitting PRs to this repository [CONTRIBUTING.md:24]().
- **Server enhancements**: Bug fixes and usability improvements are accepted [CONTRIBUTING.md:16-17]().
- **Protocol demonstrations**: Contributions that showcase underutilized MCP features (Resources, Prompts, Roots) are highly encouraged [CONTRIBUTING.md:18]().

For details, see [MCP Registry and Community Servers](#5.1).

## Archived Servers

The following reference servers are now archived and can be found at `modelcontextprotocol/servers-archived` [README.md:37-39]():

- **AWS KB Retrieval**, **Brave Search**, **EverArt**, **GitHub**, **GitLab**, **Google Drive**, **Google Maps**, **PostgreSQL**, **Puppeteer**, **Redis**, **Sentry**, **Slack**, and **SQLite**.

The archival decision reflects the repository's focus on maintaining a small set of high-quality reference implementations rather than an exhaustive catalog [README.md:5-9](). Some archived servers, such as Brave Search and Slack, have been replaced by official or community-maintained versions outside of this repository [README.md:42-52]().

For details, see [Archived Reference Servers](#5.2).

Sources: [README.md:37-53](), [CONTRIBUTING.md:8-24](), [ADDITIONAL.md:1-53]()

---

# Page: MCP Registry and Community Servers

# MCP Registry and Community Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [ADDITIONAL.md](ADDITIONAL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)

</details>



This document explains the MCP Server Registry, the primary discovery mechanism for published MCP servers in the ecosystem. It covers the relationship between this reference repository and the Registry, how to publish servers, and the structure of the 200+ server ecosystem, including community-built frameworks and tools.

## Overview and Purpose

The MCP Server Registry is the centralized discovery platform for community and official MCP server implementations. Located at `https://registry.modelcontextprotocol.io/`, it serves as the primary catalog for published servers, replacing the previous approach of maintaining server lists in this repository's README [README.md:1-11]().

This repository has evolved from a comprehensive server catalog to a focused collection of reference implementations. As stated in [README.md:5-6](), "If you are looking for a list of MCP servers, you can browse published servers on the MCP Registry." The repository is now dedicated to housing a small number of reference servers maintained by the MCP steering group [README.md:6-7]().

**Sources:** [README.md:1-11](), [CONTRIBUTING.md:8-11]()

## Registry Architecture

The following diagram illustrates the data flow and organizational structure of the MCP ecosystem, highlighting how developers interact with the Registry versus the reference repository.

```mermaid
graph TB
    subgraph "Development Space"
        Dev["Developer"]
        ServerImpl["MCP Server Implementation"]
        Publish["Publication Process"]
    end
    
    subgraph "Registry Space"
        Registry["registry.modelcontextprotocol.io"]
        RegistryRepo["Registry Repository<br/>github.com/modelcontextprotocol/registry"]
        Quickstart["quickstart.mdx<br/>Publication Guide"]
    end
    
    subgraph "Server Categories"
        Official["Official Integrations<br/>e.g., Brave, Slack"]
        Community["Community Servers<br/>200+ Implementations"]
    end
    
    subgraph "Client Space"
        Clients["MCP Clients<br/>Claude Desktop, VS Code, Zed"]
        Browse["Registry Browser UI"]
    end
    
    subgraph "Code Entity Space: Reference Repo"
        RefServers["modelcontextprotocol/servers<br/>src/everything, src/filesystem, etc."]
    end
    
    Dev --> ServerImpl
    ServerImpl --> Publish
    Publish --> RegistryRepo
    RegistryRepo --> Registry
    
    Quickstart -.->|"Guides"| Publish
    
    Registry --> Official
    Registry --> Community
    
    Clients --> Browse
    Browse --> Registry
    
    RefServers -.->|"Links to"| Registry
    RefServers -.->|"No longer accepts listings"| Dev
```

**Diagram: MCP Registry ecosystem showing the separation between reference implementations and published servers**

**Sources:** [README.md:1-11](), [CONTRIBUTING.md:8-11](), [ADDITIONAL.md:1-5]()

## Repository Evolution and Registry Migration

### Previous Model
Prior to the Registry, this repository maintained extensive server listings directly in the `README.md`. This included official integrations, community servers, and frameworks.

### Current Model
The repository has transitioned to a focused reference implementation model to maintain high educational quality while allowing the ecosystem to scale independently.

| Aspect | Previous Approach | Current Approach |
|--------|------------------|------------------|
| Server Listings | Maintained in README.md | Published to Registry |
| Contribution Process | PRs to add server links | Publish to registry.modelcontextprotocol.io |
| Repository Focus | Catalog of all servers | 7 reference implementations only |
| Discovery Mechanism | README browsing | Registry web interface |
| Maintenance Burden | High (manual curation) | Low (automated registry) |

As documented in [CONTRIBUTING.md:8-9](), "The README no longer contains a list of third-party MCP servers — that list has been retired in favor of the MCP Server Registry."

**Sources:** [README.md:1-11](), [CONTRIBUTING.md:8-11](), [.github/pull_request_template.md:5-9]()

## Publishing Servers to the Registry

### Publication Process

```mermaid
graph LR
    subgraph "Developer Workflow"
        Build["Build MCP Server<br/>Using SDKs (Python, TS, Go, etc.)"]
        Test["Test Implementation<br/>With MCP Client"]
        Prepare["Prepare Metadata"]
    end
    
    subgraph "Registry Publication"
        QuickstartGuide["Follow Quickstart Guide<br/>registry/docs/modelcontextprotocol-io/<br/>quickstart.mdx"]
        SubmitPR["Submit PR to<br/>Registry Repository"]
        Review["Registry Team Review"]
        Publish["Published to Registry"]
    end
    
    subgraph "Visibility"
        Browse["Visible in Browser"]
        Clients["Discoverable by Clients"]
    end
    
    Build --> Test
    Test --> Prepare
    Prepare --> QuickstartGuide
    QuickstartGuide --> SubmitPR
    SubmitPR --> Review
    Review --> Publish
    Publish --> Browse
    Publish --> Clients
```

**Diagram: Server publication workflow from development to registry listing**

### Publication Requirements
To publish a server to the Registry, developers must:
1. **Follow the Quickstart Guide**: Located at `github.com/modelcontextprotocol/registry/blob/main/docs/modelcontextprotocol-io/quickstart.mdx` [CONTRIBUTING.md:9]().
2. **Submit to Registry Repository**: PRs for new servers are no longer accepted in the `modelcontextprotocol/servers` repository [.github/pull_request_template.md:7]().
3. **Metadata**: Provide details to make it discoverable, including name, description, and capabilities [.github/pull_request_template.md:7]().

**Sources:** [CONTRIBUTING.md:8-11](), [.github/pull_request_template.md:5-9]()

## Community Frameworks and Tools

The MCP ecosystem includes a diverse set of frameworks that simplify the creation of servers and clients beyond the official SDKs. These are listed in `ADDITIONAL.md`.

### Server Frameworks
These tools provide high-level abstractions, decorators, or boilerplate for specific environments.

| Framework | Language | Key Feature | Source |
|-----------|----------|-------------|--------|
| `Anubis MCP` | Elixir | High-performance implementation | [ADDITIONAL.md:9]() |
| `ModelFetch` | TypeScript | Runtime-agnostic SDK | [ADDITIONAL.md:10]() |
| `EasyMCP` | TypeScript | Simplified server creation | [ADDITIONAL.md:11]() |
| `FastAPI to MCP` | Python | Auto-exposes FastAPI endpoints | [ADDITIONAL.md:12]() |
| `FastMCP` | TypeScript | Rapid server development | [ADDITIONAL.md:13]() |
| `Foobara MCP Connector` | Ruby | Exposes Foobara commands as MCP tools | [ADDITIONAL.md:14]() |
| `Foxy Contexts` | Golang | Library to build MCP servers | [ADDITIONAL.md:15]() |
| `Higress MCP Server Hosting` | Go (Wasm) | Hosting solution via API Gateway | [ADDITIONAL.md:16]() |
| `MCP Declarative Java SDK` | Java | Annotation-driven development | [ADDITIONAL.md:17]() |
| `MCP-Framework` | TypeScript | CLI-driven (`mcp create app`) | [ADDITIONAL.md:18]() |
| `MCP Plexus` | Python | Secure, multi-tenant, multi-user framework | [ADDITIONAL.md:19]() |
| `mcp_sse` | Elixir | SSE implementation for rapid server creation | [ADDITIONAL.md:20]() |
| `mxcp` | Python | YAML/SQL-based enterprise framework | [ADDITIONAL.md:21]() |
| `Next.js MCP Server Template` | TypeScript | Starter project for Next.js | [ADDITIONAL.md:22]() |
| `PayMCP` | Python & TypeScript | Monetization layer for tools | [ADDITIONAL.md:23]() |
| `Perl SDK` | Perl | SDK for building servers and clients | [ADDITIONAL.md:24]() |
| `Quarkus MCP Server SDK` | Java | Quarkus integration | [ADDITIONAL.md:25]() |
| `R mcptools` | R | R SDK for servers and client functionality | [ADDITIONAL.md:26]() |
| `SAP ABAP MCP Server SDK` | ABAP | Build SAP ABAP based MCP servers | [ADDITIONAL.md:27]() |
| `Spring AI MCP Server` | Java | Spring Boot auto-configuration | [ADDITIONAL.md:28]() |
| `Template MCP Server` | TypeScript | CLI tool for new server projects | [ADDITIONAL.md:29]() |
| `AgentR Universal MCP SDK` | Python | SDK with inbuilt credential management | [ADDITIONAL.md:30]() |
| `Vercel MCP Adapter` | TypeScript | Package to serve MCP on JS meta-frameworks | [ADDITIONAL.md:31]() |
| `PHP MCP Server` | PHP | Core PHP implementation for MCP server | [ADDITIONAL.md:32]() |

### Client Tools and Extensions
Tools that facilitate the consumption of MCP servers by LLMs or developers.

| Tool | Purpose | Source |
|------|---------|--------|
| `codemirror-mcp` | CodeMirror extension for resource mentions | [ADDITIONAL.md:36]() |
| `llm-analysis-assistant` | Streamlined client for stdio/sse/HTTP | [ADDITIONAL.md:37]() |
| `MCP-Agent` | Composable framework to build agents | [ADDITIONAL.md:38]() |
| `Spring AI MCP Client` | Java | Auto-configuration for client functionality | [ADDITIONAL.md:39]() |
| `MCP CLI Client` | CLI | Host application for LLM interaction | [ADDITIONAL.md:40]() |
| `OpenMCP Client` | VSCode/Cursor plugin for debugging | [ADDITIONAL.md:41]() |
| `PHP MCP Client` | PHP | Core PHP implementation for MCP client | [ADDITIONAL.md:42]() |
| `Runbear` | No-code client for Slack/Teams/Discord | [ADDITIONAL.md:43]() |

**Sources:** [ADDITIONAL.md:1-55]()

## Reference Repository Contribution Policy

The reference repository maintains a strict policy to ensure it remains an educational resource for the protocol.

### Accepted Contributions
- **Bug fixes**: Resolving issues in existing reference servers [CONTRIBUTING.md:16]().
- **Usability improvements**: Enhancing human and agent ergonomics [CONTRIBUTING.md:17]().
- **Protocol Demonstrations**: Enhancements that illustrate underutilized features like `Resources`, `Prompts`, or `Roots` [CONTRIBUTING.md:18]().

### Rejected Contributions
- **New server implementations**: These must be published to the Registry [CONTRIBUTING.md:23-24]().
- **Server listing PRs**: Updates to `README.md` for third-party servers are no longer accepted [.github/pull_request_template.md:7]().

**Sources:** [CONTRIBUTING.md:15-24](), [.github/pull_request_template.md:5-9]()

## Security and Best Practices

The servers in this repository are **reference implementations** and not necessarily production-ready solutions [README.md:8-9](). 

- **Security Reporting**: Vulnerabilities in reference servers are not eligible for reporting. Security issues in MCP SDKs should be reported via the [GitHub Security Advisory process](https://docs.github.com/en/code-security/security-advisories/guidance-on-reporting-and-writing-information-about-vulnerabilities/privately-reporting-a-security-vulnerability) in the relevant SDK repository [SECURITY.md:11-18]().
- **Implementation**: Developers building community servers are encouraged to follow the `CLAUDE.md` coding guidelines and ensure their code follows the repository's style guidelines and security best practices [.github/pull_request_template.md:35-38]().

**Sources:** [README.md:8-9](), [SECURITY.md:1-21](), [.github/pull_request_template.md:32-42]()

---

# Page: Archived Reference Servers

# Archived Reference Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [ADDITIONAL.md](ADDITIONAL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)

</details>



This page documents the 13 reference server implementations that were previously maintained in this repository but have been moved to the `servers-archived` repository. It explains the strategic shift from maintaining a comprehensive catalog of MCP server integrations to focusing on a small set of educational reference implementations, and provides guidance on accessing archived servers and their community-maintained alternatives.

For information about the currently maintained reference servers, see **2. Reference Servers Overview**. For information about the broader ecosystem of community-maintained servers, see **5.1. MCP Registry and Community Servers**.

## Repository Evolution and Archival Strategy

The MCP Servers repository underwent a strategic evolution in its approach to server maintenance and contribution. Originally designed as a comprehensive catalog of MCP server implementations covering various platforms and services, the repository has transitioned to focus exclusively on a small number of reference implementations that demonstrate MCP protocol features and SDK usage patterns [README.md:1-11]().

### Motivation for Archival

The archival decision reflects several key considerations:

*   **Maintenance Burden**: Maintaining integration servers for third-party platforms (AWS, GitHub, PostgreSQL, etc.) requires ongoing updates as external APIs change, dependencies evolve, and security patches are released. This maintenance burden scaled linearly with the number of servers, diverting resources from core MCP protocol development.
*   **Educational Mission**: The repository's primary mission is educational—demonstrating how to build MCP servers correctly, not providing production-ready solutions [README.md:8-9](), [SECURITY.md:7-9](). Reference servers like `everything`, `filesystem`, and `git` effectively fulfill this educational role without requiring external service accounts or API credentials.
*   **Ecosystem Distribution**: A centralized repository creates a single point of failure for the MCP ecosystem. By archiving integration servers and directing users to the MCP Registry, maintenance responsibility is distributed across the community, enabling faster innovation and more specialized implementations [CONTRIBUTING.md:20-22]().
*   **Contribution Policy Shift**: The repository no longer accepts pull requests for new server implementations or additions to server listings in the README [CONTRIBUTING.md:8-9](), [CONTRIBUTING.md:23-24](). All new servers should be published directly to the [MCP Server Registry](https://github.com/modelcontextprotocol/registry).

### Current Repository Focus

The repository now maintains only seven active reference servers that demonstrate specific MCP capabilities:

| Server | Language | Primary Purpose |
| :--- | :--- | :--- |
| **Everything** | TypeScript | Comprehensive protocol demonstration [README.md:29]() |
| **Fetch** | Python | Web content retrieval, robots.txt compliance [README.md:30]() |
| **Filesystem** | TypeScript | Security patterns, Roots protocol [README.md:31]() |
| **Git** | Python | Repository operations, security validation [README.md:32]() |
| **Memory** | TypeScript | Knowledge graph patterns [README.md:33]() |
| **Sequential Thinking** | TypeScript | Dynamic reasoning demonstration [README.md:34]() |
| **Time** | TypeScript | Basic tool implementation [README.md:35]() |

Sources: [README.md:25-36](), [README.md:37-54](), [CONTRIBUTING.md:8-24](), [SECURITY.md:7-9]()

## Archival Repository Structure

The following diagram maps the relationship between the active reference repository and the archived resources.

**Archival Data Flow and Organization**
```mermaid
graph TB
    subgraph "Main_Repository:_modelcontextprotocol/servers"
        Main["README.md"]
        Active["Active Reference Servers<br/>- Everything<br/>- Filesystem<br/>- Git<br/>- Memory<br/>- Sequential Thinking<br/>- Time<br/>- Fetch"]
        ArchivedSection["Archived Section<br/>(README lines 37-54)"]
    end
    
    subgraph "Archived_Repository:_modelcontextprotocol/servers-archived"
        ArchivedRepo["servers-archived<br/>GitHub Repository"]
        
        subgraph "src_Directory"
            AWS["src/aws-kb-retrieval-server"]
            Brave["src/brave-search"]
            EverArt["src/everart"]
            GitHub["src/github"]
            GitLab["src/gitlab"]
            GDrive["src/gdrive"]
            GMaps["src/google-maps"]
            Postgres["src/postgres"]
            Puppeteer["src/puppeteer"]
            Redis["src/redis"]
            Sentry["src/sentry"]
            Slack["src/slack"]
            SQLite["src/sqlite"]
        end
    end
    
    subgraph "MCP_Registry"
        Registry["registry.modelcontextprotocol.io"]
        BraveOfficial["Brave Official Server<br/>brave/brave-search-mcp-server"]
        SlackZencoder["Slack Zencoder Server<br/>zencoderai/slack-mcp-server"]
        CommunityServers["200+ Community Servers"]
    end
    
    Main --> ArchivedSection
    ArchivedSection -.->|"Links to"| ArchivedRepo
    ArchivedRepo --> AWS
    ArchivedRepo --> Brave
    ArchivedRepo --> GitHub
    ArchivedRepo --> Postgres
    ArchivedRepo --> Slack
    
    Brave -.->|"Replaced by"| BraveOfficial
    Slack -.->|"Maintained by"| SlackZencoder
    
    Active -.->|"New servers go to"| Registry
    ArchivedRepo -.->|"Future maintenance in"| Registry
    
    Registry --> BraveOfficial
    Registry --> SlackZencoder
    Registry --> CommunityServers
```

Sources: [README.md:37-54]()

## Archived Servers Catalog

The following 13 servers were moved to the `servers-archived` repository. Each server resides in its respective `src/` subdirectory [README.md:39]().

### AWS KB Retrieval Server
**Location**: `src/aws-kb-retrieval-server`
Provides retrieval from AWS Knowledge Base using Bedrock Agent Runtime [README.md:41]().

### Brave Search Server
**Location**: `src/brave-search`
Implemented web and local search using Brave's Search API. This server has been explicitly superseded by an official implementation [README.md:42]().
**Replacement**: Official Brave Search MCP Server maintained at `brave/brave-search-mcp-server`.

### EverArt Server
**Location**: `src/everart`
Provided AI image generation capabilities using various models [README.md:43]().

### GitHub Server
**Location**: `src/github`
Offered repository management, file operations, and GitHub API integration [README.md:44]().

### GitLab Server
**Location**: `src/gitlab`
Enabled GitLab API integration for project management [README.md:45]().

### Google Drive Server
**Location**: `src/gdrive`
Provided file access and search capabilities for Google Drive [README.md:46]().

### Google Maps Server
**Location**: `src/google-maps`
Offered location services, directions, and place details [README.md:47]().

### PostgreSQL Server
**Location**: `src/postgres`
Implemented read-only database access with schema inspection [README.md:48]().

### Puppeteer Server
**Location**: `src/puppeteer`
Provided browser automation and web scraping capabilities [README.md:49]().

### Redis Server
**Location**: `src/redis`
Enabled interaction with Redis key-value stores [README.md:50]().

### Sentry Server
**Location**: `src/sentry`
Provided capabilities for retrieving and analyzing issues from Sentry.io [README.md:51]().

### Slack Server
**Location**: `src/slack`
Implemented channel management and messaging capabilities [README.md:52]().
**Replacement**: Now maintained by Zencoder at `zencoderai/slack-mcp-server`.

### SQLite Server
**Location**: `src/sqlite`
Provided database interaction and business intelligence capabilities [README.md:53]().

Sources: [README.md:41-53]()

## Comparison: Archived vs Active Servers

The following table contrasts the archived integration servers with the currently maintained reference servers:

| Aspect | Archived Servers | Active Reference Servers |
| :--- | :--- | :--- |
| **Count** | 13 servers | 7 servers |
| **Primary Purpose** | Production integrations | Educational demonstrations |
| **External Dependencies** | API keys, external services | Minimal (local filesystem, git) |
| **Maintenance Burden** | High (API changes, credentials) | Low (stable protocol features) |
| **Educational Value** | Integration patterns | Protocol feature demonstration |
| **Examples** | GitHub, PostgreSQL, Slack | Everything, Filesystem, Memory |

Sources: [README.md:25-54](), [SECURITY.md:7-9]()

**Natural Language to Code Entity Mapping: Server Classification**
```mermaid
graph LR
    subgraph "Archived_Server_Characteristics"
        A1["External Service Integration"]
        A2["API Key Management"]
        A3["Third-party Dependencies"]
        A4["Production Use Cases"]
        A5["Complex Authentication"]
    end
    
    subgraph "Active_Reference_Server_Characteristics"
        R1["Protocol Demonstration"]
        R2["Minimal Configuration"]
        R3["Educational Examples"]
        R4["Local Operations"]
        R5["Security Patterns"]
    end
    
    subgraph "Archival_Decision_Factors"
        D1["Maintenance Burden"]
        D2["External API Changes"]
        D3["Credential Management"]
        D4["Focus on Education"]
    end
    
    A1 --> D1
    A2 --> D3
    A3 --> D2
    A5 --> D3
    
    D1 --> R1
    D2 --> R2
    D3 --> R4
    D4 --> R3
    
    R1 --> R5
    R4 --> R5
```

Sources: [README.md:25-54](), [CONTRIBUTING.md:15-22](), [SECURITY.md:7-9]()

## Migration and Access Guidance

### Accessing Archived Servers
The archived servers remain available for reference and forking at `https://github.com/modelcontextprotocol/servers-archived`. Each server is located in its respective `src/` subdirectory [README.md:39]().

### Using Archived Servers
Users who wish to use archived servers have several options:
1.  **Fork and Self-Maintain**: Clone the archived repository and maintain your own fork.
2.  **Migrate to Official Replacements**: Use official versions for Brave Search and Slack [README.md:42](), [README.md:52]().
3.  **Use Community Alternatives**: Search the MCP Registry at `https://registry.modelcontextprotocol.io/` [CONTRIBUTING.md:11]().

### Contributing to Archived Servers
The main repository does not accept pull requests for new server implementations or additions to the archived server list [CONTRIBUTING.md:23-24]().
*   **For improvements to archived servers**: Fork the `servers-archived` repository and publish your enhanced version to the MCP Registry [.github/pull_request_template.md:7-9]().
*   **For new server implementations**: Publish directly to the MCP Registry following the [quickstart guide](https://github.com/modelcontextprotocol/registry/blob/main/docs/modelcontextprotocol-io/quickstart.mdx).

Sources: [README.md:37-54](), [CONTRIBUTING.md:8-24](), [.github/pull_request_template.md:5-9]()

## MCP Registry as Successor

The MCP Registry (`https://registry.modelcontextprotocol.io/`) serves as the successor platform for server discovery and distribution [CONTRIBUTING.md:11]().

**Registry Ecosystem Transition**
```mermaid
graph TB
    subgraph "Historical_Model_Pre-Archive"
        OldRepo["modelcontextprotocol/servers Repository"]
        OldServers["All Servers (Reference + Integration)"]
        OldReadme["README Listings"]
        
        OldRepo --> OldServers
        OldServers --> OldReadme
    end
    
    subgraph "Current_Model_Post-Archive"
        NewRepo["modelcontextprotocol/servers Repository"]
        RefServers["Reference Servers Only (7 servers)"]
        ArchivedRepo["servers-archived Repository"]
        Registry["MCP Registry registry.modelcontextprotocol.io"]
        
        NewRepo --> RefServers
        NewRepo -.->|"Links to"| ArchivedRepo
        NewRepo -.->|"Redirects to"| Registry
        
        subgraph "Registry_Content"
            Community["Community Servers (200+ servers)"]
            Official["Official Integrations (AWS, Brave, etc)"]
        end
        
        Registry --> Community
        Registry --> Official
    end
    
    subgraph "Contribution_Flow"
        Developer["Developer"]
        NewServer["New Server Implementation"]
        
        Developer --> NewServer
        NewServer -.->|"Rejected from main repo"| NewRepo
        NewServer -->|"Published to"| Registry
    end
```

Sources: [CONTRIBUTING.md:8-11](), [.github/pull_request_template.md:5-9]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/typescript.yml](.github/workflows/typescript.yml)
- [ADDITIONAL.md](ADDITIONAL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [SECURITY.md](SECURITY.md)
- [scripts/release.py](scripts/release.py)
- [src/everything/docs/architecture.md](src/everything/docs/architecture.md)
- [src/everything/tools/index.ts](src/everything/tools/index.ts)
- [src/filesystem/__tests__/startup-validation.test.ts](src/filesystem/__tests__/startup-validation.test.ts)
- [src/filesystem/index.ts](src/filesystem/index.ts)
- [src/filesystem/tsconfig.json](src/filesystem/tsconfig.json)
- [src/memory/__tests__/atomic-save.test.ts](src/memory/__tests__/atomic-save.test.ts)
- [src/memory/__tests__/delete-reporting.test.ts](src/memory/__tests__/delete-reporting.test.ts)
- [src/memory/__tests__/file-path.test.ts](src/memory/__tests__/file-path.test.ts)
- [src/memory/__tests__/knowledge-graph.test.ts](src/memory/__tests__/knowledge-graph.test.ts)
- [src/memory/__tests__/search-nodes-schema.test.ts](src/memory/__tests__/search-nodes-schema.test.ts)
- [src/memory/index.ts](src/memory/index.ts)
- [src/memory/tsconfig.json](src/memory/tsconfig.json)
- [src/memory/vitest.config.ts](src/memory/vitest.config.ts)

</details>



This glossary defines the core primitives, technical jargon, and infrastructure concepts used throughout the Model Context Protocol (MCP) reference implementations. It serves as a technical reference for engineers onboarding to the codebase.

## MCP Primitives

The building blocks of the protocol that allow servers to expose capabilities to Large Language Models.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Tools** | Executable functions that the LLM can call to perform actions or retrieve data. Tools have a defined JSON Schema for arguments. | [src/filesystem/index.ts:213-228]() |
| **Resources** | Data sources that can be read by the LLM (e.g., files, API responses). They are identified by URIs and can be static or dynamic. | [src/everything/docs/features.md:41-44]() |
| **Prompts** | Pre-defined templates that guide the LLM's behavior or provide context for specific tasks. | [src/everything/docs/features.md:32-38]() |
| **Roots** | A client-side capability that informs the server about the directories or workspaces the user has authorized for access. | [src/filesystem/index.ts:7-8]() |

**Sources:** [src/filesystem/index.ts](), [src/everything/docs/features.md]()

---

## Transport Types

Mechanisms for communication between the MCP Client (e.g., Claude Desktop) and the MCP Server.

### Data Flow: Transport to Server Logic

This diagram illustrates how different transport implementations converge on the `McpServer` class within the TypeScript ecosystem.

```mermaid
graph TD
    subgraph "Transport Layer"
        STDIO["StdioServerTransport"]
        SSE["SSEServerTransport"]
        HTTP["Streamable HTTP"]
    end

    subgraph "Code Entity Space"
        SERVER["McpServer Class"]
        REG_TOOL["registerTool()"]
        REG_PROMPT["registerPrompt()"]
        REG_RES["registerResource()"]
    end

    STDIO -->|"connect()"| SERVER
    SSE -->|"connect()"| SERVER
    HTTP -->|"connect()"| SERVER

    SERVER --> REG_TOOL
    SERVER --> REG_PROMPT
    SERVER --> REG_RES
```

*   **stdio**: The standard input/output transport, typically used for local processes where the client spawns the server as a child process [src/filesystem/index.ts:4-5]().
*   **SSE (Server-Sent Events)**: A transport for web-based communication where the server pushes updates to the client over HTTP [src/everything/docs/architecture.md:17-17]().
*   **Streamable HTTP**: A high-performance transport implementation demonstrated in the Everything server [src/everything/docs/architecture.md:17-17]().

**Sources:** [src/filesystem/index.ts](), [src/everything/docs/architecture.md]()

---

## Server-Specific Concepts

### Knowledge Graph (Memory Server)
The `mcp-server-memory` uses a graph structure to persist information [src/memory/index.ts:50-50]().
*   **Entity**: A node in the graph representing a person, place, or concept [src/memory/index.ts:68-72]().
*   **Relation**: A directed edge between two entities (e.g., "Alice" -> "works at" -> "Company") [src/memory/index.ts:74-78]().
*   **Observation**: A textual snippet attached to an entity providing context or history [src/memory/index.ts:71-71]().

### Sequential Thinking
A pattern implemented in the `sequential-thinking` server where the LLM breaks down complex problems into a series of "thoughts," allowing for **branching** (exploring alternatives) and **revision** (correcting previous thoughts) [README.md:34-34]().

### Security and Validation
*   **Allowed Directories**: A whitelist of filesystem paths that the `filesystem` server is permitted to access. These are resolved via `fs.realpath` during startup to handle symlinks (e.g., macOS `/tmp` to `/private/tmp`) [src/filesystem/index.ts:45-53]().
*   **Flag Injection Protection**: A security pattern used in the `git` server to prevent malicious input from being interpreted as CLI flags by prefixing arguments with `--` or validating that they do not start with `-` [src/git/src/mcp_server_git/server.py:123-126]().
*   **validate_repo_path**: A critical security function in the Git server ensuring operations are confined to valid Git repositories [src/git/src/mcp_server_git/server.py:18-18]().

### Tasks API (SEP-1686)
Experimental capability for long-running operations with status tracking [src/everything/docs/features.md:59-65]().
*   **InMemoryTaskStore**: Manages the lifecycle and state of tasks [src/everything/docs/features.md:64-64]().
*   **InMemoryTaskMessageQueue**: Handles task-related messaging [src/everything/docs/features.md:65-65]().
*   **Bidirectional Tasks**: Workflow where the server sends a request (like sampling) that the client executes as a background task [src/everything/docs/features.md:52-54]().

### Elicitation Concepts
Mechanisms for the server to request additional information from the user via the client.
*   **UrlElicitationRequiredError**: MCP error code `-32042` thrown when a client must perform a URL-based elicitation before a request can proceed [src/everything/docs/features.md:26-26]().
*   **elicitationId**: A unique identifier for tracking a specific elicitation request [src/everything/docs/features.md:26-26]().

**Sources:** [src/memory/index.ts](), [src/filesystem/index.ts](), [src/git/src/mcp_server_git/server.py](), [src/everything/docs/features.md](), [README.md]()

---

## Infrastructure and Tooling

### Project Management
*   **npm workspaces**: Used to manage multiple TypeScript packages within the `src/` directory [.github/workflows/typescript.yml:20-25]().
*   **uv / uvx**: The primary tool for Python dependency management and execution. `uvx` is recommended for running Python-based MCP servers without manual environment setup [README.md:65-70]().
*   **pyproject.toml**: The standard configuration file for Python projects, defining dependencies and build systems for servers like `git` and `fetch` [.github/workflows/python.yml:25-25]().
*   **hatchling**: The build backend used for Python packages [.github/workflows/release.yml:148-150]().

### Testing and CI/CD
*   **vitest**: The recommended testing framework for TypeScript servers, providing better ESM support and faster execution [CONTRIBUTING.md:27-28]().
*   **pyright**: A static type checker for Python used in the release pipeline to ensure type safety [.github/workflows/release.yml:135-137]().
*   **ruff**: A fast Python linter used for code quality.
*   **Trusted Publishing (OIDC)**: A security feature in GitHub Actions using OpenID Connect to publish packages to npm and PyPI without long-lived secrets [.github/workflows/release.yml:116-116](), [.github/workflows/release.yml:169-169]().
*   **CalVer (Calendar Versioning)**: The repository uses a `YYYY.MM.DD` versioning scheme managed by `scripts/release.py` [.github/workflows/release.yml:33-35]().
*   **Double-publish guard**: A check in the release workflow to prevent re-publishing an existing version to npm [.github/workflows/release.yml:190-197]().

**Sources:** [README.md](), [CONTRIBUTING.md](), [.github/workflows/release.yml](), [.github/workflows/typescript.yml](), [.github/workflows/python.yml]()

---

## Ecosystem Terms

*   **MCP Registry**: The central discovery service for community and official MCP servers [README.md:6-6]().
*   **Inspector**: A debugging tool used to test server capabilities in an interactive web UI.
*   **mcpServers config**: The JSON configuration block used by clients (like Claude Desktop) to define which servers to launch and their environment variables [README.md:82-91]().

### Natural Language to Code Mapping

This diagram maps common user/LLM concepts to the specific Python and TypeScript implementations in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        FETCH_REQ["'Fetch this website'"]
        WRITE_REQ["'Save this file'"]
        GIT_REQ["'Check git status'"]
    end

    subgraph "Code Entity Space"
        FETCH_FUNC["mcp_server_fetch.server.fetch_url()"]
        WRITE_FUNC["src/filesystem/lib.ts:writeFileContent()"]
        GIT_FUNC["mcp_server_git.server.git_status()"]
    end

    FETCH_REQ -->|"Triggers Tool"| FETCH_FUNC
    WRITE_REQ -->|"Triggers Tool"| WRITE_FUNC
    GIT_REQ -->|"Triggers Tool"| GIT_FUNC
```

**Sources:** [src/filesystem/index.ts](), [src/git/src/mcp_server_git/server.py]()