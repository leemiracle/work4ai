<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/servers · extra page Advanced Features (Tasks, Sampling, Elicitation) · fetched 2026-11-19 -->

# Advanced Features (Tasks, Sampling, Elicitation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everything/docs/features.md](src/everything/docs/features.md)
- [src/everything/server/roots.ts](src/everything/server/roots.ts)
- [src/everything/tools/get-roots-list.ts](src/everything/tools/get-roots-list.ts)
- [src/everything/tools/simulate-research-query.ts](src/everything/tools/simulate-research-query.ts)
- [src/everything/tools/trigger-elicitation-request-async.ts](src/everything/tools/trigger-elicitation-request-async.ts)
- [src/everything/tools/trigger-elicitation-request.ts](src/everything/tools/trigger-elicitation-request.ts)
- [src/everything/tools/trigger-long-running-operation.ts](src/everything/tools/trigger-long-running-operation.ts)
- [src/everything/tools/trigger-sampling-request-async.ts](src/everything/tools/trigger-sampling-request-async.ts)
- [src/everything/tools/trigger-sampling-request.ts](src/everything/tools/trigger-sampling-request.ts)

</details>



This document covers the Everything Server's implementation of advanced MCP protocol features that enable bidirectional communication between servers and clients. These features extend beyond the basic tool/resource/prompt primitives to support server-initiated requests, long-running operations, and complex workflows.

The primary advanced features are:
- **Sampling**: Server requests LLM to generate text.
- **Elicitation**: Server requests user input through structured dialogs or URLs.
- **Tasks (SEP-1686)**: Asynchronous operations with status tracking and progress updates.
- **Roots Protocol**: Dynamic discovery of client-side workspace directories.

---

## Sampling Requests

Sampling enables MCP servers to request LLM text generation from the client. The server sends a prompt to the client, which executes it against the LLM and returns the generated response. This allows servers to leverage LLM capabilities during tool execution.

### Capability Detection

Sampling tools are conditionally registered based on client capabilities:

```typescript
const clientCapabilities = server.server.getClientCapabilities() || {};
const clientSupportsSampling: boolean =
  clientCapabilities.sampling !== undefined;
```
Sources: [src/everything/tools/trigger-sampling-request.ts:47-49]()

### Synchronous Sampling

The `trigger-sampling-request` tool demonstrates basic sampling without task support:

| Parameter | Type | Description |
|-----------|------|-------------|
| `prompt` | string | The prompt to send to the LLM |
| `maxTokens` | number | Maximum tokens to generate (default: 100) |

**Request Structure:**

```typescript
const request: CreateMessageRequest = {
  method: "sampling/createMessage",
  params: {
    messages: [
      {
        role: "user",
        content: {
          type: "text",
          text: `Resource ${name} context: ${prompt}`,
        },
      },
    ],
    systemPrompt: "You are a helpful test server.",
    maxTokens,
    temperature: 0.7,
  },
};
```
Sources: [src/everything/tools/trigger-sampling-request.ts:61-77]()

The request is sent using `extra.sendRequest()` and awaits the synchronous response:

```typescript
const result = await extra.sendRequest(
  request,
  CreateMessageResultSchema
);
```
Sources: [src/everything/tools/trigger-sampling-request.ts:80-83]()

### Sampling Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "Everything Server"
    participant LLM as "Language Model"
    
    Client->>Server: "tools/call" ("trigger-sampling-request")
    
    Note over Server: "Check getClientCapabilities().sampling"
    
    Server->>Client: "sampling/createMessage" ({messages, systemPrompt, maxTokens})
    
    Client->>LLM: "Execute prompt"
    LLM-->>Client: "Generated text"
    
    Client-->>Server: "CreateMessageResult" ({role, content, model})
    
    Server-->>Client: "CallToolResult" (Formatted LLM response)
```
Sources: [src/everything/tools/trigger-sampling-request.ts:45-97]()

---

## Elicitation Requests

Elicitation enables servers to request structured input from users through dialog forms or browser-based URL flows.

### Capability Detection

Elicitation tools check client capabilities before registration:

```typescript
const clientCapabilities = server.server.getClientCapabilities() || {};
const clientSupportsElicitation: boolean =
  clientCapabilities.elicitation !== undefined;
```
Sources: [src/everything/tools/trigger-elicitation-request.ts:41-43]()

### Elicitation Schema

The Everything Server demonstrates comprehensive field types in its elicitation schema:

| Field Type | JSON Schema Type | Purpose |
|------------|-----------------|---------|
| String | `type: "string"` | Text input |
| Boolean | `type: "boolean"` | Checkbox agreement |
| Integer | `type: "integer"` | Numeric input with `minimum`/`maximum` |
| Number | `type: "number"` | Floating-point input |
| Email | `format: "email"` | Email validation |
| URI | `format: "uri"` | URL/URI validation |
| Date | `format: "date"` | Date picker |
| Single-select Enum | `enum: [...]` | Dropdown selection |
| Multi-select Enum | `type: "array", items: {enum: [...]}` | Multi-checkbox |
| Titled Enum | `oneOf: [{const, title}, ...]` | Labeled options |

Sources: [src/everything/tools/trigger-elicitation-request.ts:59-168]()

### URL Elicitation (Error Path vs Request Path)

The `trigger-url-elicitation` tool demonstrates two ways to direct users to a browser:

1.  **Request Path**: Sends `elicitation/create` with `mode: "url"` and awaits completion. [src/everything/docs/features.md:26]()
2.  **Error Path**: Throws `UrlElicitationRequiredError` (MCP error `-32042`). This signals the client to handle a prerequisite URL before retrying the tool call. [src/everything/docs/features.md:26]()

### Elicitation Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "Everything Server"
    participant User as "End User"
    
    Client->>Server: "tools/call" ("trigger-elicitation-request")
    
    Server->>Client: "elicitation/create" ({message, requestedSchema})
    
    Client->>User: "Display form dialog"
    
    User-->>Client: "Fill form and submit"
    
    Client-->>Server: "ElicitResult" ({action, content?})
    
    alt "action === accept"
        Server-->>Client: "Return user data"
    else "action === decline / cancel"
        Server-->>Client: "User declined/cancelled"
    end
```
Sources: [src/everything/tools/trigger-elicitation-request.ts:47-168](), [src/everything/docs/features.md:25-26]()

---

## Tasks API (SEP-1686)

The Tasks API enables long-running operations that don't block tool execution. Instead of returning immediate results, task-enabled tools return a `taskId` that clients poll for status updates.

### Task Lifecycle

```mermaid
stateDiagram-v2
    [*] --> working: "Client calls tools/call with task=true"
    
    working --> input_required: "Server needs user input"
    working --> completed: "Processing complete"
    working --> failed: "Error occurred"
    working --> cancelled: "Client cancels"
    
    input_required --> working: "Input received"
    
    completed --> [*]: "Client calls tasks/result"
    failed --> [*]: "Terminal state"
    cancelled --> [*]: "Terminal state"
```
Sources: [src/everything/tools/simulate-research-query.ts:84-159]()

### Demo Tool: simulate-research-query

The `simulate-research-query` tool demonstrates the complete task lifecycle with multi-stage processing.

**Background Processing:**
The `runResearchProcess` function manages state transitions. If clarification is needed, it sends an `elicitation/create` request with `{ relatedTask: { taskId } }`. This queues the request in the task message queue, which is delivered through the `tasks/result` stream when the client calls it during an `input_required` state.
Sources: [src/everything/tools/simulate-research-query.ts:87-119]()

### Implementation Components
The server advertises task support via specific capabilities and utilizes specialized store classes for lifecycle management:
*   **Capabilities**: `tasks.list`, `tasks.cancel`, `tasks.requests.tools.call`. [src/everything/docs/features.md:63]()
*   **Task Store**: `InMemoryTaskStore` handles task state and metadata. [src/everything/docs/features.md:64]()
*   **Message Queue**: `InMemoryTaskMessageQueue` manages bidirectional requests associated with tasks. [src/everything/docs/features.md:65]()

---

## Bidirectional Tasks

MCP Tasks are bidirectional: both servers and clients can act as task executors.

### Task Direction Matrix

| Direction | Request Type | Task Executor | Demo Tool |
|-----------|--------------|---------------|-----------|
| Client → Server | `tools/call` | Server | `simulate-research-query` |
| Server → Client | `sampling/createMessage` | Client | `trigger-sampling-request-async` |
| Server → Client | `elicitation/create` | Client | `trigger-elicitation-request-async` |

Sources: [src/everything/tools/trigger-sampling-request-async.ts:43-50](), [src/everything/tools/trigger-elicitation-request-async.ts:31-37]()

### Server-to-Client Task Flow

When the server sends a request with task metadata, the client can execute it asynchronously:

1.  **Server sends request**: Includes `params.task` with a `ttl`. [src/everything/tools/trigger-sampling-request-async.ts:75-82]()
2.  **Client returns CreateTaskResult**: Server validates the response using a union of the direct result and the task object. [src/everything/tools/trigger-sampling-request-async.ts:102-122]()
3.  **Server polls client**: Server calls `tasks/get` on the client until a terminal status is reached. [src/everything/tools/trigger-sampling-request-async.ts:159-168]()
4.  **Server retrieves result**: Server calls `tasks/result` on the client. [src/everything/tools/trigger-sampling-request-async.ts:209-218]()

---

## Roots Protocol

The Roots protocol allows servers to discover workspace directories or filesystem roots provided by the client.

### Implementation: syncRoots

The `syncRoots` function in `roots.ts` manages the synchronization lifecycle:
- Checks for `clientCapabilities.roots`. [src/everything/server/roots.ts:32-33]()
- Sets up a notification handler for `RootsListChangedNotificationSchema`. [src/everything/server/roots.ts:78-81]()
- Caches roots in a `Map<string | undefined, Root[]>` keyed by `sessionId`. [src/everything/server/roots.ts:8-11]()

### Roots Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "Everything Server"
    participant RootsMap as "roots (Map)"
    
    Server->>Client: "listRoots()"
    Client-->>Server: "{ roots: Root[] }"
    Server->>RootsMap: "set(sessionId, roots)"
    
    Note over Client, Server: "Client adds a new folder to workspace"
    
    Client->>Server: "notifications/roots/list_changed"
    Server->>Client: "listRoots()"
    Client-->>Server: "Updated roots list"
    Server->>RootsMap: "set(sessionId, roots)"
```
Sources: [src/everything/server/roots.ts:31-90](), [src/everything/tools/get-roots-list.ts:37-49]()

---

## Code Entity Mapping

| Code Entity | Location | Purpose |
|-------------|----------|---------|
| `registerTriggerSamplingRequestTool` | [src/everything/tools/trigger-sampling-request.ts:45]() | Sync sampling registration |
| `registerTriggerElicitationRequestTool` | [src/everything/tools/trigger-elicitation-request.ts:39]() | Sync elicitation registration |
| `registerTriggerSamplingRequestAsyncTool` | [src/everything/tools/trigger-sampling-request-async.ts:51]() | Async sampling (Client task) |
| `registerTriggerElicitationRequestAsyncTool` | [src/everything/tools/trigger-elicitation-request-async.ts:40]() | Async elicitation (Client task) |
| `runResearchProcess` | [src/everything/tools/simulate-research-query.ts:55]() | Background research task logic |
| `syncRoots` | [src/everything/server/roots.ts:31]() | Roots protocol synchronization |
| `registerTriggerLongRunningOperationTool` | [src/everything/tools/trigger-long-running-operation.ts:42]() | Progress notification demo |
| `registerTriggerUrlElicitationTool` | [src/everything/docs/features.md:26]() | URL elicitation & error path demo |

Sources: [src/everything/tools/trigger-sampling-request.ts](), [src/everything/tools/trigger-elicitation-request.ts](), [src/everything/tools/trigger-sampling-request-async.ts](), [src/everything/tools/trigger-elicitation-request-async.ts](), [src/everything/tools/simulate-research-query.ts](), [src/everything/server/roots.ts](), [src/everything/tools/trigger-long-running-operation.ts](), [src/everything/docs/features.md]()

---

