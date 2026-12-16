<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 16 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/.env.example](docker/.env.example)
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



This glossary defines codebase-specific terms, jargon, and domain concepts used within AnythingLLM. It is intended to help onboarding engineers navigate the architectural patterns and data flow of the system.

## Core System Concepts

### Workspace
The primary organizational unit in AnythingLLM. A workspace acts as a container for documents, chat history, and specific configurations (LLM provider, vector database namespace, and agent settings).
*   **Implementation**: Represented by the `workspaces` model in the Prisma schema [server/prisma/schema.prisma:24-52]().
*   **Data Flow**: Workspaces are used to scope vector searches. Each workspace typically maps to a unique "namespace" or "collection" in the underlying vector database [server/utils/helpers/index.js:58-62]().
*   **Key Functions**: `Workspace.setup` and `Workspace.update` handle the lifecycle and configuration of these entities [server/models/workspace.js:1-50]().

### Collector
A standalone microservice (located in `/collector`) responsible for converting various file formats (PDF, DOCX, etc.) or web content into plain text that can be processed by the LLM.
*   **Implementation**: An Express.js server [collector/package.json:25]().
*   **Capabilities**: Uses libraries like `puppeteer` for web scraping [collector/package.json:40](), `tesseract.js` for OCR [collector/package.json:44](), and `pdf-parse` for document extraction [collector/package.json:39]().

### Vector Database (VectorDB)
The storage engine for document embeddings. AnythingLLM supports multiple providers (LanceDB, Pinecone, Chroma, etc.) via a unified interface.
*   **Implementation**: Defined in `BaseVectorDatabaseProvider` typedef [server/utils/helpers/index.js:54-68]().
*   **Selection**: The `getVectorDbClass` helper instantiates the correct provider based on the `VECTOR_DB` environment variable [server/utils/helpers/index.js:84-124]().

### Open Computer
A QEMU-based virtual desktop environment that gives AI agents an isolated Linux machine to perform tasks. It is designed to be a "human-in-the-loop" OS where the agent operates within a specialized environment while the human observes and collaborates [locales/README.zh-CN.md:3-7]().
*   **Implementation**: Built on Debian 13.5.0 with a lightweight XFCE desktop [open-computer/README.md:73-81]().
*   **Key Services**: Includes an `interface-service` for WebSocket orchestration and a `memory-manager` for agent state persistence [open-computer/README.md:77-79]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **RAG** | Retrieval-Augmented Generation. The process of fetching document snippets to provide context to an LLM. | [server/utils/chats/index.js:1-50]() |
| **Embedder** | A model or service that converts text into numerical vectors (embeddings). | [server/utils/helpers/index.js:71-77]() |
| **Slug** | A URL-friendly string generated from a workspace name. | [server/models/systemSettings.js:5]() |
| **MCP** | Model Context Protocol. A standard for connecting LLMs to external data sources and tools. | [server/utils/agents/index.js:18]() |
| **Sane Default** | A fallback configuration used when a specific setting is missing to ensure the system remains functional. | [server/models/systemSettings.js:38-39]() |
| **Aibitat** | The internal conversation orchestration engine for multi-agent interactions. | [server/utils/agents/aibitat/index.js:15]() |
| **Custom Models** | Models fetched dynamically from a provider's API rather than being hardcoded in the UI. | [server/utils/helpers/customModels.js:77-84]() |
| **Model Router** | A system to automatically route chats to specific LLMs based on user-defined rules. | [server/utils/helpers/updateENV.js:10-13]()

---

## Configuration & Environment

### updateENV
A utility function used to modify the `.env` file at runtime. This allows the UI to update system-level settings (like API keys) without manual file editing.
*   **Validation**: Uses a `KEY_MAPPING` object to define validation checks (e.g., `isNotEmpty`, `isValidURL`) for every supported environment variable [server/utils/helpers/updateENV.js:4-282]().

### SystemSettings
A database-backed model that stores non-sensitive application configurations that do not belong in the `.env` file (e.g., footer data, custom app names).
*   **Implementation**: Managed via the `SystemSettings` object in [server/models/systemSettings.js:36-107]().
*   **Field Protection**: Distinguishes between `publicFields` (accessible to all) and `protectedFields` (admin only) [server/models/systemSettings.js:40-68]().

---

## Architectural Diagrams

### Diagram: Natural Language to Code Entities (Chat Flow)
This diagram illustrates how a user's request moves from the UI into the core logic, showing the association between conceptual names and code symbols.

```mermaid
graph TD
    subgraph "Frontend_React"
        A["User_Input"] --> B["ChatContainer.jsx"]
        B --> C["useChat_Hook"]
    end

    subgraph "Server_Node_Express"
        C --> D["/workspace/:slug/chat_Route"]
        D --> E["streamChatWithWorkspace_Function"]
        E --> F["resolveLLMConnector_Function"]
        E --> G["getVectorDbClass_Helper"]
        
        subgraph "Logic_Entities"
            F --> H["OpenAiLLM_Class / AnthropicLLM_Class"]
            G --> I["LanceDb_Class / Pinecone_Class"]
        end
    end

    subgraph "Data_Layer"
        I --> J["Vector_Storage_Namespace"]
        H --> K["LLM_API_External"]
    end
```
**Sources**: [server/utils/helpers/index.js:84-144](), [server/utils/chats/stream.js:19-68](), [frontend/src/locales/en/common.js:172-241]()

### Diagram: Agent Orchestration & Tool Execution
This diagram bridges the concept of "AI Agents" to the `AgentHandler` and `AIbitat` classes that manage the execution lifecycle.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserMsg["User_Prompt_with_@agent"]
        Decision["Tool_Selection"]
        Exec["Action_Execution"]
    end

    subgraph "Code_Entity_Space"
        UserMsg --> AH["AgentHandler_Class"]
        AH --> AI["AIbitat_Instance"]
        AI --> TR["ToolReranker_Utility"]
        AI --> PI["AgentProviderInstance"]
        Exec --> AP["AgentPlugins_Collection"]
        AH --> MCP["MCPCompatibilityLayer"]
    end
```
**Sources**: [server/utils/agents/index.js:18-30](), [server/utils/agents/aibitat/index.js:15-113](), [server/utils/agents/aibitat/providers/ai-provider.js:46-54]()

---

## LLM & Embedding Providers

### Custom Model Discovery
AnythingLLM dynamically fetches available models from providers that support an API list endpoint (e.g., Ollama, LocalAI, OpenRouter).
*   **Function**: `getCustomModels` acts as a router to fetch models based on the selected provider [server/utils/helpers/customModels.js:77-192]().
*   **Provider Support**: The `SUPPORT_CUSTOM_MODELS` array lists all providers that support dynamic model fetching [server/utils/helpers/customModels.js:17-75](). This includes specialized logic for OpenAI-compatible endpoints, Anthropic, Gemini, and local runners like LM Studio and Ollama.

### Provider Interfaces
To maintain a multi-provider architecture, the system relies on standardized JSDoc typedefs that define the expected structure of LLM and Vector classes.
*   **BaseLLMProvider**: Defines methods like `getChatCompletion` and `streamGetChatCompletion` [server/utils/helpers/index.js:35-49]().
*   **BaseEmbedderProvider**: Defines methods for `embedTextInput` and `embedChunks` [server/utils/helpers/index.js:74-80]().
*   **AgentProviderInstance**: Specifically for agent-capable models, defining `stream` and `complete` methods with tool-calling support [server/utils/agents/aibitat/providers/ai-provider.js:46-54]().

---
**Sources**:
- [server/utils/helpers/updateENV.js:4-282]()
- [server/models/systemSettings.js:5]()
- [server/models/systemSettings.js:36-107]()
- [server/prisma/schema.prisma:24-52]()
- [server/utils/agents/index.js:18]()
- [server/utils/agents/aibitat/index.js:15]()
- [server/utils/agents/aibitat/providers/ai-provider.js:46-54]()
- [server/utils/chats/index.js:1-50]()
- [server/utils/chats/stream.js:19-68]()
- [server/utils/helpers/customModels.js:17-75]()
- [server/utils/helpers/customModels.js:77-192]()
- [server/utils/helpers/index.js:35-49]()
- [server/utils/helpers/index.js:54-68]()
- [server/utils/helpers/index.js:58-62]()
- [server/utils/helpers/index.js:71-77]()
- [server/utils/helpers/index.js:74-80]()
- [server/utils/helpers/index.js:84-124]()
- [server/utils/helpers/index.js:84-144]()
- [server/models/workspace.js:1-50]()
- [collector/package.json:25]()
- [collector/package.json:39]()
- [collector/package.json:40]()
- [collector/package.json:44]()
- [frontend/src/locales/en/common.js:172-241]()
- [locales/README.zh-CN.md:3-7]()
- [open-computer/README.md:73-81]()
- [open-computer/README.md:77-79]()