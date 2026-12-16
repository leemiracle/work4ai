<!-- source: DeepWiki mcp.deepwiki.com · repo nomic-ai/gpt4all · page 6 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [gpt4all-backend/CMakeLists.txt](gpt4all-backend/CMakeLists.txt)
- [gpt4all-backend/llama.cpp.cmake](gpt4all-backend/llama.cpp.cmake)
- [gpt4all-bindings/python/CHANGELOG.md](gpt4all-bindings/python/CHANGELOG.md)
- [gpt4all-bindings/python/docs/gpt4all_desktop/quickstart.md](gpt4all-bindings/python/docs/gpt4all_desktop/quickstart.md)
- [gpt4all-bindings/python/gpt4all/_pyllmodel.py](gpt4all-bindings/python/gpt4all/_pyllmodel.py)
- [gpt4all-bindings/python/gpt4all/gpt4all.py](gpt4all-bindings/python/gpt4all/gpt4all.py)
- [gpt4all-bindings/python/setup.py](gpt4all-bindings/python/setup.py)
- [gpt4all-chat/CHANGELOG.md](gpt4all-chat/CHANGELOG.md)
- [gpt4all-chat/CMakeLists.txt](gpt4all-chat/CMakeLists.txt)
- [gpt4all-chat/icons/gpt4all_transparent.svg](gpt4all-chat/icons/gpt4all_transparent.svg)
- [gpt4all-chat/metadata/latestnews.md](gpt4all-chat/metadata/latestnews.md)
- [gpt4all-chat/metadata/models.json](gpt4all-chat/metadata/models.json)
- [gpt4all-chat/metadata/models2.json](gpt4all-chat/metadata/models2.json)
- [gpt4all-chat/metadata/models3.json](gpt4all-chat/metadata/models3.json)
- [gpt4all-chat/metadata/release.json](gpt4all-chat/metadata/release.json)
- [gpt4all-chat/qml/HomeView.qml](gpt4all-chat/qml/HomeView.qml)
- [gpt4all-chat/src/chat.cpp](gpt4all-chat/src/chat.cpp)
- [gpt4all-chat/src/chatllm.cpp](gpt4all-chat/src/chatllm.cpp)
- [gpt4all-chat/src/chatmodel.h](gpt4all-chat/src/chatmodel.h)
- [gpt4all-chat/src/jinja_replacements.h](gpt4all-chat/src/jinja_replacements.h)
- [gpt4all-chat/src/toolcallparser.cpp](gpt4all-chat/src/toolcallparser.cpp)
- [gpt4all-chat/src/toolcallparser.h](gpt4all-chat/src/toolcallparser.h)
- [gpt4all-chat/system_requirements.md](gpt4all-chat/system_requirements.md)
- [gpt4all-chat/translations/gpt4all_en_US.ts](gpt4all-chat/translations/gpt4all_en_US.ts)
- [gpt4all-chat/translations/gpt4all_es_MX.ts](gpt4all-chat/translations/gpt4all_es_MX.ts)
- [gpt4all-chat/translations/gpt4all_it_IT.ts](gpt4all-chat/translations/gpt4all_it_IT.ts)
- [gpt4all-chat/translations/gpt4all_pt_BR.ts](gpt4all-chat/translations/gpt4all_pt_BR.ts)
- [gpt4all-chat/translations/gpt4all_ro_RO.ts](gpt4all-chat/translations/gpt4all_ro_RO.ts)
- [gpt4all-chat/translations/gpt4all_zh_CN.ts](gpt4all-chat/translations/gpt4all_zh_CN.ts)
- [gpt4all-chat/translations/gpt4all_zh_TW.ts](gpt4all-chat/translations/gpt4all_zh_TW.ts)

</details>



This glossary defines technical terms, domain concepts, and codebase-specific jargon used within the GPT4All project. It serves as a reference for onboarding engineers to understand the relationships between the Natural Language Space (how users describe features) and the Code Entity Space (actual classes and files).

## Core Architecture Concepts

### LLModel
The base abstraction for all Large Language Models in the GPT4All backend. It provides a common C++ interface for loading models, generating responses, and managing prompt contexts regardless of the underlying implementation (e.g., Llama, GPT-J).
*   **Implementation:** `LLModel` class in [gpt4all-backend/include/gpt4all-backend/llmodel.h:40-100]().
*   **Data Flow:** The chat application interacts with `LLModel` through the `ChatLLM` worker thread to prevent UI blocking.

### GGUF (GPT-Generated Unified Format)
The primary binary format used for distributing LLM weights in GPT4All. It replaced older formats to provide better extensibility and support for diverse model architectures [README.md:106-108]().
*   **Usage:** Models are defined in [gpt4all-chat/metadata/models3.json:1-100]() with specific `filename` extensions ending in `.gguf`.

### Backend Variants
To support diverse hardware, the backend compiles multiple "variants" of the model implementations. These variants are optimized for specific instruction sets (like AVX) or hardware accelerators (CUDA, Metal, Vulkan).
*   **Logic:** Managed in [gpt4all-backend/CMakeLists.txt:56-100]().
*   **Variants include:** `cpu`, `cpu-avxonly`, `cuda`, `metal`, `kompute`, and `vulkan` [gpt4all-backend/CMakeLists.txt:101-130]().

### Sources
*   Sources: [gpt4all-backend/include/gpt4all-backend/llmodel.h](), [gpt4all-backend/CMakeLists.txt](), [README.md]().

---

## Code Entity Mapping: Chat and Generation

The following diagram maps high-level chat concepts to their corresponding classes in the C++ and QML layers.

**Natural Language to Code Entity Space: Chat Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt"]
        B["AI Response"]
        C["System Prompt"]
    end

    subgraph "Code Entity Space (gpt4all-chat)"
        A --> D["Chat::prompt()"]
        D --> E["ChatLLM::prompt()"]
        E --> F["LLModel::prompt()"]
        F --> G["ResponseCallback"]
        G --> B
        C --> H["ChatLLM::m_context"]
    end

    subgraph "Data Storage"
        I["models3.json"]
        I -- "Default Template" --> H
    end
```
*   **Chat:** The high-level controller for a single conversation thread [gpt4all-chat/src/chat.cpp:1-50]().
*   **ChatLLM:** A specialized class that manages the lifecycle of the `LLModel` instance and handles the actual inference loop [gpt4all-chat/src/chatllm.cpp:1-40]().
*   **PromptContext:** A struct containing state like `n_past`, `logits`, and `tokens` used to maintain conversation history [gpt4all-backend/include/gpt4all-backend/llmodel.h:40-60]().

### Sources
*   Sources: [gpt4all-chat/src/chatllm.cpp](), [gpt4all-chat/src/chat.cpp](), [gpt4all-backend/include/gpt4all-backend/llmodel.h]().

---

## Domain Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AVX / AVX2** | Advanced Vector Extensions. Instruction sets for CPU acceleration. GPT4All provides `avxonly` builds for older CPUs [gpt4all-backend/CMakeLists.txt:103-110](). | [gpt4all-backend/CMakeLists.txt:103-110]() |
| **Kompute** | A Vulkan-based GPU computing framework used for cross-vendor GPU acceleration [gpt4all-backend/CMakeLists.txt:60-64](). | [gpt4all-backend/CMakeLists.txt:60-64]() |
| **Metal** | Apple's hardware-accelerated graphics and compute API, used for macOS/iOS acceleration [gpt4all-backend/llama.cpp.cmake:69-74](). | [gpt4all-backend/llama.cpp.cmake:69-74]() |
| **Jinja2 / Minja** | Template engines used to format chat messages into the specific string format a model expects [gpt4all-chat/src/chatllm.cpp:74-100](). | [gpt4all-chat/src/chatllm.cpp:74-100]() |
| **LocalDocs** | A feature allowing users to chat with local files by indexing them into a vector database [gpt4all-chat/CHANGELOG.md:111-112](). | [gpt4all-chat/src/chatllm.cpp:7-10]() |
| **Quantization** | The process of reducing model weight precision (e.g., Q4_0 for 4-bit) to save RAM and increase speed [gpt4all-chat/metadata/models3.json:11-12](). | [gpt4all-chat/metadata/models3.json:11-12]() |

### Sources
*   Sources: [gpt4all-backend/CMakeLists.txt](), [gpt4all-chat/src/chatllm.cpp](), [gpt4all-chat/metadata/models3.json]().

---

## Reasoning and Tool Calling

GPT4All supports models capable of "thinking" or calling external tools (like the Javascript Code Interpreter).

**Code Entity Space: Tool Execution Flow**
```mermaid
graph TD
    subgraph "Inference Engine"
        A["LLModel::prompt()"]
        B["ToolCallParser"]
    end

    subgraph "Logic Layer"
        C["BaseResponseHandler"]
        D["ChatLLM::promptModelWithTools"]
    end

    subgraph "Execution"
        E["Javascript Tool"]
    end

    A -- "Raw Tokens" --> B
    B -- "Detected <think> or tool call" --> C
    C -- "Update UI / State" --> D
    D -- "Execute if Tool" --> E
```

*   **ToolCallParser:** Responsible for identifying specific tags (like `<think>` or tool-specific syntax) within the streaming output of a model [gpt4all-chat/src/chatllm.cpp:122-140]().
*   **Think Tags:** Specialized markers used by models like DeepSeek-R1 to separate internal reasoning from the final answer [gpt4all-chat/CHANGELOG.md:40-41]().
*   **Tool Enums:** Defines the state of the parser (e.g., `ParseState::Complete`) [gpt4all-chat/src/chatllm.cpp:66-68]().

### Sources
*   Sources: [gpt4all-chat/src/chatllm.cpp](), [gpt4all-chat/src/toolcallparser.h](), [gpt4all-chat/CHANGELOG.md]().

---

## Python Bindings Specifics

*   **PyLLModel:** The low-level Python wrapper around the C library `libllmodel` [gpt4all-bindings/python/gpt4all/_pyllmodel.py:1-50]().
*   **Embed4All:** A high-level class specifically for generating text embeddings [gpt4all-bindings/python/gpt4all/gpt4all.py:69-88]().
*   **ChatSession:** A context manager that maintains conversation history and applies Jinja templates automatically [gpt4all-bindings/python/gpt4all/gpt4all.py:64-68]().

### Sources
*   Sources: [gpt4all-bindings/python/gpt4all/gpt4all.py](), [gpt4all-bindings/python/gpt4all/_pyllmodel.py]().