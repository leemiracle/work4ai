<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 15 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [README.md](README.md)
- [docker/.env.example](docker/.env.example)
- [docker/HOW_TO_USE_DOCKER.md](docker/HOW_TO_USE_DOCKER.md)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [frontend/src/pages/GeneralSettings/EmbeddingPreference/index.jsx](frontend/src/pages/GeneralSettings/EmbeddingPreference/index.jsx)
- [frontend/src/pages/GeneralSettings/LLMPreference/index.jsx](frontend/src/pages/GeneralSettings/LLMPreference/index.jsx)
- [frontend/src/pages/GeneralSettings/VectorDatabase/index.jsx](frontend/src/pages/GeneralSettings/VectorDatabase/index.jsx)
- [frontend/src/pages/OnboardingFlow/Steps/DataHandling/index.jsx](frontend/src/pages/OnboardingFlow/Steps/DataHandling/index.jsx)
- [frontend/src/pages/OnboardingFlow/Steps/LLMPreference/index.jsx](frontend/src/pages/OnboardingFlow/Steps/LLMPreference/index.jsx)
- [frontend/src/pages/WorkspaceSettings/AgentConfig/AgentLLMSelection/index.jsx](frontend/src/pages/WorkspaceSettings/AgentConfig/AgentLLMSelection/index.jsx)
- [locales/README.fa-IR.md](locales/README.fa-IR.md)
- [locales/README.ja-JP.md](locales/README.ja-JP.md)
- [locales/README.tr-TR.md](locales/README.tr-TR.md)
- [locales/README.zh-CN.md](locales/README.zh-CN.md)
- [server/.env.example](server/.env.example)
- [server/models/systemSettings.js](server/models/systemSettings.js)
- [server/utils/agents/aibitat/index.js](server/utils/agents/aibitat/index.js)
- [server/utils/agents/aibitat/providers/ai-provider.js](server/utils/agents/aibitat/providers/ai-provider.js)
- [server/utils/agents/aibitat/providers/index.js](server/utils/agents/aibitat/providers/index.js)
- [server/utils/agents/index.js](server/utils/agents/index.js)
- [server/utils/helpers/customModels.js](server/utils/helpers/customModels.js)
- [server/utils/helpers/index.js](server/utils/helpers/index.js)
- [server/utils/helpers/updateENV.js](server/utils/helpers/updateENV.js)

</details>



This glossary defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the AnythingLLM codebase. It is designed to assist onboarding engineers in quickly understanding system architecture, data flow, and core classes.

## Core System Concepts

### Workspace
The primary organizational unit in AnythingLLM. A workspace acts as an isolated container for documents, chat history, custom system prompts, vector database namespaces, and specific configuration overrides (LLM providers, agent settings).
* **Implementation**: Represented by the Prisma `workspaces` model [server/prisma/schema.prisma:24-52]() and managed via the `Workspace` model methods [server/models/workspace.js:1-50]().
* **Data Flow**: Workspaces scope vector searches and document attachments. Each workspace maps to a distinct collection or namespace in the active vector database [server/utils/helpers/index.js:58-62]().

### Collector
A standalone microservice located in the `/collector` directory responsible for file ingestion, parsing, and data transformation. It converts various document formats (PDF, DOCX, EPUB, XLSX, audio, images via OCR) into plain text for downstream vectorization [collector/package.json:25]().
* **Capabilities**: Uses utility libraries such as `puppeteer` for web scraping [collector/package.json:40]() and `tesseract.js` for optical character recognition [collector/package.json:44]().

### Vector Database (VectorDB)
The storage and indexing backend for text embeddings. AnythingLLM abstracts vector database operations behind a unified interface, supporting engines like LanceDB, Pinecone, Chroma, Qdrant, Milvus, and PGVector.
* **Implementation**: Defined via the `BaseVectorDatabaseProvider` specification [server/utils/helpers/index.js:57-71]().
* **Selection**: Instantiated at runtime via the `getVectorDbClass` helper function based on environment variables [server/utils/helpers/index.js:87-127]().

### Built-in LLM Engine (Lemonade)
An optional embedded inference runner powered by `lemonade` and `llama.cpp` that runs locally inside the Docker container without requiring external inference servers like Ollama or LM Studio [docker/HOW_TO_USE_DOCKER.md:146-160]().
* **Data Flow**: Automatically downloaded on first boot when `ENABLE_BUILT_IN_LLM=true` is set, storing runtime binaries and downloaded models within the persistent storage volume [docker/HOW_TO_USE_DOCKER.md:152-158]().

Sources: [server/prisma/schema.prisma:24-52](), [server/models/workspace.js:1-50](), [collector/package.json:25](), [collector/package.json:40](), [collector/package.json:44](), [server/utils/helpers/index.js:57-71](), [server/utils/helpers/index.js:87-127](), [docker/HOW_TO_USE_DOCKER.md:146-160]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **RAG** | Retrieval-Augmented Generation. The process of querying vector storage for relevant document chunks and injecting them into the LLM context window. | [server/utils/chats/index.js:1-50]() |
| **Embedder** | A model or service responsible for transforming raw text strings or chunks into dense numerical embedding vectors. | [server/utils/helpers/index.js:74-80]() |
| **Slug** | A URL-safe string identifier generated from workspace or resource names (e.g., using `slugify`). | [server/models/systemSettings.js:5]() |
| **MCP** | Model Context Protocol. An open standard for connecting LLMs to external tools, data sources, and services. | [server/utils/agents/index.js:18]() |
| **Sane Default** | A resilient fallback configuration or system prompt used when a specific database or environment value is missing. | [server/models/systemSettings.js:38-39]() |
| **AIbitat** | The internal conversation orchestration and multi-agent execution framework powering agent tool loops. | [server/utils/agents/aibitat/index.js:15]() |
| **Custom Models** | Dynamic model lists fetched programmatically from provider API endpoints rather than hardcoded in the frontend. | [server/utils/helpers/customModels.js:17-81]() |
| **Model Router** | A dynamic routing mechanism that dispatches chats to different LLM providers based on user-defined evaluation rules. | [server/utils/helpers/updateENV.js:14-17]() |

Sources: [server/utils/chats/index.js:1-50](), [server/utils/helpers/index.js:74-80](), [server/models/systemSettings.js:5](), [server/models/systemSettings.js:38-39](), [server/utils/agents/index.js:18](), [server/utils/agents/aibitat/index.js:15](), [server/utils/helpers/customModels.js:17-81](), [server/utils/helpers/updateENV.js:14-17]()

---

## Configuration & Environment

### updateENV
A utility function and mapping structure used to modify environment variables and runtime settings programmatically (e.g., updating API keys from the settings UI).
* **Validation**: Relies on `KEY_MAPPING` to run checks (such as `isNotEmpty`, `supportedLLM`, and key format validators) before writing changes [server/utils/helpers/updateENV.js:4-12]().

### SystemSettings
A database-backed configuration model storing non-sensitive application settings (such as custom app names, footer data, and feature flags) that do not belong in environment files.
* **Access Control**: Separates configuration attributes into `publicFields` (readable by unauthenticated/general clients) and `protectedFields` (restricted) [server/models/systemSettings.js:41-69]().

Sources: [server/utils/helpers/updateENV.js:4-12](), [server/models/systemSettings.js:41-69]()

---

## Architectural Diagrams

### Diagram: Natural Language to Code Entities (Chat Flow)
This diagram maps conceptual user interactions in Natural Language Space to concrete code entities and functions in Code Entity Space during workspace chat execution.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Input["UserPrompt"]
        NL_ChatMode["ChatOrQueryMode"]
    end

    subgraph "Code_Entity_Space"
        NL_Input --> FE["ChatContainer.jsx"]
        FE --> Route["WorkspaceChatRoute"]
        Route --> StreamFunc["streamChatWithWorkspace"]
        StreamFunc --> RouterLogic["resolveLLMConnector"]
        StreamFunc --> VectorLogic["getVectorDbClass"]
        
        RouterLogic --> ProviderClass["OpenAiLLMClass"]
        VectorLogic --> DBClass["LanceDbClass"]
    end

    subgraph "Data_Layer"
        DBClass --> VectorStore["VectorNamespaceStore"]
        ProviderClass --> ExternalAPI["LLMChatCompletionAPI"]
    end
```
Sources: [server/utils/helpers/index.js:87-127](), [frontend/src/pages/GeneralSettings/LLMPreference/index.jsx:107-129]()

### Diagram: Agent Orchestration & Tool Execution
This diagram bridges the conceptual model of autonomous AI Agents to the runtime orchestration classes and plugins.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Prompt["AgentPromptWithAtSymbol"]
        Task["TaskExecution"]
    end

    subgraph "Code_Entity_Space"
        Prompt --> Handler["AgentHandler"]
        Handler --> Engine["AIbitat"]
        Engine --> Reranker["ToolReranker"]
        Engine --> ProviderInstance["AgentProviderInstance"]
        Task --> Plugins["AgentPluginsCollection"]
        Handler --> MCPLayer["MCPCompatibilityLayer"]
    end
```
Sources: [server/utils/agents/index.js:29-87](), [server/utils/agents/aibitat/index.js:16-126](), [server/utils/agents/aibitat/providers/ai-provider.js:52-64]()

---

## LLM & Embedding Providers

### Custom Model Discovery
AnythingLLM dynamically queries provider APIs to populate available model selections in the user interface.
* **Implementation**: The `getCustomModels` function acts as a dispatcher across supported providers [server/utils/helpers/customModels.js:83-91]().
* **Supported Registry**: The `SUPPORT_CUSTOM_MODELS` array explicitly enumerates all providers, image generation engines, text-to-speech (TTS), and speech-to-text (STT) integrations capable of dynamic model discovery [server/utils/helpers/customModels.js:17-81]().

### Provider Interfaces
To ensure extensibility across 40+ providers, the system enforces structural JSDoc contracts for LLM connectors, embedding engines, and agent providers.
* **BaseLLMProvider**: Defines standard chat completion methods such as `getChatCompletion` and `streamGetChatCompletion` [server/utils/helpers/index.js:35-49]().
* **AgentProviderInstance**: Defines agent-specific tool execution methods like `stream` and `complete`, alongside usage tracking via `getUsage` and `getCumulativeUsage` [server/utils/agents/aibitat/providers/ai-provider.js:52-64]().

Sources: [server/utils/helpers/customModels.js:17-91](), [server/utils/helpers/index.js:35-49](), [server/utils/agents/aibitat/providers/ai-provider.js:52-64]()