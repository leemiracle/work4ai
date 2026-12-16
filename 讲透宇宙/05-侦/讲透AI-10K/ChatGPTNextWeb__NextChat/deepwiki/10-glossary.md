<!-- source: DeepWiki mcp.deepwiki.com · repo ChatGPTNextWeb/NextChat · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [README_KO.md](README_KO.md)
- [app/api/[provider]/[...path]/route.ts](app/api/[provider]/[...path]/route.ts)
- [app/api/auth.ts](app/api/auth.ts)
- [app/client/api.ts](app/client/api.ts)
- [app/client/platforms/anthropic.ts](app/client/platforms/anthropic.ts)
- [app/client/platforms/google.ts](app/client/platforms/google.ts)
- [app/client/platforms/openai.ts](app/client/platforms/openai.ts)
- [app/components/mcp-market.module.scss](app/components/mcp-market.module.scss)
- [app/components/mcp-market.tsx](app/components/mcp-market.tsx)
- [app/components/model-config.tsx](app/components/model-config.tsx)
- [app/components/settings.tsx](app/components/settings.tsx)
- [app/config/server.ts](app/config/server.ts)
- [app/constant.ts](app/constant.ts)
- [app/global.d.ts](app/global.d.ts)
- [app/locales/cn.ts](app/locales/cn.ts)
- [app/locales/en.ts](app/locales/en.ts)
- [app/mcp/actions.ts](app/mcp/actions.ts)
- [app/mcp/client.ts](app/mcp/client.ts)
- [app/mcp/types.ts](app/mcp/types.ts)
- [app/store/access.ts](app/store/access.ts)
- [app/store/chat.ts](app/store/chat.ts)
- [app/store/config.ts](app/store/config.ts)
- [app/utils/chat.ts](app/utils/chat.ts)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)

</details>



This glossary defines technical terms, domain-specific jargon, and architectural concepts used within the NextChat codebase.

## Architectural Concepts

### Mask (Prompt Template)
A "Mask" is a reusable persona or role template that pre-configures a chat session. It includes a name, avatar, system prompt, and specific model configurations (temperature, max tokens, etc.).
*   **Implementation**: Defined as the `Mask` interface in [app/store/mask.ts:38-38]().
*   **Data Flow**: When a user creates a new chat from a mask, the mask's properties are cloned into a new `ChatSession`.
*   **Key Functions**: `createEmptyMask` initializes a blank template [app/store/chat.ts:38-38]().

### ChatSession
The primary data structure representing a conversation thread. It encapsulates the message history, the associated mask, and conversation-specific statistics.
*   **Implementation**: `ChatSession` interface in [app/store/chat.ts:84-96]().
*   **Persistence**: Managed by `useChatStore` and persisted via `indexedDBStorage` [app/store/chat.ts:8-8]().

### ServiceProvider vs ModelProvider
*   **ServiceProvider**: Refers to the entity providing the API (e.g., OpenAI, Azure, Google). Used primarily for routing requests and applying specific header logic. [app/constant.ts:120-137]().
*   **ModelProvider**: Refers to the family of models being used (e.g., GPT, Claude, GeminiPro). This is used by the `ClientApi` factory to instantiate the correct implementation class. [app/constant.ts:148-164]().

## Codebase Entities & Logic

### LLMApi Interface
The abstract base class that all LLM provider implementations (OpenAI, Gemini, Claude, etc.) must implement. It ensures a consistent interface for the UI layer regardless of the backend provider.
*   **Definition**: [app/client/api.ts:108-113]().
*   **Key Methods**: 
    *   `chat(options: ChatOptions)`: Handles streaming or non-streaming chat completions.
    *   `usage()`: Fetches API credit usage.
    *   `models()`: Lists available models from the provider.

### ClientApi Factory
A factory class used to instantiate the specific `LLMApi` implementation based on the user's selected `ModelProvider`.
*   **Implementation**: [app/client/api.ts:136-183]().
*   **Usage**: The UI calls `getClientApi(provider)` to get an instance capable of making network requests.

### Contextual Memory & Summarization
NextChat automatically compresses long conversations to fit within LLM context windows.
*   **Memory Prompt**: A summarized version of previous messages stored in `ChatSession.memoryPrompt` [app/store/chat.ts:88-88]().
*   **Logic**: When the message length exceeds `compressMessageLengthThreshold`, the system triggers a summarization request using a specific "Summarize Model" (e.g., `gpt-4o-mini` for OpenAI) [app/store/config.ts:76-76](), [app/store/chat.ts:122-152]().

## Logic Flow Diagrams

### Request Orchestration Flow
This diagram illustrates how a user message moves from the UI through the abstraction layers to a specific API provider.

```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        User["User Input"]
        Chat["ChatInterface Component"]
    end

    subgraph "State & Logic Space"
        Store["useChatStore (Zustand)"]
        CA["ClientApi Factory"]
    end

    subgraph "Code Entity Space (API Implementation)"
        LLM["LLMApi (Abstract Interface)"]
        GPT["ChatGPTApi (openai.ts)"]
        Gemini["GeminiProApi (google.ts)"]
        Claude["ClaudeApi (anthropic.ts)"]
    end

    User --> Chat
    Chat --> Store
    Store -- "getClientApi(ModelProvider)" --> CA
    CA -- "instantiates" --> GPT
    CA -- "instantiates" --> Gemini
    CA -- "instantiates" --> Claude
    GPT -- "implements" --> LLM
    Gemini -- "implements" --> LLM
    Claude -- "implements" --> LLM
```
**Sources**: [app/client/api.ts:136-183](), [app/store/chat.ts:232-240](), [app/client/platforms/openai.ts:82-82]().

### Configuration & Model Resolution
NextChat merges server-side environment variables, client-side local storage, and custom user model strings to determine available models.

```mermaid
graph LR
    subgraph "Input Sources"
        ENV["Environment Variables (CODE, OPENAI_API_KEY)"]
        Local["Local Storage (app-config)"]
        Custom["CUSTOM_MODELS String (+/-/=)"]
    end

    subgraph "Resolution Logic"
        Collect["collectModelsWithDefaultModel"]
        Config["useAppConfig.getState()"]
        Access["useAccessStore.getState()"]
    end

    subgraph "Final Code Entities"
        ModelList["DEFAULT_MODELS (constant.ts)"]
        FinalModels["Filtered Model Array"]
    end

    ENV --> Config
    ENV --> Access
    Local --> Config
    Custom --> Collect
    ModelList --> Collect
    Config --> Collect
    Access --> Collect
    Collect --> FinalModels
```
**Sources**: [app/utils/model.ts](), [app/store/config.ts:64-64](), [app/constant.ts:20-30]().

## Technical Terms Table

| Term | Description | Code Pointer |
| :--- | :--- | :--- |
| **Artifacts** | A feature to preview, copy, and share generated code or web pages in a separate window. | [app/constant.ts:54-54](), [app/store/config.ts:54-54]() |
| **MCP** | Model Context Protocol. Allows LLMs to use external tools/APIs. | [app/mcp/actions.ts](), [app/constant.ts:25-26]() |
| **Tight Border** | A UI mode that removes margins, often used automatically in the Tauri desktop app. | [app/store/config.ts:49-49]() |
| **Injection** | The process of forcing a global system prompt into every request for consistency. | [app/store/config.ts:79-79](), [app/locales/en.ts:195-198]() |
| **PWA** | Progressive Web App. Enables "installing" the web version as a desktop/mobile app. | [README.md:27-27]() |
| **Tauri** | The framework used to build the native desktop application (Rust backend + Web frontend). | [src-tauri/tauri.conf.json]() |

## Directory Jargon
*   **`app/client/platforms`**: Contains the actual implementation logic for different LLM providers (e.g., payload formatting, SSE parsing).
*   **`app/store`**: Contains Zustand stores for global state management (Chat, Access, Config, Mask).
*   **`app/locales`**: Contains translation files and the localization logic. `cn.ts` is the base reference. [app/locales/cn.ts:7-7]().
*   **`src-tauri`**: Contains the Rust source code for the native desktop bridge. [src-tauri/src/main.rs]().

**Sources**: [app/constant.ts:1-100](), [app/store/chat.ts:1-120](), [app/client/api.ts:1-100](), [app/store/config.ts:41-107]().