<!-- source: DeepWiki mcp.deepwiki.com · repo AsyncFuncAI/deepwiki-open · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [api/config.py](api/config.py)
- [src/app/[owner]/[repo]/page.tsx](src/app/[owner]/[repo]/page.tsx)
- [src/app/page.tsx](src/app/page.tsx)
- [src/components/Ask.tsx](src/components/Ask.tsx)

</details>



This page provides definitions for codebase-specific terminology, architectural concepts, and domain-specific abbreviations used throughout the DeepWiki-Open project.

## Core Concepts & Terminology

### RAG (Retrieval-Augmented Generation)
The core architectural pattern used to provide LLMs with repository-specific context. Instead of relying solely on pre-trained knowledge, the system retrieves relevant code snippets from a local vector database to answer queries.
*   **Implementation**: Handled by the `RAG` class and associated retriever infrastructure.
*   **Data Flow**:
    1.  User query is received via WebSocket in `api/routers/chat.py`.
    2.  Query is embedded using a selected provider configured via `api/config.py`.
    3.  `FAISSRetriever` finds top-k matching documents using FAISS.
    4.  Context is injected into the prompt via prompt builders.
*   **Sources**: [api/config.py:1-192]()

### Wiki Task & Generation
A task-based system for generating documentation asynchronously. The backend manages these as long-running processes, allowing the frontend to subscribe to progress updates via Server-Sent Events (SSE).
*   **WikiTask**: In-memory runtime state for one repository's generation process, including status, pages done, and the generated structure [api/services/wiki/tasks.py:12-30]().
*   **TaskRegistry**: Manages concurrent tasks, ensuring concurrency limits are respected via semaphores and locks.
*   **State Machine**: Tasks move through states like `PENDING`, `INDEXING`, `DETERMINING_STRUCTURE`, `GENERATING`, and terminal `COMPLETED` or `FAILED` states [api/schemas/repo.py:23-30]().
*   **Frontend Subscription**: The `RepoWikiPage` component uses `subscribeWikiTask` to listen for SSE events [src/app/[owner]/[repo]/page.tsx:13-18]().
*   **Sources**: [src/app/[owner]/[repo]/page.tsx:13-18](), [api/schemas/repo.py:23-30](), [api/services/wiki/__init__.py:1-30]()

### Deep Research
An agentic, multi-turn research process that iteratively investigates complex technical topics by traversing the repository multiple times.
*   **Frontend Logic**: Managed in the `Ask` component [src/components/Ask.tsx:1-1427]().
*   **State Tracking**: Uses `ResearchStage` to track progress through stages [src/components/Ask.tsx:61-66]().
*   **Trigger**: Activated by selecting the `deep_research` mode in the UI chat modes [src/components/Ask.tsx:34-41]().
*   **Sources**: [src/components/Ask.tsx:1-1427]()

### Codemap
A structured, code-centric guided tour feature that provides grounded explanations of codebases with citations.
*   **Two-Phase Pipeline**: The backend service generates structured codemaps and enriches them with diagrams and grounding [src/components/Ask.tsx:16-21]().
*   **Frontend Rendering**: Uses the `CodeMap` component to display execution and analysis phases [src/components/Ask.tsx:6-6]().
*   **WebSocket Connection**: Uses `createCodemapWebSocket` for NDJSON event streaming [src/components/Ask.tsx:16-21]().
*   **Sources**: [src/components/Ask.tsx:1-1427]()

### Wiki Structure
A hierarchical representation of the generated documentation, consisting of Sections and Pages.
*   **WikiPage**: Contains the markdown content, importance level, and associated file paths [src/app/[owner]/[repo]/page.tsx:33-43]().
*   **WikiSection**: Groups related `WikiPage` IDs and subsections [src/app/[owner]/[repo]/page.tsx:27-31]().
*   **Comprehensive vs. Concise**: Two generation modes that determine the depth and detail of the tree [src/app/page.tsx:91-91]().
*   **Cache Logic**: Caching is handled via file system utilities and `getCacheKey` using parameters like repository type, owner, repo, and language [src/app/[owner]/[repo]/page.tsx:98-100](), [api/services/wiki/io.py:1-10]()
*   **Sources**: [src/app/[owner]/[repo]/page.tsx:27-43](), [src/app/[owner]/[repo]/page.tsx:98-100](), [src/app/page.tsx:91-91]()

---

## Technical Abbreviations & Components

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AdalFlow** | The library used for building the RAG pipeline and managing LLM clients. | [api/config.py:21-23]() |
| **Embedder** | A component that converts text into numerical vectors. | [api/config.py:178-188]() |
| **Retriever** | Uses FAISS to perform similarity searches across embeddings. | [api/config.py:1-192]() |
| **Generator** | The LLM client responsible for producing text content. | [api/config.py:157-174]() |
| **Dashscope** | Alibaba Cloud's model service, supported via `DashscopeClient`. | [api/config.py:80-80]() |
| **Ollama** | Tool for running models locally (e.g., `qwen3:1.7b`). | [api/config.py:77-77]() |
| **BedrockClient** | AWS Bedrock client supporting models like Claude 3. | [api/config.py:78-78]() |
| **LiteLLMClient** | A client supporting multi-provider integration via LiteLLM. | [api/config.py:75-75]() |

*   **Sources**: [api/config.py:21-82](), [api/config.py:157-188]()

---

## System Architecture Diagrams

### Natural Language to Code Entity Mapping: Backend
This diagram maps high-level RAG and API concepts to specific Python classes and routers.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A[""How_does_auth_work?""]
    end

    subgraph CodeEntitySpace_Backend
        B["chat_router_api/routers/chat.py"]
        C["RAG_api/rag/rag.py"]
        D["Pipeline_api/rag/pipeline.py"]
        E["FAISSRetriever_adalflow"]
        F["get_embedder_api/config.py"]
        G["TaskRegistry_api/services/wiki/tasks.py"]
        H["OpenAIClient_api/clients/openai.py"]
        I["OllamaClient_api/clients/ollama.py"]
        J["WikiTask_api/services/wiki/tasks.py"]
    end

    A -->|"WebSocket_JSON"| B
    B -->|"Execute"| C
    C -->|"prepare_retriever()"| D
    D -->|"Similarity_Search"| E
    C -->|"Vectorize"| F
    B -->|"ManageTasks"| G
    G -->|"TrackState"| J
    B -->|"CallClient"| H
    B -->|"CallClient"| I
```
*   **Sources**: [api/config.py:21-82](), [api/services/wiki/__init__.py:1-30]()

### Natural Language to Code Entity Mapping: Frontend
This diagram maps UI elements to React components and logic.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UI1[""Generate_Wiki"_Button"]
        UI2[""Ask"_Chat_Interface"]
        UI3[""Codemap"_Mode"]
        UI4[""Model_Settings""]
    end

    subgraph CodeEntitySpace_Frontend
        FE1["RepoWikiPage_src/app/[owner]/[repo]/page.tsx"]
        FE2["Ask_src/components/Ask.tsx"]
        FE3["submitWikiTask_src/utils/wikiTask.ts"]
        FE4["LanguageContext_src/contexts/LanguageContext.tsx"]
        FE5["ModelSelectionModal_src/components/ModelSelectionModal.tsx"]
        FE6["createChatWebSocket_src/utils/websocketClient.ts"]
    end

    UI1 -->|"submitWikiTask()"| FE3
    FE3 --> FE1
    UI2 -->|"handleSend()"| FE2
    FE2 -->|"Connect"| FE6
    UI3 -->|"setCodemapMode(true)"| FE2
    UI4 -->|"Open"| FE5
    FE1 -.->|"i18n"| FE4
```
*   **Sources**: [src/app/[owner]/[repo]/page.tsx:1-176](), [src/components/Ask.tsx:1-1427]()

---

## Configuration Keys

The system behavior is managed in `api/config.py`:

*   **`DEEPWIKI_EMBEDDER_TYPE`**: Determines the embedding provider (`openai`, `google`, `ollama`, `bedrock`) [api/config.py:65-65]().
*   **`CONFIG_DIR`**: Path to override the default `api/config/` directory [api/config.py:67-68]().
*   **`CLIENT_CLASSES`**: Registry mapping provider strings to Python client classes [api/config.py:71-82]().
*   **`WIKI_AUTH_MODE`**: Boolean flag to enable/disable wiki generation authentication [api/config.py:59-61]().
*   **`replace_env_placeholders`**: Recursively replaces `${VAR}` placeholders in JSON configuration files with environment variable values [api/config.py:98-128]().

*   **Sources**: [api/config.py:59-82](), [api/config.py:98-128]()