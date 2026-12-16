<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-mcp · page 5 Available Tools · fetched 2026-11-25 -->

# Available Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [logfire_mcp/main.py](logfire_mcp/main.py)

</details>



This page provides a comprehensive reference for all tools exposed by the logfire-mcp server. Each tool enables LLMs to interact with Pydantic Logfire's telemetry data through the Model Context Protocol.

For detailed information about each specific tool, including parameters, return types, and usage examples, see the individual tool pages: [find_exceptions_in_file](#5.1), [arbitrary_query](#5.2), [logfire_link](#5.3), and [schema_reference](#5.4). For information about how tools are registered and executed within the FastMCP framework, see [Tool Registration and Execution](#4.3).

## Tool Overview

The logfire-mcp server exposes four primary tools that provide different ways to query and interact with Logfire telemetry data:

| Tool Name | Purpose | Query Type | Parameters | Response Type |
|-----------|---------|------------|------------|---------------|
| `find_exceptions_in_file` | Find recent exceptions in traces by file path | Pre-built SQL query | `filepath`, `age` | List of exception records |
| `arbitrary_query` | Execute custom SQL queries | User-provided SQL | `query`, `age` | List of query result rows |
| `logfire_link` | Generate Logfire UI trace links | API metadata fetch | `trace_id` | URL string |
| `schema_reference` | Retrieve database schema information | API schema fetch | None | SQL DDL string |

All tools are implemented as async functions in [logfire_mcp/main.py:35-147]() and registered with FastMCP in [logfire_mcp/main.py:159-162]().

**Sources:** [logfire_mcp/main.py:35-173](), [README.md:15-32]()

## Tool Categories

### Query Tools

Two tools execute SQL queries against the DataFusion database:

- **`find_exceptions_in_file`**: A specialized query tool that constructs a predefined SQL query to find exceptions. It filters by file path pattern and returns the 10 most recent exceptions. Implementation at [logfire_mcp/main.py:35-59]().

- **`arbitrary_query`**: A flexible query tool that accepts any user-provided SQL string. This enables LLMs to construct custom queries based on user requirements. Implementation at [logfire_mcp/main.py:62-74]().

Both query tools:
- Accept an `age` parameter (type `Age`) to specify the time range
- Use `AsyncLogfireQueryClient.query_json_rows()` method
- Return lists of JSON row objects
- Apply a `min_timestamp` filter based on the `age` parameter

**Sources:** [logfire_mcp/main.py:35-74]()

### Metadata Tools

Two tools fetch metadata and configuration information:

- **`schema_reference`**: Retrieves the complete database schema from the `/v1/schemas` API endpoint and converts it to SQL DDL format. This enables LLMs to understand the available tables and columns. Implementation at [logfire_mcp/main.py:77-130]().

- **`logfire_link`**: Fetches read token information from the `/v1/read-token-info` API endpoint to construct a properly formatted Logfire UI URL for a specific trace. Implementation at [logfire_mcp/main.py:133-147]().

**Sources:** [logfire_mcp/main.py:77-147]()

## Tool Execution Flow

The following diagram illustrates how tool invocations flow from the MCP client through the server to the Logfire API:

```mermaid
sequenceDiagram
    participant LLM as "LLM in MCP Client"
    participant FastMCP as "FastMCP Application"
    participant Tool as "Tool Function"
    participant Client as "AsyncLogfireQueryClient"
    participant API as "Logfire REST API"
    participant DB as "DataFusion Database"

    LLM->>FastMCP: "Tool invocation request"
    FastMCP->>Tool: "Call with Context[ServerSession, MCPState]"
    Tool->>Tool: "Extract ctx.request_context.lifespan_context.logfire_client"
    
    alt Query Tools (find_exceptions_in_file, arbitrary_query)
        Tool->>Tool: "Calculate min_timestamp from age parameter"
        Tool->>Client: "query_json_rows(sql, min_timestamp)"
        Client->>API: "POST /query with SQL and filters"
        API->>DB: "Execute SQL query"
        DB-->>API: "Query results"
        API-->>Client: "JSON response with rows"
        Client-->>Tool: "{'rows': [...]}"
        Tool-->>FastMCP: "Return list[Any]"
    else Metadata Tools (schema_reference, logfire_link)
        Tool->>Client: "client.get('/v1/schemas') or get('/v1/read-token-info')"
        Client->>API: "GET request"
        API-->>Client: "JSON metadata"
        Client-->>Tool: "Response data"
        Tool->>Tool: "Process/format data"
        Tool-->>FastMCP: "Return string"
    end
    
    FastMCP-->>LLM: "Tool response as TextContent"
```

**Sources:** [logfire_mcp/main.py:35-147]()

## Tool Registration and Context

All tools are registered with the FastMCP application through the `app_factory` function. The following diagram shows the relationship between tools, the FastMCP instance, and the shared state:

```mermaid
graph TB
    subgraph "app_factory Function"
        AppFactory["app_factory(logfire_read_token, logfire_base_url)"]
        Lifespan["@asynccontextmanager lifespan"]
        MCPInstance["mcp = FastMCP('Logfire', lifespan=lifespan)"]
    end
    
    subgraph "MCPState Lifespan Context"
        State["MCPState dataclass"]
        ClientField["logfire_client: AsyncLogfireQueryClient"]
        ClientInstance["AsyncLogfireQueryClient instance"]
    end
    
    subgraph "Tool Registration"
        Reg1["mcp.tool()(find_exceptions_in_file)"]
        Reg2["mcp.tool()(arbitrary_query)"]
        Reg3["mcp.tool()(logfire_link)"]
        Reg4["mcp.tool()(schema_reference)"]
    end
    
    subgraph "Tool Functions"
        Tool1["find_exceptions_in_file(ctx, filepath, age)"]
        Tool2["arbitrary_query(ctx, query, age)"]
        Tool3["logfire_link(ctx, trace_id)"]
        Tool4["schema_reference(ctx)"]
    end
    
    AppFactory-->Lifespan
    Lifespan-->State
    State-->ClientField
    ClientField-->ClientInstance
    
    AppFactory-->MCPInstance
    MCPInstance-->Reg1
    MCPInstance-->Reg2
    MCPInstance-->Reg3
    MCPInstance-->Reg4
    
    Reg1-.->Tool1
    Reg2-.->Tool2
    Reg3-.->Tool3
    Reg4-.->Tool4
    
    Tool1-->ClientField
    Tool2-->ClientField
    Tool3-->ClientField
    Tool4-->ClientField
```

Each tool receives a `Context[ServerSession, MCPState]` parameter that provides access to the shared `AsyncLogfireQueryClient` instance via `ctx.request_context.lifespan_context.logfire_client`. This pattern ensures all tools share the same authenticated HTTP client throughout the server's lifecycle.

**Sources:** [logfire_mcp/main.py:150-164](), [logfire_mcp/main.py:14-16]()

## Common Patterns

### Age Parameter

Query tools (`find_exceptions_in_file` and `arbitrary_query`) both accept an `age` parameter of type `Age`, defined in [logfire_mcp/main.py:24-32]():

```python
Age = Annotated[
    int,
    Field(
        ge=0,
        le=7 * DAY,
        description='Number of minutes to look back, e.g. 30 for last 30 minutes. Maximum allowed value is 7 days.',
    ),
    WithJsonSchema({'type': 'integer'}),
]
```

This parameter:
- Accepts integer values from 0 to 10,080 (7 days in minutes)
- Is converted to a `min_timestamp` using `datetime.now(UTC) - timedelta(minutes=age)`
- Passed to `query_json_rows()` to filter records by creation time

**Sources:** [logfire_mcp/main.py:19-32](), [logfire_mcp/main.py:42-43](), [logfire_mcp/main.py:72-73]()

### Context Access Pattern

All tools follow the same pattern to access the shared Logfire client:

```python
logfire_client = ctx.request_context.lifespan_context.logfire_client
```

This pattern appears in:
- [logfire_mcp/main.py:41]() for `find_exceptions_in_file`
- [logfire_mcp/main.py:71]() for `arbitrary_query`
- [logfire_mcp/main.py:102]() for `schema_reference`
- [logfire_mcp/main.py:138]() for `logfire_link`

The `ctx` parameter is of type `Context[ServerSession, MCPState]`, where `MCPState` is a dataclass containing the `logfire_client` field.

**Sources:** [logfire_mcp/main.py:41-42](), [logfire_mcp/main.py:71-72](), [logfire_mcp/main.py:102-103](), [logfire_mcp/main.py:138-139](), [logfire_mcp/main.py:14-16]()

## Tool Signature Summary

The following table shows the function signatures for all tools:

| Tool | Function Signature | Return Type |
|------|-------------------|-------------|
| `find_exceptions_in_file` | `async def find_exceptions_in_file(ctx: Context[ServerSession, MCPState], filepath: str, age: Age) -> list[Any]` | `list[Any]` |
| `arbitrary_query` | `async def arbitrary_query(ctx: Context[ServerSession, MCPState], query: str, age: Age) -> list[Any]` | `list[Any]` |
| `logfire_link` | `async def logfire_link(ctx: Context[ServerSession, MCPState], trace_id: str) -> str` | `str` |
| `schema_reference` | `async def schema_reference(ctx: Context[ServerSession, MCPState]) -> str` | `str` |

All tools are async functions that accept a `Context` parameter as their first argument. The context provides access to both the MCP session (`ServerSession`) and the lifespan state (`MCPState`).

**Sources:** [logfire_mcp/main.py:35-39](), [logfire_mcp/main.py:62-66](), [logfire_mcp/main.py:133-136](), [logfire_mcp/main.py:77]()

## Tool Dependencies

```mermaid
graph TB
    subgraph "External Dependencies"
        LogfireSDK["logfire.experimental.query_client.AsyncLogfireQueryClient"]
        FastMCPLib["mcp.server.fastmcp (FastMCP, Context)"]
        PydanticLib["pydantic (Field, WithJsonSchema)"]
    end
    
    subgraph "Tool Infrastructure"
        MCPState["MCPState dataclass"]
        AgeType["Age type alias"]
        Version["__version__ from importlib.metadata"]
    end
    
    subgraph "Tools"
        T1["find_exceptions_in_file"]
        T2["arbitrary_query"]
        T3["logfire_link"]
        T4["schema_reference"]
    end
    
    subgraph "Logfire Backend"
        QueryAPI["/query endpoint"]
        SchemasAPI["/v1/schemas endpoint"]
        TokenAPI["/v1/read-token-info endpoint"]
    end
    
    LogfireSDK-->MCPState
    FastMCPLib-->T1
    FastMCPLib-->T2
    FastMCPLib-->T3
    FastMCPLib-->T4
    PydanticLib-->AgeType
    Version-->MCPState
    
    MCPState-->T1
    MCPState-->T2
    MCPState-->T3
    MCPState-->T4
    
    AgeType-->T1
    AgeType-->T2
    
    T1-->QueryAPI
    T2-->QueryAPI
    T3-->TokenAPI
    T4-->SchemasAPI
```

**Sources:** [logfire_mcp/main.py:1-11](), [logfire_mcp/main.py:14-16](), [logfire_mcp/main.py:24-32]()

## Type Definitions

### ReadTokenInfo

The `logfire_link` tool uses a `ReadTokenInfo` TypedDict to type-cast the response from the `/v1/read-token-info` API endpoint, defined at [logfire_mcp/main.py:167-172]():

| Field | Type | Description |
|-------|------|-------------|
| `token_id` | `str` | Unique identifier for the read token |
| `organization_id` | `str` | Organization UUID |
| `project_id` | `str` | Project UUID |
| `organization_name` | `str` | Human-readable organization name |
| `project_name` | `str` | Human-readable project name |

This information is used to construct URLs in the format: `{base_url}/{organization_name}/{project_name}?q=trace_id='{trace_id}'`

**Sources:** [logfire_mcp/main.py:167-172](), [logfire_mcp/main.py:140-146]()

---

