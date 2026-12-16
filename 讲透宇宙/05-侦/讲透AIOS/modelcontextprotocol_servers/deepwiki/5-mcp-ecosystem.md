<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/servers · page 5 MCP Ecosystem · fetched 2026-11-16 -->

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

