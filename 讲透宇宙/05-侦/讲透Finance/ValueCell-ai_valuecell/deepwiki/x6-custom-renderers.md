<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page Custom Renderers · fetched 2026-11-12 -->

# Custom Renderers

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



## Purpose and Scope

This document describes the **dynamic component rendering system** that transforms SSE event data into type-safe React components in the chat interface. The renderer system maps `component_type` identifiers to specialized UI components, enabling diverse content types (markdown, reasoning processes, tool calls, reports, etc.) to be displayed with appropriate formatting and interactivity.

For information about the SSE event processing that feeds data into renderers, see [Agent Store and Event Processing](#4.2.2). For details about the chat interface that consumes rendered components, see [Chat Interface](#4.2.3).

**Sources:** [frontend/src/components/valuecell/renderer/index.tsx:1-9](), [frontend/src/constants/agent.ts:38-68]()

---

## Architecture Overview

The rendering system implements a **type-safe component dispatch pattern** that ensures each `component_type` is paired with a renderer that expects the correct props structure.

```mermaid
graph TB
    subgraph "SSE Events"
        SSEData["SSEData"]
        Event1["event: 'component_generator'"]
        Event2["event: 'reasoning'"]
        Event3["event: 'tool_call_started'"]
    end
    
    subgraph "Agent Store Processing"
        ProcessEvent["processSSEEvent()"]
        CreateItem["Create ChatItem"]
        ComponentType["component_type:<br/>AgentComponentType"]
    end
    
    subgraph "Renderer Dispatch"
        ChatItemArea["ChatItemArea"]
        RendererMap["COMPONENT_RENDERER_MAP"]
        TypeCheck["Type-safe lookup"]
    end
    
    subgraph "Renderer Components"
        MD["MarkdownRenderer"]
        Reasoning["ReasoningRenderer"]
        ToolCall["ToolCallRenderer"]
        Report["ReportRenderer"]
        Scheduled["ScheduledTaskRenderer"]
        Controller["ScheduledTaskControllerRenderer"]
        SubAgent["ChatConversationRenderer"]
    end
    
    SSEData --> ProcessEvent
    Event1 --> ProcessEvent
    Event2 --> ProcessEvent
    Event3 --> ProcessEvent
    
    ProcessEvent --> CreateItem
    CreateItem --> ComponentType
    
    ComponentType --> ChatItemArea
    ChatItemArea --> RendererMap
    RendererMap --> TypeCheck
    
    TypeCheck --> MD
    TypeCheck --> Reasoning
    TypeCheck --> ToolCall
    TypeCheck --> Report
    TypeCheck --> Scheduled
    TypeCheck --> Controller
    TypeCheck --> SubAgent
    
    style ProcessEvent fill:#e1f5ff
    style RendererMap fill:#fff4e1
    style TypeCheck fill:#ffe1e1
```

**Diagram: Renderer Dispatch Pipeline**

The flow operates in three stages:

1. **Event Processing**: `processSSEEvent()` in `agent-store.ts` converts SSE events into `ChatItem` objects with a `component_type` field
2. **Dispatch**: `ChatItemArea` looks up the renderer in `COMPONENT_RENDERER_MAP` using the `component_type` as the key
3. **Rendering**: The type-safe renderer receives props matching `RendererPropsMap[T]` for its component type `T`

**Sources:** [frontend/src/lib/agent-store.ts:169-272](), [frontend/src/app/agent/components/chat-conversation/chat-item-area.tsx:1-84](), [frontend/src/constants/agent.ts:58-68]()

---

## Component Type System

### Type Hierarchy

The component type system defines three categories of component types that determine rendering behavior and layout placement:

| Category | Constant | Types | Behavior |
|----------|----------|-------|----------|
| **Section Types** | `AGENT_SECTION_COMPONENT_TYPE` | `scheduled_task_result` | Rendered in dedicated sections outside main chat thread |
| **Multi-Section Types** | `AGENT_MULTI_SECTION_COMPONENT_TYPE` | `report` | Can open in separate section views with special navigation |
| **Inline Types** | (others) | `markdown`, `reasoning`, `tool_call`, `subagent_conversation`, `scheduled_task_controller` | Rendered inline within chat thread |

**Sources:** [frontend/src/constants/agent.ts:38-53]()

### Type Definitions

```mermaid
classDiagram
    class AgentComponentType {
        <<union type>>
        "markdown"
        "reasoning"
        "tool_call"
        "subagent_conversation"
        "scheduled_task_controller"
        "scheduled_task_result"
        "report"
    }
    
    class RendererPropsMap {
        <<interface>>
        +scheduled_task_result: ScheduledTaskRendererProps
        +scheduled_task_controller: ScheduledTaskControllerRendererProps
        +report: ReportRendererProps
        +reasoning: ReasoningRendererProps
        +markdown: MarkdownRendererProps
        +tool_call: ToolCallRendererProps
        +subagent_conversation: ChatConversationRendererProps
    }
    
    class BaseRendererProps {
        <<interface>>
        +content: string
        +className?: string
        +onOpen?: (data: string) => void
    }
    
    class ReportRendererProps {
        +isActive?: boolean
    }
    
    class ReasoningRendererProps {
        +isComplete?: boolean
    }
    
    class RendererComponent~T~ {
        <<generic>>
        FC~RendererPropsMap[T]~
    }
    
    BaseRendererProps <|-- ReportRendererProps
    BaseRendererProps <|-- ReasoningRendererProps
    BaseRendererProps <|-- ScheduledTaskRendererProps
    BaseRendererProps <|-- MarkdownRendererProps
    BaseRendererProps <|-- ToolCallRendererProps
    
    RendererPropsMap --> BaseRendererProps
    RendererComponent --> RendererPropsMap
```

**Diagram: Type System for Renderer Components**

The `RendererComponent<T>` generic type ensures compile-time safety: each component type `T` must have a corresponding entry in `RendererPropsMap` that defines its expected props.

**Sources:** [frontend/src/types/renderer.ts:1-44](), [frontend/src/types/agent.ts:95-100]()

### Component Renderer Map

The `COMPONENT_RENDERER_MAP` constant provides the type-safe mapping from component types to their renderer implementations:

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

This structure guarantees that TypeScript enforces correct prop types when a renderer is retrieved from the map.

**Sources:** [frontend/src/constants/agent.ts:58-68]()

---

## Built-in Renderers

### MarkdownRenderer

**Purpose**: Renders markdown-formatted text content, the default renderer for most agent responses.

**Props**: `MarkdownRendererProps` (inherits `BaseRendererProps`)

**Usage**: Automatically selected for events like `message`, `message_chunk`, `thread_started`, `task_failed`, and `plan_failed`.

**Features**:
- Parses markdown syntax into formatted HTML
- Supports code blocks, lists, headers, links, etc.
- Applies custom styling via optional `className` prop

**Sources:** [frontend/src/components/valuecell/renderer/markdown-renderer.tsx:1-9]() (index export)

---

### ReasoningRenderer

**Purpose**: Displays the agent's internal reasoning process with collapsible UI and streaming support.

**Props**: `ReasoningRendererProps` extends `BaseRendererProps` with:
- `content: string` - The reasoning text content
- `isComplete?: boolean` - Whether the reasoning stream has finished

**Visual States**:
- **Streaming** (`isComplete: false`): Shows spinner icon and "Thinking..." text
- **Complete** (`isComplete: true`): Shows brain icon and "Thinking" text
- **Interactive**: Collapses/expands to show/hide reasoning content

```mermaid
stateDiagram-v2
    [*] --> StreamingEmpty: reasoning_started
    StreamingEmpty --> StreamingWithContent: reasoning event
    StreamingWithContent --> StreamingWithContent: reasoning event (append)
    StreamingWithContent --> Complete: reasoning_completed
    
    StreamingEmpty: Spinner + "Thinking..."<br/>No content
    StreamingWithContent: Spinner + "Thinking..."<br/>Collapsible content
    Complete: Brain + "Thinking"<br/>Collapsible content
```

**Diagram: ReasoningRenderer State Transitions**

**Implementation Details**:
- Uses `Collapsible` component from UI library
- Disabled collapse trigger when no content exists
- Renders markdown content inside collapsible area
- Special JSON handling: `content` field is wrapped in `{content: string, isComplete: boolean}` structure

**Sources:** [frontend/src/components/valuecell/renderer/reasoning-renderer.tsx:1-70](), [frontend/src/lib/agent-store.ts:210-251]()

---

### ToolCallRenderer

**Purpose**: Displays function/tool invocation information from agents, including tool name, arguments, and results.

**Props**: `ToolCallRendererProps` (inherits `BaseRendererProps`)

**Data Structure**: The `content` prop contains JSON-serialized `AgentToolCallMessage` payload:
```typescript
{
  tool_call_id: string;
  tool_name: string;
  tool_call_result?: string;
}
```

**States**:
- **Started** (`tool_call_started` event): Shows tool name and invocation
- **Completed** (`tool_call_completed` event): Shows tool result

**Sources:** [frontend/src/constants/agent.ts:66](), [frontend/src/types/agent.ts:41-48]()

---

### ReportRenderer

**Purpose**: Displays comprehensive analysis reports with the ability to open in a dedicated section view.

**Props**: `ReportRendererProps` extends `BaseRendererProps` with:
- `isActive?: boolean` - Whether this report is currently displayed in the section view
- `onOpen?: (data: string) => void` - Callback to open report in section view

**Behavior**:
- Renders report preview inline in chat thread
- Clicking triggers `onOpen` callback, managed by `MultiSectionProvider`
- When `isActive` is true, styled to indicate it's the current section view
- Multi-section type: can coexist with other reports in separate section views

**Sources:** [frontend/src/types/renderer.ts:10-12](), [frontend/src/app/agent/components/chat-conversation/chat-item-area.tsx:58-65]()

---

### ScheduledTaskRenderer

**Purpose**: Displays results from scheduled/recurring tasks that execute in the background.

**Props**: `ScheduledTaskRendererProps` (inherits `BaseRendererProps`)

**Section Behavior**: This is a **section component type** (in `AGENT_SECTION_COMPONENT_TYPE`), meaning:
- Automatically rendered in `conversation.sections.scheduled_task_result` instead of inline thread
- Each task gets its own entry in the section
- Supports multiple concurrent scheduled tasks

**Sources:** [frontend/src/constants/agent.ts:39,61]()

---

### ScheduledTaskControllerRenderer

**Purpose**: Displays controls and status for managing scheduled tasks (start, stop, configure).

**Props**: `ScheduledTaskControllerRendererProps` (inherits `BaseRendererProps`)

**Behavior**: Renders inline in chat thread, providing UI controls to interact with the scheduling system.

**Sources:** [frontend/src/constants/agent.ts:62]()

---

### ChatConversationRenderer

**Purpose**: Displays nested subagent conversations within the main chat flow.

**Props**: `ChatConversationRendererProps` (inherits `BaseRendererProps`)

**Use Case**: When an agent delegates work to a subagent, the subagent's conversation is rendered as a nested chat within the parent conversation, maintaining context and hierarchy.

**Sources:** [frontend/src/constants/agent.ts:67]()

---

### UnknownRenderer

**Purpose**: Fallback renderer for unrecognized `component_type` values, used for debugging and forward compatibility.

**Behavior**:
- Displays the raw `component_type` value
- Shows the full `ChatItem` structure in a formatted JSON view
- Helps developers identify missing renderer implementations

**Sources:** [frontend/src/components/valuecell/renderer/index.tsx:8](), [frontend/src/app/agent/components/chat-conversation/chat-item-area.tsx:67-73]()

---

## Rendering Pipeline

### SSE Event to ChatItem Transformation

The rendering pipeline begins when SSE events arrive and are processed by the agent store:

```mermaid
sequenceDiagram
    participant SSE as "SSE Stream"
    participant Store as "agent-store.ts"
    participant Process as "processSSEEvent()"
    participant Handler as "handleChatItemEvent()"
    participant ItemArea as "ChatItemArea"
    participant Map as "COMPONENT_RENDERER_MAP"
    participant Renderer as "Renderer Component"
    
    SSE->>Store: SSEData event
    Store->>Process: Forward event
    
    alt component_generator event
        Process->>Process: Extract payload.component_type
        Process->>Handler: Create ChatItem with component_type
    else reasoning event
        Process->>Process: Wrap in JSON structure
        Process->>Handler: Create ChatItem type="reasoning"
    else tool_call_started/completed
        Process->>Process: Serialize payload to JSON
        Process->>Handler: Create ChatItem type="tool_call"
    else other events
        Process->>Handler: Create ChatItem type="markdown"
    end
    
    Handler->>Handler: ensurePath() - create conversation/thread/task
    Handler->>Handler: addOrUpdateItem() - append/merge content
    
    Store->>ItemArea: Trigger re-render with updated items
    ItemArea->>Map: Lookup by item.component_type
    Map->>Renderer: Dispatch with typed props
    Renderer->>ItemArea: Return rendered React element
```

**Diagram: Complete Rendering Pipeline from SSE to UI**

**Sources:** [frontend/src/lib/agent-store.ts:169-282](), [frontend/src/app/agent/components/chat-conversation/chat-item-area.tsx:13-84]()

### Component Type Assignment Rules

The `processSSEEvent()` function assigns component types based on event type and payload structure:

| Event Type | Component Type Assigned | Logic |
|------------|------------------------|--------|
| `component_generator` | `payload.component_type` | Preserves original component type from backend |
| `reasoning` | `reasoning` | Wraps content in `{content, isComplete}` JSON |
| `reasoning_started` | `reasoning` | Creates empty reasoning item |
| `reasoning_completed` | N/A (updates existing) | Marks `isComplete: true` on existing item |
| `tool_call_started` | `tool_call` | Serializes entire payload to JSON |
| `tool_call_completed` | `tool_call` | Updates existing tool call item |
| `thread_started` | `markdown` | Default markdown rendering |
| `message_chunk` | `markdown` | Streaming markdown content |
| `message` | `markdown` | Complete markdown message |
| `task_failed` | `markdown` | Error messages as markdown |
| `plan_failed` | `markdown` | Planning errors as markdown |
| `plan_require_user_input` | `markdown` | User prompts as markdown |

**Sources:** [frontend/src/lib/agent-store.ts:173-227]()

### Section vs. Inline Rendering

The rendering location is determined by checking the component type against `AGENT_SECTION_COMPONENT_TYPE`:

```typescript
if (AGENT_SECTION_COMPONENT_TYPE.includes(componentType as SectionComponentType)) {
  const sectionTask = ensureSection(conversation, componentType as SectionComponentType, data.task_id);
  addOrUpdateItem(sectionTask, data, event);
  return; // Stops inline rendering
}
// Otherwise, render inline in thread
addOrUpdateItem(task, data, event);
```

Section components are stored in `conversation.sections[componentType]` rather than `conversation.threads[threadId].tasks[taskId]`, allowing them to be rendered in dedicated UI areas outside the main chat flow.

**Sources:** [frontend/src/lib/agent-store.ts:148-167](), [frontend/src/constants/agent.ts:39]()

---

## Creating Custom Renderers

### Step 1: Define Component Type

Add your custom type to the component type constants:

```typescript
// frontend/src/constants/agent.ts
export const AGENT_COMPONENT_TYPE = [
  "markdown",
  "reasoning",
  "tool_call",
  "subagent_conversation",
  "scheduled_task_controller",
  "custom_chart", // New type
  ...AGENT_SECTION_COMPONENT_TYPE,
  ...AGENT_MULTI_SECTION_COMPONENT_TYPE,
] as const;
```

**Sources:** [frontend/src/constants/agent.ts:45-53]()

---

### Step 2: Define Props Type

Add the props interface to the renderer types:

```typescript
// frontend/src/types/renderer.ts
export type CustomChartRendererProps = BaseRendererProps & {
  chartType: "line" | "bar";
  dataPoints: number[];
};

export type RendererPropsMap = {
  // ...existing types
  custom_chart: CustomChartRendererProps,
};
```

**Sources:** [frontend/src/types/renderer.ts:26-34]()

---

### Step 3: Implement Renderer Component

Create the renderer component following the established pattern:

```typescript
// frontend/src/components/valuecell/renderer/custom-chart-renderer.tsx
import { FC, memo } from "react";
import type { CustomChartRendererProps } from "@/types/renderer";

const CustomChartRenderer: FC<CustomChartRendererProps> = ({
  content,
  className,
}) => {
  const { chartType, dataPoints } = JSON.parse(content);
  
  return (
    <div className={className}>
      {/* Chart rendering implementation */}
    </div>
  );
};

export default memo(CustomChartRenderer);
```

**Key Patterns**:
- Use `memo()` to prevent unnecessary re-renders
- Parse `content` string if it contains JSON data
- Handle streaming states if content updates incrementally
- Apply `className` prop for consistent styling

**Sources:** [frontend/src/components/valuecell/renderer/reasoning-renderer.tsx:1-70]()

---

### Step 4: Register in Renderer Map

Add the renderer to the component map:

```typescript
// frontend/src/constants/agent.ts
import { CustomChartRenderer } from "@/components/valuecell/renderer";

export const COMPONENT_RENDERER_MAP: {
  [K in AgentComponentType]: RendererComponent<K>;
} = {
  // ...existing renderers
  custom_chart: CustomChartRenderer,
};
```

**Sources:** [frontend/src/constants/agent.ts:58-68]()

---

### Step 5: Backend Integration

Ensure your agent emits events with the correct component type:

```python
# Backend agent implementation
async def stream_custom_chart():
    yield SSEData(
        event="component_generator",
        data={
            "conversation_id": conv_id,
            "thread_id": thread_id,
            "task_id": task_id,
            "item_id": generate_id(),
            "role": "agent",
            "payload": {
                "component_type": "custom_chart",  # Must match frontend constant
                "content": json.dumps({
                    "chartType": "line",
                    "dataPoints": [1, 2, 3, 4, 5]
                })
            }
        }
    )
```

The `component_generator` event preserves the `payload.component_type` field, which the frontend uses for renderer dispatch.

**Sources:** [frontend/src/lib/agent-store.ts:175-197]()

---

## Advanced Patterns

### Streaming Content Updates

For renderers that need to handle streaming updates, implement content merging logic:

**Agent Store Merge Events**:
- `append`: Concatenates string content (used for `message_chunk`)
- `append-reasoning`: Merges JSON content fields (used for `reasoning`)
- `replace`: Replaces entire item (used for `scheduled_task_result`)

Custom renderers should structure their content to support the appropriate merge strategy.

**Sources:** [frontend/src/lib/agent-store.ts:102-141]()

---

### Multi-Section Support

To make a renderer support multiple concurrent section views:

1. Add the type to `AGENT_MULTI_SECTION_COMPONENT_TYPE`
2. Implement `onOpen` callback in renderer props
3. Use `useMultiSection()` hook in `ChatItemArea` for state management
4. Display active state with `isActive` prop

**Sources:** [frontend/src/constants/agent.ts:42](), [frontend/src/app/agent/components/chat-conversation/chat-item-area.tsx:6,14,63-65]()

---

### Performance Optimization

All built-in renderers use `memo()` to prevent unnecessary re-renders. The agent store uses `mutative` for immutable updates, ensuring React can efficiently detect changes to specific chat items without re-rendering the entire conversation tree.

**Sources:** [frontend/src/lib/agent-store.ts:1,279](), [frontend/src/components/valuecell/renderer/reasoning-renderer.tsx:69]()

---

