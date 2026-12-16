<!-- source: DeepWiki mcp.deepwiki.com · repo PortSwigger/mcp-server · page 5 MCP Tools · fetched 2026-11-16 -->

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

