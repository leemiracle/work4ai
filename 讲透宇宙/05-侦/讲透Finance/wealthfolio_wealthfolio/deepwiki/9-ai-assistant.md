<!-- source: DeepWiki mcp.deepwiki.com · repo wealthfolio/wealthfolio · page 9 AI Assistant · fetched 2026-11-12 -->

# AI Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/features/ai-assistant/components/chat-shell.tsx](apps/frontend/src/features/ai-assistant/components/chat-shell.tsx)
- [apps/frontend/src/features/ai-assistant/components/provider-settings-card.tsx](apps/frontend/src/features/ai-assistant/components/provider-settings-card.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-ui.test.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-ui.test.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-ui.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-ui.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-utils.test.ts](apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-utils.test.ts)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-utils.ts](apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-utils.ts)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/asset-taxonomy-read-tool-uis.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/asset-taxonomy-read-tool-uis.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/index.ts](apps/frontend/src/features/ai-assistant/components/tool-uis/index.ts)
- [apps/frontend/src/features/ai-assistant/hooks/use-chat-runtime.ts](apps/frontend/src/features/ai-assistant/hooks/use-chat-runtime.ts)
- [apps/frontend/src/features/ai-assistant/types.ts](apps/frontend/src/features/ai-assistant/types.ts)
- [apps/server/src/ai_environment.rs](apps/server/src/ai_environment.rs)
- [apps/tauri/src/context/ai_environment.rs](apps/tauri/src/context/ai_environment.rs)
- [crates/ai/src/system_prompt.txt](crates/ai/src/system_prompt.txt)
- [crates/ai/src/tools/mod.rs](crates/ai/src/tools/mod.rs)
- [crates/ai/src/types.rs](crates/ai/src/types.rs)

</details>



The Wealthfolio AI Assistant is a local-first, privacy-focused conversational interface that allows users to query their financial data, draft transactions, and perform complex portfolio analysis using natural language. It is built on a tool-calling architecture that bridges the gap between unstructured chat and the structured Portfolio Engine.

## System Architecture

The AI system is split between a Rust backend (`wealthfolio-ai`) that handles provider orchestration and tool execution, and a React frontend that manages the streaming chat interface and specialized Tool UIs.

### Natural Language to Code Entity Mapping

The following diagram illustrates how the AI Assistant maps user intent to internal system services and data structures.

**AI Intent Resolution Diagram**
```mermaid
graph TD
    User["User Natural Language"] -- "Prompt" --> ChatShell["ChatShell (Frontend)"]
    ChatShell -- "Streaming Request" --> AiCrate["wealthfolio-ai (Crate)"]
    
    subgraph "Code Entity Space"
        AiCrate -- "Tool Call" --> ToolSet["ToolSet<E: AiEnvironment>"]
        ToolSet -- "get_holdings" --> HoldingsService["HoldingsServiceTrait"]
        ToolSet -- "record_activity" --> ActivityService["ActivityServiceTrait"]
        ToolSet -- "get_performance" --> PerformanceService["PerformanceServiceTrait"]
        
        AiCrate -- "System Prompt" --> PromptFile["system_prompt.txt"]
    end
    
    subgraph "Natural Language Space"
        HoldingsService -- "JSON Data" --> Assistant["Assistant Narrative"]
        ActivityService -- "Draft Widget" --> ReviewUI["RecordActivityToolUI"]
    end
```
**Sources:** [crates/ai/src/tools/mod.rs:68-88](), [apps/frontend/src/features/ai-assistant/components/chat-shell.tsx:201-230](), [crates/ai/src/system_prompt.txt:1-40]()

## AI Backend: Tools & Providers

The backend logic resides in the `wealthfolio-ai` crate. It defines the `ToolSet`, which contains all capabilities exposed to the LLM, ranging from read-only data fetching (holdings, performance) to state-mutating drafts (recording activities, importing CSVs).

*   **AiEnvironment:** A trait used for dependency injection, allowing the AI crate to run in both the Tauri desktop app (`TauriAiEnvironment`) and the standalone web server (`ServerAiEnvironment`).
*   **Tool Calling:** Tools are implemented using the `rig-core` library. Each tool has a strict definition and a set of instructions in the system prompt to ensure accurate parameter extraction.
*   **Streaming:** The backend uses a versioned JSON streaming protocol to send text deltas, reasoning blocks, and tool calls to the frontend.

For details on tool definitions and the provider registry, see **[AI Backend: Tools, Providers & Evaluation](#9.1)**.

**Sources:** [crates/ai/src/tools/mod.rs:1-34](), [apps/server/src/ai_environment.rs:25-45](), [apps/tauri/src/context/ai_environment.rs:25-45]()

## AI Frontend: Chat & Tool UIs

The frontend provides a rich, interactive chat experience using `@assistant-ui/react`. It is designed to handle financial data safely by using "Review Widgets" for any action that modifies data.

### Tool UI Interaction Flow

When a tool is called, the frontend matches the tool name to a component in the `toolUIs` registry.

**Tool Execution and Rendering**
```mermaid
sequenceDiagram
    participant LLM as LLM (Provider)
    participant Crate as wealthfolio-ai
    participant UI as ChatShell (Frontend)
    participant ToolUI as ToolUI Registry

    LLM->>Crate: tool_call: "record_activity" { qty: 10, symbol: "AAPL" }
    Crate->>UI: Stream Event: type "toolCall"
    UI->>ToolUI: Lookup "record_activity"
    ToolUI->>UI: Render RecordActivityToolUI (Draft Widget)
    UI->>User: Show "Confirm Buy 10 AAPL"
    User->>UI: Clicks "Confirm"
    UI->>Crate: Invoke Backend Service
```
**Sources:** [apps/frontend/src/features/ai-assistant/components/tool-uis/index.ts:32-50](), [apps/frontend/src/features/ai-assistant/types.ts:245-252](), [apps/frontend/src/features/ai-assistant/hooks/use-chat-runtime.ts:185-200]()

*   **ChatShell:** The main container managing thread history, provider selection, and the streaming runtime.
*   **Tool UI Registry:** A mapping of backend tool names (e.g., `get_holdings`) to specialized React components (e.g., `HoldingsToolUI`) that render data as charts or tables instead of plain text.
*   **Streaming & Reasoning:** Supports "thinking" models by rendering reasoning blocks in collapsible groups before the final response.

For details on the UI registry and chat runtime, see **[AI Frontend: Chat Shell & Tool UIs](#9.2)**.

**Sources:** [apps/frontend/src/features/ai-assistant/components/chat-shell.tsx:1-41](), [apps/frontend/src/features/ai-assistant/components/tool-uis/index.ts:1-50]()

## Configuration & Privacy

Wealthfolio does not provide a built-in LLM. Users must configure their own providers (OpenAI, Anthropic, or local options like Ollama) in the **AI Providers** settings page.

| Feature | Implementation |
| :--- | :--- |
| **Local-First** | Data is fetched locally via tools before being sent to the LLM context. |
| **Provider Registry** | Defined in `ai_providers.json` with support for custom base URLs. |
| **Tool Allowlist** | Users can toggle specific capabilities (e.g., "Transactions") on or off per provider. |
| **Privacy** | Only the data necessary to answer the specific user query is sent to the provider. |

**Sources:** [apps/frontend/src/features/ai-assistant/components/provider-settings-card.tsx:66-116](), [crates/ai/src/types.rs:28-48]()

---

