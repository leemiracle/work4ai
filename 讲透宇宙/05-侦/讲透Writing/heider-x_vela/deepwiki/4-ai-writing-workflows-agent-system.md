<!-- source: DeepWiki mcp.deepwiki.com · repo heider-x/vela · page 4 AI Writing Workflows & Agent System · fetched 2026-11-12 -->

# AI Writing Workflows & Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



The AI Writing Workflows and Agent System form the core intelligence layer of Vela. Unlike simple chat interfaces, Vela utilizes a structured **Workflow Engine** for long-form content generation and a **ReAct-based Agent** for interactive, tool-augmented tasks. This system bridges the gap between high-level creative intent and low-level file and database operations.

## System Overview

The intelligence system is divided into three major layers:
1.  **Workflow Layer**: Handles deterministic, multi-step writing pipelines (e.g., generating an entire book's architecture or a specific chapter draft).
2.  **Agent Layer**: Provides a conversational interface capable of autonomous reasoning and tool execution (e.g., "Analyze the character arc of John in the last three chapters").
3.  **Prompt & Context Layer**: Manages the complex assembly of project data, editor state, and RAG (Retrieval-Augmented Generation) results into LLM-ready prompts.

### Architecture Bridge: Natural Language to Code Entities

The following diagram illustrates how user intent in the "Natural Language Space" is transformed into "Code Entity Space" operations through the Agent and Workflow systems.

**Diagram: Intent Processing Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Input / Slash Command"]
    end

    subgraph "Orchestration Layer"
        IntentRouter["intent-router.ts"]
        AgentEngine["agent-engine.ts (ReAct Loop)"]
        WorkflowStore["workflow-store.ts"]
    end

    subgraph "Code Entity Space (Execution)"
        ToolRegistry["tool-registry.ts"]
        StepExecutor["StepExecutor (workflow-engine.ts)"]
        
        subgraph "Services & Repos"
            DraftRepo["DraftRepository"]
            KBShrine["KnowledgeBase (RAG)"]
            ProjectRepo["ProjectRepository"]
        end
    end

    UserIntent --> IntentRouter
    IntentRouter -- "Chat/Tool Use" --> AgentEngine
    IntentRouter -- "Run Pipeline" --> WorkflowStore
    
    AgentEngine -- "Call Tool" --> ToolRegistry
    WorkflowStore -- "Execute Step" --> StepExecutor
    
    ToolRegistry --> DraftRepo
    ToolRegistry --> KBShrine
    StepExecutor --> ProjectRepo
    StepExecutor --> DraftRepo
```
**Sources:** [src/renderer/src/services/agent/agent-engine.ts:1-20](), [src/renderer/src/services/workflow/workflow-engine.ts:1-30](), [src/renderer/src/stores/workflow-store.ts:1-50]()

---

## Workflow Engine & Writing Pipeline

The Workflow Engine is responsible for executing "Pipelines"—predefined sequences of AI tasks designed for professional novel production. It uses a `WorkflowDefinition` to describe stages and a `StepExecutor` to handle individual LLM calls or file operations.

Major workflows include:
*   **Architecture Generation**: Creating the "Skeleton" of a novel (Worldview, Plot Summary).
*   **Directory Generation**: Expanding the architecture into a detailed chapter list.
*   **Chapter Creation**: The core drafting pipeline involving `generate-draft`, `refine-draft`, and `review-chapter`.
*   **Post-Processing**: A three-tier pipeline (Rewrite → Refine → Review) to ensure high-quality output.

For details, see [Workflow Engine & Writing Pipeline](#4.1).

**Sources:** [README.md:60-71](), [src/renderer/src/services/workflow/workflow-engine.ts:10-100]()

---

## Agent Engine & Tool System

The Agent System is a conversational interface powered by a **ReAct (Reasoning + Acting)** loop. Instead of just replying with text, the Agent can decide to use tools to interact with the IDE.

Key components:
*   **ReAct Loop**: Implemented in `agent-engine.ts`, it parses `<tool_call>` XML tags from LLM responses and executes the corresponding TypeScript functions.
*   **Tool Registry**: A collection of capabilities exposed to the AI, such as `read-architecture`, `search-knowledge` (RAG), and `write-file`.
*   **Intent Router**: Intercepts user messages to identify slash commands (e.g., `/generate`) or @mentions.

For details, see [Agent Engine & Tool System](#4.2).

**Sources:** [src/renderer/src/services/agent/agent-engine.ts:50-150](), [src/renderer/src/services/agent/tool-registry.ts:1-50]()

---

## Prompt System & Context Builder

High-quality AI writing requires immense context. Vela uses a multi-level context injection strategy to ensure the LLM "understands" the current state of the book.

**Context Levels:**
| Level | Name | Source | Description |
| :--- | :--- | :--- | :--- |
| **L0** | Project Context | `project_core` Table | Global worldview, tone, and core plot. |
| **L1** | Editor Awareness | `editor-store.ts` | The currently open chapter and cursor position. |
| **L2** | Tool-Fetched | `vector-store.ts` | Semantic search results from the RAG knowledge base. |

Vela also uses a custom `vela-protocol.ts` pseudo-URL scheme (e.g., `vela://draft/current`) to reference internal assets within prompts.

For details, see [Prompt System & Context Builder](#4.3).

**Sources:** [src/renderer/src/services/agent/context-builder.ts:1-40](), [src/renderer/src/services/agent/prompt-builder.ts:1-30]()

---

## Data Flow: From Intent to Draft

The following diagram tracks how a "Chapter Draft" is produced through the coordination of these systems.

**Diagram: Chapter Drafting Data Flow**
```mermaid
sequenceDiagram
    participant UI as ChapterCreationDialog
    participant WS as workflow-store.ts
    participant WE as workflow-engine.ts
    participant PB as ChapterPromptBuilder
    participant LLM as LLMProvider (Main Process)
    participant DB as DraftRepository (SQLite)

    UI->>WS: startWorkflow("chapter_creation", params)
    WS->>WE: execute(step: "generate-draft")
    WE->>PB: buildPrompt(chapterId, context)
    PB-->>WE: Full Prompt (L0 + L1 + L2)
    WE->>LLM: llm:generate-stream
    LLM-->>WE: Text Stream
    WE->>DB: saveDraft(content)
    WE->>WS: updateStepStatus("completed")
    WS-->>UI: Workflow Finished
```
**Sources:** [src/renderer/src/services/workflow/workflow-engine.ts:150-250](), [src/renderer/src/stores/workflow-store.ts:80-120](), [src/renderer/src/services/agent/prompt-builder.ts:50-80]()

---

## Child Pages
*   [Workflow Engine & Writing Pipeline](#4.1)
*   [Agent Engine & Tool System](#4.2)
*   [Prompt System & Context Builder](#4.3)

---

