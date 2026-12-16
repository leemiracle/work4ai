<!-- source: DeepWiki mcp.deepwiki.com · repo neo4j-labs/agent-memory · extra page API Routes and SSE Streaming · fetched 2026-11-22 -->

# API Routes and SSE Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [examples/basic_usage.py](examples/basic_usage.py)
- [examples/lennys-memory/backend/src/agent/dependencies.py](examples/lennys-memory/backend/src/agent/dependencies.py)
- [examples/lennys-memory/backend/src/api/routes/chat.py](examples/lennys-memory/backend/src/api/routes/chat.py)
- [examples/lennys-memory/backend/src/api/routes/memory.py](examples/lennys-memory/backend/src/api/routes/memory.py)
- [examples/lennys-memory/backend/src/api/routes/threads.py](examples/lennys-memory/backend/src/api/routes/threads.py)
- [examples/lennys-memory/backend/src/api/schemas.py](examples/lennys-memory/backend/src/api/schemas.py)
- [examples/lennys-memory/frontend/src/components/memory/MemoryGraphView.tsx](examples/lennys-memory/frontend/src/components/memory/MemoryGraphView.tsx)
- [examples/lennys-memory/frontend/src/components/memory/MemoryMapView.tsx](examples/lennys-memory/frontend/src/components/memory/MemoryMapView.tsx)
- [examples/lennys-memory/frontend/src/hooks/useThreads.ts](examples/lennys-memory/frontend/src/hooks/useThreads.ts)
- [examples/lennys-memory/frontend/src/lib/api.ts](examples/lennys-memory/frontend/src/lib/api.ts)
- [examples/lennys-memory/frontend/src/lib/types.ts](examples/lennys-memory/frontend/src/lib/types.ts)
- [examples/lennys-memory/scripts/load_transcripts.py](examples/lennys-memory/scripts/load_transcripts.py)
- [tests/examples/test_no_phantom_methods.py](tests/examples/test_no_phantom_methods.py)

</details>



## Purpose and Scope

This document covers the FastAPI HTTP endpoints and Server-Sent Events (SSE) streaming implementation in the Lenny's Memory demo backend. It describes the `/chat` endpoint's real-time streaming architecture, memory-related API routes, thread management, and request/response schemas. For information about the agent's tools and capabilities, see [Agent System and Tools](#4.2.1). For frontend consumption of these APIs, see [Chat Interface](#4.3.1).

---

## API Route Organization

The backend exposes primary route modules organized by domain concern:

**Route Organization**

```mermaid
graph TB
    subgraph "FastAPI Application"
        App["main.py<br/>FastAPI app instance"]
    end
    
    subgraph "Route Modules"
        ChatRouter["chat.py<br/>router: APIRouter"]
        MemoryRouter["memory.py<br/>router: APIRouter"]
        ThreadsRouter["threads.py<br/>router: APIRouter"]
    end
    
    subgraph "Chat Endpoints"
        PostChat["POST /chat<br/>EventSourceResponse"]
    end
    
    subgraph "Memory Endpoints"
        GetTraces["GET /memory/traces<br/>list reasoning traces"]
        GetTrace["GET /memory/traces/{id}<br/>get trace with steps"]
        GetToolStats["GET /memory/tool-stats<br/>tool usage statistics"]
        GetSimilar["GET /memory/similar-traces<br/>find similar past traces"]
        GetContext["GET /memory/context<br/>memory context display"]
        GetGraph["GET /memory/graph<br/>graph visualization"]
        GetEntities["GET /entities<br/>list entities"]
        GetTopEntities["GET /entities/top<br/>most mentioned"]
        GetEntityContext["GET /entities/{name}/context<br/>entity details"]
        GetRelated["GET /entities/related/{name}<br/>co-occurring entities"]
        GetPreferences["GET /preferences<br/>list user preferences"]
        PostPreference["POST /preferences<br/>add preference"]
    end
    
    subgraph "Thread Endpoints"
        GetThreads["GET /threads<br/>list threads"]
        PostThread["POST /threads<br/>create thread"]
        GetThread["GET /threads/{id}<br/>get thread + messages"]
        DeleteThread["DELETE /threads/{id}<br/>delete thread"]
        PatchThread["PATCH /threads/{id}<br/>update title"]
    end
    
    App --> ChatRouter
    App --> MemoryRouter
    App --> ThreadsRouter
    
    ChatRouter --> PostChat
    MemoryRouter --> GetTraces
    MemoryRouter --> GetTrace
    MemoryRouter --> GetToolStats
    MemoryRouter --> GetSimilar
    MemoryRouter --> GetContext
    MemoryRouter --> GetGraph
    MemoryRouter --> GetEntities
    MemoryRouter --> GetTopEntities
    MemoryRouter --> GetEntityContext
    MemoryRouter --> GetRelated
    MemoryRouter --> GetPreferences
    MemoryRouter --> PostPreference
    
    ThreadsRouter --> GetThreads
    ThreadsRouter --> PostThread
    ThreadsRouter --> GetThread
    ThreadsRouter --> DeleteThread
    ThreadsRouter --> PatchThread
```

Sources: [examples/lennys-memory/backend/src/api/routes/chat.py:31-31](), [examples/lennys-memory/backend/src/api/routes/memory.py:27-27](), [examples/lennys-memory/backend/src/api/routes/threads.py:16-16]()

---

## Chat Endpoint and SSE Streaming

### Endpoint Specification

The `/chat` endpoint implements Server-Sent Events (SSE) streaming to provide real-time token-by-token responses with tool execution visibility.

| Property | Value |
|----------|-------|
| Method | `POST` |
| Path | `/chat` |
| Content-Type | Request: `application/json`<br/>Response: `text/event-stream` |
| Response Type | `EventSourceResponse` (SSE) |

**Request Schema** ([ChatRequest]):

```python
{
  "thread_id": str,           # conversation session ID
  "message": str,             # user's message
  "memory_enabled": bool      # default: True
}
```

**Response Events** (SSE stream):

| Event Type | Fields | Description |
|------------|--------|-------------|
| `token` | `content: str` | Single token from streaming LLM response |
| `tool_call` | `id: str`<br/>`name: str`<br/>`args: dict` | Agent invoked a tool with arguments |
| `tool_result` | `id: str`<br/>`name: str`<br/>`result: Any`<br/>`duration_ms: int` | Tool execution completed with result |
| `done` | `message_id: str`<br/>`trace_id: str` | Stream completed successfully |
| `error` | `message: str` | Error occurred during processing |

Sources: [examples/lennys-memory/backend/src/api/routes/chat.py:177-180](), [examples/lennys-memory/backend/src/api/schemas.py:10-16](), [examples/lennys-memory/frontend/src/lib/types.ts:69-105]()

---

### SSE Streaming Architecture

**Complete Chat Request Flow**

```mermaid
sequenceDiagram
    participant C as "Frontend<br/>streamChat()"
    participant API as "POST /chat<br/>router.post"
    participant Stream as "stream_chat_response()"
    participant Agent as "PydanticAI Agent<br/>run_stream()"
    participant Memory as "MemoryClient"
    participant Neo4j as "Neo4j Database"
    
    C->>API: POST /chat<br/>{thread_id, message}
    API->>Stream: EventSourceResponse(<br/>stream_chat_response())
    
    rect rgb(240, 240, 240)
        note over Stream,Memory: Pre-streaming Setup
        Stream->>Memory: get_conversation_history(<br/>session_id, limit=20)
        Memory->>Neo4j: MATCH conversation messages
        Neo4j-->>Memory: Past messages
        Memory-->>Stream: List[ModelRequest|ModelResponse]
        
        Stream->>Memory: short_term.add_message(<br/>USER, content)
        Memory->>Neo4j: CREATE Message node
        
        Stream->>Stream: extract_and_store_preferences()
        Stream->>Memory: long_term.add_preference() if detected
        
        Stream->>Memory: reasoning.start_trace(<br/>session_id, task)
        Memory->>Neo4j: CREATE ReasoningTrace
        Neo4j-->>Memory: trace_id
    end
    
    Stream->>Agent: run_stream(<br/>message, deps, message_history)
    
    loop Token Streaming
        Agent->>Agent: LLM generates token
        Agent-->>Stream: text delta
        Stream->>C: SSE: {"type":"token","content":"..."}
    end
    
    alt Tool Call Required
        Agent->>Agent: LLM requests tool
        Agent-->>Stream: ToolCallPart(name, args)
        Stream->>Memory: reasoning.add_step(<br/>thought, action)
        Memory->>Neo4j: CREATE ReasoningStep
        Stream->>C: SSE: {"type":"tool_call",<br/>"name":"...", "args":{...}}
        
        Agent->>Memory: Execute Tool (via AgentDeps)
        Memory->>Neo4j: Cypher query
        Neo4j-->>Memory: results
        Memory-->>Agent: tool result
        
        Agent-->>Stream: ToolReturnPart(result)
        Stream->>Memory: reasoning.record_tool_call(<br/>status, duration_ms)
        Memory->>Neo4j: CREATE ToolCall node
        Stream->>C: SSE: {"type":"tool_result",<br/>"result":{...}, "duration_ms":123}
    end
    
    Agent-->>Stream: final response
    Stream->>Memory: short_term.add_message(<br/>ASSISTANT, response)
    Stream->>Memory: reasoning.complete_trace(<br/>outcome, success=True)
    Memory->>Neo4j: UPDATE ReasoningTrace
    
    Stream->>C: SSE: {"type":"done",<br/>"trace_id":"..."}
```

Sources: [examples/lennys-memory/backend/src/api/routes/chat.py:177-398](), [examples/lennys-memory/frontend/src/lib/api.ts:237-263]()

---

### Streaming Implementation Details

**Message History Conversion**

The `get_conversation_history()` function converts Neo4j `Message` nodes to PydanticAI message format for context:

```python
# Converts to List[ModelRequest | ModelResponse]
# - MessageRole.USER -> ModelRequest with UserPromptPart
# - MessageRole.ASSISTANT -> ModelResponse with TextPart
```

Sources: [examples/lennys-memory/backend/src/api/routes/chat.py:79-118]()

**Tool Call Tracking**

Each tool invocation is tracked with timing and status:

```python
# Tool call flow:
# 1. ToolCallPart detected -> record start_time
# 2. Create ReasoningStep with thought/action
# 3. ToolReturnPart received -> calculate duration_ms
# 4. Record ToolCall with status (SUCCESS/ERROR)
# 5. Emit tool_result event with duration
```

The implementation uses a dictionary to track start times: `tool_call_start_times: dict[str, float]` maps `tool_call_id` to `time.time()` values.

Sources: [examples/lennys-memory/backend/src/api/routes/chat.py:190-357]()

**Preference Extraction**

The system automatically detects and stores user preferences from messages using `PREFERENCE_INDICATORS`:

| Category | Indicators |
|----------|------------|
| `format` | "format", "summary", "summaries", "bullet", "concise", "brief", "detailed" |
| `content` | "topic", "subject", "podcast", "episode", "guest" |
| `topics` | "product", "growth", "startup", "leadership", "career", "mental health" |
| `general` | All other preference indicators |

Sources: [examples/lennys-memory/backend/src/api/routes/chat.py:56-174]()

**Error Handling**

Errors during streaming are handled gracefully:
- Exceptions are caught and emitted as `{"type": "error", "message": "..."}` events.
- The reasoning trace is marked with `success=False` and includes error details.
- The stream terminates after the error event.

Sources: [examples/lennys-memory/backend/src/api/routes/chat.py:370-397]()

---

## Memory API Routes

### Reasoning Memory Endpoints

**List Reasoning Traces**

```
GET /memory/traces
Query Parameters:
  - thread_id: str | None          # filter by session
  - limit: int = 50                # max results
  - offset: int = 0                # pagination
  - success_only: bool | None      # filter by outcome
```

Uses the optimized `memory.reasoning.list_traces()` API for efficient listing with filtering and pagination.

Sources: [examples/lennys-memory/backend/src/api/routes/memory.py:35-85]()

**Get Trace Details**

```
GET /memory/traces/{trace_id}
Returns: ReasoningTraceResponse with full steps and tool_calls
```

Returns complete trace including all `ReasoningStep` nodes and associated `ToolCall` nodes with their status and execution duration.

Sources: [examples/lennys-memory/backend/src/api/routes/memory.py:88-144]()

**Tool Statistics**

```
GET /memory/tool-stats
Returns: list[ToolStatsResponse]
```

Returns aggregated statistics for each tool including success rate, average duration, and total call count using the `memory.reasoning.get_tool_stats()` API.

Sources: [examples/lennys-memory/backend/src/api/routes/memory.py:147-175]()

**Find Similar Traces**

```
GET /memory/similar-traces
Query Parameters:
  - task: str                      # task description to find similar traces for
  - limit: int = 5                 # max results
  - success_only: bool = True      # only return successful traces
```

Uses vector similarity to find past successful reasoning traces that match the semantic intent of the provided task.

Sources: [examples/lennys-memory/backend/src/api/routes/memory.py:178-215]()

---

### Entity and Knowledge Graph Endpoints

**Memory Context**

```
GET /memory/context
Query Parameters:
  - thread_id: str | None          # conversation scope
  - query: str | None              # semantic search query
```

Returns `MemoryContext` combining recent messages, relevant preferences, and entities mentioned in the conversation or matching the query.

Sources: [examples/lennys-memory/backend/src/api/routes/memory.py:218-360]()

**List Entities**

```
GET /entities
Query Parameters:
  - type: str | None               # filter by PERSON, ORGANIZATION, etc.
  - query: str | None              # semantic search
```

Returns a list of entities matching filters or query, including Wikipedia enrichment data if available.

Sources: [examples/lennys-memory/backend/src/api/routes/memory.py:440-478]()

**Top Entities**

```
GET /entities/top
Query Parameters:
  - entity_type: str | None        # filter by type
  - limit: int = 10                # max results
```

Returns most mentioned entities across all data sources, ordered by mention count.

Sources: [examples/lennys-memory/backend/src/api/routes/memory.py:481-532]()

---

### Graph Visualization Endpoint

**Get Memory Graph**

```
GET /memory/graph
Query Parameters:
  - memory_types: str | None       # "short_term,long_term,reasoning"
  - session_id: str | None         # conversation filter
  - episode_session_ids: str | None # podcast sessions
  - limit: int = 1000              # max nodes
```

Returns `MemoryGraph` with `nodes` and `relationships`. If `session_id` is provided, it prioritizes the conversation chain and mentioned entities.

Sources: [examples/lennys-memory/backend/src/api/routes/memory.py:684-820]()

---

## Thread Management Routes

Thread routes manage user conversation threads in-memory, distinct from podcast transcript sessions stored in Neo4j.

**Thread Storage Architecture**

```mermaid
graph LR
    subgraph "In-Memory Storage"
        ThreadDict["_threads: dict[str, dict]<br/>Thread metadata"]
    end
    
    subgraph "Neo4j Storage"
        ConvNodes["Conversation nodes<br/>session_id"]
        MsgNodes["Message nodes<br/>ShortTermMemory"]
    end
    
    subgraph "Thread Endpoints"
        ListThreads["GET /threads<br/>list_threads()"]
        CreateThread["POST /threads<br/>create_thread()"]
        GetThread["GET /threads/{id}<br/>get_thread()"]
        DeleteThread["DELETE /threads/{id}<br/>delete_thread()"]
    end
    
    CreateThread --> ThreadDict
    ListThreads --> ThreadDict
    GetThread --> ThreadDict
    GetThread --> ConvNodes
    DeleteThread --> ThreadDict
    DeleteThread --> MsgNodes
```

Sources: [examples/lennys-memory/backend/src/api/routes/threads.py:19-238]()

**List Threads**

```
GET /threads
```

Returns only user-created threads stored in the `_threads` dictionary to avoid loading all podcast data sessions.

Sources: [examples/lennys-memory/backend/src/api/routes/threads.py:45-73]()

**Get Thread**

```
GET /threads/{thread_id}
```

Checks `_threads` first, then falls back to Neo4j via `memory.short_term.get_conversation(thread_id)` to support viewing loaded transcripts.

Sources: [examples/lennys-memory/backend/src/api/routes/threads.py:102-159]()

---

## Request/Response Schemas

All API endpoints use Pydantic models for validation and serialization, defined in `schemas.py`.

**Core Schema Categories**

| Category | Primary Model | Purpose |
|----------|---------------|---------|
| Chat | `ChatRequest` | Request for `/chat` endpoint |
| Threads | `ThreadSummary` | Metadata for thread listing |
| Memory | `MemoryContext` | Combined context for UI display |
| Reasoning | `ReasoningTraceResponse` | Full execution trace for debugging |
| Graph | `MemoryGraph` | Nodes and edges for NVL visualization |
| Location | `LocationEntity` | Geocoded data for Map view |

Sources: [examples/lennys-memory/backend/src/api/schemas.py:1-220]()

---

## Performance Considerations

**Query Optimizations**

- **Tool Stats**: Uses pre-aggregated statistics on `Tool` nodes for fast retrieval via `memory.reasoning.get_tool_stats()`.
- **Thread Listing**: Limited to in-memory user threads to avoid scanning 300+ podcast sessions in Neo4j.
- **Graph Visualization**: Limits node count (default 1000) and allows filtering by memory type to maintain frontend performance.

Sources: [examples/lennys-memory/backend/src/api/routes/memory.py:147-175](), [examples/lennys-memory/backend/src/api/routes/threads.py:45-73](), [examples/lennys-memory/backend/src/api/routes/memory.py:684-820]()

---

