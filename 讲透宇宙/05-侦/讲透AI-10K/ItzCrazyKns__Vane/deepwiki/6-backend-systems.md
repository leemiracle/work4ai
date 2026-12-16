<!-- source: DeepWiki mcp.deepwiki.com · repo ItzCrazyKns/Vane · page 6 Backend Systems · fetched 2026-11-19 -->

# Backend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/agents/search/classifier.ts](src/lib/agents/search/classifier.ts)
- [src/lib/agents/search/researcher/actions/registry.ts](src/lib/agents/search/researcher/actions/registry.ts)
- [src/lib/agents/search/researcher/index.ts](src/lib/agents/search/researcher/index.ts)
- [src/lib/agents/search/types.ts](src/lib/agents/search/types.ts)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Vane's backend systems, which implement the core server-side logic for AI-powered search and chat. The backend systems reside primarily in `src/lib/` and handle query processing, research orchestration, model integration, and data persistence.

This page covers the overall backend architecture and key components. For specific subsystems, see:
- Search orchestration details: [Search Agent](#6.1)
- Research tools and actions: [Researcher and Research Actions](#6.2)
- LLM and embedding abstractions: [Model Abstractions](#6.3)
- Search engine integration: [SearXNG Integration](#6.4)
- Database schema and storage: [Database Schema and Migrations](#6.5)

For API endpoint specifications, see [API Reference](#4). For client-side components, see [Frontend Components](#5).

Sources: [src/app/api/chat/route.ts:4-11](), [src/lib/agents/search/index.ts:1-12]()

---

## Backend Directory Structure

The backend logic is organized under `src/lib/` with the following key directories:

| Directory | Purpose | Key Components |
|-----------|---------|----------------|
| `agents/search/` | Search agent orchestration | `SearchAgent`, `classify`, `Researcher`, `Writer` |
| `agents/search/researcher/actions/` | Research tools/actions | `ActionRegistry`, `ResearchAction` interface |
| `agents/search/widgets/` | Contextual data widgets | `WidgetExecutor`, Weather, Stocks |
| `models/` | Model abstractions | `BaseLLM`, `BaseEmbedding`, `ModelRegistry` |
| `db/` | Database operations | Schema, Drizzle ORM, Migrations |
| `session/` | Real-time event streaming | `SessionManager` |

Sources: [src/lib/agents/search/types.ts:1-123](), [src/app/api/chat/route.ts:1-11]()

---

## Backend System Architecture

The following diagram maps the backend components to their locations in the codebase:

```mermaid
graph TB
    subgraph "src/lib/agents/search/"
        SearchAgent["SearchAgent<br/>(index.ts)"]
        Classifier["classify<br/>(classifier.ts)"]
        Researcher["Researcher<br/>(researcher/index.ts)"]
    end
    
    subgraph "src/lib/agents/search/researcher/actions/"
        ActionRegistry["ActionRegistry<br/>(registry.ts)"]
    end
    
    subgraph "src/lib/agents/search/widgets/"
        WidgetExecutor["WidgetExecutor<br/>(index.ts)"]
    end
    
    subgraph "src/lib/models/"
        ModelRegistry["ModelRegistry<br/>(registry.ts)"]
        BaseLLM["BaseLLM<br/>(base/llm.ts)"]
        BaseEmbedding["BaseEmbedding<br/>(base/embedding.ts)"]
    end
    
    subgraph "src/lib/"
        SessionManager["SessionManager<br/>(session.ts)"]
        DB["Database<br/>(db/schema.ts)"]
    end
    
    SearchAgent --> Classifier
    SearchAgent --> Researcher
    SearchAgent --> WidgetExecutor
    SearchAgent --> SessionManager
    
    Researcher --> ActionRegistry
    
    Classifier --> BaseLLM
    Researcher --> BaseLLM
    WidgetExecutor --> BaseLLM
    
    ModelRegistry --> BaseLLM
    ModelRegistry --> BaseEmbedding
    
    SessionManager --> DB
```

**Backend Component Map**

This diagram shows the physical organization of backend components and their dependencies. `SearchAgent` orchestrates the overall pipeline, delegating to `classify`, `Researcher`, and `WidgetExecutor`. The `ActionRegistry` manages research tools. All components use `SessionManager` for real-time updates and `ModelRegistry` for LLM/embedding access.

Sources: [src/lib/agents/search/index.ts:1-13](), [src/lib/agents/search/types.ts:1-123]()

---

## Request Flow Through Backend Systems

When a chat request arrives at `POST /api/chat`, it flows through the backend in three distinct phases:

```mermaid
sequenceDiagram
    participant API as "POST /api/chat"
    participant SearchAgent as "SearchAgent.searchAsync()"
    participant Classifier as "classify()"
    participant Researcher as "Researcher.research()"
    participant ActionRegistry as "ActionRegistry"
    participant Session as "SessionManager"
    participant LLM as "BaseLLM"
    
    API->>SearchAgent: "searchAsync(session, input)"
    
    Note over SearchAgent,Classifier: Phase 1: Classification
    SearchAgent->>Classifier: "classify(query, history)"
    Classifier->>LLM: "generateObject() with schema"
    LLM-->>Classifier: "ClassifierOutput"
    Classifier-->>SearchAgent: "{skipSearch, standaloneFollowUp}"
    
    Note over SearchAgent,ActionRegistry: Phase 2: Research (if needed)
    SearchAgent->>Researcher: "research(session, input)"
    Researcher->>ActionRegistry: "getAvailableActionTools()"
    
    loop "Until done or maxIterations"
        Researcher->>LLM: "streamText() with tools"
        LLM-->>Researcher: "ToolCall[]"
        Researcher->>ActionRegistry: "executeAll(toolCalls)"
        ActionRegistry->>Session: "emitBlock() / updateBlock()"
        ActionRegistry-->>Researcher: "ActionOutput[]"
    end
    
    Researcher-->>SearchAgent: "ResearcherOutput"
    
    Note over SearchAgent,LLM: Phase 3: Answer Generation
    SearchAgent->>LLM: "streamText() with writerPrompt"
    
    loop "For each chunk"
        LLM-->>SearchAgent: "Content chunk"
        SearchAgent->>Session: "updateBlock(textBlock)"
    end
    
    SearchAgent->>Session: "emit('end')"
```

**Backend Request Processing Flow**

This sequence diagram illustrates the three-phase pipeline implemented in [src/lib/agents/search/index.ts:14-190](). The `SearchAgent.searchAsync()` method coordinates classification, research, and writing phases. The `Researcher` uses an iterative loop where an LLM calls research actions via `ActionRegistry.executeAll()`, with each action updating the `SessionManager` for real-time UI feedback.

Sources: [src/lib/agents/search/index.ts:14-190](), [src/lib/agents/search/researcher/index.ts:9-222]()

---

## Classification System

The `classify` function analyzes each query to determine the search strategy before any research begins. It produces a `ClassifierOutput` that controls the subsequent research phase.

### ClassifierOutput Structure

```typescript
// From src/lib/agents/search/types.ts:52-63
export type ClassifierOutput = {
  classification: {
    skipSearch: boolean;
    personalSearch: boolean;
    academicSearch: boolean;
    discussionSearch: boolean;
    showWeatherWidget: boolean;
    showStockWidget: boolean;
    showCalculationWidget: boolean;
  };
  standaloneFollowUp: string;
};
```

The classifier:
1. Determines if research is needed (`skipSearch` flag).
2. Identifies which search sources to enable.
3. Decides which widgets should execute (`showWeatherWidget`, etc.).
4. Rewrites the query into a `standaloneFollowUp` form.

Sources: [src/lib/agents/search/types.ts:52-63](), [src/lib/agents/search/classifier.ts:37-53]()

---

## Research System Architecture

The research system implements an agentic pattern where the `Researcher` orchestrates multiple research tools through the `ActionRegistry`.

### Optimization Modes and Iteration Limits

The `Researcher` adjusts its maximum iterations based on the `mode` provided in the configuration:

| Mode | Max Iterations | Strategy |
|------|----------------|----------|
| `speed` | 2 | Fast, single-shot research |
| `balanced` | 6 | Standard iterative research |
| `quality` | 25 | Deep, multi-step investigation |

Sources: [src/lib/agents/search/researcher/index.ts:15-20]()

### ActionRegistry Pattern

The `ActionRegistry` provides a plugin-like architecture for research tools. Each tool must implement the `ResearchAction` interface.

```typescript
// From src/lib/agents/search/types.ts:102-123
export interface ResearchAction<
  TSchema extends z.ZodObject<any> = z.ZodObject<any>,
> {
  name: string;
  schema: z.ZodObject<any>;
  getToolDescription: (config: { mode: SearchAgentConfig['mode'] }) => string;
  getDescription: (config: { mode: SearchAgentConfig['mode'] }) => string;
  enabled: (config: {
    classification: ClassifierOutput;
    fileIds: string[];
    mode: SearchAgentConfig['mode'];
    sources: SearchSources[];
  }) => boolean;
  execute: (
    params: z.infer<TSchema>,
    additionalConfig: AdditionalConfig & {
      researchBlockId: string;
      fileIds: string[];
      mode: SearchAgentConfig['mode'];
    },
  ) => Promise<ActionOutput>;
}
```

The registry handles:
- **Filtering**: Only returning tools `enabled` for the current classification [src/lib/agents/search/researcher/actions/registry.ts:22-31]().
- **Tool Conversion**: Converting actions to LLM tool definitions [src/lib/agents/search/researcher/actions/registry.ts:33-46]().
- **Execution**: Orchestrating parallel execution of tool calls [src/lib/agents/search/researcher/actions/registry.ts:82-104]().

Sources: [src/lib/agents/search/researcher/actions/registry.ts:11-105](), [src/lib/agents/search/types.ts:102-123]()

---

## Researcher Iteration Loop

The `Researcher.research()` method implements an iterative agentic loop. It continues until the LLM calls the `done` tool, no tool calls are returned, or the maximum iteration count is reached [src/lib/agents/search/researcher/index.ts:150-156]().

Key steps in the loop:
1. **Reasoning Preamble**: Captures the LLM's plan using the `__reasoning_preamble` tool call and updates the UI [src/lib/agents/search/researcher/index.ts:88-135]().
2. **Tool Execution**: Executes multiple tools in parallel via `ActionRegistry.executeAll` [src/lib/agents/search/researcher/index.ts:164-171]().
3. **Deduplication**: After the loop, search findings are filtered and merged by URL to ensure unique citations [src/lib/agents/search/researcher/index.ts:189-208]().

Sources: [src/lib/agents/search/researcher/index.ts:59-183](), [src/lib/agents/search/researcher/index.ts:189-208]()

---

## Session Management and Data Persistence

### SessionManager
The `SessionManager` handles real-time event streaming. It allows agents to "emit" blocks (research steps, sources, text) which are then streamed to the client via SSE [src/app/api/chat/route.ts:159-211]().

### Database Persistence
Vane uses SQLite with Drizzle ORM to persist chat history.
- **Chat Creation**: Ensures a chat record exists when a new message starts [src/app/api/chat/route.ts:71-101]().
- **Message Updates**: The `SearchAgent` updates message status and response blocks in the `messages` table upon completion [src/lib/agents/search/index.ts:176-188]().

Sources: [src/app/api/chat/route.ts:153-211](), [src/lib/agents/search/index.ts:14-53](), [src/lib/agents/search/index.ts:176-188]()

---

## Model Abstractions

The backend interacts with AI models through provider-agnostic base classes:
- **BaseLLM**: Handles text streaming and object generation [src/lib/agents/search/types.ts:12]().
- **BaseEmbedding**: Handles vector generation for search [src/lib/agents/search/types.ts:13]().
- **ModelRegistry**: Dynamically loads the correct provider implementation based on user configuration [src/app/api/chat/route.ts:128-136]().

For details, see [Model Abstractions](#6.3).

Sources: [src/lib/agents/search/types.ts:1-16](), [src/app/api/chat/route.ts:128-136]()

---

## Summary

The Vane backend is a structured, agentic system designed for high-quality information retrieval. It utilizes:
- **A 3-Phase Pipeline**: Classification -> Research -> Writing.
- **Agentic Loop**: Iterative tool use with reasoning preambles.
- **Streaming Architecture**: Real-time UI updates via `SessionManager`.
- **Abstracted Models**: Decoupling logic from specific AI providers.

For implementation details on specific subsystems, see the child pages in this section.

---

