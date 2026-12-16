<!-- source: DeepWiki mcp.deepwiki.com · repo PortSwigger/mcp-server · page 8 Testing · fetched 2026-11-16 -->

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

