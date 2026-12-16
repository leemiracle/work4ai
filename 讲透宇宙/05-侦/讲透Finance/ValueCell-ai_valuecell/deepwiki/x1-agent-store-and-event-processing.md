<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page Agent Store and Event Processing · fetched 2026-11-12 -->

# Agent Store and Event Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/app/agent/components/chat-conversation/chat-item-area.tsx](frontend/src/app/agent/components/chat-conversation/chat-item-area.tsx)
- [frontend/src/app/agent/components/chat-conversation/chat-thread-area.tsx](frontend/src/app/agent/components/chat-conversation/chat-thread-area.tsx)
- [frontend/src/components/valuecell/renderer/index.tsx](frontend/src/components/valuecell/renderer/index.tsx)
- [frontend/src/components/valuecell/renderer/reasoning-renderer.tsx](frontend/src/components/valuecell/renderer/reasoning-renderer.tsx)
- [frontend/src/constants/agent.ts](frontend/src/constants/agent.ts)
- [frontend/src/lib/agent-store.ts](frontend/src/lib/agent-store.ts)
- [frontend/src/types/agent.ts](frontend/src/types/agent.ts)
- [frontend/src/types/renderer.ts](frontend/src/types/renderer.ts)

</details>



This document describes the frontend state management system that processes Server-Sent Events (SSE) from the backend and maintains the hierarchical conversation structure displayed in the chat interface. The agent store is the central data structure that receives streaming events and transforms them into a normalized, renderable format.

For SSE client implementation and connection management, see [SSE Client Implementation](#4.2.1). For chat UI rendering components, see [Chat Interface](#4.2.3).

**Sources:** [frontend/src/lib/agent-store.ts:1-320](), [frontend/src/types/agent.ts:1-147]()

---

## Store Data Structure

The `AgentConversationsStore` implements a four-level hierarchy that mirrors the backend's conversation model:

```
AgentConversationsStore
  └─ Conversation (by conversation_id)
      ├─ threads: Record<thread_id, ThreadView>
      │   └─ tasks: Record<task_id, TaskView>
      │       └─ items: ChatItem[]
      └─ sections: Record<SectionComponentType, ThreadView>
          └─ tasks: Record<task_id, TaskView>
              └─ items: ChatItem[]
```

The store separates **main conversation threads** from **special sections** (like scheduled task results) that render independently of the main chat flow.

**Diagram: AgentConversationsStore Hierarchy**

```mermaid
graph TB
    Store["AgentConversationsStore<br/>(Record&lt;conversation_id, ConversationView&gt;)"]
    Conv["ConversationView"]
    Threads["threads<br/>(Record&lt;thread_id, ThreadView&gt;)"]
    Sections["sections<br/>(Record&lt;SectionComponentType, ThreadView&gt;)"]
    ThreadView1["ThreadView"]
    ThreadView2["ThreadView"]
    Tasks1["tasks<br/>(Record&lt;task_id, TaskView&gt;)"]
    Tasks2["tasks<br/>(Record&lt;task_id, TaskView&gt;)"]
    TaskView1["TaskView"]
    TaskView2["TaskView"]
    Items1["items: ChatItem[]"]
    Items2["items: ChatItem[]"]
    
    Store --> Conv
    Conv --> Threads
    Conv --> Sections
    Threads --> ThreadView1
    Sections --> ThreadView2
    ThreadView1 --> Tasks1
    ThreadView2 --> Tasks2
    Tasks1 --> TaskView1
    Tasks2 --> TaskView2
    TaskView1 --> Items1
    TaskView2 --> Items2
```

### Type Definitions

| Type | Definition | Purpose |
|------|------------|---------|
| `AgentConversationsStore` | `Record<string, ConversationView>` | Top-level store indexed by `conversation_id` |
| `ConversationView` | `{ threads, sections }` | Separates main threads from special sections |
| `ThreadView` | `{ tasks: Record<task_id, TaskView> }` | Contains all tasks in a thread |
| `TaskView` | `{ items: ChatItem[] }` | Ordered list of renderable items |
| `ChatItem` | `BaseEventData & { component_type, payload }` | Individual renderable unit with type and content |

**Sources:** [frontend/src/types/agent.ts:87-110](), [frontend/src/lib/agent-store.ts:14-54]()

---

## Event Processing Pipeline

The agent store processes SSE events through a two-stage pipeline: **path resolution** and **item mutation**. All updates use the `mutative` library for immutable state updates optimized for React rendering.

**Diagram: Event Processing Flow**

```mermaid
sequenceDiagram
    participant SSE as SSEClient
    participant Update as updateAgentConversationsStore
    participant Process as processSSEEvent
    participant Ensure as ensurePath
    participant Handle as handleChatItemEvent
    participant AddOrUpdate as addOrUpdateItem
    participant Store as AgentConversationsStore
    
    SSE->>Update: SSEData event
    Update->>Update: create(store, draft => ...)
    Update->>Process: processSSEEvent(draft, sseData)
    
    alt Event needs path resolution
        Process->>Ensure: ensurePath(draft, data)
        Ensure->>Ensure: Create conversation if missing
        Ensure->>Ensure: Create thread if missing
        Ensure->>Ensure: Create task if missing
        Ensure-->>Process: { conversation, thread, task }
    end
    
    Process->>Handle: handleChatItemEvent(draft, data, event)
    
    alt Component is section type
        Handle->>Handle: ensureSection(conversation, type, taskId)
        Handle->>AddOrUpdate: addOrUpdateItem(sectionTask, item)
    else Regular thread item
        Handle->>AddOrUpdate: addOrUpdateItem(task, item)
    end
    
    alt Item exists
        AddOrUpdate->>AddOrUpdate: Merge content (append mode)
        AddOrUpdate->>AddOrUpdate: OR replace (replace mode)
    else New item
        AddOrUpdate->>AddOrUpdate: Push to items array
    end
    
    AddOrUpdate-->>Store: Mutated draft
    Update-->>SSE: New immutable state
```

### Core Functions

#### `updateAgentConversationsStore`

Entry point for single SSE event processing. Creates an immutable draft and delegates to `processSSEEvent`.

```typescript
export function updateAgentConversationsStore(
  store: AgentConversationsStore,
  sseData: SSEData,
) {
  return create(store, (draft) => {
    processSSEEvent(draft, sseData);
  });
}
```

**Sources:** [frontend/src/lib/agent-store.ts:274-282]()

#### `processSSEEvent`

Dispatches events to specialized handlers based on event type. Maps 13 different SSE event types to chat items with appropriate `component_type`.

**Sources:** [frontend/src/lib/agent-store.ts:169-272]()

#### `ensurePath`

Guarantees that the conversation → thread → task hierarchy exists before attempting mutations. Creates intermediate objects with default values as needed.

**Sources:** [frontend/src/lib/agent-store.ts:14-42]()

#### `handleChatItemEvent`

Routes items to either the main thread or special sections based on `component_type`. Section types (like `scheduled_task_result`) bypass the thread hierarchy.

**Sources:** [frontend/src/lib/agent-store.ts:143-167]()

#### `addOrUpdateItem`

Performs content merging for streaming events (`append` mode) or replacement for discrete events (`replace` mode). Uses `item_id` as the unique identifier.

**Sources:** [frontend/src/lib/agent-store.ts:102-141]()

---

## Event Types and Processing Rules

The store handles different SSE event types with specialized logic. Event types are defined in `AgentEventMap` and map to `ChatItem` objects with specific `component_type` values.

### Event Type Mapping Table

| SSE Event | Component Type | Processing Mode | Description |
|-----------|---------------|-----------------|-------------|
| `message_chunk` | `markdown` | `append` | Streaming text content, appended character-by-character |
| `message` | `markdown` | `append` | Complete message block |
| `thread_started` | `markdown` | `append` | Thread initialization marker |
| `reasoning` | `reasoning` | `append-reasoning` | Streaming reasoning process (JSON with `isComplete` flag) |
| `reasoning_started` | `reasoning` | `replace` | Initializes empty reasoning item |
| `reasoning_completed` | N/A | Special | Marks reasoning item as complete |
| `tool_call_started` | `tool_call` | `replace` | Tool execution initiated |
| `tool_call_completed` | `tool_call` | `replace` | Tool execution finished with results |
| `component_generator` | Varies | Varies | Generic component event, preserves `payload.component_type` |
| `plan_require_user_input` | `markdown` | `append` | Planning phase needs user clarification |
| `plan_failed` | `markdown` | `append` | Planning phase error |
| `task_failed` | `markdown` | `append` | Task execution error |
| `done` | N/A | N/A | Conversation/thread completion (no item created) |

**Sources:** [frontend/src/lib/agent-store.ts:169-272](), [frontend/src/types/agent.ts:56-85]()

### Special Processing: Reasoning Events

Reasoning events require special handling because they stream JSON-encoded content with completion state:

1. **`reasoning_started`**: Creates empty reasoning item with `{ content: "", isComplete: false }`
2. **`reasoning`**: Appends to `content` field within JSON payload
3. **`reasoning_completed`**: Sets `isComplete: true` in existing item's JSON

```typescript
case "reasoning":
  handleChatItemEvent(
    draft,
    {
      component_type: "reasoning",
      ...data,
      payload: {
        content: JSON.stringify({
          content: data.payload.content,
          isComplete: false,
        }),
      },
    },
    "append-reasoning",
  );
  break;
```

The `append-reasoning` mode parses existing JSON, appends new content to the `content` field, and re-serializes.

**Sources:** [frontend/src/lib/agent-store.ts:210-226](), [frontend/src/lib/agent-store.ts:63-100]()

### Special Processing: Tool Calls

Tool call events are serialized to JSON strings containing `tool_call_id`, `tool_name`, and optionally `tool_call_result`:

```typescript
case "tool_call_started":
case "tool_call_completed": {
  handleChatItemEvent(
    draft,
    {
      component_type: "tool_call",
      ...data,
      payload: {
        content: JSON.stringify(data.payload),
      },
    },
    "replace",
  );
  break;
}
```

**Sources:** [frontend/src/lib/agent-store.ts:253-267]()

### Special Processing: Component Generator

The `component_generator` event is a meta-event that preserves the backend's specified `component_type`:

```typescript
case "component_generator": {
  const component_type = data.payload.component_type;
  
  switch (component_type) {
    case "scheduled_task_result":
    case "subagent_conversation":
      handleChatItemEvent(draft, { ...data, component_type }, "replace");
      break;
    default:
      handleChatItemEvent(draft, { ...data, component_type });
      break;
  }
  break;
}
```

This allows the backend to generate arbitrary component types dynamically.

**Sources:** [frontend/src/lib/agent-store.ts:175-198]()

---

## Component Rendering System

The store's `component_type` field connects directly to React renderers via `COMPONENT_RENDERER_MAP`, a type-safe mapping from component types to renderer components.

**Diagram: Component Type to Renderer Mapping**

```mermaid
graph LR
    ChatItem["ChatItem<br/>{component_type, payload}"]
    Map["COMPONENT_RENDERER_MAP"]
    
    ChatItem -->|component_type lookup| Map
    
    Map -->|"markdown"| MarkdownRenderer["MarkdownRenderer<br/>(React.FC)"]
    Map -->|"reasoning"| ReasoningRenderer["ReasoningRenderer<br/>(React.FC)"]
    Map -->|"tool_call"| ToolCallRenderer["ToolCallRenderer<br/>(React.FC)"]
    Map -->|"subagent_conversation"| ChatConversationRenderer["ChatConversationRenderer<br/>(React.FC)"]
    Map -->|"scheduled_task_result"| ScheduledTaskRenderer["ScheduledTaskRenderer<br/>(React.FC)"]
    Map -->|"scheduled_task_controller"| ScheduledTaskControllerRenderer["ScheduledTaskControllerRenderer<br/>(React.FC)"]
    Map -->|"report"| ReportRenderer["ReportRenderer<br/>(React.FC)"]
```

### Component Type Definitions

Component types are partitioned into three categories:

```typescript
// Render in separate sections outside main thread
export const AGENT_SECTION_COMPONENT_TYPE = ["scheduled_task_result"] as const;

// Multi-section components (e.g., reports with tabs)
export const AGENT_MULTI_SECTION_COMPONENT_TYPE = ["report"] as const;

// All component types
export const AGENT_COMPONENT_TYPE = [
  "markdown",
  "reasoning",
  "tool_call",
  "subagent_conversation",
  "scheduled_task_controller",
  ...AGENT_SECTION_COMPONENT_TYPE,
  ...AGENT_MULTI_SECTION_COMPONENT_TYPE,
] as const;
```

**Sources:** [frontend/src/constants/agent.ts:38-53]()

### Type-Safe Renderer Map

The `COMPONENT_RENDERER_MAP` uses TypeScript's mapped types to ensure each component type has a corresponding renderer with correct props:

```typescript
export const COMPONENT_RENDERER_MAP: {
  [K in AgentComponentType]: RendererComponent<K>;
} = {
  scheduled_task_result: ScheduledTaskRenderer,
  scheduled_task_controller: ScheduledTaskControllerRenderer,
  report: ReportRenderer,
  reasoning: ReasoningRenderer,
  markdown: MarkdownRenderer,
  tool_call: ToolCallRenderer,
  subagent_conversation: ChatConversationRenderer,
};
```

The `RendererComponent<T>` generic ensures type-safe props matching:

```typescript
export type RendererComponent<T extends AgentComponentType> = FC<
  RendererPropsMap[T]
>;
```

**Sources:** [frontend/src/constants/agent.ts:58-68](), [frontend/src/types/renderer.ts:22-43]()

### Renderer Usage in Chat Interface

The chat interface iterates through `task.items` and dynamically selects renderers:

```typescript
const RendererComponent = COMPONENT_RENDERER_MAP[item.component_type];

switch (item.component_type) {
  case "markdown":
  case "tool_call":
  case "subagent_conversation":
    return <RendererComponent content={item.payload.content} />;
  
  case "reasoning": {
    const parsed = parse(item.payload.content);
    return (
      <RendererComponent
        content={parsed?.content ?? ""}
        isComplete={parsed?.isComplete ?? false}
      />
    );
  }
  // ... other cases
}
```

**Sources:** [frontend/src/app/agent/components/chat-conversation/chat-item-area.tsx:36-75]()

---

## Batch Updates and History Loading

When loading conversation history from the backend, the store uses `batchUpdateAgentConversationsStore` to process multiple events atomically, improving performance and avoiding intermediate renders.

```typescript
export function batchUpdateAgentConversationsStore(
  store: AgentConversationsStore,
  conversationId: string,
  sseDataList: SSEData[],
  clearHistory = false,
) {
  return create(store, (draft) => {
    // Clear existing data for this conversation
    if (clearHistory && draft[conversationId]) {
      delete draft[conversationId];
    }

    // Process all events in a single transaction
    for (const sseData of sseDataList) {
      processSSEEvent(draft, sseData);
    }

    // Mark all reasoning items as complete after loading history
    const conversation = draft[conversationId];
    if (conversation) {
      for (const thread of Object.values(conversation.threads)) {
        for (const task of Object.values(thread.tasks)) {
          markAllReasoningComplete(task);
        }
      }
    }
  });
}
```

**Key behaviors:**
1. **Optional clearing**: `clearHistory` flag removes existing conversation data before loading
2. **Single mutation**: All events processed in one `create()` call, producing one immutable state
3. **Auto-completion**: Historical reasoning items are marked complete since streaming already finished
4. **Performance**: Avoids `O(n)` React re-renders for `n` events

**Sources:** [frontend/src/lib/agent-store.ts:291-320]()

---

## Immutability and Performance Optimization

The agent store uses `mutative` for structural sharing during immutable updates, critical for React's rendering performance with large conversation histories.

### Why Mutative?

Standard immutable update patterns (`{ ...state, field: newValue }`) create full copies of nested structures, resulting in:
- **Memory overhead**: Deep copying large objects
- **Performance degradation**: React re-renders unchanged subtrees
- **Complexity**: Manual path traversal for nested updates

`mutative` provides a draft-based API (similar to Immer) that:
1. Proxies the state object
2. Tracks mutations to the draft
3. Creates new objects only for changed paths
4. Reuses unchanged objects for structural sharing

### Update Pattern

```typescript
import { create } from "mutative";

// Single event update
const newStore = create(store, (draft) => {
  const { task } = ensurePath(draft, data);
  task.items.push(newItem); // Mutate draft directly
});

// Draft is a proxy; mutations are tracked
// Returns new store with structural sharing
```

This enables efficient updates where:
- Unchanged conversations share references with old state
- Unchanged threads within a conversation share references
- Only the modified task creates a new object

**Sources:** [frontend/src/lib/agent-store.ts:1-1](), [frontend/src/lib/agent-store.ts:279-281]()

---

## Thread and Task Rendering

The chat interface consumes the store hierarchy by mapping over nested records:

```typescript
const ChatThreadArea: FC<ChatThreadAreaProps> = ({ threads, isStreaming }) => {
  return (
    <div className="scroll-container">
      <main className="main-chat-area">
        {Object.entries(threads).map(([threadId, thread]) => {
          return (
            <Fragment key={threadId}>
              {Object.entries(thread.tasks).map(([taskId, task]) => {
                if (task.items && task.items.length > 0) {
                  return <ChatItemArea key={taskId} items={task.items} />;
                }
                return null;
              })}
            </Fragment>
          );
        })}
        {isStreaming && <ChatStreamingIndicator />}
      </main>
    </div>
  );
};
```

The store's normalized structure enables:
1. **Efficient lookups**: Direct access via record keys (no array filtering)
2. **Granular updates**: React re-renders only changed tasks
3. **Ordered rendering**: `Object.entries()` preserves insertion order
4. **Empty state handling**: Tasks with no items render nothing

**Sources:** [frontend/src/app/agent/components/chat-conversation/chat-thread-area.tsx:14-48]()

---

## Summary

The agent store implements a four-level hierarchical state structure (`conversation → thread → task → items`) that receives SSE events from the backend and transforms them into renderable React components. Key design features include:

- **Path resolution**: `ensurePath` guarantees hierarchy exists before mutations
- **Event routing**: 13+ SSE event types map to 7 component types with specialized processing
- **Type-safe rendering**: Component types connect to React renderers via `COMPONENT_RENDERER_MAP`
- **Immutable updates**: `mutative` provides structural sharing for performance
- **Batch loading**: Historical events processed atomically to avoid intermediate renders
- **Section separation**: Special component types render outside main thread flow

**Sources:** [frontend/src/lib/agent-store.ts:1-320](), [frontend/src/types/agent.ts:1-147](), [frontend/src/constants/agent.ts:1-123]()

---

