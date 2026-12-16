<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.qtcreator · page 11 Glossary · fetched 2026-11-18 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [llamachatmanager.cpp](llamachatmanager.cpp)
- [llamachatmanager.h](llamachatmanager.h)
- [llamaconstants.h](llamaconstants.h)
- [llamaconversationsview.cpp](llamaconversationsview.cpp)
- [llamamarkdownwidget.cpp](llamamarkdownwidget.cpp)
- [llamamarkdownwidget.h](llamamarkdownwidget.h)
- [llamaplugin.cpp](llamaplugin.cpp)
- [llamaplugin.h](llamaplugin.h)
- [llamasettings.cpp](llamasettings.cpp)
- [llamasettings.h](llamasettings.h)
- [llamastorage.cpp](llamastorage.cpp)
- [llamastorage.h](llamastorage.h)
- [llamathinkingsectionparser.cpp](llamathinkingsectionparser.cpp)
- [llamathinkingsectionparser.h](llamathinkingsectionparser.h)
- [llamatypes.h](llamatypes.h)
- [tools/factory.h](tools/factory.h)
- [tools/tool.h](tools/tool.h)
- [toolsettingswidget.cpp](toolsettingswidget.cpp)
- [toolsettingswidget.h](toolsettingswidget.h)

</details>



This glossary defines technical terms, abbreviations, and domain-specific concepts used throughout the `llama.qtcreator` codebase. It serves as a reference for onboarding engineers to understand the mapping between high-level LLM concepts and their specific implementations in this plugin.

## Core Concepts

### FIM (Fill-In-The-Middle)
A technique used for code completion where the LLM is provided with text appearing before (prefix) and after (suffix) the cursor. The model then predicts the "middle" content.
*   **Implementation**: Triggered in `LlamaPlugin::fim` [llamaplugin.cpp:138-140]().
*   **Data Flow**: `fim_ctx_local` extracts context [llamaplugin.cpp:78-81](), which is sent to the `/infill` endpoint [llamasettings.cpp:59-59]().

### Context Ring
A mechanism to provide the LLM with relevant code snippets from outside the immediate file being edited to improve completion quality.
*   **Entity**: `m_ringChunks` [llamaplugin.h:102-102]().
*   **Mechanism**: Periodically updated via `LlamaPlugin::ring_update` [llamaplugin.cpp:68-68](). It gathers "chunks" of code from open editors and the clipboard.

### Tool System (Agentic Workflow)
A framework allowing the Chat interface to execute local IDE actions (reading files, building projects, searching) by emitting specific JSON payloads that the plugin intercepts and executes.
*   **Registry**: `ToolFactory` manages available tools [tools/factory.h:1-20]().
*   **Execution**: `ChatManager::executeToolAndSendResult` handles the lifecycle of a tool call [llamachatmanager.h:74-77]().

---

## Code Entity Mapping

The following diagram bridges the gap between natural language concepts and the specific C++ classes and files that implement them.

### System Architecture: Code Entity Space
"The LlamaPlugin acts as the orchestrator for FIM, while ChatManager handles the stateful conversation tree and tool execution."

```mermaid
graph TD
    subgraph "Core Integration"
        A["LlamaPlugin"] -- "Registers" --> B["LlamaLocatorFilter"]
        A -- "Manages" --> C["LlamaProjectPanel"]
    end

    subgraph "FIM Subsystem"
        A -- "Triggers" --> D["fim()"]
        D -- "Uses" --> E["m_cacheData (QCache)"]
        D -- "Context" --> F["m_ringChunks"]
    end

    subgraph "Chat Subsystem"
        G["ChatManager (Singleton)"] -- "Persistence" --> H["Storage (SQLite)"]
        G -- "UI" --> I["ChatEditor"]
        G -- "Logic" --> J["ToolFactory"]
    end

    class A,B,C,G,H,I,J codeEntity;
```
**Sources**: [llamaplugin.cpp:97-178](), [llamachatmanager.cpp:92-112](), [llamastorage.cpp:73-80]()

### Data Flow: Message Persistence and Branching
"Conversations are not linear; they are trees of Message objects stored in SQLite, identified by leafNodeId."

```mermaid
graph LR
    subgraph "Database: llamacpp.db"
        DB_CONV["conversations table"]
        DB_MSG["messages table"]
    end

    subgraph "Code: llamatypes.h"
        M_STRUCT["struct Message"]
        C_STRUCT["struct Conversation"]
    end

    subgraph "Logic: llamastorage.cpp"
        SAVE["Storage::saveMessage()"]
        QUERY["Storage::filterByLeafNodeId()"]
    end

    M_STRUCT -- "Maps to" --> DB_MSG
    C_STRUCT -- "Maps to" --> DB_CONV
    SAVE -- "SQL INSERT" --> DB_MSG
    QUERY -- "SQL SELECT JOIN" --> DB_MSG
```
**Sources**: [llamatypes.h:1-50](), [llamastorage.cpp:91-112](), [llamastorage.cpp:169-182]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Aspect** | A Qt Creator utility class for managing settings with UI synchronization. | `llamasettings.h` |
| **Chunk** | A small block of code (default 64 lines) stored in the Context Ring. | [llamaplugin.h:95-101]() |
| **currNode** | The ID of the currently active message in a conversation branch. | [llamatypes.h:32-32]() |
| **Leaf Node** | The final message in a conversation branch; used to reconstruct history. | [llamachatmanager.cpp:170-175]() |
| **MessageExtra** | A variant-based system for storing non-text data (images, tool results). | [llamatypes.h:1-20]() |
| **SSE** | Server-Sent Events; used for streaming LLM responses. | `llamachatmanager.cpp` |
| **TextMark** | A Qt Creator UI element used to highlight or annotate code lines. | [llamaplugin.h:114-114]() |
| **Thinking Section** | Content wrapped in `<think>` tags, rendered as a collapsible UI element. | [llamathinkingsectionparser.cpp:5-17]() |

---

## Domain Concepts

### Thinking Section Parsing
Modern models often output a "chain of thought" inside `<think>` tags. The plugin parses these to provide a distinct UI experience.
*   **Parser**: `ThinkingSectionParser` [llamathinkingsectionparser.h:9-22]().
*   **Rendering**: Converted to HTML `<details>` and `<summary>` tags for the `MarkdownLabel` [llamathinkingsectionparser.cpp:45-60]().

### Markdown Rendering Pipeline
The plugin uses a custom renderer to handle LLM output, supporting syntax highlighting and interactive tool buttons.
1.  **md4c**: A fast C Markdown parser used as the backend [CMakeLists.txt:32-38]().
2.  **MarkdownRenderer**: Replays md4c events into a `QTextDocument` [markdownrenderer.h]().
3.  **MarkdownLabel**: A widget that throttles updates (33ms/30fps) to prevent UI lag during streaming [llamamarkdownwidget.cpp:117-122]().

### Server Props
Metadata fetched from the `llama.cpp` server (e.g., model path, context size, supported modalities).
*   **Structure**: `LlamaCppServerProps` [llamatypes.h]().
*   **Sync**: Managed by `ChatManager::refreshServerProps` [llamachatmanager.cpp:127-157]().

**Sources**: [llamathinkingsectionparser.cpp:1-113](), [llamamarkdownwidget.cpp:57-113](), [llamachatmanager.cpp:132-157]()