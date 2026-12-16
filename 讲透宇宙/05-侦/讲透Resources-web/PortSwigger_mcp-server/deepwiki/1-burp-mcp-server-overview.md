<!-- source: DeepWiki mcp.deepwiki.com · repo PortSwigger/mcp-server · page 1 Burp MCP Server Overview · fetched 2026-11-16 -->

# Burp MCP Server Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BappDescription.html](BappDescription.html)
- [BappManifest.bmf](BappManifest.bmf)
- [README.md](README.md)

</details>



## Purpose and Scope

This document introduces the Burp MCP Server extension, a Burp Suite plugin that exposes Burp Suite functionality to AI clients through the Model Context Protocol (MCP). This page provides a high-level understanding of the extension's architecture, components, and capabilities.

For details about the Model Context Protocol itself, see [Model Context Protocol (MCP)](#1.1). For platform requirements and dependencies, see [System Requirements](#1.2). For architectural deep-dives, see [Architecture](#2).

**Sources:** [README.md:1-11](), [BappManifest.bmf:1-14](), [BappDescription.html:1-7]()

## What is the Burp MCP Server

The Burp MCP Server is a Java-based extension for Burp Suite (Professional and Community editions) that implements the Model Context Protocol server specification. It creates a bridge between Burp Suite's capabilities and AI clients (such as Claude Desktop) by exposing Burp functionality as MCP tools.

The extension enables AI assistants to:
- Send HTTP requests through Burp Suite's engine [BappDescription.html:19]()
- Access and search proxy history (HTTP and WebSocket) [BappDescription.html:20]()
- Manipulate Burp configuration and task execution [BappDescription.html:23-24]()
- Use Burp's encoding/decoding utilities [BappDescription.html:25]()
- Create Repeater tabs and send requests to Intruder [BappDescription.html:22]()
- Access scanner findings and Collaborator payloads [BappDescription.html:21]()
- Read and modify active editor contents [BappDescription.html:24]()

This integration allows AI assistants to leverage Burp Suite's security testing capabilities within conversational workflows, enabling natural language-driven security testing and analysis.

**Sources:** [BappManifest.bmf:10](), [README.md:1-13](), [BappDescription.html:1-28]()

## Architecture at a Glance

The extension consists of several interconnected components that work together to expose Burp Suite functionality via the MCP protocol:

### High-Level System Architecture
```mermaid
graph TB
    subgraph "BurpSuiteEnvironment" ["Burp Suite Platform (Pro/Community)"]
        MontoyaAPI["Montoya API"]
    end
    
    subgraph ExtensionJAR["burp-mcp-all.jar"]
        ExtensionBase["ExtensionBase (Entry Point)"]
        
        subgraph ServerLayer["Server Layer"]
            KtorServerManager["KtorServerManager"]
            SSEEndpoint["SSE Endpoint (/sse)"]
            MCPProtocol["MCP Protocol Implementation"]
        end
        
        subgraph ConfigLayer["Configuration & UI"]
            McpConfig["McpConfig (Persistence)"]
            ConfigUi["ConfigUi (MCP Tab)"]
        end
        
        subgraph ToolSystem["Tool System"]
            ToolsKt["Tools.kt (Tool Definitions)"]
            mcpToolDSL["mcpTool DSL"]
        end
        
        subgraph Providers["Installation Providers"]
            ClaudeDesktopProvider["ClaudeDesktopProvider"]
            ManualProxyInstallerProvider["ManualProxyInstallerProvider"]
        end
        
        EmbeddedProxy["mcp-proxy-all.jar (Embedded Resource)"]
    end
    
    AIClients["AI Clients (Claude Desktop, etc.)"]
    StdioProxy["mcp-proxy-all.jar (Extracted Process)"]
    
    ExtensionBase -->|"initializes"| KtorServerManager
    ExtensionBase -->|"creates"| ConfigUi
    ExtensionBase -->|"loads"| McpConfig
    
    KtorServerManager -->|"hosts"| SSEEndpoint
    SSEEndpoint -->|"routes to"| ToolsKt
    ToolsKt -->|"calls"| MontoyaAPI
    
    ConfigUi -->|"manages"| McpConfig
    Providers -->|"extracts"| EmbeddedProxy
    
    AIClients -.->|"SSE (direct)"| SSEEndpoint
    AIClients -->|"spawns"| StdioProxy
    StdioProxy -->|"SSE Tunnel"| SSEEndpoint
```

**Key Components:**

- **`ExtensionBase`**: The extension entry point defined in [BappManifest.bmf:11](). Orchestrates initialization of all subsystems.
- **`KtorServerManager`**: Manages the Ktor/Netty HTTP server that hosts the MCP SSE endpoint on `http://127.0.0.1:9876` by default [README.md:68]().
- **`McpConfig`**: Handles persistence of configuration settings (server state, host/port, permission flags) [README.md:64-68]().
- **`ConfigUi`**: Provides the "MCP" tab in Burp Suite's UI [README.md:65]().
- **`Tools.kt`**: Defines all MCP tools using the `mcpTool` DSL [README.md:137-144]().
- **Provider System**: Automates installation for AI clients, specifically `ClaudeDesktopProvider` [README.md:73-86]().
- **`mcp-proxy-all.jar`**: An embedded Stdio-to-SSE proxy server packaged inside the extension JAR [README.md:126-128]().

**Sources:** [README.md:1-20](), [BappManifest.bmf:11](), [BappDescription.html:30-38]()

## Component Interaction Flow

The following diagram illustrates how a typical MCP tool invocation flows through the system:

### Tool Invocation Sequence
```mermaid
sequenceDiagram
    participant AI as "AI Client"
    participant Proxy as "mcp-proxy-all.jar (Stdio Proxy)"
    participant Server as "KtorServerManager (SSE)"
    participant Tools as "Tools.kt (Tool Logic)"
    participant Montoya as "Montoya API (Burp)"
    participant Config as "McpConfig"
    
    AI->>Proxy: "Stdio JSON-RPC Request"
    Proxy->>Server: "HTTP POST /sse"
    
    Note over Server: "Security Check: Origin/Host validation"
    
    Server->>Config: "Check Permissions (e.g. enableConfigEditing)"
    Config-->>Server: "Allowed/Denied"
    
    alt "Authorized"
        Server->>Tools: "Execute Tool Function"
        Tools->>Montoya: "Burp API Call (e.g. http().sendRequest())"
        Montoya-->>Tools: "Result Data"
        Tools-->>Server: "JSON Result"
        Server-->>Proxy: "SSE Event"
        Proxy-->>AI: "Stdio JSON-RPC Response"
    end
```

**Flow Breakdown:**

1. **Request Reception**: AI client sends MCP request via Stdio (proxied) or SSE [README.md:108-121]().
2. **Security Validation**: `KtorServerManager` validates request headers and source to prevent unauthorized access [BappDescription.html:27]().
3. **Permission Check**: The server consults `McpConfig` (e.g., for `Enable tools that can edit your config`) [README.md:67]().
4. **Tool Execution**: Authorized tool handlers in `Tools.kt` are invoked with parameters derived from the LLM [README.md:137-142]().
5. **Burp API Call**: The tool interacts with Burp via the Montoya API.
6. **Response**: Results are serialized and returned to the client.

**Sources:** [README.md:64-68](), [README.md:135-144](), [BappDescription.html:17-28]()

## Extension Capabilities

The extension exposes Burp Suite functionality through MCP tools organized into several categories:

### HTTP Request Tools
- Send HTTP/1.1 and HTTP/2 requests directly from AI clients [BappDescription.html:19]().
- Create Repeater tabs and send requests to Intruder [BappDescription.html:22]().

### Utility Tools
- URL and Base64 encoding/decoding [BappDescription.html:25]().
- Random string generation [BappDescription.html:25]().

### Configuration and Control
- Export and modify project/user configuration via JSON [BappDescription.html:23]().
- Control proxy intercept and task execution engine [BappDescription.html:24]().

### History and Data Access
- Access and filter proxy history (HTTP and WebSocket) with regex support [BappDescription.html:20]().
- Generate and poll Burp Collaborator payloads (Professional only) [BappDescription.html:21]().
- Access scanner issues [BappDescription.html:24]().

### Editor Manipulation
- Control message editor contents [BappDescription.html:24]().

**Sources:** [BappDescription.html:17-28](), [README.md:9-14]()

## Deployment Model

The Burp MCP Server uses a single-JAR deployment model that simplifies distribution and installation:

### Build and Distribution Flow
```mermaid
graph LR
    subgraph BuildEnv ["Build Environment"]
        Source["Kotlin Source"]
        Gradle["./gradlew embedProxyJar"]
    end
    
    subgraph Artifact ["Final JAR (burp-mcp-all.jar)"]
        Classes["Extension Classes"]
        Resources["mcp-proxy-all.jar (Embedded)"]
    end
    
    subgraph Runtime ["Burp Suite Runtime"]
        Load["Extensions -> Add"]
        MCP_Tab["MCP Tab UI"]
        SSE_Srv["SSE Server (:9876)"]
    end
    
    Source --> Gradle
    Gradle --> Artifact
    Artifact --> Load
    Load --> MCP_Tab
    Load --> SSE_Srv
```

**Deployment Characteristics:**

- **Single File Distribution**: The entire extension is packaged into `burp-mcp-all.jar` [BappManifest.bmf:11]().
- **Embedded Proxy**: The `mcp-proxy-all.jar` is embedded as a resource via the `embedProxyJar` task [BappManifest.bmf:12](), [README.md:45]().
- **Zero Configuration Start**: Once loaded, the server can be enabled via a simple checkbox in the UI [README.md:66]().

**Sources:** [BappManifest.bmf:11-12](), [README.md:31-48](), [README.md:126-129]()

## Security and Access Control

The extension implements security layers to protect Burp Suite:

| Security Layer | Purpose |
|---------------|---------|
| **Host/Port Config** | Restrict server to specific interfaces (default `127.0.0.1`) [README.md:68](). |
| **Permission Flags** | Gated access for sensitive tools like config editing [README.md:67](). |
| **Target Approval** | Configurable system for HTTP requests and history access [BappDescription.html:27](). |
| **Origin Validation** | Protection against browser-based attacks and DNS rebinding [BappDescription.html:27](). |

**Sources:** [README.md:64-68](), [BappDescription.html:27-28]()

## Extension Lifecycle

The extension follows a standard lifecycle from load to unload:

1. **Loading**: Burp Suite loads `burp-mcp-all.jar` as specified in the entry point [BappManifest.bmf:11]().
2. **Initialization**: The extension initializes the UI and server components.
3. **Runtime**: The user enables the MCP server via the UI [README.md:66](). The server listens for SSE connections or Stdio proxy traffic.
4. **Tool Interaction**: AI clients call tools defined in `Tools.kt` [README.md:137]().
5. **Unloading**: When the extension is removed, the server shuts down gracefully.

**Sources:** [README.md:50-60](), [README.md:135-144]()

## Getting Started

To begin using the Burp MCP Server extension:

1. **Build**: Run `./gradlew embedProxyJar` to generate the JAR [README.md:45]().
2. **Load**: Add `build/libs/burp-mcp-all.jar` to Burp Suite's Extensions tab [README.md:50-58]().
3. **Configure**: Enable the server in the "MCP" tab and configure your AI client (e.g., Claude Desktop) [README.md:64-81]().

For detailed installation steps, see [Installation and Setup](#3). For client-specific configuration, see [Integration with AI Clients](#6).

**Sources:** [README.md:31-60](), [README.md:70-86]()

---

