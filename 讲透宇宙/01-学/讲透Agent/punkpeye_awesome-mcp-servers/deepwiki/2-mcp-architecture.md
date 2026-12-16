<!-- source: DeepWiki mcp.deepwiki.com · repo punkpeye/awesome-mcp-servers · page 2 MCP Architecture · fetched 2026-11-13 -->

# MCP Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-ja.md](README-ja.md)
- [README-ko.md](README-ko.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the core architectural design of the Model Context Protocol (MCP), focusing on its three-tier architecture that enables AI models to securely interact with diverse resources. For details on specific communication patterns, see [Communication Flow](#2.1). For transport protocol implementations, see [Transport Mechanisms](#2.2). For the aggregator consolidation pattern, see [Aggregator Pattern](#2.3).

## Overview

The Model Context Protocol is an open protocol that enables AI models to securely interact with local and remote resources through standardized server implementations. The architecture follows a three-tier design where AI clients communicate with MCP servers through a protocol layer, and servers provide access to underlying resources.

**Sources:** [README.md:32]()

## Architectural Tiers

```mermaid
graph TB
    subgraph Tier1["Tier 1: AI Clients"]
        Claude["Claude Desktop"]
        Glama["Glama Chat"]
        Cursor["Cursor IDE"]
        Windsurf["Windsurf IDE"]
        Continue["Continue"]
        Zed["Zed Editor"]
    end
    
    subgraph Tier2["Tier 2: Protocol Layer"]
        Protocol["Model Context Protocol<br/>Transport: stdio, SSE, HTTP"]
    end
    
    subgraph Tier3["Tier 3: MCP Servers"]
        subgraph ServerTypes["Server Categories"]
            Databases["Databases<br/>PostgreSQL, MySQL<br/>MongoDB, SQLite<br/>50+ implementations"]
            FileSystems["File Systems<br/>Local, Google Drive<br/>Box, IPFS"]
            Browser["Browser Automation<br/>Playwright, Puppeteer"]
            Cloud["Cloud Platforms<br/>AWS, Azure, Kubernetes"]
            Communication["Communication<br/>Slack, Email, Discord"]
        end
    end
    
    subgraph Tier4["Tier 4: Target Resources"]
        LocalRes["Local Resources<br/>Files, Databases, CLI"]
        CloudRes["Cloud Services<br/>APIs, SaaS Platforms"]
        EmbeddedRes["Embedded Systems<br/>IoT, Robotics"]
    end
    
    Claude --> Protocol
    Glama --> Protocol
    Cursor --> Protocol
    Windsurf --> Protocol
    Continue --> Protocol
    Zed --> Protocol
    
    Protocol --> Databases
    Protocol --> FileSystems
    Protocol --> Browser
    Protocol --> Cloud
    Protocol --> Communication
    
    Databases --> LocalRes
    Databases --> CloudRes
    FileSystems --> LocalRes
    Browser --> CloudRes
    Cloud --> CloudRes
    Communication --> CloudRes
```

**Sources:** [README.md:30-32](), [README.md:34-39]()

### Tier 1: AI Clients

AI clients are applications that consume MCP servers to extend their capabilities. Clients initiate connections to servers and invoke tools through the protocol.

**Supported Clients:**
- **Claude Desktop**: Anthropic's desktop application
- **Glama Chat**: Multi-modal AI client with MCP support
- **Cursor IDE**: AI-powered code editor
- **Windsurf IDE**: Development environment
- **Continue**: VSCode extension for autocomplete and chat
- **Zed**: Multiplayer code editor

**Sources:** [README.md:34-39]()

### Tier 2: MCP Protocol Layer

The protocol layer provides standardized communication between clients and servers. It defines:

| Protocol Aspect | Description |
|----------------|-------------|
| **Tool Discovery** | Servers expose available tools and their schemas |
| **Tool Invocation** | Clients request tool execution with parameters |
| **Resource Access** | Servers provide access to underlying resources |
| **Security Boundary** | Protocol enforces access controls and isolation |

The protocol operates over three transport mechanisms (detailed in [Transport Mechanisms](#2.2)):
- `stdio`: Standard input/output for local process communication
- `SSE`: Server-Sent Events for remote HTTP streaming
- `HTTP`: Request-response for stateless operations

**Sources:** [README.md:32]()

### Tier 3: MCP Servers

MCP servers implement the protocol and provide tools for accessing specific resources. The repository catalogs 200+ server implementations across 30+ categories.

```mermaid
graph LR
    subgraph ServerScope["Server Scope Classification"]
        Local["🏠 Local Service<br/>Talks to local software<br/>Example: Chrome control"]
        Cloud["☁️ Cloud Service<br/>Talks to remote APIs<br/>Example: Weather API"]
        Embedded["📟 Embedded Systems<br/>IoT and hardware control"]
    end
    
    subgraph Language["Implementation Languages"]
        Python["🐍 Python"]
        TypeScript["📇 TypeScript"]
        Go["🏎️ Go"]
        Rust["🦀 Rust"]
        CSharp["#️⃣ C#"]
        Java["☕ Java"]
    end
    
    subgraph OS["Operating System Support"]
        macOS["🍎 macOS"]
        Windows["🪟 Windows"]
        Linux["🐧 Linux"]
    end
```

**Legend Symbols:**
- 🎖️ = Official implementation
- 🏠 = Local service (talks to locally installed software)
- ☁️ = Cloud service (talks to remote APIs)
- 📟 = Embedded systems

**Sources:** [README.md:52-77](), [README.md:78-121]()

#### Major Server Categories

The repository organizes servers into functional categories:

| Category | Symbol | Count | Examples |
|----------|--------|-------|----------|
| Databases | 🗄️ | 50+ | PostgreSQL, MySQL, MongoDB, Neo4j, Snowflake, BigQuery |
| File Systems | 📂 | 20+ | Local, Google Drive, Box, IPFS, S3 |
| Browser Automation | 📂 | 15+ | Playwright, Puppeteer, Firefox DevTools |
| Cloud Platforms | ☁️ | 30+ | AWS, Azure, GCP, Kubernetes, Cloudflare |
| Code Execution | 👨‍💻 | 10+ | Python, JavaScript sandboxes |
| Communication | 💬 | 25+ | Slack, Email, Telegram, Discord |
| Developer Tools | 🛠️ | 40+ | GitHub, GitLab, Docker, CI/CD |
| Knowledge & Memory | 🧠 | 15+ | Vector stores, RAG systems, knowledge graphs |

**Sources:** [README.md:83-120]()

### Tier 4: Target Resources

Target resources are the underlying systems and data that MCP servers provide access to:

**Local Resources:**
- File systems and directories
- Local databases (SQLite, PostgreSQL on localhost)
- Command-line tools and shell commands
- Local browser instances

**Cloud Services:**
- Remote APIs and SaaS platforms
- Cloud databases (BigQuery, Snowflake)
- Storage services (S3, Google Drive)
- Communication platforms

**Embedded Systems:**
- IoT devices
- Robotics platforms
- Hardware controllers

**Sources:** [README.md:64-77]()

## Security Model

```mermaid
graph TB
    subgraph Client["Client Security Boundary"]
        ClientApp["AI Client Application"]
        ClientConfig["Server Configuration<br/>User-controlled"]
    end
    
    subgraph Protocol["Protocol Security Layer"]
        ToolSchema["Tool Schema Validation"]
        AccessControl["Access Control Checks"]
        Isolation["Process Isolation"]
    end
    
    subgraph Server["Server Security Boundary"]
        ReadOnly["Read-Only Mode"]
        Configurable["Configurable Permissions"]
        Sandboxing["Sandbox Execution"]
    end
    
    subgraph Resources["Resource Access"]
        LocalFiles["Local Files<br/>Permission-restricted"]
        RemoteAPIs["Remote APIs<br/>API key required"]
        Databases["Databases<br/>Connection-secured"]
    end
    
    ClientApp --> ClientConfig
    ClientConfig --> ToolSchema
    ToolSchema --> AccessControl
    AccessControl --> Isolation
    Isolation --> ReadOnly
    Isolation --> Configurable
    Isolation --> Sandboxing
    ReadOnly --> LocalFiles
    Configurable --> RemoteAPIs
    Sandboxing --> Databases
```

MCP implements security at multiple layers:

1. **Client Configuration**: Users explicitly configure which servers to use
2. **Protocol Validation**: Tool schemas are validated before execution
3. **Server-Level Controls**: Servers implement configurable access controls
   - Read-only database access
   - File system permission boundaries
   - Sandboxed code execution
4. **Resource Isolation**: Each server operates in isolation from others

**Sources:** [README.md:32]()

## Server Implementation Patterns

### Official Servers

Official implementations (marked 🎖️) include:
- `@modelcontextprotocol/server-filesystem` - TypeScript filesystem access
- `@modelcontextprotocol/server-sqlite` - Python SQLite operations
- `@modelcontextprotocol/server-postgres` - TypeScript PostgreSQL access
- `@modelcontextprotocol/server-github` - TypeScript GitHub API
- `@modelcontextprotocol/server-gitlab` - TypeScript GitLab platform

**Sources:** [README.md:413-417](), [README.md:555-557]()

### Community Servers

The ecosystem includes 200+ community-maintained servers across:
- 6 programming languages (Python, TypeScript, Go, Rust, C#, Java)
- 3 deployment scopes (local, cloud, embedded)
- 3 operating systems (macOS, Windows, Linux)

**Sources:** [README.md:78-121]()

## Repository Structure

The repository functions as a **curated registry and discovery layer** rather than containing actual server implementations:

```mermaid
graph TB
    subgraph Repository["awesome-mcp-servers Repository"]
        MainReadme["README.md<br/>Primary documentation<br/>200+ server listings"]
        Contributing["CONTRIBUTING.md<br/>Submission guidelines"]
        Translations["7 Translations<br/>Chinese, Japanese, Korean, etc."]
    end
    
    subgraph ExternalServers["External Server Repositories"]
        OfficialServers["Official Servers<br/>modelcontextprotocol org"]
        CommunityServers["Community Servers<br/>Individual repositories"]
    end
    
    subgraph Discovery["Discovery Mechanisms"]
        WebDirectory["glama.ai/mcp/servers<br/>Web-based directory"]
        Clients["AI Clients<br/>Browse and install"]
    end
    
    MainReadme -->|"Links to"| OfficialServers
    MainReadme -->|"Links to"| CommunityServers
    MainReadme -->|"Synced with"| WebDirectory
    Clients --> WebDirectory
    Clients --> MainReadme
```

The repository serves as:
1. **Central Registry**: Canonical list of available MCP servers
2. **Discovery Layer**: Primary mechanism for clients to find servers
3. **Documentation Hub**: Categorization and descriptions
4. **Quality Signal**: Curated list indicates vetted implementations

**Sources:** [README.md:1-32](), [README.md:80-82]()

## Extensibility Through Frameworks

Multiple frameworks simplify MCP server development:

| Framework | Language | Repository Path |
|-----------|----------|----------------|
| FastMCP | Python | `jlowin/fastmcp` |
| FastMCP | TypeScript | `punkpeye/fastmcp` |
| mcp-go | Go | `mark3labs/mcp-go` |
| mcp-rs-template | Rust | `linux-china/mcp-rs-template` |
| ModelContextProtocol.NET | C# | `salty-flower/ModelContextProtocol.NET` |
| Spring AI MCP | Java | (various) |

**Sources:** [README-ja.md:638-646]()

## Protocol Characteristics

```mermaid
graph LR
    subgraph Characteristics["Key Protocol Characteristics"]
        Open["Open Standard<br/>Public specification"]
        Secure["Secure by Design<br/>Multiple security layers"]
        Standardized["Standardized Interface<br/>Consistent tool schemas"]
        Transport["Transport Agnostic<br/>stdio/SSE/HTTP"]
        Composable["Composable<br/>Servers can be aggregated"]
    end
    
    Open --> Benefits1["Any client can implement"]
    Secure --> Benefits2["Controlled resource access"]
    Standardized --> Benefits3["Interoperable tools"]
    Transport --> Benefits4["Local and remote servers"]
    Composable --> Benefits5["Meta-servers possible"]
```

**Core Characteristics:**

1. **Open Protocol**: Specification is publicly available, enabling any client or server implementation
2. **Secure Interaction**: Protocol enforces security boundaries between clients and resources
3. **Standardized Interface**: Consistent tool discovery and invocation patterns
4. **Transport Flexibility**: Supports local (stdio) and remote (SSE/HTTP) communication
5. **Compositional**: Servers can be aggregated through meta-servers (see [Aggregator Pattern](#2.3))

**Sources:** [README.md:32]()

## Scale and Ecosystem

As of the repository's current state:
- **200+ Server Implementations**: Covering diverse functionality
- **30+ Categories**: Organized by functional domain
- **7 Languages**: Internationalized documentation
- **Multiple Clients**: Integrations with major AI platforms
- **Active Community**: Growing ecosystem of contributors

**Sources:** [README.md:1-19](), [README.md:78-121]()

---

