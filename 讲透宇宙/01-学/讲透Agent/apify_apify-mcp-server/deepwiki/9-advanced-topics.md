<!-- source: DeepWiki mcp.deepwiki.com · repo apify/apify-mcp-server · page 9 Advanced Topics · fetched 2026-11-13 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/server.ts](src/mcp/server.ts)

</details>



This page documents advanced features and architectural patterns for power users of the Apify MCP Server. It covers the telemetry system, Skyfire payment integration, long-running task execution, and multi-layer caching architecture. For deployment configuration, see [Deployment](#6). For development and testing, see [Development](#7).

---

## Telemetry and Monitoring

The server includes a Segment-based telemetry system for tracking tool usage, execution metrics, and error patterns. Telemetry is opt-out by default and supports both development and production environments.

### Telemetry Configuration

Telemetry is configured during server initialization with precedence: explicit options > environment variables > defaults.

```mermaid
graph TB
    ExplicitOption["options.telemetry.enabled<br/>(ActorsMcpServerOptions)"]
    EnvVar["TELEMETRY_ENABLED<br/>(process.env)"]
    DefaultValue["DEFAULT_TELEMETRY_ENABLED<br/>(const.ts)"]
    
    ExplicitOption -->|"parseBooleanOrNull() !== null"| Enabled["telemetryEnabled: boolean"]
    ExplicitOption -->|"parseBooleanOrNull() === null"| EnvVar
    EnvVar -->|"parseBooleanOrNull() !== null"| Enabled
    EnvVar -->|"parseBooleanOrNull() === null"| DefaultValue
    DefaultValue --> Enabled
    
    EnvOption["options.telemetry.env"]
    EnvEnvVar["TELEMETRY_ENV<br/>(process.env)"]
    DefaultEnv["DEFAULT_TELEMETRY_ENV<br/>('PROD')"]
    
    EnvOption -->|"if defined"| TelemetryEnv["telemetryEnv: 'DEV' | 'PROD'"]
    EnvOption -->|"if undefined"| EnvEnvVar
    EnvEnvVar -->|"if defined"| TelemetryEnv
    EnvEnvVar -->|"if undefined"| DefaultEnv
    DefaultEnv --> TelemetryEnv
```

**Sources:** [src/mcp/server.ts:181-194]()

### Telemetry Data Structure

The `ToolCallTelemetryProperties` type captures comprehensive metadata about each tool invocation:

| Property | Type | Description |
|----------|------|-------------|
| `app` | `string` | Always `'mcp'` |
| `app_version` | `string` | Package version from `package.json` |
| `mcp_client_name` | `string` | Client name from initialize request |
| `mcp_client_version` | `string` | Client version from initialize request |
| `mcp_protocol_version` | `string` | MCP protocol version |
| `mcp_client_capabilities` | `object \| null` | Client capabilities object |
| `mcp_session_id` | `string` | Unique session identifier |
| `transport_type` | `'stdio' \| 'sse' \| 'streamable-http'` | Transport protocol |
| `tool_name` | `string` | Tool or actor full name |
| `tool_status` | `ToolStatus` | Execution outcome |
| `tool_exec_time_ms` | `number` | Execution duration |

**Sources:** [src/mcp/server.ts:1115-1148](), [src/types.ts]()

### Telemetry Lifecycle

```mermaid
graph LR
    ToolCall["CallToolRequestSchema<br/>handler invoked"]
    PrepareData["prepareTelemetryData()<br/>Creates ToolCallTelemetryProperties"]
    Execute["Tool execution<br/>(internal/actor/actor-mcp)"]
    FinalizeTrack["finalizeAndTrackTelemetry()<br/>Calculates exec time, sets status"]
    SendSegment["trackToolCall()<br/>Sends to Segment"]
    
    ToolCall --> PrepareData
    PrepareData -->|"telemetryEnabled = true"| Execute
    PrepareData -->|"telemetryEnabled = false"| Execute
    Execute --> FinalizeTrack
    FinalizeTrack -->|"if telemetryData !== null"| SendSegment
    
    PrepareData -."|userId from cache<br/>getUserIdFromTokenCached()".-> FinalizeTrack
```

The telemetry system tracks tool calls in three phases:

1. **Preparation** ([src/mcp/server.ts:1115-1148]()): `prepareTelemetryData()` creates initial telemetry object with session metadata, client information, and tool name. If `telemetryEnabled` is false, returns `null` to skip tracking.

2. **Execution** ([src/mcp/server.ts:720-876]()): Tool executes normally while `startTime` is recorded. The `toolStatus` field is updated based on execution outcome:
   - `TOOL_STATUS.SUCCEEDED`: Normal completion
   - `TOOL_STATUS.SOFT_FAIL`: Validation or business logic errors
   - `TOOL_STATUS.FAILED`: System errors
   - `TOOL_STATUS.ABORTED`: User cancellation

3. **Finalization** ([src/mcp/server.ts:903-920]()): `finalizeAndTrackTelemetry()` calculates execution time, sets final status, and calls `trackToolCall()` to send to Segment.

**Sources:** [src/mcp/server.ts:720-876](), [src/mcp/server.ts:903-920](), [src/mcp/server.ts:1115-1148]()

### Telemetry Environments

The system supports two environments to separate development and production analytics:

- **DEV**: Development/testing environment with separate Segment project
- **PROD**: Production environment for live deployments

The environment is determined by `getTelemetryEnv()` which normalizes the input string to one of these values.

**Sources:** [src/mcp/server.ts:191-192](), [src/telemetry.ts]()

### Opt-Out Mechanism

Users can disable telemetry via:
- Environment variable: `TELEMETRY_ENABLED=false`
- Server options: `{ telemetry: { enabled: false } }`

When disabled, `prepareTelemetryData()` returns `{ telemetryData: null, userId: null }` and no tracking occurs.

**Sources:** [src/mcp/server.ts:1118-1120]()

### Error Tracking Integration

Errors during tool execution are logged to Sentry (if configured) before being tracked in telemetry. The `getToolStatusFromError()` function determines the appropriate status code.

**Sources:** [src/utils/tool_status.ts](), [src/mcp/server.ts:866]()

---

## Skyfire Payment Integration

Skyfire enables agentic payments where AI agents autonomously manage billing for Apify Actor execution. The integration augments tool schemas with payment fields and validates Skyfire PAY tokens.

### Skyfire Mode Activation

Skyfire mode is activated via the `payment=skyfire` URL parameter or `{ skyfireMode: true }` server option.

```mermaid
graph TB
    URLParam["?payment=skyfire<br/>(URL query param)"]
    ServerOption["options.skyfireMode<br/>(ActorsMcpServerOptions)"]
    
    URLParam --> ProcessInput["processInput()<br/>Normalizes configuration"]
    ServerOption --> ProcessInput
    
    ProcessInput --> SkyfireMode["skyfireMode: boolean<br/>(server.options)"]
    
    SkyfireMode -->|"true"| AugmentTools["applySkyfireAugmentation()<br/>Called in upsertTools()"]
    SkyfireMode -->|"false"| NoAugment["Tools unchanged"]
    
    AugmentTools --> RequiresFlag["tool.requiresSkyfirePayId = true"]
    AugmentTools --> SchemaUpdate["inputSchema properties:<br/>+ 'skyfire-pay-id'"]
    
    RequiresFlag --> Validation["validateSkyfirePayId()<br/>in CallToolRequestSchema"]
```

**Sources:** [src/mcp/server.ts:356-363](), [src/utils/tools.ts]()

### Tool Schema Augmentation

When Skyfire mode is enabled, `applySkyfireAugmentation()` modifies tool entries:

| Field | Before Augmentation | After Augmentation |
|-------|---------------------|-------------------|
| `requiresSkyfirePayId` | `undefined` | `true` |
| `inputSchema.properties` | Original properties | `+ 'skyfire-pay-id': { type: 'string', description: '...' }` |
| `inputSchema.required` | Original required fields | `+ 'skyfire-pay-id'` |

The `skyfire-pay-id` property is added to every tool's input schema, making it a required parameter.

**Sources:** [src/utils/tools.ts]()

### Payment Token Validation

```mermaid
graph TB
    ToolCall["CallToolRequestSchema<br/>handler receives request"]
    CheckFlag["tool.requiresSkyfirePayId<br/>=== true?"]
    
    ToolCall --> CheckFlag
    
    CheckFlag -->|"false"| Execute["Proceed with<br/>tool execution"]
    CheckFlag -->|"true"| Validate["validateSkyfirePayId(server, args)"]
    
    Validate --> CheckPresent["args['skyfire-pay-id']<br/>exists?"]
    
    CheckPresent -->|"false"| ErrorMissing["Return buildMCPResponse()<br/>isError: true<br/>toolStatus: SOFT_FAIL"]
    CheckPresent -->|"true"| CheckJWT["JWT token format<br/>validation"]
    
    CheckJWT -->|"invalid"| ErrorInvalid["Return error response<br/>SOFT_FAIL"]
    CheckJWT -->|"valid"| Execute
    
    Execute --> ExtractPayId["const { 'skyfire-pay-id': _skyfirePayId,<br/>...actorArgs } = args"]
    ExtractPayId --> CreateClient["createApifyClientWithSkyfireSupport()<br/>Injects X-Apify-Skyfire-Pay-Id header"]
    CreateClient --> ActorExecution["Actor execution with<br/>Skyfire billing"]
```

The validation flow:

1. **Check Requirement** ([src/mcp/server.ts:727-732]()): If `tool.requiresSkyfirePayId === true`, call `validateSkyfirePayId()`.

2. **Validate Token** ([src/utils/skyfire.ts]()): Verify the `skyfire-pay-id` argument exists and is a valid JWT token format.

3. **Extract and Inject** ([src/mcp/server.ts:834-835]()): Remove `skyfire-pay-id` from actor arguments and pass it to `createApifyClientWithSkyfireSupport()` which adds the `X-Apify-Skyfire-Pay-Id` header to API requests.

**Sources:** [src/mcp/server.ts:727-732](), [src/mcp/server.ts:834-835](), [src/utils/skyfire.ts](), [src/apify_client.ts]()

### Billing Flow

When a Skyfire-enabled actor executes:

1. The Apify Client sends `X-Apify-Skyfire-Pay-Id` header with actor start request
2. Apify Platform validates the PAY token with Skyfire
3. Actor execution costs are debited from the Skyfire wallet
4. Billing appears in Skyfire transaction history

**Minimum Payment**: Skyfire PAY tokens must have at least $5.00 value to cover actor execution costs.

**Sources:** [src/apify_client.ts]()

---

## Long-Running Tasks

The MCP experimental tasks API enables asynchronous tool execution with progress tracking and cancellation. The server supports tasks for all tool types and maintains task state in a pluggable store.

### Task Store Architecture

```mermaid
graph TB
    TransportType["options.transportType"]
    ProvidedStore["options.taskStore"]
    
    TransportType -->|"'stdio'"| DefaultInMemory["new InMemoryTaskStore()<br/>(if no taskStore provided)"]
    TransportType -->|"'sse' | 'streamable-http'"| RequireStore["taskStore required<br/>throw Error"]
    
    ProvidedStore -->|"provided"| UseProvided["Use provided store"]
    
    DefaultInMemory --> ServerTaskStore["server.taskStore"]
    RequireStore --> StoreCheck{{"taskStore<br/>provided?"}}
    StoreCheck -->|"yes"| UseProvided
    StoreCheck -->|"no"| ThrowError["throw Error:<br/>'Task store must be provided<br/>for non-stdio transport types'"]
    UseProvided --> ServerTaskStore
    
    ServerTaskStore --> Interface["TaskStore interface:<br/>- createTask()<br/>- getTask()<br/>- updateTaskStatus()<br/>- storeTaskResult()<br/>- listTasks()"]
```

The task store is initialized in the `ActorsMcpServer` constructor ([src/mcp/server.ts:119-126]()):

- **STDIO transport**: Uses `InMemoryTaskStore` by default (suitable for single-process local usage)
- **SSE/HTTP transports**: Requires external task store (e.g., Redis-backed) for distributed deployments

**Sources:** [src/mcp/server.ts:119-126]()

### Task Lifecycle States

```mermaid
stateDiagram-v2
    [*] --> pending: createTask()
    pending --> working: updateTaskStatus('working')
    pending --> cancelled: CancelTaskRequestSchema
    
    working --> completed: storeTaskResult('completed')
    working --> failed: storeTaskResult('failed')
    working --> cancelled: CancelTaskRequestSchema
    
    completed --> [*]
    failed --> [*]
    cancelled --> [*]
    
    note right of pending: Initial state after<br/>task creation
    note right of working: Actively executing<br/>tool logic
    note right of completed: Success state,<br/>result available
    note right of failed: Error state,<br/>error details stored
    note right of cancelled: Client cancelled,<br/>execution stopped
```

**Terminal States**: `completed`, `failed`, and `cancelled` are terminal—tasks cannot transition out of these states.

**Sources:** [src/mcp/server.ts:488-572]()

### Task Creation and Execution

When a tool call includes `request.params.task`, the server creates a long-running task instead of executing synchronously:

```mermaid
sequenceDiagram
    participant Client
    participant Handler as "CallToolRequestSchema<br/>handler"
    participant TaskStore
    participant Executor as "executeToolAndUpdateTask()"
    participant Tool
    
    Client->>Handler: CallToolRequest<br/>with task: { ttl: 300 }
    Handler->>Handler: Validate tool and arguments
    Handler->>TaskStore: createTask({ ttl }, name, request)
    TaskStore-->>Handler: { taskId, status: 'pending' }
    Handler->>Handler: setImmediate(<br/>executeToolAndUpdateTask)
    Handler-->>Client: Return { task }<br/>(immediately)
    
    Note over Executor: Async execution begins
    Executor->>Executor: Check isTaskCancelled()
    Executor->>TaskStore: updateTaskStatus(taskId, 'working')
    Executor->>Tool: Execute tool logic
    Tool-->>Executor: Result or error
    Executor->>Executor: Check isTaskCancelled() again
    Executor->>TaskStore: storeTaskResult(taskId, status, result)
    
    Client->>Handler: GetTaskRequest { taskId }
    Handler->>TaskStore: getTask(taskId)
    TaskStore-->>Handler: Task with status
    Handler-->>Client: Task status
    
    Client->>Handler: GetTaskPayloadRequest { taskId }
    Handler->>TaskStore: getTaskResult(taskId)
    TaskStore-->>Client: Full result payload
```

**Key Functions**:

- **Task Creation** ([src/mcp/server.ts:692-717]()): `taskStore.createTask()` creates pending task and returns `taskId` immediately.

- **Async Execution** ([src/mcp/server.ts:703-714]()): `setImmediate()` schedules `executeToolAndUpdateTask()` to run asynchronously.

- **Execution Logic** ([src/mcp/server.ts:936-1110]()): `executeToolAndUpdateTask()` updates task to `working`, executes tool, checks for cancellation, and stores result.

**Sources:** [src/mcp/server.ts:692-717](), [src/mcp/server.ts:936-1110]()

### Task Cancellation

Clients can cancel tasks via `CancelTaskRequestSchema`. The cancellation handler validates the task state and updates status:

```mermaid
graph TB
    CancelRequest["CancelTaskRequestSchema<br/>{ taskId }"]
    GetTask["taskStore.getTask(taskId)"]
    
    CancelRequest --> GetTask
    
    GetTask -->|"task === null"| NotFound["throw McpError:<br/>'Task not found'"]
    GetTask -->|"task exists"| CheckStatus{"task.status"}
    
    CheckStatus -->|"completed | failed | cancelled"| AlreadyTerminal["throw McpError:<br/>'Cannot cancel task<br/>with status X'"]
    CheckStatus -->|"pending | working"| UpdateStatus["updateTaskStatus(taskId,<br/>'cancelled',<br/>'Cancelled by client')"]
    
    UpdateStatus --> GetUpdated["getTask(taskId)"]
    GetUpdated --> Return["Return updated task"]
```

**Critical Race Condition Handling** ([src/mcp/server.ts:965-972]()): `executeToolAndUpdateTask()` checks `isTaskCancelled()` before transitioning from `pending` to `working`. This prevents SDK errors when a client cancels immediately after creation—terminal states cannot transition to other states.

**Sources:** [src/mcp/server.ts:541-572](), [src/mcp/server.ts:965-972]()

### Progress Tracking

Task execution supports progress notifications via `progressToken`:

```mermaid
graph LR
    CreateTracker["createProgressTracker(<br/>progressToken,<br/>extra.sendNotification,<br/>taskId)"]
    SendProgress["progressTracker.progress(<br/>value, total)"]
    SendNotification["extra.sendNotification({<br/>method: 'notifications/progress',<br/>params: { progressToken, ... }<br/>})"]
    Client["Client receives<br/>progress updates"]
    
    CreateTracker --> SendProgress
    SendProgress --> SendNotification
    SendNotification --> Client
    
    StopTracker["progressTracker.stop()"]
    SendProgress --> StopTracker
```

Progress tracking is created in:
- Internal tool calls ([src/mcp/server.ts:738-740]())
- Actor tool calls ([src/mcp/server.ts:833]())
- Task execution ([src/mcp/server.ts:994](), [src/mcp/server.ts:1027]())

**Sources:** [src/utils/progress.ts](), [src/mcp/server.ts:738-740]()

### Session Isolation

The `mcpSessionId` parameter isolates tasks between different client sessions:

| Parameter | Injection Point | Usage |
|-----------|----------------|--------|
| `mcpSessionId` | Transport layer (STDIO/SSE/HTTP) | Passed to all task store operations |
| Purpose | Prevent task collisions in shared stores | Each session only sees its own tasks |
| Implementation | Added to `_meta` in request params | Used as filter in `listTasks()`, `getTask()`, etc. |

**Sources:** [src/mcp/server.ts:494](), [src/mcp/server.ts:604-608]()

### Tool Execution Mode Support

Not all tools support task execution. The `execution.taskSupport` field controls availability:

```typescript
// Tool definition with task support
{
  name: 'call-actor',
  execution: {
    taskSupport: 'optional'  // Allowed values: 'optional' | 'required'
  }
}
```

The validation ([src/mcp/server.ts:678-689]()):

```mermaid
graph TB
    TaskRequest["request.params.task<br/>present?"]
    CheckSupport["tool.execution?.taskSupport"]
    
    TaskRequest -->|"false"| NormalExec["Execute synchronously"]
    TaskRequest -->|"true"| CheckSupport
    
    CheckSupport -->|"'optional' | 'required'"| CreateTask["Create long-running task"]
    CheckSupport -->|"undefined | other"| Error["throw McpError:<br/>'Tool does not support<br/>long running task calls'"]
```

**Allowed Values**: `ALLOWED_TASK_TOOL_EXECUTION_MODES = ['optional', 'required']`

**Sources:** [src/mcp/server.ts:678-689](), [src/const.ts]()

---

## Caching Architecture

The server implements a five-layer caching system to minimize API calls and improve response times. Each cache has specific TTL and size limits.

### Cache Layer Overview

```mermaid
graph TB
    subgraph "Layer 1: Actor Cache"
        ActorCache["Actor metadata cache<br/>fetchActorDetailsCached()"]
        ActorTTL["TTL: ACTOR_CACHE_TTL_SECS<br/>Size: ACTOR_CACHE_SIZE"]
    end
    
    subgraph "Layer 2: Documentation Cache"
        DocsCache["Algolia search results<br/>searchDocumentationCached()"]
        DocsTTL["TTL: DOCS_CACHE_TTL_SECS<br/>Size: DOCS_CACHE_SIZE"]
    end
    
    subgraph "Layer 3: HTML Skeleton Cache"
        HTMLCache["HTML content skeleton<br/>fetchHtmlSkeletonCached()"]
        HTMLTTL["TTL: HTML_SKELETON_CACHE_TTL_SECS<br/>Size: HTML_SKELETON_CACHE_SIZE"]
    end
    
    subgraph "Layer 4: MCP Server Cache"
        MCPCache["MCP client connections<br/>connectMCPClient()"]
        MCPTTL["TTL: MCP_SERVER_CACHE_TTL_SECS<br/>Size: MCP_SERVER_CACHE_SIZE"]
    end
    
    subgraph "Layer 5: User ID Cache"
        UserCache["Token → User ID mapping<br/>getUserIdFromTokenCached()"]
        UserTTL["TTL: USER_ID_CACHE_TTL_SECS<br/>Size: USER_ID_CACHE_SIZE"]
    end
    
    ActorCache -.-> ActorTTL
    DocsCache -.-> DocsTTL
    HTMLCache -.-> HTMLTTL
    MCPCache -.-> MCPTTL
    UserCache -.-> UserTTL
```

**Sources:** [src/utils/actor_cache.ts](), [src/utils/docs_cache.ts](), [src/utils/html_skeleton_cache.ts](), [src/mcp/client.ts](), [src/utils/userid_cache.ts]()

### Cache Implementation Pattern

All caches use the `@apify/datastructures` `LruCache` with a consistent pattern:

```mermaid
graph LR
    Request["Function call with params"]
    CheckCache["Check LruCache.get(key)"]
    
    Request --> CheckCache
    
    CheckCache -->|"cache hit"| Return["Return cached value"]
    CheckCache -->|"cache miss"| Fetch["Fetch from API/external source"]
    
    Fetch --> Store["LruCache.add(key, value,<br/>{ ttlSecs: X })"]
    Store --> Return
```

Each cache follows this structure:

```typescript
const cache = new LruCache<string, CacheValue>({
    maxLength: CACHE_SIZE,
});

export async function cachedFunction(param: string): Promise<CacheValue> {
    const cacheKey = generateKey(param);
    const cached = cache.get(cacheKey);
    if (cached) return cached;
    
    const result = await fetchFromSource(param);
    cache.add(cacheKey, result, { ttlSecs: CACHE_TTL_SECS });
    return result;
}
```

**Sources:** [src/utils/actor_cache.ts](), [src/utils/docs_cache.ts]()

### Cache Configuration

| Cache | TTL Constant | Size Constant | Key Format | Value Type |
|-------|--------------|---------------|------------|------------|
| Actor | `ACTOR_CACHE_TTL_SECS` | `ACTOR_CACHE_SIZE` | `actorId` or `username/name` | `ActorInfo` |
| Documentation | `DOCS_CACHE_TTL_SECS` | `DOCS_CACHE_SIZE` | `query` string | `AlgoliaSearchResult[]` |
| HTML Skeleton | `HTML_SKELETON_CACHE_TTL_SECS` | `HTML_SKELETON_CACHE_SIZE` | `url` | `string` (HTML content) |
| MCP Server | `MCP_SERVER_CACHE_TTL_SECS` | `MCP_SERVER_CACHE_SIZE` | `${serverUrl}:${mcpSessionId}` | `Client` (MCP client) |
| User ID | `USER_ID_CACHE_TTL_SECS` | `USER_ID_CACHE_SIZE` | `token` hash | `string` (user ID) |

**Sources:** [src/const.ts]()

### Actor Cache Details

The actor cache stores metadata for actors to avoid repeated Apify API calls:

**Function**: `fetchActorDetailsCached(actorId: string, client: ApifyClient): Promise<ActorInfo>`

**Cache Key**: Actor ID or username/name (e.g., `'apify/rag-web-browser'`)

**Cached Data**: 
- Actor name, title, description
- Input schema (for tool schema generation)
- Pricing information
- README content
- Store metadata

**Usage**: Called by `getActorsAsTools()` when loading actors as tools.

**Sources:** [src/utils/actor_cache.ts]()

### Documentation Cache Details

The documentation cache stores Algolia search results for the `search-actor-documentation` tool:

**Function**: `searchDocumentationCached(query: string): Promise<AlgoliaSearchResult[]>`

**Cache Key**: Search query string

**Cached Data**: Array of Algolia search results with:
- Document title, content
- URL, hierarchy
- Relevance score

**Usage**: Reduces Algolia API calls for repeated documentation searches.

**Sources:** [src/utils/docs_cache.ts]()

### MCP Server Cache Details

The MCP server cache maintains persistent connections to external MCP servers (actor-mcp tools):

**Function**: `connectMCPClient(serverUrl: string, token: string, mcpSessionId: string): Promise<Client>`

**Cache Key**: `${serverUrl}:${mcpSessionId}` (session-isolated)

**Cached Data**: Connected `Client` instance from `@modelcontextprotocol/sdk`

**Benefits**:
- Avoids reconnection overhead for repeated tool calls
- Maintains WebSocket/HTTP connection for actor-mcp proxying

**Cleanup**: Connections are closed when cache entry expires or server closes.

**Sources:** [src/mcp/client.ts]()

### User ID Cache Details

The user ID cache maps Apify tokens to user IDs for telemetry:

**Function**: `getUserIdFromTokenCached(token: string, client: ApifyClient): Promise<string | null>`

**Cache Key**: SHA-256 hash of token (for security)

**Cached Data**: Apify user ID string

**Purpose**: 
- Reduce `/v2/users/me` API calls during telemetry tracking
- Enable user-scoped analytics without repeated authentication

**Sources:** [src/utils/userid_cache.ts](), [src/mcp/server.ts:1125-1129]()

### Cache Invalidation

The server does not implement explicit cache invalidation. Stale data is handled via TTL expiration:

- **Actor metadata**: Changes infrequently, stale data acceptable for TTL period
- **Documentation**: Search results are ephemeral, TTL manages freshness
- **MCP connections**: Session-scoped, cleaned up on expiration
- **User IDs**: Immutable, safe to cache indefinitely

For immediate invalidation during development, restart the server to clear in-memory caches.

**Sources:** All cache implementation files

---

