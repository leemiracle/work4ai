<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mcp-for-beginners · page 3 Getting Started Guide · fetched 2026-11-19 -->

# Getting Started Guide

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

</details>



This page provides practical guidance for building your first MCP servers and clients across multiple programming languages. It covers environment setup, basic implementation patterns, tool registration, transport configuration, testing workflows, and deployment strategies. The guide walks through creating functional MCP applications using official SDKs, from simple calculator servers to LLM-integrated clients.

For conceptual understanding of MCP architecture, see [MCP Protocol Fundamentals](#2). For advanced implementation patterns beyond basic setup, see [Advanced Topics](#6). For production security considerations, see [Security Architecture](#5).

## Purpose and Scope

This guide targets developers who want to implement MCP servers and clients from scratch. It focuses on the practical aspects of:

- Installing and configuring MCP SDKs for C#, Java, Python, TypeScript, JavaScript, and Rust
- Building servers that expose tools, resources, and prompts
- Creating clients that discover and invoke server capabilities
- Integrating Large Language Models with MCP clients
- Configuring Visual Studio Code as an MCP host
- Choosing between stdio and HTTP streaming transports
- Testing implementations using the MCP Inspector
- Preparing applications for deployment

Each implementation follows the same architectural pattern but uses language-idiomatic constructs. The guide provides parallel examples across all supported languages to enable developers to work in their preferred environment.

Sources: [03-GettingStarted/01-first-server/README.md:1-24](), [03-GettingStarted/02-client/README.md:1-24]()

## Development Workflow Overview

```mermaid
graph TB
    Setup["Environment Setup<br/>Install SDK + Dependencies"]
    
    subgraph "Server Development"
        CreateServer["Instantiate Server<br/>McpServer (TS)<br/>FastMCP (Python)<br/>AddMcpServer() (.NET)<br/>@SpringBootApplication (Java)<br/>Calculator struct (Rust)"]
        
        RegisterCapabilities["Register Capabilities<br/>server.tool()<br/>server.resource()<br/>server.prompt()"]
        
        ConfigureTransport["Configure Transport<br/>StdioServerTransport<br/>HTTP+SSE"]
        
        StartServer["Start Server<br/>server.connect(transport)<br/>mcp.run()<br/>SpringApplication.run()"]
    end
    
    subgraph "Client Development"
        CreateClient["Instantiate Client<br/>Client (TS)<br/>ClientSession (Python)<br/>McpClientFactory (.NET)<br/>McpClient (Java)"]
        
        ConnectClient["Connect to Server<br/>StdioClientTransport<br/>WebFluxSseClientTransport"]
        
        DiscoverCapabilities["Discover Capabilities<br/>client.listTools()<br/>client.listResources()<br/>client.listPrompts()"]
        
        IntegrateLLM["Optional: Integrate LLM<br/>OpenAI Client<br/>ChatCompletionsClient<br/>Convert tool schemas"]
        
        InvokeCapabilities["Invoke Capabilities<br/>client.callTool()<br/>client.readResource()<br/>client.getPrompt()"]
    end
    
    subgraph "Testing"
        Inspector["MCP Inspector<br/>npx @modelcontextprotocol/inspector<br/>mcp dev server.py"]
        
        ManualTest["Manual Testing<br/>Direct client invocation"]
    end
    
    Setup --> CreateServer
    CreateServer --> RegisterCapabilities
    RegisterCapabilities --> ConfigureTransport
    ConfigureTransport --> StartServer
    StartServer --> Inspector
    StartServer --> CreateClient
    
    CreateClient --> ConnectClient
    ConnectClient --> DiscoverCapabilities
    DiscoverCapabilities --> IntegrateLLM
    IntegrateLLM --> InvokeCapabilities
    DiscoverCapabilities --> InvokeCapabilities
    
    InvokeCapabilities --> ManualTest
```

**Development Workflow with SDK-Specific Constructs**: This diagram maps the development process to actual SDK classes and methods used across different languages. Each box references concrete code constructs that appear in implementation files.

Sources: [03-GettingStarted/01-first-server/README.md:35-115](), [03-GettingStarted/02-client/README.md:17-88]()

## Prerequisites and Environment Setup

Before implementing MCP applications, ensure the following tools are installed:

| Requirement | Purpose | Installation Verification |
|------------|---------|--------------------------|
| Development environment | Language runtime (Node.js, Python, .NET SDK, JDK 21, Rust) | `node --version`, `python --version`, `dotnet --version`, `java --version`, `cargo --version` |
| Package manager | Dependency installation | npm/yarn, pip, NuGet, Maven/Gradle, Cargo |
| IDE/Editor | Code development | VS Code, IntelliJ, PyCharm, Visual Studio |
| API keys | LLM access for client development | GitHub token, Azure OpenAI key, or other provider credentials |

### SDK Installation Commands

**TypeScript/JavaScript**:
```bash
npm install @modelcontextprotocol/sdk zod
npm install -D @types/node typescript
```

**Python**:
```bash
pip install "mcp[cli]"
```

**.NET**:
```bash
dotnet add package ModelContextProtocol --prerelease
dotnet add package Microsoft.Extensions.Hosting
```

**Java**:
```xml
<!-- Add to pom.xml -->
<dependency>
    <groupId>org.springframework.ai</groupId>
    <artifactId>spring-ai-starter-mcp-server-webflux</artifactId>
</dependency>
```

**Rust**:
```bash
cargo add rmcp --features server,transport-io
cargo add tokio --features rt-multi-thread
```

Sources: [03-GettingStarted/01-first-server/README.md:26-403]()

## Server Implementation Architecture

```mermaid
graph TB
    subgraph "TypeScript SDK"
        TS_McpServer["McpServer class<br/>constructor: name, version"]
        TS_Tool["server.tool(name, schema, handler)"]
        TS_Resource["server.resource(name, template, handler)"]
        TS_Prompt["server.prompt(name, schema, handler)"]
        TS_Transport["StdioServerTransport<br/>connect(transport)"]
        
        TS_McpServer --> TS_Tool
        TS_McpServer --> TS_Resource
        TS_McpServer --> TS_Prompt
        TS_McpServer --> TS_Transport
    end
    
    subgraph "Python SDK"
        PY_FastMCP["FastMCP class<br/>constructor: server_name"]
        PY_Tool["@mcp.tool() decorator<br/>function definition"]
        PY_Resource["@mcp.resource(uri) decorator<br/>function definition"]
        PY_Run["mcp.run()<br/>stdio transport built-in"]
        
        PY_FastMCP --> PY_Tool
        PY_FastMCP --> PY_Resource
        PY_FastMCP --> PY_Run
    end
    
    subgraph ".NET SDK"
        NET_Builder["Host.CreateApplicationBuilder"]
        NET_AddMcp["AddMcpServer()"]
        NET_Transport["WithStdioServerTransport()"]
        NET_Tools["WithToolsFromAssembly()"]
        NET_Attr["[McpServerTool] attribute<br/>static class methods"]
        
        NET_Builder --> NET_AddMcp
        NET_AddMcp --> NET_Transport
        NET_AddMcp --> NET_Tools
        NET_Tools --> NET_Attr
    end
    
    subgraph "Java SDK"
        JAVA_App["@SpringBootApplication<br/>SpringApplication.run()"]
        JAVA_Service["@Service class<br/>CalculatorService"]
        JAVA_Tool["@Tool annotation<br/>public methods"]
        JAVA_Provider["ToolCallbackProvider<br/>MethodToolCallbackProvider"]
        
        JAVA_App --> JAVA_Provider
        JAVA_Provider --> JAVA_Service
        JAVA_Service --> JAVA_Tool
    end
    
    subgraph "Rust SDK"
        RUST_Struct["struct Calculator<br/>tool_router: ToolRouter<Self>"]
        RUST_Router["#[tool_router] impl"]
        RUST_Tool["#[tool] async fn"]
        RUST_Handler["#[tool_handler]<br/>impl ServerHandler"]
        RUST_Serve["serve(stdio())"]
        
        RUST_Struct --> RUST_Router
        RUST_Router --> RUST_Tool
        RUST_Struct --> RUST_Handler
        RUST_Handler --> RUST_Serve
    end
```

**Multi-Language Server SDK Architecture**: This diagram shows concrete SDK classes, decorators, and methods used in each language to implement MCP servers. All implementations follow the same pattern: server instantiation, capability registration, transport configuration, and server startup.

Sources: [03-GettingStarted/01-first-server/README.md:44-115](), [03-GettingStarted/01-first-server/README.md:488-893]()

## Building Your First MCP Server

The fundamental pattern for creating an MCP server involves: (1) instantiating the server object, (2) registering capabilities (tools, resources, prompts), (3) configuring transport, and (4) starting the server. Below are the core constructs for each language.

### Server Instantiation

**TypeScript**: Use the `McpServer` class from `@modelcontextprotocol/sdk/server/mcp.js` [03-GettingStarted/01-first-server/README.md:494-503]()

**Python**: Use the `FastMCP` class from `mcp.server.fastmcp` [03-GettingStarted/01-first-server/README.md:510-515]()

**.NET**: Use the `Host.CreateApplicationBuilder` pattern with `.AddMcpServer()` extension method [03-GettingStarted/01-first-server/README.md:520-541]()

**Java**: Use Spring Boot with `@SpringBootApplication` annotation and `ToolCallbackProvider` bean [03-GettingStarted/01-first-server/README.md:547-570]()

**Rust**: Define a struct with `ToolRouter<Self>` field and apply `#[tool_router]` macro [03-GettingStarted/01-first-server/README.md:842-870]()

### Tool Registration

Tools are executable functions that LLMs can invoke. Each SDK provides language-idiomatic patterns for registration:

| Language | Registration Pattern | Schema Definition | Handler Signature |
|----------|---------------------|-------------------|------------------|
| TypeScript | `server.tool(name, schema, handler)` | Zod objects: `{ a: z.number() }` | `async ({ a, b }) => ({ content: [...] })` |
| Python | `@mcp.tool()` decorator | Type hints: `def add(a: int, b: int)` | Return value directly |
| .NET | `[McpServerTool]` attribute | Parameter types: `int a, int b` | Return string: `"Sum {a + b}"` |
| Java | `@Tool` annotation | Method parameters: `double a, double b` | Return string with formatting |
| Rust | `#[tool]` async fn | `Parameters<CalculatorRequest>` | Return `String` |

**TypeScript Example**: [03-GettingStarted/01-first-server/README.md:900-909]()

**Python Example**: [03-GettingStarted/01-first-server/README.md:944-949]()

**.NET Example**: [03-GettingStarted/01-first-server/README.md:969-974]()

**Java Example**: [03-GettingStarted/01-first-server/README.md:586-689]()

**Rust Example**: [03-GettingStarted/01-first-server/README.md:986-992]()

Sources: [03-GettingStarted/01-first-server/README.md:896-994]()

### Resource Registration

Resources provide data or context to LLMs. They use URI templates for parameterization:

**TypeScript**: Uses `ResourceTemplate` class with URI patterns like `greeting://{name}` [03-GettingStarted/01-first-server/README.md:911-920]()

**Python**: Uses decorator syntax `@mcp.resource("greeting://{name}")` with string parameters [03-GettingStarted/01-first-server/README.md:952-957]()

Resources return structured content with `uri` and `text` or `contents` fields. The URI template system allows dynamic resource addressing based on client requests.

Sources: [03-GettingStarted/01-first-server/README.md:911-957]()

### Transport Configuration and Server Startup

**TypeScript**: Create `StdioServerTransport` instance and call `server.connect(transport)` [03-GettingStarted/01-first-server/README.md:1000-1004]()

**Python**: Call `mcp.run()` which automatically configures stdio transport [03-GettingStarted/01-first-server/README.md:1070-1072]()

**.NET**: Chain `.WithStdioServerTransport()` and call `builder.Build().RunAsync()` [03-GettingStarted/01-first-server/README.md:1086-1097]()

**Java**: Spring Boot automatically handles transport via WebFlux SSE on HTTP endpoint [03-GettingStarted/01-first-server/README.md:1122-1127]()

**Rust**: Call `serve(stdio())` on the struct instance [03-GettingStarted/01-first-server/README.md:1189-1193]()

Sources: [03-GettingStarted/01-first-server/README.md:998-1195]()

## Client Implementation Patterns

MCP clients discover and invoke server capabilities. The implementation pattern involves: (1) instantiating the client, (2) connecting via transport, (3) listing capabilities, (4) invoking features.

### Client Instantiation and Connection

```mermaid
graph LR
    subgraph "TypeScript Client"
        TS_C1["new Client({name, version})"]
        TS_C2["StdioClientTransport({command, args})"]
        TS_C3["client.connect(transport)"]
        
        TS_C1 --> TS_C3
        TS_C2 --> TS_C3
    end
    
    subgraph "Python Client"
        PY_C1["StdioServerParameters(command, args)"]
        PY_C2["stdio_client(server_params)"]
        PY_C3["ClientSession(read, write)"]
        PY_C4["session.initialize()"]
        
        PY_C1 --> PY_C2
        PY_C2 --> PY_C3
        PY_C3 --> PY_C4
    end
    
    subgraph ".NET Client"
        NET_C1["StdioClientTransport(Command, Arguments)"]
        NET_C2["McpClientFactory.CreateAsync(transport)"]
        
        NET_C1 --> NET_C2
    end
    
    subgraph "Java Client"
        JAVA_C1["WebFluxSseClientTransport(baseUrl)"]
        JAVA_C2["McpClient.sync(transport).build()"]
        JAVA_C3["client.initialize()"]
        
        JAVA_C1 --> JAVA_C2
        JAVA_C2 --> JAVA_C3
    end
    
    subgraph "Rust Client"
        RUST_C1["TokioChildProcess::new(Command)"]
        RUST_C2["serve(transport)"]
        RUST_C3["client.peer_info()"]
        
        RUST_C1 --> RUST_C2
        RUST_C2 --> RUST_C3
    end
```

**Client Instantiation Workflow**: Concrete SDK methods for creating and connecting MCP clients. Each language uses transport-specific classes to establish communication channels with servers.

**TypeScript**: [03-GettingStarted/02-client/README.md:174-187]()

**Python**: [03-GettingStarted/02-client/README.md:218-243]()

**.NET**: [03-GettingStarted/02-client/README.md:254-276]()

**Java**: [03-GettingStarted/02-client/README.md:288-308]()

**Rust**: [03-GettingStarted/02-client/README.md:323-347]()

Sources: [03-GettingStarted/02-client/README.md:166-347]()

### Capability Discovery

Clients discover server capabilities using listing methods:

| Language | List Tools | List Resources | List Prompts |
|----------|-----------|---------------|--------------|
| TypeScript | `await client.listTools()` | `await client.listResources()` | `await client.listPrompts()` |
| Python | `await session.list_tools()` | `await session.list_resources()` | N/A |
| .NET | `await client.ListToolsAsync()` | N/A | N/A |
| Java | `client.listTools()` (synchronous) | N/A | N/A |
| Rust | `client.list_tools(Default::default()).await?` | N/A | N/A |

The listing methods return structured metadata including names, descriptions, and input schemas. This metadata enables dynamic tool invocation and LLM integration.

Sources: [03-GettingStarted/02-client/README.md:351-427]()

### Capability Invocation

**Tool Calling**:

**TypeScript**: `client.callTool({ name: "example-tool", arguments: { arg1: "value" } })` [03-GettingStarted/02-client/README.md:442-448]()

**Python**: `session.call_tool("add", arguments={"a": 1, "b": 7})` [03-GettingStarted/02-client/README.md:526-528]()

**.NET**: `mcpClient.CallToolAsync("Add", new Dictionary<string, object?>() { ["a"] = 1, ["b"] = 3 }, ...)` [03-GettingStarted/02-client/README.md:541-544]()

**Java**: `client.callTool(new CallToolRequest("add", Map.of("a", 5.0, "b", 3.0)))` [03-GettingStarted/02-client/README.md:557-559]()

**Rust**: `client.call_tool(CallToolRequestParam { name: "add".into(), arguments: ... }).await?` [03-GettingStarted/02-client/README.md:583-592]()

**Resource Reading**:

**TypeScript**: `client.readResource({ uri: "file:///example.txt" })` [03-GettingStarted/02-client/README.md:437-440]()

**Python**: `session.read_resource("greeting://hello")` [03-GettingStarted/02-client/README.md:522-523]()

The URI format must match the template pattern defined on the server. For example, `greeting://hello` maps to a server resource with template `greeting://{name}` where `name="hello"`.

Sources: [03-GettingStarted/02-client/README.md:429-594]()

## LLM Integration Architecture

Integrating an LLM with an MCP client enables natural language interaction. The workflow involves: (1) listing server tools, (2) converting MCP tool schemas to LLM tool format, (3) passing tools to LLM, (4) handling tool calls, (5) executing server tools.

```mermaid
graph TB
    UserPrompt["User Prompt<br/>'What is the sum of 2 and 3?'"]
    
    ListTools["client.listTools()<br/>Get MCP tool metadata"]
    
    ConvertSchema["Convert to LLM Format<br/>openAiToolAdapter() (TS)<br/>convert_to_llm_tool() (Python)<br/>ConvertFrom() (.NET)"]
    
    CallLLM["LLM Completion Request<br/>openai.chat.completions.create()<br/>ChatCompletionsClient.complete()<br/>Pass converted tools"]
    
    LLMResponse["LLM Response<br/>message.tool_calls array"]
    
    ParseToolCalls["Extract Tool Calls<br/>tool_call.function.name<br/>tool_call.function.arguments"]
    
    ExecuteServer["Execute on MCP Server<br/>client.callTool({name, arguments})"]
    
    ToolResult["Tool Result<br/>{ content: [{ type: 'text', text: '5' }] }"]
    
    FinalResponse["Final Response to User<br/>'The sum is 5'"]
    
    UserPrompt --> ListTools
    ListTools --> ConvertSchema
    ConvertSchema --> CallLLM
    CallLLM --> LLMResponse
    LLMResponse --> ParseToolCalls
    ParseToolCalls --> ExecuteServer
    ExecuteServer --> ToolResult
    ToolResult --> FinalResponse
```

**LLM Integration Workflow**: Step-by-step process showing how user prompts trigger LLM tool calling, which in turn invokes MCP server capabilities. Each step references concrete methods and data structures.

Sources: [03-GettingStarted/03-llm-client/README.md:18-32]()

### Tool Schema Conversion

MCP tool schemas must be converted to LLM-compatible formats. The conversion process maps MCP's `inputSchema` to the LLM's tool definition structure:

**TypeScript Conversion**: The `openAiToolAdapter` function transforms MCP tool metadata [03-GettingStarted/03-llm-client/README.md:435-456]()

Input: `{ name: "add", description: "...", input_schema: { properties: {...}, required: [...] } }`

Output: `{ type: "function", function: { name: "add", description: "...", parameters: {...} } }`

**Python Conversion**: The `convert_to_llm_tool` function performs similar transformation [03-GettingStarted/03-llm-client/README.md:484-498]()

**.NET Conversion**: The `ConvertFrom` method creates `ChatCompletionsToolDefinition` from MCP schemas [03-GettingStarted/03-llm-client/README.md:520-538]()

**Java Integration**: LangChain4j's `McpToolProvider` automatically handles schema conversion [03-GettingStarted/03-llm-client/README.md:400-415]()

Sources: [03-GettingStarted/03-llm-client/README.md:426-645]()

### LLM Client Configuration

**TypeScript with OpenAI SDK**:
```typescript
const openai = new OpenAI({
    baseURL: "https://models.inference.ai.azure.com",
    apiKey: process.env.GITHUB_TOKEN,
});
```
[03-GettingStarted/03-llm-client/README.md:64-67]()

**Python with Azure AI Inference**:
```python
client = ChatCompletionsClient(
    endpoint="https://models.inference.ai.azure.com",
    credential=AzureKeyCredential(token),
)
```
[03-GettingStarted/03-llm-client/README.md:912-915]()

**.NET with Azure.AI.Inference**: Uses `ChatCompletionsClient` with credentials [03-GettingStarted/03-llm-client/README.md:130-147]()

**Java with LangChain4j**: Uses `OpenAiOfficialChatModel` configured for GitHub Models [03-GettingStarted/03-llm-client/README.md:205-211]()

**Rust with async-openai**: Uses community-maintained `Client` with custom config [03-GettingStarted/03-llm-client/README.md:266-288]()

Sources: [03-GettingStarted/03-llm-client/README.md:48-314]()

### Tool Call Execution Loop

After the LLM returns `tool_calls` in its response, the client must execute each tool on the MCP server:

**TypeScript Pattern**: Iterate through `message.tool_calls`, extract `name` and `arguments`, call `client.callTool()` [03-GettingStarted/03-llm-client/README.md:658-681]()

**Python Pattern**: Check `response_message.tool_calls`, iterate and call `session.call_tool()` [03-GettingStarted/03-llm-client/README.md:941-944]()

**.NET Pattern**: Parse tool calls from `ChatCompletions` response, invoke via `CallToolAsync()` [03-GettingStarted/03-llm-client/README.md:371-389]()

The results from server tool execution can be fed back into the LLM for multi-turn conversations or directly returned to the user.

Sources: [03-GettingStarted/03-llm-client/README.md:649-1022]()

## Visual Studio Code Integration

Visual Studio Code can act as an MCP host through GitHub Copilot's agent mode. This enables consuming MCP servers directly within the IDE, allowing natural language interaction with server capabilities.

### Configuration Structure

MCP servers are configured via `.vscode/mcp.json` file in the project root:

```json
{
    "inputs": [],
    "servers": {
        "hello-mcp": {
            "command": "node",
            "args": ["build/index.js"]
        }
    }
}
```
[03-GettingStarted/04-vscode/README.md:76-88]()

Each server entry specifies:
- **Key**: Server identifier (e.g., `hello-mcp`)
- **command**: Executable to start the server (`node`, `python`, `dotnet`, etc.)
- **args**: Arguments array for the command

### Server Lifecycle Management

1. **Enable MCP Discovery**: Set `chat.mcp.discovery.enabled` to `true` in VS Code settings [03-GettingStarted/04-vscode/README.md:54-58]()

2. **Start Server**: Click the "play" icon next to the server entry in `mcp.json` [03-GettingStarted/04-vscode/README.md:95-97]()

3. **Tool Availability**: Once started, server tools appear in the GitHub Copilot Chat tools panel [03-GettingStarted/04-vscode/README.md:99-101]()

4. **Tool Selection**: Check/uncheck tools to control which ones are available as context for Copilot [03-GettingStarted/04-vscode/README.md:99-101]()

### Interaction via GitHub Copilot

Users interact with MCP server tools through natural language prompts in the Copilot Chat interface. For example, the prompt "add 22 to 1" will trigger tool calling if an `add` tool is registered [03-GettingStarted/04-vscode/README.md:103-107]()

The integration automatically handles:
- Tool schema discovery
- Prompt-to-tool mapping
- Tool invocation
- Result display

Sources: [03-GettingStarted/04-vscode/README.md:1-140]()

## Transport Mechanisms

MCP supports two primary transport mechanisms for client-server communication:

### stdio Transport

The `stdio` transport uses standard input/output streams for local process communication. Both client and server run on the same machine, with the client launching the server as a child process.

**Characteristics**:
- Protocol: JSON-RPC over stdin/stdout
- Use case: Local development, IDE integration, CLI tools
- Security: Process isolation only
- Latency: Low (local IPC)

**TypeScript Implementation**:
- Server: `new StdioServerTransport()` then `server.connect(transport)` [03-GettingStarted/01-first-server/README.md:496-497]()
- Client: `new StdioClientTransport({ command: "node", args: ["server.js"] })` [03-GettingStarted/02-client/README.md:38-41]()

**Python Implementation**:
- Server: Built into `mcp.run()` [03-GettingStarted/01-first-server/README.md:1071-1072]()
- Client: `StdioServerParameters(command="mcp", args=["run", "server.py"])` [03-GettingStarted/02-client/README.md:223-227]()

**.NET Implementation**:
- Server: `.WithStdioServerTransport()` [03-GettingStarted/01-first-server/README.md:536]()
- Client: `new StdioClientTransport(new() { Command = "dotnet", Arguments = [...] })` [03-GettingStarted/02-client/README.md:269-274]()

**Rust Implementation**:
- Server: `serve(stdio())` [03-GettingStarted/01-first-server/solution/rust/src/main.rs:51]()
- Client: `TokioChildProcess::new(Command::new("cargo").configure(...))` [03-GettingStarted/02-client/README.md:332-336]()

Sources: [03-GettingStarted/01-first-server/README.md:164-177](), [03-GettingStarted/02-client/README.md:94-347]()

### HTTP Streaming (SSE) Transport

HTTP with Server-Sent Events (SSE) enables remote MCP communication over HTTP. The server exposes an HTTP endpoint that clients connect to via SSE for bi-directional streaming.

**Characteristics**:
- Protocol: JSON-RPC over HTTP + SSE
- Use case: Remote servers, cloud deployments, microservices
- Security: TLS, authentication, CORS
- Latency: Higher (network round-trip)

**Java Implementation** (Primary SSE Example):
- Server: Automatic via Spring Boot WebFlux on `/sse` endpoint [03-GettingStarted/01-first-server/README.md:737-740]()
- Client: `new WebFluxSseClientTransport(WebClient.builder().baseUrl("http://localhost:8080"))` [03-GettingStarted/01-first-server/solution/java/src/main/java/com/microsoft/mcp/sample/client/SDKClient.java:17]()

**Python with LangChain4j Integration**:
- Transport: `HttpMcpTransport.Builder().sseUrl("http://localhost:8080/sse")` [03-GettingStarted/03-llm-client/README.md:214-219]()

The SSE transport allows:
- Real-time server notifications
- Progressive response streaming
- Multiple concurrent clients
- Load balancing and scaling

Sources: [03-GettingStarted/01-first-server/README.md:721-743](), [03-GettingStarted/01-first-server/solution/java/src/main/java/com/microsoft/mcp/sample/client/SDKClient.java:1-64]()

## Testing and Debugging

### MCP Inspector

The MCP Inspector is a graphical tool for testing MCP servers without writing client code. It provides:

1. **Capability Discovery**: Automatically detects and displays tools, resources, and prompts
2. **Interactive Testing**: Execute tools with custom parameters and view responses in real-time
3. **Metadata Examination**: Inspect server info, tool schemas, and configurations

**TypeScript Usage**:
```bash
npx @modelcontextprotocol/inspector node build/index.js
```
[03-GettingStarted/01-first-server/README.md:142-144]()

**Python Usage**:
```bash
mcp dev server.py
# or
npx @modelcontextprotocol/inspector mcp run server.py
```
[03-GettingStarted/01-first-server/README.md:1260-1266]()

The Inspector launches a web interface showing:
- Connected server name and version
- List of available tools with schemas
- Tool execution panel with parameter inputs
- Response viewer with formatted results

Sources: [03-GettingStarted/01-first-server/README.md:124-161]()

### Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Connection refused | Server not running or wrong port | Verify server process is active and port matches client configuration |
| Tool execution errors | Invalid parameters or missing validation | Check parameter types match schema definitions |
| Authentication failures | Missing or invalid API keys | Verify environment variables are set correctly |
| Schema validation errors | Parameter mismatch | Ensure arguments match defined schema (e.g., Zod schema, type hints) |
| Server not starting | Port conflicts or missing dependencies | Check for processes using the port, verify all packages installed |
| CORS errors | Missing CORS headers | Configure proper CORS headers for cross-origin requests |

Sources: [03-GettingStarted/01-first-server/README.md:152-162]()

### Manual Testing Approaches

**Direct Client Testing**: Create minimal client scripts that connect and call specific tools [03-GettingStarted/02-client/README.md:598-654]()

**Command-Line Testing**: For Python servers, use `mcp run server.py` to start and test interactively [03-GettingStarted/01-first-server/README.md:1209-1213]()

**IDE Integration Testing**: Use VS Code MCP panel to verify server starts and tools are listed [03-GettingStarted/04-vscode/README.md:95-107]()

Sources: [03-GettingStarted/01-first-server/README.md:1197-1273](), [03-GettingStarted/02-client/README.md:656-706]()

## Deployment Considerations

### Local Development Deployment

For local testing, servers run directly on the development machine:

1. **Start Server Process**: Execute the server application using the appropriate runtime
2. **Configure Networking**: Ensure server listens on expected port (default: stdio or localhost:8080)
3. **Connect Clients**: Use local connection URLs or stdio transport

**TypeScript Local Run**:
```bash
npm run start
# Server running on stdio or http://localhost:3000
```
[03-GettingStarted/01-first-server/README.md:173-176]()

**Java Local Run**:
```bash
./mvnw clean install -DskipTests
java -jar target/calculator-server-0.0.1-SNAPSHOT.jar
```
[03-GettingStarted/01-first-server/README.md:1226-1229]()

Sources: [03-GettingStarted/01-first-server/README.md:164-238]()

### Build and Package Steps

**TypeScript**:
1. Run `npm run build` to compile TypeScript to JavaScript
2. Output directory: `./build/`
3. Entry point: `build/index.js`

[03-GettingStarted/01-first-server/README.md:1202-1204]()

**Python**:
1. Activate virtual environment: `source venv/bin/activate`
2. Install dependencies: `pip install "mcp[cli]"`
3. Run directly: `python server.py` or `mcp run server.py`

[03-GettingStarted/01-first-server/README.md:1209-1213]()

**.NET**:
1. Build project: `dotnet build`
2. Run: `dotnet run` or execute the compiled binary
3. Output directory: `bin/Debug/net8.0/`

[03-GettingStarted/01-first-server/README.md:1217-1222]()

**Java**:
1. Build with Maven: `./mvnw clean install -DskipTests`
2. Create JAR: `./mvnw package`
3. Output: `target/calculator-server-0.0.1-SNAPSHOT.jar`

[03-GettingStarted/01-first-server/README.md:1225-1229]()

**Rust**:
1. Format code: `cargo fmt`
2. Build: `cargo build --release`
3. Output binary: `target/release/calculator-server`

[03-GettingStarted/01-first-server/README.md:1233-1238]()

### Production Deployment Patterns

For production deployment, consider:

1. **Containerization**: Package server in Docker containers for consistent deployment
2. **Cloud Hosting**: Deploy to Azure Container Apps, AWS ECS, or similar platforms
3. **Authentication**: Implement proper authentication mechanisms (see [Security Architecture](#5))
4. **Monitoring**: Add Application Insights or equivalent monitoring
5. **Health Checks**: Implement health endpoints (Java example at [03-GettingStarted/01-first-server/README.md:746-769]())
6. **Error Handling**: Add global exception handlers (Java example at [03-GettingStarted/01-first-server/README.md:772-806]())

**Java Production Configuration Example**:
- Health controller: [03-GettingStarted/01-first-server/README.md:746-769]()
- Exception handler: [03-GettingStarted/01-first-server/README.md:772-806]()
- Startup configuration: [03-GettingStarted/01-first-server/README.md:721-743]()

Advanced deployment topics including scaling, load balancing, and cloud-specific configurations are covered in [Advanced Topics](#6).

Sources: [03-GettingStarted/01-first-server/README.md:164-177](), [03-GettingStarted/01-first-server/README.md:721-806]()

---

