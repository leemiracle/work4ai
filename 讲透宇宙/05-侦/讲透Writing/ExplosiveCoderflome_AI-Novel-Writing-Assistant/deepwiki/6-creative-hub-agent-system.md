<!-- source: DeepWiki mcp.deepwiki.com · repo ExplosiveCoderflome/AI-Novel-Writing-Assistant · page 6 Creative Hub & Agent System · fetched 2026-11-12 -->

# Creative Hub & Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/pages/creativeHub/CreativeHubPage.tsx
- client/src/pages/creativeHub/components/CreativeHubTurnSummaryCard.tsx
- client/src/pages/creativeHub/hooks/useCreativeHubRuntime.ts
- client/src/pages/creativeHub/lib/creativeHubSyntheticMessages.ts
- client/src/pages/creativeHub/lib/plannerLabels.ts
- docs/wiki/workflows/quality-debt-attribution.md
- server/src/agents/planner/parser.ts
- server/src/agents/planner/utils.ts
- server/src/agents/runtime/answerComposer.ts
- server/src/agents/tools/bookAnalysisToolSchemas.ts
- server/src/agents/tools/bookAnalysisTools.ts
- server/src/agents/tools/worldToolSchemas.ts
- server/src/agents/tools/worldTools.ts
- server/src/agents/types.ts
- server/src/creativeHub/CreativeHubService.ts
- server/src/creativeHub/creativeHubTurnSummary.ts
- server/src/prompting/prompts/storyWorldSlice/storyWorldSlice.prompts.ts
- server/tests/planner.test.js
- server/tests/runtime.test.js
- shared/types/creativeHub.ts

</details>



The **Creative Hub** is the central conversational interface of the AI Novel Writing Assistant, powered by a multi-agent architecture. Unlike the structured pipelines of the Novel Director, the Creative Hub allows for natural language interaction, diagnostic reasoning, and flexible tool execution. It translates user intent into actionable plans, executes them through a registry of specialized tools, and maintains a collaborative dialogue for novel co-creation.

## System Architecture

The system follows a "Plan-Execute-Compose" lifecycle. When a user sends a message, the **Intent Planner** first identifies the underlying goal and required context. This plan is then handed to the **Agent Runtime**, which orchestrates tool calls (e.g., fetching chapter content, generating world axioms). Finally, the **Answer Composer** generates a grounded response.

### Logic Flow: Natural Language to Code Execution

The following diagram illustrates how a user's natural language request is transformed into specific code entities and executed.

```mermaid
graph TD
    User["User Input (Natural Language)"] --> Parser["parseIntentWithLLM()"]
    
    subgraph "Intent Planner Space"
        Parser --> Intent["StructuredIntent Object"]
        Intent --> Compiler["compileIntentToPlan()"]
        Compiler --> Plan["AgentPlan (Actions + Risk Level)"]
    end

    subgraph "Code Entity Space (Agent Runtime)"
        Plan --> Runtime["AgentRuntime.run()"]
        Runtime --> ToolRegistry["toolRegistry (AgentToolName)"]
        ToolRegistry --> ListNovels["list_novels"]
        ToolRegistry --> CreateNovel["create_novel"]
        ToolRegistry --> ProduceNovel["produce_novel (Macro)"]
        ToolRegistry --> WriteChapter["write_chapter"]
        ToolRegistry --> AuditContinuity["audit_chapter_continuity"]
    end

    subgraph "Response Generation"
        Runtime --> Results["ToolExecutionResult[]"]
        Results --> Composer["composeAssistantMessage()"]
        Composer --> UI["CreativeHubPage (Synthetic Messages)"]
    end

    style Parser stroke-dasharray: 5 5
    style ToolRegistry stroke-width: 2px
```

**Sources:** [server/src/agents/planner/parser.ts:11-23](), [server/src/agents/types.ts:7-57](), [server/src/agents/runtime/answerComposer.ts:1-19](), [server/src/agents/tools/bookAnalysisTools.ts:154-175]()

---

## 6.1 Intent Planner & Compiler

The **Intent Planner** is the "brain" of the conversational system. It uses a specialized LLM prompt (`plannerIntentPrompt`) via `parseIntentWithLLM` to parse raw text into a `StructuredIntent` object. This object captures the identified `AgentIntentName`, confidence scores, and extracted parameters like `chapterSelectors` or `novelTitle`.

The **Compiler** (`compileIntentToPlan`) then maps these intents to a sequence of `PlannedAction` steps. A key feature is the `produce_novel` macro, which expands a single user request into a 10-step production chain including `create_novel`, `generate_world_for_novel`, `generate_novel_characters`, and `queue_pipeline_run`. It also utilizes an `INTENT_ALIAS_MAP` to normalize various user phrasings to standard internal intents.

For details, see [Intent Planner & Compiler](#6.1).

**Sources:** [server/src/agents/planner/parser.ts:11-23](), [server/src/agents/types.ts:109-149](), [server/tests/planner.test.js:198-225](), [server/src/agents/planner/utils.ts:4-62]()

---

## 6.2 Agent Runtime & Tool Registry

The **Agent Runtime** is responsible for the safe execution of the plan. It manages a `toolRegistry` containing over 50 specialized tools categorized by domain. These include `novelTools`, `worldTools` (e.g., `bind_world_to_novel`), and `bookAnalysisTools` (e.g., `audit_chapter_continuity`).

The runtime enforces an **Approval Policy**: high-risk actions trigger an `approval_gate` interrupt. The final output is generated by the `answerComposer`, which constructs "Grounding Facts" from `ToolExecutionResult` summaries to ensure the LLM's response is factually accurate to the database state. For collaborative intents, it uses `composeCollaborativeAnswer` to offer options or ask for missing information.

For details, see [Agent Runtime & Tool Registry](#6.2).

### Agent Tool Interaction Map

| Tool Category | Key Code Entities (AgentToolName) | Purpose |
| :--- | :--- | :--- |
| **Workspace** | `list_novels`, `select_novel_workspace` | Manage active project context. |
| **World** | `bind_world_to_novel`, `list_worlds` | Manage world-novel associations. |
| **Production** | `queue_pipeline_run`, `produce_novel` | Trigger automated writing pipelines. |
| **Analysis** | `audit_chapter_continuity`, `list_book_analyses` | Diagnostic and structural checks. |
| **Inspection** | `get_chapter_content`, `get_novel_context` | Retrieve novel data for grounding. |

**Sources:** [server/src/agents/types.ts:8-68](), [server/src/agents/runtime/answerComposer.ts:36-55](), [server/src/agents/tools/worldTools.ts:63-80](), [server/src/agents/tools/bookAnalysisTools.ts:18-30]()

---

## 6.3 Creative Hub UI

The **Creative Hub UI** (`CreativeHubPage`) provides a specialized chat interface. it uses the `useCreativeHubRuntime` hook to manage the lifecycle of a `CreativeHubThread`, including message history and streaming updates.

The interface supports **Synthetic Messages**, which are non-conversational UI elements injected into the chat stream via `buildRunArtifactMessages`:
- **Turn Summary:** A `creative_hub_turn_summary` card showing the results of an agent's turn.
- **Debug Trace:** A technical log of tool calls (`creative_hub_tool_call`) and results (`creative_hub_tool_result`).
- **Approval Gate:** An interactive prompt for confirming high-risk actions.

The UI also manages **Resource Binding** (`CreativeHubResourceBinding`), ensuring that if a user opens the Hub from a specific novel or world, the context is automatically applied to the session.

For details, see [Creative Hub UI](#6.3).

```mermaid
graph LR
    subgraph "Frontend Components"
        Page["CreativeHubPage.tsx"]
        Runtime["useCreativeHubRuntime.ts"]
        Sidebar["CreativeHubSidebar.tsx"]
        Synth["creativeHubSyntheticMessages.ts"]
    end

    subgraph "Data Binding"
        Params["URLSearchParams (novelId, worldId)"]
        Binding["CreativeHubResourceBinding"]
    end

    subgraph "Message Types"
        Msg["Standard Chat Message"]
        Summary["turn_summary"]
        Trace["debug_trace"]
    end

    Page --> Runtime
    Page --> Sidebar
    Runtime --> Synth
    Params --> Binding
    Binding --> Page
    Synth --> Summary
    Synth --> Trace
```

**Sources:** [client/src/pages/creativeHub/CreativeHubPage.tsx:31-44](), [client/src/pages/creativeHub/lib/creativeHubSyntheticMessages.ts:35-85](), [client/src/pages/creativeHub/lib/creativeHubSyntheticMessages.ts:189-208](), [shared/types/creativeHub.ts]()

---

