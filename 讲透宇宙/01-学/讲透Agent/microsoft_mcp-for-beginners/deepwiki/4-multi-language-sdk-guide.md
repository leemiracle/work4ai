<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mcp-for-beginners · page 4 Multi-Language SDK Guide · fetched 2026-11-13 -->

# Multi-Language SDK Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03-GettingStarted/01-first-server/README.md](03-GettingStarted/01-first-server/README.md)
- [03-GettingStarted/01-first-server/assets/tool.png](03-GettingStarted/01-first-server/assets/tool.png)
- [03-GettingStarted/01-first-server/solution/README.md](03-GettingStarted/01-first-server/solution/README.md)
- [03-GettingStarted/01-first-server/solution/java/src/main/java/com/microsoft/mcp/sample/client/SDKClient.java](03-GettingStarted/01-first-server/solution/java/src/main/java/com/microsoft/mcp/sample/client/SDKClient.java)
- [03-GettingStarted/01-first-server/solution/rust/src/main.rs](03-GettingStarted/01-first-server/solution/rust/src/main.rs)
- [03-GettingStarted/02-client/README.md](03-GettingStarted/02-client/README.md)
- [03-GettingStarted/03-llm-client/README.md](03-GettingStarted/03-llm-client/README.md)
- [03-GettingStarted/04-vscode/README.md](03-GettingStarted/04-vscode/README.md)
- [03-GettingStarted/samples/python/README.md](03-GettingStarted/samples/python/README.md)
- [03-GettingStarted/samples/python/mcp_calculator_server.py](03-GettingStarted/samples/python/mcp_calculator_server.py)
- [03-GettingStarted/samples/python/requirements.txt](03-GettingStarted/samples/python/requirements.txt)
- [03-GettingStarted/samples/python/test_calculator.py](03-GettingStarted/samples/python/test_calculator.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the Model Context Protocol (MCP) SDK implementations across six officially supported programming languages: Python, C#, Java, TypeScript, JavaScript, and Rust. The guide focuses on the architectural consistency of the protocol while highlighting language-idiomatic patterns for server and client development. 

For hands-on tutorials on building your first server and client, see [Getting Started Guide](#3). For detailed language-specific SDK documentation, see individual SDK guides: [Python SDK](#4.1), [C# SDK](#4.2), [Java SDK](#4.3), [TypeScript SDK](#4.4), [JavaScript SDK](#4.5), and [Rust SDK](#4.6).

## SDK Ecosystem Architecture

The MCP specification defines a language-agnostic protocol implemented consistently across all SDKs. Each SDK provides idiomatic interfaces while maintaining protocol compatibility.

### Official SDK Landscape

```mermaid
graph TB
    Spec["MCP Specification<br/>JSON-RPC 2.0<br/>Version: 2025-11-25"]
    
    subgraph "Server SDKs"
        TS_SDK["@modelcontextprotocol/sdk<br/>TypeScript/JavaScript<br/>McpServer class"]
        PY_SDK["mcp / FastMCP<br/>Python<br/>Decorator-based"]
        CS_SDK["ModelContextProtocol<br/>C# / .NET<br/>AddMcpServer()"]
        JV_SDK["spring-ai-starter-mcp-server-webflux<br/>Java / Spring AI<br/>@Tool annotations"]
        RS_SDK["rmcp<br/>Rust<br/>Macro-driven"]
    end
    
    subgraph "Client SDKs"
        TS_CLI["Client class<br/>TypeScript"]
        PY_CLI["ClientSession<br/>Python"]
        CS_CLI["McpClient<br/>C#"]
        JV_CLI["McpClient<br/>Java/LangChain4j"]
        RS_CLI["ServiceExt trait<br/>Rust"]
    end
    
    subgraph "Transport Implementations"
        STDIO["stdio<br/>Local Process"]
        HTTP["HTTP+SSE<br/>Remote Server"]
    end
    
    Spec --> TS_SDK
    Spec --> PY_SDK
    Spec --> CS_SDK
    Spec --> JV_SDK
    Spec --> RS_SDK
    
    TS_SDK -.uses.-> STDIO
    TS_SDK -.uses.-> HTTP
    PY_SDK -.uses.-> STDIO
    CS_SDK -.uses.-> STDIO
    JV_SDK -.uses.-> HTTP
    RS_SDK -.uses.-> STDIO
    
    TS_SDK --> TS_CLI
    PY_SDK --> PY_CLI
    CS_SDK --> CS_CLI
    JV_SDK --> JV_CLI
    RS_SDK --> RS_CLI
```

**Sources:** [03-GettingStarted/01-first-server/README.md:1-50](), [03-GettingStarted/02-client/README.md:1-30]()

| Language | Server Package | Client Package | Primary Transport |
|----------|---------------|----------------|-------------------|
| TypeScript | `@modelcontextprotocol/sdk` | `@modelcontextprotocol/sdk/client` | stdio, HTTP+SSE |
| Python | `mcp` (FastMCP) | `mcp` (ClientSession) | stdio |
| C# / .NET | `ModelContextProtocol.Server` | `ModelContextProtocol.Client` | stdio |
| Java | `spring-ai-starter-mcp-server-webflux` | `langchain4j-mcp` | HTTP+SSE |
| JavaScript | `@modelcontextprotocol/sdk` | `@modelcontextprotocol/sdk/client` | stdio, HTTP+SSE |
| Rust | `rmcp` (server features) | `rmcp` (client features) | stdio |

**Sources:** [03-GettingStarted/01-first-server/README.md:209-404](), [03-GettingStarted/02-client/README.md:94-163]()

## Server Implementation Patterns

### Server Instantiation Across Languages

```mermaid
graph LR
    subgraph "TypeScript"
        TS_New["new McpServer({<br/>name, version})"]
        TS_Tool["server.tool(name,<br/>schema, handler)"]
        TS_Resource["server.resource(name,<br/>template, handler)"]
        TS_Prompt["server.prompt(name,<br/>schema, handler)"]
        
        TS_New --> TS_Tool
        TS_New --> TS_Resource
        TS_New --> TS_Prompt
    end
    
    subgraph "Python"
        PY_New["FastMCP(name)"]
        PY_Tool["@mcp.tool()<br/>def func()"]
        PY_Resource["@mcp.resource(uri)<br/>def func()"]
        
        PY_New --> PY_Tool
        PY_New --> PY_Resource
    end
    
    subgraph "C#"
        CS_Builder["Host.CreateApplicationBuilder()"]
        CS_AddMcp[".AddMcpServer()<br/>.WithStdioServerTransport()<br/>.WithToolsFromAssembly()"]
        CS_Tool["[McpServerTool]<br/>public static string Func()"]
        
        CS_Builder --> CS_AddMcp
        CS_AddMcp --> CS_Tool
    end
    
    subgraph "Java"
        JV_Bean["@Bean<br/>ToolCallbackProvider"]
        JV_Service["@Service<br/>CalculatorService"]
        JV_Tool["@Tool(description)<br/>public String func()"]
        
        JV_Bean --> JV_Service
        JV_Service --> JV_Tool
    end
    
    subgraph "Rust"
        RS_Struct["struct Calculator {<br/>tool_router: ToolRouter}"]
        RS_Impl["#[tool_router]<br/>impl Calculator"]
        RS_Tool["#[tool(description)]<br/>async fn func()"]
        
        RS_Struct --> RS_Impl
        RS_Impl --> RS_Tool
    end
```

**Sources:** [03-GettingStarted/01-first-server/README.md:44-115](), [03-GettingStarted/01-first-server/README.md:488-895]()

### Tool Registration Comparison

| Language | Registration Pattern | Schema Definition | Handler Signature |
|----------|---------------------|-------------------|-------------------|
| TypeScript | `server.tool(name, schema, handler)` | Zod schema `{ a: z.number() }` | `async ({ a, b }) => ({ content: [...] })` |
| Python | `@mcp.tool()` decorator | Type hints `def add(a: int, b: int)` | `def add(a: int, b: int) -> int` |
| C# | `[McpServerTool]` attribute | Parameter types `(int a, int b)` | `public static string Add(int a, int b)` |
| Java | `@Tool(description)` annotation | Method parameters `(double a, double b)` | `public String add(double a, double b)` |
| Rust | `#[tool(description)]` macro | `Parameters<T>` with JsonSchema | `async fn add(&self, Parameters(req): Parameters<T>)` |

**Sources:** [03-GettingStarted/01-first-server/README.md:57-64](), [03-GettingStarted/01-first-server/README.md:510-517](), [03-GettingStarted/01-first-server/README.md:969-975](), [03-GettingStarted/01-first-server/README.md:594-598](), [03-GettingStarted/01-first-server/README.md:986-993]()

### Resource Registration Patterns

**TypeScript Resource Definition:**
```typescript
server.resource(
  "greeting",
  new ResourceTemplate("greeting://{name}", { list: undefined }),
  async (uri, { name }) => ({
    contents: [{
      uri: uri.href,
      text: `Hello, ${name}!`
    }]
  })
);
```
[03-GettingStarted/01-first-server/README.md:66-77]()

**Python Resource Definition:**
```python
@mcp.resource("greeting://{name}")
def get_greeting(name: str) -> str:
    """Get a personalized greeting"""
    return f"Hello, {name}!"
```
[03-GettingStarted/01-first-server/README.md:952-957]()

**Sources:** [03-GettingStarted/01-first-server/README.md:66-96](), [03-GettingStarted/01-first-server/README.md:952-968]()

## Client Implementation Patterns

### Client Connection Architecture

```mermaid
graph TB
    subgraph "Client Initialization Flow"
        Transport["Transport Layer"]
        Client["Client Instance"]
        Connect["Connection<br/>Establishment"]
        Init["Protocol<br/>Initialization"]
        
        Transport --> Client
        Client --> Connect
        Connect --> Init
    end
    
    subgraph "TypeScript Pattern"
        TS_Transport["StdioClientTransport({<br/>command, args})"]
        TS_Client["new Client({<br/>name, version})"]
        TS_Connect["client.connect(transport)"]
        
        TS_Transport --> TS_Client
        TS_Client --> TS_Connect
    end
    
    subgraph "Python Pattern"
        PY_Params["StdioServerParameters(<br/>command, args)"]
        PY_Context["stdio_client(params)"]
        PY_Session["ClientSession(read, write)"]
        PY_Init["session.initialize()"]
        
        PY_Params --> PY_Context
        PY_Context --> PY_Session
        PY_Session --> PY_Init
    end
    
    subgraph "C# Pattern"
        CS_Transport["StdioClientTransport(<br/>Command, Arguments)"]
        CS_Factory["McpClientFactory.CreateAsync()"]
        
        CS_Transport --> CS_Factory
    end
    
    subgraph "Java Pattern"
        JV_WebClient["WebClient.builder()<br/>.baseUrl(url)"]
        JV_Transport["WebFluxSseClientTransport"]
        JV_Client["McpClient.sync(transport)"]
        JV_Init["client.initialize()"]
        
        JV_WebClient --> JV_Transport
        JV_Transport --> JV_Client
        JV_Client --> JV_Init
    end
    
    subgraph "Rust Pattern"
        RS_Command["Command::new(cargo)"]
        RS_Process["TokioChildProcess"]
        RS_Serve["().serve(transport)"]
        
        RS_Command --> RS_Process
        RS_Process --> RS_Serve
    end
```

**Sources:** [03-GettingStarted/02-client/README.md:167-348](), [03-GettingStarted/03-llm-client/README.md:48-164]()

### Client Operation Methods

| Operation | TypeScript | Python | C# | Java | Rust |
|-----------|-----------|--------|-----|------|------|
| List Tools | `client.listTools()` | `session.list_tools()` | `mcpClient.ListToolsAsync()` | `client.listTools()` | `client.list_tools()` |
| Call Tool | `client.callTool({name, arguments})` | `session.call_tool(name, arguments)` | `mcpClient.CallToolAsync(name, args)` | `client.callTool(new CallToolRequest())` | `client.call_tool(CallToolRequestParam)` |
| List Resources | `client.listResources()` | `session.list_resources()` | `mcpClient.ListResourcesAsync()` | N/A | N/A |
| Read Resource | `client.readResource({uri})` | `session.read_resource(uri)` | `mcpClient.ReadResourceAsync(uri)` | N/A | N/A |
| Get Prompt | `client.getPrompt({name, arguments})` | N/A | `mcpClient.GetPromptAsync()` | N/A | N/A |

**Sources:** [03-GettingStarted/02-client/README.md:356-595](), [03-GettingStarted/03-llm-client/README.md:320-426]()

### TypeScript Client Example

```typescript
const client = new Client({
  name: "example-client",
  version: "1.0.0"
});

await client.connect(transport);

// List and call tools
const tools = await client.listTools();
const result = await client.callTool({
  name: "add",
  arguments: { a: 2, b: 3 }
});
```
[03-GettingStarted/02-client/README.md:34-78]()

### Python Client Example

```python
server_params = StdioServerParameters(
    command="mcp",
    args=["run", "server.py"]
)

async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
        await session.initialize()
        
        tools = await session.list_tools()
        result = await session.call_tool("add", arguments={"a": 1, "b": 7})
```
[03-GettingStarted/02-client/README.md:217-243]()

**Sources:** [03-GettingStarted/02-client/README.md:34-243](), [03-GettingStarted/03-llm-client/README.md:94-120]()

## Transport Layer Implementations

### Transport Mechanism Comparison

```mermaid
graph TB
    subgraph "stdio Transport (Local)"
        STDIO_Concept["Standard I/O<br/>Process Communication"]
        
        TS_Stdio["StdioServerTransport<br/>StdioClientTransport"]
        PY_Stdio["stdio_client()<br/>StdioServerParameters"]
        CS_Stdio["StdioServerTransport<br/>StdioClientTransport"]
        RS_Stdio["stdio()<br/>TokioChildProcess"]
        
        STDIO_Concept --> TS_Stdio
        STDIO_Concept --> PY_Stdio
        STDIO_Concept --> CS_Stdio
        STDIO_Concept --> RS_Stdio
    end
    
    subgraph "HTTP+SSE Transport (Remote)"
        HTTP_Concept["Server-Sent Events<br/>HTTP Streaming"]
        
        TS_Http["HTTP Transport<br/>(SDK Support)"]
        JV_Http["WebFluxSseClientTransport<br/>Spring WebFlux"]
        
        HTTP_Concept --> TS_Http
        HTTP_Concept --> JV_Http
    end
    
    subgraph "Use Cases"
        Local["Local Development<br/>IDE Integration<br/>Single Machine"]
        Remote["Cloud Deployment<br/>Container Apps<br/>Distributed Systems"]
        
        STDIO_Concept -.ideal for.-> Local
        HTTP_Concept -.ideal for.-> Remote
    end
```

**Sources:** [03-GettingStarted/01-first-server/README.md:165-177](), [03-GettingStarted/02-client/README.md:96-97]()

### stdio Transport Patterns

**TypeScript Server Transport:**
```typescript
const transport = new StdioServerTransport();
await server.connect(transport);
```
[03-GettingStarted/01-first-server/README.md:112-114]()

**TypeScript Client Transport:**
```typescript
const transport = new StdioClientTransport({
  command: "node",
  args: ["server.js"]
});
await client.connect(transport);
```
[03-GettingStarted/02-client/README.md:174-187]()

**Python Client Transport:**
```python
server_params = StdioServerParameters(
    command="mcp",
    args=["run", "server.py"],
    env=None
)
async with stdio_client(server_params) as (read, write):
    # Connection established
```
[03-GettingStarted/02-client/README.md:218-235]()

**C# Server Configuration:**
```csharp
builder.Services
    .AddMcpServer()
    .WithStdioServerTransport()
    .WithToolsFromAssembly();
```
[03-GettingStarted/01-first-server/README.md:533-537]()

**Rust Client Transport:**
```rust
let client = ()
    .serve(
        TokioChildProcess::new(Command::new("cargo").configure(|cmd| {
            cmd.arg("run").current_dir(server_dir);
        }))
        .map_err(RmcpError::transport_creation::<TokioChildProcess>)?
    )
    .await?;
```
[03-GettingStarted/02-client/README.md:323-347]()

**Sources:** [03-GettingStarted/01-first-server/README.md:112-114](), [03-GettingStarted/02-client/README.md:167-348]()

### HTTP+SSE Transport Pattern

**Java Spring Boot Server Configuration:**

The Java SDK uses Spring WebFlux with Server-Sent Events (SSE) for HTTP streaming transport. The server automatically exposes an SSE endpoint at `/sse`.

```java
// Server exposes SSE endpoint automatically at http://localhost:8080/sse
@SpringBootApplication
public class McpServerApplication {
    public static void main(String[] args) {
        SpringApplication.run(McpServerApplication.class, args);
    }
}
```
[03-GettingStarted/01-first-server/README.md:559-565]()

**Java Client Connection:**
```java
var transport = new WebFluxSseClientTransport(
    WebClient.builder().baseUrl("http://localhost:8080")
);
var client = McpClient.sync(transport).build();
client.initialize();
```
[03-GettingStarted/02-client/README.md:288-309]()

**Sources:** [03-GettingStarted/01-first-server/README.md:546-770](), [03-GettingStarted/02-client/README.md:288-309](), [03-GettingStarted/01-first-server/solution/java/src/main/java/com/microsoft/mcp/sample/client/SDKClient.java:1-65]()

## Language-Specific Idioms

### Decorator Pattern (Python)

Python uses decorators extensively for MCP feature registration:

```python
mcp = FastMCP("Calculator MCP Server")

@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    return a + b

@mcp.resource("greeting://{name}")
def get_greeting(name: str) -> str:
    """Get a personalized greeting"""
    return f"Hello, {name}!"
```
[03-GettingStarted/samples/python/mcp_calculator_server.py:9-40]()

**Sources:** [03-GettingStarted/samples/python/mcp_calculator_server.py:1-44](), [03-GettingStarted/01-first-server/README.md:510-517]()

### Attribute Pattern (C#)

C# uses attributes for tool registration and dependency injection:

```csharp
[McpServerToolType]
public static class CalculatorTool
{
    [McpServerTool, Description("Adds two numbers")]
    public static string Add(int a, int b) => $"Sum {a + b}";
}
```
[03-GettingStarted/01-first-server/README.md:969-975]()

**Sources:** [03-GettingStarted/01-first-server/README.md:969-1105](), [03-GettingStarted/02-client/README.md:254-277]()

### Annotation Pattern (Java)

Java uses Spring annotations for tool registration:

```java
@Service
public class CalculatorService {
    @Tool(description = "Add two numbers together")
    public String add(double a, double b) {
        double result = a + b;
        return formatResult(a, "+", b, result);
    }
}
```
[03-GettingStarted/01-first-server/README.md:585-598]()

**Sources:** [03-GettingStarted/01-first-server/README.md:546-717]()

### Macro Pattern (Rust)

Rust uses procedural macros for compile-time code generation:

```rust
#[derive(Debug, Clone)]
pub struct Calculator {
    tool_router: ToolRouter<Self>,
}

#[tool_router]
impl Calculator {
    #[tool(description = "Adds a and b")]
    async fn add(
        &self,
        Parameters(CalculatorRequest { a, b }): Parameters<CalculatorRequest>,
    ) -> String {
        (a + b).to_string()
    }
}

#[tool_handler]
impl ServerHandler for Calculator {
    fn get_info(&self) -> ServerInfo {
        ServerInfo {
            capabilities: ServerCapabilities::builder().enable_tools().build(),
            ..Default::default()
        }
    }
}
```
[03-GettingStarted/01-first-server/solution/rust/src/main.rs:10-46]()

**Sources:** [03-GettingStarted/01-first-server/README.md:826-895](), [03-GettingStarted/01-first-server/solution/rust/src/main.rs:1-55]()

### Method-Based Pattern (TypeScript/JavaScript)

TypeScript and JavaScript use method chaining for registration:

```typescript
const server = new McpServer({
  name: "Calculator MCP Server",
  version: "1.0.0"
});

server.tool(
  "add",
  { a: z.number(), b: z.number() },
  async ({ a, b }) => ({
    content: [{ type: "text", text: String(a + b) }]
  })
);

server.resource(
  "greeting",
  new ResourceTemplate("greeting://{name}", { list: undefined }),
  async (uri, { name }) => ({
    contents: [{ uri: uri.href, text: `Hello, ${name}!` }]
  })
);

server.prompt(
  "review-code",
  { code: z.string() },
  ({ code }) => ({
    messages: [{
      role: "user",
      content: { type: "text", text: `Please review this code:\n\n${code}` }
    }]
  })
);
```
[03-GettingStarted/01-first-server/README.md:44-110]()

**Sources:** [03-GettingStarted/01-first-server/README.md:44-115]()

## LLM Integration Patterns

### Tool Schema Conversion

Each SDK must convert MCP tool definitions to LLM-compatible function schemas. This conversion is critical for enabling natural language interaction.

```mermaid
graph LR
    subgraph "MCP Tool Definition"
        MCP_Tool["name: string<br/>description: string<br/>inputSchema: object"]
    end
    
    subgraph "LLM Function Schema"
        LLM_Tool["type: 'function'<br/>function: {<br/>  name, description,<br/>  parameters<br/>}"]
    end
    
    subgraph "TypeScript Conversion"
        TS_Conv["openAiToolAdapter()<br/>Zod to OpenAI schema"]
    end
    
    subgraph "Python Conversion"
        PY_Conv["convert_to_llm_tool()<br/>MCP to OpenAI format"]
    end
    
    subgraph "C# Conversion"
        CS_Conv["ConvertFrom()<br/>FunctionDefinition"]
    end
    
    subgraph "Java Conversion"
        JV_Conv["McpToolProvider<br/>LangChain4j automatic"]
    end
    
    MCP_Tool --> TS_Conv
    MCP_Tool --> PY_Conv
    MCP_Tool --> CS_Conv
    MCP_Tool --> JV_Conv
    
    TS_Conv --> LLM_Tool
    PY_Conv --> LLM_Tool
    CS_Conv --> LLM_Tool
    JV_Conv --> LLM_Tool
```

**Sources:** [03-GettingStarted/03-llm-client/README.md:426-646]()

**TypeScript Schema Adapter:**
```typescript
openAiToolAdapter(tool: {
  name: string;
  description?: string;
  input_schema: any;
}) {
  return {
    type: "function" as const,
    function: {
      name: tool.name,
      description: tool.description,
      parameters: {
        type: "object",
        properties: tool.input_schema.properties,
        required: tool.input_schema.required,
      },
    },
  };
}
```
[03-GettingStarted/03-llm-client/README.md:434-456]()

**Python Schema Converter:**
```python
def convert_to_llm_tool(tool):
    tool_schema = {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description,
            "parameters": {
                "type": "object",
                "properties": tool.inputSchema["properties"]
            }
        }
    }
    return tool_schema
```
[03-GettingStarted/03-llm-client/README.md:484-499]()

**C# Function Definition Converter:**
```csharp
ChatCompletionsToolDefinition ConvertFrom(string name, string description, JsonElement jsonElement)
{
    FunctionDefinition functionDefinition = new FunctionDefinition(name)
    {
        Description = description,
        Parameters = BinaryData.FromObjectAsJson(new
        {
            Type = "object",
            Properties = jsonElement
        },
        new JsonSerializerOptions() { PropertyNamingPolicy = JsonNamingPolicy.CamelCase })
    };
    
    ChatCompletionsToolDefinition toolDefinition = new ChatCompletionsToolDefinition(functionDefinition);
    return toolDefinition;
}
```
[03-GettingStarted/03-llm-client/README.md:520-538]()

**Java LangChain4j Integration:**
```java
// Automatic conversion via McpToolProvider
ToolProvider toolProvider = McpToolProvider.builder()
    .mcpClients(List.of(mcpClient))
    .build();

Bot bot = AiServices.builder(Bot.class)
    .chatLanguageModel(model)
    .toolProvider(toolProvider)
    .build();
```
[03-GettingStarted/03-llm-client/README.md:591-601]()

**Sources:** [03-GettingStarted/03-llm-client/README.md:426-646]()

## SDK Feature Matrix

| Feature | TypeScript | Python | C# | Java | JavaScript | Rust |
|---------|-----------|--------|-----|------|-----------|------|
| Server Creation | ✅ `McpServer` | ✅ `FastMCP` | ✅ `AddMcpServer()` | ✅ `@SpringBootApplication` | ✅ `McpServer` | ✅ `ServerHandler` trait |
| Client Creation | ✅ `Client` | ✅ `ClientSession` | ✅ `McpClient` | ✅ `McpClient` | ✅ `Client` | ✅ `ServiceExt` |
| Tools | ✅ `server.tool()` | ✅ `@mcp.tool()` | ✅ `[McpServerTool]` | ✅ `@Tool` | ✅ `server.tool()` | ✅ `#[tool]` |
| Resources | ✅ `server.resource()` | ✅ `@mcp.resource()` | ✅ Supported | ⚠️ Limited | ✅ `server.resource()` | ⚠️ Limited |
| Prompts | ✅ `server.prompt()` | ⚠️ Limited | ✅ Supported | ⚠️ Limited | ✅ `server.prompt()` | ⚠️ Limited |
| stdio Transport | ✅ `StdioServerTransport` | ✅ `stdio_client()` | ✅ `WithStdioServerTransport()` | ❌ | ✅ `StdioServerTransport` | ✅ `stdio()` |
| HTTP+SSE Transport | ✅ Supported | ⚠️ Limited | ⚠️ Limited | ✅ `WebFluxSseClientTransport` | ✅ Supported | ⚠️ Limited |
| Schema Validation | ✅ Zod | ✅ Type hints | ✅ Attributes | ✅ Annotations | ✅ Zod | ✅ JsonSchema derive |
| Async Support | ✅ async/await | ✅ asyncio | ✅ Task-based | ✅ Reactor | ✅ async/await | ✅ Tokio |
| LLM Integration Examples | ✅ OpenAI | ✅ Azure AI | ✅ Azure AI | ✅ LangChain4j | ✅ OpenAI | ✅ async-openai |

**Legend:** ✅ Full Support | ⚠️ Partial/Community | ❌ Not Available

**Sources:** [03-GettingStarted/01-first-server/README.md:1-1583](), [03-GettingStarted/02-client/README.md:1-856](), [03-GettingStarted/03-llm-client/README.md:1-1062]()

## Project Setup Comparison

### Dependency Installation

**TypeScript:**
```bash
npm install @modelcontextprotocol/sdk zod
npm install -D @types/node typescript
```
[03-GettingStarted/01-first-server/README.md:372-379]()

**Python:**
```bash
pip install "mcp[cli]"
# or
pip install mcp>=1.18.0
```
[03-GettingStarted/01-first-server/README.md:382-388](), [03-GettingStarted/samples/python/requirements.txt:1-1]()

**C# / .NET:**
```bash
dotnet add package ModelContextProtocol --prerelease
dotnet add package Microsoft.Extensions.Hosting
```
[03-GettingStarted/01-first-server/README.md:473-478]()

**Java / Spring Boot:**
```xml
<dependency>
    <groupId>org.springframework.ai</groupId>
    <artifactId>spring-ai-starter-mcp-server-webflux</artifactId>
</dependency>
```
[03-GettingStarted/01-first-server/README.md:302-308]()

**Rust:**
```bash
cargo add rmcp --features server,transport-io
cargo add serde
cargo add tokio --features rt-multi-thread
```
[03-GettingStarted/01-first-server/README.md:398-403]()

**Sources:** [03-GettingStarted/01-first-server/README.md:366-404](), [03-GettingStarted/samples/python/requirements.txt:1-1]()

### Running Servers

| Language | Build Command | Run Command |
|----------|--------------|-------------|
| TypeScript | `npm run build` | `npm start` or `node build/index.js` |
| Python | N/A | `mcp run server.py` or `python server.py` |
| C# | `dotnet build` | `dotnet run` |
| Java | `./mvnw clean install` | `java -jar target/calculator-server-0.0.1-SNAPSHOT.jar` |
| Rust | N/A | `cargo run` |

**Sources:** [03-GettingStarted/01-first-server/README.md:1198-1238]()

## Cross-Language Interoperability

All MCP SDKs implement the same JSON-RPC protocol, ensuring complete interoperability. A client written in one language can communicate with a server written in any other language.

```mermaid
graph LR
    subgraph "Clients"
        TS_Client["TypeScript Client"]
        PY_Client["Python Client"]
        CS_Client["C# Client"]
    end
    
    subgraph "Protocol Layer"
        JSONRPC["JSON-RPC 2.0<br/>MCP Messages"]
    end
    
    subgraph "Servers"
        JV_Server["Java Server"]
        RS_Server["Rust Server"]
        PY_Server["Python Server"]
    end
    
    TS_Client --> JSONRPC
    PY_Client --> JSONRPC
    CS_Client --> JSONRPC
    
    JSONRPC --> JV_Server
    JSONRPC --> RS_Server
    JSONRPC --> PY_Server
```

**Example:** A TypeScript client can connect to a Java server via HTTP+SSE, or a C# client can connect to a Python server via stdio, as long as they both implement the MCP specification correctly.

**Sources:** [03-GettingStarted/01-first-server/README.md:1-50](), [03-GettingStarted/02-client/README.md:1-30]()

## Key Takeaways

1. **Unified Protocol**: All SDKs implement the same MCP specification, ensuring cross-language compatibility
2. **Language Idioms**: Each SDK follows language-specific best practices (decorators in Python, attributes in C#, annotations in Java, macros in Rust)
3. **Transport Flexibility**: stdio for local development, HTTP+SSE for production deployments
4. **Tool Registration**: Consistent pattern across languages despite different syntax
5. **LLM Integration**: All SDKs support conversion of MCP tools to LLM-compatible function schemas
6. **Development Workflow**: Similar patterns for server creation, client connection, and capability invocation across all languages

**Sources:** [03-GettingStarted/01-first-server/README.md:1-1583](), [03-GettingStarted/02-client/README.md:1-856](), [03-GettingStarted/03-llm-client/README.md:1-1062]()

---

