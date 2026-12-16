<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page Response Types and Events · fetched 2026-11-12 -->

# Response Types and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/valuecell/core/agent/decorator.py](python/valuecell/core/agent/decorator.py)
- [python/valuecell/core/agent/responses.py](python/valuecell/core/agent/responses.py)
- [python/valuecell/core/coordinate/orchestrator.py](python/valuecell/core/coordinate/orchestrator.py)
- [python/valuecell/core/coordinate/tests/test_orchestrator.py](python/valuecell/core/coordinate/tests/test_orchestrator.py)
- [python/valuecell/core/task/executor.py](python/valuecell/core/task/executor.py)
- [python/valuecell/core/types.py](python/valuecell/core/types.py)

</details>



**Purpose**: This document describes the unified response type system used for streaming events from the backend to the frontend. It covers event type enumerations, payload structures, the `BaseResponse` hierarchy, and factory methods for creating responses. This type system ensures type-safe, structured communication between backend services and the frontend via Server-Sent Events (SSE).

For information about how these responses are streamed to clients, see [Agent Streaming Service](#3.3.2). For details on how the frontend processes these events, see [Agent Store and Event Processing](#4.2.2).

---

## Overview

ValueCell's response type system provides a **hierarchical, event-driven architecture** for all backend-to-frontend communication. Every response is wrapped in a `BaseResponse` envelope that contains:
- An **event type** (from one of several event enumerations)
- A **unified data payload** (`UnifiedResponseData`) with conversation/thread/task identifiers and role information
- Optional **metadata** for additional context

This design enables:
- **Type-safe streaming**: Each response subclass narrows the event literal type
- **Hierarchical organization**: Responses carry conversation → thread → task → item identifiers
- **Flexible payloads**: Different payload types for messages, tool calls, components, etc.
- **Frontend rendering**: Event types map directly to UI component types

**Sources**: [python/valuecell/core/types.py:1-504]()

---

## Event Type Enumerations

ValueCell defines five event type enumerations that categorize all possible streaming events:

### Event Enumeration Hierarchy

```mermaid
graph TB
    ConversationItemEvent["ConversationItemEvent<br/>(Union type)"]
    
    SystemResponseEvent["SystemResponseEvent<br/>Enum"]
    TaskStatusEvent["TaskStatusEvent<br/>Enum"]
    CommonResponseEvent["CommonResponseEvent<br/>Enum"]
    StreamResponseEvent["StreamResponseEvent<br/>Enum"]
    NotifyResponseEvent["NotifyResponseEvent<br/>Enum"]
    
    ConversationItemEvent --> SystemResponseEvent
    ConversationItemEvent --> TaskStatusEvent
    ConversationItemEvent --> CommonResponseEvent
    ConversationItemEvent --> StreamResponseEvent
    ConversationItemEvent --> NotifyResponseEvent
    
    SystemResponseEvent --> CONVERSATION_STARTED["CONVERSATION_STARTED"]
    SystemResponseEvent --> THREAD_STARTED["THREAD_STARTED"]
    SystemResponseEvent --> PLAN_REQUIRE_USER_INPUT["PLAN_REQUIRE_USER_INPUT"]
    SystemResponseEvent --> PLAN_FAILED["PLAN_FAILED"]
    SystemResponseEvent --> SYSTEM_FAILED["SYSTEM_FAILED"]
    SystemResponseEvent --> DONE["DONE"]
    
    TaskStatusEvent --> TASK_STARTED["TASK_STARTED"]
    TaskStatusEvent --> TASK_COMPLETED["TASK_COMPLETED"]
    TaskStatusEvent --> TASK_FAILED["TASK_FAILED"]
    TaskStatusEvent --> TASK_CANCELLED["TASK_CANCELLED"]
    
    CommonResponseEvent --> COMPONENT_GENERATOR["COMPONENT_GENERATOR"]
    
    StreamResponseEvent --> MESSAGE_CHUNK["MESSAGE_CHUNK"]
    StreamResponseEvent --> TOOL_CALL_STARTED["TOOL_CALL_STARTED"]
    StreamResponseEvent --> TOOL_CALL_COMPLETED["TOOL_CALL_COMPLETED"]
    StreamResponseEvent --> REASONING_STARTED["REASONING_STARTED"]
    StreamResponseEvent --> REASONING["REASONING"]
    StreamResponseEvent --> REASONING_COMPLETED["REASONING_COMPLETED"]
    
    NotifyResponseEvent --> MESSAGE["MESSAGE"]
```

### Event Type Categories

| Enumeration | Purpose | Values |
|------------|---------|--------|
| `SystemResponseEvent` | System-level lifecycle events | `CONVERSATION_STARTED`, `THREAD_STARTED`, `PLAN_REQUIRE_USER_INPUT`, `PLAN_FAILED`, `SYSTEM_FAILED`, `DONE` |
| `TaskStatusEvent` | Task lifecycle status changes | `TASK_STARTED`, `TASK_COMPLETED`, `TASK_FAILED`, `TASK_CANCELLED` |
| `CommonResponseEvent` | Shared events across response types | `COMPONENT_GENERATOR` |
| `StreamResponseEvent` | Streaming agent responses | `MESSAGE_CHUNK`, `TOOL_CALL_STARTED`, `TOOL_CALL_COMPLETED`, `REASONING_STARTED`, `REASONING`, `REASONING_COMPLETED` |
| `NotifyResponseEvent` | Notification agent responses | `MESSAGE` |

**Sources**: [python/valuecell/core/types.py:38-79]()

---

## Response Payload Types

Payloads carry the actual content and metadata for each response. The system uses a **union type pattern** to support different payload structures:

### Payload Type Hierarchy

```mermaid
classDiagram
    class BaseResponseDataPayload {
        +content: Optional[str]
    }
    
    class ComponentGeneratorResponseDataPayload {
        +content: Optional[str]
        +component_type: str
    }
    
    class ToolCallPayload {
        +tool_call_id: str
        +tool_name: str
        +tool_result: Optional[str]
    }
    
    BaseResponseDataPayload <|-- ComponentGeneratorResponseDataPayload
    
    class ResponsePayload {
        <<Union>>
        BaseResponseDataPayload
        ComponentGeneratorResponseDataPayload
        ToolCallPayload
    }
    
    ResponsePayload ..> BaseResponseDataPayload
    ResponsePayload ..> ComponentGeneratorResponseDataPayload
    ResponsePayload ..> ToolCallPayload
```

### Payload Type Details

| Payload Type | Fields | Purpose |
|--------------|--------|---------|
| `BaseResponseDataPayload` | `content: Optional[str]` | Base payload for simple text content |
| `ComponentGeneratorResponseDataPayload` | `content: Optional[str]`<br/>`component_type: str` | Generates UI components; `component_type` maps to frontend renderers |
| `ToolCallPayload` | `tool_call_id: str`<br/>`tool_name: str`<br/>`tool_result: Optional[str]` | Describes tool invocations and results |

### Component Types

For `ComponentGeneratorResponseDataPayload`, the `component_type` field uses the `ComponentType` enumeration:

| Component Type | Purpose | Extended Content Model |
|----------------|---------|------------------------|
| `REPORT` | Research reports or analysis | `ReportComponentData` |
| `PROFILE` | User or entity profiles | - |
| `SUBAGENT_CONVERSATION` | Nested agent conversations | Phase-based (`START`/`END`) |
| `SCHEDULED_TASK_CONTROLLER` | Task scheduling controls | `ScheduledTaskComponentContent` |
| `SCHEDULED_TASK_RESULT` | Task execution results | `ScheduledTaskComponentContent` |
| `FILTERED_LINE_CHART` | Data visualization | `FilteredLineChartComponentData` |
| `FILTERED_CARD_PUSH_NOTIFICATION` | Filtered notifications | `FilteredCardPushNotificationComponentData` |

**Sources**: [python/valuecell/core/types.py:116-239]()

---

## Unified Response Data Structure

Every response wraps its payload in a `UnifiedResponseData` object that provides **hierarchical context** and **role information**:

### UnifiedResponseData Fields

```mermaid
classDiagram
    class UnifiedResponseData {
        +conversation_id: str
        +thread_id: Optional[str]
        +task_id: Optional[str]
        +agent_name: Optional[str]
        +payload: Optional[ResponsePayload]
        +metadata: Optional[ResponseMetadata]
        +role: Role
        +item_id: str
    }
    
    class Role {
        <<enumeration>>
        USER
        AGENT
        SYSTEM
    }
    
    class ResponseMetadata {
        <<Dict>>
        str|int|float values
    }
    
    UnifiedResponseData --> Role
    UnifiedResponseData --> ResponseMetadata
    UnifiedResponseData --> ResponsePayload
```

### Field Descriptions

| Field | Type | Purpose |
|-------|------|---------|
| `conversation_id` | `str` | Unique ID for the conversation (always present) |
| `thread_id` | `Optional[str]` | Unique ID for the message thread within the conversation |
| `task_id` | `Optional[str]` | Unique ID for the specific task being executed |
| `agent_name` | `Optional[str]` | Name of the agent that produced this response |
| `payload` | `Optional[ResponsePayload]` | The actual message/component/tool call data |
| `metadata` | `Optional[ResponseMetadata]` | Additional context (dict of string/number values) |
| `role` | `Role` | Who produced this response: `USER`, `AGENT`, or `SYSTEM` |
| `item_id` | `str` | Unique identifier for this response item (auto-generated) |

**Hierarchy Pattern**: The optional fields (`thread_id`, `task_id`) create a hierarchy:
- **Conversation** → contains multiple threads
- **Thread** → contains multiple tasks
- **Task** → contains multiple items (individual responses)

This hierarchy enables the frontend to organize and display responses in a structured conversation view.

**Sources**: [python/valuecell/core/types.py:284-307]()

---

## BaseResponse Hierarchy

All responses inherit from `BaseResponse`, which serves as an **envelope** for the unified data structure. Subclasses narrow the `event` field to specific literals for type safety:

### BaseResponse Subclass Diagram

```mermaid
classDiagram
    class BaseResponse {
        <<abstract>>
        +event: ConversationItemEvent
        +data: UnifiedResponseData
    }
    
    class ConversationStartedResponse {
        +event: Literal[CONVERSATION_STARTED]
        +data: UnifiedResponseData
    }
    
    class ThreadStartedResponse {
        +event: Literal[THREAD_STARTED]
        +data: UnifiedResponseData
    }
    
    class PlanRequireUserInputResponse {
        +event: Literal[PLAN_REQUIRE_USER_INPUT]
        +data: UnifiedResponseData
    }
    
    class MessageResponse {
        +event: Literal[MESSAGE_CHUNK|MESSAGE]
        +data: UnifiedResponseData
    }
    
    class ComponentGeneratorResponse {
        +event: Literal[COMPONENT_GENERATOR]
        +data: UnifiedResponseData
    }
    
    class ToolCallResponse {
        +event: Literal[TOOL_CALL_STARTED|TOOL_CALL_COMPLETED]
        +data: UnifiedResponseData
    }
    
    class ReasoningResponse {
        +event: Literal[REASONING_STARTED|REASONING|REASONING_COMPLETED]
        +data: UnifiedResponseData
    }
    
    class TaskStartedResponse {
        +event: Literal[TASK_STARTED]
        +data: UnifiedResponseData
    }
    
    class TaskCompletedResponse {
        +event: Literal[TASK_COMPLETED]
        +data: UnifiedResponseData
    }
    
    class TaskFailedResponse {
        +event: Literal[TASK_FAILED]
        +data: UnifiedResponseData
    }
    
    class DoneResponse {
        +event: Literal[DONE]
        +data: UnifiedResponseData
    }
    
    class PlanFailedResponse {
        +event: Literal[PLAN_FAILED]
        +data: UnifiedResponseData
    }
    
    class SystemFailedResponse {
        +event: Literal[SYSTEM_FAILED]
        +data: UnifiedResponseData
    }
    
    BaseResponse <|-- ConversationStartedResponse
    BaseResponse <|-- ThreadStartedResponse
    BaseResponse <|-- PlanRequireUserInputResponse
    BaseResponse <|-- MessageResponse
    BaseResponse <|-- ComponentGeneratorResponse
    BaseResponse <|-- ToolCallResponse
    BaseResponse <|-- ReasoningResponse
    BaseResponse <|-- TaskStartedResponse
    BaseResponse <|-- TaskCompletedResponse
    BaseResponse <|-- TaskFailedResponse
    BaseResponse <|-- DoneResponse
    BaseResponse <|-- PlanFailedResponse
    BaseResponse <|-- SystemFailedResponse
```

### Response Type Reference

| Response Class | Event Type(s) | Purpose |
|----------------|---------------|---------|
| `ConversationStartedResponse` | `CONVERSATION_STARTED` | Signals new conversation creation |
| `ThreadStartedResponse` | `THREAD_STARTED` | Signals new thread within conversation |
| `PlanRequireUserInputResponse` | `PLAN_REQUIRE_USER_INPUT` | Requests user clarification during planning |
| `MessageResponse` | `MESSAGE_CHUNK`, `MESSAGE` | Contains message content (streaming or notification) |
| `ComponentGeneratorResponse` | `COMPONENT_GENERATOR` | Carries UI component generation data |
| `ToolCallResponse` | `TOOL_CALL_STARTED`, `TOOL_CALL_COMPLETED` | Tracks tool invocation lifecycle |
| `ReasoningResponse` | `REASONING_STARTED`, `REASONING`, `REASONING_COMPLETED` | Streams agent reasoning process |
| `TaskStartedResponse` | `TASK_STARTED` | Task execution began |
| `TaskCompletedResponse` | `TASK_COMPLETED` | Task execution succeeded |
| `TaskFailedResponse` | `TASK_FAILED` | Task execution failed |
| `DoneResponse` | `DONE` | Conversation/thread/task complete |
| `PlanFailedResponse` | `PLAN_FAILED` | Planning phase failed |
| `SystemFailedResponse` | `SYSTEM_FAILED` | System-level error occurred |

**Type Safety**: The `Literal` type hints ensure that each response subclass can only be instantiated with valid event types, providing compile-time validation.

**Sources**: [python/valuecell/core/types.py:309-447]()

---

## Response Factory Methods

ValueCell provides two factory namespaces for creating responses that agents yield during execution:

### Factory Namespaces

```mermaid
graph LR
    BaseAgent["BaseAgent"]
    
    streaming["streaming namespace<br/>_StreamResponseNamespace"]
    notification["notification namespace<br/>_NotifyResponseNamespace"]
    
    StreamResponse["StreamResponse"]
    NotifyResponse["NotifyResponse"]
    
    BaseAgent --> streaming
    BaseAgent --> notification
    
    streaming --> StreamResponse
    notification --> NotifyResponse
    
    streaming --> message_chunk["message_chunk()"]
    streaming --> tool_call_started["tool_call_started()"]
    streaming --> tool_call_completed["tool_call_completed()"]
    streaming --> component_generator["component_generator()"]
    streaming --> done["done()"]
    streaming --> failed["failed()"]
    
    notification --> message["message()"]
    notification --> component_generator_n["component_generator()"]
    notification --> done_n["done()"]
    notification --> failed_n["failed()"]
```

### StreamResponse Factory (`streaming`)

Agents use the `streaming` namespace when implementing the `stream()` method:

| Method | Signature | Returns |
|--------|-----------|---------|
| `message_chunk()` | `(content: str)` | `StreamResponse` with `MESSAGE_CHUNK` event |
| `tool_call_started()` | `(tool_call_id: str, tool_name: str)` | `StreamResponse` with `TOOL_CALL_STARTED` event |
| `tool_call_completed()` | `(tool_result: str, tool_call_id: str, tool_name: str)` | `StreamResponse` with `TOOL_CALL_COMPLETED` event |
| `component_generator()` | `(content: str, component_type: str, component_id: Optional[str])` | `StreamResponse` with `COMPONENT_GENERATOR` event |
| `done()` | `(content: Optional[str])` | `StreamResponse` with `TASK_COMPLETED` event |
| `failed()` | `(content: Optional[str])` | `StreamResponse` with `TASK_FAILED` event |

**Example Usage** (from agent implementation):
```python
from valuecell.core.agent.responses import streaming

async def stream(self, query: str, conversation_id: str, task_id: str, dependencies: Optional[Dict] = None):
    # Yield message chunks
    yield streaming.message_chunk("Processing your request...")
    
    # Yield tool call events
    yield streaming.tool_call_started(tool_call_id="tc-1", tool_name="search_database")
    result = await search_database(query)
    yield streaming.tool_call_completed(tool_result=result, tool_call_id="tc-1", tool_name="search_database")
    
    # Yield component
    yield streaming.component_generator(content=json.dumps(data), component_type="report")
    
    # Signal completion
    yield streaming.done()
```

### NotifyResponse Factory (`notification`)

Agents use the `notification` namespace when implementing the `notify()` method for push notifications:

| Method | Signature | Returns |
|--------|-----------|---------|
| `message()` | `(content: str)` | `NotifyResponse` with `MESSAGE` event |
| `component_generator()` | `(content: str, component_type: str, component_id: Optional[str])` | `StreamResponse` with `COMPONENT_GENERATOR` event |
| `done()` | `(content: Optional[str])` | `NotifyResponse` with `TASK_COMPLETED` event |
| `failed()` | `(content: Optional[str])` | `NotifyResponse` with `TASK_FAILED` event |

**Sources**: [python/valuecell/core/agent/responses.py:16-217]()

---

## Event Classification Utilities

The `EventPredicates` class provides static methods for classifying event types, useful for routing and filtering responses:

### EventPredicates Methods

```mermaid
graph TB
    EventPredicates["EventPredicates"]
    
    is_task_completed["is_task_completed()"]
    is_task_failed["is_task_failed()"]
    is_tool_call["is_tool_call()"]
    is_reasoning["is_reasoning()"]
    is_message["is_message()"]
    
    EventPredicates --> is_task_completed
    EventPredicates --> is_task_failed
    EventPredicates --> is_tool_call
    EventPredicates --> is_reasoning
    EventPredicates --> is_message
    
    is_task_completed --> TASK_COMPLETED_CHECK["Checks:<br/>TASK_COMPLETED"]
    is_task_failed --> TASK_FAILED_CHECK["Checks:<br/>TASK_FAILED"]
    is_tool_call --> TOOL_CALL_CHECK["Checks:<br/>TOOL_CALL_STARTED<br/>TOOL_CALL_COMPLETED"]
    is_reasoning --> REASONING_CHECK["Checks:<br/>REASONING_STARTED<br/>REASONING<br/>REASONING_COMPLETED"]
    is_message --> MESSAGE_CHECK["Checks:<br/>MESSAGE_CHUNK<br/>MESSAGE"]
```

### Predicate Reference

| Method | Checks For | Use Case |
|--------|-----------|----------|
| `is_task_completed()` | `TASK_COMPLETED` | Detect task completion |
| `is_task_failed()` | `TASK_FAILED` | Detect task failure |
| `is_tool_call()` | `TOOL_CALL_STARTED`, `TOOL_CALL_COMPLETED` | Filter tool call events |
| `is_reasoning()` | `REASONING_STARTED`, `REASONING`, `REASONING_COMPLETED` | Filter reasoning events |
| `is_message()` | `MESSAGE_CHUNK`, `MESSAGE` | Filter message content |

**Usage Example** (from task executor):
```python
from valuecell.core.agent.responses import EventPredicates

async for response in agent.stream(...):
    response_event = response.event
    
    if EventPredicates.is_task_failed(response_event):
        raise RuntimeError(f"Agent reported failure: {response.content}")
    
    if EventPredicates.is_reasoning(response_event):
        # Handle reasoning separately (e.g., don't accumulate in final result)
        await updater.update_status(TaskState.working, message=response.content)
        continue
    
    if EventPredicates.is_message(response_event):
        buffer.append(response.content)
```

**Sources**: [python/valuecell/core/agent/responses.py:220-300]()

---

## Agent Response Flow

The following diagram shows how responses flow from agent implementations through the orchestration layer to the frontend:

### Response Creation and Streaming Pipeline

```mermaid
sequenceDiagram
    participant Agent["CustomAgent<br/>(BaseAgent impl)"]
    participant Decorator["GenericAgentExecutor<br/>(decorator.py)"]
    participant A2A["A2A Protocol<br/>(TaskStatusUpdateEvent)"]
    participant Executor["TaskExecutor<br/>(task/executor.py)"]
    participant EventService["EventResponseService<br/>(event/service.py)"]
    participant SSE["SSE Endpoint<br/>(/agent/stream)"]
    participant Frontend["Frontend<br/>(SSEClient)"]
    
    Agent->>Agent: "yield streaming.message_chunk('text')"
    Agent->>Decorator: "StreamResponse(event=MESSAGE_CHUNK, content='text')"
    
    Decorator->>Decorator: "Validate response type"
    Decorator->>A2A: "TaskStatusUpdateEvent(state=working, message='text', metadata={'response_event': 'message_chunk'})"
    
    A2A->>Executor: "TaskStatusUpdateEvent"
    Executor->>EventService: "route_task_status(task, thread_id, event)"
    
    EventService->>EventService: "factory.message_response_general(...)"
    EventService->>EventService: "Create MessageResponse(event=MESSAGE_CHUNK, data=UnifiedResponseData(...))"
    
    EventService->>EventService: "emit(response) -> persist to ConversationItem"
    EventService->>SSE: "MessageResponse"
    
    SSE->>Frontend: "SSE event: {event: 'message_chunk', data: {...}}"
    Frontend->>Frontend: "AgentStore.processSSEData() -> update UI"
```

### Key Transformation Points

1. **Agent Layer** ([python/valuecell/core/types.py:449-496]()): Agents yield `StreamResponse` or `NotifyResponse` objects with simple event types
2. **Decorator Layer** ([python/valuecell/core/agent/decorator.py:140-234]()): `GenericAgentExecutor` wraps responses in A2A protocol `TaskStatusUpdateEvent` with metadata
3. **Task Executor** ([python/valuecell/core/task/executor.py:395-441]()): Receives A2A events and routes them through `EventResponseService`
4. **Event Service**: Transforms responses into `BaseResponse` subclasses with full `UnifiedResponseData` structure
5. **SSE Endpoint**: Serializes and streams responses to frontend
6. **Frontend Store**: Parses events and updates conversation state

**Sources**: [python/valuecell/core/agent/decorator.py:140-234](), [python/valuecell/core/task/executor.py:323-443](), [python/valuecell/core/types.py:1-504]()

---

## Conversation Item Persistence

Responses are persisted as `ConversationItem` records for conversation history:

### ConversationItem Structure

```mermaid
classDiagram
    class ConversationItem {
        +item_id: str
        +role: Role
        +agent_name: Optional[str]
        +event: ConversationItemEvent
        +conversation_id: str
        +thread_id: Optional[str]
        +task_id: Optional[str]
        +payload: str (JSON)
        +metadata: str (JSON, default="{}")
    }
    
    class Role {
        <<enumeration>>
        USER
        AGENT
        SYSTEM
    }
    
    ConversationItem --> Role
```

### Field Mapping

| ConversationItem Field | Source | Notes |
|------------------------|--------|-------|
| `item_id` | `UnifiedResponseData.item_id` | Auto-generated UUID |
| `role` | `UnifiedResponseData.role` | `USER`, `AGENT`, or `SYSTEM` |
| `agent_name` | `UnifiedResponseData.agent_name` | Name of agent that produced response |
| `event` | `BaseResponse.event` | Event type enum value |
| `conversation_id` | `UnifiedResponseData.conversation_id` | Always present |
| `thread_id` | `UnifiedResponseData.thread_id` | Optional hierarchy level |
| `task_id` | `UnifiedResponseData.task_id` | Optional hierarchy level |
| `payload` | `UnifiedResponseData.payload` | Serialized JSON string |
| `metadata` | `UnifiedResponseData.metadata` | Serialized JSON string |

**Persistence Flow**: When `EventResponseService.emit()` is called, it:
1. Creates the appropriate `BaseResponse` subclass
2. Calls `conversation_service.manager.add_item()` to persist to database
3. Returns the response for streaming to frontend

This dual-channel approach ensures that:
- **Real-time streaming** continues even if client disconnects
- **Conversation history** is preserved for later retrieval
- **Task resumption** can replay context from persisted items

**Sources**: [python/valuecell/core/types.py:260-282]()

---

## Summary

The response type system provides a **unified, type-safe architecture** for backend-to-frontend communication:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| Event Enumerations | Categorize all possible events | [python/valuecell/core/types.py:38-79]() |
| Payload Types | Carry message/component/tool data | [python/valuecell/core/types.py:116-239]() |
| UnifiedResponseData | Provide hierarchical context | [python/valuecell/core/types.py:284-307]() |
| BaseResponse Hierarchy | Type-safe response envelopes | [python/valuecell/core/types.py:309-447]() |
| Factory Methods | Simplify response creation | [python/valuecell/core/agent/responses.py:16-217]() |
| Event Predicates | Classify event types | [python/valuecell/core/agent/responses.py:220-300]() |
| ConversationItem | Persist conversation history | [python/valuecell/core/types.py:260-282]() |

This architecture enables:
- **Streaming orchestration**: Real-time updates during multi-agent workflows
- **Type safety**: Compile-time validation of event types and payloads
- **Frontend flexibility**: Dynamic component rendering based on event types
- **Conversation persistence**: Complete audit trail of all interactions

For implementation details of the streaming endpoint, see [Agent Streaming Service](#3.3.2). For frontend integration, see [Agent Store and Event Processing](#4.2.2).

---

