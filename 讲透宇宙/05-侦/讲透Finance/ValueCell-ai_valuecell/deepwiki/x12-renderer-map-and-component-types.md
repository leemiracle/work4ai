<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page Renderer Map and Component Types · fetched 2026-11-12 -->

# Renderer Map and Component Types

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



This document explains the dynamic component rendering system used in the ValueCell frontend to display different types of agent responses. It covers the `COMPONENT_RENDERER_MAP`, the `AgentComponentType` type system, and how SSE events are mapped to specific React components for rendering. For information about SSE event processing and store updates, see [Agent Store and Event Processing](#4.2.2). For details on individual renderer implementations, see [Custom Renderers](#4.4.2).

---

## Component Type System

The frontend defines a strict type system for categorizing different kinds of agent output. All renderable content is assigned an `AgentComponentType`, which determines which React component will render it.

### Component Type Hierarchy

The component types are organized into three categories:

| Category | Types | Purpose |
|----------|-------|---------|
| **Section Components** | `scheduled_task_result` | Components rendered in separate sections outside main conversation thread |
| **Multi-Section Components** | `report` | Components that can be expanded into dedicated full-screen sections |
| **Regular Components** | `markdown`, `reasoning`, `tool_call`, `subagent_conversation`, `scheduled_task_controller` | Standard inline components rendered within the conversation flow |

```mermaid
graph TB
    AgentComponentType["AgentComponentType<br/>(Union Type)"]
    
    AgentComponentType --> SectionType["AGENT_SECTION_COMPONENT_TYPE"]
    AgentComponentType --> MultiSectionType["AGENT_MULTI_SECTION_COMPONENT_TYPE"]
    AgentComponentType --> RegularType["Regular Types"]
    
    SectionType --> ScheduledTask["scheduled_task_result"]
    
    MultiSectionType --> Report["report"]
    
    RegularType --> Markdown["markdown"]
    RegularType --> Reasoning["reasoning"]
    RegularType --> ToolCall["tool_call"]
    RegularType --> SubAgent["subagent_conversation"]
    RegularType --> ScheduledController["scheduled_task_controller"]
    
    ScheduledTask --> SectionStorage["Stored in<br/>conversation.sections"]
    Report --> MultiSectionUI["Opens dedicated<br/>full-screen view"]
    Markdown --> InlineRender["Rendered inline<br/>in chat thread"]
    Reasoning --> InlineRender
    ToolCall --> InlineRender
    SubAgent --> InlineRender
    ScheduledController --> InlineRender
```

**Sources:** [frontend/src/constants/agent.ts:38-53](), [frontend/src/types/agent.ts:95-99]()

### Type Definitions

The component type constants are defined as readonly tuples to ensure type safety:

```typescript
// Section components - rendered outside main thread
export const AGENT_SECTION_COMPONENT_TYPE = ["scheduled_task_result"] as const;

// Multi-section components - can open in dedicated view
export const AGENT_MULTI_SECTION_COMPONENT_TYPE = ["report"] as const;

// All component types combined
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

The `AgentComponentType` is then extracted as a union type: `type AgentComponentType = (typeof AGENT_COMPONENT_TYPE)[number]`.

**Sources:** [frontend/src/constants/agent.ts:38-53](), [frontend/src/types/agent.ts:99]()

---

## Renderer Map Architecture

The `COMPONENT_RENDERER_MAP` is a strongly-typed mapping from component types to their corresponding React components. This architecture enables type-safe, dynamic component rendering based on SSE event data.

### Type-Safe Renderer Mapping

```mermaid
graph LR
    Map["COMPONENT_RENDERER_MAP"]
    
    Map --> |"scheduled_task_result"| STR["ScheduledTaskRenderer"]
    Map --> |"scheduled_task_controller"| STC["ScheduledTaskControllerRenderer"]
    Map --> |"report"| RR["ReportRenderer"]
    Map --> |"reasoning"| ReasonR["ReasoningRenderer"]
    Map --> |"markdown"| MR["MarkdownRenderer"]
    Map --> |"tool_call"| TCR["ToolCallRenderer"]
    Map --> |"subagent_conversation"| CCR["ChatConversationRenderer"]
    
    Props["RendererPropsMap<T>"] --> STR
    Props --> STC
    Props --> RR
    Props --> ReasonR
    Props --> MR
    Props --> TCR
    Props --> CCR
    
    Generic["RendererComponent<T>"] -.->|"Type constraint"| Map
```

**Sources:** [frontend/src/constants/agent.ts:58-68](), [frontend/src/types/renderer.ts:1-43]()

### Renderer Props Type System

Each component type has specific props defined through `RendererPropsMap`:

| Component Type | Props Type | Required Props |
|----------------|------------|----------------|
| `scheduled_task_result` | `ScheduledTaskRendererProps` | `content`, optional `className`, `onOpen` |
| `scheduled_task_controller` | `ScheduledTaskControllerRendererProps` | `content`, optional `className`, `onOpen` |
| `report` | `ReportRendererProps` | `content`, optional `className`, `onOpen`, `isActive` |
| `reasoning` | `ReasoningRendererProps` | `content`, optional `className`, `onOpen`, `isComplete` |
| `markdown` | `MarkdownRendererProps` | `content`, optional `className`, `onOpen` |
| `tool_call` | `ToolCallRendererProps` | `content`, optional `className`, `onOpen` |
| `subagent_conversation` | `ChatConversationRendererProps` | `content`, optional `className`, `onOpen` |

The generic `RendererComponent<T>` type ensures that when accessing `COMPONENT_RENDERER_MAP[componentType]`, TypeScript automatically infers the correct props type:

```typescript
export type RendererComponent<T extends AgentComponentType> = FC<
  RendererPropsMap[T]
>;
```

This enables compile-time verification that each renderer receives the correct props.

**Sources:** [frontend/src/types/renderer.ts:4-43]()

---

## Component Type Assignment

Component types are assigned to chat items based on SSE events during the event processing phase. The mapping logic resides in `processSSEEvent` within the agent store.

### Event-to-Component-Type Mapping

```mermaid
graph TD
    SSE["SSE Event"]
    
    SSE --> CompGen{"event ==<br/>'component_generator'"}
    SSE --> MsgChunk{"event ==<br/>'message_chunk'"}
    SSE --> Reasoning{"event ==<br/>'reasoning'"}
    SSE --> ToolStart{"event ==<br/>'tool_call_started'"}
    SSE --> ToolComp{"event ==<br/>'tool_call_completed'"}
    SSE --> Other["Other events<br/>(thread_started,<br/>message, etc.)"]
    
    CompGen -->|"Use payload.<br/>component_type"| CompType["Preserve original<br/>component_type"]
    MsgChunk --> Markdown1["component_type:<br/>'markdown'"]
    Reasoning --> ReasonType["component_type:<br/>'reasoning'"]
    ToolStart --> ToolType["component_type:<br/>'tool_call'"]
    ToolComp --> ToolType
    Other --> Markdown2["component_type:<br/>'markdown'"]
    
    CompType --> Store["Store in<br/>AgentConversationsStore"]
    Markdown1 --> Store
    ReasonType --> Store
    ToolType --> Store
    Markdown2 --> Store
```

**Sources:** [frontend/src/lib/agent-store.ts:169-272]()

### Event Processing Logic

The `processSSEEvent` function implements the following assignment rules:

1. **component_generator events**: Preserve the `component_type` from the payload
   - Used for: `scheduled_task_result`, `subagent_conversation`, `report`
   - Path: [frontend/src/lib/agent-store.ts:175-197]()

2. **reasoning events**: Assigned `component_type: "reasoning"`
   - Includes streaming content wrapped in JSON with `isComplete` flag
   - Path: [frontend/src/lib/agent-store.ts:210-226]()

3. **tool_call events**: Assigned `component_type: "tool_call"`
   - Payload is serialized as JSON string
   - Path: [frontend/src/lib/agent-store.ts:253-267]()

4. **Default events**: Assigned `component_type: "markdown"`
   - Includes: `thread_started`, `message_chunk`, `message`, error events
   - Path: [frontend/src/lib/agent-store.ts:200-208]()

### Section Assignment

Components with section types are automatically routed to `conversation.sections` instead of `conversation.threads`:

```typescript
const componentType = data.component_type;
if (
  componentType &&
  AGENT_SECTION_COMPONENT_TYPE.includes(componentType as SectionComponentType)
) {
  const sectionTask = ensureSection(
    conversation,
    componentType as SectionComponentType,
    data.task_id,
  );
  addOrUpdateItem(sectionTask, data, event);
  return;
}
```

This enables separate rendering of section components outside the main conversation flow.

**Sources:** [frontend/src/lib/agent-store.ts:143-167]()

---

## Rendering Dispatch

The rendering dispatch logic in `ChatItemArea` uses the `COMPONENT_RENDERER_MAP` to dynamically select and render the appropriate component for each chat item.

### Dispatch Flow Diagram

```mermaid
sequenceDiagram
    participant Store as "AgentConversationsStore"
    participant ThreadArea as "ChatThreadArea"
    participant ItemArea as "ChatItemArea"
    participant Map as "COMPONENT_RENDERER_MAP"
    participant Renderer as "RendererComponent"
    
    Store->>ThreadArea: "Pass threads"
    ThreadArea->>ThreadArea: "Iterate threads"
    ThreadArea->>ThreadArea: "Iterate tasks"
    ThreadArea->>ItemArea: "Pass task.items[]"
    
    ItemArea->>ItemArea: "Iterate items"
    ItemArea->>ItemArea: "Extract item.component_type"
    ItemArea->>Map: "Lookup renderer<br/>by component_type"
    Map-->>ItemArea: "Return RendererComponent<T>"
    
    alt component_type is markdown, tool_call, etc.
        ItemArea->>Renderer: "Render with content prop"
    else component_type is reasoning
        ItemArea->>ItemArea: "Parse JSON content"
        ItemArea->>Renderer: "Render with content<br/>and isComplete"
    else component_type is report
        ItemArea->>Renderer: "Render with content,<br/>onOpen, isActive"
    else unknown component_type
        ItemArea->>Renderer: "Render UnknownRenderer"
    end
    
    Renderer-->>ItemArea: "React elements"
    ItemArea-->>ThreadArea: "Rendered items"
```

**Sources:** [frontend/src/app/agent/components/chat-conversation/chat-item-area.tsx:1-84](), [frontend/src/app/agent/components/chat-conversation/chat-thread-area.tsx:1-49]()

### Dispatch Implementation

The dispatch logic in `ChatItemArea` uses a switch statement with type-safe renderer selection:

```typescript
const RendererComponent = COMPONENT_RENDERER_MAP[item.component_type];

if (!item.payload) return null;
switch (item.component_type) {
  case "markdown":
  case "tool_call":
  case "subagent_conversation":
  case "scheduled_task_controller":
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

  case "report":
    return (
      <RendererComponent
        content={item.payload.content}
        onOpen={() => openSection(item)}
        isActive={currentSection?.item_id === item.item_id}
      />
    );

  default:
    return <UnknownRenderer item={item} content={item.payload.content} />;
}
```

TypeScript automatically infers that `RendererComponent` has the correct props type based on `item.component_type`, enabling compile-time type checking.

**Sources:** [frontend/src/app/agent/components/chat-conversation/chat-item-area.tsx:36-75]()

### Type Safety Benefits

The renderer map architecture provides several type safety guarantees:

1. **Exhaustive checking**: If a new component type is added to `AgentComponentType`, TypeScript will error unless a corresponding renderer is added to the map
2. **Props validation**: Each renderer receives only the props defined in its `RendererPropsMap` entry
3. **Compile-time verification**: Invalid prop combinations are caught at compile time rather than runtime
4. **Autocomplete support**: IDEs provide autocomplete for available props when implementing renderers

This type system ensures that as the application evolves, component rendering remains consistent and error-free.

**Sources:** [frontend/src/types/renderer.ts:22-43](), [frontend/src/constants/agent.ts:58-68]()

---

