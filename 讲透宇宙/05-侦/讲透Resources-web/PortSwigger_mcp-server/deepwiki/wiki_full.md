# Page: Burp MCP Server Overview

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

# Page: Model Context Protocol (MCP)

# Model Context Protocol (MCP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BappDescription.html](BappDescription.html)
- [BappManifest.bmf](BappManifest.bmf)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical overview of the Model Context Protocol (MCP) as implemented in the Burp MCP Server. It explains what MCP is, how it works, and how it enables AI-powered tools to communicate with and control Burp Suite's security testing capabilities.

The Burp MCP Server acts as a bridge, exposing Burp Suite's internal APIs to AI clients through a standardized interface. This allows Large Language Models (LLMs) to perform tasks such as analyzing traffic, sending requests, and managing project configurations.

Sources: [README.md:3-7](), [BappDescription.html:1-5]()

## What is the Model Context Protocol?

The Model Context Protocol (MCP) is an open standard designed to enable AI systems to interact with external tools and data sources safely and effectively. In this implementation, Burp Suite acts as the **MCP Server**, and the AI (e.g., Claude Desktop) acts as the **MCP Client**.

### Conceptual Architecture

The following diagram bridges the "Natural Language Space" of the AI user to the "Code Entity Space" of the Burp extension.

```mermaid
graph TD
    subgraph "Natural Language Space (AI Client)"
        User["User Prompt"]
        AI["AI Model (LLM)"]
        Client["MCP Client (Claude Desktop)"]
    end
    
    subgraph "Code Entity Space (Burp Extension)"
        Proxy["mcp-proxy-all.jar (Stdio Proxy)"]
        Server["Ktor MCP Server (SSE)"]
        Registry["mcpTool DSL Registry"]
        Tools["Tools.kt Functions"]
        Montoya["Montoya API"]
    end
    
    User -->|"Asks to scan site"| AI
    AI -->|"Selects Tool"| Client
    Client -->|"JSON-RPC over Stdio"| Proxy
    Proxy -->|"HTTP/SSE"| Server
    Server -->|"Lookup"| Registry
    Registry -->|"Invoke"| Tools
    Tools -->|"Call"| Montoya
```

Sources: [README.md:75-80](), [README.md:123-133](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:22-30]()

## Protocol Implementation

The Burp MCP Server implements the protocol using a Kotlin-based DSL to define tools. These tools are then exposed via a Ktor server that supports Server-Sent Events (SSE).

### Tool Definition and Registration

Tools are defined in `Tools.kt` using the `mcpTool` and `mcpPaginatedTool` functions. Each tool is associated with a serializable data class that defines its parameters, which the LLM uses to generate the correct JSON-RPC call.

```mermaid
classDiagram
    class ToolsKt {
        +registerTools(MontoyaApi api)
        +mcpTool~T~(name, description, block)
        +mcpPaginatedTool~T~(name, description, block)
    }
    
    class ToolParameters {
        <<interface>>
    }
    
    class Http1RequestParams {
        +String content
        +String targetHostname
        +int targetPort
        +boolean usesHttps
    }
    
    class Paginated {
        <<interface>>
        +int count
        +int offset
    }

    ToolsKt ..> ToolParameters : uses for schema
    Http1RequestParams --|> ToolParameters
    Paginated --|> ToolParameters
```

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:11-20](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:134-140](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:254-261]()

## Communication Flow

The extension supports two primary connection modes to accommodate different AI client requirements:

1.  **SSE (Server-Sent Events):** The native connection mode for the Burp MCP Server. The server listens (by default) on `http://127.0.0.1:9876`.
2.  **Stdio Proxy:** Since some clients (like Claude Desktop) only support Stdio-based MCP servers, the project includes a standalone proxy (`mcp-proxy-all.jar`). This proxy translates Stdio communication into SSE requests for the Burp extension.

### Data Flow: Stdio Proxy to Burp

```mermaid
sequenceDiagram
    participant Claude as "Claude Desktop"
    participant Proxy as "mcp-proxy-all.jar"
    participant Burp as "Burp MCP Server (SSE)"
    participant API as "Montoya API"
    
    Claude->>Proxy: JSON-RPC (Stdio) "call_tool: send_http1_request"
    Proxy->>Burp: HTTP POST /sse?topic=call_tool
    Burp->>API: api.http().sendRequest(...)
    API-->>Burp: HttpResponse
    Burp-->>Proxy: SSE Event (Result)
    Proxy-->>Claude: JSON-RPC Response (Stdio)
```

Sources: [README.md:75-80](), [README.md:123-133](), [BappDescription.html:34-36]()

## Tool Categories and Capabilities

The implementation categorizes tools to provide a comprehensive interface for the AI.

| Category | Key Code Entities / Tools | Description |
| :--- | :--- | :--- |
| **HTTP** | `send_http1_request`, `send_http2_request` | Direct interaction with target servers via Burp's stack. |
| **UI** | `create_repeater_tab`, `send_to_intruder` | Manipulates the Burp Suite interface for manual follow-up. |
| **History** | `get_proxy_http_history`, `get_scanner_issues` | Accesses historical data; uses `Paginated` interface. |
| **Config** | `set_project_options`, `get_user_options` | Reads or modifies Burp's JSON configuration. |
| **Editor** | `get_active_editor_content`, `set_active_editor_content` | Interacts with the currently focused message editor. |

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:22-229](), [BappDescription.html:17-28]()

## Paginated Response Handling

For data-heavy tools like proxy history, the server implements a `Paginated` interface. This ensures that the AI client does not get overwhelmed by massive HTTP history logs in a single response, which could exceed token limits.

```mermaid
graph LR
    subgraph "Pagination Logic"
        Params["Paginated Params<br>(count, offset)"]
        Filter["History Filter"]
        Slice["List.subList()"]
    end
    
    subgraph "Tools.kt"
        History["get_proxy_http_history"]
        WS["get_proxy_websocket_history"]
    end
    
    History --> Params
    WS --> Params
    Params --> Filter
    Filter --> Slice
    Slice -->|"JSON Array"| Result["MCP Tool Result"]
```

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:134-145](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:322-335]()

## Security and Permissions

The protocol implementation includes safeguards to prevent unauthorized or accidental actions by the AI:

*   **Target Approval:** A system to restrict which hostnames the AI is allowed to interact with or view history for.
*   **Config Editing Toggle:** A specific permission in the extension UI (`Enable tools that can edit your config`) must be enabled for tools like `set_project_options` to function.
*   **Host/Port Binding:** The server defaults to `127.0.0.1` to prevent external exposure of the MCP interface.

Sources: [README.md:65-68](), [BappDescription.html:27-33]()

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [build.gradle.kts](build.gradle.kts)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)

</details>



This document specifies the platform, runtime, and build requirements for the Burp MCP Server extension. It covers both end-user requirements for loading the extension in Burp Suite and developer requirements for building from source.

For information about installing and configuring the extension after meeting these requirements, see [3. Installation and Setup](). For building the extension from source, see [7.2. Building from Source]().

---

## Runtime Requirements

The Burp MCP Server extension has minimal runtime requirements as it is distributed as a self-contained JAR file with all dependencies bundled.

### Burp Suite Platform

| Requirement | Minimum Version | Source |
|-------------|----------------|--------|
| Burp Suite Platform | 2025.10 or higher | [gradle/libs.versions.toml:9]() |
| Supported Editions | Professional, Community | General Montoya API Support |
| Montoya API | 2025.10 | [gradle/libs.versions.toml:9]() |

The extension uses the Burp Montoya API, which is provided by Burp Suite at runtime. The `compileOnly` dependency ensures the extension is built against the API but does not bundle it, as Burp provides the implementation.

**Sources**: [build.gradle.kts:44](), [gradle/libs.versions.toml:9]()

### Java Runtime Environment

| Requirement | Version | Notes |
|-------------|---------|-------|
| JVM | 21 or higher | Bundled with Burp Suite |
| Target Bytecode | JVM 21 | [build.gradle.kts:70]() |

The extension targets JVM 21 bytecode. Since Burp Suite includes its own JVM, no separate Java installation is required for end users. The build toolchain is explicitly configured to use Java 21.

**Sources**: [build.gradle.kts:56-60](), [build.gradle.kts:70](), [.github/workflows/ci.yml:25-28]()

### Operating System Support

The extension supports all platforms where Burp Suite runs:

- **Windows**: Windows 10 or higher
- **macOS**: macOS 11 or higher  
- **Linux**: Any distribution with GUI support

Platform-specific functionality (such as Claude Desktop configuration) includes OS detection and path resolution for Windows, macOS, and Linux environments.

**Sources**: [build.gradle.kts:70](), [.github/workflows/ci.yml:19]()

### Network Requirements

| Requirement | Default Value | Configurable |
|-------------|---------------|--------------|
| Local HTTP Port | 9876 | Yes |
| Bind Address | 127.0.0.1 | Yes |
| Protocol | HTTP/1.1 with SSE | Fixed |

The extension binds to a local port to provide the Model Context Protocol (MCP) server via Server-Sent Events (SSE).

**Sources**: [gradle/libs.versions.toml:24]()

---

## Bundled Dependencies

The `burp-mcp-all.jar` (generated via the `shadowJar` task) includes all runtime dependencies. No external libraries need to be installed.

### Dependency Composition

The following diagram illustrates how various libraries and the nested proxy JAR are bundled into the final extension artifact.

**Diagram: Dependency Packaging and Runtime Interaction**
```mermaid
graph TB
    subgraph "burp-mcp-all.jar (Shadow JAR)"
        ExtensionCode["Extension Classes<br/>(net.portswigger.mcp.*)"]
        
        subgraph "Embedded Dependencies"
            KotlinStdlib["kotlin-stdlib<br/>Kotlin 2.2.21"]
            KtorServer["ktor-server-core<br/>ktor-server-netty<br/>ktor-server-sse<br/>ktor-server-cors<br/>Version 3.3.1"]
            McpSdk["mcp-kotlin-sdk<br/>Version 0.7.4"]
            Serialization["kotlinx-serialization-json<br/>Version 1.9.0"]
            ProxyJar["mcp-proxy-all.jar<br/>(Nested Resource)"]
        end
        
        ExtensionCode --> KotlinStdlib
        ExtensionCode --> KtorServer
        ExtensionCode --> McpSdk
        ExtensionCode --> Serialization
        ExtensionCode --> ProxyJar
    end
    
    subgraph "Burp Suite Runtime"
        MontoyaAPI["Burp Montoya API 2025.10<br/>(Provided by Burp)"]
        BurpJVM["JVM 21+<br/>(Bundled with Burp)"]
    end
    
    ExtensionCode -.->|"compileOnly"| MontoyaAPI
    burp-mcp-all.jar -->|"Runs on"| BurpJVM
```

**Dependency Resolution Strategy**:
- **Implementation dependencies**: Bundled via `shadowJar` task [build.gradle.kts:98-129]()
- **compileOnly dependencies**: Montoya API provided by Burp Suite [build.gradle.kts:44]()
- **Embedded artifacts**: `mcp-proxy-all.jar` is manually embedded into the final JAR via a custom task [build.gradle.kts:3-30]().

**Sources**: [build.gradle.kts:3-30](), [build.gradle.kts:43-54](), [gradle/libs.versions.toml:1-10]()

---

## Development Requirements

Developers building the extension from source must meet additional requirements.

### Build Toolchain

| Tool | Version | Purpose |
|------|---------|---------|
| Gradle | 9.2.0 | Build automation [build.gradle.kts:150]() |
| JDK | 21 | Compilation toolchain [build.gradle.kts:58]() |
| Kotlin Compiler | 2.2.21 | Kotlin compilation [gradle/libs.versions.toml:3]() |

The Gradle wrapper is included in the repository, so only a JDK 21 installation is required.

**Sources**: [build.gradle.kts:149-152](), [build.gradle.kts:56-60](), [gradle/libs.versions.toml:3]()

### Pre-built Artifacts Required

| Artifact | Location | Purpose |
|----------|----------|---------|
| `mcp-proxy-all.jar` | `libs/` directory | Stdio-to-SSE proxy server |

The build process includes a specialized task `EmbedProxyJarTask` [build.gradle.kts:3-30]() which requires a pre-built `mcp-proxy-all.jar` file to be present in the `libs/` directory [build.gradle.kts:16-17](). This JAR is embedded into the shadow JAR using the `jar uf` command [build.gradle.kts:25]().

If the proxy JAR is missing, the build will fail during the `embedProxyJar` task [build.gradle.kts:19-21]().

**Sources**: [build.gradle.kts:3-30](), [build.gradle.kts:131-137]()

### Compilation and Test Dependencies

**Diagram: Build-time Dependency Graph**
```mermaid
graph LR
    subgraph "Source Code"
        ExtSrc["src/main/kotlin/<br/>ExtensionBase.kt"]
        TestSrc["src/test/kotlin/<br/>Integration Tests"]
    end
    
    subgraph "Compile Dependencies (Implementation)"
        KotlinStd["kotlin-stdlib"]
        KtorBundle["ktor-server-core<br/>ktor-server-netty<br/>ktor-server-sse"]
        McpSDK["mcp-kotlin-sdk"]
        SerJSON["kotlinx-serialization-json"]
    end
    
    subgraph "Test Dependencies"
        MockK["mockk"]
        KtorTest["ktor-server-test-host"]
        JUnit["JUnit Platform"]
    end
    
    subgraph "Plugins"
        KotlinPlugin["kotlin-jvm"]
        SerPlugin["kotlin-serialization"]
        KtorPlugin["ktor-plugin"]
    end
    
    ExtSrc --> KotlinStd
    ExtSrc --> KtorBundle
    ExtSrc --> McpSDK
    ExtSrc --> SerJSON
    
    TestSrc --> MockK
    TestSrc --> KtorTest
    TestSrc --> JUnit
    
    ExtSrc --> KotlinPlugin
    ExtSrc --> SerPlugin
    ExtSrc --> KtorPlugin
```

**Dependency Declarations**:
- `compileOnly`: Burp Montoya API [build.gradle.kts:44]()
- `implementation`: Core Ktor and MCP SDK libraries [build.gradle.kts:46-49]()
- `testImplementation`: Mocking and testing frameworks [build.gradle.kts:51-54]()

**Sources**: [build.gradle.kts:43-54](), [gradle/libs.versions.toml:39-57]()

---

## Kotlin Language Configuration

The extension uses modern Kotlin language features with strict compiler settings.

| Configuration | Value | Source |
|---------------|-------|--------|
| Kotlin API Version | 2.2 | [build.gradle.kts:68]() |
| Kotlin Language Version | 2.2 | [build.gradle.kts:69]() |
| JVM Target | JVM 21 | [build.gradle.kts:70]() |
| Compiler Args | `-Xjsr305=strict` | [build.gradle.kts:72]() |

**Strict Null Safety**: The `-Xjsr305=strict` compiler argument enforces strict interpretation of JSR-305 annotations, providing enhanced null safety when interacting with the Java-based Montoya API.

**Sources**: [build.gradle.kts:62-75]()

---

## Version Matrix

The following table shows the complete dependency version matrix:

| Dependency | Version | Scope | Source |
|------------|---------|-------|--------|
| Burp Montoya API | 2025.10 | Runtime (Provided) | [gradle/libs.versions.toml:9]() |
| JVM Target | 21 | Runtime/Build | [build.gradle.kts:70]() |
| Gradle | 9.2.0 | Build | [build.gradle.kts:150]() |
| Kotlin | 2.2.21 | Build | [gradle/libs.versions.toml:3]() |
| Ktor | 3.3.1 | Runtime | [gradle/libs.versions.toml:4]() |
| MCP SDK | 0.7.4 | Runtime | [gradle/libs.versions.toml:8]() |
| Kotlinx Serialization | 1.9.0 | Runtime | [gradle/libs.versions.toml:7]() |

**Sources**: [gradle/libs.versions.toml:1-12](), [build.gradle.kts:150]()

---

## Extension Metadata

The extension JAR includes metadata in its manifest generated during the `shadowJar` task [build.gradle.kts:102-116]():

```
Implementation-Title: <Project Name>
Implementation-Version: <Project Version>
Implementation-Vendor: PortSwigger
Built-By: <System User>
Built-Date: <Timestamp>
Built-JDK: <Java Version and Vendor>
Created-By: Gradle 9.2.0
```

This metadata is essential for identifying the build provenance and versioning within Burp Suite's extension handler.

**Sources**: [build.gradle.kts:102-116]()

---

# Page: Architecture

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

# Page: Extension Lifecycle

# Extension Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt](src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt)
- [src/main/kotlin/net/portswigger/mcp/ServerManager.kt](src/main/kotlin/net/portswigger/mcp/ServerManager.kt)

</details>



This document describes how the Burp MCP Server extension loads, initializes its components, manages runtime state, and performs cleanup during shutdown. It covers the complete lifecycle from when Burp Suite loads the extension JAR until the extension is unloaded or Burp Suite exits.

For information about the server's runtime behavior and HTTP request handling, see [Server Architecture](#2.2). For details about configuration persistence, see [Configuration System](#2.3).

## Extension Loading

The extension lifecycle begins when Burp Suite loads the `burp-mcp-all.jar` artifact. Burp Suite scans the JAR for classes implementing the `burp.api.montoya.BurpExtension` interface. The extension entry point is the `ExtensionBase` class defined in [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:12-13]():

```kotlin
class ExtensionBase : BurpExtension
```

When Burp Suite discovers this implementation, it invokes the `initialize(api: MontoyaApi)` method [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:14](), passing a `MontoyaApi` instance that provides access to Burp Suite's functionality.

**Sources:** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:12-14]()

## Initialization Sequence

The initialization phase occurs synchronously within the `initialize()` method. Components are created in a specific order to satisfy dependencies.

```mermaid
sequenceDiagram
    participant Burp as "Burp Suite Platform"
    participant ExtBase as "ExtensionBase"
    participant McpConfig as "McpConfig"
    participant ProxyJarMgr as "ProxyJarManager"
    participant Providers as "Provider List"
    participant ConfigUi as "ConfigUi"
    participant ServerMgr as "KtorServerManager"
    
    Burp->>ExtBase: "initialize(MontoyaApi)"
    ExtBase->>ExtBase: "setName('Burp MCP Server')"
    
    ExtBase->>McpConfig: "new McpConfig(persistence, logging)"
    Note over McpConfig: "Reads saved config from<br/>extensionData()"
    McpConfig-->>ExtBase: "config instance"
    
    ExtBase->>ServerMgr: "new KtorServerManager(api)"
    ServerMgr-->>ExtBase: "serverManager instance"
    
    ExtBase->>ProxyJarMgr: "new ProxyJarManager(logging)"
    ProxyJarMgr-->>ExtBase: "proxyJarManager instance"
    
    ExtBase->>Providers: "create ClaudeDesktopProvider"
    ExtBase->>Providers: "create ManualProxyInstallerProvider"
    Providers-->>ExtBase: "provider list"
    
    ExtBase->>ConfigUi: "new ConfigUi(config, providers)"
    ConfigUi-->>ExtBase: "configUi instance"
    
    ExtBase->>ConfigUi: "onEnabledToggled { lambda }"
    Note over ConfigUi: "Registers callback for<br/>server start/stop"
    
    ExtBase->>Burp: "registerSuiteTab('MCP', component)"
    Note over Burp: "MCP tab appears in UI"
    
    ExtBase->>Burp: "registerUnloadingHandler { lambda }"
    Note over Burp: "Cleanup registered for<br/>extension unload"
    
    alt "config.enabled == true"
        ExtBase->>ServerMgr: "start(config) { state callback }"
        ServerMgr-->>ConfigUi: "updateServerState(state)"
    end
    
    ExtBase-->>Burp: "initialization complete"
```

**Initialization Steps:**

1. **Extension Naming** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:15](): Sets the display name to "Burp MCP Server" in Burp's Extensions tab.
2. **Configuration Load** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:17](): Creates `McpConfig` instance, which reads persisted settings from `api.persistence().extensionData()`.
3. **Server Manager** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:18](): Instantiates `KtorServerManager` (implementing `ServerManager` [src/main/kotlin/net/portswigger/mcp/ServerManager.kt:13]()) for lifecycle management.
4. **Proxy JAR Manager** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:20](): Creates `ProxyJarManager` to handle embedded proxy artifact extraction.
5. **Provider Creation** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:23-26](): Builds list of installation providers (`ClaudeDesktopProvider`, `ManualProxyInstallerProvider`).
6. **UI Construction** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:22-27](): Creates `ConfigUi` with config and provider list.
7. **Event Registration** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:29-41](): Registers `onEnabledToggled` callback to handle server start/stop requests from UI.
8. **Tab Registration** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:43](): Registers "MCP" tab in Burp's UI with `configUi.component`.
9. **Unload Handler** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:45-49](): Registers cleanup handler for graceful shutdown.
10. **Conditional Start** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:51-55](): If `config.enabled` is `true`, starts the server automatically.

**Sources:** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:14-56](), [src/main/kotlin/net/portswigger/mcp/ServerManager.kt:13]()

## Component Dependency Graph

The initialization order ensures that each component receives its required dependencies:

```mermaid
graph TD
    MontoyaApi["MontoyaApi<br/>(from Burp)"]
    
    Persistence["api.persistence()<br/>.extensionData()"]
    Logging["api.logging()"]
    UserInterface["api.userInterface()"]
    Extension["api.extension()"]
    
    McpConfig["McpConfig"]
    ServerMgr["KtorServerManager"]
    ProxyJarMgr["ProxyJarManager"]
    
    ClaudeProvider["ClaudeDesktopProvider"]
    ManualProvider["ManualProxyInstallerProvider"]
    
    ConfigUi["ConfigUi"]
    
    MontoyaApi --> Persistence
    MontoyaApi --> Logging
    MontoyaApi --> UserInterface
    MontoyaApi --> Extension
    
    Persistence --> McpConfig
    Logging --> McpConfig
    
    MontoyaApi --> ServerMgr
    
    Logging --> ProxyJarMgr
    
    Logging --> ClaudeProvider
    ProxyJarMgr --> ClaudeProvider
    
    Logging --> ManualProvider
    ProxyJarMgr --> ManualProvider
    
    McpConfig --> ConfigUi
    ClaudeProvider --> ConfigUi
    ManualProvider --> ConfigUi
    
    ConfigUi -.->|"triggers via callback"| ServerMgr
    
    Extension -.->|"registers"| ConfigUi
    UserInterface -.->|"displays"| ConfigUi
```

**Dependency Rules:**

- `McpConfig` [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:17]() requires `Persistence` and `Logging` from `MontoyaApi`.
- `ProxyJarManager` [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:20]() requires `Logging` for extraction operations.
- Providers [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:24-25]() require both `Logging` and `ProxyJarManager`.
- `ConfigUi` [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:22]() requires `McpConfig` and the list of providers.
- `ExtensionBase` acts as the composition root, wiring all dependencies.

**Sources:** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:14-27]()

## Runtime State Management

After initialization, the extension operates in one of several states defined in `ServerState` [src/main/kotlin/net/portswigger/mcp/ServerManager.kt:5-11](). State transitions are triggered by user actions in the `ConfigUi` or by server lifecycle events.

```mermaid
stateDiagram-v2
    [*] --> Initialized: "initialize() completes"
    
    Initialized --> ServerStopped: "config.enabled == false"
    Initialized --> ServerStarting: "config.enabled == true"
    
    state ServerStarting {
        [*] --> CreatingServer: "KtorServerManager.start()"
        CreatingServer --> BindingPort: "Ktor application configured"
        BindingPort --> [*]: "Port bind success"
    }
    
    ServerStarting --> ServerRunning: "start() succeeds"
    ServerStarting --> ServerError: "start() throws exception"
    
    ServerStopped --> ServerStarting: "User toggles enabled=true<br/>in ConfigUi"
    
    state ServerRunning {
        [*] --> Listening: "SSE endpoint active"
        Listening --> ProcessingRequest: "Client connects / sends request"
        ProcessingRequest --> Listening: "Response sent"
    }
    
    ServerRunning --> ServerStopping: "User toggles enabled=false<br/>in ConfigUi"
    
    state ServerStopping {
        [*] --> DisconnectingClients: "Graceful shutdown initiated"
        DisconnectingClients --> ReleasingPort: "Clients disconnected"
        ReleasingPort --> [*]: "Port released"
    }
    
    ServerStopping --> ServerStopped: "stop() completes"
    
    ServerError --> ServerStopped: "Error logged, state reset"
    
    ServerRunning --> Cleanup: "Extension unload triggered"
    ServerStopped --> Cleanup: "Extension unload triggered"
    ServerError --> Cleanup: "Extension unload triggered"
    
    state Cleanup {
        [*] --> ShutdownServer: "serverManager.shutdown()"
        ShutdownServer --> CleanupUI: "configUi.cleanup()"
        CleanupUI --> CleanupConfig: "config.cleanup()"
        CleanupConfig --> [*]
    }
    
    Cleanup --> [*]: "Extension fully unloaded"
```

**State Descriptions [src/main/kotlin/net/portswigger/mcp/ServerManager.kt:5-11]():**

| State | Class Name | Description |
|-------|------------|-------------|
| `Starting` | `ServerState.Starting` | Server is initializing and binding to the network port |
| `Running` | `ServerState.Running` | Server is active and accepting MCP client connections |
| `Stopping` | `ServerState.Stopping` | Server is disconnecting clients and releasing resources |
| `Stopped` | `ServerState.Stopped` | Server is completely shut down |
| `Failed` | `ServerState.Failed` | Server encountered an exception during startup or runtime |

**Sources:** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:29-55](), [src/main/kotlin/net/portswigger/mcp/ServerManager.kt:5-11]()

## Server Lifecycle Control

User interactions with the `ConfigUi` trigger state transitions through the registered `onEnabledToggled` callback [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:29-41]():

```mermaid
sequenceDiagram
    participant User as "User"
    participant ConfigUi as "ConfigUi"
    participant Callback as "onEnabledToggled<br/>Lambda"
    participant ServerMgr as "KtorServerManager"
    participant Config as "McpConfig"
    
    User->>ConfigUi: "Toggles 'Enabled' checkbox"
    ConfigUi->>Callback: "invoke(enabled)"
    
    Callback->>ConfigUi: "getConfig()"
    Note over ConfigUi: "Reads current UI values<br/>into McpConfig"
    ConfigUi->>Config: "Updates enabled, host, port,<br/>permissions"
    
    alt "enabled == true"
        Callback->>ServerMgr: "start(config) { stateCallback }"
        ServerMgr->>ServerMgr: "Create Ktor server"
        ServerMgr->>ServerMgr: "Bind to configured port"
        ServerMgr-->>Callback: "State updates via callback"
        Callback->>ConfigUi: "updateServerState(state)"
        ConfigUi-->>User: "Display 'Server Running' status"
    else "enabled == false"
        Callback->>ServerMgr: "stop() { stateCallback }"
        ServerMgr->>ServerMgr: "Disconnect clients"
        ServerMgr->>ServerMgr: "Release port"
        ServerMgr-->>Callback: "State updates via callback"
        Callback->>ConfigUi: "updateServerState(state)"
        ConfigUi-->>User: "Display 'Server Stopped' status"
    end
```

The control logic performs the following:

1. **Retrieve Configuration** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:30](): Calls `configUi.getConfig()` to read current values from UI fields.
2. **Conditional Start** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:32-35](): If `enabled` is `true`, calls `serverManager.start(config)` [src/main/kotlin/net/portswigger/mcp/ServerManager.kt:14]().
3. **Conditional Stop** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:36-40](): If `enabled` is `false`, calls `serverManager.stop()` [src/main/kotlin/net/portswigger/mcp/ServerManager.kt:15]().
4. **State Updates**: The state callback invokes `configUi.updateServerState(state)` to reflect status in the UI.

**Sources:** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:29-41](), [src/main/kotlin/net/portswigger/mcp/ServerManager.kt:14-15]()

## Cleanup and Shutdown

When the extension is unloaded, the registered unloading handler executes to ensure proper resource release [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:45-49]():

```mermaid
sequenceDiagram
    participant Burp as "Burp Suite Platform"
    participant Handler as "Unloading Handler<br/>Lambda"
    participant ServerMgr as "KtorServerManager"
    participant ConfigUi as "ConfigUi"
    participant Config as "McpConfig"
    
    Burp->>Handler: "Extension unload triggered"
    
    Handler->>ServerMgr: "shutdown()"
    Note over ServerMgr: "Force stop server if running<br/>Release all network resources"
    ServerMgr-->>Handler: "Shutdown complete"
    
    Handler->>ConfigUi: "cleanup()"
    Note over ConfigUi: "Dispose UI components<br/>Remove listeners"
    ConfigUi-->>Handler: "Cleanup complete"
    
    Handler->>Config: "cleanup()"
    Note over Config: "Final persistence flush<br/>Release resources"
    Config-->>Handler: "Cleanup complete"
    
    Handler-->>Burp: "Extension fully unloaded"
```

The cleanup sequence guarantees that:
- **Server Shutdown** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:46](): `serverManager.shutdown()` [src/main/kotlin/net/portswigger/mcp/ServerManager.kt:16]() stops the Ktor server and releases the bound network port.
- **UI Cleanup** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:47](): `configUi.cleanup()` disposes Swing components.
- **Configuration Cleanup** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:48](): `config.cleanup()` performs final persistence operations.

**Sources:** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:45-49](), [src/main/kotlin/net/portswigger/mcp/ServerManager.kt:16]()

## State Persistence Across Restarts

The `McpConfig` instance maintains state across Burp Suite restarts. When the extension initializes, it evaluates the persisted `enabled` flag to determine if it should auto-start [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:51-55]():

```kotlin
if (config.enabled) {
    serverManager.start(config) { state ->
        configUi.updateServerState(state)
    }
}
```

This design ensures that if a user enables the server and closes Burp Suite, the server will automatically start when Burp Suite launches again.

**Sources:** [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:17](), [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:51-55]()

---

# Page: Server Architecture

# Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt](src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt)
- [src/main/kotlin/net/portswigger/mcp/SwingDispatcher.kt](src/main/kotlin/net/portswigger/mcp/SwingDispatcher.kt)

</details>



The Burp MCP Server is built on a Ktor-based HTTP server that implements the Model Context Protocol (MCP) using Server-Sent Events (SSE) as the transport layer. The architecture uses an embedded Netty server for HTTP handling, a custom security interceptor pipeline for request validation, and integrates with the MCP Kotlin SDK to expose Burp Suite functionality to AI clients.

For information about how the server is initialized, see [Extension Lifecycle](#2.1). For configuration details, see [Configuration System](#2.3). For security implementation, see [Security Model](#2.4).

## Technology Stack

The server architecture consists of the following layers:

| Layer | Technology | Purpose |
|-------|-----------|---------|
| HTTP Server | Ktor 3.0.1 on Netty | Embedded HTTP server for handling requests |
| Transport | Server-Sent Events (SSE) | Real-time communication with clients |
| Protocol | MCP Kotlin SDK | Model Context Protocol implementation |
| Security | Custom Ktor interceptor | DNS rebinding protection, header validation |
| Plugin System | Ktor CORS plugin | Cross-origin resource sharing configuration |

Sources: [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:4-15](), [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:44-45]()

## Server Stack Overview

The `KtorServerManager` class implements the `ServerManager` interface and orchestrates the complete HTTP server lifecycle. The server is created using Ktor's `embeddedServer` function with Netty as the underlying engine.

```mermaid
graph TB
    subgraph "Client Layer"
        AIClient["AI Client<br/>(Claude, etc)"]
        StdioProxy["mcp-proxy-all.jar<br/>Stdio → SSE"]
    end
    
    subgraph "Ktor Server (KtorServerManager)"
        NettyEngine["Netty Engine<br/>(io.ktor.server.netty.Netty)"]
        CORSPlugin["CORS Plugin<br/>(io.ktor.server.plugins.cors.routing.CORS)"]
        SecurityInterceptor["Security Interceptor<br/>(ApplicationCallPipeline.Call)"]
        MCPPlugin["MCP Plugin<br/>(io.modelcontextprotocol.kotlin.sdk.server.mcp)"]
        SSEEndpoint["SSE Endpoint<br/>/sse"]
    end
    
    subgraph "MCP SDK Layer"
        MCPServer["Server instance<br/>(io.modelcontextprotocol.kotlin.sdk.server.Server)"]
        ToolRegistry["Tool Registry<br/>(registerTools)"]
    end
    
    subgraph "Burp Suite"
        MontoyaAPI["burp.api.montoya.MontoyaApi"]
    end
    
    AIClient -->|"Direct SSE"| NettyEngine
    StdioProxy -->|"Translated SSE"| NettyEngine
    
    NettyEngine --> CORSPlugin
    CORSPlugin --> SecurityInterceptor
    SecurityInterceptor --> MCPPlugin
    MCPPlugin --> SSEEndpoint
    SSEEndpoint --> MCPServer
    MCPServer --> ToolRegistry
    ToolRegistry --> MontoyaAPI
```

Sources: [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:23-112](), [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:3-15]()

## HTTP Server Initialization

The server is initialized in the `start()` method, which creates an embedded Netty server configured with the host and port from `McpConfig`. The initialization occurs on a dedicated executor thread to avoid blocking the Burp Suite UI.

```mermaid
sequenceDiagram
    participant KSM as "KtorServerManager"
    participant Executor as "java.util.concurrent.ExecutorService"
    participant Netty as "Netty Engine"
    participant MCP as "io.modelcontextprotocol.kotlin.sdk.server.Server"
    participant Callback as "ServerState Callback"
    
    KSM->>Callback: "ServerState.Starting"
    KSM->>Executor: "submit { ... }"
    
    Executor->>Executor: "Stop existing server (server?.stop(1000, 5000))"
    Executor->>MCP: "Server(Implementation('burp-suite', '1.1.2'))"
    
    Executor->>Netty: "embeddedServer(Netty, port, host)"
    Netty->>Netty: "install(CORS)"
    Netty->>Netty: "intercept(ApplicationCallPipeline.Call)"
    Netty->>Netty: "mcp { mcpServer }"
    Netty->>MCP: "mcpServer.registerTools(api, config)"
    
    Executor->>Netty: "start(wait = false)"
    Netty-->>Executor: "Server started"
    
    Executor->>Callback: "ServerState.Running"
```

Sources: [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:28-112]()

## CORS Configuration

The CORS plugin restricts access to localhost and 127.0.0.1 only, preventing remote connections. This configuration is critical for security, as the server exposes sensitive Burp Suite functionality.

| Configuration | Value | Purpose |
|--------------|-------|---------|
| Allowed hosts | `localhost:${config.port}`, `127.0.0.1:${config.port}` | Restrict to local connections |
| Allowed methods | `HttpMethod.Get`, `HttpMethod.Post` | Support MCP protocol operations |
| Allowed headers | `ContentType`, `Accept`, `Last-Event-ID` | Support SSE reconnection |
| Allow credentials | `false` | Disable credential-based requests |
| Max age | 3600 seconds | Cache preflight responses |

Sources: [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:45-59]()

## Security Interceptor Pipeline

The security interceptor operates at the `ApplicationCallPipeline.Call` stage, validating every incoming request before it reaches the MCP protocol handler. This multi-layered approach implements defense-in-depth against various attack vectors.

### Request Validation Flow

```mermaid
flowchart TD
    Request["Incoming Request"] --> ExtractHeaders["Extract Headers<br/>(Origin, Host, Referer, User-Agent)"]
    
    ExtractHeaders --> CheckOrigin{"Origin header<br/>present?"}
    CheckOrigin -->|"Yes"| ValidateOrigin{"isValidOrigin()?"}
    CheckOrigin -->|"No"| CheckBrowser{"isBrowserRequest()?"}
    
    ValidateOrigin -->|"Invalid"| Block1["Log DNS rebinding attempt"]
    ValidateOrigin -->|"Valid"| CheckHost
    
    CheckBrowser -->|"Yes"| Block2["Log browser request without Origin"]
    CheckBrowser -->|"No"| CheckHost
    
    CheckHost{"isValidHost()?"}
    CheckHost -->|"Invalid"| Block3["Log DNS rebinding attempt"]
    CheckHost -->|"Valid"| CheckReferer
    
    CheckReferer{"Referer present<br/>and valid?"}
    CheckReferer -->|"Invalid"| Block4["Log suspicious referer"]
    CheckReferer -->|"Valid/None"| AddHeaders["Add Security Headers"]
    
    Block1 --> Forbidden["Return HttpStatusCode.Forbidden"]
    Block2 --> Forbidden
    Block3 --> Forbidden
    Block4 --> Forbidden
    
    AddHeaders --> SetXFrame["X-Frame-Options: DENY"]
    SetXFrame --> SetContentType["X-Content-Type-Options: nosniff"]
    SetContentType --> SetReferrer["Referrer-Policy: same-origin"]
    SetReferrer --> SetCSP["Content-Security-Policy: default-src 'none'"]
    
    SetCSP --> PassToMCP["mcp { mcpServer }"]
```

Sources: [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:61-93]()

### Validation Functions

The security interceptor uses several private validation functions to verify request authenticity:

| Function | Validates | Allowed Values | Purpose |
|----------|-----------|----------------|---------|
| `isValidOrigin()` | Origin header | `localhost`, `127.0.0.1` | Prevent DNS rebinding attacks |
| `isValidHost()` | Host header with port | `localhost`, `127.0.0.1` + port check | Verify expected host and port |
| `isValidReferer()` | Referer header | `localhost`, `127.0.0.1` | Block suspicious cross-site requests |
| `isBrowserRequest()` | User-Agent header | Checks for browser indicators | Block direct browser access |

Browser detection looks for common indicators: `mozilla/`, `chrome/`, `safari/`, `webkit/`, `gecko/`, `firefox/`, `edge/`, `opera/`, `browser`.

Sources: [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:138-194]()

### Security Headers

All responses include the following headers to provide additional protection:

```kotlin
// From KtorServerManager.kt:89-92
call.response.header("X-Frame-Options", "DENY")
call.response.header("X-Content-Type-Options", "nosniff")
call.response.header("Referrer-Policy", "same-origin")
call.response.header("Content-Security-Policy", "default-src 'none'")
```

Sources: [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:89-92]()

## MCP Protocol Integration

The server integrates with the MCP Kotlin SDK through Ktor's DSL-based plugin system. The `mcp { }` block configures the SSE endpoint and connects it to the `Server` instance from the MCP SDK.

The `Server` instance is configured with:
- `serverInfo`: Identifies the server as "burp-suite" version "1.1.2" [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:37]()
- `capabilities.tools.listChanged`: Set to `false`, indicating tools don't change during runtime [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:39]()

Sources: [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:36-42](), [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:95-97]()

## Server Lifecycle and State Management

The `KtorServerManager` implements lifecycle management through three main methods: `start()`, `stop()`, and `shutdown()`. All operations execute on a dedicated single-thread executor to prevent blocking the Burp Suite event thread.

### Lifecycle Methods

| Method | Implementation Detail | Purpose |
|--------|-----------------------|---------|
| `start(config, callback)` | Submits task to `executor`, creates `embeddedServer(Netty, ...)` | Initialize and start server |
| `stop(callback)` | Calls `server?.stop(1000, 5000)` on executor thread | Graceful shutdown of server |
| `shutdown()` | Immediate `server?.stop()`, then `executor.shutdown()` | Force shutdown on unload |

The `start()` method stops any existing server before creating a new one, ensuring clean state transitions when the server is restarted with new configuration.

Sources: [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:28-136]()

## Threading Model

The server uses a dedicated threading model to ensure responsive UI and reliable server operations:

- **Burp Suite Event Thread**: Handles UI interactions and receives state callbacks.
- **Server Executor Thread**: A `SingleThreadExecutor` created via `Executors.newSingleThreadExecutor()` [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:26](). This thread handles all server lifecycle operations (start/stop) to avoid blocking the UI.
- **Swing Dispatcher**: A custom `CoroutineDispatcher` defined in `SwingDispatcher.kt` that ensures code runs on the AWT EventQueue if necessary [src/main/kotlin/net/portswigger/mcp/SwingDispatcher.kt:8-16]().

On extension unload, the executor is shut down with a 10-second timeout via `executor.awaitTermination(10, TimeUnit.SECONDS)` [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:135]().

Sources: [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:26-31](), [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:130-136](), [src/main/kotlin/net/portswigger/mcp/SwingDispatcher.kt:8-16]()

## Tool Registration

Tools are registered on the MCP server instance during the `start()` method via the `registerTools()` extension function. This function is called after the server instance is created but before the Ktor engine starts.

```kotlin
// From KtorServerManager.kt:99
mcpServer.registerTools(api, config)
```

This ensures that all tools are available immediately when the server begins accepting client connections. For details on the tool registration system and available tools, see [Tool Registration System](#5.6).

Sources: [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:99]()

## Error Handling and Logging

The server implements error handling at the lifecycle level:

Exceptions during `start()` or `stop()` operations are caught and reported through the state callback:

```kotlin
// From KtorServerManager.kt:107-110
} catch (e: Exception) {
    api.logging().logToError(e)
    callback(ServerState.Failed(e))
}
```

Security check failures are logged with context about what was blocked (e.g., "Blocked DNS rebinding attack from origin: $origin") to Burp's output via `api.logging().logToOutput()`.

Sources: [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:68-86](), [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:107-110]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/mcp-proxy-all.jar](libs/mcp-proxy-all.jar)
- [src/main/kotlin/net/portswigger/mcp/config/ConfigValidation.kt](src/main/kotlin/net/portswigger/mcp/config/ConfigValidation.kt)
- [src/main/kotlin/net/portswigger/mcp/config/Design.kt](src/main/kotlin/net/portswigger/mcp/config/Design.kt)
- [src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt](src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt)

</details>



The Burp MCP Server Configuration System manages server settings, enables persistence across sessions, and facilitates granular permission control for AI client interactions. This page documents the configuration architecture, persistence mechanisms via `PersistedDelegate`, and the validation logic used to maintain system integrity.

## Overview

The Configuration System is built around a central model that bridges Burp Suite's persistent storage with the extension's operational state.

```mermaid
graph TD
    subgraph "Code Entity Space"
        McpConfig["class McpConfig"]
        PersistedDelegate["class PersistedDelegate"]
        ConfigValidation["object ConfigValidation"]
        Design["object Design"]
    end

    subgraph "Natural Language Space"
        Persistence["Burp PersistedObject"]
        UI["Configuration UI (Swing)"]
        Validation["Input Validation"]
        Theme["UI Design System"]
    end

    McpConfig -- "uses" --> PersistedDelegate
    PersistedDelegate -- "wraps" --> Persistence
    UI -- "calls" --> ConfigValidation
    UI -- "styled by" --> Design
    ConfigValidation -- "validates" --> Validation
    McpConfig -- "notifies" --> UI
    
    style McpConfig fill:white,stroke:black
    style PersistedDelegate fill:white,stroke:black
    style ConfigValidation fill:white,stroke:black
    style Design fill:white,stroke:black
```

Sources: [src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt:10-137](), [src/main/kotlin/net/portswigger/mcp/config/ConfigValidation.kt:3-23](), [src/main/kotlin/net/portswigger/mcp/config/Design.kt:14-175]()

## Configuration Model (McpConfig)

The `McpConfig` class [src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt:10]() encapsulates all settings. It uses a custom delegation pattern to automatically sync properties with Burp's `PersistedObject`.

### Key Configuration Properties

| Property | Type | Default | Description |
|:---|:---|:---|:---|
| `enabled` | Boolean | `true` | Global switch for the MCP server state. |
| `host` | String | `"127.0.0.1"` | The IP address the Ktor server binds to. |
| `port` | Int | `9876` | The TCP port for the SSE endpoint. |
| `configEditingTooling` | Boolean | `false` | Enables tools that can modify Burp settings. |
| `requireHttpRequestApproval` | Boolean | `true` | Forces manual user approval for HTTP requests. |
| `requireHistoryAccessApproval` | Boolean | `true` | Forces manual user approval for history access. |
| `alwaysAllowHttpHistory` | Boolean | `false` | Bypasses approval for HTTP history tools. |
| `alwaysAllowWebSocketHistory`| Boolean | `false` | Bypasses approval for WebSocket history tools. |

Sources: [src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt:12-37]()

### Persistence Mechanism

Persistence is implemented using `PersistedDelegate` [src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt:151-156](), which implements `ReadWriteProperty`. This allows properties to be defined using a clean DSL:

```kotlin
var host by storage.string("127.0.0.1")
```

The extension provides extension functions on `PersistedObject` to create these delegates for `boolean`, `string`, `int`, and `stringList` types [src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt:139-150]().

## Permission & Target Management

`McpConfig` manages a list of "Auto-Approve Targets". When a target (host) is in this list, the MCP server can execute requests to that host without prompting the user, provided the relevant permission flags are set.

- **Storage**: Targets are stored as a comma-separated string in `_autoApproveTargets` [src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt:39]().
- **Manipulation**: The class provides `addAutoApproveTarget` [src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt:52](), `removeAutoApproveTarget` [src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt:62](), and `getAutoApproveTargetsList` [src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt:72]() for structured access.

### Change Listeners
The configuration system supports a reactive model where other components (like the UI or the Server) can subscribe to changes:
- `addTargetsChangeListener` [src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt:84]()
- `addHistoryAccessChangeListener` [src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt:106]()

These use `WeakReference` to prevent memory leaks and `CopyOnWriteArrayList` for thread-safe listener management [src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt:40-41]().

## Configuration Validation

Validation logic is centralized in the `ConfigValidation` object [src/main/kotlin/net/portswigger/mcp/config/ConfigValidation.kt:3](). This ensures that server settings are network-compatible before they are applied.

```mermaid
sequenceDiagram
    participant UI as ConfigUi
    participant Validator as ConfigValidation
    participant Config as McpConfig

    UI->>Validator: validateServerConfig(host, portText)
    Note over Validator: Check regex ^[a-zA-Z0-9.-]+$
    Note over Validator: Check port range 1024-65535
    Validator-->>UI: return errorMessage or null
    
    alt is null
        UI->>Config: set host/port
    else has error
        UI->>UI: display error label
    end
```

Sources: [src/main/kotlin/net/portswigger/mcp/config/ConfigValidation.kt:5-22]()

## UI Design System (Design.kt)

The configuration interface is styled using a unified `Design` object [src/main/kotlin/net/portswigger/mcp/config/Design.kt:14](). This ensures the extension feels native to Burp Suite by pulling colors and fonts from the `UIManager`.

### Design Components
- **Colors**: Dynamically resolves Burp-specific keys like `Burp.primaryButtonBackground` and `Panel.background` [src/main/kotlin/net/portswigger/mcp/config/Design.kt:16-33]().
- **Typography**: Scales font sizes based on the user's Burp font settings [src/main/kotlin/net/portswigger/mcp/config/Design.kt:35-45]().
- **Spacing**: Provides a scaled spacing system (`SM`, `MD`, `LG`, `XL`) to maintain layout consistency across different DPI settings [src/main/kotlin/net/portswigger/mcp/config/Design.kt:47-55]().
- **Custom Components**: Includes factory methods for `createFilledButton`, `createOutlinedButton`, and `createToggleSwitch` [src/main/kotlin/net/portswigger/mcp/config/Design.kt:87-156]().

Sources: [src/main/kotlin/net/portswigger/mcp/config/Design.kt:14-175]()

---

# Page: Security Model

# Security Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt](src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt)
- [src/main/kotlin/net/portswigger/mcp/security/HistoryAccessSecurity.kt](src/main/kotlin/net/portswigger/mcp/security/HistoryAccessSecurity.kt)
- [src/main/kotlin/net/portswigger/mcp/security/HttpRequestSecurity.kt](src/main/kotlin/net/portswigger/mcp/security/HttpRequestSecurity.kt)
- [src/main/kotlin/net/portswigger/mcp/security/SecurityUtils.kt](src/main/kotlin/net/portswigger/mcp/security/SecurityUtils.kt)

</details>



This document describes the security architecture of the Burp MCP Server extension, including DNS rebinding protection, the permission system, request validation mechanisms, and security headers. The security model assumes local-only access and implements defense-in-depth through multiple validation layers and user-controlled approvals.

For information about the server architecture itself, see [2.2](). For details on configuration persistence, see [2.3](). For information about individual tool permissions, see [5]().

## Threat Model

The Burp MCP Server extension exposes powerful Burp Suite functionality through a local HTTP server. The primary security concerns are:

1.  **DNS Rebinding Attacks**: Malicious websites attempting to access the local MCP server.
2.  **Unauthorized Tool Access**: AI clients or malicious actors executing sensitive operations without permission.
3.  **Cross-Origin Requests**: Browsers making requests from untrusted origins.
4.  **Information Disclosure**: Unauthorized access to Burp's proxy history or scanner results.
5.  **Configuration Tampering**: Unauthorized modification of Burp Suite settings.

The security model addresses these threats through multiple layers of validation and user-controlled permissions.

### Threat Model Diagram

```mermaid
graph TB
    subgraph "Threat Sources"
        MaliciousWeb["Malicious Website<br/>DNS Rebinding Attack"]
        Browser["Browser Requests<br/>Cross-Origin"]
        UnauthorizedAI["Unauthorized AI Client<br/>Direct SSE Connection"]
    end
    
    subgraph "Attack Vectors"
        DNSRebind["DNS Rebinding<br/>Host: attacker.com:9876"]
        XOrigin["Cross-Origin Request<br/>Origin: https://evil.com"]
        NoPermission["Tool Execution<br/>Without Permission"]
        HistoryAccess["History Access<br/>Sensitive Data"]
    end
    
    subgraph "Security Controls"
        HeaderValidation["KtorServerManager.kt:61-87<br/>Header Validation"]
        BrowserDetection["KtorServerManager.kt:71-75<br/>Browser Request Filter"]
        PermissionSystem["HttpRequestSecurity.kt:107-120<br/>Permission Checks"]
        HistorySystem["HistoryAccessSecurity.kt:71-89<br/>History Permissions"]
        LocalOnly["KtorServerManager.kt:44<br/>Local Bind (127.0.0.1)"]
    end
    
    subgraph "Protected Resources"
        HTTPTools["HTTP Request Tools<br/>SendHttp1Request, SendHttp2Request"]
        HistoryData["Proxy History<br/>GetProxyHttpHistory"]
        ConfigTools["Configuration Tools<br/>SetProjectOptions"]
    end
    
    MaliciousWeb --> DNSRebind
    Browser --> XOrigin
    UnauthorizedAI --> NoPermission
    UnauthorizedAI --> HistoryAccess
    
    DNSRebind --> HeaderValidation
    XOrigin --> HeaderValidation
    XOrigin --> BrowserDetection
    
    HeaderValidation --> LocalOnly
    BrowserDetection --> LocalOnly
    
    NoPermission --> PermissionSystem
    HistoryAccess --> HistorySystem
    
    PermissionSystem --> HTTPTools
    HistorySystem --> HistoryData
    PermissionSystem --> ConfigTools
    
    LocalOnly -.->|"Protects"| HTTPTools
    LocalOnly -.->|"Protects"| HistoryData
    LocalOnly -.->|"Protects"| ConfigTools
```

**Sources**: [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:61-93](), [src/main/kotlin/net/portswigger/mcp/security/HttpRequestSecurity.kt:107-120](), [src/main/kotlin/net/portswigger/mcp/security/HistoryAccessSecurity.kt:71-89]()

## DNS Rebinding Protection

DNS rebinding is the primary attack vector for accessing local servers from malicious websites. The extension implements multiple layers of protection against this threat within the Ktor pipeline.

### Protection Mechanisms

The server validates three HTTP headers to prevent DNS rebinding attacks:

| Header | Validation Function | Line Reference |
| :--- | :--- | :--- |
| `Origin` | `isValidOrigin()` | [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:138-149]() |
| `Host` | `isValidHost()` | [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:162-181]() |
| `Referer` | `isValidReferer()` | [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:183-194]() |

All validation functions restrict access to `localhost` and `127.0.0.1` only.

### Origin Header Validation

The `Origin` header is checked first during request interception [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:62-70](). The `isValidOrigin()` function parses the origin URL, extracts the hostname, and validates it against the allowed set: `["localhost", "127.0.0.1"]` [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:143-145]().

### Host Header Validation

The `Host` header is validated to ensure the request is addressed to the correct hostname and port [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:77-81](). The `isValidHost()` function splits the `Host` header, validates the hostname against allowed hosts, and verifies the port matches the `expectedPort` from `McpConfig` [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:168-174]().

### Browser Request Detection

Browser requests without an `Origin` header are detected and blocked using the `isBrowserRequest()` function [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:71-75](). This function examines the `User-Agent` header for common browser indicators like `"mozilla/"`, `"chrome/"`, `"safari/"`, etc [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:151-160]().

**Sources**: [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:61-87, 138-194]()

## Permission and Approval System

The permission system provides fine-grained control over which operations AI clients can perform. Permissions are checked before tool execution and often involve interactive user approval.

### HTTP Request Approval

Before an AI client can send an HTTP request through Burp, the system checks permissions via `HttpRequestSecurity.checkHttpRequestPermission()` [src/main/kotlin/net/portswigger/mcp/security/HttpRequestSecurity.kt:107-120]().

1.  **Check Config**: If `config.requireHttpRequestApproval` is false, access is granted immediately [src/main/kotlin/net/portswigger/mcp/security/HttpRequestSecurity.kt:110-112]().
2.  **Auto-Approve List**: The system checks if the target (hostname or hostname:port) is in the auto-approve list [src/main/kotlin/net/portswigger/mcp/security/HttpRequestSecurity.kt:114-116](). Wildcard matches (e.g., `*.example.com`) are supported [src/main/kotlin/net/portswigger/mcp/security/HttpRequestSecurity.kt:78-81, 88-105]().
3.  **User Prompt**: If not auto-approved, a `SwingUserApprovalHandler` triggers a dialog in the Burp UI [src/main/kotlin/net/portswigger/mcp/security/HttpRequestSecurity.kt:16-61]().

### History Access Approval

Access to Proxy history is governed by `HistoryAccessSecurity.checkHistoryAccessPermission()` [src/main/kotlin/net/portswigger/mcp/security/HistoryAccessSecurity.kt:71-89]().

*   **Access Types**: Defined by the `HistoryAccessType` enum as `HTTP_HISTORY` or `WEBSOCKET_HISTORY` [src/main/kotlin/net/portswigger/mcp/security/HistoryAccessSecurity.kt:9-11]().
*   **Approval Logic**: If `config.requireHistoryAccessApproval` is true and the specific type isn't "always allowed", the `SwingHistoryAccessApprovalHandler` prompts the user [src/main/kotlin/net/portswigger/mcp/security/HistoryAccessSecurity.kt:17-65]().
*   **Persistence**: Users can select "Always Allow", which updates `config.alwaysAllowHttpHistory` or `config.alwaysAllowWebSocketHistory` [src/main/kotlin/net/portswigger/mcp/security/HistoryAccessSecurity.kt:50-56]().

### Approval UI Integration

The security handlers use `findBurpFrame()` to locate the main Burp Suite window for displaying dialogs [src/main/kotlin/net/portswigger/mcp/security/SecurityUtils.kt:8-20](). This function searches through active frames for titles or class names containing "Burp Suite", "Professional", or "Community" [src/main/kotlin/net/portswigger/mcp/security/SecurityUtils.kt:9-16]().

**Sources**: [src/main/kotlin/net/portswigger/mcp/security/HttpRequestSecurity.kt:10-120](), [src/main/kotlin/net/portswigger/mcp/security/HistoryAccessSecurity.kt:9-89](), [src/main/kotlin/net/portswigger/mcp/security/SecurityUtils.kt:8-20]()

## Security Headers and CORS

The server adds security headers to all responses and implements restrictive CORS policies.

### Security Headers

The following headers are applied to every response in the `intercept` block [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:89-92]():

| Header | Value | Purpose |
| :--- | :--- | :--- |
| `X-Frame-Options` | `DENY` | Prevents clickjacking. |
| `X-Content-Type-Options` | `nosniff` | Prevents MIME-type sniffing. |
| `Referrer-Policy` | `same-origin` | Protects referer privacy. |
| `Content-Security-Policy` | `default-src 'none'` | Disables all resource loading. |

### CORS Configuration

The `CORS` plugin is installed to explicitly permit only local origins [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:45-59]():
*   **Allowed Hosts**: `localhost:${config.port}` and `127.0.0.1:${config.port}` [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:46-47]().
*   **Allowed Methods**: `GET`, `POST` [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:49-50]().
*   **Allowed Headers**: `ContentType`, `Accept`, and `Last-Event-ID` [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:52-54]().
*   **Credentials**: Set to `false` to prevent credential-based attacks [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:56]().

**Sources**: [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:45-59, 89-92]()

## Audit Logging

The server maintains a detailed audit trail of security-relevant events using the Montoya `Logging` API.

| Event | Log Site |
| :--- | :--- |
| Blocked DNS Rebinding (Origin) | [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:68]() |
| Blocked DNS Rebinding (Host) | [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:78]() |
| Blocked Browser Request | [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:72]() |
| Blocked Suspicious Referer | [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:84]() |
| Server Startup | [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:104]() |
| Server Shutdown | [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:121]() |

**Sources**: [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:68-121]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BappDescription.html](BappDescription.html)
- [BappManifest.bmf](BappManifest.bmf)
- [README.md](README.md)
- [build.gradle.kts](build.gradle.kts)

</details>



This document covers installing the Burp MCP Server extension into Burp Suite and performing initial configuration. This includes obtaining the extension JAR file, loading it into Burp Suite, and configuring the basic server settings. For information about connecting AI clients like Claude Desktop, see [Provider System](#4). For details about available tools and their capabilities, see [MCP Tools](#5).

## Prerequisites

The Burp MCP Server extension requires:

| Requirement | Details |
|------------|---------|
| **Burp Suite Version** | Platform version 2 or later [BappManifest.bmf:7]() |
| **Supported Editions** | Both Pro and Community [BappManifest.bmf:13]() |
| **Java** | Java must be installed and available in system PATH [README.md:28]() |
| **jar Command** | Required for building from source [README.md:29]() |
| **JVM Target** | Runtime requires JVM 21 compatibility [build.gradle.kts:70]() |

The extension is distributed as a single JAR file named `burp-mcp-all.jar` that contains all dependencies and the embedded MCP proxy server.

**Sources:** [BappManifest.bmf:1-14](), [README.md:24-29](), [build.gradle.kts:56-75]()

## Obtaining the Extension

### Downloading Pre-Built JAR

The extension can be obtained from:
- BApp Store within Burp Suite (search for "MCP Server")
- GitHub Releases page for the repository

### Building from Source

To build the extension from source code:

```bash
# Clone the repository
git clone https://github.com/PortSwigger/mcp-server.git

# Navigate to project directory
cd mcp-server

# Build the extension JAR
./gradlew embedProxyJar
```

The build output is located at `build/libs/burp-mcp-all.jar` [README.md:48]().

**Build Process Overview**

```mermaid
flowchart TD
    subgraph "SourceCode"
        [src/main/kotlin/]
    end
    
    subgraph "GradleBuild"
        ["./gradlew embedProxyJar"]
        ["shadowJar Task"]
        ["EmbedProxyJarTask"]
    end
    
    subgraph "ExternalResources"
        ["libs/mcp-proxy-all.jar"]
    end
    
    subgraph "Output"
        ["build/libs/burp-mcp-all.jar"]
    end

    SourceCode --> ["shadowJar Task"]
    ["shadowJar Task"] --> |"Creates fat JAR"| ["EmbedProxyJarTask"]
    ExternalResources --> |"Embedded via jar uf"| ["EmbedProxyJarTask"]
    ["EmbedProxyJarTask"] --> Output
```

The `embedProxyJar` task performs two operations [build.gradle.kts:3-30]():

1. **shadowJar Phase**: Compiles Kotlin source and bundles runtime dependencies (Ktor server, MCP Kotlin SDK, kotlinx-serialization) into a fat JAR [build.gradle.kts:98-129](). The Burp Montoya API is marked as `compileOnly` as it is provided by Burp Suite at runtime [build.gradle.kts:44]().

2. **Embedding Phase**: The `EmbedProxyJarTask` uses the `jar` command with the `uf` (update file) flag to add `libs/mcp-proxy-all.jar` as an embedded resource within the shadow JAR [build.gradle.kts:23-26]().

**Sources:** [README.md:31-48](), [build.gradle.kts:3-30](), [build.gradle.kts:98-129](), [BappManifest.bmf:11-12]()

## Loading the Extension into Burp Suite

**Extension Loading Procedure**

```mermaid
sequenceDiagram
    participant User
    participant BurpUI["Burp Suite UI"]
    participant ExtLoader["Burp Extension Loader"]
    participant ExtBase["net.portswigger.mcp.ExtensionBase"]
    
    User->>BurpUI: "Navigate to Extensions tab"
    User->>BurpUI: "Click 'Add' button"
    User->>BurpUI: "Set type to 'Java'"
    User->>BurpUI: "Select burp-mcp-all.jar"
    
    BurpUI->>ExtLoader: "Load JAR file"
    ExtLoader->>ExtBase: "initialize(MontoyaApi)"
    Note over ExtBase: "Entry point defined in BappManifest.bmf"
    
    ExtBase-->>BurpUI: "Register MCP Tab"
    BurpUI->>User: "MCP tab appears"
```

**Steps:**

1. **Open Burp Suite**: Launch the application.
2. **Access the Extensions Tab**: Navigate to the `Extensions` tab [README.md:53]().
3. **Add the Extension**:
    - Click on `Add`.
    - Set `Extension Type` to `Java` [README.md:56]().
    - Click `Select file ...` and choose the `burp-mcp-all.jar` file [README.md:57]().
    - Click `Next` to load the extension.

Upon successful loading, the MCP Server Extension will be active within Burp Suite and a new **MCP** tab will appear [README.md:60-65]().

**Sources:** [README.md:50-60](), [BappManifest.bmf:11]()

## Initial Configuration

Configuration for the extension is managed through the Burp Suite UI in the `MCP` tab [README.md:65]().

### Server Control Section

| Component | Function | Default State |
|-----------|----------|---------------|
| **Enabled Checkbox** | Controls whether the Ktor-based MCP server is active [README.md:66]() | Unchecked |
| **Host Field** | Configures the bind address for the server [README.md:68]() | `127.0.0.1` |
| **Port Field** | Configures the listen port for the server [README.md:68]() | `9876` |

For more details on networking and server internals, see [Server Configuration](#3.3).

### Permission Controls Section

The extension includes security toggles to restrict what the AI client can do:

| Permission | Controls Access To |
|-----------|-------------------|
| **Enable tools that can edit your config** | Allows tools that modify Burp configuration files [README.md:67]() |
| **Security Settings** | Includes auto-approve targets and other sensitive tool access [BappDescription.html:33]() |

For a full breakdown of the UI layout and components, see [Configuration Interface](#3.2).

**Sources:** [README.md:62-69](), [BappDescription.html:30-38]()

## Verifying Installation

### Server Endpoint

When the server is enabled, it typically listens at `http://127.0.0.1:9876` [README.md:68](). It supports two connection modes:

1. **SSE Mode**: Direct connection via Server-Sent Events at the `/sse` path [README.md:112-121]().
2. **Stdio Mode**: Connection via the packaged `mcp-proxy-all.jar` which translates Stdio to SSE [README.md:123-133]().

### Verification Steps

1. **Check Output**: In Burp Suite, go to `Extensions` -> `Installed` -> `MCP Server` and check the `Output` tab for successful initialization messages.
2. **Confirm UI**: Ensure the `MCP` tab is visible in the main Burp Suite header.
3. **Test Connectivity**: If using Claude Desktop, use the built-in installer to automate configuration [README.md:84]().

**Sources:** [README.md:108-133](), [BappDescription.html:30-38]()

## Project Structure Reference

**Natural Language to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        ["Extension Entry Point"]
        ["Build Logic"]
        ["Configuration Tab"]
        ["Embedded Proxy"]
    end

    subgraph "Code Entity Space"
        ["net.portswigger.mcp.ExtensionBase"]
        ["build.gradle.kts"]
        ["net.portswigger.mcp.ui.ConfigUi"]
        ["libs/mcp-proxy-all.jar"]
    end

    ["Extension Entry Point"] --- ["net.portswigger.mcp.ExtensionBase"]
    ["Build Logic"] --- ["build.gradle.kts"]
    ["Configuration Tab"] --- ["net.portswigger.mcp.ui.ConfigUi"]
    ["Embedded Proxy"] --- ["libs/mcp-proxy-all.jar"]
```

| Entity | File Path | Role |
|--------|-----------|------|
| **Main Class** | `src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt` | Implements `MontoyaApi` extension lifecycle [build.gradle.kts:78]() |
| **Manifest** | `BappManifest.bmf` | Defines extension metadata for Burp BApp Store [BappManifest.bmf:1-13]() |
| **Build Script** | `build.gradle.kts` | Manages dependencies and the `embedProxyJar` task [build.gradle.kts:1-152]() |

**Sources:** [BappManifest.bmf:1-13](), [build.gradle.kts:78](), [build.gradle.kts:131-138]()

---
For detailed guides on specific setup steps, see the child pages:
- [Loading the Extension](#3.1)
- [Configuration Interface](#3.2)
- [Server Configuration](#3.3)

---

# Page: Loading the Extension

# Loading the Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BappDescription.html](BappDescription.html)
- [BappManifest.bmf](BappManifest.bmf)
- [build.gradle.kts](build.gradle.kts)

</details>



This page describes the process and technical implementation for loading the Burp MCP Server extension into Burp Suite. The extension is packaged as a Java Archive (JAR) file that integrates with the Burp Montoya API to provide Model Context Protocol (MCP) capabilities.

## Extension Packaging

The extension is built into a "fat JAR" named `burp-mcp-all.jar`. This artifact contains all necessary dependencies, including the Ktor server stack and the Kotlin MCP SDK. A unique aspect of the build process is the embedding of a secondary JAR, `mcp-proxy-all.jar`, inside the main extension JAR to facilitate Stdio-to-SSE proxying for certain AI clients.

### Build and Entry Point
The extension's metadata and entry requirements are defined in the BApp Manifest:

| Property | Value |
| --- | --- |
| **Name** | MCP Server [BappManifest.bmf:3]() |
| **Entry Point** | `burp-mcp-all.jar` [BappManifest.bmf:11]() |
| **Main Class** | `net.portswigger.mcp.ExtensionBase` [build.gradle.kts:78]() |
| **Build Command** | `./gradlew embedProxyJar` [BappManifest.bmf:12]() |

### The `embedProxyJar` Task
The build process uses a custom Gradle task, `EmbedProxyJarTask`, to insert the proxy component into the final distribution. This ensures that when a user loads the extension, they also have the necessary components for Claude Desktop integration.

```mermaid
graph TD
    subgraph Gradle_Build_Process ["Gradle Build Process"]
        shadowJar["shadowJar Task"] -->|"Produces"| fatJar["burp-mcp-all.jar (initial)"]
        proxyJar["mcp-proxy-all.jar"] -->|"Input to"| embedTask["EmbedProxyJarTask"]
        fatJar -->|"Input to"| embedTask
        embedTask -->|"Executes 'jar uf'"| finalJar["burp-mcp-all.jar (final)"]
    end
    
    subgraph Code_Entities ["Code Entity Space"]
        EmbedProxyJarTask_Class["class EmbedProxyJarTask"]
        shadowJarFile_Prop["shadowJarFile: RegularFileProperty"]
        projectDir_Prop["projectDir: DirectoryProperty"]
    end

    embedTask --- EmbedProxyJarTask_Class
    fatJar --- shadowJarFile_Prop
```
**Diagram: Build-time JAR Composition**
Sources: [build.gradle.kts:3-30](), [build.gradle.kts:131-137]()

## Loading Process Step-by-Step

To load the extension into Burp Suite, follow these steps:

1.  **Open Burp Suite**: Ensure you are using a supported version (Pro or Community) [BappManifest.bmf:13]().
2.  **Navigate to Extensions**: Go to the `Extensions` tab -> `Installed` sub-tab.
3.  **Add Extension**: Click the `Add` button.
4.  **Select Extension Type**: Ensure `Java` is selected [BappManifest.bmf:2]().
5.  **Select File**: Choose the `burp-mcp-all.jar` file.
6.  **Complete Wizard**: Click `Next`. Burp will initialize the `ExtensionBase` class.

## Initialization Logic

When Burp loads the JAR, it executes the `initialize` method in the entry point class. This sets up the core components required for the MCP server to function.

### Component Initialization Flow
The `ExtensionBase` class is responsible for instantiating the configuration UI, the server logic, and the installation providers.

```mermaid
sequenceDiagram
    participant Burp as Burp Suite (Montoya API)
    participant EB as ExtensionBase
    participant PJM as ProxyJarManager
    participant CDP as ClaudeDesktopProvider
    participant CUI as ConfigUi

    Burp->>EB: initialize(MontoyaApi)
    activate EB
    EB->>PJM: new ProxyJarManager(logging)
    Note over EB: ProxyJarManager locates embedded proxy jar
    
    EB->>CDP: new ClaudeDesktopProvider(logging, ProxyJarManager)
    EB->>CUI: new ConfigUi(MontoyaApi, List<Provider>)
    
    EB->>Burp: userInterface().registerSuiteTab("MCP", ConfigUi.getTab())
    deactivate EB
```
**Diagram: Extension Initialization Sequence**
Sources: [build.gradle.kts:77-79](), [BappManifest.bmf:11]() (Note: Detailed logic resides in `ExtensionBase.kt` as referenced in the ToC).

## Technical Requirements

The extension leverages modern Java features and requires a specific environment to run successfully:

*   **Java Version**: The extension is compiled targeting **JVM 21** [build.gradle.kts:70]().
*   **Kotlin Version**: Built using **Kotlin 2.2** [build.gradle.kts:68-69]().
*   **Platform Version**: Requires Burp Montoya API **MinPlatformVersion: 2** [BappManifest.bmf:7]().
*   **Dependencies**: Includes Ktor for the web server, `kotlinx.serialization` for JSON handling, and the `mcp-kotlin-sdk` [build.gradle.kts:46-49]().

## Verification

Once loaded, the following indicators confirm successful installation:
1.  A new top-level tab named **MCP** appears in the Burp Suite UI [BappDescription.html:32]().
2.  The extension is listed as "Loaded" in the `Extensions` -> `Installed` tab.
3.  The "Output" and "Errors" tabs for the extension (within Burp) show no initialization failures.

Sources: [BappManifest.bmf:1-14](), [build.gradle.kts:1-152](), [BappDescription.html:1-40]()

---

# Page: Configuration Interface

# Configuration Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt](src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt)
- [src/main/kotlin/net/portswigger/mcp/config/components/ResponsiveColumnsPanel.kt](src/main/kotlin/net/portswigger/mcp/config/components/ResponsiveColumnsPanel.kt)
- [src/main/kotlin/net/portswigger/mcp/config/components/ServerConfigurationPanel.kt](src/main/kotlin/net/portswigger/mcp/config/components/ServerConfigurationPanel.kt)
- [src/main/kotlin/net/portswigger/mcp/config/components/WarningLabel.kt](src/main/kotlin/net/portswigger/mcp/config/components/WarningLabel.kt)

</details>



The Configuration Interface is the graphical user interface for controlling and configuring the Burp MCP Server extension. It appears as a tab labeled "MCP" within Burp Suite and provides controls for server management, configuration, and AI client installation.

For information on the underlying configuration persistence, see [Configuration System](#2.3).

## Overview

The MCP tab in Burp Suite is implemented by the `ConfigUi` class [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:18]() and consists of a responsive layout that adapts to the window size using the `ResponsiveColumnsPanel` [src/main/kotlin/net/portswigger/mcp/config/components/ResponsiveColumnsPanel.kt:12]().

- **Left Column**: Informational header with title, description, and documentation link [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:158-176]().
- **Right Column**: Scrollable configuration panel with interactive controls for server settings and provider installation [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:180-212]().

The interface enables users to:
- Toggle the MCP server on/off via a `ToggleSwitch` component [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:25]().
- Configure server host and port settings [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:44-45]().
- Manage permission flags for sensitive operations like HTTP history access [src/main/kotlin/net/portswigger/mcp/config/components/ServerConfigurationPanel.kt:50-80]().
- Install the MCP server into AI clients using provider-specific installers [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:76-78]().

## Layout Structure

### Root Panel Architecture

The `ConfigUi.component` property exposes a `JPanel` [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:21]() containing a `ResponsiveColumnsPanel` that manages the layout transitions between single and double columns based on a 900px width threshold [src/main/kotlin/net/portswigger/mcp/config/components/ResponsiveColumnsPanel.kt:13]().

```mermaid
graph TB
    subgraph "ConfigUi [ConfigUi.kt]"
        RootPanel["panel: JPanel(BorderLayout)"]
        
        subgraph "ResponsiveColumnsPanel [ResponsiveColumnsPanel.kt]"
            LeftPanel["leftPanel: JPanel(GridBagLayout)"]
            
            subgraph "Header Content"
                HeaderBox["headerBox: Box.createVerticalBox()"]
                Title["JLabel: 'Burp MCP Server'"]
                Desc["JLabel: Description Text"]
                Link["Anchor: MCP Docs URL"]
                HeaderBox --> Title
                HeaderBox --> Desc
                HeaderBox --> Link
            end
            
            RightScroll["rightPanel: JScrollPane"]
            
            subgraph "RightContent [JPanel]"
                ServerPanel["ServerConfigurationPanel"]
                AutoApprovePanel["AutoApproveTargetsPanel"]
                AdvancedPanel["AdvancedOptionsPanel"]
                InstallPanel["InstallationPanel"]
            end
            
            LeftPanel --> HeaderBox
            RightScroll --> RightContent
            RightContent --> ServerPanel
            RightContent --> AutoApprovePanel
            RightContent --> AdvancedPanel
            RightContent --> InstallPanel
        end
        
        RootPanel --> ResponsiveColumnsPanel
    end
```

**Diagram: ConfigUi Component Hierarchy**

Sources: [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:155-212](), [src/main/kotlin/net/portswigger/mcp/config/components/ResponsiveColumnsPanel.kt:59-100]()

### Component Initialization

The `ConfigUi` class initializes its sub-panels during the `init` block and `initializeComponents()` phase [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:56-81]():

| Component Property | Class Type | Responsibility |
|-------------------|------------|----------------|
| `serverConfigurationPanel` | `ServerConfigurationPanel` | Main server toggle and permission checkboxes [src/main/kotlin/net/portswigger/mcp/config/components/ServerConfigurationPanel.kt:12]() |
| `advancedOptionsPanel` | `AdvancedOptionsPanel` | Host/Port configuration and field locking [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:70]() |
| `autoApproveTargetsPanel` | `AutoApproveTargetsPanel` | Management of target patterns for automated requests [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:74]() |
| `installationPanel` | `InstallationPanel` | Provider-specific installation buttons (e.g., Claude Desktop) [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:76]() |

## Core UI Components

### ServerConfigurationPanel

The `ServerConfigurationPanel` provides the primary interface for controlling the server's operational mode and security permissions [src/main/kotlin/net/portswigger/mcp/config/components/ServerConfigurationPanel.kt:42-82]().

- **Enabled Toggle**: Displays a "Enabled" label next to the `ToggleSwitch` [src/main/kotlin/net/portswigger/mcp/config/components/ServerConfigurationPanel.kt:84-96]().
- **Config Editing**: A checkbox for `config.configEditingTooling` with a warning subtitle "WARNING: Can execute code" [src/main/kotlin/net/portswigger/mcp/config/components/ServerConfigurationPanel.kt:50-55]().
- **History Access Hierarchy**: Includes a main "Require approval for history access" checkbox. When unchecked, it automatically disables and unchecks the indented "Always allow" options for HTTP and WebSocket history [src/main/kotlin/net/portswigger/mcp/config/components/ServerConfigurationPanel.kt:98-113]().

Sources: [src/main/kotlin/net/portswigger/mcp/config/components/ServerConfigurationPanel.kt:12-184]()

### Responsive Layout Logic

The `ResponsiveColumnsPanel` dynamically updates the UI based on the available width [src/main/kotlin/net/portswigger/mcp/config/components/ResponsiveColumnsPanel.kt:34-44]():

- **Two Columns**: Used when `width >= 900`. The left panel takes 35% width, and the right panel takes 65% [src/main/kotlin/net/portswigger/mcp/config/components/ResponsiveColumnsPanel.kt:60-75]().
- **Single Column**: Used when `width < 900`. The left panel (header) is placed above the right panel (content) in a vertical `BoxLayout` [src/main/kotlin/net/portswigger/mcp/config/components/ResponsiveColumnsPanel.kt:77-99]().
- **Padding**: Scales between `Design.Spacing.LG` and `Design.Spacing.SM` based on a 700px width threshold [src/main/kotlin/net/portswigger/mcp/config/components/ResponsiveColumnsPanel.kt:37-52]().

Sources: [src/main/kotlin/net/portswigger/mcp/config/components/ResponsiveColumnsPanel.kt:12-105]()

## Interactive Behavior

### Server State Synchronization

The `ConfigUi.updateServerState(state: ServerState)` function is responsible for keeping the UI in sync with the backend Ktor server status [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:112]().

```mermaid
sequenceDiagram
    participant S as ServerState
    participant UI as ConfigUi
    participant T as ToggleSwitch
    participant A as AdvancedOptionsPanel

    S->>UI: updateServerState(state)
    Note over UI: Runs on Dispatchers.Swing
    UI->>UI: suppressToggleEvents = true
    
    alt state is Starting or Stopping
        UI->>T: isEnabled = false
    else state is Running
        UI->>T: isEnabled = true
        UI->>T: setState(true, animate=false)
    else state is Stopped or Failed
        UI->>T: isEnabled = true
        UI->>T: setState(false, animate=false)
        UI->>A: setFieldsEnabled(true)
    end

    alt state is Failed
        UI->>UI: Dialogs.showMessageDialog(error)
    end

    UI->>UI: suppressToggleEvents = false
```

**Diagram: Server State to UI Synchronization**

Sources: [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:112-153]()

### Configuration Validation

Before enabling the server via the `enabledToggle`, `ConfigUi` performs validation using `ConfigValidation.validateServerConfig` [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:29](). If validation fails:
1. The `validationErrorLabel` (a `WarningLabel`) is populated and made visible [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:30-31]().
2. The `ToggleSwitch` is programmatically reverted to the "off" state [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:33]().

Sources: [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:25-42](), [src/main/kotlin/net/portswigger/mcp/config/components/WarningLabel.kt:6-16]()

### Cleanup and Listeners

`ConfigUi` manages its lifecycle by registering listeners on the `McpConfig` object. Specifically, it listens for history access changes to update the state of indented checkboxes [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:83-91](). The `cleanup()` method ensures these handles are removed to prevent memory leaks [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:93-100]().

Sources: [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:83-100]()

---

# Page: Server Configuration

# Server Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt](src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt)
- [src/main/kotlin/net/portswigger/mcp/config/TargetValidation.kt](src/main/kotlin/net/portswigger/mcp/config/TargetValidation.kt)
- [src/main/kotlin/net/portswigger/mcp/config/components/AdvancedOptionsPanel.kt](src/main/kotlin/net/portswigger/mcp/config/components/AdvancedOptionsPanel.kt)
- [src/main/kotlin/net/portswigger/mcp/config/components/AutoApproveTargetsPanel.kt](src/main/kotlin/net/portswigger/mcp/config/components/AutoApproveTargetsPanel.kt)

</details>



## Purpose and Scope

This page documents the server configuration options available in the Burp MCP Server extension, including network settings, permission flags, and validation rules. These settings control how the SSE MCP server operates and what capabilities are exposed to AI clients.

For information about the configuration UI components and layout, see [Configuration Interface](#3.2). For the underlying configuration system architecture and persistence mechanisms, see [Configuration System](#2.3).

## Configuration Overview

The `McpConfig` class stores all server configuration settings and persists them through Burp Suite's `PersistedObject` mechanism. Configuration changes take effect immediately for permission flags, while host/port changes require a server restart.

### Configuration Data Flow

```mermaid
flowchart TB
    subgraph "Burp Suite"
        PersistenceAPI["Burp Persistence API<br/>(PersistedObject)"]
    end
    
    subgraph "Configuration Layer"
        McpConfig["McpConfig<br/>Configuration State"]
        ConfigUi["ConfigUi<br/>User Interface"]
    end
    
    subgraph "Server Layer"
        KtorServerManager["KtorServerManager<br/>Server Lifecycle"]
        SSEServer["SSE MCP Server<br/>Runtime"]
    end
    
    subgraph "Security Layer"
        PermissionChecks["Permission Checks<br/>Tool Execution"]
    end
    
    PersistenceAPI -->|"load on init"| McpConfig
    McpConfig -->|"auto-save on change"| PersistenceAPI
    
    ConfigUi -->|"reads"| McpConfig
    ConfigUi -->|"updates"| McpConfig
    
    McpConfig -->|"enabled flag"| KtorServerManager
    McpConfig -->|"host, port"| KtorServerManager
    
    KtorServerManager -->|"starts/stops"| SSEServer
    
    SSEServer -->|"checks permissions"| PermissionChecks
    PermissionChecks -->|"reads flags"| McpConfig
    
    ConfigUi -->|"triggers restart"| KtorServerManager
```

**Sources:** [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:18-213](), [README.md:62-69]()

## Server Network Settings

### Host Configuration

The `host` field specifies the network interface the server binds to. This value must be a loopback address for security reasons.

| Setting | Type | Default | Valid Values |
|---------|------|---------|--------------|
| `host` | String | `"127.0.0.1"` | `127.0.0.1`, `localhost`, IPv6 loopback addresses |

The host setting is validated before server start. Non-loopback addresses are rejected to prevent exposure of the MCP server to external networks, which would create a security vulnerability.

**Configuration in Code:**
- Host value read: [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:58]()
- Host value written: [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:107]()

### Port Configuration

The `port` field specifies the TCP port the server listens on.

| Setting | Type | Default | Valid Values |
|---------|------|---------|--------------|
| `port` | Int | `9876` | 1-65535 (typically 1024-65535 for non-root) |

Port conflicts are detected at server start time and result in a `ServerState.Failed` state with appropriate error messaging.

**Configuration in Code:**
- Port value read: [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:59]()
- Port value written: [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:108]()

### Server URL Construction

The complete SSE server URL is constructed as:
```
http://{host}:{port}
```

For example, with default settings:
```
http://127.0.0.1:9876
```

AI clients may connect directly to this URL (for SSE-capable clients) or via the stdio proxy at:
```
http://127.0.0.1:9876/sse
```

**Sources:** [README.md:68-69](), [README.md:115-121](), [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:44-45,58-59,107-108]()

## Server Enabled State

The `enabled` flag controls whether the MCP server is actively running.

| Setting | Type | Default | Effect |
|---------|------|---------|--------|
| `enabled` | Boolean | `false` | When `true`, server starts; when `false`, server stops |

### State Management

```mermaid
stateDiagram-v2
    [*] --> Stopped: enabled=false
    Stopped --> Starting: enabledToggle.setState(true)
    Starting --> Running: Server binds successfully
    Starting --> Failed: Bind error / validation error
    
    Running --> Stopping: enabledToggle.setState(false)
    Stopping --> Stopped: Server shutdown complete
    
    Failed --> Starting: User fixes issue and re-enables
    Failed --> Stopped: User leaves disabled
    
    note right of Starting
        ConfigValidation.validateServerConfig()
        checks host/port before transition
    end note
    
    note right of Running
        Server accepts SSE connections
        Tools are exposed to AI clients
    end note
    
    note right of Failed
        ValidationErrorLabel shows error
        AdvancedOptions remain enabled
    end note
```

The enabled state is managed through the `ToggleSwitch` component in `ConfigUi`. State transitions trigger callbacks to `KtorServerManager` to start or stop the server.

**Toggle Event Handling:**
- Toggle listener registration: [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:102-104]()
- Toggle state updates: [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:25-42]()
- Server state synchronization: [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:112-153]()

**Sources:** [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:25-42,102-153](), [README.md:66]()

## Permission Flags

The configuration system includes several permission flags that control which MCP tools are enabled. These flags implement a security model where sensitive operations require explicit user consent.

### Permission Types

```mermaid
graph TB
    subgraph "McpConfig Permission Flags"
        HistoryAccess["History Access<br/>Proxy/WebSocket history"]
        HTTPRequests["HTTP Requests<br/>SendHttp1/Http2/Repeater/Intruder"]
        ConfigEdit["Configuration Editing<br/>Modify Burp config files"]
        AutoApprove["Auto-Approve Targets<br/>Whitelist domains"]
    end
    
    subgraph "Tool Categories"
        HistoryTools["GetProxyHistory<br/>GetWebSocketHistory"]
        HTTPTools["SendHttp1Request<br/>SendHttp2Request<br/>CreateRepeaterTab<br/>SendToIntruder"]
        ConfigTools["GetBurpConfig<br/>UpdateBurpConfig<br/>ExecuteBurpTaskEngine"]
        InterceptTools["SetProxyInterceptState"]
    end
    
    subgraph "Security Checks"
        ToolRegistry["Tool Registration<br/>mcpTool DSL"]
        SecurityLayer["Permission Check<br/>Before Execution"]
    end
    
    HistoryAccess -.->|"enables/disables"| HistoryTools
    HTTPRequests -.->|"enables/disables"| HTTPTools
    ConfigEdit -.->|"enables/disables"| ConfigTools
    AutoApprove -.->|"bypass confirmation"| HTTPTools
    
    HistoryTools --> ToolRegistry
    HTTPTools --> ToolRegistry
    ConfigTools --> ToolRegistry
    InterceptTools --> ToolRegistry
    
    ToolRegistry --> SecurityLayer
    SecurityLayer -->|"reads"| HistoryAccess
    SecurityLayer -->|"reads"| HTTPRequests
    SecurityLayer -->|"reads"| ConfigEdit
    SecurityLayer -->|"reads"| AutoApprove
```

### History Access Permissions

Controls access to Burp's proxy and WebSocket history. When disabled, AI clients cannot retrieve historical request/response data.

| Permission | Default | Affected Tools |
|------------|---------|----------------|
| History Access | Not specified | `GetProxyHistory`, `GetWebSocketHistory` |

The history access permission has a dedicated change listener mechanism to notify UI components when the permission state changes.

**Listener Management:**
- Listener registration: [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:84-91]()
- Listener cleanup: [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:93-100]()

### HTTP Request Permissions

Controls whether AI clients can initiate HTTP requests through Burp Suite. This includes sending requests, creating Repeater tabs, and sending requests to Intruder.

| Permission | Default | Risk Level |
|------------|---------|------------|
| HTTP Requests | Not specified | HIGH - Can generate arbitrary web traffic |

### Configuration Editing Permissions

Controls access to tools that can read or modify Burp Suite configuration files. This is a highly privileged operation.

| Permission | Default | Risk Level |
|------------|---------|------------|
| Config Editing | `false` | CRITICAL - Can modify Burp behavior |

This permission is explicitly called out in the README as requiring user opt-in through a checkbox: "Enable tools that can edit your config".

**Sources:** [README.md:67](), [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:84-91]()

### Auto-Approve Targets

The auto-approve targets feature allows users to whitelist specific domains for automatic approval of HTTP requests, reducing confirmation prompts for trusted targets.

**Target Validation Rules:**
The `TargetValidation` object defines the allowed formats for auto-approve targets:
- **Hostnames:** `example.com`, `localhost` [src/main/kotlin/net/portswigger/mcp/config/TargetValidation.kt:11]()
- **IP Addresses:** `127.0.0.1`, `::1` [src/main/kotlin/net/portswigger/mcp/config/TargetValidation.kt:12]()
- **Ports:** `example.com:8080`, `[::1]:8080` [src/main/kotlin/net/portswigger/mcp/config/TargetValidation.kt:13-14]()
- **Wildcards:** `*.example.com`, `*.api.com` [src/main/kotlin/net/portswigger/mcp/config/TargetValidation.kt:15]()

**Validation Implementation:**
The `isValidTarget` function ensures targets are under 255 characters, contain no whitespace, and use valid port ranges (1-65535) [src/main/kotlin/net/portswigger/mcp/config/TargetValidation.kt:20-40]().

**Panel Component:** The `AutoApproveTargetsPanel` manages this feature:
- Panel initialization: [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:74]()
- Configuration listener: [src/main/kotlin/net/portswigger/mcp/config/components/AutoApproveTargetsPanel.kt:67]()
- UI list management: [src/main/kotlin/net/portswigger/mcp/config/components/AutoApproveTargetsPanel.kt:77-95]()

**Sources:** [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:74,97-99,200](), [src/main/kotlin/net/portswigger/mcp/config/TargetValidation.kt:5-41](), [src/main/kotlin/net/portswigger/mcp/config/components/AutoApproveTargetsPanel.kt:13-75]()

## Configuration Validation

Before the server can start, configuration values must pass validation checks. Invalid configurations prevent server startup and display error messages to the user.

### Validation Implementation

The validation occurs in the toggle switch callback within `ConfigUi`:

```kotlin
if (enabled) {
    ConfigValidation.validateServerConfig(hostField.text, portField.text)?.let { error ->
        validationErrorLabel.text = error
        validationErrorLabel.isVisible = true
        suppressToggleEvents = true
        enabledToggle.setState(false, animate = true)
        suppressToggleEvents = false
        return@createToggleSwitch
    }
}
```

**Code Location:** [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:28-37]()

### Error Display

Validation errors are displayed through the `WarningLabel` component:
- Label creation: [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:43]()
- Error visibility control: [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:31,39]()

**Sources:** [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:28-42]()

## Advanced Options

Advanced configuration options are grouped in the `AdvancedOptionsPanel` and control host/port settings. These options are only editable when the server is stopped or failed.

### Field State Management

The field enable/disable logic is triggered by server state changes:

```kotlin
val enableAdvancedOptions = state is ServerState.Stopped || state is ServerState.Failed
if (::advancedOptionsPanel.isInitialized) {
    advancedOptionsPanel.setFieldsEnabled(enableAdvancedOptions)
}
```

**Code Location:** [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:116-119]()

### Reinstall Notice

When users change host or port settings, a warning label becomes visible: "Make sure to reinstall after changing server settings". The `AdvancedOptionsPanel` tracks changes to the `hostField` and `portField` using a `DocumentListener` to trigger this notice [src/main/kotlin/net/portswigger/mcp/config/components/AdvancedOptionsPanel.kt:51-65]().

**Sources:** [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:46,70-72,116-119,203-205](), [src/main/kotlin/net/portswigger/mcp/config/components/AdvancedOptionsPanel.kt:13-109](), [README.md:68]()

## Runtime Configuration Changes

Configuration changes are handled differently depending on the setting type:

### Immediate Effect Settings

These settings take effect immediately without requiring a server restart:

| Setting | Effect |
|---------|--------|
| Permission flags | Next tool invocation respects new permissions |
| Auto-approve targets | Next HTTP request checks updated whitelist |

### Restart Required Settings

These settings require stopping and restarting the server:

| Setting | Reason |
|---------|--------|
| Host | Server must rebind network socket |
| Port | Server must rebind network socket |
| Enabled flag | Starts or stops the server |

### Configuration Persistence

All configuration changes are automatically persisted through the `McpConfig` object. When users modify settings in the UI, `ConfigUi.getConfig()` writes the values back to the `McpConfig` instance:

```kotlin
fun getConfig(): McpConfig {
    config.host = hostField.text
    portField.text.toIntOrNull()?.let { config.port = it }
    return config
}
```

**Code Location:** [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:106-110]()

**Sources:** [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:106-110,28-42]()

## Configuration Components

### Component Hierarchy

The configuration UI is organized into specialized panel components:

| Component | Purpose | Key Settings |
|-----------|---------|--------------|
| `ServerConfigurationPanel` | Main server controls | Enabled toggle, permission checkboxes |
| `AdvancedOptionsPanel` | Network settings | Host, port fields [src/main/kotlin/net/portswigger/mcp/config/components/AdvancedOptionsPanel.kt:45-48]() |
| `AutoApproveTargetsPanel` | Domain whitelist | Target domain management [src/main/kotlin/net/portswigger/mcp/config/components/AutoApproveTargetsPanel.kt:39-75]() |
| `InstallationPanel` | Provider integrations | Claude Desktop and manual installation |

**Component Initialization:**
- ServerConfigurationPanel: [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:66-68]()
- AdvancedOptionsPanel: [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:70-72]()
- AutoApproveTargetsPanel: [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:74]()
- InstallationPanel: [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:76-78]()

**Sources:** [src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt:18,65-81,106-110](), [src/main/kotlin/net/portswigger/mcp/config/components/AdvancedOptionsPanel.kt:13-109](), [src/main/kotlin/net/portswigger/mcp/config/components/AutoApproveTargetsPanel.kt:13-75]()

---

# Page: Provider System

# Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt](src/main/kotlin/net/portswigger/mcp/providers/Provider.kt)
- [src/main/kotlin/net/portswigger/mcp/providers/ProxyJarManager.kt](src/main/kotlin/net/portswigger/mcp/providers/ProxyJarManager.kt)

</details>



## Purpose and Scope

The Provider System enables automated installation and configuration of the MCP Server Extension with various AI clients. It defines an extensible architecture where different installation strategies are implemented as `Provider` implementations. This system manages the deployment of the `mcp-proxy-all.jar` and the configuration of client-side settings.

For details on specific implementations, see:
- [Claude Desktop Provider](#4.1) — Automatic configuration for the Claude Desktop client.
- [Manual Proxy Installation](#4.2) — Manual extraction of the proxy JAR for custom setups.
- [Creating Custom Providers](#4.3) — Developer guide for extending the provider system.

## Provider Architecture

The architecture separates the logic for finding the proxy JAR (`ProxyJarManager`) from the logic for configuring specific AI clients (`Provider` implementations).

### Class Structure

```mermaid
classDiagram
    class Provider {
        <<interface>>
        +String name
        +String installButtonText
        +String? confirmationText
        +install(McpConfig config) String?
    }

    class ClaudeDesktopProvider {
        -Logging logging
        -ProxyJarManager proxyJarManager
        +install(McpConfig config) String
        -configFilePath() Path?
        -createDefaultConfig(Path path) boolean
        -javaPath() String
    }

    class ManualProxyInstallerProvider {
        -Logging logging
        -ProxyJarManager proxyJarManager
        +install(McpConfig config) String?
    }

    class ProxyJarManager {
        -Logging logging
        +getProxyJar() Path
        -getBurpProxyJarPath() Path
    }

    Provider <|.. ClaudeDesktopProvider
    Provider <|.. ManualProxyInstallerProvider
    ClaudeDesktopProvider o-- ProxyJarManager
    ManualProxyInstallerProvider o-- ProxyJarManager
```

**Diagram: Provider System Class Hierarchy**
The `Provider` interface [net/portswigger/mcp/providers/Provider.kt:15-20]() defines the contract for all installation methods. `ClaudeDesktopProvider` [net/portswigger/mcp/providers/Provider.kt:22-118]() and `ManualProxyInstallerProvider` [net/portswigger/mcp/providers/Provider.kt:120-149]() use `ProxyJarManager` [net/portswigger/mcp/providers/ProxyJarManager.kt:12-75]() to locate or extract the required proxy executable.

**Sources:** [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:15-149](), [src/main/kotlin/net/portswigger/mcp/providers/ProxyJarManager.kt:12-75]()

## Proxy Jar Management

The `ProxyJarManager` is responsible for ensuring the `mcp-proxy-all.jar` is available on the local filesystem. This JAR acts as a bridge between the AI client (Stdio) and the Burp extension (SSE).

### Extraction Logic

```mermaid
graph TD
    Start["getProxyJar() called"] --> CheckPath["getBurpProxyJarPath()"]
    CheckPath --> Exists{"Does JAR & .version exist?"}
    Exists -- "Yes" --> HashCheck{"Does hash match resource?"}
    HashCheck -- "Yes" --> Return["Return Path"]
    Exists -- "No" --> Extract["Extract from Resources"]
    HashCheck -- "No" --> Extract
    Extract --> Write["Write JAR and .version file"]
    Write --> Perms["Set Executable (non-Windows)"]
    Perms --> Return
```

**Diagram: ProxyJarManager Extraction Flow**
The manager resolves an OS-specific path (e.g., `%APPDATA%\BurpSuite\mcp-proxy` on Windows) [net/portswigger/mcp/providers/ProxyJarManager.kt:62-74](), performs a SHA-256 hash check against the embedded resource [net/portswigger/mcp/providers/ProxyJarManager.kt:33-38](), and extracts the file if necessary [net/portswigger/mcp/providers/ProxyJarManager.kt:40-57]().

**Sources:** [src/main/kotlin/net/portswigger/mcp/providers/ProxyJarManager.kt:18-60]()

## Implementation Overviews

### Claude Desktop Provider
This provider automates the editing of the `claude_desktop_config.json` file. It detects the system's `java.home` to ensure the proxy runs with the correct JVM [net/portswigger/mcp/providers/Provider.kt:108-117](). It injects a configuration entry named `"burp"` into the `mcpServers` JSON object [net/portswigger/mcp/providers/Provider.kt:42-54]().

For details, see [Claude Desktop Provider](#4.1).

### Manual Proxy Installation
The `ManualProxyInstallerProvider` uses a `JFileChooser` to allow users to save the `mcp-proxy-all.jar` to a custom location [net/portswigger/mcp/providers/Provider.kt:129-138](). This is useful for users configuring alternative MCP clients like IDE plugins or command-line tools.

For details, see [Manual Proxy Installation](#4.2).

## Custom Providers
Developers can implement the `Provider` interface to support new AI clients. The system requires providing UI labels and an `install` function that consumes `McpConfig` (to get host/port settings) and returns a status message.

For a developer guide, see [Creating Custom Providers](#4.3).

**Sources:** [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:15-20](), [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:120-149]()

---

# Page: Claude Desktop Provider

# Claude Desktop Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt](src/main/kotlin/net/portswigger/mcp/providers/Provider.kt)
- [src/main/kotlin/net/portswigger/mcp/providers/ProxyJarManager.kt](src/main/kotlin/net/portswigger/mcp/providers/ProxyJarManager.kt)

</details>



## Purpose and Scope

This document describes the `ClaudeDesktopProvider` implementation, which automates the installation and configuration of the Burp MCP Server for Claude Desktop. The provider handles OS-specific config file locations, JSON configuration manipulation, and Java executable path detection. For information about extracting the proxy JAR manually, see [Manual Proxy Installation](4.2). For implementing additional provider types, see [Creating Custom Providers](4.3).

## Overview

The `ClaudeDesktopProvider` class implements the `Provider` interface [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:22-118]() to enable one-click installation to Claude Desktop. When invoked, the provider:

1. Locates the OS-specific Claude Desktop configuration file.
2. Extracts the embedded proxy JAR via `ProxyJarManager`.
3. Determines the Java executable path from Burp's installation.
4. Updates or creates the `claude_desktop_config.json` file.
5. Adds a `burp` server entry with command and arguments to launch the proxy.

The provider is instantiated and displayed in the configuration UI installation panel, where users can trigger the installation process.

**Sources:** [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:22-118](), [src/main/kotlin/net/portswigger/mcp/providers/ProxyJarManager.kt:12-60]()

## Provider Interface Implementation

### Code Entity Relationship
This diagram maps the `Provider` interface and its concrete implementation to the supporting utility classes used for filesystem and configuration management.

```mermaid
classDiagram
    class Provider {
        <<interface>>
        +String name
        +String installButtonText
        +String confirmationText
        +install(McpConfig) String?
    }
    
    class ClaudeDesktopProvider {
        -Logging logging
        -ProxyJarManager proxyJarManager
        -String claudeConfigFileName
        -String serverName
        +String name
        +String installButtonText
        +String confirmationText
        +install(McpConfig) String
        -configFilePath() Path?
        -createDefaultConfig(Path) Boolean
        -javaPath() String
    }
    
    class ProxyJarManager {
        +getProxyJar() Path
        -getBurpProxyJarPath() Path
    }
    
    class McpConfig {
        +String host
        +int port
    }
    
    Provider <|.. ClaudeDesktopProvider : "implements"
    ClaudeDesktopProvider --> ProxyJarManager : "calls getProxyJar()"
    ClaudeDesktopProvider ..> McpConfig : "consumes host/port"
```

**Table: ClaudeDesktopProvider Properties**

| Property | Value | Purpose |
|----------|-------|---------|
| `name` | `"Claude Desktop"` | Display name in UI [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:27]() |
| `installButtonText` | `"Install to Claude Desktop"` | Button label [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:28]() |
| `confirmationText` | Multi-line message | Confirmation dialog text [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:29-30]() |
| `claudeConfigFileName` | `"claude_desktop_config.json"` | Target config file name [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:24]() |
| `serverName` | `"burp"` | Key in `mcpServers` object [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:25]() |

**Sources:** [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:15-31]()

## Installation Process Flow

The installation logic resides in the `install` function [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:32-65]().

```mermaid
sequenceDiagram
    participant UI as "ConfigUi"
    participant CDP as "ClaudeDesktopProvider"
    participant PJM as "ProxyJarManager"
    participant FS as "File System"
    participant Log as "Logging"
    
    UI->>CDP: "install(config)"
    
    CDP->>PJM: "getProxyJar()"
    PJM-->>CDP: "Path to mcp-proxy-all.jar"
    
    CDP->>CDP: "configFilePath()"
    CDP->>FS: "Check OS & Home Dir"
    FS-->>CDP: "OS-specific Path"
    
    CDP->>FS: "Check if config exists"
    alt "Config Missing"
        CDP->>CDP: "createDefaultConfig(path)"
        CDP->>FS: "Write { 'mcpServers': {} }"
        CDP->>Log: "logToOutput('Created default...')"
    end
    
    CDP->>FS: "Read path.readText()"
    FS-->>CDP: "JSON string"
    
    CDP->>CDP: "javaPath()"
    CDP->>Log: "logToOutput('Using Java from: ...')"
    
    CDP->>CDP: "Build JsonObject (burpServerConfig)"
    Note over CDP: "Includes javaPath, proxyJar, and sseUrl"
    
    CDP->>FS: "path.writeText(updatedJson)"
    CDP->>Log: "logToOutput('Installed Burp MCP Server...')"
    
    CDP-->>UI: "Success message String"
```

**Sources:** [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:32-65](), [src/main/kotlin/net/portswigger/mcp/providers/ProxyJarManager.kt:18-60]()

## Configuration File Location Detection

The provider implements OS-specific path resolution logic in the `configFilePath()` method [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:67-86]():

**Table: OS-Specific Configuration Paths**

| Operating System | Configuration Path | Code Branch |
|------------------|-------------------|-------------|
| Windows | `%USERPROFILE%\AppData\Roaming\Claude\claude_desktop_config.json` | [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:72]() |
| macOS | `~/Library/Application Support/Claude/claude_desktop_config.json` | [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:73]() |
| Linux | `~/.config/Claude/claude_desktop_config.json` | [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:74]() |

The method returns `null` if the OS is unsupported or the base Claude directory does not exist [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:75-78](). If the directory exists but the file is missing, `createDefaultConfig(Path)` is called to initialize the file [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:81-83]().

**Sources:** [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:67-86]()

## Generated Configuration Structure

The `install()` method constructs a JSON configuration entry for the Burp MCP Server using the `buildJsonObject` DSL [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:42-50]().

### Configuration Data Flow
This diagram shows how system-level paths and user configurations are mapped into the final JSON structure used by Claude Desktop.

```mermaid
graph TB
    subgraph "Input Data"
        Java["javaPath()"]
        ProxyJar["proxyJarManager.getProxyJar()"]
        McpConf["McpConfig (host/port)"]
    end

    subgraph "JSON Structure"
        Root["claude_desktop_config.json"]
        McpServers["mcpServers"]
        BurpEntry["'burp'"]
        Command["'command'"]
        Args["'args'"]
    end

    Java -->|"maps to"| Command
    ProxyJar -->|"first arg after -jar"| Args
    McpConf -->|"maps to --sse-url"| Args
    
    Command --> BurpEntry
    Args --> BurpEntry
    BurpEntry --> McpServers
    McpServers --> Root
```

**Example Generated Configuration Entry:**
```json
"burp": {
  "command": "C:\\Program Files\\BurpSuitePro\\jre\\bin\\java.exe",
  "args": [
    "-jar",
    "C:\\Users\\User\\AppData\\Roaming\\BurpSuite\\mcp-proxy\\mcp-proxy-all.jar",
    "--sse-url",
    "http://127.0.0.1:9876"
  ]
}
```

The configuration is merged into the existing `mcpServers` object using `toMutableMap()` to ensure existing configurations for other servers are preserved [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:52-54]().

**Sources:** [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:32-65]()

## Java Path Detection

The `javaPath()` method [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:108-117]() determines the Java executable path from the `java.home` system property. This ensures that the MCP proxy runs using the same Java runtime that is currently powering Burp Suite.

*   **Windows:** Appends `\bin\java.exe` [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:113]().
*   **Unix/macOS/Linux:** Appends `/bin/java` [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:115]().

**Sources:** [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:108-117]()

## Proxy JAR Management

The `ClaudeDesktopProvider` relies on `ProxyJarManager` to provide the location of the `mcp-proxy-all.jar` [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:33](). 

`ProxyJarManager` handles:
1.  **Extraction:** Extracting the proxy JAR from the extension resources to a persistent location on disk [src/main/kotlin/net/portswigger/mcp/providers/ProxyJarManager.kt:40-57]().
2.  **Versioning:** Using SHA-256 hashes stored in a `.version` file to determine if the extracted JAR needs updating [src/main/kotlin/net/portswigger/mcp/providers/ProxyJarManager.kt:33-38]().
3.  **Permissions:** Setting the executable bit on non-Windows systems [src/main/kotlin/net/portswigger/mcp/providers/ProxyJarManager.kt:49-51]().

**Sources:** [src/main/kotlin/net/portswigger/mcp/providers/ProxyJarManager.kt:12-75]()

## Error Handling and Logging

The provider implements error handling for filesystem and configuration issues:

| Scenario | Action | Code |
|----------|--------|------|
| Missing Claude Config Dir | Throws `error("Could not find Claude config path")` | [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:35]() |
| Default Config Write Failure | Logs error and returns `false` | [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:102-105]() |
| Unsupported OS | `configFilePath` returns `null` | [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:75]() |
| Extraction Failure | `ProxyJarManager` throws `RuntimeException` | [src/main/kotlin/net/portswigger/mcp/providers/ProxyJarManager.kt:55]() |

All significant actions, such as the Java path used and successful installation, are logged to the Burp Suite output tab via the `logging` instance [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:39, 62, 100]().

**Sources:** [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:32-106](), [src/main/kotlin/net/portswigger/mcp/providers/ProxyJarManager.kt:53-56]()

---

# Page: Manual Proxy Installation

# Manual Proxy Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/mcp-proxy-all.jar](libs/mcp-proxy-all.jar)
- [src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt](src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt)
- [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt](src/main/kotlin/net/portswigger/mcp/providers/Provider.kt)

</details>



## Purpose and Scope

This document describes the manual proxy installation process provided by the `ManualProxyInstallerProvider` class. This provider extracts the embedded `mcp-proxy-all.jar` file to a user-specified location, enabling custom integration with MCP clients that require Stdio protocol support but cannot use the automatic Claude Desktop installer.

For automatic installation to Claude Desktop, see [Claude Desktop Provider](#4.1). For implementing additional provider types, see [Creating Custom Providers](#4.3).

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:120-149]()

## Overview

The manual proxy installer serves users who need to:
- Configure non-Claude MCP clients.
- Customize the proxy installation location.
- Deploy the proxy JAR to remote systems.
- Understand the manual configuration process for troubleshooting.

The provider implements the `Provider` interface [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:15-20]() and uses a `ProxyJarManager` to access the embedded JAR file packaged within the extension during the build process.

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:120-149](), [libs/mcp-proxy-all.jar:1-11]()

## Provider Implementation

### ManualProxyInstallerProvider Class

The `ManualProxyInstallerProvider` class implements the `Provider` interface with a file chooser-based extraction mechanism:

| Property | Value | Purpose |
|----------|-------|---------|
| `name` | "Proxy jar" | Display name in UI |
| `installButtonText` | "Extract server proxy jar" | Button label in the configuration panel |
| `confirmationText` | `null` | No confirmation dialog required before action |

The class requires two dependencies injected via its constructor:
- `logging: Logging`: Montoya API logging service for operation tracking [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:120]().
- `proxyJarManager: ProxyJarManager`: Provides access to the embedded JAR resource [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:120]().

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:120-124]()

### Extraction Flow

The extraction process bridges the Burp Suite extension environment with the local file system using `JFileChooser`.

```mermaid
sequenceDiagram
    participant UI as "Installation UI"
    participant Provider as "ManualProxyInstallerProvider"
    participant Manager as "ProxyJarManager"
    participant FileChooser as "JFileChooser"
    participant FileSystem as "User File System"
    
    UI->>Provider: install(config)
    Provider->>Manager: getProxyJar()
    Manager-->>Provider: Path to temporary JAR
    
    Provider->>FileChooser: new JFileChooser()
    Provider->>FileChooser: setSelectedFile("mcp-proxy.jar")
    Provider->>FileChooser: showSaveDialog(null)
    
    alt User Cancels
        FileChooser-->>Provider: CANCEL_OPTION
        Provider-->>UI: return null
    end
    
    FileChooser-->>Provider: APPROVE_OPTION + destination
    Provider->>FileSystem: Files.copy(source, dest, REPLACE_EXISTING)
    
    alt Copy Success
        FileSystem-->>Provider: Success
        Provider->>Provider: logging.logToOutput()
        Provider-->>UI: "Extracted proxy jar to {path}"
    end
    
    alt Copy Failure
        FileSystem-->>Provider: Exception
        Provider->>Provider: logging.logToError()
        Provider-->>UI: throws Exception
    end
```

**Extraction Process Steps**:

1. **JAR Retrieval**: `proxyJarManager.getProxyJar()` obtains the path to the embedded JAR file [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:127]().
2. **File Chooser Display**: Creates a `JFileChooser` with a default filename of "mcp-proxy.jar" [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:129-132]().
3. **User Selection**: Waits for the user to select a destination or cancel [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:134]().
4. **File Copy**: Uses `Files.copy()` with `StandardCopyOption.REPLACE_EXISTING` to extract the JAR to the chosen path [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:140]().
5. **Logging**: Logs success or failure to the Montoya logging system [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:141-143]().
6. **Return Message**: Returns a success message string to be displayed in the UI [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:147]().

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:126-149]()

## Using the Extracted JAR

### Proxy Server Architecture

The extracted `mcp-proxy-all.jar` is a standalone Stdio-to-SSE translation proxy. It bridges MCP clients that only support the Stdio protocol to the Burp extension's SSE server.

```mermaid
graph LR
    subgraph "MCP Client Process"
        Client["MCP Client<br/>(e.g. custom AI tool)"]
    end
    
    subgraph "Proxy Process (mcp-proxy-all.jar)"
        StdioInterface["Stdio Interface<br/>(stdin/stdout)"]
        ProxyLogic["net.portswigger.mcp.SseClient"]
        SSEClient["SSE Connection"]
    end
    
    subgraph "Burp Suite Process"
        SSEServer["SSE MCP Server<br/>(Ktor)"]
        McpConfig["McpConfig<br/>(host/port)"]
        Tools["MCP Tools"]
    end
    
    Client <-->|"Stdio Protocol"| StdioInterface
    StdioInterface <--> ProxyLogic
    ProxyLogic <--> SSEClient
    SSEClient <-->|"HTTP SSE"| SSEServer
    SSEServer --- McpConfig
    SSEServer --> Tools
```

The proxy requires:
- A Java runtime (JRE) compatible with the JAR.
- Network access to the Burp MCP server endpoint (configured via `McpConfig` [src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt:14-15]()).
- The `--sse-url` command-line argument.

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:41-49](), [src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt:14-15]()

### Command-Line Configuration

The basic proxy invocation syntax used by providers like `ClaudeDesktopProvider` illustrates how the manual JAR should be invoked:

```bash
java -jar mcp-proxy.jar --sse-url http://127.0.0.1:9876
```

**Parameters**:
| Parameter | Description |
|-----------|-------------|
| `-jar` | Specifies the JAR file to execute. |
| `--sse-url` | The SSE server URL, constructed from `McpConfig.host` and `McpConfig.port` [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:41-48](). |

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:41-49]()

## Error Handling

### Copy Operation Failures

The provider handles file copy exceptions within a `try-catch` block [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:139-146]():

```kotlin
try {
    Files.copy(proxyJarFile, destinationFile.toPath(), StandardCopyOption.REPLACE_EXISTING)
    logging.logToOutput("MCP proxy jar saved successfully to ${destinationFile.absolutePath}")
} catch (ex: Exception) {
    logging.logToError("Failed to save installer: ${ex.message}")
    throw ex
}
```

**Common Failure Scenarios**:
- **Permission Denied**: The user lacks write access to the destination directory.
- **Disk Full**: Insufficient space to write the JAR.
- **File Locked**: The destination file is currently in use by another process.

In these cases, the error is logged to Burp's error log and the exception is re-thrown to trigger a UI error notification.

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:139-146]()

### User Cancellation

If the user closes the `JFileChooser` or clicks "Cancel", the provider detects the `APPROVE_OPTION` state:

```kotlin
if (fileChooser.showSaveDialog(null) != JFileChooser.APPROVE_OPTION) {
    return null
}
```

When this occurs, the method returns `null` [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:135](), signaling to the caller that the installation was aborted without error.

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:134-136]()

---

# Page: Creating Custom Providers

# Creating Custom Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/portswigger/mcp/config/components/InstallationPanel.kt](src/main/kotlin/net/portswigger/mcp/config/components/InstallationPanel.kt)
- [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt](src/main/kotlin/net/portswigger/mcp/providers/Provider.kt)

</details>



This document provides a developer guide for implementing custom `Provider` implementations to support additional AI clients or deployment scenarios. Providers encapsulate the logic for installing and configuring the Burp MCP Server connection in specific client environments.

Sources: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:15-20]()

## Provider Architecture

The provider system implements a plugin architecture where each `Provider` implementation handles installation for a specific client or deployment method. Providers are instantiated and passed to the `InstallationPanel` via the configuration UI.

### Class Hierarchy and Relationships

```mermaid
classDiagram
    class Provider {
        <<interface>>
        +String name
        +String installButtonText
        +String confirmationText?
        +install(McpConfig config) String?
    }
    
    class ClaudeDesktopProvider {
        -Logging logging
        -ProxyJarManager proxyJarManager
        +install(McpConfig config) String
        -configFilePath() Path?
        -javaPath() String
    }
    
    class ManualProxyInstallerProvider {
        -Logging logging
        -ProxyJarManager proxyJarManager
        +install(McpConfig config) String?
    }
    
    class InstallationPanel {
        -List~Provider~ providers
        -handleProviderInstall(Provider provider)
    }
    
    Provider <|.. ClaudeDesktopProvider : "implements"
    Provider <|.. ManualProxyInstallerProvider : "implements"
    InstallationPanel o-- Provider : "manages"
```

**Title: Provider System Architecture**

Sources: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:15-20](), [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:22-118](), [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:120-149](), [src/main/kotlin/net/portswigger/mcp/config/components/InstallationPanel.kt:18-23]()

## Provider Interface

The `Provider` interface defines the contract for all provider implementations:

| Member | Type | Purpose |
|--------|------|---------|
| `name` | `String` | Internal identifier for the provider. |
| `installButtonText` | `String` | The text displayed on the button in the `InstallationPanel`. |
| `confirmationText` | `String?` | Optional text for a `Dialogs.showConfirmDialog`. If `null`, installation starts immediately. |
| `install(config)` | `fun` | Execution logic. Receives `McpConfig` to access `host` and `port`. Returns a success message. |

Sources: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:15-20](), [src/main/kotlin/net/portswigger/mcp/config/components/InstallationPanel.kt:88-98]()

## Implementation Steps

### 1. Create the Provider Class
Implement the interface in `src/main/kotlin/net/portswigger/mcp/providers/`. Most providers require `Logging` for Burp output and `ProxyJarManager` to locate the `mcp-proxy-all.jar`.

```kotlin
class MyCustomProvider(
    private val logging: Logging,
    private val proxyJarManager: ProxyJarManager
) : Provider {
    override val name = "My AI Client"
    override val installButtonText = "Configure My AI Client"
    override val confirmationText = "Modify My AI Client config file?"

    override fun install(config: McpConfig): String {
        val jarPath = proxyJarManager.getProxyJar()
        // logic to update external config
        return "Successfully configured!"
    }
}
```

Sources: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:22-32](), [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:120-127]()

### 2. Implement Installation Logic
The `install` method is executed in a background `thread` by the `InstallationPanel` to avoid freezing the Burp UI.

```mermaid
sequenceDiagram
    participant UI as "InstallationPanel"
    participant Thread as "Background Thread"
    participant P as "CustomProvider"
    participant PJM as "ProxyJarManager"
    participant Log as "Logging"

    UI->>Thread: thread { ... }
    Thread->>P: install(config)
    P->>PJM: getProxyJar()
    PJM-->>P: path/to/mcp-proxy.jar
    Note over P: Update local filesystem config
    P->>Log: logToOutput("Step completed")
    P-->>Thread: "Success Message"
    Thread->>UI: CoroutineScope(Dispatchers.Swing).launch
    UI->>UI: Dialogs.showMessageDialog(...)
```

**Title: Provider Installation Data Flow**

Sources: [src/main/kotlin/net/portswigger/mcp/config/components/InstallationPanel.kt:100-111](), [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:33-62]()

### 3. Register the Provider
Providers are passed into the `InstallationPanel` constructor. This typically happens during extension initialization where the list of available providers is defined.

Sources: [src/main/kotlin/net/portswigger/mcp/config/components/InstallationPanel.kt:18-23]()

## Reference Implementations

### Automated Config Modification: ClaudeDesktopProvider
This provider automates the modification of a JSON configuration file.
- **Path Resolution**: Uses `System.getProperty("os.name")` to find `AppData/Roaming` (Windows), `Library/Application Support` (macOS), or `.config` (Linux). [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:67-76]()
- **JSON Injection**: Uses `kotlinx.serialization.json` to parse the config, inject a new entry under `mcpServers`, and write it back with `prettyPrint = true`. [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:36-60]()
- **Java Runtime**: Detects the current Java path via `System.getProperty("java.home")` to ensure the proxy runs with the same environment as Burp. [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:108-117]()

### Manual File Extraction: ManualProxyInstallerProvider
This provider demonstrates using a file chooser for manual deployment.
- **Interaction**: Uses `JFileChooser` to let the user select a save location. [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:129-132]()
- **File IO**: Uses `Files.copy` to extract the embedded proxy JAR to the user-defined destination. [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:140]()

## UI Integration Details

The `InstallationPanel` handles the lifecycle of the installation process:
1. **Button Creation**: Iterates through the `providers` list and creates a button for each using `Design.createFilledButton`. [src/main/kotlin/net/portswigger/mcp/config/components/InstallationPanel.kt:71-85]()
2. **Confirmation**: If `provider.confirmationText` is present, it triggers `Dialogs.showConfirmDialog`. [src/main/kotlin/net/portswigger/mcp/config/components/InstallationPanel.kt:88-98]()
3. **Execution**: Runs the `install` function inside a `kotlin.concurrent.thread`. [src/main/kotlin/net/portswigger/mcp/config/components/InstallationPanel.kt:100-102]()
4. **Feedback**: Returns results to the Event Dispatch Thread (EDT) using `CoroutineScope(Dispatchers.Swing).launch` to show a `showMessageDialog`. [src/main/kotlin/net/portswigger/mcp/config/components/InstallationPanel.kt:103-121]()

Sources: [src/main/kotlin/net/portswigger/mcp/config/components/InstallationPanel.kt:65-122]()

---

# Page: MCP Tools

# MCP Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/portswigger/mcp/schema/JsonSchema.kt](src/main/kotlin/net/portswigger/mcp/schema/JsonSchema.kt)
- [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt](src/main/kotlin/net/portswigger/mcp/schema/serialization.kt)
- [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt](src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt)
- [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt](src/main/kotlin/net/portswigger/mcp/tools/Tools.kt)
- [src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt](src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt)

</details>



MCP Tools expose Burp Suite functionality to AI clients through the Model Context Protocol. Tools are registered with the MCP server during extension initialization and provide structured interfaces for operations like sending HTTP requests, accessing proxy history, and manipulating Burp Suite configuration.

## Tool Registration Architecture

The `registerTools` extension function in [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:45-46]() registers all tools with the MCP server instance. Tools are defined using a DSL that automatically handles JSON schema generation via `asInputSchema()` [src/main/kotlin/net/portswigger/mcp/schema/JsonSchema.kt:47-63](), parameter deserialization, and response formatting.

**Natural Language to Code Entity Space: Tool Registration**

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Tool["AI Client Tool Call"]
        NL_Schema["Tool Parameters Definition"]
    end

    subgraph "Code Entity Space"
        McpDSL["mcpTool&lt;I&gt; DSL"]
        JsonSchema["KClass&lt;*&gt;.asInputSchema()"]
        ToolHandler["addTool.handler"]
        KotlinDataClass["@Serializable I : Any"]
        LowerSnake["String.toLowerSnakeCase()"]
    end

    NL_Tool -->|Invokes| ToolHandler
    NL_Schema -->|Reflects| KotlinDataClass
    KotlinDataClass -->|Generates JSON Schema| JsonSchema
    McpDSL -->|Registers| ToolHandler
    KotlinDataClass -->|Derives Name| LowerSnake
    LowerSnake -->|Becomes| NL_Tool
```
Sources: [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt:15-43](), [src/main/kotlin/net/portswigger/mcp/schema/JsonSchema.kt:47-63](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:45-47]()

**Tool Categories**

Tools are organized into functional categories:

| Category | Description | Subsection |
|----------|-------------|------------|
| HTTP Request Tools | Send HTTP/1.1 and HTTP/2 requests, create Repeater/Intruder tabs | [HTTP Request Tools](#5.1) |
| Utility Tools | Encoding/decoding (URL, Base64), random string generation | [Utility Tools](#5.2) |
| Configuration Tools | Read/modify Burp configuration, control task engine and proxy intercept | [Configuration Tools](#5.3) |
| History and Data Access | Access proxy history, WebSocket history, scanner issues (Pro) | [History and Data Access Tools](#5.4) |
| Editor Tools | Get/set contents of active message editor | [Editor Tools](#5.5) |

For details on the tool registration DSL and creating custom tools, see page [Tool Registration System](#5.6).

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:45-272]()

## Security and Permission System

Tools implement multiple security layers to protect sensitive operations through configuration flags in `McpConfig` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:16-16]().

**Natural Language to Code Entity Space: Security Flow**

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPerm["User Permission Setting"]
        SecurityLog["Audit Log Output"]
    end

    subgraph "Code Entity Space"
        McpConfig["McpConfig.kt"]
        HttpSec["HttpRequestSecurity.checkHttpRequestPermission()"]
        HistSec["HistoryAccessSecurity.checkHistoryAccessPermission()"]
        CheckFunc["checkHistoryPermissionOrDeny()"]
        LogToOutput["api.logging().logToOutput()"]
    end

    UserPerm -->|Stored in| McpConfig
    McpConfig -->|Checked by| HttpSec
    McpConfig -->|Checked by| HistSec
    HistSec -->|Used in| CheckFunc
    CheckFunc -->|Triggers| LogToOutput
    LogToOutput -->|Visible in| SecurityLog
```
Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:25-35](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:48-54](), [src/main/kotlin/net/portswigger/mcp/security/HistoryAccessSecurity.kt:1-20](), [src/main/kotlin/net/portswigger/mcp/security/HttpRequestSecurity.kt:1-20]()

**Permission Checks by Tool Category**

| Tool Category | Permission Flag | Default | Config Location |
|--------------|----------------|---------|-----------------|
| HTTP Requests | `httpRequestTooling` | false | `McpConfig` |
| History Access | `historyAccessTooling` | false | `McpConfig` |
| Config Editing | `configEditingTooling` | false | `McpConfig` |

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:48-53](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:165-172](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:193-198]()

## Pagination Support

Tools that return large datasets implement pagination to manage response sizes and improve performance. The pagination system uses the `Paginated` interface [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt:156-159]() and `mcpPaginatedTool` DSL functions [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt:71-109]().

**Pagination Implementation Pattern**

Paginated tools follow this pattern:
1. Data classes for history and scanner tools implement the `Paginated` interface (e.g., `GetProxyHttpHistory` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:367-368]()).
2. The `mcpPaginatedTool` DSL function applies `drop(offset).take(count)` to the data sequence [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt:101-101]().
3. Large individual items are truncated to 5000 characters via `truncateIfNeeded()` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:37-43]().

For details on paginated tools, see pages [History and Data Access Tools](#5.4) and [Tool Registration System](#5.6).

Sources: [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt:71-109](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:364-377]()

## Tool Parameter Models

Tools use `@Serializable` Kotlin data classes to define input parameters. The `mcpTool` DSL uses `Json.decodeFromJsonElement` with the class serializer to convert incoming MCP arguments [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt:29-32]().

**Common Parameter Patterns**

| Pattern | Interface | Used By | Purpose |
|---------|-----------|---------|---------|
| HTTP Service | `HttpServiceParams` | HTTP request tools | Target host, port, HTTPS flag [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:289-293]() |
| Pagination | `Paginated` | History/scanner tools | Count and offset for result sets [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt:156-159]() |

The `toMontoyaService()` method in `HttpServiceParams` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:294-296]() converts parameters to Burp's `HttpService` type for API calls.

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:289-377](), [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt:156-159]()

## Tool Invocation Flow

When an AI client invokes a tool via the MCP protocol, the server routes the request to the registered handler.

```mermaid
sequenceDiagram
    participant Client as "AI Client (TestSseMcpClient)"
    participant SDK as "io.modelcontextprotocol.Server"
    participant DSL as "McpTool DSL"
    participant Handler as "Tool Lambda"
    participant Burp as "Montoya API"
    
    Client->>SDK: "callTool(toolName, arguments)"
    SDK->>DSL: "Invoke handler(request)"
    DSL->>DSL: "Json.decodeFromJsonElement(I::class.serializer(), arguments)"
    DSL->>Handler: "execute(deserializedParams)"
    Handler->>Burp: "Perform action (e.g. api.http().sendRequest())"
    Burp-->>Handler: "Response/Result"
    Handler-->>DSL: "Return String/Content"
    DSL-->>SDK: "CallToolResult"
    SDK-->>Client: "Result response"
```
Sources: [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt:25-41](), [src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt:67-74]()

## Tool Limitations and Considerations

1. **Response Size Limits**: History tools truncate large responses to 5000 characters [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:38-39]().
2. **Edition-Specific Tools**: Tools like `get_scanner_issues` check `BurpSuiteEdition.BURP_SUITE_PROFESSIONAL` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:214-215]().
3. **Configuration Protection**: Configuration editing tools require explicit opt-in via `config.configEditingTooling` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:165-170]().
4. **Active Editor Requirement**: Editor tools require an active editor component to be focused in the Burp UI [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:262-264]().

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:38-39](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:165-170](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:214-215](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:262-264]()

---

# Page: HTTP Request Tools

# HTTP Request Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt](src/main/kotlin/net/portswigger/mcp/schema/serialization.kt)
- [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt](src/main/kotlin/net/portswigger/mcp/tools/Tools.kt)
- [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt](src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt)

</details>



This document describes the HTTP request tools exposed by the Burp MCP Server, which allow AI clients to send HTTP/1.1 and HTTP/2 requests through Burp Suite, as well as send requests to specialized tools like Repeater and Intruder. These tools provide programmatic access to Burp's HTTP client functionality via the Model Context Protocol.

For information about encoding/decoding and utility tools, see [Utility Tools](5.2). For tools that access Burp's proxy history, see [History and Data Access Tools](5.4). For details on the tool registration system and DSL, see [Tool Registration System](5.6).

## Overview

The HTTP request tools provide four primary capabilities:

| Tool Name | Purpose | HTTP Version | Security Check |
|-----------|---------|--------------|----------------|
| `send_http1_request` | Send HTTP/1.1 request and return response | HTTP/1.1 | Yes |
| `send_http2_request` | Send HTTP/2 request and return response | HTTP/2 | Yes |
| `create_repeater_tab` | Create a new Repeater tab with request | HTTP/1.1 | No |
| `send_to_intruder` | Send request to Intruder | HTTP/1.1 | No |

All HTTP request tools require target service parameters (hostname, port, HTTPS flag) and implement the `HttpServiceParams` interface for consistent service specification.

**Sources:** [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:46-124]()

## Tool Registration and Data Flow

The following diagram illustrates the flow from a Natural Language request in an AI client to the execution of code within Burp Suite.

### From Natural Language to Code Execution
```mermaid
graph TB
    Client["AI Client<br/>(Claude Desktop)"]
    MCPServer["MCP Server<br/>SSE Endpoint"]
    ToolRegistry["registerTools()<br/>Server.registerTools"]
    
    subgraph "Code Entity Space: Tool Definitions"
        SendHttp1["SendHttp1Request<br/>(data class)"]
        SendHttp2["SendHttp2Request<br/>(data class)"]
        CreateRepeater["CreateRepeaterTab<br/>(data class)"]
        SendIntruder["SendToIntruder<br/>(data class)"]
    end
    
    subgraph "Code Entity Space: Tool Handlers"
        Http1Handler["mcpTool handler<br/>Tools.kt:47-64"]
        Http2Handler["mcpTool handler<br/>Tools.kt:66-115"]
        RepeaterHandler["mcpTool handler<br/>Tools.kt:117-120"]
        IntruderHandler["mcpTool handler<br/>Tools.kt:122-125"]
    end
    
    subgraph "Security Layer"
        HttpSecurity["HttpRequestSecurity<br/>checkHttpRequestPermission"]
    end
    
    subgraph "Burp Montoya API"
        HttpAPI["api.http()<br/>sendRequest()"]
        RepeaterAPI["api.repeater()<br/>sendToRepeater()"]
        IntruderAPI["api.intruder()<br/>sendToIntruder()"]
    end
    
    Client -->|"MCP request"| MCPServer
    MCPServer -->|"routes to"| ToolRegistry
    
    ToolRegistry -->|"registers"| Http1Handler
    ToolRegistry -->|"registers"| Http2Handler
    ToolRegistry -->|"registers"| RepeaterHandler
    ToolRegistry -->|"registers"| IntruderHandler
    
    SendHttp1 -.->|"schema for"| Http1Handler
    SendHttp2 -.->|"schema for"| Http2Handler
    CreateRepeater -.->|"schema for"| RepeaterHandler
    SendIntruder -.->|"schema for"| IntruderHandler
    
    Http1Handler -->|"checkPermission"| HttpSecurity
    Http2Handler -->|"checkPermission"| HttpSecurity
    
    HttpSecurity -->|"if allowed"| Http1Handler
    HttpSecurity -->|"if allowed"| Http2Handler
    
    Http1Handler -->|"HttpRequest.httpRequest()"| HttpAPI
    Http2Handler -->|"HttpRequest.http2Request()"| HttpAPI
    RepeaterHandler -->|"sendToRepeater()"| RepeaterAPI
    IntruderHandler -->|"sendToIntruder()"| IntruderAPI
```

**Sources:** [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:45-125](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:289-331]()

## SendHttp1Request

### Description

The `send_http1_request` tool sends an HTTP/1.1 request through Burp Suite's HTTP client and returns the complete response. This tool performs security checks before sending the request and normalizes line endings to ensure HTTP/1.1 compliance.

### Parameters

```mermaid
classDiagram
    class SendHttp1Request {
        +String content
        +String targetHostname
        +Int targetPort
        +Boolean usesHttps
        +toMontoyaService() HttpService
    }
    
    class HttpServiceParams {
        <<interface>>
        +String targetHostname
        +Int targetPort
        +Boolean usesHttps
        +toMontoyaService() HttpService
    }
    
    SendHttp1Request ..|> HttpServiceParams
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `content` | String | Complete HTTP/1.1 request including method, headers, and body. Line endings will be normalized to `\r\n`. |
| `targetHostname` | String | Target server hostname (e.g., "example.com") |
| `targetPort` | Int | Target server port (e.g., 80, 443) |
| `usesHttps` | Boolean | Whether to use HTTPS (true) or HTTP (false) |

### Implementation Details

The handler performs the following steps:

1. **Security Check**: Calls `HttpRequestSecurity.checkHttpRequestPermission()` with target hostname, port, config, content, and API [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:48-50]().
2. **Line Ending Normalization**: Replaces `\r` with empty strings and then `\n` with `\r\n` to ensure strict CRLF line endings [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:58]().
3. **Request Construction**: Creates `HttpRequest` via `HttpRequest.httpRequest()` using the `toMontoyaService()` helper [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:60]().
4. **Request Execution**: Sends via `api.http().sendRequest(request)` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:61]().
5. **Response Handling**: Returns the response string representation or `"<no response>"` if null [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:63]().

**Sources:** [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:47-64](), [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:162-191]()

## SendHttp2Request

### Description

The `send_http2_request` tool sends an HTTP/2 request through Burp Suite's HTTP client with proper pseudo-header ordering and returns the complete response. HTTP/2 requests use structured headers instead of raw text.

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `pseudoHeaders` | Map<String, String> | HTTP/2 pseudo-headers (`:method`, `:path`, `:scheme`, `:authority`). Keys may be provided with or without leading colon. |
| `headers` | Map<String, String> | Regular HTTP headers (e.g., "User-Agent", "Accept") |
| `requestBody` | String | Request body content (empty string for GET requests) |
| `targetHostname` | String | Target server hostname |
| `targetPort` | Int | Target server port |
| `usesHttps` | Boolean | Whether to use HTTPS |

### Pseudo-Header Ordering

HTTP/2 requires pseudo-headers to appear in a specific order: `:scheme`, `:method`, `:path`, `:authority`. The handler enforces this ordering using a `LinkedHashMap` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:93-107]().

```mermaid
graph LR
    Input["Input pseudo-headers<br/>(any order)"]
    Normalize["Normalize keys<br/>Add ':' prefix if missing"]
    OrderedMap["LinkedHashMap<br/>(preserves order)"]
    
    subgraph "Ordered Insertion Logic"
        Scheme[":scheme"]
        Method[":method"]
        Path[":path"]
        Authority[":authority"]
        Others["Remaining pseudo-headers"]
    end
    
    Output["Ordered header list<br/>(lowercase keys)"]
    
    Input --> Normalize
    Normalize --> OrderedMap
    OrderedMap --> Scheme
    Scheme --> Method
    Method --> Path
    Path --> Authority
    Authority --> Others
    Others --> Output
```

### Implementation Details

1. **Display Request Construction**: Builds a string representation of the HTTP/2 request for the security check [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:67-79]().
2. **Security Check**: Validates permission to send the request [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:81-87]().
3. **Pseudo-Header Normalization**: Ensures correct order and adds `:` prefix if missing [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:91-107]().
4. **Header List Construction**: Combines pseudo-headers and regular headers into a list of `HttpHeader` objects with lowercased names [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:109]().
5. **Request Execution**: Sends via `api.http().sendRequest(request, HttpMode.HTTP_2)` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:111-112]().

**Sources:** [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:66-115](), [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:223-276](), [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:308-351]()

## CreateRepeaterTab

### Description

The `create_repeater_tab` tool creates a new tab in Burp Suite's Repeater tool with the specified HTTP request. This does not send the request immediately; it only populates a Repeater tab for manual review and modification by the user.

### Implementation

```kotlin
val request = HttpRequest.httpRequest(toMontoyaService(), content)
api.repeater().sendToRepeater(request, tabName)
```

The Montoya API method `sendToRepeater()` creates the tab and returns immediately. The user can then manually send the request or modify it within Burp Suite's Repeater interface.

**Sources:** [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:117-120](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:316-322]()

## SendToIntruder

### Description

The `send_to_intruder` tool sends an HTTP request to Burp Suite's Intruder tool, creating a new Intruder tab with the specified request. Like `create_repeater_tab`, this does not execute an attack; it prepares the request for manual configuration and execution by the user.

### Implementation

```kotlin
val request = HttpRequest.httpRequest(toMontoyaService(), content)
api.intruder().sendToIntruder(request, tabName)
```

Users can mark attack positions in the `content` parameter using Burp's standard `§` markers, then configure payloads and attack options within Intruder.

**Sources:** [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:122-125](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:325-331]()

## Security Model

### HTTP Request Security Checks

The `send_http1_request` and `send_http2_request` tools implement security checks via `HttpRequestSecurity.checkHttpRequestPermission()`. This security layer prevents unauthorized or unintended requests from being sent through Burp Suite.

### Security Mapping
The following diagram bridges the user-facing security concepts to the internal code implementation.

```mermaid
graph TD
    UserConfig["User Config UI<br/>(MCP Tab)"]
    SecurityLogic["HttpRequestSecurity.kt"]
    ToolCode["Tools.kt"]

    subgraph "McpConfig Entity"
        ReqApproval["requireHttpRequestApproval<br/>(Boolean)"]
        AutoApprove["autoApproveTargets<br/>(String)"]
    end

    subgraph "Execution Logic"
        CheckPerm["checkHttpRequestPermission()"]
        McpTool["mcpTool handler"]
    end

    UserConfig -->|"sets"| ReqApproval
    UserConfig -->|"sets"| AutoApprove
    ToolCode -->|"calls"| CheckPerm
    CheckPerm -->|"reads"| ReqApproval
    CheckPerm -->|"reads"| AutoApprove
    
    CheckPerm -->|"if denied"| ReturnDenied["Return 'Send HTTP request denied'"]
    CheckPerm -->|"if allowed"| ExecuteRequest["api.http().sendRequest()"]
```

### Security Configuration

The security system is configured through `McpConfig` (see [Configuration System](2.3)) with the following flags:

| Flag | Purpose |
|------|---------|
| `requireHttpRequestApproval` | Whether to prompt user for approval before sending HTTP requests |
| `autoApproveTargets` | Comma-separated list of hostname:port pairs that bypass approval |

When a request is denied, the tool returns the message `"Send HTTP request denied by Burp Suite"` and logs to Burp's output [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:51-53]().

**Sources:** [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:48-54](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:81-87](), [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:57-70]()

## HttpServiceParams Interface

All HTTP request tools implement the `HttpServiceParams` interface, which provides a consistent way to specify target service details:

```kotlin
interface HttpServiceParams {
    val targetHostname: String
    val targetPort: Int
    val usesHttps: Boolean

    fun toMontoyaService(): HttpService = 
        HttpService.httpService(targetHostname, targetPort, usesHttps)
}
```

This interface ensures all HTTP tools have consistent service parameters and provides a helper to convert parameters to Burp's `HttpService` object [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:289-313]().

**Sources:** [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:289-313]()

## Test Coverage

The HTTP request tools have comprehensive test coverage in `ToolsKtTest.kt`:

- **Line Ending Normalization**: Verifies that `\n` is converted to `\r\n` [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:162-191]().
- **Null Response Handling**: Confirms tools return `"<no response>"` when the API returns null [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:194-220](), [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:279-305]().
- **HTTP/2 Pseudo-Header Ordering**: Validates correct order (`:scheme`, `:method`, `:path`, `:authority`) [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:308-351]().

**Sources:** [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:156-352]()

---

# Page: Utility Tools

# Utility Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt](src/main/kotlin/net/portswigger/mcp/schema/serialization.kt)
- [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt](src/main/kotlin/net/portswigger/mcp/tools/Tools.kt)
- [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt](src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt)

</details>



This page documents the utility tools provided by the Burp MCP Server. These tools offer essential encoding, decoding, and string generation functionality that can be accessed by AI clients through the Model Context Protocol (MCP).

## Overview

Utility tools provide fundamental string manipulation capabilities commonly needed during security testing. These tools directly leverage Burp Suite's built-in `Utilities` API to perform operations such as URL encoding/decoding, Base64 encoding/decoding, and random string generation.

### Tool-to-Code Mapping
The following diagram bridges the Natural Language tool names used by AI clients to the specific Kotlin classes and Burp API interfaces.

```mermaid
graph TD
    subgraph "Natural Language Space (AI Client)"
        AI_URL_E["url_encode"]
        AI_URL_D["url_decode"]
        AI_B64_E["base64_encode"]
        AI_B64_D["base64_decode"]
        AI_RAND["generate_random_string"]
    end
    
    subgraph "Code Entity Space (net.portswigger.mcp.tools)"
        Class_UE["UrlEncode (data class)"]
        Class_UD["UrlDecode (data class)"]
        Class_BE["Base64Encode (data class)"]
        Class_BD["Base64Decode (data class)"]
        Class_GRS["GenerateRandomString (data class)"]
    end
    
    subgraph "Burp Montoya API (burp.api.montoya.utilities)"
        API_URL["URLUtils"]
        API_B64["Base64Utils"]
        API_RAND["RandomUtils"]
    end
    
    AI_URL_E -.-> Class_UE
    AI_URL_D -.-> Class_UD
    AI_B64_E -.-> Class_BE
    AI_B64_D -.-> Class_BD
    AI_RAND -.-> Class_GRS
    
    Class_UE & Class_UD --> API_URL
    Class_BE & Class_BD --> API_B64
    Class_GRS --> API_RAND
```
Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:127-145](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:291-304]()

## Available Utility Tools

The following utility tools are registered within the `Server.registerTools` function:

| Tool Name | Description | Parameters | Implementation Source |
|-----------|-------------|------------|-----------------------|
| `url_encode` | URL encodes the input string | `content`: String | [Tools.kt:127-129]() |
| `url_decode` | URL decodes the input string | `content`: String | [Tools.kt:131-133]() |
| `base64_encode` | Base64 encodes the input string | `content`: String | [Tools.kt:135-137]() |
| `base64_decode` | Base64 decodes the input string | `content`: String | [Tools.kt:139-141]() |
| `generate_random_string` | Generates a random string of specified length and character set | `length`: Int, `characterSet`: String | [Tools.kt:143-145]() |

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:127-145]()

## Implementation Details

The utility tools are implemented using the `mcpTool` DSL, which handles the registration and schema generation for the MCP server.

### URL and Base64 Utilities
These tools act as thin wrappers around the `api.utilities()` methods provided by the Montoya API.

```mermaid
sequenceDiagram
    participant AI as "MCP Client"
    participant MCP as "Server.registerTools"
    participant Burp as "MontoyaApi.utilities()"
    
    Note over AI, Burp: URL Encoding Flow
    AI->>MCP: callTool("url_encode", {content: "foo bar"})
    MCP->>Burp: urlUtils().encode("foo bar")
    Burp-->>MCP: "foo+bar"
    MCP-->>AI: Result("foo+bar")

    Note over AI, Burp: Base64 Decoding Flow
    AI->>MCP: callTool("base64_decode", {content: "SGVsbG8="})
    MCP->>Burp: base64Utils().decode("SGVsbG8=")
    Burp-->>MCP: ByteArray
    Note right of MCP: Calls .toString() on ByteArray
    MCP-->>AI: Result("Hello")
```
Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:127-141]()

### Random String Generation
The `generate_random_string` tool utilizes `RandomUtils` to produce strings based on client-provided constraints.

```kotlin
mcpTool<GenerateRandomString>("Generates a random string of specified length and character set") {
    api.utilities().randomUtils().randomString(length, characterSet)
}
```
Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:143-145]()

## Data Structures

The parameters for these tools are defined as `@Serializable` data classes. These classes determine the JSON schema exposed to the AI client.

| Class Name | Fields | Purpose |
|------------|--------|---------|
| `UrlEncode` | `content: String` | Parameters for `url_encode` |
| `UrlDecode` | `content: String` | Parameters for `url_decode` |
| `Base64Encode` | `content: String` | Parameters for `base64_encode` |
| `Base64Decode` | `content: String` | Parameters for `base64_decode` |
| `GenerateRandomString` | `length: Int`, `characterSet: String` | Parameters for `generate_random_string` |

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:291-304]()

## Testing Utility Tools

Utility tools are validated in `ToolsKtTest.kt` using a `TestSseMcpClient` to simulate real MCP protocol interactions.

### Test Coverage Example
The tests verify that the tools correctly interface with the mocked Montoya API utilities:

- **URL Utils**: Verified in `HttpToolsTests` (e.g., handling line endings) and dedicated utility tests. [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:161-185]()
- **Mocking Strategy**: The `Utilities` interface and its sub-utilities (`URLUtils`, `Base64Utils`, `RandomUtils`) are mocked during setup to ensure tool logic correctly passes parameters to Burp. [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:17-20]()

Sources: [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:17-20](), [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:45-159]()

---

# Page: Configuration Tools

# Configuration Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt](src/main/kotlin/net/portswigger/mcp/schema/serialization.kt)
- [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt](src/main/kotlin/net/portswigger/mcp/tools/Tools.kt)
- [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt](src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt)

</details>



This page documents the Configuration Tools provided by the Burp MCP Server, which enable AI clients to view and modify Burp Suite's configuration settings through the Model Context Protocol (MCP). These tools provide programmatic access to Burp Suite's project and user options, as well as control over specific operational states like proxy interception and task execution.

## Overview

Configuration Tools allow AI clients to interact with Burp Suite's settings and operational states. They are registered within the `Server.registerTools` function [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:45-45](). These tools can be divided into two categories:

1.  **Configuration Access Tools**: Tools that retrieve or modify Burp Suite's configuration options via JSON.
2.  **Operational State Tools**: Tools that control specific operational states within Burp Suite, such as the Proxy interceptor or the Task Execution Engine.

### Natural Language to Code Mapping: Configuration Entities

The following diagram maps natural language concepts used by AI clients to the specific code entities and Burp API calls used in the implementation.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NL_Project["'Project Options'"]
        NL_User["'User Options'"]
        NL_Engine["'Task Engine'"]
        NL_Intercept["'Proxy Intercept'"]
    end

    subgraph "Code Entity Space (net.portswigger.mcp.tools)"
        tool_project["mcpTool&lt;SetProjectOptions&gt;"]
        tool_user["mcpTool&lt;SetUserOptions&gt;"]
        tool_engine["mcpTool&lt;SetTaskExecutionEngineState&gt;"]
        tool_intercept["mcpTool&lt;SetProxyInterceptState&gt;"]
    end

    subgraph "Burp API Space (burp.api.montoya)"
        api_suite["api.burpSuite()"]
        api_proxy["api.proxy()"]
    end

    NL_Project --> tool_project
    NL_User --> tool_user
    NL_Engine --> tool_engine
    NL_Intercept --> tool_intercept

    tool_project -->|"importProjectOptionsFromJson"| api_suite
    tool_user -->|"importUserOptionsFromJson"| api_suite
    tool_engine -->|"taskExecutionEngine().setState"| api_suite
    tool_intercept -->|"setIntercept"| api_proxy
```

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:147-212]()

## Configuration Access Tools

These tools allow AI clients to export and import Burp Suite's configuration in JSON format.

### Exporting Configuration

| Tool Name | Description | API Implementation |
| :--- | :--- | :--- |
| `output_project_options` | Outputs current project-level configuration in JSON format. [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:148-152]() | `api.burpSuite().exportProjectOptionsAsJson()` |
| `output_user_options` | Outputs current user-level configuration in JSON format. [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:155-159]() | `api.burpSuite().exportUserOptionsAsJson()` |

### Importing Configuration

| Tool Name | Parameter Class | Logic |
| :--- | :--- | :--- |
| `set_project_options` | `SetProjectOptions` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:307-308]() | Merges provided JSON with existing project config if `config.configEditingTooling` is enabled. [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:164-173]() |
| `set_user_options` | `SetUserOptions` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:310-311]() | Merges provided JSON with existing user config if `config.configEditingTooling` is enabled. [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:176-185]() |

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:147-185]()

## Operational State Tools

These tools control the execution state of Burp Suite's background tasks and the Proxy's interception capability.

### Task Execution Engine
The `set_task_execution_engine_state` tool [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:198-205]() takes a `SetTaskExecutionEngineState` parameter. It uses the `api.burpSuite().taskExecutionEngine()` to transition the engine between `RUNNING` and `PAUSED` states [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:4-5]().

### Proxy Interception
The `set_proxy_intercept_state` tool [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:207-212]() takes a `SetProxyInterceptState` parameter. It calls `api.proxy().setIntercept(intercepting)` to toggle whether Burp intercepts requests in the Proxy [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:211-211]().

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:198-212]()

## Security and Permissions

Configuration modification is restricted by the `configEditingTooling` flag defined in the `McpConfig` class [src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt:23-23]().

### Permission Check Flow

```mermaid
sequenceDiagram
    participant AI as "AI Client"
    participant Tool as "SetProjectOptions Tool"
    participant Config as "McpConfig"
    participant Burp as "Burp Suite API"

    AI->>Tool: call(json)
    Tool->>Config: get configEditingTooling
    Config-->>Tool: Boolean
    
    alt is true
        Tool->>Burp: importProjectOptionsFromJson(json)
        Tool-->>AI: "Project configuration has been applied"
    else is false
        Tool-->>AI: "User has disabled configuration editing..."
    end
```

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:161-173](), [src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt:23-23]()

## Data Structures

The following `@Serializable` classes define the schema for the configuration tools' parameters.

| Class Name | Fields | Purpose |
| :--- | :--- | :--- |
| `SetProjectOptions` | `json: String` | Payload for importing project settings. [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:308-308]() |
| `SetUserOptions` | `json: String` | Payload for importing user settings. [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:311-311]() |
| `SetTaskExecutionEngineState` | `running: Boolean` | Desired state for the task engine. [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:314-314]() |
| `SetProxyInterceptState` | `intercepting: Boolean` | Desired state for proxy interception. [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:317-317]() |

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:307-317]()

---

# Page: History and Data Access Tools

# History and Data Access Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt](src/main/kotlin/net/portswigger/mcp/schema/serialization.kt)
- [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt](src/main/kotlin/net/portswigger/mcp/tools/Tools.kt)
- [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt](src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt)

</details>



This document covers MCP tools that provide AI clients with read access to Burp Suite's historical data, including proxy HTTP history, WebSocket history, and scanner issues. These tools enable AI clients to query and analyze captured traffic and identified security issues.

For tools that send new HTTP requests or create Repeater/Intruder tabs, see [HTTP Request Tools](#5.1). For configuration manipulation tools, see [Configuration Tools](#5.3).

## Overview

The history and data access tools expose Burp Suite's accumulated data through the MCP protocol. All of these tools implement pagination to handle large datasets efficiently. Access to history data is controlled by permission flags configured in the MCP tab, preventing unauthorized access to potentially sensitive captured traffic.

The following tools are available:
- `get_proxy_http_history` - Retrieves HTTP proxy history with pagination
- `get_proxy_http_history_regex` - Filters HTTP history by regex pattern
- `get_proxy_websocket_history` - Retrieves WebSocket proxy history with pagination
- `get_proxy_websocket_history_regex` - Filters WebSocket history by regex pattern
- `get_scanner_issues` - Retrieves scanner-identified issues (Burp Professional only)

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:186-239]()

## Tool Execution Architecture

```mermaid
sequenceDiagram
    participant Client as "AI Client"
    participant Server as "Server (MCP)"
    participant Security as "HistoryAccessSecurity"
    participant Config as "McpConfig"
    participant API as "MontoyaApi"
    participant Proxy as "api.proxy()"
    participant Serializer as "serialization.kt"
    
    Client->>Server: "call_tool(get_proxy_http_history)"
    Server->>Security: "checkHistoryAccessPermission(HTTP_HISTORY, config)"
    Security->>Config: "read permission flags"
    
    alt Permission Denied
        Config-->>Security: "requireHistoryAccessApproval=true"
        Security-->>Server: "false"
        Server-->>Client: "HTTP history access denied"
    else Permission Granted
        Config-->>Security: "_alwaysAllowHttpHistory=true"
        Security-->>Server: "true"
        Server->>API: "api.logging().logToOutput(...)"
        Server->>Proxy: "api.proxy().history()"
        Proxy-->>Server: "List<ProxyHttpRequestResponse>"
        Server->>Server: "apply pagination (count, offset)"
        loop For Each Item
            Server->>Serializer: "ProxyHttpRequestResponse.toSerializableForm()"
            Serializer-->>Server: "HttpRequestResponse (Data Class)"
            Server->>Server: "truncateIfNeeded(JSON)"
        end
        Server-->>Client: "JSON array of history items"
    end
```

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:25-35](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:192-201](), [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt:47-53]()

## Proxy HTTP History Tools

### get_proxy_http_history

This tool retrieves items from Burp's proxy HTTP history with pagination support. The tool returns serialized HTTP request-response pairs captured by the proxy.

**Data Class**: `GetProxyHttpHistory` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:367]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `count` | `Int` | Maximum number of items to return |
| `offset` | `Int` | Starting position in the history |

**Implementation**: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:192-201]()

The tool:
1. Checks `HistoryAccessType.HTTP_HISTORY` permission via `checkHistoryPermissionOrDeny` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:25-35]()
2. Calls `api.proxy().history()` to retrieve all proxy history items [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:198]()
3. Converts the list to a sequence for lazy evaluation [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:198]()
4. Maps each `ProxyHttpRequestResponse` to serialized form via `toSerializableForm()` [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt:47-53]()
5. Applies truncation if the JSON exceeds 5000 characters [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:200]()
6. Applies pagination via the `mcpPaginatedTool` DSL [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:192]()

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:192-201](), [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt:47-53]()

### get_proxy_http_history_regex

This tool filters proxy HTTP history by a regex pattern before returning results. The regex is compiled and passed to Burp's filtering API.

**Data Class**: `GetProxyHttpHistoryRegex` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:370]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `regex` | `String` | Regular expression pattern to match |
| `count` | `Int` | Maximum number of items to return |
| `offset` | `Int` | Starting position in the filtered results |

**Implementation**: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:203-214]()

The tool uses `api.proxy().history { it.contains(compiledRegex, false) }` to filter items before serialization. This filtering occurs at the Montoya API level, allowing efficient pattern matching against request/response content.

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:203-214]()

## Proxy WebSocket History Tools

### get_proxy_websocket_history

Retrieves WebSocket messages captured by the proxy. WebSocket history is stored separately from HTTP history in Burp Suite.

**Data Class**: `GetProxyWebsocketHistory` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:373]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `count` | `Int` | Maximum number of items to return |
| `offset` | `Int` | Starting position in the history |

**Implementation**: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:216-226]()

The tool:
1. Checks `HistoryAccessType.WEBSOCKET_HISTORY` permission [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:217]()
2. Calls `api.proxy().webSocketHistory()` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:223]()
3. Serializes each WebSocket message via `toSerializableForm()` which maps `ProxyWebSocketMessage` to a `WebSocketMessage` data class [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt:55-65]()
4. Applies truncation and pagination [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:225]()

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:216-226](), [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt:55-65]()

### get_proxy_websocket_history_regex

Filters WebSocket history by regex pattern, similar to the HTTP history regex tool.

**Data Class**: `GetProxyWebsocketHistoryRegex` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:375]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `regex` | `String` | Regular expression pattern to match |
| `count` | `Int` | Maximum number of items to return |
| `offset` | `Int` | Starting position in the filtered results |

**Implementation**: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:228-239]()

Uses `api.proxy().webSocketHistory { it.contains(compiledRegex, false) }` for filtering.

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:228-239]()

## Scanner Issues Tool

### get_scanner_issues

Retrieves security issues identified by Burp Scanner. This tool is only registered when running Burp Suite Professional edition.

**Data Class**: `GetScannerIssues` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:364]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `count` | `Int` | Maximum number of issues to return |
| `offset` | `Int` | Starting position in the issue list |

**Implementation**: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:186-190]()

```kotlin
if (api.burpSuite().version().edition() == BurpSuiteEdition.PROFESSIONAL) {
    mcpPaginatedTool<GetScannerIssues>("Displays information about issues identified by the scanner") {
        api.siteMap().issues().asSequence().map { Json.encodeToString(it.toSerializableForm()) }
    }
}
```

The tool accesses `api.siteMap().issues()` and uses `AuditIssue.toSerializableForm()` to convert `AuditIssue` objects into `IssueDetails` data classes, including severity, confidence, and associated request/responses.

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:186-190](), [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt:10-37]()

## Pagination System

```mermaid
graph TB
    Client["AI Client Request"]
    PaginatedTool["mcpPaginatedTool DSL"]
    Paginated["Paginated Interface"]
    DataClass["Tool Data Class<br/>(GetProxyHttpHistory,<br/>GetScannerIssues, etc)"]
    Sequence["Sequence (String)"]
    Drop["sequence.drop(offset)"]
    Take["take(count)"]
    Join["joinToString"]
    Response["Tool Response"]
    
    Client -->|"count=50, offset=100"| PaginatedTool
    PaginatedTool --> DataClass
    DataClass -.->|"implements"| Paginated
    Paginated -.->|"defines count,<br/>offset properties"| DataClass
    PaginatedTool -->|"executes lambda"| Sequence
    Sequence --> Drop
    Drop -->|"skip first offset items"| Take
    Take -->|"take count items"| Join
    Join -->|"newline-separated"| Response
    Response --> Client
    
    Note1["If offset >= total:<br/>return 'Reached end of items'"]
    Take -.-> Note1
```

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:364-377](), [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:688-754]()

### Paginated Interface

All paginated history tools implement a standard pattern where the tool data class includes `count` and `offset` parameters. The `mcpPaginatedTool` DSL handles the pagination logic automatically. The lambda provided to `mcpPaginatedTool` returns a `Sequence<String>`, allowing lazy evaluation.

**Pagination Behavior**:
- The sequence is processed with `.drop(offset).take(count)`
- Items are joined with newlines: `.joinToString("\n")`
- If `offset >= total items`, the system returns `"Reached end of items"`
- Large sequences are evaluated lazily to avoid memory issues

Sources: [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:719-753](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:192-239]()

## Security and Permissions

```mermaid
graph TB
    Tool["History/Data Access Tool"]
    CheckPerm["checkHistoryPermissionOrDeny()"]
    Security["HistoryAccessSecurity"]
    Config["McpConfig"]
    
    Tool --> CheckPerm
    CheckPerm --> Security
    Security -->|"checkHistoryAccessPermission()"| Config
    
    subgraph "McpConfig Properties"
        RequireApproval["requireHistoryAccessApproval"]
        AlwaysAllowHTTP["_alwaysAllowHttpHistory"]
        AlwaysAllowWS["_alwaysAllowWebSocketHistory"]
    end
    
    Config --> RequireApproval
    Config --> AlwaysAllowHTTP
    Config --> AlwaysAllowWS
    
    Decision{"Permission Check"}
    Security --> Decision
    
    Decision -->|"Denied"| Denied["Return false<br/>Log access denied"]
    Decision -->|"Granted"| Granted["Return true<br/>Log access granted"]
    
    Denied --> ToolReturn["Return denial message"]
    Granted --> Execute["Execute data retrieval"]
```

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:25-35](), [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:57-70]()

### Permission Check Function

The `checkHistoryPermissionOrDeny` function is a helper that wraps the security check and logging:

[src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:25-35]()

```kotlin
private suspend fun checkHistoryPermissionOrDeny(
    accessType: HistoryAccessType, config: McpConfig, api: MontoyaApi, logMessage: String
): Boolean {
    val allowed = HistoryAccessSecurity.checkHistoryAccessPermission(accessType, config)
    if (!allowed) {
        api.logging().logToOutput("MCP $logMessage access denied")
        return false
    }
    api.logging().logToOutput("MCP $logMessage access granted")
    return true
}
```

### HistoryAccessType Enum

Two distinct history types require separate permissions:
- `HistoryAccessType.HTTP_HISTORY` - For HTTP proxy history
- `HistoryAccessType.WEBSOCKET_HISTORY` - For WebSocket proxy history

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:18-19]()

### Permission Configuration

The security system checks `McpConfig` flags:

| Configuration Flag | Purpose |
|-------------------|---------|
| `requireHistoryAccessApproval` | If `true`, requires explicit approval for history access |
| `_alwaysAllowHttpHistory` | If `true`, bypasses approval for HTTP history |
| `_alwaysAllowWebSocketHistory` | If `true`, bypasses approval for WebSocket history |

Sources: [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:61-63]()

## Data Serialization and Truncation

### Serialization

All history items are converted to JSON using the `toSerializableForm()` extension function, which transforms Montoya API objects into serializable data classes:

- `ProxyHttpRequestResponse` → `HttpRequestResponse` [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt:47-53]()
- `ProxyWebSocketMessage` → `WebSocketMessage` [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt:55-65]()
- `AuditIssue` → `IssueDetails` [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt:10-37]()

### Truncation

The `truncateIfNeeded` function prevents excessively large responses from overwhelming the MCP protocol:

[src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:37-43]()

```kotlin
private fun truncateIfNeeded(serialized: String): String {
    return if (serialized.length > 5000) {
        serialized.substring(0, 5000) + "... (truncated)"
    } else {
        serialized
    }
}
```

Each serialized item is checked against a 5000-character limit. If exceeded, the string is truncated with a `"... (truncated)"` suffix.

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:37-43](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:200]()

---

# Page: Editor Tools

# Editor Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt](src/main/kotlin/net/portswigger/mcp/schema/serialization.kt)
- [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt](src/main/kotlin/net/portswigger/mcp/tools/Tools.kt)
- [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt](src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt)

</details>



This page documents the Editor Tools exposed by the Burp MCP Server extension. These tools enable AI clients to programmatically read and write content in Burp Suite's message editors through the Model Context Protocol (MCP). For information about other tool categories, see [HTTP Request Tools](5.1), [Utility Tools](5.2), [Configuration Tools](5.3), and [History and Data Access Tools](5.4).

## Overview

The Editor Tools provide AI clients with the ability to interact with the currently active message editor in Burp Suite. These tools detect which text editor has keyboard focus and allow the AI to read or modify its contents. This capability enables AI assistants to help users edit HTTP requests, responses, or other text-based content directly within Burp Suite's interface.

The editor detection mechanism uses Java's `KeyboardFocusManager` to identify the currently focused component and verifies it is a `JTextArea` within the Burp Suite window.

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:1053-1065](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:1067-1080]()

## Available Tools

| Tool Name | Description | Parameters |
|-----------|-------------|------------|
| `get_active_editor_contents` | Returns the text content of the currently active editor | None |
| `set_active_editor_contents` | Sets the text content of the currently active editor | `text`: String |

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:1053-1065]()

## Tool Implementations

### get_active_editor_contents

This tool retrieves the text content from whichever message editor currently has keyboard focus in Burp Suite.

#### Behavior

```mermaid
flowchart TD
    Start["get_active_editor_contents invoked"]
    GetEditor["Call getActiveEditor(api)"]
    CheckNull{"Editor found?"}
    ReturnText["Return editor.text"]
    ReturnError["Return '<No active editor>'"]
    
    Start --> GetEditor
    GetEditor --> CheckNull
    CheckNull -->|"Yes"| ReturnText
    CheckNull -->|"No"| ReturnError
```

#### Return Values

| Condition | Return Value |
|-----------|-------------|
| Editor found | The text content of the editor as a string |
| No editor found | The string `"<No active editor>"` |

The tool returns successfully in both cases; there are no error conditions that cause the tool to fail. If no editor is currently active, the tool simply returns a message indicating this state.

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:1053-1056](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:1067-1080]()

### set_active_editor_contents

This tool sets the text content of whichever message editor currently has keyboard focus in Burp Suite.

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | String | The text to set in the editor |

```mermaid
flowchart TD
    start["set_active_editor_contents"]
    getEditor["getActiveEditor(api)"]
    checkNull["Editor != null?"]
    checkEditable["editor.isEditable?"]
    setText["editor.text = text"]
    success["Return success message"]
    noEditor["Return &lt;No active editor&gt;"]
    notEditable["Return &lt;Current editor is not editable&gt;"]
    
    start --> getEditor
    getEditor --> checkNull
    checkNull -->|"Yes"| checkEditable
    checkNull -->|"No"| noEditor
    checkEditable -->|"Yes"| setText
    checkEditable -->|"No"| notEditable
    setText --> success
```

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:1058-1065](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:1067-1080]()

#### Implementation Details

The active editor tools use Java's `KeyboardFocusManager` to determine which component currently has focus, and then check if it's a text area within Burp's window:

```mermaid
graph TD
    subgraph "getActiveEditor Function"
        getFrame["Get Burp Suite frame"]
        getFocus["Get current focus owner"]
        checkInBurp["Check if component is in Burp window"]
        checkIsTextArea["Check if component is JTextArea"]
        returnEditor["Return text area"]
        returnNull["Return null"]
    end
    
    getFrame --> getFocus
    getFocus --> checkInBurp
    checkInBurp -->|"Yes"| checkIsTextArea
    checkInBurp -->|"No"| returnNull
    checkIsTextArea -->|"Yes"| returnEditor
    checkIsTextArea -->|"No"| returnNull
```

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:1067-1080]()

## Data Models

The Editor Tools use the following data models to define their parameters and map to code entities:

### SetActiveEditorContents

```kotlin
@Serializable
data class SetActiveEditorContents(val text: String)
```

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:1113]()

### Logical Mapping to Code Entities

The following diagram bridges the Natural Language concepts to the specific classes and functions in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        N1["Get Active Editor"]
        N2["Set Active Editor"]
    end

    subgraph "Code Entity Space"
        C1["getActiveEditor(api: MontoyaApi)"]
        C2["mcpTool<SetActiveEditorContents>"]
        C3["KeyboardFocusManager.getCurrentKeyboardFocusManager()"]
        C4["JTextArea"]
    end

    N1 --> C1
    N2 --> C2
    C1 --> C3
    C1 --> C4
    C2 --> C1
```

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:1053-1080]()

## Tool Registration

Editor Tools are registered with the MCP server during the server initialization through the `registerTools` function. Each tool is registered using the `mcpTool` extension function, which creates a mapping between the tool name (in snake_case) and the implementation function.

```mermaid
graph TD
    subgraph "Tool Registration Flow"
        register["Server.registerTools(api, config)"]
        getEditor["Register get_active_editor_contents"]
        setEditor["Register set_active_editor_contents"]
    end
    
    register --> getEditor
    register --> setEditor
```

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:45](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:1053-1065]()

## Usage Examples

### Getting Editor Contents

To get the content of the active editor, an AI client would make a simple call without parameters:

```json
{}
```

### Setting Editor Contents

To set the content of the active editor, an AI client would call:

```json
{
  "text": "GET /updated-path HTTP/1.1\r\nHost: example.com\r\n\r\n"
}
```

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:1053-1065]()

## Testing

The Editor Tools are tested using mock objects and UI component simulation. Tests verify that:
- Editor content can be retrieved when a `JTextArea` has focus.
- Editor content can be updated if the component is editable.
- Proper error messages are returned when no editor is focused.

Tests in `ToolsKtTest` utilize `mockk` to handle the `MontoyaApi` and `JTextArea` interactions.

Sources: [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:662-672]()

---

# Page: Tool Registration System

# Tool Registration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/portswigger/mcp/schema/JsonSchema.kt](src/main/kotlin/net/portswigger/mcp/schema/JsonSchema.kt)
- [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt](src/main/kotlin/net/portswigger/mcp/schema/serialization.kt)
- [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt](src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt)
- [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt](src/main/kotlin/net/portswigger/mcp/tools/Tools.kt)
- [src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt](src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt)

</details>



The Tool Registration System provides a type-safe DSL for exposing Burp Suite functionality as MCP tools that AI clients can invoke. The system automatically handles parameter deserialization, JSON schema generation, error handling, and response formatting.

## Overview

The registration system is implemented through extension functions on the MCP SDK's `Server` class. These extensions provide a declarative DSL that converts Kotlin data classes into MCP tool definitions with automatically generated JSON schemas.

**Architecture Diagram: Tool Registration and Execution Flow**

```mermaid
flowchart TB
    DataClass["@Serializable Data Class<br/>(e.g., UrlEncode)"]
    DSL["mcpTool&lt;T&gt; DSL"]
    Schema["JSON Schema Generator<br/>asInputSchema()"]
    Registry["Server.addTool()"]
    Handler["Tool Handler Lambda"]
    
    DataClass -->|"Type parameter"| DSL
    DSL -->|"Generates schema via"| Schema
    Schema -->|"Creates Tool.Input"| Registry
    DSL -->|"Wraps in CallToolResult"| Handler
    Handler -->|"Registered with"| Registry
    
    subgraph "Runtime Execution"
        Request["CallToolRequest"]
        Deserialize["Json.decodeFromJsonElement()"]
        Execute["Handler Lambda Execution"]
        Result["CallToolResult"]
        
        Request -->|"arguments: JsonElement"| Deserialize
        Deserialize -->|"Instance of T"| Execute
        Execute -->|"Returns content"| Result
    end
    
    Registry -.->|"Handles requests"| Request
```

Sources: [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt:15-43](), [src/main/kotlin/net/portswigger/mcp/schema/JsonSchema.kt:47-63]()

## The mcpTool DSL

The `mcpTool` DSL is implemented as a set of inline extension functions on `Server` that use Kotlin reified type parameters to capture parameter type information at compile time.

### mcpTool Variants

The DSL provides multiple overloads to support different return types:

| Variant | Return Type | Wrapper Behavior | Use Case |
|---------|-------------|------------------|----------|
| `mcpTool<I>` | `List<PromptMessageContent>` | Direct pass-through | Complex responses with multiple content types |
| `mcpTool<I>` (String) | `String` | Wrapped in `TextContent` | Simple text responses |
| `mcpTool<I>` (Unit) | `Unit` | Returns `"Executed tool"` | Side-effect only operations |
| `mcpTool` (named) | `String` or `List<PromptMessageContent>` | No parameters | Parameter-less tools |

**Type Resolution Diagram**

```mermaid
flowchart TB
    Call["mcpTool&lt;I&gt; invocation"]
    Lambda["execute: I.() -> R"]
    ReturnType["Analyze return type R"]
    
    StringOverload["String overload<br/>@JvmName('mcpToolString')"]
    UnitOverload["Unit overload<br/>@JvmName('mcpToolUnit')"]
    BaseOverload["List&lt;PromptMessageContent&gt; overload"]
    
    WrapString["Wrap in TextContent"]
    WrapUnit["Return 'Executed tool'"]
    PassThrough["Direct pass-through"]
    
    Call --> Lambda
    Lambda --> ReturnType
    ReturnType -->|"R = String"| StringOverload
    ReturnType -->|"R = Unit"| UnitOverload
    ReturnType -->|"R = List&lt;PromptMessageContent&gt;"| BaseOverload
    
    StringOverload --> WrapString
    UnitOverload --> WrapUnit
    BaseOverload --> PassThrough
```

Sources: [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt:48-69]()

### Tool Name Generation

Tool names are automatically derived from the data class name using `toLowerSnakeCase()` conversion:

```kotlin
val toolName = I::class.simpleName?.toLowerSnakeCase() ?: error("Couldn't find name for ${I::class}")
```

The conversion follows these rules:
1. Inserts underscore between lowercase/digit and uppercase letter.
2. Inserts underscore between uppercase letters and lowercase letters (handles acronyms).
3. Replaces spaces and hyphens with underscores.
4. Converts to lowercase.

Examples:
- `UrlEncode` → `url_encode`
- `SendHttp1Request` → `send_http1_request`

Sources: [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt:19](), [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt:148-154]()

### Parameter Data Classes

Tools use `@Serializable` data classes to define their parameters. These classes are registered in `Tools.kt`:

```kotlin
@Serializable
data class UrlEncode(val content: String)

@Serializable
data class SendHttp2Request(
    val pseudoHeaders: Map<String, String>,
    val headers: Map<String, String>,
    val requestBody: String,
    override val targetHostname: String,
    override val targetPort: Int,
    override val usesHttps: Boolean
) : HttpServiceParams
```

Properties in these data classes become required parameters unless marked nullable. The system uses `kotlinx.serialization` to deserialize incoming JSON into these instances at runtime.

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:47-64](), [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt:29-32]()

### Error Handling

The base `mcpTool` implementation wraps tool execution in a try-catch block:

```kotlin
try {
    CallToolResult(
        content = execute(
            Json.decodeFromJsonElement(
                I::class.serializer(),
                request.arguments
            )
        )
    )
} catch (e: Exception) {
    CallToolResult(
        content = listOf(TextContent("Error: ${e.message}")),
        isError = true
    )
}
```

This ensures that exceptions during deserialization or execution are caught and returned as error results to the MCP client.

Sources: [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt:26-41]()

## JSON Schema Generation

The `asInputSchema()` extension function on `KClass<*>` generates MCP-compliant JSON schemas through Kotlin reflection. This process occurs at tool registration time, converting Kotlin type information into JSON Schema specifications.

**Schema Generation Process**

```mermaid
flowchart TB
    KClass["KClass&lt;*&gt;.asInputSchema()"]
    Reflect["memberProperties reflection"]
    PropsMap["properties: Map&lt;String, JsonElement&gt;"]
    RequiredList["required: List&lt;String&gt;"]
    
    PropType["getJsonSchemaForProperty(KType)"]
    TypeCheck["Type classifier check"]
    
    KClass --> Reflect
    Reflect -->|"For each property"| PropType
    PropType --> TypeCheck
    
    TypeCheck -->|"String::class"| StringSchema["JsonObject(type: 'string')"]
    TypeCheck -->|"Int/Long::class"| IntSchema["JsonObject(type: 'integer')"]
    TypeCheck -->|"Float/Double::class"| NumSchema["JsonObject(type: 'number')"]
    TypeCheck -->|"Boolean::class"| BoolSchema["JsonObject(type: 'boolean')"]
    TypeCheck -->|"List/Array::class"| ArraySchema["JsonObject(type: 'array', items: ...)"]
    TypeCheck -->|"Map::class"| MapSchema["JsonObject(type: 'object', additionalProperties: ...)"]
    TypeCheck -->|"else"| ObjSchema["JsonObject(type: 'object')"]
    
    StringSchema --> PropsMap
    IntSchema --> PropsMap
    NumSchema --> PropsMap
    BoolSchema --> PropsMap
    ArraySchema --> PropsMap
    MapSchema --> PropsMap
    ObjSchema --> PropsMap
    
    Reflect -->|"Check isMarkedNullable"| RequiredList
    
    PropsMap --> ToolInput["Tool.Input(properties, required)"]
    RequiredList --> ToolInput
```

Sources: [src/main/kotlin/net/portswigger/mcp/schema/JsonSchema.kt:10-63]()

### Type Mapping

The `getJsonSchemaForProperty()` function maps Kotlin types to JSON Schema types:

| Kotlin Type | JSON Schema Type | Notes |
|-------------|------------------|-------|
| `String` | `"string"` | Direct mapping |
| `Int`, `Long` | `"integer"` | Numeric without decimals |
| `Float`, `Double` | `"number"` | Numeric with decimals |
| `Boolean` | `"boolean"` | True/false values |
| `List<T>`, `Array<T>` | `"array"` with `items` | Recursive schema for element type `T` |
| `Map<K, V>` | `"object"` with `additionalProperties` | Recursive schema for value type `V` |
| Other classes | `"object"` | Fallback for unknown types |

Sources: [src/main/kotlin/net/portswigger/mcp/schema/JsonSchema.kt:10-45]()

### Required vs Optional Properties

Properties are marked as required in the JSON schema unless their Kotlin type is nullable:

```kotlin
for (prop in memberProperties) {
    properties[prop.name] = getJsonSchemaForProperty(prop.returnType)

    if (!prop.returnType.isMarkedNullable) {
        required.add(prop.name)
    }
}
```

This means:
- `val content: String` → required parameter
- `val tabName: String?` → optional parameter

Sources: [src/main/kotlin/net/portswigger/mcp/schema/JsonSchema.kt:51-57]()

## Pagination Interface

The `Paginated` interface and `mcpPaginatedTool` function provide a standardized mechanism for returning large datasets in chunks.

### Paginated Interface

```kotlin
interface Paginated {
    val count: Int
    val offset: Int
}
```

Tool parameter classes implement this interface to receive pagination parameters.

Sources: [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt:156-159]()

### mcpPaginatedTool Variants

The system provides two pagination variants depending on the data source:

#### List-Based Pagination

For in-memory lists, `mcpPaginatedTool` accepts a `List<J>` and handles slicing:

```kotlin
inline fun <reified I : Paginated, J : Any> Server.mcpPaginatedTool(
    description: String,
    noinline mapper: (J) -> CharSequence = { it.toString() },
    crossinline execute: I.() -> List<J>
)
```

The implementation:
1. Calls the execute lambda to get the full list.
2. Checks if `offset >= items.size` (end of data).
3. Creates a sublist from `offset` to `min(offset + count, size)`.
4. Joins items with `"\n\n"` separator using the optional mapper.

Sources: [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt:71-93]()

#### Sequence-Based Pagination

For streaming data sources, `mcpPaginatedTool` accepts a `Sequence<String>`:

```kotlin
inline fun <reified I : Paginated> Server.mcpPaginatedTool(
    description: String,
    crossinline execute: I.() -> Sequence<String>
)
```

The implementation:
1. Calls the execute lambda to get a sequence.
2. Drops `offset` elements.
3. Takes `count` elements.
4. Converts to list and checks if empty (end of data).
5. Joins with `"\n\n"` separator.

Sources: [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt:95-109]()

## Serialization Support

The system includes specialized serialization logic to convert complex Burp Suite objects into JSON-serializable forms for MCP responses. This is handled in `serialization.kt`.

| Montoya Object | Serializable Data Class |
|----------------|-------------------------|
| `AuditIssue` | `IssueDetails` |
| `HttpRequestResponse` | `HttpRequestResponse` |
| `ProxyWebSocketMessage` | `WebSocketMessage` |
| `Interaction` | `CollaboratorInteractionDetails` |

Sources: [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt:10-195]()

### Truncation

To prevent extremely large responses from overwhelming AI clients, the system includes a `truncateIfNeeded` utility that caps serialized strings at 5,000 characters.

Sources: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:37-43]()

## Summary

Adding new tools to the Burp MCP Server involves:

1. Defining a `@Serializable` data class for tool parameters.
2. Registering the tool using the `mcpTool` or `mcpPaginatedTool` extension functions.
3. Implementing the tool logic using the Burp Suite Montoya API.
4. Using `toSerializableForm()` extensions for complex Burp data types.

This approach leverages Kotlin's serialization and reflection capabilities to automatically handle parameter conversion and schema generation, making it straightforward to expose new Burp Suite functionality to AI clients.

---

# Page: Integration with AI Clients

# Integration with AI Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt](src/main/kotlin/net/portswigger/mcp/providers/Provider.kt)

</details>



This document provides a comprehensive guide for integrating AI clients with the Burp MCP Server extension. It covers the two primary connection modes (SSE and Stdio proxy), the provider system that automates installation, and the general workflow for connecting MCP-compatible clients.

For details on configuring the Burp MCP server itself, see [Server Configuration](#3.3). For information about the specific MCP tools available to AI clients, see [MCP Tools](#5).

## Overview

The Burp MCP Server extension exposes Burp Suite functionality to AI clients via the Model Context Protocol. AI clients can connect through two transport mechanisms:

1.  **SSE (Server-Sent Events)**: Direct HTTP connection to the extension's SSE endpoint [README.md:112-121]().
2.  **Stdio Proxy**: A bridge process (`mcp-proxy-all.jar`) that converts Stdio MCP protocol to SSE for clients that only support Stdio [README.md:123-133]().

The extension includes a provider system that automates installation and configuration for supported AI clients, specifically Claude Desktop [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:22-118]().

## Connection Architecture

The following diagram illustrates how AI clients connect to Burp Suite through the MCP Server extension:

```mermaid
graph TB
    subgraph "AI Clients"
        ClaudeDesktop["Claude Desktop<br/>(Stdio only)"]
        CustomSSE["MCP Client<br/>(SSE support)"]
        CustomStdio["MCP Client<br/>(Stdio only)"]
    end
    
    subgraph "Connection Layer"
        ProxyProcess1["mcp-proxy-all.jar<br/>Process (Java)"]
        ProxyProcess2["mcp-proxy-all.jar<br/>Process (Java)"]
    end
    
    subgraph "Burp Suite Extension - burp-mcp-all.jar"
        SSEEndpoint["SSE MCP Server<br/>KtorServerManager<br/>http://127.0.0.1:9876"]
        MCPTools["MCP Tools<br/>Tools.kt"]
        BurpAPI["Montoya API<br/>Integration"]
    end
    
    ClaudeDesktop -->|"Stdio MCP"| ProxyProcess1
    CustomStdio -->|"Stdio MCP"| ProxyProcess2
    CustomSSE -->|"SSE MCP<br/>http://127.0.0.1:9876"| SSEEndpoint
    
    ProxyProcess1 -->|"SSE MCP<br/>--sse-url flag"| SSEEndpoint
    ProxyProcess2 -->|"SSE MCP<br/>--sse-url flag"| SSEEndpoint
    
    SSEEndpoint -->|"Invokes"| MCPTools
    MCPTools -->|"Calls"| BurpAPI
```

**Sources**: [README.md:1-144](), [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:1-149]()

## Provider System Architecture

The extension implements a provider abstraction layer to support multiple installation workflows. The following diagram maps the provider system from code entities to their roles:

```mermaid
graph TB
    subgraph "Provider Interface"
        ProviderInterface["Provider<br/>interface"]
        ProviderName["name: String"]
        ProviderInstallButton["installButtonText: String"]
        ProviderConfirm["confirmationText: String?"]
        ProviderInstall["install(config: McpConfig): String?"]
    end
    
    subgraph "Provider Implementations"
        ClaudeProvider["ClaudeDesktopProvider<br/>src/main/kotlin/.../Provider.kt:22-118"]
        ManualProvider["ManualProxyInstallerProvider<br/>src/main/kotlin/.../Provider.kt:120-149"]
    end
    
    subgraph "Supporting Components"
        ProxyJarMgr["ProxyJarManager<br/>Manages embedded JAR"]
        McpConfigClass["McpConfig<br/>Server host/port settings"]
        LoggingAPI["Logging<br/>Montoya API"]
    end
    
    subgraph "Output Artifacts"
        ClaudeConfig["claude_desktop_config.json<br/>Platform-specific location"]
        ExtractedJar["mcp-proxy.jar<br/>User-selected location"]
    end
    
    ProviderInterface -->|"implemented by"| ClaudeProvider
    ProviderInterface -->|"implemented by"| ManualProvider
    
    ClaudeProvider -->|"uses"| ProxyJarMgr
    ClaudeProvider -->|"uses"| LoggingAPI
    ClaudeProvider -->|"receives"| McpConfigClass
    ClaudeProvider -->|"writes"| ClaudeConfig
    
    ManualProvider -->|"uses"| ProxyJarMgr
    ManualProvider -->|"uses"| LoggingAPI
    ManualProvider -->|"extracts to"| ExtractedJar
```

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:15-20](), [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:22-118](), [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:120-149]()

## Provider Interface

The `Provider` interface [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:15-20]() defines the contract for all installation providers:

| Property | Type | Description |
|----------|------|-------------|
| `name` | `String` | Display name of the target client |
| `installButtonText` | `String` | Text displayed on the installation button |
| `confirmationText` | `String?` | Optional confirmation message shown before installation |
| `install(config: McpConfig)` | `String?` | Executes installation, returns status message or null if cancelled |

Each provider implementation receives the current `McpConfig` [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:19]() during installation, which provides the server's host and port settings for generating client configurations.

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:15-20]()

## Installation Flow

The following sequence diagram shows how a provider installation executes:

```mermaid
sequenceDiagram
    participant User
    participant ConfigUI["ConfigUi"]
    participant Provider["Provider<br/>(ClaudeDesktopProvider or<br/>ManualProxyInstallerProvider)"]
    participant ProxyJarMgr["ProxyJarManager"]
    participant FileSystem["File System"]
    participant Logging["Montoya Logging"]
    
    User->>ConfigUI: "Clicks install button"
    ConfigUI->>ConfigUI: "Show confirmation dialog<br/>(if confirmationText != null)"
    
    alt User confirms or no confirmation needed
        ConfigUI->>Provider: "install(mcpConfig)"
        Provider->>ProxyJarMgr: "getProxyJar()"
        ProxyJarMgr-->>Provider: "Path to mcp-proxy-all.jar"
        
        alt ClaudeDesktopProvider
            Provider->>Provider: "configFilePath()<br/>Locate claude_desktop_config.json"
            Provider->>FileSystem: "Read existing config"
            FileSystem-->>Provider: "JSON content"
            Provider->>Provider: "javaPath()<br/>Determine Java executable"
            Provider->>Provider: "Build JSON config<br/>with command & args"
            Provider->>FileSystem: "Write updated config"
            Provider->>Logging: "logToOutput(success message)"
        else ManualProxyInstallerProvider
            Provider->>User: "Show JFileChooser<br/>Default: mcp-proxy.jar"
            User-->>Provider: "Select destination"
            Provider->>FileSystem: "Copy JAR to destination"
            Provider->>Logging: "logToOutput(success message)"
        end
        
        Provider-->>ConfigUI: "Return status message"
        ConfigUI->>User: "Display success message"
    else User cancels
        ConfigUI->>User: "No action taken"
    end
```

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:22-149]()

## Claude Desktop Provider Details

The `ClaudeDesktopProvider` class at [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:22-118]() automates installation for Claude Desktop by:

1.  **Locating Configuration File**: Determines the OS-specific path to `claude_desktop_config.json` [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:67-86]():
    *   Windows: `%APPDATA%\Claude\claude_desktop_config.json`
    *   macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
    *   Linux: `~/.config/Claude/claude_desktop_config.json`
2.  **Creating Default Configuration**: If the file doesn't exist, creates a minimal JSON structure with an empty `mcpServers` object [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:88-106]().
3.  **Detecting Java Path**: Uses `System.getProperty("java.home")` to find the Java executable bundled with Burp Suite [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:108-117]().
4.  **Writing Configuration**: Inserts or updates the `burp` server entry with the command and arguments pointing to the proxy JAR [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:42-54]().

The `--sse-url` argument points the proxy to the extension's SSE endpoint using the configured host and port from `McpConfig` [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:41-48]().

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:22-118](), [README.md:70-107]()

## Manual Proxy Installer Details

The `ManualProxyInstallerProvider` class at [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:120-149]() provides a simple extraction workflow:

1.  **File Selection**: Displays a `JFileChooser` dialog with default filename `mcp-proxy.jar` [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:129-136]().
2.  **JAR Extraction**: Copies the embedded `mcp-proxy-all.jar` to the user-selected location using `Files.copy()` with `StandardCopyOption.REPLACE_EXISTING` [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:140]().
3.  **Logging**: Logs the operation result via Montoya API's `Logging` interface [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:141-144]().

This provider is intended for users who need to configure custom MCP clients or deploy the proxy on a different system.

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:120-149](), [README.md:108-133]()

## Connection Modes Summary

The extension supports two connection modes to accommodate different AI client capabilities:

| Connection Mode | Client Type | Transport | Setup Method | Proxy Required |
| :--- | :--- | :--- | :--- | :--- |
| **Direct SSE** | MCP clients with SSE support | HTTP SSE | Manual URL configuration | No |
| **Stdio Proxy** | MCP clients with Stdio-only support (e.g., Claude Desktop) | Stdio → SSE bridge | Provider installation or manual extraction | Yes |

For detailed information about each connection mode, including protocol details and configuration examples, see [Connection Modes](#6.1).

## Integration Endpoints

When configuring AI clients, use the following endpoints based on the connection mode:

### SSE Endpoint

Direct SSE connections should target the URL configured in the extension settings [README.md:112-121]():
```
http://127.0.0.1:9876
```
Some clients may require the explicit SSE path:
```
http://127.0.0.1:9876/sse
```

### Stdio Proxy Configuration

For Stdio-based clients, configure them to launch the proxy JAR with the following command pattern [README.md:132-133]():
```
/path/to/java -jar /path/to/mcp-proxy-all.jar --sse-url http://127.0.0.1:9876
```

**Sources**: [README.md:112-133]()

## Security Considerations

All client connections to the Burp MCP Server are subject to the extension's security model, including local-only access restrictions and DNS rebinding protection [README.md:68](). Sensitive operations require explicit user consent via permission flags in the configuration UI [README.md:67]().

For detailed information about the security architecture, see [Security Model](#2.4).

**Sources**: [README.md:1-144]()

## Next Steps

To configure specific AI clients:
*   For Claude Desktop setup (both automatic and manual), see [Claude Desktop Setup](#6.2)
*   For other MCP-compatible clients, see [Custom MCP Clients](#6.3)
*   For understanding the differences between connection modes, see [Connection Modes](#6.1)

To explore what functionality is exposed to AI clients, see [MCP Tools](#5).

---

# Page: Connection Modes

# Connection Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt](src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt)

</details>



## Purpose and Scope

This document explains the two connection modes supported by the Burp MCP Server extension: direct SSE (Server-Sent Events) connections and Stdio proxy connections. Understanding these modes is essential for integrating AI clients with Burp Suite.

For detailed setup instructions for specific clients, see [Claude Desktop Setup](#6.2) and [Custom MCP Clients](#6.3). For information about the tools exposed through these connections, see [MCP Tools](#5).

## Connection Mode Overview

The Burp MCP Server supports two distinct connection modes to accommodate different MCP client capabilities:

| Mode | Protocol | Use Case | Typical Clients |
|------|----------|----------|-----------------|
| **Direct SSE** | HTTP/SSE | Clients with native SSE support | Custom MCP clients, web-based clients |
| **Stdio Proxy** | Stdio → SSE translation | Clients supporting only Stdio MCP | Claude Desktop, legacy MCP clients |

Both modes connect to the same underlying MCP server instance running inside Burp Suite, but differ in their transport mechanism.

**Sources:** [README.md:75-133]()

## Architecture Comparison

```mermaid
graph TB
    subgraph "Direct_SSE_Mode"
        Client1["MCP Client<br/>(native SSE support)"]
        SSE1["SSE MCP Server<br/>KtorServerManager<br/>http://127.0.0.1:9876"]
        Client1 -->|"HTTP SSE connection"| SSE1
    end
    
    subgraph "Stdio_Proxy_Mode"
        Client2["MCP Client<br/>(Stdio only, e.g. Claude Desktop)"]
        Proxy["mcp-proxy-all.jar<br/>Stdio ↔ SSE Translator"]
        SSE2["SSE MCP Server<br/>KtorServerManager<br/>http://127.0.0.1:9876"]
        Client2 -->|"Stdio pipes<br/>(stdin/stdout)"| Proxy
        Proxy -->|"HTTP SSE connection<br/>--sse-url parameter"| SSE2
    end
    
    subgraph "Burp_Suite_Extension"
        SSE1 --> MCP["MCP Server Instance<br/>io.modelcontextprotocol.kotlin.sdk"]
        SSE2 --> MCP
        MCP --> Tools["Tool Registry<br/>registerTools()"]
        Tools --> Montoya["Burp Montoya API"]
    end
```

**Sources:** [README.md:75-133](), [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:23-111]()

## Direct SSE Connection Mode

### Overview

Direct SSE mode provides native HTTP-based Server-Sent Events connections to the MCP server. Clients connect directly to the Ktor HTTP server embedded in the Burp extension.

### Server Implementation

The SSE server is implemented in `KtorServerManager` using the Ktor framework with Netty as the engine:

- **Server Start:** [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:44-102]()
- **MCP Integration:** [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:95-97]()
- **Default Endpoint:** `http://127.0.0.1:9876`

The server configuration includes:

```
Host: 127.0.0.1 (configurable)
Port: 9876 (configurable)
Protocol: HTTP with SSE
Endpoint: / or /sse (depending on client)
```

### CORS Configuration

CORS is explicitly configured to allow only local connections [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:45-59]():

- Allowed hosts: `localhost`, `127.0.0.1`
- Allowed methods: `GET`, `POST`
- Allowed headers: `Content-Type`, `Accept`, `Last-Event-ID`
- Credentials: Not allowed
- Max age: 3600 seconds

### Connection Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Ktor as "KtorServerManager"
    participant MCP as "MCP Server"
    participant Tools as "Tool Registry"
    
    Client->>Ktor: "HTTP GET/POST<br/>http://127.0.0.1:9876"
    Ktor->>Ktor: "Validate Origin header"
    Ktor->>Ktor: "Validate Host header"
    Ktor->>Ktor: "Check for browser request"
    
    alt "Security validation fails"
        Ktor-->>Client: "403 Forbidden"
    end
    
    Ktor->>Ktor: "Apply security headers"
    Ktor->>MCP: "Route to mcp {} block"
    MCP->>MCP: "Initialize SSE connection"
    MCP-->>Client: "SSE stream established"
    
    Client->>MCP: "MCP request (tool call)"
    MCP->>Tools: "Invoke tool handler"
    Tools->>Tools: "Execute tool logic"
    Tools-->>MCP: "Tool result"
    MCP-->>Client: "SSE response"
```

**Sources:** [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:28-111]()

### Connection URL Formats

Clients may use either of these URL formats [README.md:112-121]():

```
http://127.0.0.1:9876
```

or with explicit path:

```
http://127.0.0.1:9876/sse
```

The MCP SDK's `mcp {}` routing block handles both formats automatically.

**Sources:** [README.md:112-121](), [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:95-97]()

## Stdio Proxy Connection Mode

### Overview

Stdio proxy mode uses an external proxy process (`mcp-proxy-all.jar`) that translates between Stdio protocol and SSE. This mode is required for MCP clients that only support Stdio transport, such as Claude Desktop.

### Proxy Architecture

The proxy JAR is embedded within the extension JAR during the build process and can be extracted for use:

- **Embedded Location:** Inside `burp-mcp-all.jar`
- **Extraction:** Via manual provider or Claude Desktop provider
- **Source Repository:** `https://github.com/PortSwigger/mcp-proxy`

### Proxy Command Structure

The proxy is invoked as a separate Java process with the following command structure [README.md:131-133]():

```
<java-path> -jar <proxy-jar-path> --sse-url <burp-server-url>
```

Example:

```
/Applications/Burp Suite Professional.app/Contents/Resources/app/jre/bin/java \
  -jar /path/to/mcp-proxy-all.jar \
  --sse-url http://127.0.0.1:9876
```

### Connection Flow

```mermaid
sequenceDiagram
    participant Client as "Claude Desktop"
    participant Process as "Stdio Proxy Process"
    participant Ktor as "KtorServerManager"
    participant MCP as "MCP Server"
    
    Client->>Client: "Launch proxy via config:<br/>command + args"
    Client->>Process: "Fork proxy process"
    
    Process->>Ktor: "HTTP SSE connection<br/>to --sse-url"
    Ktor->>Ktor: "Validate connection"
    Ktor->>MCP: "Establish SSE"
    MCP-->>Process: "SSE stream ready"
    Process-->>Client: "Stdio pipes ready"
    
    loop "MCP Protocol Exchange"
        Client->>Process: "Stdio write (JSON-RPC)"
        Process->>Process: "Parse Stdio message"
        Process->>MCP: "Translate to SSE request"
        MCP->>MCP: "Process MCP request"
        MCP-->>Process: "SSE response"
        Process->>Process: "Translate to Stdio"
        Process-->>Client: "Stdio write (JSON-RPC)"
    end
```

**Sources:** [README.md:75-133]()

### Proxy Configuration Parameters

The proxy accepts the following parameters:

| Parameter | Required | Description | Example |
|-----------|----------|-------------|---------|
| `--sse-url` | Yes | URL of Burp MCP SSE server | `http://127.0.0.1:9876` |

The proxy maintains a persistent SSE connection to Burp while providing a Stdio interface to the client.

**Sources:** [README.md:131-133]()

## Security Model for Both Modes

Both connection modes are protected by the same security validation layer implemented in `KtorServerManager` [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:61-93]().

### Header Validation

```mermaid
graph TB
    Request["Incoming Request<br/>(SSE or Stdio Proxy)"]
    
    Request --> OriginCheck{"Origin header<br/>present?"}
    OriginCheck -->|Yes| ValidOrigin{"Valid origin?<br/>isValidOrigin()"}
    ValidOrigin -->|No| Block1["403 Forbidden<br/>DNS rebinding attack"]
    
    OriginCheck -->|No| BrowserCheck{"Browser User-Agent?<br/>isBrowserRequest()"}
    BrowserCheck -->|Yes| Block2["403 Forbidden<br/>Missing Origin"]
    
    ValidOrigin -->|Yes| HostCheck{"Valid Host?<br/>isValidHost()"}
    BrowserCheck -->|No| HostCheck
    
    HostCheck -->|No| Block3["403 Forbidden<br/>Invalid host"]
    HostCheck -->|Yes| RefererCheck{"Valid Referer?<br/>isValidReferer()"}
    
    RefererCheck -->|No| Block4["403 Forbidden<br/>Suspicious referer"]
    RefererCheck -->|Yes| Headers["Apply security headers"]
    
    Headers --> Allow["Request allowed"]
```

**Sources:** [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:61-93]()

### Validation Functions

Three validation functions protect against attacks:

**`isValidOrigin(origin: String)`** [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:138-149]()
- Parses Origin header as URI
- Extracts hostname
- Validates against allowed hosts: `localhost`, `127.0.0.1`

**`isValidHost(host: String, expectedPort: Int)`** [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:162-181]()
- Splits host header into hostname and port
- Validates hostname against: `localhost`, `127.0.0.1`
- Validates port matches configured server port

**`isValidReferer(referer: String)`** [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:183-194]()
- Parses Referer header as URI
- Validates hostname against: `localhost`, `127.0.0.1`

### Browser Request Filtering

Browser requests are detected and blocked if they lack an Origin header [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:151-160]():

```
User-Agent indicators checked:
- mozilla/
- chrome/
- safari/
- webkit/
- gecko/
- firefox/
- edge/
- opera/
- browser
```

This prevents cross-site attacks from browser contexts.

### Security Headers

All responses include protective headers [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:89-92]():

```
X-Frame-Options: DENY
X-Content-Type-Options: nosniff
Referrer-Policy: same-origin
Content-Security-Policy: default-src 'none'
```

**Sources:** [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:61-93](), [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:138-194]()

## Choosing the Right Connection Mode

### Decision Matrix

| Consideration | Direct SSE | Stdio Proxy |
|--------------|------------|-------------|
| **Client supports SSE natively** | ✓ Recommended | Not needed |
| **Client only supports Stdio** | Not possible | ✓ Required |
| **Simplest setup** | ✓ One-step connection | Requires proxy extraction |
| **Performance** | ✓ Lower latency | Additional translation overhead |
| **Process management** | None (direct connection) | Client manages proxy process |
| **Debugging** | Direct logs in Burp | Logs in both proxy and Burp |

### Client Compatibility

**Direct SSE Mode:**
- Custom MCP clients with HTTP/SSE libraries
- Web-based MCP interfaces
- Clients explicitly designed for SSE transport

**Stdio Proxy Mode:**
- Claude Desktop (required) [README.md:75-76]()
- MCP clients using `stdio` transport type
- Clients launched via command-line with stdin/stdout pipes

**Sources:** [README.md:75-133]()

## Connection Lifecycle

### Server Startup

```mermaid
stateDiagram-v2
    [*] --> Stopped: "Extension loads"
    
    Stopped --> Starting: "config.enabled = true<br/>serverManager.start()"
    
    Starting --> PortBinding: "embeddedServer(Netty)<br/>port = config.port"
    PortBinding --> CORSSetup: "install(CORS)"
    CORSSetup --> Interceptor: "intercept(ApplicationCallPipeline.Call)"
    Interceptor --> MCPRouting: "mcp { mcpServer }"
    MCPRouting --> ToolReg: "registerTools(api, config)"
    ToolReg --> Running: "server.start(wait=false)"
    
    Running --> Stopping: "User disables or<br/>extension unload"
    Stopping --> Stopped: "server.stop(1000, 5000)"
    
    Starting --> Failed: "Exception during start"
    Failed --> Stopped: "Cleanup"
```

**Sources:** [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:28-136]()

### Connection Establishment

Once the server is running [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:104-105]():

**Direct SSE:**
1. Client opens HTTP connection to `http://127.0.0.1:9876`
2. Headers validated by security interceptor
3. Request routed to MCP SDK's SSE handler
4. SSE stream established
5. Client can send MCP requests

**Stdio Proxy:**
1. Client launches proxy process with `--sse-url` parameter
2. Proxy opens HTTP connection to specified URL
3. Same security validation as direct mode
4. SSE stream established between proxy and server
5. Client communicates with proxy via stdin/stdout
6. Proxy translates messages bidirectionally

**Sources:** [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:28-111](), [README.md:75-133]()

## Configuration Integration

Both connection modes use the same `McpConfig` instance [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:28]() for server parameters:

- `config.host`: Server bind address (default: `127.0.0.1`)
- `config.port`: Server port (default: `9876`)
- `config.enabled`: Whether server should run

The configuration is accessed during server start [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:44]():

```kotlin
server = embeddedServer(Netty, port = config.port, host = config.host)
```

For Stdio proxy mode, the URL must match the configured server endpoint [README.md:98-99]():

```
--sse-url <your Burp MCP server URL configured in the extension>
```

**Sources:** [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:28-44](), [README.md:98-99]()

## Logging and Diagnostics

Both connection modes produce diagnostic output through the Burp Montoya logging API [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:104-105]():

**Server Start:**
```
"Started MCP server on ${config.host}:${config.port}"
```

**Security Events:**
- "Blocked DNS rebinding attack from origin: $origin" [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:68]()
- "Blocked browser request without Origin header" [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:72]()
- "Blocked DNS rebinding attack from host: $host" [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:78]()
- "Blocked suspicious request from referer: $referer" [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:84]()

**Server Stop:**
```
"Stopped MCP server"
```

These logs appear in Burp Suite's extension output tab and help diagnose connection issues for both modes.

**Sources:** [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:68-122]()

---

# Page: Claude Desktop Setup

# Claude Desktop Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt](src/main/kotlin/net/portswigger/mcp/providers/Provider.kt)

</details>



This document provides complete setup instructions for integrating Claude Desktop with the Burp MCP Server. It covers both automatic installation using the built-in installer and manual configuration of the `claude_desktop_config.json` file. For information about other MCP clients or direct SSE connections, see [Custom MCP Clients](). For details about the provider system architecture, see [Provider System]().

## Overview

Claude Desktop requires MCP servers to communicate via Stdio (standard input/output) rather than HTTP/SSE. Since Burp Suite is a desktop application that hosts an HTTP SSE server, the integration uses a proxy architecture where a lightweight Java process acts as a bridge.

### Bridge Architecture

```mermaid
graph LR
    subgraph "Claude Desktop Space"
        Claude["Claude Desktop<br/>Application"]
    end

    subgraph "Proxy Process (Stdio MCP Proxy Server)"
        Proxy["mcp-proxy-all.jar<br/>Stdio ↔ SSE Bridge"]
    end

    subgraph "Burp Suite Space"
        Burp["Burp Suite<br/>MCP Server Extension"]
        SseServer["Ktor SSE Server<br/>(McpServer)"]
    end
    
    Claude -->|"Stdio MCP Protocol"| Proxy
    Proxy -->|"HTTP SSE Request<br/>http://127.0.0.1:9876"| SseServer
    
    Claude -.->|"reads config from"| ConfigFile["claude_desktop_config.json"]
    ConfigFile -.->|"defines command & args"| Proxy
```

**Sources**: [README.md:70-107](), [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:22-65]()

## Configuration File Location

The `ClaudeDesktopProvider` class locates the configuration file in OS-specific directories based on the `os.name` and `user.home` system properties.

| Operating System | Configuration File Path |
|-----------------|-------------------------|
| Windows | `%USERPROFILE%\AppData\Roaming\Claude\claude_desktop_config.json` |
| macOS | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| Linux | `~/.config/Claude/claude_desktop_config.json` |

The detection logic is implemented in the `configFilePath()` function. If the base directory exists but the configuration file does not, the extension calls `createDefaultConfig()` to initialize a valid JSON structure.

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:67-86](), [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:88-106]()

## Automatic Installation

The extension provides automated installation through the `ClaudeDesktopProvider` class, which implements the `Provider` interface.

### Installation Flow

```mermaid
sequenceDiagram
    participant User
    participant UI["MCP Tab UI"]
    participant Provider["ClaudeDesktopProvider"]
    participant ProxyMgr["ProxyJarManager"]
    participant FS["File System"]
    
    User->>UI: Click "Install to Claude Desktop"
    UI->>Provider: install(McpConfig)
    
    Provider->>ProxyMgr: getProxyJar()
    ProxyMgr-->>Provider: Path (mcp-proxy-all.jar)
    
    Provider->>FS: configFilePath()
    FS-->>Provider: Path to JSON config
    
    alt Config file missing
        Provider->>FS: createDefaultConfig()
    end
    
    Provider->>Provider: javaPath() detection
    Provider->>Provider: Build burpServerConfig JSON
    Provider->>FS: writeText(updatedConfig)
    
    Provider-->>UI: Success message
    UI-->>User: Display restart notification
```

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:15-20](), [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:32-65]()

### Implementation Details

The `ClaudeDesktopProvider.install()` method performs the following technical steps:

1. **Proxy JAR Retrieval**: Calls `proxyJarManager.getProxyJar()` to ensure the `mcp-proxy-all.jar` is extracted and available on disk [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:33]().
2. **Java Path Detection**: The `javaPath()` function identifies the executable path using `System.getProperty("java.home")`. On Windows, it appends `\bin\java.exe`, while on other systems it uses `/bin/java` [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:108-117]().
3. **JSON Manipulation**: The provider parses the existing config into a `MutableMap`, builds a new `burpServerConfig` object containing the `command` and `args` (including `--sse-url`), and inserts it into the `mcpServers` object [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:36-54]().
4. **Persistence**: The updated JSON is written back to the file system with `prettyPrint = true` [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:56-60]().

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:32-65](), [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:108-117]()

## Manual Installation

Users can manually configure Claude Desktop by extracting the proxy and editing the configuration file.

### Manual Configuration Structure

The `claude_desktop_config.json` must contain a `burp` entry within the `mcpServers` block. The structure maps directly to the code's `buildJsonObject` logic:

```json
{
  "mcpServers": {
    "burp": {
      "command": "<path_to_java>",
      "args": [
        "-jar",
        "<path_to_mcp-proxy-all.jar>",
        "--sse-url",
        "http://127.0.0.1:9876"
      ]
    }
  }
}
```

**Sources**: [README.md:91-104](), [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:42-50]()

### Extracting the Proxy JAR

The `ManualProxyInstallerProvider` class handles manual extraction. It uses a `JFileChooser` to allow the user to save the `mcp-proxy.jar` to a custom location. It then performs a `Files.copy` from the internal `ProxyJarManager` path to the user-selected destination.

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:120-149]()

## Runtime Behavior

### Data Flow and Protocol Translation

When Claude Desktop starts, it spawns the Java process defined in the config. This process runs the `mcp-proxy-all.jar` (the Stdio MCP Proxy Server).

```mermaid
graph TD
    subgraph "External Process"
        Claude["Claude Desktop"]
        Proxy["Proxy Jar Process"]
    end

    subgraph "Burp Suite Process"
        Extension["MCP Extension"]
        Config["McpConfig"]
        Logging["Logging API"]
    end

    Claude <-->|"Stdio (JSON-RPC)"| Proxy
    Proxy <-->|"HTTP SSE / POST"| Extension
    Extension --- Config
    Extension --- Logging
```

**Sources**: [README.md:70-80](), [README.md:126-133]()

### Connection Parameters
The proxy requires the `--sse-url` argument to know where the Burp MCP Server is listening. By default, this is `http://127.0.0.1:9876`, constructed from the `host` and `port` properties of the `McpConfig` object.

**Sources**: [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:41](), [README.md:68]()

## Troubleshooting

| Component | Check | Source |
| :--- | :--- | :--- |
| **Java Path** | Ensure the `command` in JSON points to a valid Java 17+ executable. | [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:108-117]() |
| **Proxy Jar** | Verify the `-jar` argument points to the actual location of `mcp-proxy-all.jar`. | [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:46]() |
| **SSE URL** | Ensure the `--sse-url` matches the "Host" and "Port" in the Burp MCP tab. | [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:41]() |
| **Burp Status** | Ensure the "Enabled" checkbox is checked in the Burp MCP tab. | [README.md:66]() |

**Sources**: [README.md:62-69](), [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:22-65]()

---

# Page: Custom MCP Clients

# Custom MCP Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt](src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt)

</details>



## Purpose and Scope

This document describes how to connect MCP-compatible clients other than Claude Desktop to the Burp MCP Server extension. It covers SSE endpoint configuration, security requirements, client implementation patterns, and provides the `TestSseMcpClient` as a reference implementation.

The Burp MCP Server is built using the Ktor framework and the Model Context Protocol Kotlin SDK, exposing an SSE (Server-Sent Events) transport layer for communication.

**Sources:** [README.md:1-144](), [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:1-22]()

---

## SSE Endpoint Configuration

The Burp MCP Server exposes an SSE endpoint for direct client connections. Unlike Claude Desktop which requires the Stdio proxy, MCP clients that support SSE transport can connect directly to the extension.

### Endpoint URLs

The server accepts connections on two URL patterns via the `mcp` DSL extension in `KtorServerManager`:

| Endpoint Pattern | Description |
|-----------------|-------------|
| `http://127.0.0.1:9876` | Base server URL, automatically redirects to `/sse` |
| `http://127.0.0.1:9876/sse` | Explicit SSE endpoint path |

Both URLs are functionally equivalent. The host (`127.0.0.1`) and port (`9876`) are configurable through the `McpConfig` object, which is passed to the `KtorServerManager.start` function.

### Default Configuration

```kotlin
// Default values from McpConfig
Host: 127.0.0.1
Port: 9876
Path: /sse
Full URL: http://127.0.0.1:9876/sse
```

**Sources:** [README.md:112-121](), [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:44-44](), [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:95-97]()

---

## Connection Flow and Client Requirements

### MCP Client Connection Diagram

This diagram bridges the high-level connection flow to the specific code entities involved in the Ktor-based server implementation.

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Transport as "SseClientTransport"
    participant Ktor as "KtorServerManager<br/>(Netty Engine)"
    participant Pipeline as "ApplicationCallPipeline"
    participant MCPServer as "io.modelcontextprotocol.sdk.server.Server"
    participant Tools as "net.portswigger.mcp.tools.ToolsKt"

    Client->>Transport: "Connect to http://127.0.0.1:9876/sse"
    Transport->>Ktor: "HTTP GET /sse"
    
    Ktor->>Pipeline: "intercept(ApplicationCallPipeline.Call)"
    Note over Pipeline: "isValidOrigin(), isValidHost(), isBrowserRequest()"
    
    alt "Security Check Fails"
        Pipeline-->>Transport: "HttpStatusCode.Forbidden (403)"
    else "Validation Passed"
        Pipeline-->>Ktor: "Proceed"
        Ktor->>MCPServer: "mcp { mcpServer }"
        MCPServer-->>Transport: "SSE Stream Established"
    end
    
    Client->>MCPServer: "JSON-RPC: listTools"
    MCPServer->>Tools: "mcpServer.registerTools(api, config)"
    Tools-->>MCPServer: "List of Tool objects"
    MCPServer-->>Client: "ListToolsResult"
```

**Sources:** [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:44-102](), [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:61-93](), [src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt:18-40]()

---

## Security Requirements

The `KtorServerManager` implements multiple security layers within its application pipeline to prevent unauthorized access and DNS rebinding attacks.

### Network and Host Validation

The server performs strict validation on incoming HTTP headers before allowing the MCP upgrade:

1.  **Host Validation**: The `isValidHost` function ensures the `Host` header matches the configured `127.0.0.1` or `localhost` and the correct port.
2.  **Origin Validation**: The `isValidOrigin` function checks the `Origin` header against allowed local hosts.
3.  **Referer Validation**: The `isValidReferer` function ensures the `Referer` (if present) is local.
4.  **Browser Detection**: The `isBrowserRequest` function blocks requests containing browser indicators (e.g., "Mozilla/", "Chrome/") if they lack an `Origin` header, mitigating CSRF-like attempts from browsers.

### Security Headers

The server injects several security headers into every response:
*   `X-Frame-Options: DENY`
*   `X-Content-Type-Options: nosniff`
*   `Referrer-Policy: same-origin`
*   `Content-Security-Policy: default-src 'none'`

**Sources:** [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:61-93](), [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:138-191]()

---

## Reference Implementation: TestSseMcpClient

The codebase includes `TestSseMcpClient` in the test suite as a reference implementation for custom SSE-based clients.

### Class Relationship Diagram

```mermaid
classDiagram
    class TestSseMcpClient {
        -Client mcp
        -List~Tool~ tools
        +connectToServer(sseUrl: String)
        +listTools(): List~Tool~
        +callTool(toolName: String, arguments: Map): CallToolResultBase?
    }
    
    class Server {
        <<KtorServerManager>>
        +start(config, callback)
        +stop(callback)
    }
    
    class SseClientTransport {
        <<MCP SDK>>
        +HttpClient httpClient
        +String urlString
    }
    
    TestSseMcpClient ..> SseClientTransport : "instantiates"
    TestSseMcpClient o-- "1" Client : "wraps io.modelcontextprotocol.sdk.client.Client"
    SseClientTransport ..> Server : "connects to"
```

### Key Implementation Details

The `connectToServer` method in `TestSseMcpClient` demonstrates the initialization sequence:

1.  **Ktor Client Setup**: An `HttpClient` is initialized with the `SSE` and `HttpTimeout` plugins.
2.  **Transport Creation**: An `SseClientTransport` is created using the client and the target URL.
3.  **MCP Client Initialization**: The `Client` object is instantiated with `Implementation` metadata (e.g., "test-mcp-client", "1.0.0").
4.  **Connection**: The `mcp.connect(transport)` call initiates the handshake.

**Sources:** [src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt:1-85](), [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:36-42]()

---

## Alternative: Stdio Proxy for Legacy Clients

For clients that do not support SSE (like current versions of Claude Desktop), the extension provides a packaged Stdio-to-SSE proxy.

### Proxy Operation

The proxy server (`mcp-proxy-all.jar`) acts as a bridge:
1.  It listens on `stdin`/`stdout` for JSON-RPC messages from the AI client.
2.  It forwards these messages to the Burp MCP Server via an SSE connection.
3.  It translates SSE events back into Stdio responses.

### Extraction and Execution

The proxy can be extracted via the extension UI or manually from the JAR. Execution requires a Java environment:

```bash
java -jar mcp-proxy-all.jar --sse-url http://127.0.0.1:9876
```

**Sources:** [README.md:123-133](), [README.md:75-80]()

---

## Verification and Troubleshooting

### Common Error Codes

| Status Code | Meaning | Resolution |
|-------------|---------|------------|
| `403 Forbidden` | Security validation failed | Check that your client is not sending browser-like `User-Agent` strings or external `Origin` headers. |
| `404 Not Found` | Incorrect path | Ensure the client is hitting `/sse` or the root URL. |
| `500 Error` | Server-side exception | Check the Burp Extension "Error" tab for stack traces from `KtorServerManager`. |

### Debugging with Burp Logs

The `KtorServerManager` logs security violations directly to the Burp Suite output:
*   "Blocked DNS rebinding attack from origin: ..."
*   "Blocked browser request without Origin header"
*   "Started MCP server on [host]:[port]"

**Sources:** [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:68-87](), [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:104-104]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle.kts](build.gradle.kts)
- [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt](src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt)

</details>



This guide provides comprehensive information for developers who want to modify, extend, or contribute to the Burp MCP Server Extension. It covers project structure, build processes, and development workflows.

For information about the overall system architecture, see [Architecture](#2). For details about the tool registration system and creating new tools, see [Tool Registration System](#5.6). For testing the extension, see [Testing](#8).

## Overview

The Burp MCP Server Extension is a Kotlin-based Burp Suite extension that exposes Burp functionality through the Model Context Protocol. The codebase uses:

- **Language**: Kotlin 2.2 targeting JVM 21 [[build.gradle.kts:68-70]]()
- **Build System**: Gradle 9.2.0 with Kotlin DSL [[build.gradle.kts:149-150]]()
- **Server Framework**: Ktor [[build.gradle.kts:35-35]]()
- **Protocol SDK**: MCP Kotlin SDK [[build.gradle.kts:49-49]]()
- **Burp API**: Montoya API [[build.gradle.kts:44-44]]()

The project follows a standard Gradle project structure with custom build tasks for embedding the Stdio proxy JAR into the final artifact.

**Sources**: [build.gradle.kts:32-75](), [build.gradle.kts:149-152]()

## Project Structure

For a detailed breakdown of the directory layout and source files, see [Project Structure](#7.1).

### Package Organization

The codebase is organized into logical packages under `net.portswigger.mcp`:

| Package | Purpose | Key Classes |
|---------|---------|-------------|
| Root | Extension lifecycle and server management | `ExtensionBase`, `KtorServerManager`, `ProxyJarManager` [[src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:12-20]]() |
| `config` | Configuration UI and persistence | `ConfigUi`, `McpConfig` [[src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:5-6]]() |
| `providers` | Installation provider system | `ClaudeDesktopProvider`, `ManualProxyInstallerProvider` [[src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:7-8]]() |

### Extension Initialization Flow

The `ExtensionBase` class implements `BurpExtension` and serves as the entry point. It orchestrates the creation of the configuration layer, server manager, and UI components.

**Title**: Extension Initialization Flow

```mermaid
graph TD
    subgraph "Burp Suite Platform"
        B["Burp Montoya Runtime"]
    end

    subgraph "net.portswigger.mcp"
        EB["ExtensionBase.kt"]
        MC["McpConfig.kt"]
        KSM["KtorServerManager.kt"]
        PJM["ProxyJarManager.kt"]
        CUI["ConfigUi.kt"]
    end

    B -->|"initialize(api)"| EB
    EB -->|"creates"| MC
    EB -->|"creates"| KSM
    EB -->|"creates"| PJM
    EB -->|"creates"| CUI
    
    CUI -->|"onEnabledToggled"| KSM
    EB -->|"registerSuiteTab"| B
    EB -->|"registerUnloadingHandler"| B
```

**Sources**: [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:12-56]()

## Building from Source

The build process is managed by Gradle and includes a specialized task to bundle the Stdio proxy. For step-by-step instructions and dependency details, see [Building from Source](#7.2).

### Build Pipeline

The build uses the `shadowJar` plugin to create a fat JAR and a custom `EmbedProxyJarTask` to inject the proxy component.

**Title**: Gradle Build Pipeline

```mermaid
graph LR
    subgraph "Build Phase"
        S["Kotlin Source"] -->|"compileKotlin"| C["Classes"]
        C -->|"shadowJar"| SJ["burp-mcp-all.jar (Fat)"]
    end

    subgraph "Injection Phase"
        LP["libs/mcp-proxy-all.jar"] -->|"embedProxyJar"| SJ
        SJ -->|"jar uf"| F["Final Extension JAR"]
    end
```

**Sources**: [build.gradle.kts:3-30](), [build.gradle.kts:98-137]()

## UI Components and Design System

The extension's UI is built using Java Swing, following a structured design system to maintain consistency with Burp Suite's look and feel. For details on the `Design` object and UI component patterns, see [UI Components and Design System](#7.3).

### Configuration UI Structure

The `ConfigUi` class manages the "MCP" tab, acting as the bridge between user settings and the underlying `KtorServerManager`.

**Title**: UI and Server State Management

```mermaid
graph TD
    CUI["ConfigUi.kt"]
    MC["McpConfig.kt"]
    KSM["KtorServerManager.kt"]
    
    CUI -->|"updates"| MC
    CUI -->|"calls start/stop"| KSM
    KSM -->|"callback updates state"| CUI
```

**Sources**: [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:22-41]()

## Development Workflow

### Adding New Tools
To add a new MCP tool, define the tool logic in the `tools` package and ensure it is registered during server initialization. Tools typically interact with the `MontoyaApi` provided during extension startup.

### Lifecycle Management
The extension registers an unloading handler to ensure the server is stopped and resources are cleaned up when the extension is removed or Burp Suite closes.

```kotlin
api.extension().registerUnloadingHandler {
    serverManager.shutdown()
    configUi.cleanup()
    config.cleanup()
}
```

**Sources**: [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:45-49]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [settings.gradle.kts](settings.gradle.kts)
- [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt](src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt)

</details>



This document describes the directory layout, package organization, and key source files of the Burp MCP Server Extension codebase. It provides a map of where code components are located in the filesystem and how they are organized.

For information about the build process and Gradle tasks, see [Building from Source](#7.2). For details about UI component implementation, see [UI Components and Design System](#7.3).

## Directory Structure

The project follows a standard Gradle-based Kotlin project layout with custom additions for embedding the proxy server.

```mermaid
graph TB
    root["/"]
    
    subgraph "Root Directory"
        buildGradle["build.gradle.kts<br/>Build configuration"]
        settingsGradle["settings.gradle.kts<br/>Project settings"]
        readme["README.md<br/>Documentation"]
    end
    
    subgraph "Build System"
        gradle["gradle/<br/>libs.versions.toml"]
        gradlew["gradlew / gradlew.bat<br/>Gradle wrapper scripts"]
    end
    
    subgraph "Source Code"
        srcMain["src/main/kotlin/"]
        srcTest["src/test/kotlin/"]
    end
    
    subgraph "Build Outputs"
        buildDir["build/<br/>Compiled outputs"]
        buildLibs["build/libs/<br/>burp-mcp-all.jar"]
    end
    
    root --> buildGradle
    root --> settingsGradle
    root --> readme
    root --> gradle
    root --> gradlew
    root --> srcMain
    root --> srcTest
    root --> buildDir
    buildDir --> buildLibs
```

**Sources**: [settings.gradle.kts:1-19](), [gradle/libs.versions.toml:1-62]()

### Root-Level Files

| File | Purpose |
|------|---------|
| `build.gradle.kts` | Gradle build script defining dependencies, plugins, and build configuration |
| `settings.gradle.kts` | Gradle settings, project name (`burp-mcp`), and repository management [settings.gradle.kts:1-19]() |
| `gradle/libs.versions.toml` | Centralized dependency management for Kotlin, Ktor, and MCP SDK [gradle/libs.versions.toml:1-62]() |
| `README.md` | User-facing documentation for installation and configuration |
| `gradlew` / `gradlew.bat` | Gradle wrapper scripts for Unix and Windows |

**Sources**: [settings.gradle.kts:1-19](), [gradle/libs.versions.toml:1-62]()

## Source Code Package Structure

The main source code resides in `src/main/kotlin/net/portswigger/mcp/` with a clear package organization based on functional responsibilities.

```mermaid
graph TB
    netPortswigger["net.portswigger.mcp"]
    
    subgraph "Core Package"
        ExtensionBase["ExtensionBase.kt<br/>Extension entry point<br/>BurpExtension interface"]
        McpConfig["McpConfig.kt<br/>Configuration persistence"]
    end
    
    subgraph "Server Package"
        KtorServerManager["KtorServerManager.kt<br/>Ktor/Netty server<br/>SSE endpoint setup"]
    end
    
    subgraph "UI Package"
        ConfigUi["ConfigUi.kt<br/>MCP tab component<br/>JPanel with settings"]
    end
    
    subgraph "Providers Package"
        ClaudeDesktopProvider["ClaudeDesktopProvider.kt<br/>Auto-installer for Claude"]
        ManualProxyInstallerProvider["ManualProxyInstallerProvider.kt<br/>JAR extractor"]
        ProxyJarManager["ProxyJarManager.kt<br/>Embedded JAR access"]
    end
    
    netPortswigger --> ExtensionBase
    netPortswigger --> McpConfig
    netPortswigger --> KtorServerManager
    netPortswigger --> ConfigUi
    netPortswigger --> ClaudeDesktopProvider
    netPortswigger --> ManualProxyInstallerProvider
    netPortswigger --> ProxyJarManager
```

**Sources**: [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:1-57]()

### Package Responsibilities

#### `net.portswigger.mcp` (Root Package)

| Class | File | Responsibility |
|-------|------|----------------|
| `ExtensionBase` | `ExtensionBase.kt` | Implements `BurpExtension` [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:12](), orchestrates initialization [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:14](), and manages lifecycle [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:45-49](). |
| `KtorServerManager` | `KtorServerManager.kt` | Manages the lifecycle of the Ktor server [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:18](), handling starts and stops based on UI toggles [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:32-40](). |

**Sources**: [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:1-57]()

#### `net.portswigger.mcp.config` Package

| Class | File | Responsibility |
|-------|------|----------------|
| `McpConfig` | `McpConfig.kt` | Manages persistence of extension data [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:17](). |
| `ConfigUi` | `ConfigUi.kt` | Provides the Swing-based configuration interface [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:22-27](). |

**Sources**: [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:5-6]()

#### `net.portswigger.mcp.providers` Package

Implements the provider system for installing and configuring the extension with AI clients.

| Class | File | Responsibility |
|-------|------|----------------|
| `ClaudeDesktopProvider` | `ClaudeDesktopProvider.kt` | Handles automatic configuration for the Claude Desktop client [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:24](). |
| `ManualProxyInstallerProvider` | `ManualProxyInstallerProvider.kt` | Provides manual installation options for the MCP proxy [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:25](). |
| `ProxyJarManager` | `ProxyJarManager.kt` | Manages the underlying proxy JAR resources [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:20](). |

**Sources**: [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:7-9]()

## Component Mapping to Code Entities

This diagram maps high-level system components to their concrete implementations in the codebase.

```mermaid
graph LR
    subgraph "System Role"
        Entry["Extension Entry"]
        Server["MCP Server Host"]
        Settings["Configuration"]
        UI["User Interface"]
        Claude["Claude Integration"]
    end
    
    subgraph "Code Entity"
        EB["ExtensionBase<br/>(BurpExtension)"]
        KSM["KtorServerManager<br/>(Ktor/Netty)"]
        MC["McpConfig<br/>(Persistence)"]
        CUI["ConfigUi<br/>(JPanel)"]
        CDP["ClaudeDesktopProvider"]
    end
    
    Entry --- EB
    Server --- KSM
    Settings --- MC
    UI --- CUI
    Claude --- CDP
```

**Sources**: [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:12-27]()

## Dependency Structure

The project's dependencies are managed through the Gradle version catalog (`libs.versions.toml`) and fall into several categories:

```mermaid
graph TB
    Extension["burp-mcp-all.jar"]
    
    subgraph "Runtime Dependencies"
        Ktor["Ktor 3.3.1<br/>Netty, SSE, JSON"]
        MCPSDK["MCP Kotlin SDK 0.7.4"]
        KotlinStd["Kotlin 2.2.21"]
    end
    
    subgraph "Burp API"
        BurpAPI["Montoya API 2025.10"]
    end
    
    subgraph "Test Framework"
        Mockk["Mockk 1.14.6"]
        KtorTest["Ktor Test Host"]
    end
    
    Extension --> Ktor
    Extension --> MCPSDK
    Extension --> KotlinStd
    Extension --> BurpAPI
    Extension -.-> Mockk
    Extension -.-> KtorTest
```

**Sources**: [gradle/libs.versions.toml:1-62]()

### Key Dependency Versions

| Library | Version | Role |
|---------|---------|------|
| Kotlin | `2.2.21` | Language runtime [gradle/libs.versions.toml:3]() |
| Ktor | `3.3.1` | Server framework for SSE [gradle/libs.versions.toml:4]() |
| MCP SDK | `0.7.4` | Model Context Protocol implementation [gradle/libs.versions.toml:8]() |
| Montoya API | `2025.10` | Burp Suite extension interface [gradle/libs.versions.toml:9]() |

**Sources**: [gradle/libs.versions.toml:1-32]()

## File Path Reference Table

This table provides quick lookup of important files and their purposes:

| Path | Responsibility |
|------|----------------|
| `src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt` | Main entry point; wires server, UI, and config [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:12-56]() |
| `src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt` | Persistence of server and tool settings |
| `src/main/kotlin/net/portswigger/mcp/config/ConfigUi.kt` | Main Swing UI for the MCP tab |
| `src/main/kotlin/net/portswigger/mcp/providers/ClaudeDesktopProvider.kt` | Logic for configuring Claude Desktop MCP |
| `gradle/libs.versions.toml` | Version catalog for all project dependencies [gradle/libs.versions.toml:1-62]() |
| `settings.gradle.kts` | Project structure and repository definitions [settings.gradle.kts:1-19]() |

**Sources**: [src/main/kotlin/net/portswigger/mcp/ExtensionBase.kt:1-57](), [gradle/libs.versions.toml:1-62](), [settings.gradle.kts:1-19]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [build.gradle.kts](build.gradle.kts)
- [gradle.properties](gradle.properties)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)

</details>



This page provides detailed technical instructions for building the Burp MCP Server extension from source code. It covers the Gradle build pipeline, dependency management, and the specific process for embedding the proxy component.

## Prerequisites

The build environment requires the following specifications as defined in the project configuration:

| Requirement | Version / Value | Source |
| :--- | :--- | :--- |
| **JDK** | 21 (Temurin recommended) | [gradle.properties:12-12](), [.github/workflows/ci.yml:28-28]() |
| **Kotlin** | 2.2 (API & Language version) | [build.gradle.kts:68-69]() |
| **Gradle** | 9.2.0 | [gradle/wrapper/gradle-wrapper.properties:3-3]() |
| **Architecture** | JVM 21 Target | [build.gradle.kts:70-70]() |

Sources: [build.gradle.kts:68-70](), [gradle.properties:12-12](), [gradle/wrapper/gradle-wrapper.properties:3-3]()

## Build Pipeline Architecture

The build process uses a multi-stage approach to create a "fat" JAR (Shadow JAR) and then injects a secondary internal JAR required for the Stdio proxy functionality.

### Build Task Flow
The following diagram maps the Gradle task entities to the build lifecycle:

"Build Task Logic Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Source["Kotlin Source Code"]
        Deps["External Dependencies"]
        ProxyJar["Pre-built Proxy JAR"]
    end

    subgraph "Code Entity Space (build.gradle.kts)"
        Compile["KotlinCompile"]
        ShadowJar["shadowJar Task"]
        EmbedTask["EmbedProxyJarTask"]
        FinalJar["burp-mcp-all.jar"]
    end

    Source --> Compile
    Deps --> ShadowJar
    Compile --> ShadowJar
    ProxyJar --> EmbedTask
    ShadowJar --> EmbedTask
    EmbedTask --> FinalJar

    style EmbedTask stroke-width:4px
```
Sources: [build.gradle.kts:81-147]()

## Core Dependencies

The project relies on several key libraries to bridge the Burp Montoya API with the Model Context Protocol.

| Library Group | Purpose | Configuration |
| :--- | :--- | :--- |
| `libs.burp.montoya.api` | Interface with Burp Suite | `compileOnly` [build.gradle.kts:44-44]() |
| `libs.bundles.ktor.server` | SSE Server implementation | `implementation` [build.gradle.kts:46-46]() |
| `libs.mcp.kotlin.sdk` | MCP Protocol primitives | `implementation` [build.gradle.kts:49-49]() |
| `libs.kotlinx.serialization.json` | JSON Schema and data handling | `implementation` [build.gradle.kts:48-48]() |

Sources: [build.gradle.kts:43-54]()

## The EmbedProxyJar Process

A unique aspect of this build is the `EmbedProxyJarTask`. This task is responsible for taking a pre-existing `mcp-proxy-all.jar` (located in the `libs/` directory) and injecting it into the final extension JAR. This allows the extension to extract and run the proxy as a standalone process when configured for Stdio communication.

### Implementation Details
The task uses `ExecOperations` to invoke the standard Java `jar` tool with the update (`uf`) command.

"EmbedProxyJarTask Implementation"
```mermaid
sequenceDiagram
    participant G as Gradle Lifecycle
    participant T as EmbedProxyJarTask
    participant S as Shadow JAR (Disk)
    participant P as Proxy JAR (libs/)

    G->>T: execute embedJar()
    T->>P: Check existence [build.gradle.kts:19]
    alt Proxy Not Found
        T->>G: Throw GradleException
    else Proxy Found
        T->>T: Prepare 'jar uf' command
        T->>S: Update Shadow JAR with Proxy [build.gradle.kts:25]
        Note over T,S: jar uf [shadowPath] -C [libsDir] mcp-proxy-all.jar
    end
```
Sources: [build.gradle.kts:3-30](), [build.gradle.kts:131-137]()

## Build Commands

### Standard Compilation and Testing
To run the full test suite and compile classes:
```bash
./gradlew test
```
Sources: [build.gradle.kts:82-92](), [.github/workflows/ci.yml:35-35]()

### Generating the Extension
To create the final distributable JAR, you must run the `embedProxyJar` task. This task depends on `shadowJar` and ensures all components are correctly packaged.
```bash
./gradlew embedProxyJar
```
The output will be located at `build/libs/burp-mcp-[version].jar`.
Sources: [build.gradle.kts:131-137](), [.github/workflows/ci.yml:38-38]()

## CI/CD Integration

The project uses GitHub Actions for continuous integration. The workflow validates the build on every push to `main` and for all pull requests.

- **Environment**: `ubuntu-latest` [ .github/workflows/ci.yml:19-19]()
- **Java Setup**: Uses `actions/setup-java` with the `temurin` distribution, version `21` [ .github/workflows/ci.yml:25-28]()
- **Caching**: Gradle caching and configuration caching are enabled for performance [ gradle.properties:8-9]()

Sources: [.github/workflows/ci.yml:1-54](), [gradle.properties:6-10]()

---

# Page: UI Components and Design System

# UI Components and Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/portswigger/mcp/config/ConfigValidation.kt](src/main/kotlin/net/portswigger/mcp/config/ConfigValidation.kt)
- [src/main/kotlin/net/portswigger/mcp/config/Design.kt](src/main/kotlin/net/portswigger/mcp/config/Design.kt)
- [src/main/kotlin/net/portswigger/mcp/config/Dialogs.kt](src/main/kotlin/net/portswigger/mcp/config/Dialogs.kt)
- [src/main/kotlin/net/portswigger/mcp/config/components/ResponsiveColumnsPanel.kt](src/main/kotlin/net/portswigger/mcp/config/components/ResponsiveColumnsPanel.kt)
- [src/main/kotlin/net/portswigger/mcp/config/components/WarningLabel.kt](src/main/kotlin/net/portswigger/mcp/config/components/WarningLabel.kt)

</details>



This document describes the UI component library and design system used throughout the Burp MCP Server extension. The design system provides centralized theming, consistent styling, and reusable components for building the configuration interface.

The design system is primarily implemented in the `Design` object ([src/main/kotlin/net/portswigger/mcp/config/Design.kt]()), which provides colors, typography, spacing utilities, and factory methods for creating styled components. Dialog utilities are provided by the `Dialogs` object ([src/main/kotlin/net/portswigger/mcp/config/Dialogs.kt]()).

## Design System Architecture

The design system is implemented as a singleton `Design` object that provides resources and component factories. It is supported by specialized components like `ResponsiveColumnsPanel` for layout and `WarningLabel` for status feedback.

```mermaid
graph TB
    Design["Design object<br/>(Design.kt)"]
    
    subgraph Resources["Design Resources"]
        Colors["Colors<br/>UIManager integration"]
        Typography["Typography<br/>Font scales"]
        Spacing["Spacing<br/>Scale factor"]
    end
    
    subgraph ComponentFactories["Component Factories"]
        Buttons["Button factories<br/>createFilledButton()<br/>createOutlinedButton()<br/>createTextButton()"]
        ToggleFactory["Toggle factory<br/>createToggleSwitch()"]
        Labels["Label factory<br/>createSectionLabel()"]
    end

    subgraph LayoutComponents["Layout & Specialized"]
        RCP["ResponsiveColumnsPanel<br/>(ResponsiveColumnsPanel.kt)"]
        WL["WarningLabel<br/>(WarningLabel.kt)"]
    end
    
    subgraph DialogSystem["Dialog System"]
        DialogsObj["Dialogs object<br/>(Dialogs.kt)"]
        MessageDialog["showMessageDialog()"]
        ConfirmDialog["showConfirmDialog()"]
        InputDialog["showInputDialog()"]
    end
    
    Design --> Resources
    Design --> ComponentFactories
    
    DialogsObj --> MessageDialog
    DialogsObj --> ConfirmDialog
    DialogsObj --> InputDialog
    
    Resources --> ComponentFactories
    Resources --> DialogsObj
    
    RCP -.-> Design
    WL -.-> Design
```

**Sources**: [src/main/kotlin/net/portswigger/mcp/config/Design.kt:14-15](), [src/main/kotlin/net/portswigger/mcp/config/Dialogs.kt:12-13](), [src/main/kotlin/net/portswigger/mcp/config/components/ResponsiveColumnsPanel.kt:12-12]()

### Burp Suite Theme Integration

The design system integrates with Burp Suite's theme system through `UIManager`. All color, typography, and spacing values are dynamically retrieved from `UIManager` with fallback defaults. This ensures the extension respects the user's theme preferences (light/dark mode).

Each color property uses `UIManager.getColor()` with a fallback:
[src/main/kotlin/net/portswigger/mcp/config/Design.kt:17-17]()

**Sources**: [src/main/kotlin/net/portswigger/mcp/config/Design.kt:16-33]()

## Colors

The `Design.Colors` object provides semantic color tokens that map to Burp Suite's theme:

| Color Token | UIManager Key | Purpose | Fallback |
|------------|---------------|---------|----------|
| `primary` | `Burp.primaryButtonBackground` | Primary actions, emphasis | `#D86633` |
| `onPrimary` | `Burp.primaryButtonForeground` | Text on primary background | `White` |
| `surface` | `Panel.background` | Panel backgrounds | `#FFFBFF` |
| `onSurface` | `Label.foreground` | Primary text | `#1A1A1A` |
| `onSurfaceVariant` | `Label.disabledForeground` | Secondary text | `#666666` |
| `outline` | `Component.borderColor` | Borders, dividers | `#CCCCCC` |
| `error` | `Burp.errorColor` | Error states | `#B3261E` |
| `warning` | `Burp.warningColor` | Warning states | `#F57C00` |
| `listAlternatingBackground`| `List.alternateRowColor` | Alternating list rows | `#FAFAFA` |

**Sources**: [src/main/kotlin/net/portswigger/mcp/config/Design.kt:16-33]()

## Typography

The `Design.Typography` object provides a typographic scale based on the base font from `UIManager`:

| Type Scale | Font Weight | Size Multiplier | Usage |
|-----------|-------------|-----------------|-------|
| `headlineMedium` | Bold | 2.0× | Main headings |
| `titleMedium` | Bold | 1.14× | Section titles |
| `bodyLarge` | Plain | 1.14× | Emphasized body text |
| `bodyMedium` | Plain | 1.0× | Regular body text |
| `labelLarge` | Bold | 1.0× | Button labels, form labels |

The base font is retrieved from `UIManager.getFont("Label.font")` with a fallback to `Font("Inter", Font.PLAIN, 14)` ([src/main/kotlin/net/portswigger/mcp/config/Design.kt:36-36]()).

**Sources**: [src/main/kotlin/net/portswigger/mcp/config/Design.kt:35-45]()

## Spacing

The `Design.Spacing` object provides a 4-point spacing scale that adapts to the base font size:

| Spacing Token | Base Value | Minimum Value | Usage |
|--------------|------------|---------------|-------|
| `SM` | 8px | 4px | Tight spacing, button padding |
| `MD` | 16px | 8px | Standard spacing between elements |
| `LG` | 24px | 12px | Section spacing, margins |
| `XL` | 32px | 16px | Large gaps, dialog padding |

The spacing values scale with the base font size using a scale factor: `scaleFactor = baseSize / 14f` ([src/main/kotlin/net/portswigger/mcp/config/Design.kt:49-49]()).

**Sources**: [src/main/kotlin/net/portswigger/mcp/config/Design.kt:47-55]()

## Buttons

The design system provides three button variants, each implemented as a factory method that returns a customized `JButton`:

| Factory Method | Style | Usage |
|----------------|-------|-------|
| `createFilledButton` | `Colors.primary` background, `Colors.onPrimary` text | Primary actions |
| `createOutlinedButton` | `Colors.surface` background, `Colors.outline` border | Secondary actions |
| `createTextButton` | Transparent background, `Colors.primary` text | Tertiary actions |

All buttons use automatic text-fit sizing via `calculateTextFitSize()` ([src/main/kotlin/net/portswigger/mcp/config/Design.kt:57-73]()), ensuring a minimum width of 80px and height of 40px ([src/main/kotlin/net/portswigger/mcp/config/Design.kt:70-71]()).

**Sources**: [src/main/kotlin/net/portswigger/mcp/config/Design.kt:87-152]()

## Layout and Specialized Components

### ResponsiveColumnsPanel

`ResponsiveColumnsPanel` provides a dynamic layout that shifts between a single-column and two-column view based on the panel width.

```mermaid
graph LR
    subgraph Thresholds["Width Thresholds"]
        TwoCol["minWidthForTwoColumns: 900px"]
        LargePad["minWidthForLargePadding: 700px"]
    end

    subgraph LayoutLogic["doLayout() Logic"]
        WidthCheck{"Check Width"}
        WidthCheck -- ">= 900px" --> TwoColumn["GridBagLayout<br/>Left: 35% weight<br/>Right: 65% weight"]
        WidthCheck -- "< 900px" --> SingleColumn["BoxLayout (Y_AXIS)<br/>Stacked vertically"]
    end

    ResponsiveColumnsPanel["ResponsiveColumnsPanel<br/>(ResponsiveColumnsPanel.kt)"] --> WidthCheck
```

**Sources**: [src/main/kotlin/net/portswigger/mcp/config/components/ResponsiveColumnsPanel.kt:12-44]()

### WarningLabel

A specialized `JLabel` used for displaying status or validation warnings. It uses the `Burp.warningBarBackground` color from `UIManager` ([src/main/kotlin/net/portswigger/mcp/config/components/WarningLabel.kt:8-8]()).

**Sources**: [src/main/kotlin/net/portswigger/mcp/config/components/WarningLabel.kt:6-16]()

## Dialogs

The `Dialogs` object provides standardized modal dialogs that maintain visual consistency.

### showMessageDialog

Displays an informational message with a semantic icon.

**Signature**: `fun showMessageDialog(parent: Component?, message: String, messageType: Int)`

**Icon Mapping**:
- `JOptionPane.ERROR_MESSAGE`: "⚠" in `Design.Colors.error` ([src/main/kotlin/net/portswigger/mcp/config/Dialogs.kt:66-68]())
- `JOptionPane.WARNING_MESSAGE`: "⚠" in `Design.Colors.warning` ([src/main/kotlin/net/portswigger/mcp/config/Dialogs.kt:73-75]())
- `JOptionPane.INFORMATION_MESSAGE`: "ⓘ" in `Design.Colors.primary` ([src/main/kotlin/net/portswigger/mcp/config/Dialogs.kt:80-82]())

**Sources**: [src/main/kotlin/net/portswigger/mcp/config/Dialogs.kt:60-125]()

### showConfirmDialog

Displays a confirmation dialog with configurable button sets.

**Option Types**:
- `JOptionPane.YES_NO_OPTION`: "No" (outlined) and "Yes" (filled) buttons ([src/main/kotlin/net/portswigger/mcp/config/Dialogs.kt:156-167]())
- `JOptionPane.OK_CANCEL_OPTION`: "Cancel" (outlined) and "OK" (filled) buttons ([src/main/kotlin/net/portswigger/mcp/config/Dialogs.kt:173-184]())

**Sources**: [src/main/kotlin/net/portswigger/mcp/config/Dialogs.kt:127-198]()

### showInputDialog

Displays a dialog with a text input field. It includes logic to handle the `Enter` key for submission and `Escape` for cancellation ([src/main/kotlin/net/portswigger/mcp/config/Dialogs.kt:246-261]()).

**Sources**: [src/main/kotlin/net/portswigger/mcp/config/Dialogs.kt:200-283]()

## Validation

The `ConfigValidation` object provides logic for ensuring user-entered server settings are correct before application.

**Validation Rules**:
- **Host**: Must be non-empty and match `^[a-zA-Z0-9.-]+$` ([src/main/kotlin/net/portswigger/mcp/config/ConfigValidation.kt:9-11]()).
- **Port**: Must be a valid number between 1024 and 65535 ([src/main/kotlin/net/portswigger/mcp/config/ConfigValidation.kt:13-19]()).

**Sources**: [src/main/kotlin/net/portswigger/mcp/config/ConfigValidation.kt:3-23]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt](src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt)
- [src/test/kotlin/net/portswigger/mcp/ProxyEndToEndTest.kt](src/test/kotlin/net/portswigger/mcp/ProxyEndToEndTest.kt)
- [src/test/kotlin/net/portswigger/mcp/TestStdioMcpClient.kt](src/test/kotlin/net/portswigger/mcp/TestStdioMcpClient.kt)
- [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt](src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt)

</details>



The test suite validates server lifecycle, client connectivity, tool functionality, and edition-specific behavior. Tests are written in Kotlin using JUnit 5 and MockK for mocking Burp Suite APIs.

## Test Structure

The test suite is organized into three primary test classes covering integration, tool logic, and end-to-end proxy communication:

| Test Class | Purpose | Location |
|------------|---------|----------|
| `McpServerIntegrationTest` | Server lifecycle and SSE connectivity tests | [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt]() |
| `ToolsKtTest` | Tool functionality tests organized by category | [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt]() |
| `ProxyEndToEndTest` | Full stack: Stdio Client ↔ Proxy Subprocess ↔ SSE Server | [src/test/kotlin/net/portswigger/mcp/ProxyEndToEndTest.kt]() |

For details on server lifecycle and connection testing, see [Integration Tests](#8.1).
For details on tool implementation testing and mocking, see [Tool Tests](#8.2).
For details on the client implementations used in tests, see [Test Client](#8.3).

### Test Dependencies

The test suite depends on:

- **JUnit 5**: Test framework with `@Test`, `@BeforeEach`, `@AfterEach`, `@Nested` annotations.
- **MockK**: Mocking framework for creating relaxed mocks of `MontoyaApi` and related interfaces [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:48]().
- **Kotlin Coroutines**: `runBlocking` and `delay` for asynchronous test execution [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:8-9]().
- **kotlinx.serialization**: JSON encoding for test parameters [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:29-30]().

Sources: [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:1-15](), [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:1-41](), [src/test/kotlin/net/portswigger/mcp/ProxyEndToEndTest.kt:1-22]()

### Test Architecture Diagram

```mermaid
graph TB
    subgraph TestClasses["Test Classes"]
        McpServerIntegrationTest["McpServerIntegrationTest"]
        ToolsKtTest["ToolsKtTest"]
        ProxyEndToEndTest["ProxyEndToEndTest"]
    end
    
    subgraph TestClients["Test Clients"]
        TestSseMcpClient["TestSseMcpClient"]
        TestStdioMcpClient["TestStdioMcpClient"]
    end
    
    subgraph Subprocess["External Process"]
        ProxyJar["mcp-proxy-all.jar"]
    end
    
    subgraph SystemUnderTest["System Under Test"]
        KtorServerManager["KtorServerManager"]
        McpConfig["McpConfig"]
        Tools_kt["Tools.kt"]
    end
    
    subgraph BurpMocks["Burp API Mocks"]
        MontoyaApi_Mock["MontoyaApi"]
        PersistedObject_Mock["PersistedObject"]
    end

    McpServerIntegrationTest --> TestSseMcpClient
    ToolsKtTest --> TestSseMcpClient
    ProxyEndToEndTest --> TestStdioMcpClient
    
    TestSseMcpClient -->|"SSE"| KtorServerManager
    TestStdioMcpClient -->|"Stdio"| ProxyJar
    ProxyJar -->|"SSE"| KtorServerManager
    
    KtorServerManager --> McpConfig
    KtorServerManager --> Tools_kt
    McpConfig --> PersistedObject_Mock
    Tools_kt --> MontoyaApi_Mock
```

Sources: [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:18-20](), [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:47-49](), [src/test/kotlin/net/portswigger/mcp/ProxyEndToEndTest.kt:31-60]()

## Test Patterns

### Mock Setup Pattern

Tests follow a consistent pattern for initializing the `McpConfig` with mocked persistence:

**Mock Configuration in ToolsKtTest:**
```kotlin
val persistedObject = mockk<PersistedObject>().apply {
    every { getBoolean("enabled") } returns true
    every { getBoolean("configEditingTooling") } returns true
    // ...
}
config = McpConfig(persistedObject, mockLogging)
```

Sources: [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:57-76](), [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:25-39]()

### Server Lifecycle Pattern

Tests start the `KtorServerManager` in `@BeforeEach` and ensure it is fully running before proceeding:

```mermaid
stateDiagram-v2
    [*] --> BeforeEach
    BeforeEach --> FindPort: findAvailablePort()
    FindPort --> StartServer: serverManager.start(config)
    StartServer --> Polling: delay(100)
    Polling --> ServerRunning: state is ServerState.Running
    ServerRunning --> ConnectClient: client.connectToServer()
    ConnectClient --> ExecuteTest
    ExecuteTest --> AfterEach
    AfterEach --> StopServer: serverManager.stop()
    StopServer --> [*]
```

Sources: [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:41-74](), [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:131-158]()

## Integration and End-to-End Testing

### McpServerIntegrationTest
Validates that the `KtorServerManager` correctly registers tools and handles SSE connections from a `TestSseMcpClient`. It verifies that core tools like `output_project_options` are present in the MCP tool list [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:77-94]().

### ProxyEndToEndTest
Verifies the full communication chain used by Stdio-based clients (like Claude Desktop). It spawns the `mcp-proxy-all.jar` as a subprocess and uses `TestStdioMcpClient` to communicate through it to the SSE server [src/test/kotlin/net/portswigger/mcp/ProxyEndToEndTest.kt:25-30]().

- **Subprocess Launch**: Uses `ProcessBuilder` to run the proxy JAR with the `--sse-url` argument [src/test/kotlin/net/portswigger/mcp/ProxyEndToEndTest.kt:87-94]().
- **Stdio Transport**: Connects the test client to the process's `inputStream` and `outputStream` [src/test/kotlin/net/portswigger/mcp/ProxyEndToEndTest.kt:107]().

Sources: [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:77-94](), [src/test/kotlin/net/portswigger/mcp/ProxyEndToEndTest.kt:82-115]()

## Tool Testing (`ToolsKtTest`)

`ToolsKtTest` contains exhaustive tests for individual MCP tools, grouped by category using JUnit `@Nested` classes.

| Category | Coverage |
|----------|----------|
| **HTTP Tools** | Line ending normalization, HTTP/2 pseudo-header ordering [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:161-351]() |
| **Utility Tools** | URL/Base64 encoding/decoding, random string generation [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:354-473]() |
| **Config Tools** | Task engine state, Proxy intercept state, Permission enforcement [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:475-591]() |
| **Editor Tools** | Getting/setting text in active Burp editors [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:593-685]() |
| **Paginated Tools** | Offset and count logic for Proxy history [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:687-755]() |

Sources: [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:160-755]()

## Test Utilities

### Port Allocation
Tests use `ServerSocket(0)` to dynamically find an available port on the host to avoid collisions during parallel execution or CI runs.
Sources: [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:62-64](), [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:152]()

### Result Validation
The `expectTextContent` helper method simplifies assertions by validating that a `CallToolResultBase` contains exactly one `TextContent` object and returning its value.
Sources: [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:83-106]()

## Running Tests

Tests can be executed via Gradle:
```bash
./gradlew test
```
Note: `ProxyEndToEndTest` requires `libs/mcp-proxy-all.jar` to be present, which is typically built via the `embedProxyJar` task [src/test/kotlin/net/portswigger/mcp/ProxyEndToEndTest.kt:28-29]().

---

# Page: Integration Tests

# Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt](src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt)

</details>



## Purpose and Scope

Integration tests verify end-to-end behavior of the MCP server within a simulated Burp Suite environment. These tests validate that the Ktor HTTP server starts correctly, accepts client connections over SSE, and exposes MCP tools as expected. The integration test suite focuses on server lifecycle management and basic protocol interactions, ensuring that the server can be embedded and operated within Burp Suite's extension framework.

For testing individual tool implementations, see [Tool Tests](). For details on the test client used to simulate MCP client connections, see [Test Client]().

---

## Test Infrastructure

The integration test suite uses the following infrastructure:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| JUnit 5 | Test framework | Provides `@Test`, `@BeforeEach`, `@AfterEach` annotations |
| MockK | Mocking library | Creates mock instances of `MontoyaApi`, `PersistedObject`, `Logging` |
| Kotlin Coroutines | Async testing | Uses `runBlocking` for coordinating async server operations |
| TestSseMcpClient | MCP client simulator | Custom client for testing SSE connections and protocol operations |
| Dynamic port allocation | Port management | Uses `ServerSocket(0)` to find available ports for test isolation |

### Test Architecture

```mermaid
graph TB
    subgraph "Test Class: McpServerIntegrationTest"
        TestClass["McpServerIntegrationTest"]
        BeforeEach["@BeforeEach setup()"]
        AfterEach["@AfterEach tearDown()"]
        TestMethod["@Test methods"]
    end
    
    subgraph "Mock Infrastructure"
        MockMontoya["mockk<MontoyaApi>"]
        MockPersisted["mockk<PersistedObject>"]
        MockLogging["mockk<Logging>"]
    end
    
    subgraph "Real Components Under Test"
        ServerMgr["KtorServerManager"]
        McpCfg["McpConfig"]
        KtorServer["Ktor HTTP Server"]
    end
    
    subgraph "Test Client"
        TestClient["TestSseMcpClient"]
        SSEConnection["SSE Connection"]
    end
    
    TestClass -->|creates| MockMontoya
    TestClass -->|creates| MockPersisted
    TestClass -->|creates| MockLogging
    
    MockPersisted -->|injected into| McpCfg
    MockLogging -->|injected into| McpCfg
    MockMontoya -->|injected into| ServerMgr
    
    BeforeEach -->|calls| ServerMgr
    ServerMgr -->|starts| KtorServer
    
    TestMethod -->|uses| TestClient
    TestClient -->|connects via| SSEConnection
    SSEConnection -->|to| KtorServer
    
    AfterEach -->|disconnects| TestClient
    AfterEach -->|stops| ServerMgr
```

**Sources**: [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:1-95]()

---

## McpServerIntegrationTest Class

The main integration test class is `McpServerIntegrationTest` located at [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:17-95](). This class tests the complete server lifecycle from startup through client interaction to shutdown.

### Class Structure

```mermaid
classDiagram
    class McpServerIntegrationTest {
        -TestSseMcpClient client
        -MontoyaApi api
        -KtorServerManager serverManager
        -int testPort
        -PersistedObject persistedObject
        -boolean serverStarted
        -Logging mockLogging
        -McpConfig config
        +setup() void
        +tearDown() void
        +findAvailablePort() int
        +server_should_accept_connections_and_list_tools() void
    }
    
    class TestSseMcpClient {
        +connectToServer(url: String)
        +isConnected() Boolean
        +listTools() List~Tool~
        +ping() PingResult
        +close()
    }
    
    class KtorServerManager {
        +start(config: McpConfig, callback)
        +stop(callback)
    }
    
    class McpConfig {
        +host: String
        +port: Int
        +enabled: Boolean
    }
    
    McpServerIntegrationTest --> TestSseMcpClient : uses
    McpServerIntegrationTest --> KtorServerManager : manages
    McpServerIntegrationTest --> McpConfig : configures
```

**Sources**: [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:17-40]()

### Mock Configuration

The test initializes mocks in the `init` block [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:25-32]():

| Mock | Behavior | Purpose |
|------|----------|---------|
| `persistedObject.getBoolean(any())` | Returns `true` | Simulates enabled server state |
| `persistedObject.getString(any())` | Returns `"127.0.0.1"` | Sets test server host |
| `persistedObject.getInteger("port")` | Returns `testPort` | Uses dynamically allocated port |
| `persistedObject.setBoolean/String/Integer()` | Returns `Unit` | Allows config writes without errors |
| `mockLogging.logToError/Output()` | Returns `Unit` | Suppresses log output during tests |

The `McpConfig` instance is created with these mocked dependencies [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:39](), ensuring that configuration state is controlled and predictable.

**Sources**: [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:19-40]()

---

## Test Lifecycle Management

### Server Startup Process

The `@BeforeEach setup()` method [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:41-60]() performs the following sequence:

```mermaid
sequenceDiagram
    participant Test as "McpServerIntegrationTest"
    participant ServerMgr as "KtorServerManager"
    participant Config as "McpConfig"
    participant Ktor as "Ktor Server"
    
    Test->>Test: "findAvailablePort()"
    Note over Test: "Dynamic port allocation"
    
    Test->>ServerMgr: "start(config, callback)"
    ServerMgr->>Config: "Read host, port, permissions"
    ServerMgr->>Ktor: "embeddedServer(...).start()"
    Ktor-->>ServerMgr: "Server running"
    ServerMgr->>Test: "callback(ServerState.Running)"
    Test->>Test: "serverStarted = true"
    
    loop "Wait for server (max 10 attempts)"
        Test->>Test: "delay(100ms)"
        alt "serverStarted == true"
            Test->>Test: "Break loop"
        else "attempts >= 10"
            Test->>Test: "throw IllegalStateException"
        end
    end
```

**Sources**: [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:41-60]()

### Key Startup Components

1. **Port Allocation** [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:62-64]():
   - Uses `ServerSocket(0)` to find an available port
   - Ensures test isolation by avoiding port conflicts
   - Port stored in `testPort` field for client connections

2. **Callback Mechanism** [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:43-47]():
   - Monitors server state transitions
   - Sets `serverStarted = true` when `ServerState.Running` is received
   - Enables synchronous waiting in async context

3. **Startup Verification** [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:49-59]():
   - Polls `serverStarted` flag every 100ms
   - Fails fast after 1 second (10 attempts) if server doesn't start
   - Throws `IllegalStateException` with descriptive message

**Sources**: [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:41-64]()

### Server Shutdown Process

The `@AfterEach tearDown()` method [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:66-74]() performs cleanup:

```mermaid
sequenceDiagram
    participant Test as "McpServerIntegrationTest"
    participant Client as "TestSseMcpClient"
    participant ServerMgr as "KtorServerManager"
    participant Ktor as "Ktor Server"
    
    Test->>Client: "isConnected()?"
    
    alt "Client connected"
        Test->>Client: "close()"
        Client->>Ktor: "Close SSE connection"
    end
    
    Test->>ServerMgr: "stop(callback)"
    ServerMgr->>Ktor: "stop(gracePeriod, timeout)"
    Ktor-->>ServerMgr: "Server stopped"
    ServerMgr->>Test: "callback(ServerState.Stopped)"
```

**Sources**: [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:66-74]()

---

## Connection and Tool Listing Test

The primary test method `server should accept connections and list tools` [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:76-94]() validates core server functionality:

### Test Execution Flow

```mermaid
flowchart TD
    Start["Test execution begins"]
    Connect["client.connectToServer(url)"]
    CheckConn{"client.isConnected()"}
    AssertConn["assertTrue: Client connected"]
    ListTools["client.listTools()"]
    CheckEmpty{"tools.isEmpty()"}
    AssertNotEmpty["assertFalse: Tools exist"]
    GetNames["Extract tool names"]
    CheckProject{"toolNames.contains('output_project_options')"}
    AssertProject["assertTrue: Tool present"]
    CheckUser{"toolNames.contains('output_user_options')"}
    AssertUser["assertTrue: Tool present"]
    Ping["client.ping()"]
    CheckPing{"pingResult != null"}
    AssertPing["assertNotNull: Ping successful"]
    Success["Test passes"]
    Fail["fail(): Connection failed"]
    
    Start --> Connect
    Connect --> CheckConn
    CheckConn -->|"false"| Fail
    CheckConn -->|"true"| AssertConn
    AssertConn --> ListTools
    ListTools --> CheckEmpty
    CheckEmpty -->|"true"| Fail
    CheckEmpty -->|"false"| AssertNotEmpty
    AssertNotEmpty --> GetNames
    GetNames --> CheckProject
    CheckProject -->|"false"| Fail
    CheckProject -->|"true"| AssertProject
    AssertProject --> CheckUser
    CheckUser -->|"false"| Fail
    CheckUser -->|"true"| AssertUser
    AssertUser --> Ping
    Ping --> CheckPing
    CheckPing -->|"null"| Fail
    CheckPing -->|"not null"| AssertPing
    AssertPing --> Success
```

**Sources**: [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:76-94]()

### Test Assertions

The test performs the following validations:

| Assertion | Location | Purpose |
|-----------|----------|---------|
| `assertTrue(client.isConnected())` | Line 80 | Verifies SSE connection established |
| `assertFalse(tools.isEmpty())` | Line 83 | Confirms tools are registered |
| `assertTrue(toolNames.contains("output_project_options"))` | Line 86 | Validates specific tool availability |
| `assertTrue(toolNames.contains("output_user_options"))` | Line 87 | Validates specific tool availability |
| `assertNotNull(pingResult)` | Line 90 | Confirms server responds to ping |

### Tested Tool Names

The test specifically verifies two configuration tools:
- `output_project_options`: Outputs Burp Suite project-level configuration [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:86]()
- `output_user_options`: Outputs Burp Suite user-level configuration [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:87]()

These tools are representative of the MCP server's ability to expose Burp Suite functionality through the Model Context Protocol.

**Sources**: [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:76-94]()

---

## Running Integration Tests

### Using Gradle

Execute all integration tests with:

```bash
./gradlew test
```

Run only the integration test class:

```bash
./gradlew test --tests McpServerIntegrationTest
```

Run a specific test method:

```bash
./gradlew test --tests "McpServerIntegrationTest.server should accept connections and list tools"
```

### Test Output

Test results are available in:
- Console output during build
- HTML report: `build/reports/tests/test/index.html`
- XML results: `build/test-results/test/`

### Test Dependencies

The integration tests require:
- JUnit 5 (Jupiter) [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:14]()
- MockK for Kotlin mocking [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:6-7]()
- Kotlin coroutines for async coordination [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:8-9]()
- `TestSseMcpClient` [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:18]()

No external services or network access required—all dependencies are mocked.

**Sources**: [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:1-15]()

---

## Test Isolation and Reliability

### Port Allocation Strategy

The `findAvailablePort()` method [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:62-64]() ensures test reliability:

```kotlin
private fun findAvailablePort(): Int {
    return ServerSocket(0).use { it.localPort }
}
```

This approach:
- Allows parallel test execution without port conflicts
- Works across different development environments
- Prevents failures due to hardcoded port numbers

### Cleanup Guarantees

The `@AfterEach` annotation ensures cleanup runs even if tests fail:
- Client connections are closed [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:68-72]()
- Server is stopped [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:73]()
- Resources are released for subsequent tests

### Timeout Protection

Server startup includes timeout logic [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:49-59]():
- Maximum wait time: 1 second (10 attempts of 100ms)
- Prevents infinite hangs if server fails to start
- Provides clear error message for debugging

**Sources**: [src/test/kotlin/net/portswigger/mcp/McpServerIntegrationTest.kt:41-74]()

---

# Page: Tool Tests

# Tool Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/kotlin/net/portswigger/mcp/config/McpConfigTest.kt](src/test/kotlin/net/portswigger/mcp/config/McpConfigTest.kt)
- [src/test/kotlin/net/portswigger/mcp/config/TargetValidationTest.kt](src/test/kotlin/net/portswigger/mcp/config/TargetValidationTest.kt)
- [src/test/kotlin/net/portswigger/mcp/security/HttpRequestSecurityTest.kt](src/test/kotlin/net/portswigger/mcp/security/HttpRequestSecurityTest.kt)
- [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt](src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt)

</details>



This document describes the test suite for MCP tools exposed by the Burp Suite extension. The tests verify that each tool correctly interacts with the Burp Montoya API and produces expected output for AI clients. For information about the tools themselves, see [MCP Tools](). For integration tests of the server infrastructure, see [Integration Tests](). For the test client implementation, see [Test Client]().

## Purpose and Scope

The tool tests in `src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt` validate:

- **Tool registration and invocation** through the MCP protocol [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:178-191]()
- **Parameter handling** for each tool's input schema [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:180-184]()
- **Burp API interactions** via mocked Montoya API calls [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:48]()
- **Response formatting** and error handling [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:83-106]()
- **Permission checks** for sensitive operations [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:552-590]()
- **Edition-specific functionality** (Professional vs Community) [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:764-799]()
- **Pagination behavior** for history and data access tools [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:687-755]()

Tests use a real Ktor server with mocked Burp API dependencies to ensure tools behave correctly in an environment that closely resembles production.

**Sources**: [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:1-41]()

## Test Architecture

The test architecture combines real server infrastructure with mocked Burp API calls to provide realistic testing without requiring a full Burp Suite instance.

Title: Tool Test Component Interaction
```mermaid
graph TB
    subgraph "Test Class: ToolsKtTest"
        TestCase["Test Case<br/>(e.g., http1 line endings)"]
        Setup["@BeforeEach setup()<br/>Initialize server & client"]
        Teardown["@AfterEach tearDown()<br/>Cleanup resources"]
    end
    
    subgraph "Real Components"
        KtorServer["KtorServerManager<br/>Real Ktor server instance"]
        TestClient["TestSseMcpClient<br/>Real SSE MCP client"]
        ToolRegistry["Tool registration<br/>via mcpTool DSL"]
    end
    
    subgraph "Mocked Components"
        MockAPI["MontoyaApi (relaxed mock)"]
        MockHTTP["Http service mock"]
        MockProxy["Proxy mock"]
        MockUtils["Utilities mocks"]
        MockConfig["McpConfig<br/>with PersistedObject mock"]
    end
    
    subgraph "Test Flow"
        Invoke["client.callTool()<br/>Send MCP request"]
        Execute["Tool handler executes"]
        VerifyMock["verify() calls<br/>Check API usage"]
        AssertResult["expectTextContent()<br/>Validate response"]
    end
    
    Setup -->|"creates & starts"| KtorServer
    Setup -->|"connects"| TestClient
    Setup -->|"configures"| MockConfig
    
    TestCase --> Invoke
    Invoke --> TestClient
    TestClient -->|"SSE request to<br/>http://127.0.0.1:testPort"| KtorServer
    KtorServer -->|"routes to"| ToolRegistry
    ToolRegistry --> Execute
    
    Execute -->|"calls"| MockAPI
    MockAPI -.->|"returns from"| MockHTTP
    MockAPI -.->|"returns from"| MockProxy
    MockAPI -.->|"returns from"| MockUtils
    
    Execute -->|"checks permissions"| MockConfig
    Execute -->|"returns CallToolResult"| TestClient
    
    TestCase --> VerifyMock
    VerifyMock -->|"verifies calls to"| MockAPI
    
    TestCase --> AssertResult
    AssertResult -->|"checks content"| TestClient
    
    Teardown -->|"closes"| TestClient
    Teardown -->|"stops"| KtorServer
```

**Key Design Decisions**:

| Aspect | Approach | Rationale |
|--------|----------|-----------|
| Server | Real `KtorServerManager` instance [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:49]() | Tests actual HTTP/SSE handling and routing |
| Client | Real `TestSseMcpClient` [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:47]() | Tests actual MCP protocol communication |
| Burp API | Mocked `MontoyaApi` with MockK [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:48]() | Isolated from Burp Suite, fast execution |
| Configuration | Mocked `PersistedObject` [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:57]() | Controlled permission flags for testing |
| Port | Dynamic via `findAvailablePort()` [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:152]() | Prevents conflicts in parallel test execution |

**Sources**: [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:45-81]()

## Test Setup and Lifecycle

The test lifecycle ensures a clean environment for each test case with proper initialization and cleanup.

Title: Tool Test Lifecycle
```mermaid
stateDiagram-v2
    [*] --> TestClassInit: Test class instantiation
    
    TestClassInit --> MockSetup: init block executes
    MockSetup --> TestReady: All mocks configured
    
    TestReady --> BeforeEach: @BeforeEach setup()
    
    state BeforeEach {
        [*] --> SetupHttpMocks
        SetupHttpMocks --> StartServer
        StartServer --> WaitForRunning
        WaitForRunning --> ConnectClient
        ConnectClient --> PingServer
        PingServer --> [*]
    }
    
    BeforeEach --> TestExecution: Server running, client connected
    
    state TestExecution {
        [*] --> CallTool
        CallTool --> VerifyMocks
        VerifyMocks --> AssertResults
        AssertResults --> [*]
    }
    
    TestExecution --> AfterEach: Test complete
    
    state AfterEach {
        [*] --> CloseClient
        CloseClient --> StopServer
        StopServer --> [*]
    }
    
    AfterEach --> TestReady: Ready for next test
    TestReady --> TestCleanup: All tests complete
    TestCleanup --> [*]
    
    note right of MockSetup
        Creates:
        - MontoyaApi (relaxed)
        - PersistedObject mock
        - McpConfig with test settings
        - HTTP header static mocks
    end note
    
    note right of WaitForRunning
        Polls serverStarted flag
        for up to 3 seconds with
        100ms intervals
    end note
```

**Initialization Sequence** [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:56-81]():

1. **`init` block**: Creates mocked `MontoyaApi`, `PersistedObject`, and `McpConfig` with test-friendly defaults (all permissions enabled, config editing allowed).
2. **Static mocks**: Sets up `HttpHeader`, `HttpService`, and `HttpRequest` static factory methods.
3. **Dynamic port**: Allocates an available port using `findAvailablePort()`.

**Setup Method** [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:131-150]():

1. **HTTP header mocks**: Calls `setupHttpHeaderMocks()` to capture header creation.
2. **Server start**: Starts `KtorServerManager` with test config and state callback.
3. **Wait for ready**: Polls `serverStarted` flag with timeout of 30 attempts at 100ms.
4. **Client connection**: Connects `TestSseMcpClient` to `http://127.0.0.1:${testPort}`.
5. **Health check**: Issues ping request to verify connectivity.

**Teardown Method** [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:155-158]():

1. **Client cleanup**: Closes client connection if open.
2. **Server shutdown**: Stops Ktor server gracefully.

**Sources**: [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:56-158]()

## Test Organization

Tests are organized into nested inner classes that group related tool functionality.

| Nested Class | Purpose | Tool Coverage |
|--------------|---------|---------------|
| `HttpToolsTests` [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:161]() | HTTP request construction and sending | `send_http1_request`, `send_http2_request` |
| `UtilityToolsTests` [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:354]() | Encoding, decoding, and random generation | `url_encode`, `url_decode`, `base64_encode`, `base64_decode`, `generate_random_string` |
| `ConfigurationToolsTests` [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:475]() | Burp configuration manipulation | `set_task_execution_engine_state`, `set_proxy_intercept_state`, `set_project_options` |
| `EditorTests` [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:593]() | Active editor content access | `get_active_editor_contents`, `set_active_editor_contents` |
| `PaginatedToolsTests` [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:687]() | History and data pagination | `get_proxy_http_history` with offset/count |

**Sources**: [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:161-755]()

## Mocking Strategy

The test suite uses **MockK** for mocking with a two-tier strategy: relaxed mocks for the API surface and strict mocks for verification.

### Mock Configuration

**MontoyaApi Mock** [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:48]():
```kotlin
private val api = mockk<MontoyaApi>(relaxed = true)
```
- **Relaxed mode**: Automatically returns default values for unmocked methods.
- **Benefit**: Tests don't break when tools call additional API methods.

**PersistedObject Mock** [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:57-70]():
```kotlin
val persistedObject = mockk<PersistedObject>().apply {
    every { getBoolean("enabled") } returns true
    every { getBoolean("configEditingTooling") } returns true
    // ... other defaults ...
}
```
- **Test-friendly defaults**: Permissions enabled, approvals disabled.

**Static Mocks** [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:78-80]():
```kotlin
mockkStatic(HttpHeader::class)
mockkStatic(burp.api.montoya.http.HttpService::class)
mockkStatic(HttpRequest::class)
```
- **Factory methods**: Required for `HttpHeader.httpHeader()`, `HttpRequest.httpRequest()` calls.

### Slot-Based Verification

Tests use **slots** to capture and verify arguments passed to mocked methods:

Title: Argument Capture Pattern
```mermaid
graph LR
    Test["Test code"]
    Slot["capturedRequest<br/>slot&lt;HttpRequest&gt;"]
    Mock["httpService.sendRequest()"]
    Verify["Verification<br/>capturedRequest.captured"]
    
    Test -->|"1. Declares slot"| Slot
    Slot -->|"2. capture(slot)"| Mock
    Mock -->|"3. Tool calls"| Mock
    Mock -->|"4. Stores value"| Slot
    Verify -->|"5. Accesses"| Slot
```

**Example** [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:54,176-191]():
```kotlin
private val capturedRequest = slot<HttpRequest>()

every { httpService.sendRequest(capture(capturedRequest)) } returns httpResponse
// ... tool invocation ...
assertEquals("GET /foo HTTP/1.1\r\n...", capturedRequest.captured.toString())
```

**Sources**: [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:48-81,176-191]()

## Test Patterns

### Tool Invocation Pattern

Title: Tool Invocation Sequence
```mermaid
sequenceDiagram
    participant Test as "Test Method"
    participant Client as "TestSseMcpClient"
    participant Server as "KtorServerManager"
    participant Tool as "Tool Handler"
    participant Mock as "Mocked API"
    
    Test->>Client: callTool(name, params)
    Client->>Server: POST /mcp/v1/completion<br/>tools/call request
    Server->>Tool: Route to tool handler
    Tool->>Mock: Call Burp API method
    Mock-->>Tool: Return mocked response
    Tool-->>Server: CallToolResultBase
    Server-->>Client: SSE response
    Client-->>Test: Return result
    Test->>Test: expectTextContent()
    Test->>Mock: verify() calls
```

**Standard Test Structure** [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:365-377]():
1. **Setup mocks**: Configure method responses.
2. **Invoke tool**: Call `client.callTool(name, parameters)`.
3. **Assert result**: Use `expectTextContent()` helper.
4. **Verify mocks**: Check expected API methods were called.

### Response Validation Helper

The `expectTextContent()` extension function [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:83-106]() provides structured validation:

1. Ensures result is non-null.
2. Checks content array has exactly one element.
3. Verifies content is `TextContent` type.
4. Asserts exact text match if provided.

**Sources**: [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:83-106,365-377]()

## Tool-Specific Test Coverage

### HTTP Request Tools
- **Line Ending Normalization**: Verifies `send_http1_request` normalizes `\n` to `\r\n` [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:163-191]().
- **No Response Handling**: Returns `"<no response>"` when `sendRequest` returns null [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:194-220]().
- **HTTP/2 Formatting**: Validates pseudo-header and header handling [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:223-276]().
- **HTTP/2 Ordering**: Ensures pseudo-headers follow mandatory order (`:scheme`, `:method`, `:path`, `:authority`) [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:308-351]().

### Configuration Tools
- **Task Engine**: Tests state manipulation between `RUNNING` and `PAUSED` [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:477-513]().
- **Proxy Intercept**: Controls `proxy.enableIntercept()` and `proxy.disableIntercept()` [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:515-550]().
- **Permission Enforcement**: Verifies `set_project_options` is blocked when `configEditingTooling` is false [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:552-590]().

### Paginated Tools
- **Proxy History Pagination**: Tests correct offset/count logic across multiple pages [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:689-754]().
- **End of Data**: Returns `"Reached end of items"` when offset exceeds history size [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:746-753]().

**Sources**: [src/test/kotlin/net/portswigger/mcp/tools/ToolsKtTest.kt:163-754]()

## Configuration and Security Tests

Beyond `ToolsKtTest`, specific components have dedicated unit tests:

- **`McpConfigTest`**: Validates the persistence layer, auto-approve target management, and change listeners [src/test/kotlin/net/portswigger/mcp/config/McpConfigTest.kt:12-192]().
- **`TargetValidationTest`**: Verifies hostname, IP, and wildcard validation logic for auto-approval lists [src/test/kotlin/net/portswigger/mcp/config/TargetValidationTest.kt:7-62]().
- **`HttpRequestSecurityTest`**: Tests the permission system, including wildcard domain matching, case insensitivity, and user approval handler integration [src/test/kotlin/net/portswigger/mcp/security/HttpRequestSecurityTest.kt:16-180]().

**Sources**: [src/test/kotlin/net/portswigger/mcp/config/McpConfigTest.kt:1-192](), [src/test/kotlin/net/portswigger/mcp/config/TargetValidationTest.kt:1-62](), [src/test/kotlin/net/portswigger/mcp/security/HttpRequestSecurityTest.kt:1-180]()

---

# Page: Test Client

# Test Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/portswigger/mcp/schema/JsonSchema.kt](src/main/kotlin/net/portswigger/mcp/schema/JsonSchema.kt)
- [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt](src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt)
- [src/test/kotlin/net/portswigger/mcp/ProxyEndToEndTest.kt](src/test/kotlin/net/portswigger/mcp/ProxyEndToEndTest.kt)
- [src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt](src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt)
- [src/test/kotlin/net/portswigger/mcp/TestStdioMcpClient.kt](src/test/kotlin/net/portswigger/mcp/TestStdioMcpClient.kt)

</details>



## Purpose and Scope

This document describes the `TestSseMcpClient` and `TestStdioMcpClient` implementations, which are test utility classes that simulate MCP (Model Context Protocol) client connections for integration and end-to-end testing. These clients enable automated verification of the MCP server's behavior, tool registration, and transport layers (both SSE and Stdio).

For information about how these test clients are used in integration tests, see [Integration Tests](8.1). For details on how individual tools are tested, see [Tool Tests](8.2).

**Sources:** [src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt:1-85](), [src/test/kotlin/net/portswigger/mcp/TestStdioMcpClient.kt:1-47]()

## Overview

The test suite provides two distinct client implementations to mirror the two primary connection modes supported by the Burp MCP Server:

1.  **`TestSseMcpClient`**: A programmatic interface for testing the SSE endpoint. It wraps the MCP Kotlin SDK's `Client` class and uses Ktor's SSE plugin. It is typically used for fast, deterministic integration tests.
2.  **`TestStdioMcpClient`**: A client designed to communicate over standard input/output streams. This is primarily used in `ProxyEndToEndTest` [src/test/kotlin/net/portswigger/mcp/ProxyEndToEndTest.kt:31]() to verify the full stack: `TestStdioMcpClient` ↔ `mcp-proxy-all.jar` subprocess ↔ `KtorServerManager` (SSE).

**Key Characteristics:**
*   **Protocol Compliance**: Both use the official `io.modelcontextprotocol.kotlin.sdk.client.Client` [src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt:13](), [src/test/kotlin/net/portswigger/mcp/TestStdioMcpClient.kt:18]().
*   **Abstraction**: They provide simplified methods for `ping()`, `listTools()`, and `callTool()`.
*   **Lifecycle Management**: Support explicit `connectToServer()` and `close()` operations.

**Sources:** [src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt:11-16](), [src/test/kotlin/net/portswigger/mcp/TestStdioMcpClient.kt:16-18]()

## Implementation Details

### TestSseMcpClient (SSE Transport)

The `TestSseMcpClient` class [src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt:11]() implements direct SSE transport. It configures a Ktor `HttpClient` with the `SSE` and `HttpTimeout` plugins [src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt:20-26]().

```mermaid
classDiagram
    class TestSseMcpClient {
        -logger: Logger
        -mcp: Client
        -connected: Boolean
        -tools: List~Tool~
        +connectToServer(sseUrl: String)
        +isConnected() Boolean
        +ping() EmptyRequestResult
        +listTools() List~Tool~
        +callTool(toolName: String, arguments: Map) CallToolResultBase
        +close()
    }
    
    class Client {
        <<MCP SDK>>
        +connect(transport: Transport)
        +ping() EmptyRequestResult
        +listTools() ListToolsResult
        +callTool(name: String, args: Map) CallToolResultBase
        +close()
    }
    
    class SseClientTransport {
        <<MCP SDK>>
        +HttpClient httpClient
        +String urlString
    }
    
    TestSseMcpClient --> Client : uses
    TestSseMcpClient --> SseClientTransport : creates
```

**Sources:** [src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt:1-40]()

### TestStdioMcpClient (Stdio Transport)

The `TestStdioMcpClient` class [src/test/kotlin/net/portswigger/mcp/TestStdioMcpClient.kt:16]() uses `StdioClientTransport` [src/test/kotlin/net/portswigger/mcp/TestStdioMcpClient.kt:21](). It connects to a server by wrapping provided `InputStream` and `OutputStream` into buffered sinks and sources [src/test/kotlin/net/portswigger/mcp/TestStdioMcpClient.kt:22-23]().

```mermaid
classDiagram
    class TestStdioMcpClient {
        -mcp: Client
        +connectToServer(input: InputStream, output: OutputStream)
        +ping() EmptyRequestResult
        +listTools() List~Tool~
        +callTool(toolName: String, arguments: Map) CallToolResultBase
        +close()
    }
    
    class StdioClientTransport {
        <<MCP SDK>>
        +Source input
        +Sink output
    }
    
    TestStdioMcpClient --> Client : uses
    TestStdioMcpClient --> StdioClientTransport : creates
```

**Sources:** [src/test/kotlin/net/portswigger/mcp/TestStdioMcpClient.kt:16-28]()

## End-to-End Simulation Flow

The `ProxyEndToEndTest` demonstrates how these clients are used to simulate a real-world AI client (like Claude Desktop) connecting through the MCP Proxy to the Burp Server.

```mermaid
sequenceDiagram
    participant TC as "TestStdioMcpClient"
    participant P as "Proxy Process (mcp-proxy-all.jar)"
    participant S as "KtorServerManager (Burp)"
    
    Note over TC, S: Setup Phase
    S->>S: start(config)
    P->>P: ProcessBuilder(java -jar ... --sse-url)
    TC->>P: connectToServer(P.in, P.out)
    
    Note over TC, S: Test Execution
    TC->>P: listTools() (Stdio)
    P->>S: GET /sse (SSE)
    S-->>P: ListToolsResult
    P-->>TC: tools list (Stdio)
    
    TC->>P: callTool("url_encode", args)
    P->>S: POST /messages (SSE)
    S->>S: execute tool logic
    S-->>P: CallToolResult
    P-->>TC: result (Stdio)
```

**Key Components in Simulation:**
*   **`ProcessBuilder`**: Used to launch the proxy JAR with the `--sse-url` pointing to the local `KtorServerManager` [src/test/kotlin/net/portswigger/mcp/ProxyEndToEndTest.kt:87-94]().
*   **`connectClientWithRetry`**: A helper that attempts to establish the Stdio connection to the proxy process, retrying if the subprocess is not yet ready [src/test/kotlin/net/portswigger/mcp/ProxyEndToEndTest.kt:101-115]().

**Sources:** [src/test/kotlin/net/portswigger/mcp/ProxyEndToEndTest.kt:65-115]()

## Core Methods

### connectToServer
*   **SSE**: Takes a `sseUrl` string and establishes an HTTP SSE connection [src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt:18-30]().
*   **Stdio**: Takes an `InputStream` and `OutputStream` (usually from a `Process`) and establishes a JSON-RPC over Stdio connection [src/test/kotlin/net/portswigger/mcp/TestStdioMcpClient.kt:20-28]().

### ping
Sends an MCP `ping` request to verify the server is alive and responding [src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt:44-53](), [src/test/kotlin/net/portswigger/mcp/TestStdioMcpClient.kt:30-32]().

### listTools
Retrieves the list of tools registered on the server. In `TestSseMcpClient`, this also caches the result in a `tools` property [src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt:55-65](). In `TestStdioMcpClient`, it returns the list directly [src/test/kotlin/net/portswigger/mcp/TestStdioMcpClient.kt:34-36]().

### callTool
Invokes a specific tool by name with a map of arguments.
*   **Arguments**: `Map<String, Any>` representing the JSON parameters.
*   **Return**: `CallToolResultBase?`, which contains the tool's output or error status [src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt:67-74](), [src/test/kotlin/net/portswigger/mcp/TestStdioMcpClient.kt:38-40]().

### close
Gracefully shuts down the MCP client and its underlying transport [src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt:76-84](), [src/test/kotlin/net/portswigger/mcp/TestStdioMcpClient.kt:42-45]().

**Sources:** [src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt:44-84](), [src/test/kotlin/net/portswigger/mcp/TestStdioMcpClient.kt:30-45]()

## Design Decisions

### Transport Abstraction
By utilizing the MCP SDK's `Transport` interface, the test clients can switch between `SseClientTransport` and `StdioClientTransport` while sharing the same high-level `Client` logic. This ensures that the protocol behavior remains consistent regardless of the underlying communication medium.

### Error Handling in Tests
Both clients include logging and explicit exception throwing. In `TestSseMcpClient`, failures in `callTool` or `ping` are logged to an SLF4J logger before being re-thrown, ensuring that CI logs contain detailed failure reasons [src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt:50-51, 71-72]().

### Integration with Tool Schema
The test clients verify that the `inputSchema` generated by `asInputSchema()` [src/main/kotlin/net/portswigger/mcp/schema/JsonSchema.kt:47]() is correctly interpreted by the server. When `callTool` is invoked, the server uses `Json.decodeFromJsonElement` [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt:29]() to map the client's map of arguments back to the tool's input data class.

**Sources:** [src/test/kotlin/net/portswigger/mcp/TestSseMcpClient.kt:1-85](), [src/main/kotlin/net/portswigger/mcp/tools/McpTool.kt:25-34]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BappDescription.html](BappDescription.html)
- [BappManifest.bmf](BappManifest.bmf)
- [README.md](README.md)
- [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt](src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt)
- [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt](src/main/kotlin/net/portswigger/mcp/providers/Provider.kt)
- [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt](src/main/kotlin/net/portswigger/mcp/schema/serialization.kt)
- [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt](src/main/kotlin/net/portswigger/mcp/tools/Tools.kt)

</details>



This page provides definitions for codebase-specific terms, jargon, and abbreviations used in the Burp MCP Server extension. It serves as a reference for onboarding engineers to understand the domain-specific language and how it maps to the underlying implementation.

## Core Protocol Terms

### MCP (Model Context Protocol)
The open standard that enables AI models to interact with external tools and data sources. In this codebase, the server implements the MCP specification to expose Burp Suite's security testing capabilities to LLMs.
*   **Implementation**: The server is built using the `io.modelcontextprotocol.kotlin.sdk` [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:11-15]().
*   **Key Class**: `io.modelcontextprotocol.kotlin.sdk.server.Server` [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:36-42]().

### SSE (Server-Sent Events)
The primary transport mechanism used by the Burp MCP Server to communicate with clients over HTTP.
*   **Implementation**: Handled via Ktor's Netty engine [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:44-44]().
*   **Route**: The `/sse` endpoint is registered via the `mcp` DSL [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:95-97]().

### Stdio Proxy
A standalone bridge (packaged as `mcp-proxy-all.jar`) that converts Standard Input/Output (Stdio) communication from an AI client (like Claude Desktop) into SSE requests for the Burp MCP Server.
*   **Purpose**: Supports clients that do not natively support SSE [README.md:126-128]().
*   **Management**: Handled by `ProxyJarManager` and extracted via `ManualProxyInstallerProvider` [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:120-149]().

---

## Codebase Entity Mapping

The following diagram bridges the gap between natural language concepts and the specific classes/functions in the source code.

### Natural Language to Code Entity Space: Server & Tools
"A diagram showing how the MCP Server relates to Tool Registration and Security."

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["MCP Server"]
        B["Tool Definition"]
        C["Security Check"]
    end

    subgraph "Code Entity Space"
        A1["KtorServerManager"]
        B1["mcpTool<T>"]
        C1["HttpRequestSecurity"]
        C2["HistoryAccessSecurity"]
    end

    A --- A1
    B --- B1
    C --- C1
    C --- C2

    A1 -->|"initializes"| B1
    B1 -->|"calls"| C1
    B1 -->|"calls"| C2
    
    style A1 stroke-width:2px
    style B1 stroke-width:2px
    style C1 stroke-dasharray: 5 5
    style C2 stroke-dasharray: 5 5
```
**Sources**: [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:36-42](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:45-47](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:49-50](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:28-28]().

---

## Technical Definitions

### Provider
An abstraction for third-party AI client integrations. Providers handle the installation logic, such as modifying configuration files or extracting necessary binaries.
*   **Interface**: `Provider` [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:15-20]().
*   **Key Implementations**: 
    *   `ClaudeDesktopProvider`: Automates editing `claude_desktop_config.json` [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:22-65]().
    *   `ManualProxyInstallerProvider`: Allows users to save the `mcp-proxy.jar` to a custom location [src/main/kotlin/net/portswigger/mcp/providers/Provider.kt:120-149]().

### mcpTool
A Kotlin DSL function used to register Burp functionality as an MCP-compatible tool. It handles the mapping of JSON-RPC parameters to strongly-typed Kotlin data classes.
*   **Definition**: `fun Server.registerTools(...)` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:45-45]().
*   **Usage**: `mcpTool<T>(description) { ... }` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:47-47]().

### DNS Rebinding Protection
A security feature in `KtorServerManager` that validates `Origin`, `Host`, and `Referer` headers to prevent malicious websites from making unauthorized requests to the local MCP server.
*   **Logic**: Implemented in the `intercept(ApplicationCallPipeline.Call)` block [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:61-93]().
*   **Validation Functions**: `isValidOrigin`, `isValidHost`, and `isValidReferer` [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:138-195]().

### Serializable Form
Refers to the conversion of Montoya API objects (which are interfaces and not directly serializable) into simple data classes for JSON transmission over MCP.
*   **Location**: `net.portswigger.mcp.schema.serialization.kt` [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt:1-9]()
*   **Examples**: `AuditIssue.toSerializableForm()` [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt:10-10](), `ProxyHttpRequestResponse.toSerializableForm()` [src/main/kotlin/net/portswigger/mcp/schema/serialization.kt:47-47]().

---

## System Components Interaction

The following diagram illustrates the data flow from an AI Client through the various components defined in the glossary.

### Natural Language to Code Entity Space: Request Flow
"A diagram showing the flow of an HTTP request tool call from an AI Client to Burp Suite."

```mermaid
sequenceDiagram
    participant Client as "AI Client (Claude)"
    participant Proxy as "mcp-proxy-all.jar (Stdio Proxy)"
    participant Ktor as "KtorServerManager (SSE)"
    participant Tools as "Tools.kt (mcpTool)"
    participant Security as "HttpRequestSecurity"
    participant Burp as "Montoya API"

    Client->>Proxy: JSON-RPC (Stdio)
    Proxy->>Ktor: HTTP POST /sse (SSE)
    Ktor->>Tools: Dispatch to SendHttp1Request
    Tools->>Security: checkHttpRequestPermission()
    Security-->>Tools: Permission Granted
    Tools->>Burp: api.http().sendRequest()
    Burp-->>Tools: HttpResponse
    Tools-->>Ktor: Serialized String
    Ktor-->>Proxy: SSE Event
    Proxy-->>Client: JSON-RPC Response
```
**Sources**: [README.md:126-133](), [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:44-59](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:47-64](), [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:49-50]().

---

## Glossary Table

| Term | Code Pointer | Description |
| :--- | :--- | :--- |
| **Config Editing Tooling** | `McpConfig.configEditingTooling` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:165-165]() | A safety toggle that determines if the AI is allowed to modify Burp's project/user options. |
| **History Access Type** | `HistoryAccessType` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:19-19]() | Enum defining the scope of proxy history requested (e.g., HTTP vs WebSocket). |
| **Montoya Service** | `toMontoyaService()` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:60-60]() | Extension function that converts tool parameters into a Montoya `HttpService` object. |
| **Pseudo-Headers** | `pseudoHeaders` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:91-107]() | HTTP/2 specific headers (like `:method`, `:path`) handled explicitly during request construction. |
| **Task Execution Engine** | `TaskExecutionEngineState` [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:4-5]() | Burp component that manages scanning/auditing tasks, controllable via MCP tools. |

**Sources**: [src/main/kotlin/net/portswigger/mcp/tools/Tools.kt:1-170](), [src/main/kotlin/net/portswigger/mcp/config/McpConfig.kt]() (implied), [src/main/kotlin/net/portswigger/mcp/KtorServerManager.kt:1-136]().