<!-- source: DeepWiki mcp.deepwiki.com · repo dramaclaw/dramaclaw · page 8 Hermes AI Assistant (SuperChat) · fetched 2026-11-12 -->

# Hermes AI Assistant (SuperChat)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitleaks.toml
- frontend/src/__tests__/task-center/provider.test.tsx
- frontend/src/components/task-center/task-detail.tsx
- frontend/src/features/superchat/superchat-panel.tsx
- frontend/src/lib/queries/model-gateway.ts
- frontend/src/task-center/provider.tsx
- src/novelvideo/api/chapter_preview.py
- src/novelvideo/api/routes/chat.py
- src/novelvideo/api/routes/ingest.py
- src/novelvideo/api/routes/model_credits.py
- src/novelvideo/api/routes/model_gateway.py
- src/novelvideo/chat/hermes_workspace.py
- src/novelvideo/ports/credit_quote.py
- src/novelvideo/ports/local/credit_quote.py
- tests/test_chat_route_prewarm.py

</details>



Hermes (internally known as 虾导) is DramaClaw's conversational AI assistant. It provides a natural language interface for managing the novel-to-video pipeline, querying project state, and executing creative tasks. Hermes is built on a "pipeline-aware" architecture, meaning it has direct access to project entities (scripts, characters, assets) and can trigger backend tasks through a specialized skill system.

## Overview of the Assistant Architecture

The Hermes ecosystem bridges the gap between conversational LLM interactions and the structured DramaClaw production pipeline. It consists of a React-based chat interface, a sandboxed backend worker, and a skill system that allows the LLM to call DramaClaw-specific tools.

### Assistant System Topology
The following diagram illustrates how the assistant components interact with the broader system:

"Hermes System Topology"
```mermaid
graph TD
    subgraph "Frontend (Natural Language Space)"
        UI["SuperChatPanel [frontend/src/features/superchat/superchat-panel.tsx]"]
        TR["TaskNotification [frontend/src/features/superchat/task-notification-label.ts]"]
    end

    subgraph "Backend (Execution Space)"
        API["ChatRoute [src/novelvideo/api/routes/chat.py]"]
        WS["HermesWorkspace [src/novelvideo/chat/hermes_workspace.py]"]
        SDK["HermesSdkClient [src/novelvideo/chat/hermes_workspace.py:82-87]"]
    end

    subgraph "Skill & Plugin Space (Code Entity Space)"
        SKILL[".hermes/ Skills"]
        MCP["DramaClaw MCP Plugin"]
        DC_API["DramaClaw Internal API"]
    end

    UI -->|WebSocket/HTTP| API
    API --> WS
    WS -->|Initialize| SDK
    SDK -->|Execute Tools| SKILL
    SKILL -->|Call| MCP
    MCP -->|Query/Mutate| DC_API
    DC_API -->|Events| TR
    TR --> UI
```
Sources: [frontend/src/features/superchat/superchat-panel.tsx:1-40](), [src/novelvideo/chat/hermes_workspace.py:1-9](), [src/novelvideo/api/routes/chat.py:1-20]()

---

## SuperChat Panel and Chat UI

The `SuperChatPanel` is the primary interface for interacting with Hermes. It is designed to handle more than just text; it supports structured data rendering and media interaction.

*   **Message Rendering**: Uses `ReactMarkdown` for text and a specialized `SpecRenderer` for structured blocks like media galleries or task status [frontend/src/features/superchat/superchat-panel.tsx:28-39]().
*   **Structured Blocks**: Extracts `UiSpec` blocks from LLM responses to render interactive UI elements within the chat stream [frontend/src/features/superchat/spec-extract.ts:63-68]().
*   **Ingest Automation**: Supports uploading novel manuscripts directly into the chat, which triggers automated format checks and ingestion tasks (`ingest_fast`) [frontend/src/features/superchat/superchat-panel.tsx:92-105]().
*   **Task Integration**: Listens to the global `TaskCenter` event bus to display real-time progress of AI tasks triggered via chat [frontend/src/features/superchat/task-notification-label.ts:60-61]().

For details, see [SuperChat Panel and Chat UI](#8.1).

Sources: [frontend/src/features/superchat/superchat-panel.tsx:28-39](), [frontend/src/features/superchat/spec-extract.ts:63-68](), [frontend/src/features/superchat/superchat-panel.tsx:92-105]()

---

## Hermes Skill System and DramaClaw Plugin

The intelligence of Hermes is extended via the `.hermes/` skill framework, which defines how the assistant interacts with the DramaClaw environment.

*   **Workspace Management**: The `HermesWorkspace` idempotently materializes a per-user configuration in `state/{user}/.hermes/`, including softlinks to repo-pinned skills and LLM credentials [src/novelvideo/chat/hermes_workspace.py:3-9]().
*   **Model Routing**: Hermes uses the unified Model Gateway. It sources its `base_url` and `api_key` from the effective gateway configuration (falling back from `settings.db` to `.env`) [src/novelvideo/chat/hermes_workspace.py:40-44]().
*   **Safety & Sandboxing**: Direct shell access and file writes are disabled at the configuration level (`disabled_toolsets`). Interaction is restricted to approved plugins like `hermes-acp` [src/novelvideo/chat/hermes_workspace.py:65-78]().
*   **DramaClaw Plugin**: A dedicated MCP (Model Context Protocol) plugin exposes DramaClaw's internal state (story graphs, episode plans, asset libraries) to the LLM.

### Skill Execution Flow
This diagram shows how a natural language request is transformed into a code-level entity operation.

"Natural Language to Entity Execution"
```mermaid
sequenceDiagram
    participant User
    participant UI as SuperChatPanel
    participant SDK as HermesSdkClient
    participant Tool as DramaClawPlugin
    participant Task as TaskBackend

    User->>UI: "Generate a portrait for character Jack"
    UI->>SDK: Process Request
    SDK->>Tool: call tool: character_portrait(name="Jack")
    Tool->>Task: enqueue_project_task(task_type="character_portrait", ...)
    Task-->>Tool: task_id: "task_123"
    Tool-->>SDK: Tool Result: "Task started"
    SDK-->>UI: "I've started generating Jack's portrait."
    Task->>UI: SSE Event: task_completed(task_id="task_123")
```
Sources: [src/novelvideo/chat/hermes_workspace.py:45-51](), [frontend/src/task-center/provider.tsx:100-110](), [src/novelvideo/api/routes/ingest.py:161-174]()

For details, see [Hermes Skill System and DramaClaw Plugin](#8.2).

---

## Workspace and Model Configuration

Hermes is deeply integrated with the system's configuration layer to ensure consistency between the chat assistant and the production generators.

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **Workspace Root** | `NOVELVIDEO_STATE_DIR` | Defines where `.hermes/` environments are created [src/novelvideo/chat/hermes_workspace.py:105-116](). |
| **LLM Gateway** | `EffectiveGatewayConfig` | Hermes reads `NEWAPI_API_KEY` and `NEWAPI_BASE_URL` to route requests through the system gateway [src/novelvideo/chat/hermes_workspace.py:133-156](). |
| **Model Defaults** | `HERMES_MODEL` | Configurable via environment variables, defaulting to `qwen-plus` [src/novelvideo/chat/hermes_workspace.py:162-167](). |
| **Credit Quotes** | `CreditQuotePort` | Chat-triggered tasks interact with the credit system to reserve and confirm usage [src/novelvideo/ports/credit_quote.py:19-27](). |

Sources: [src/novelvideo/chat/hermes_workspace.py:105-116](), [src/novelvideo/chat/hermes_workspace.py:133-156](), [src/novelvideo/ports/credit_quote.py:19-27]()

---

