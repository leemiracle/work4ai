<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.qtcreator · page 2 FIM Code Completion · fetched 2026-11-18 -->

# FIM Code Completion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamaconstants.h](llamaconstants.h)
- [llamaplugin.cpp](llamaplugin.cpp)
- [llamaplugin.h](llamaplugin.h)

</details>



The Fill-In-the-Middle (FIM) completion system is the primary real-time coding assistant within the `llama.qtcreator` plugin. It monitors the user's cursor movements in the Qt Creator `TextEditor`, identifies the surrounding code context, and communicates with a `llama.cpp` server to generate and display inline code suggestions.

### System Architecture Overview

The FIM subsystem is integrated into the `LlamaPlugin` class [llamaplugin.h:32-35](). It functions as an event-driven pipeline that bridges the editor's state with the LLM's predictive capabilities.

Title: FIM Data Flow and Component Interaction
```mermaid
graph TD
    subgraph "Qt Creator Editor Space"
        A["TextEditorWidget"] -- "Cursor Movement" --> B["LlamaPlugin::handleCursorPositionChanged"]
        B -- "Debounce (500ms)" --> C["LlamaPlugin::fim"]
        G["LlamaPlugin::fim_render"] -- "Inject TextSuggestion" --> A
    end

    subgraph "FIM Logic (Code Entity Space)"
        C -- "Extract Prefix/Suffix" --> D["LlamaPlugin::fim_ctx_local"]
        D -- "Add RAG Context" --> E["Context Ring Buffer"]
        E -- "JSON POST /completion" --> F["llama.cpp Server"]
        F -- "JSON Response" --> H["LlamaPlugin::fim_on_response"]
        H -- "Cache Results" --> I["QCache m_cacheData"]
        H -- "Filter & Format" --> G
    end

    I -- "Fast Lookup" --> C
```
Sources: [llamaplugin.h:45-63](), [llamaplugin.cpp:63-76](), [llamaplugin.cpp:133-140]()

---

### Core Subsystems

#### FIM Request Lifecycle
Every completion starts with a cursor event. The plugin uses a debounce timer (`m_positionChangedTimer`) to ensure requests are only sent when the user pauses typing [llamaplugin.cpp:68-73](). The `fim` function orchestrates the lifecycle: gathering local context (prefix and suffix relative to the cursor), constructing the FIM-specific prompt format, and managing the asynchronous `QNetworkReply` [llamaplugin.cpp:110-112]().

For details, see [FIM Request Lifecycle](#2.1).

#### Context Ring Buffer
To provide the LLM with relevant information beyond the current file, the plugin maintains a "Context Ring". This system periodically samples code chunks from the active editor, open files, and the clipboard [llamaplugin.h:95-104](). These chunks are deduplicated and synchronized with the server's KV cache to improve the quality of suggestions through Retrieval-Augmented Generation (RAG).

For details, see [Context Ring Buffer](#2.2).

#### Suggestion Rendering and Caching
Once a response is received via `fim_on_response`, it is processed by `fim_render` [llamaplugin.h:57-62](). This component handles the visual injection of suggestions using Qt Creator's `TextSuggestion` API. It also implements a caching layer using `m_cacheData` (a `QCache` keyed by SHA256 hashes of the context) to provide instantaneous suggestions when a user returns to a previously visited code state [llamaplugin.h:91]().

For details, see [Suggestion Rendering and Caching](#2.3).

---

### Integration Points

The FIM system interacts with several Qt Creator core components to provide a seamless experience:

| Component | Role | Code Pointer |
| :--- | :--- | :--- |
| `TextEditorWidget` | Provides the buffer content and cursor position. | [llamaplugin.cpp:134-135]() |
| `TextSuggestion` | Renders the ghost text in the editor. | [llamaplugin.cpp:13]() |
| `TextMark` | Used to annotate lines with performance stats (e.g., ms/token). | [llamaplugin.h:114]() |
| `QNetworkAccessManager` | Handles the HTTP communication with the `llama.cpp` server. | [llamaplugin.h:110]() |

Title: Class Interaction for FIM Triggering
```mermaid
classDiagram
    class LlamaPlugin {
        -QTimer m_positionChangedTimer
        -QCache m_cacheData
        -fim(pos_x, pos_y)
        -fim_on_response()
        -fim_render()
    }
    class TextEditorWidget {
        +textCursor()
        +insertSuggestion()
    }
    class QNetworkAccessManager {
        +post(QNetworkRequest, QByteArray)
    }

    LlamaPlugin --> TextEditorWidget : "Monitors & Injects"
    LlamaPlugin --> QNetworkAccessManager : "Dispatches Requests"
    LlamaPlugin --> LlamaSettings : "Reads nPrefix/nSuffix"
```
Sources: [llamaplugin.h:32-122](), [llamasettings.h:20-50]()

### Configuration
FIM behavior is governed by global settings such as `autoFim` (toggle automatic requests), `nPrefix`/`nSuffix` (size of context window), and various timing parameters [llamaconstants.h:9-11](). These can be toggled via the "Tools -> llama.cpp" menu [llamaplugin.cpp:112-116]().

Sources: [llamaplugin.cpp:112-178](), [llamaconstants.h:1-29]()

---

