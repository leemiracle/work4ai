<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-mcp · page 4 Architecture · fetched 2026-11-25 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [logfire_mcp/__main__.py](logfire_mcp/__main__.py)
- [logfire_mcp/main.py](logfire_mcp/main.py)

</details>



This page provides a deep dive into the internal architecture of the logfire-mcp server, including its component structure, the FastMCP integration, and how data flows through the system. For details about individual tools and their implementations, see [Available Tools](#5). For information about setting up development environments and contributing, see [Development Guide](#6).

## Overview

The logfire-mcp server is built as a Model Context Protocol (MCP) server that exposes Pydantic Logfire telemetry data to Large Language Models through a set of tools. The architecture follows a three-layer design:

1. **Transport Layer** - Handles stdio-based communication with MCP clients
2. **Application Layer** - FastMCP application with lifespan-managed state and tool registration
3. **Integration Layer** - AsyncLogfireQueryClient that interfaces with Logfire REST APIs

The server operates in two modes: **server mode** (the primary operation mode that serves MCP requests) and **test mode** (a self-testing mode that validates functionality).

## System Components

### Component Diagram

```mermaid
graph TB
    subgraph CLI["CLI Entry Point (__main__.py)"]
        main["main()"]
        get_read_token["get_read_token()"]
        test["test()"]
    end
    
    subgraph Factory["Application Factory (main.py)"]
        app_factory["app_factory()"]
        lifespan["lifespan() context manager"]
        MCPState["MCPState dataclass"]
    end
    
    subgraph FastMCP["FastMCP Framework"]
        FastMCPApp["FastMCP instance"]
        tool_decorator["@mcp.tool() decorator"]
    end
    
    subgraph Tools["Tool Functions (main.py)"]
        find_exceptions["find_exceptions_in_file()"]
        arbitrary_query["arbitrary_query()"]
        logfire_link["logfire_link()"]
        schema_reference["schema_reference()"]
    end
    
    subgraph State["Server State"]
        AsyncLogfireQueryClient["AsyncLogfireQueryClient"]
        httpx_client["HTTPX async client"]
    end
    
    subgraph External["Logfire Platform"]
        read_token_info["/v1/read-token-info"]
        schemas["/v1/schemas"]
        query_json_rows["/query endpoints"]
    end
    
    main --> get_read_token
    main --> test
    main --> app_factory
    
    app_factory --> lifespan
    app_factory --> FastMCPApp
    app_factory --> tool_decorator
    
    lifespan --> MCPState
    MCPState --> AsyncLogfireQueryClient
    
    tool_decorator --> find_exceptions
    tool_decorator --> arbitrary_query
    tool_decorator --> logfire_link
    tool_decorator --> schema_reference
    
    find_exceptions --> AsyncLogfireQueryClient
    arbitrary_query --> AsyncLogfireQueryClient
    logfire_link --> AsyncLogfireQueryClient
    schema_reference --> AsyncLogfireQueryClient
    
    AsyncLogfireQueryClient --> httpx_client
    httpx_client --> read_token_info
    httpx_client --> schemas
    httpx_client --> query_json_rows
```

**Sources:** [logfire_mcp/__main__.py:1-102](), [logfire_mcp/main.py:1-173]()

### Core Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `main()` | [logfire_mcp/__main__.py:13-52]() | CLI entry point, parses arguments and launches server or test mode |
| `app_factory()` | [logfire_mcp/main.py:150-164]() | Creates and configures the FastMCP application instance |
| `lifespan()` | [logfire_mcp/main.py:152-156]() | Async context manager for server lifecycle management |
| `MCPState` | [logfire_mcp/main.py:14-16]() | Dataclass holding server state, specifically the AsyncLogfireQueryClient |
| Tool functions | [logfire_mcp/main.py:35-148]() | Four async functions implementing the MCP tools |
| `AsyncLogfireQueryClient` | External (logfire library) | Client for querying Logfire APIs, injected via context |

**Sources:** [logfire_mcp/__main__.py:1-102](), [logfire_mcp/main.py:1-173]()

## Application Lifecycle

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant main as "main()"
    participant argparse as "argparse.ArgumentParser"
    participant get_read_token as "get_read_token()"
    participant app_factory as "app_factory()"
    participant lifespan as "lifespan()"
    participant MCPState as "MCPState"
    participant FastMCP as "FastMCP"
    participant AsyncLogfireQueryClient as "AsyncLogfireQueryClient"
    
    User->>main: "uvx logfire-mcp --read-token=TOKEN"
    main->>argparse: "parse_args()"
    argparse-->>main: "args"
    main->>get_read_token: "get_read_token(args)"
    
    alt Token from CLI arg
        get_read_token-->>main: "(token, 'CLI argument')"
    else Token from env var
        get_read_token-->>main: "(token, 'environment variable')"
    else Token from .env file
        get_read_token-->>main: "(token, 'dotenv file')"
    end
    
    alt Test mode
        main->>main: "asyncio.run(test())"
    else Server mode
        main->>app_factory: "app_factory(token, base_url)"
        app_factory->>lifespan: "Define async context manager"
        app_factory->>FastMCP: "FastMCP('Logfire', lifespan=lifespan)"
        FastMCP-->>app_factory: "mcp instance"
        app_factory->>app_factory: "mcp.tool()(find_exceptions_in_file)"
        app_factory->>app_factory: "mcp.tool()(arbitrary_query)"
        app_factory->>app_factory: "mcp.tool()(logfire_link)"
        app_factory->>app_factory: "mcp.tool()(schema_reference)"
        app_factory-->>main: "mcp"
        main->>FastMCP: "app.run(transport='stdio')"
        
        Note over FastMCP,lifespan: Server starts, lifespan begins
        
        lifespan->>AsyncLogfireQueryClient: "AsyncLogfireQueryClient(token, headers, base_url)"
        AsyncLogfireQueryClient-->>lifespan: "client"
        lifespan->>MCPState: "MCPState(logfire_client=client)"
        MCPState-->>lifespan: "state"
        lifespan-->>FastMCP: "yield state"
        
        Note over FastMCP: Server accepts stdio connections
    end
```

**Sources:** [logfire_mcp/__main__.py:13-52](), [logfire_mcp/main.py:150-164]()

### Configuration Resolution

The server resolves configuration from three sources in priority order:

1. **CLI arguments** (`--read-token`, `--base-url`)
2. **Environment variables** (`LOGFIRE_READ_TOKEN`, `LOGFIRE_BASE_URL`)
3. **Dotenv file** (`.env` in working directory)

The `get_read_token()` function implements this resolution strategy:

```python
# Priority: CLI arg > env var > dotenv file
if args.read_token:
    return args.read_token, 'CLI argument'
elif token := os.getenv('LOGFIRE_READ_TOKEN'):
    return token, 'environment variable'
else:
    return dotenv_values(dotenv_path=find_dotenv(usecwd=True)).get('LOGFIRE_READ_TOKEN'), 'dotenv file'
```

**Sources:** [logfire_mcp/__main__.py:91-98]()

## FastMCP Integration

### Application Factory Pattern

The `app_factory()` function creates a configured FastMCP instance with all tools registered. This factory pattern separates configuration from instantiation and enables testing:

```mermaid
graph LR
    subgraph Input["Input Parameters"]
        token["logfire_read_token: str"]
        base_url["logfire_base_url: str | None"]
    end
    
    subgraph Factory["app_factory()"]
        define_lifespan["Define lifespan<br/>context manager"]
        create_fastmcp["Create FastMCP<br/>instance"]
        register_tools["Register 4 tools<br/>via decorators"]
    end
    
    subgraph Output["FastMCP Application"]
        fastmcp_instance["FastMCP('Logfire')"]
        tools["Registered tools:<br/>- find_exceptions_in_file<br/>- arbitrary_query<br/>- logfire_link<br/>- schema_reference"]
        lifespan_ctx["Lifespan context<br/>manages AsyncLogfireQueryClient"]
    end
    
    token --> Factory
    base_url --> Factory
    
    define_lifespan --> lifespan_ctx
    create_fastmcp --> fastmcp_instance
    register_tools --> tools
    
    lifespan_ctx --> fastmcp_instance
    tools --> fastmcp_instance
```

**Sources:** [logfire_mcp/main.py:150-164]()

### Lifespan Management

The lifespan context manager pattern ensures proper resource management for the `AsyncLogfireQueryClient`:

| Lifecycle Phase | Action |
|----------------|--------|
| **Startup** | Create `AsyncLogfireQueryClient` with authentication headers |
| **Active** | Yield `MCPState` instance containing the client for tool access |
| **Shutdown** | Automatically close the client via async context manager |

The lifespan function is implemented as an async context manager at [logfire_mcp/main.py:152-156]():

```python
@asynccontextmanager
async def lifespan(server: FastMCP) -> AsyncIterator[MCPState]:
    headers = {'User-Agent': f'logfire-mcp/{__version__}'}
    async with AsyncLogfireQueryClient(logfire_read_token, headers=headers, base_url=logfire_base_url) as client:
        yield MCPState(logfire_client=client)
```

**Sources:** [logfire_mcp/main.py:151-157]()

## Tool Architecture

### Tool Registration and Context Injection

All tools follow a consistent pattern for accessing server state through FastMCP's context injection:

```mermaid
graph TB
    subgraph Registration["Tool Registration Phase"]
        app_factory_fn["app_factory()"]
        mcp_instance["FastMCP instance"]
        tool_decorator["mcp.tool() decorator"]
        tool_functions["Tool functions:<br/>find_exceptions_in_file<br/>arbitrary_query<br/>logfire_link<br/>schema_reference"]
    end
    
    subgraph Runtime["Tool Execution Phase"]
        mcp_client["MCP Client<br/>(Cursor/Claude/etc)"]
        fastmcp_runtime["FastMCP runtime"]
        context["Context[ServerSession, MCPState]"]
        tool_impl["Tool implementation"]
        logfire_client["ctx.request_context<br/>.lifespan_context<br/>.logfire_client"]
    end
    
    subgraph API["Logfire API Calls"]
        query_json_rows["query_json_rows()"]
        http_get["client.get()"]
        api_endpoints["Logfire REST endpoints"]
    end
    
    app_factory_fn --> mcp_instance
    mcp_instance --> tool_decorator
    tool_decorator --> tool_functions
    
    mcp_client --> fastmcp_runtime
    fastmcp_runtime --> context
    context --> tool_impl
    tool_impl --> logfire_client
    
    logfire_client --> query_json_rows
    logfire_client --> http_get
    query_json_rows --> api_endpoints
    http_get --> api_endpoints
```

**Sources:** [logfire_mcp/main.py:35-148](), [logfire_mcp/main.py:158-162]()

### Context Access Pattern

Each tool receives a `Context[ServerSession, MCPState]` parameter that provides access to the shared `AsyncLogfireQueryClient`:

```python
async def find_exceptions_in_file(
    ctx: Context[ServerSession, MCPState],
    filepath: str,
    age: Age,
) -> list[Any]:
    # Access client from context
    logfire_client = ctx.request_context.lifespan_context.logfire_client
    # Use client to query
    result = await logfire_client.query_json_rows(...)
```

This pattern is used consistently across all four tools at:
- [logfire_mcp/main.py:41]() - `find_exceptions_in_file`
- [logfire_mcp/main.py:71]() - `arbitrary_query`
- [logfire_mcp/main.py:102]() - `schema_reference`
- [logfire_mcp/main.py:138]() - `logfire_link`

**Sources:** [logfire_mcp/main.py:35-148]()

## Data Flow Architecture

### Query Execution Flow

```mermaid
sequenceDiagram
    participant LLM as "LLM in<br/>MCP Client"
    participant FastMCP as "FastMCP<br/>Runtime"
    participant Tool as "Tool Function"
    participant Client as "AsyncLogfire<br/>QueryClient"
    participant API as "Logfire<br/>REST API"
    participant DataFusion as "DataFusion<br/>SQL Engine"
    
    LLM->>FastMCP: "Tool invocation<br/>(e.g., find_exceptions_in_file)"
    FastMCP->>FastMCP: "Inject Context[ServerSession, MCPState]"
    FastMCP->>Tool: "call tool(ctx, filepath, age)"
    
    Tool->>Tool: "Extract logfire_client from ctx"
    Tool->>Tool: "Calculate min_timestamp<br/>from age parameter"
    
    alt Query tool (find_exceptions / arbitrary_query)
        Tool->>Client: "query_json_rows(sql, min_timestamp)"
        Client->>API: "POST /query endpoint<br/>with SQL and timestamp"
        API->>DataFusion: "Execute SQL query"
        DataFusion-->>API: "Result rows"
        API-->>Client: "JSON response with rows"
        Client-->>Tool: "result['rows']"
    else Schema tool
        Tool->>Client: "client.get('/v1/schemas')"
        Client->>API: "GET /v1/schemas"
        API-->>Client: "Schema JSON"
        Client-->>Tool: "response.json()"
        Tool->>Tool: "schema_to_sql() conversion"
    else Link tool
        Tool->>Client: "client.get('/v1/read-token-info')"
        Client->>API: "GET /v1/read-token-info"
        API-->>Client: "Token info JSON"
        Client-->>Tool: "ReadTokenInfo"
        Tool->>Tool: "Construct URL from<br/>org/project names"
    end
    
    Tool-->>FastMCP: "Return result"
    FastMCP-->>LLM: "TextContent response"
```

**Sources:** [logfire_mcp/main.py:35-148]()

### API Endpoint Mapping

| Tool | API Endpoint | Method | Response Type |
|------|-------------|--------|---------------|
| `find_exceptions_in_file` | `/query` | POST | JSON rows from DataFusion |
| `arbitrary_query` | `/query` | POST | JSON rows from DataFusion |
| `schema_reference` | `/v1/schemas` | GET | Schema metadata JSON |
| `logfire_link` | `/v1/read-token-info` | GET | Token info JSON |

The `AsyncLogfireQueryClient` handles authentication by including the read token in request headers for all API calls.

**Sources:** [logfire_mcp/main.py:43-58](), [logfire_mcp/main.py:73](), [logfire_mcp/main.py:103](), [logfire_mcp/main.py:139]()

## Type System and Validation

### Age Parameter Constraint

The server enforces query time window constraints through the `Age` type alias, which uses Pydantic's validation:

```python
Age = Annotated[
    int,
    Field(ge=0, le=7 * DAY, description='...'),
    WithJsonSchema({'type': 'integer'}),
]
```

This type is defined at [logfire_mcp/main.py:24-32]() and constrains queries to:
- Minimum: 0 minutes (current time)
- Maximum: 10,080 minutes (7 days)

**Sources:** [logfire_mcp/main.py:19-32]()

### State Management Types

| Type | Purpose | Location |
|------|---------|----------|
| `MCPState` | Dataclass holding server state (AsyncLogfireQueryClient) | [logfire_mcp/main.py:14-16]() |
| `ReadTokenInfo` | TypedDict for read token metadata from API | [logfire_mcp/main.py:167-173]() |
| `Context[ServerSession, MCPState]` | FastMCP context type for tool injection | Used in all tool signatures |

**Sources:** [logfire_mcp/main.py:14-16](), [logfire_mcp/main.py:167-173]()

## Transport Layer

### Stdio Communication

The server uses stdio (standard input/output) as its transport mechanism, which is the standard for MCP servers:

```mermaid
graph LR
    subgraph Client["MCP Client Process"]
        client_write["Write to stdin"]
        client_read["Read from stdout"]
    end
    
    subgraph Server["logfire-mcp Process"]
        server_stdin["stdin: JSON-RPC requests"]
        fastmcp["FastMCP runtime"]
        server_stdout["stdout: JSON-RPC responses"]
    end
    
    client_write -->|"JSON-RPC"| server_stdin
    server_stdin --> fastmcp
    fastmcp --> server_stdout
    server_stdout -->|"JSON-RPC"| client_read
```

The transport is configured in [logfire_mcp/__main__.py:51]():
```python
app.run(transport='stdio')
```

**Sources:** [logfire_mcp/__main__.py:51]()

### Test Mode Architecture

Test mode spawns the server as a subprocess and tests it using the MCP client SDK:

```mermaid
graph TB
    subgraph Parent["Test Mode Parent Process"]
        test_fn["test() function"]
        ClientSession["ClientSession"]
    end
    
    subgraph Child["Server Subprocess"]
        subprocess["Python subprocess:<br/>sys.executable -m logfire_mcp"]
        server["Server running<br/>in stdio mode"]
    end
    
    subgraph Communication["Stdio Communication"]
        read["Read stream"]
        write["Write stream"]
    end
    
    test_fn --> subprocess
    subprocess --> server
    
    test_fn --> ClientSession
    ClientSession --> read
    ClientSession --> write
    
    server --> read
    write --> server
```

The test implementation is at [logfire_mcp/__main__.py:54-89]() and validates:
- Server initialization
- Tool listing
- Resource listing  
- Tool invocation (calls `sql_reference` and `get_logfire_records_schema`)

**Sources:** [logfire_mcp/__main__.py:54-89]()

## Key Architectural Patterns

### 1. Factory Pattern
`app_factory()` separates configuration from instantiation, enabling:
- Dependency injection of the read token and base URL
- Testability without global state
- Lazy initialization of the client

**Sources:** [logfire_mcp/main.py:150-164]()

### 2. Context Manager Pattern
The `lifespan()` async context manager ensures:
- Proper resource acquisition (client creation)
- Automatic cleanup on shutdown
- Isolation of lifecycle concerns

**Sources:** [logfire_mcp/main.py:151-157]()

### 3. Dependency Injection
FastMCP's `Context` parameter provides:
- Tool access to shared state without globals
- Type-safe access to `MCPState`
- Request-scoped and lifespan-scoped data separation

**Sources:** [logfire_mcp/main.py:36](), [logfire_mcp/main.py:63](), [logfire_mcp/main.py:77](), [logfire_mcp/main.py:134]()

### 4. Type Safety
Pydantic-based types provide:
- Runtime validation of tool parameters
- IDE autocomplete and type checking
- JSON schema generation for MCP protocol

**Sources:** [logfire_mcp/main.py:24-32](), [logfire_mcp/main.py:167-173]()

---

