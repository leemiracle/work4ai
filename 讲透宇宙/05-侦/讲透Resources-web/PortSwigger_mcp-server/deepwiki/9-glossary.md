<!-- source: DeepWiki mcp.deepwiki.com · repo PortSwigger/mcp-server · page 9 Glossary · fetched 2026-11-16 -->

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