<!-- source: DeepWiki mcp.deepwiki.com · repo PortSwigger/mcp-server · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt](src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt)
- [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt](src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt)
- [src/main/kotlin/net/portswigger/mcp/ServerManager.kt](src/main/kotlin/net/portswigger/mcp/ServerManager.kt)

</details>



This document provides a comprehensive overview of the Burp MCP Server Extension architecture, including its component structure, initialization sequence, communication flow, and how the various subsystems interact. For detailed information about specific architectural aspects, see [Extension Lifecycle](#2.1), [Server Architecture](#2.2), [Configuration System](#2.3), and [Security Model](#2.4).

## Overview

The extension architecture follows a layered design where the `ExtensionBase` class serves as the orchestrator, initializing and coordinating three primary subsystems: the server layer (Ktor-based HTTP server with MCP SSE implementation), the configuration layer (`McpConfig` and `ConfigUi`), and the provider system (automated installation mechanisms). The entire extension is packaged as a single JAR file (`burp-mcp-all.jar`) that embeds the `mcp-proxy-all.jar` for clients requiring Stdio transport.

## Component Hierarchy

```mermaid
graph TB
    BurpSuite["Burp Suite Platform<br/>(Montoya API)"]
    
    ExtensionBase["ExtensionBase<br/>(BurpExtension)"]
    
    ConfigLayer["Configuration Layer"]
    McpConfig["McpConfig"]
    ConfigUi["ConfigUi"]
    
    ServerLayer["Server Layer"]
    KtorServerManager["KtorServerManager<br/>(ServerManager)"]
    NettyServer["Netty HTTP Server<br/>(Ktor)"]
    MCPProtocol["MCP Server<br/>(io.modelcontextprotocol.kotlin.sdk)"]
    
    ToolSystem["Tool System"]
    ToolsRegistry["Tools.kt<br/>registerTools()"]
    
    ProviderSystem["Provider System"]
    ProxyJarManager["ProxyJarManager"]
    ClaudeDesktopProvider["ClaudeDesktopProvider"]
    ManualProxyInstallerProvider["ManualProxyInstallerProvider"]
    
    BurpSuite -->|"loads extension"| ExtensionBase
    ExtensionBase -->|"initialize(MontoyaApi)"| ConfigLayer
    ExtensionBase -->|"creates"| ServerLayer
    ExtensionBase -->|"creates"| ProviderSystem
    
    ConfigLayer --> McpConfig
    ConfigLayer --> ConfigUi
    
    ServerLayer --> KtorServerManager
    KtorServerManager -->|"starts"| NettyServer
    NettyServer -->|"hosts"| MCPProtocol
    MCPProtocol -->|"exposes"| ToolSystem
    
    ToolSystem --> ToolsRegistry
    
    ProviderSystem --> ProxyJarManager
    ProviderSystem --> ClaudeDesktopProvider
    ProviderSystem --> ManualProxyInstallerProvider
    
    ConfigUi -->|"reads/writes"| McpConfig
    ConfigUi -->|"controls"| KtorServerManager
    ConfigUi -->|"invokes"| ProviderSystem
```

**Sources**: [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:12-27](), [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:23-44]()

## Extension Entry Point

The `ExtensionBase` class implements the `BurpExtension` interface from the Montoya API and serves as the single entry point for the extension.

### Initialization Sequence

| Step | Component | Action | Code Reference |
|------|-----------|--------|----------------|
| 1 | `ExtensionBase` | Set extension name | [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:15]() |
| 2 | `McpConfig` | Load persisted configuration | [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:17]() |
| 3 | `KtorServerManager` | Create server manager instance | [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:18]() |
| 4 | `ProxyJarManager` | Initialize embedded JAR manager | [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:20]() |
| 5 | Provider Instances | Create `ClaudeDesktopProvider` and `ManualProxyInstallerProvider` | [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:23-26]() |
| 6 | `ConfigUi` | Build UI component with providers | [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:22-27]() |
| 7 | Event Handler | Register enabled toggle callback | [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:29-41]() |
| 8 | Burp UI | Register "MCP" tab | [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:43]() |
| 9 | Unload Handler | Register cleanup callback | [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:45-49]() |
| 10 | Conditional Start | Start server if `config.enabled` is true | [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:51-55]() |

```mermaid
sequenceDiagram
    participant Burp as "Burp Suite"
    participant Ext as "ExtensionBase"
    participant Config as "McpConfig"
    participant Server as "KtorServerManager"
    participant UI as "ConfigUi"
    
    Burp->>Ext: "initialize(api)"
    Ext->>Config: "new McpConfig(persistence, logging)"
    Ext->>Server: "new KtorServerManager(api)"
    Ext->>UI: "new ConfigUi(config, providers)"
    UI-->>Ext: "configUi instance"
    Ext->>UI: "onEnabledToggled(callback)"
    Ext->>Burp: "registerSuiteTab('MCP', component)"
    
    alt "config.enabled == true"
        Ext->>Server: "start(config, stateCallback)"
        Server->>UI: "updateServerState(ServerState.Running)"
    end
```

**Sources**: [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:14-56]()

## System Layers

The architecture is divided into four distinct layers, each with specific responsibilities:

### Layer 1: Burp Integration Layer

This layer interfaces with the Burp Suite platform through the Montoya API.

**Key Interfaces:**
- `BurpExtension`: Extension entry point interface [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:12]()
- `MontoyaApi`: Primary API surface for Burp Suite functionality [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:14]()

The `ExtensionBase` class is the implementation of `BurpExtension` and handles all lifecycle events, including registering the unloading handler [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:45-49]().

### Layer 2: Configuration and Persistence Layer

This layer manages extension settings and provides user interface.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `McpConfig` | Stores and persists server configuration | `enabled`, `port`, `host` |
| `ConfigUi` | Provides Swing-based configuration interface | `onEnabledToggled()`, `updateServerState()` |

**Sources**: [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:17](), [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:22-27]()

### Layer 3: Server and Protocol Layer

This layer implements the HTTP server and MCP protocol.

```mermaid
graph TB
    ServerManager["ServerManager<br/>(interface)"]
    KtorServerManager["KtorServerManager<br/>(implementation)"]
    
    NettyEngine["embeddedServer(Netty)"]
    SecurityInterceptor["Security Interceptor<br/>(ApplicationCallPipeline.Call)"]
    MCPRoute["mcp DSL<br/>(SSE endpoint)"]
    
    MCPServer["Server<br/>(MCP SDK)"]
    Tools["registerTools(api, config)"]
    
    ServerManager -->|"implemented by"| KtorServerManager
    KtorServerManager -->|"creates"| NettyEngine
    NettyEngine -->|"installs"| SecurityInterceptor
    NettyEngine -->|"installs"| MCPRoute
    
    KtorServerManager -->|"creates"| MCPServer
    MCPRoute -->|"exposes"| MCPServer
    MCPServer -->|"invokes"| Tools
```

**Key Implementation Details:**

- **Server Implementation**: `KtorServerManager` implements the `ServerManager` interface [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:23]()
- **HTTP Engine**: Netty embedded server on configurable host/port [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:44]()
- **CORS Configuration**: Restricts origins to `localhost` and `127.0.0.1` [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:45-59]()
- **Security Middleware**: Validates Origin, Host, and Referer headers to prevent DNS rebinding [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:61-93]()
- **MCP Implementation**: Uses `io.modelcontextprotocol.kotlin.sdk` for protocol handling [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:11-15]()

**Sources**: [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:23-112]()

### Layer 4: Tool Execution Layer

This layer exposes Burp Suite functionality through MCP tools. The `registerTools()` function registers all available tools with the MCP server [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:99]().

## Component Interaction Patterns

### State Management

The extension uses reactive state management where `ConfigUi` acts as the controller. State transitions are managed through `ServerState` sealed class:

- `ServerState.Starting`: Server is initializing [src/main/kotlin/net/portswigger/mcp/ServerManager.kt:6]()
- `ServerState.Running`: Server is active [src/main/kotlin/net/portswigger/mcp/ServerManager.kt:7]()
- `ServerState.Stopping`/`Stopped`: Server is shutting down or inactive [src/main/kotlin/net/portswigger/mcp/ServerManager.kt:8-9]()
- `ServerState.Failed`: Server encountered an error [src/main/kotlin/net/portswigger/mcp/ServerManager.kt:10]()

**Sources**: [src/main/kotlin/net/portswigger/mcp/ServerManager.kt:5-11](), [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:29-41]()

### Threading Model

The extension uses a single-threaded executor for server lifecycle operations to prevent race conditions:

| Thread | Purpose | Implementation |
|--------|---------|----------------|
| Burp EDT | UI operations in `ConfigUi` | Swing event dispatch thread |
| Server Executor | Server start/stop operations | `Executors.newSingleThreadExecutor()` [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:26]() |
| Netty Worker Pool | HTTP request handling | Managed by Ktor/Netty |

**Sources**: [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:26-31](), [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:117]()

## Provider Architecture

The provider system enables flexible installation methods for connecting AI clients to the MCP server. `ClaudeDesktopProvider` and `ManualProxyInstallerProvider` use `ProxyJarManager` to access the embedded proxy JAR [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:20-26]().

## Communication Flow

### Request Processing Pipeline

```mermaid
sequenceDiagram
    participant Client as "AI Client"
    participant Ktor as "Ktor Server"
    participant Security as "Security Interceptor"
    participant MCP as "MCP Server SDK"
    participant Montoya as "MontoyaApi"
    
    Client->>Ktor: "HTTP/SSE Request"
    Ktor->>Security: "intercept(Call)"
    Security->>Security: "validate headers"
    
    alt "Validation fails"
        Security-->>Client: "403 Forbidden"
    else "Validation passes"
        Security->>MCP: "mcp DSL"
        MCP->>Montoya: "Execute Tool Operation"
        Montoya-->>MCP: "Result"
        MCP-->>Client: "SSE Event"
    end
```

The pipeline includes security validation for `Origin`, `Host`, and `Referer` headers [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:61-93]().

**Sources**: [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:61-112]()

---

