<!-- source: DeepWiki mcp.deepwiki.com · repo ItzCrazyKns/Vane · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/agents/search/classifier.ts](src/lib/agents/search/classifier.ts)
- [src/lib/agents/search/researcher/actions/registry.ts](src/lib/agents/search/researcher/actions/registry.ts)
- [src/lib/agents/search/researcher/index.ts](src/lib/agents/search/researcher/index.ts)
- [src/lib/agents/search/types.ts](src/lib/agents/search/types.ts)
- [src/lib/config/index.ts](src/lib/config/index.ts)
- [src/lib/config/types.ts](src/lib/config/types.ts)
- [src/lib/models/providers/ollama/ollamaEmbedding.ts](src/lib/models/providers/ollama/ollamaEmbedding.ts)
- [src/lib/models/providers/openai/openaiEmbedding.ts](src/lib/models/providers/openai/openaiEmbedding.ts)
- [src/lib/models/registry.ts](src/lib/models/registry.ts)
- [src/lib/models/types.ts](src/lib/models/types.ts)
- [src/lib/session.ts](src/lib/session.ts)
- [src/lib/types.ts](src/lib/types.ts)
- [src/lib/uploads/store.ts](src/lib/uploads/store.ts)
- [src/lib/utils/formatHistory.ts](src/lib/utils/formatHistory.ts)
- [src/lib/utils/hash.ts](src/lib/utils/hash.ts)

</details>



This glossary defines technical terms, architectural patterns, and domain-specific jargon used within the Vane codebase. It serves as a reference for onboarding engineers to bridge the gap between conceptual features and their concrete implementations.

## Core Architectural Terms

### Session
A **Session** is a server-side transient object that manages the lifecycle of a single user request-response cycle. It acts as an event bus and state container for streaming data back to the client.
*   **Implementation**: Managed by the `SessionManager` class [src/lib/session.ts:11-25](). It uses an `EventEmitter` to broadcast updates.
*   **Data Flow**: The `POST /api/chat` route creates a session and subscribes to its events (`data`, `end`, `error`) to stream SSE (Server-Sent Events) to the frontend.
*   **Key Function**: `SessionManager.createSession()` [src/lib/session.ts:35-39]() and `session.emitBlock()` [src/lib/session.ts:50-56]().

### Block
A **Block** is the atomic unit of data in a Vane response. Instead of a single text stream, Vane sends structured blocks that the frontend renders as specific UI components (e.g., a search step, a widget, or a markdown text segment).
*   **Types**: Defined in the `Block` union type, including `text`, `source`, `suggestion`, `widget`, and `research`.
*   **Implementation**: [src/lib/types.ts:118-123]().
*   **Updates**: Blocks can be updated incrementally using JSON Patches (RFC6902) via the `updateBlock` event [src/lib/session.ts:61-74]().

### Search Agent
The high-level orchestrator that manages the flow from a user query to a final answer. It coordinates the **Classifier**, **Researcher**, **WidgetExecutor**, and **Writer**.
*   **Implementation**: `SearchAgent` class [src/lib/agents/search/index.ts:13-192]().
*   **Process**:
    1.  `classify()`: Determines if search is needed and which widgets to trigger.
    2.  `research()`: (Optional) Iteratively searches the web or files.
    3.  `WidgetExecutor`: Runs parallel tasks like weather or stock lookups.
    4.  `Writer`: Generates the final response using collected context.

### Researcher
An agentic loop that uses LLM tool-calling to perform multi-step information gathering.
*   **Implementation**: `Researcher` class [src/lib/agents/search/researcher/index.ts:9-221]().
*   **Iteration**: Controlled by `maxIteration` based on the `mode` (speed, balanced, or quality) [src/lib/agents/search/researcher/index.ts:15-20]().

Sources: [src/lib/session.ts](), [src/lib/types.ts](), [src/lib/agents/search/index.ts](), [src/lib/agents/search/researcher/index.ts]()

---

## Agent Logic & Pipeline Diagram

The following diagram maps the natural language pipeline phases to the specific classes and functions in the code.

### Pipeline: Query to Response
```mermaid
graph TD
    UserQuery["User Query (POST /api/chat)"] --> Route["POST Route (src/app/api/chat/route.ts)"]
    Route --> Session["SessionManager (src/lib/session.ts)"]
    Route --> Agent["SearchAgent.searchAsync (src/lib/agents/search/index.ts)"]
    
    subgraph "Orchestration Layer"
        Agent --> Classifier["classify (src/lib/agents/search/classifier.ts)"]
        Agent --> Researcher["Researcher.research (src/lib/agents/search/researcher/index.ts)"]
        Agent --> Widgets["WidgetExecutor (src/lib/agents/search/widgets/index.ts)"]
    end
    
    subgraph "Execution Layer"
        Researcher --> ActionReg["ActionRegistry (src/lib/agents/search/researcher/actions/registry.ts)"]
        ActionReg --> SearchAction["SearchAction (Web/Academic/Social)"]
        Widgets --> Weather["WeatherWidget (src/lib/agents/search/widgets/weather.ts)"]
    end
    
    Researcher --> Context["Context Assembly"]
    Widgets --> Context
    
    Context --> Writer["Writer Prompt (src/lib/prompts/search/writer.ts)"]
    Writer --> LLM["BaseLLM.streamText (src/lib/models/base/llm.ts)"]
    LLM --> SessionEmit["session.emitBlock"]
```
Sources: [src/lib/agents/search/index.ts](), [src/app/api/chat/route.ts](), [src/lib/agents/search/researcher/index.ts]()

---

## Model Abstraction Terms

### BaseLLM
An abstract class that defines a unified interface for all Large Language Model providers (Ollama, OpenAI, etc.). It ensures the rest of the system can call `generateText` or `streamObject` regardless of the underlying API.
*   **Implementation**: `BaseLLM` [src/lib/models/base/llm.ts]().
*   **Subclasses**: `OllamaLLM` [src/lib/models/providers/ollama/ollamaLLM.ts](), `OpenAILLM` [src/lib/models/providers/openai/openaiLLM.ts]().

### Model Registry
A central system that loads and instantiates model providers based on configuration.
*   **Implementation**: `ModelRegistry` [src/lib/models/registry.ts:8-14]().
*   **Usage**: Called in the API route to resolve `chatModel` and `embeddingModel` from request IDs [src/app/api/chat/route.ts:128-136]().

Sources: [src/lib/models/base/llm.ts](), [src/lib/models/providers/ollama/ollamaLLM.ts](), [src/lib/models/providers/openai/openaiLLM.ts](), [src/lib/models/registry.ts](), [src/app/api/chat/route.ts]()

---

## Data & State Terms

### Optimization Mode
A user-selectable setting that dictates the depth of research and the computational cost of a query.
*   **Options**: `speed`, `balanced`, `quality`.
*   **Impact**: Directly influences `maxIteration` in the Researcher [src/lib/agents/search/researcher/index.ts:15-20]() and the system prompts used by the Writer [src/lib/prompts/search/writer.ts]().

### JSON Repair
A utility used to handle malformed JSON strings returned by LLMs, especially when using models that do not strictly support "JSON Mode".
*   **Implementation**: Uses `@toolsycc/json-repair` in `OllamaLLM.generateObject` [src/lib/models/providers/ollama/ollamaLLM.ts:213-215]().

### ConfigManager
The central class responsible for managing Vane's configuration, including preferences, personalization, model providers, and search settings. It handles loading, saving, and migrating the `config.json` file, and also initializes settings from environment variables.
*   **Implementation**: `ConfigManager` class [src/lib/config/index.ts:7-117]().
*   **Initialization**: The `initialize()` method [src/lib/config/index.ts:123-126]() calls `initializeConfig()` [src/lib/config/index.ts:135-167]() to load from `config.json` and `initializeFromEnv()` [src/lib/config/index.ts:175-238]() to apply environment variables.
*   **Model Provider Configuration**: It dynamically loads UI configuration for model providers and integrates them into the overall configuration [src/lib/config/index.ts:177-225]().

Sources: [src/lib/agents/search/researcher/index.ts](), [src/lib/models/providers/ollama/ollamaLLM.ts](), [src/lib/config/index.ts]()

---

## Code Entity Mapping

This diagram bridges the conceptual "Features" to their "Code Entities" (files and classes).

### System Component Mapping
```mermaid
graph LR
    subgraph "Natural Language Concept"
        Search["Web Search"]
        LocalAI["Local AI Support"]
        Storage["History & Persistence"]
        Config["System Settings"]
        FileUpload["File Upload & Search"]
    end

    subgraph "Code Entity Space"
        Search --> SearxNG["searchSearxng (src/lib/utils/searxng.ts)"]
        LocalAI --> Ollama["OllamaLLM (src/lib/models/providers/ollama/ollamaLLM.ts)"]
        Storage --> Drizzle["Schema (src/lib/db/schema.ts)"]
        Config --> ConfigMgr["ConfigManager (src/lib/config/index.ts)"]
        FileUpload --> UploadStore["UploadStore (src/lib/uploads/store.ts)"]
    end

    SearxNG -.-> ActionReg["ActionRegistry"]
    Ollama -.-> BaseLLM["BaseLLM"]
    UploadStore -.-> BaseEmbedding["BaseEmbedding"]
```
Sources: [src/lib/config/index.ts](), [src/lib/models/providers/ollama/ollamaLLM.ts](), [src/lib/db/schema.ts](), [src/lib/uploads/store.ts]()

---

## Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **SSE** | Server-Sent Events used for streaming blocks to the client. | [src/app/api/chat/route.ts:242]() |
| **ToolCall** | An LLM-generated request to execute a specific function/action. | [src/lib/models/types.ts:46-50]() |
| **Chunk** | A piece of retrieved content with associated metadata (URL, title). | [src/lib/types.ts:34-37]() |
| **Reasoning Preamble** | A specialized tool call (`__reasoning_preamble`) used by the Researcher to "think" before acting. | [src/lib/agents/search/researcher/index.ts:90-102]() |
| **Slim Image** | A Docker variant that excludes the bundled SearXNG instance. | [README.md:95-99]() |
| **ClassifierOutput** | The result of the classification phase, indicating which search sources and widgets should be enabled. | [src/lib/agents/search/types.ts:52-63]() |
| **ResearchAction** | An interface defining a callable tool for the Researcher, including its schema, description, and execution logic. | [src/lib/agents/search/types.ts:102-123]() |
| **ActionRegistry** | A static class that manages the registration and execution of `ResearchAction` instances. | [src/lib/agents/search/researcher/actions/registry.ts:11-15]() |
| **ConfigModelProvider** | A type representing a configured model provider, including its ID, name, type, and specific configuration. | [src/lib/config/types.ts:53-61]() |
| **UIConfigField** | A type defining the structure for UI elements used to configure Vane settings, such as text inputs, selects, or switches. | [src/lib/config/types.ts:46-51]() |
| **UploadStore** | A class responsible for managing and querying embeddings of uploaded files. It stores file chunks and performs similarity searches. | [src/lib/uploads/store.ts:19-23]() |

Sources: [src/lib/types.ts](), [src/lib/agents/search/researcher/index.ts](), [README.md](), [src/lib/agents/search/types.ts](), [src/lib/agents/search/researcher/actions/registry.ts](), [src/lib/config/types.ts](), [src/lib/uploads/store.ts]()