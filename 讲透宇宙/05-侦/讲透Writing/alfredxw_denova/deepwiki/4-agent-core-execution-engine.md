<!-- source: DeepWiki mcp.deepwiki.com · repo alfredxw/denova · page 4 Agent Core & Execution Engine · fetched 2026-11-12 -->

# Agent Core & Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- agent/capability_state.go
- agent/definition_engine.go
- agent/definition_engine_admission.go
- agent/definition_engine_context.go
- agent/goal.go
- agent/goal/evaluation.go
- agent/goal/goaltest/contract.go
- agent/goal/standard.go
- agent/goal/standard_test.go
- agent/goal_custom_test.go
- agent/interaction.go
- agent/interaction_test.go
- agent/tool_arguments.go
- agent/tools/ask_tool.go
- agent/tools/ask_tool_test.go
- agent/tools/schema_contract_test.go
- agent/tools/task_local_executor_interaction_test.go
- docs/agent-prompt-architecture-audit.md
- internal/api/handlers/handler_skills.go
- internal/app/agent_turn_recovery.go
- internal/app/interactive/conversation.go
- internal/app/interactive_agent_cycle.go
- web/src/features/agents/AgentsView.tsx
- web/src/features/skills/SkillsView.test.tsx
- web/src/features/skills/SkillsView.tsx
- web/src/i18n/locales/en-US/skills.ts
- web/src/i18n/locales/zh-CN/skills.ts
- web/src/lib/api-client/skills.ts

</details>



The **Agent Core** is a provider-neutral execution framework located in the `agent` Go module. It manages the full lifecycle of an agent run, from context assembly and tool orchestration to interaction handling and state persistence. By decoupling the agent logic from specific LLM providers (e.g., Anthropic, OpenAI), Denova ensures a consistent execution environment regardless of the underlying model.

### System Architecture Overview

The core engine operates on a request-response cycle where each "Turn" involves assembling a prompt, calling a model, executing tools, and managing human-in-the-loop interactions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User Message"]
        SystemPrompt["System Instructions"]
        Context["Context Fragments (AGENTS.md, etc)"]
    end

    subgraph "Code Entity Space (agent module)"
        Engine["definitionEngine [agent/definition_engine.go]"]
        Session["Session [agent/session]"]
        Registry["Tool Registry [agent/registry.go]"]
        Loop["modelToolLoop [agent/definition_engine_context.go]"]
    end

    UserRequest --> Engine
    SystemPrompt --> Engine
    Context --> Engine
    
    Engine --> Loop
    Loop --> Registry
    Loop --> Session
    
    Registry --> ToolExec["Tool Execution [agent/tools]"]
    Session --> Journal["Session Journal (JSONL)"]
```
**Sources:** [agent/definition_engine.go:69-80](), [agent/definition_engine_context.go:189-202](), [agent/interaction.go:1-20]()

---

### Core Components

#### 1. The Execution Engine (`definitionEngine`)
The `definitionEngine` is the primary orchestrator. It is responsible for:
*   **Transcript Management:** Maintaining the `engineTranscript`, which tracks message history and fingerprints for caching [agent/definition_engine.go:32-53]().
*   **Interaction Resolution:** Validating and processing `InteractionRequest` objects (like `ask` or `permission` prompts) [agent/interaction.go:83-89]().
*   **State Recovery:** Decoding snapshots to resume agent runs from specific checkpoints [agent/definition_engine.go:115-118]().

#### 2. Context Assembly & Prompting
Denova uses a layered approach to build the model's context window. It differentiates between stable context (cache-friendly) and dynamic turn-based context.
*   **Leading Messages:** High-priority instructions like `AGENTS.md` and `CREATOR.md` are injected as early messages to maximize cache hits [docs/agent-prompt-architecture-audit.md:42-43](), [agent/definition_engine_context.go:166-181]().
*   **Final User Prefix:** Dynamic context related to the current turn is appended just before the user's request [agent/definition_engine_context.go:141-147]().

#### 3. Tool & Skill System
Tools are the primary way agents interact with the system.
*   **Strict Schema Enforcement:** Denova uses JSON Schema to define tool inputs, ensuring models provide structured data that the backend can parse [agent/tool_arguments.go:50-59]().
*   **Resilience:** The engine supports `oneOf` operation branches and partial success in batch tool executions, preventing a single malformed argument from failing an entire sequence [agent/tools/schema_contract_test.go:30-45](), [docs/agent-prompt-architecture-audit.md:45-46]().

---

### Execution Lifecycle

The execution follows a strictly defined path to ensure safety and predictability:

| Phase | Description | Key Code Entities |
| :--- | :--- | :--- |
| **Prepare** | Materializes the agent definition, tools, and context fragments. | `prepareDefinitionBase` [agent/definition_engine.go:162-179]() |
| **Assemble** | Constructs the message list for the LLM, handling placement (Leading vs. Final). | `assembleCycleMessages` [agent/definition_engine_context.go:129-161]() |
| **Loop** | Executes the Model-Tool cycle until completion or interrupt. | `modelToolLoop` [agent/definition_engine_context.go:189-202]() |
| **Commit** | Persists the outcome and updates the session journal. | `CommitAgentCycle` [internal/app/interactive/conversation.go:154-157]() |

**Sources:** [agent/definition_engine.go:82-109](), [internal/app/interactive/conversation.go:138-149]()

---

### Permission & Interaction Model

Denova implements a robust Human-in-the-Loop (HITL) model. When an agent requires sensitive access or missing information, it suspends execution.

*   **Ask Tool:** Used for multi-choice or free-text questions. It uses a `oneOf` schema to separate `allow_free_text` from `options` [agent/tools/ask_tool.go:131-135]().
*   **Permission Fences:** Before executing "unsafe" tools (like shell commands), the engine emits a `PermissionPresentation` request [agent/interaction.go:62-79]().
*   **Durable Resolutions:** Interactions are correlated by stable IDs, allowing them to be resolved even if the agent definition changes mid-wait [agent/interaction_test.go:85-117]().

```mermaid
sequenceDiagram
    participant M as LLM
    participant E as Engine
    participant T as Tool (e.g. Shell)
    participant U as User (UI)

    M->>E: Call Tool: bash_execute
    E->>E: Check Permission Policy
    E->>U: InteractionRequest (Permission)
    U->>E: InteractionResponse (Allow)
    E->>T: Execute Command
    T-->>E: Result
    E-->>M: Tool Feedback
```
**Sources:** [agent/interaction.go:83-89](), [agent/tools/ask_tool.go:64-70]()

---

### Child Pages

*   **[Agent Lifecycle & Session Management](#4.1)**: Deep dive into the append-only JSONL journal and message wire formats.
*   **[Agent Tools & Skill System](#4.2)**: Detailed catalog of built-in tools and the permission fence architecture.
*   **[Agent Prompts & Context Assembly](#4.3)**: Technical details on prompt composition and cache-optimized placement.
*   **[LLM Providers & Protocol Adapters](#4.4)**: How the core communicates with Anthropic, OpenAI, and DeepSeek.
*   **[Agent Configuration & Registry](#4.5)**: Managing agent settings, approval modes, and tool parallelism.

**Sources:** [web/src/features/agents/AgentsView.tsx:24-25](), [web/src/features/skills/SkillsView.tsx:89-91]()

---

