<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.qtcreator · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE](LICENSE)
- [LlamaCpp.json.in](LlamaCpp.json.in)
- [README.md](README.md)
- [llama.qrc](llama.qrc)
- [llamaconstants.h](llamaconstants.h)
- [llamaplugin.cpp](llamaplugin.cpp)
- [llamaplugin.h](llamaplugin.h)
- [screenshots/qtcreator-llamacpp-chat.webp](screenshots/qtcreator-llamacpp-chat.webp)
- [screenshots/qtcreator-llamacpp-settings.png](screenshots/qtcreator-llamacpp-settings.png)
- [screenshots/qtcreator-llamacpp-settings@2x.webp](screenshots/qtcreator-llamacpp-settings@2x.webp)
- [screenshots/qtcreator-llamacpp-text.png](screenshots/qtcreator-llamacpp-text.png)

</details>



The `llama.qtcreator` plugin is a lightweight, high-performance extension for Qt Creator that integrates local Large Language Models (LLMs) directly into the development workflow. It leverages `llama.cpp` as a backend server to provide two primary features: **FIM (Fill-In-the-Middle) Code Completion** and an interactive **LLM Chat Interface** equipped with agentic tools.

The plugin is designed to be efficient enough for consumer-grade hardware while providing advanced IDE features like speculative decoding and smart context management.

## Key Features

The plugin architecture revolves around two main interaction patterns:

### 1. FIM Code Completion
This subsystem provides real-time, ghost-text style suggestions as you type or move the cursor. It uses a "Fill-In-the-Middle" approach, sending the code before (prefix) and after (suffix) the cursor to the LLM to predict the missing code.
*   **Automatic Suggestions:** Triggers on cursor movement with a configurable debounce [llamaplugin.cpp:68-73]().
*   **Manual Trigger:** Can be invoked via `Ctrl+G` [llamaplugin.cpp:129-141]().
*   **Context Ring:** A sophisticated system that collects snippets from open files, recently edited lines, and the clipboard to provide the LLM with relevant project context [llamaplugin.h:94-103]().

### 2. LLM Chat Interface
A full-featured chat interface integrated as a Qt Creator editor type (`LlamaCpp.ChatViewer`) [llamaconstants.h:20]().
*   **Conversations:** Supports branching conversation trees, allowing users to edit previous messages and create new paths [llamachateditor.cpp:37-38]().
*   **Multi-modal:** Supports dragging and dropping images or source files directly into the chat [llamachatinput.cpp:25-27]().
*   **Tool Use:** The LLM can interact with the IDE and filesystem through a suite of tools (e.g., reading files, running builds, or searching via regex) [llamachatmanager.cpp:38]().

## System Integration

The following diagram illustrates how the plugin bridges the "Natural Language Space" (User Chat/Prompts) with the "Code Entity Space" (Qt Creator's internal APIs).

**Diagram: IDE Integration and Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input"]
        ChatUI["ChatMessage / ChatInput"]
        Locator["LlamaLocatorFilter (ll)"]
    end

    subgraph "Plugin Orchestration"
        Plugin["LlamaPlugin"]
        CManager["ChatManager"]
        FIM["FIM Logic"]
    end

    subgraph "Code Entity Space"
        TCursor["QTextCursor"]
        TDoc["TextEditor::TextDocument"]
        Proj["ProjectExplorer::Project"]
        Build["BuildStep / RunConfiguration"]
    end

    User --> ChatUI
    ChatUI --> CManager
    Locator --> CManager
    
    CManager --> Plugin
    Plugin --> FIM
    
    FIM -- "Prefix/Suffix" --> TCursor
    CManager -- "editfile_tool" --> TDoc
    CManager -- "build_project_tool" --> Proj
    CManager -- "run_project_tool" --> Build
```
Sources: [llamaplugin.cpp:133-140](), [llamalocatorfilter.cpp:27](), [llamachatmanager.cpp:38](), [tools/editfile_tool.h:1-10]()

## Codebase Organization

The plugin is structured into several functional areas, utilizing Qt's signal/slot mechanism and Qt Creator's internal library APIs (Core, TextEditor, and ProjectExplorer).

| Component | Role | Primary Files |
| :--- | :--- | :--- |
| **Plugin Entry** | Initializes menus, actions, and settings. | [llamaplugin.cpp](), [llamaplugin.h]() |
| **Backend** | Manages network requests and tool execution. | [llamachatmanager.cpp](), [llamaplugin.cpp]() |
| **UI Views** | Chat editors, sidebar navigation, and settings pages. | [llamachateditor.cpp](), [llamaconversationsview.cpp]() |
| **Rendering** | Markdown parsing and custom syntax highlighting. | [markdownrenderer.cpp](), [llamasyntaxhighlighter.cpp]() |
| **Tools** | Agentic filesystem and project interactions. | [tools/tool.h](), [tools/factory.h]() |

**Diagram: Internal Class Relationships**
```mermaid
classDiagram
    class LlamaPlugin {
        +initialize()
        +fim()
        -m_networkManager: QNetworkAccessManager
    }
    class ChatManager {
        <<Singleton>>
        +createConversation()
        +sendMessage()
        -m_storage: LlamaStorage
    }
    class ChatEditor {
        +setConversation()
        -m_input: ChatInput
    }
    class Tool {
        <<Abstract>>
        +execute()
    }

    LlamaPlugin --> ChatManager : "orchestrates"
    ChatEditor --> ChatManager : "requests generation"
    ChatManager --> Tool : "invokes"
    ChatManager --> LlamaStorage : "persists to SQLite"
```
Sources: [llamaplugin.h:32-123](), [llamachatmanager.h:20-50](), [llamachateditor.h:15-30](), [tools/tool.h:10-20]()

## Getting Started

To use the plugin, you must have a `llama.cpp` server instance running locally or access to a compatible remote endpoint.

1.  **Install the Server:** Download or build `llama.cpp` [README.md:30-51]().
2.  **Start the Model:** Run the server with a FIM-compatible model (e.g., Qwen2.5-Coder) [README.md:53-80]().
3.  **Configure Qt Creator:** Set the server URL and API key in `Tools > Options > LlamaCpp` [llamaplugin.cpp:108-111]().

For detailed instructions on installation and recommended model tiers, see **[Getting Started](#1.1)**.

## Technical Deep Dives

For further exploration of the codebase, refer to the following sections:

*   **[Plugin Architecture](#1.2):** Details on the CMake build system, plugin metadata, and Qt Creator integration points.
*   **[FIM Code Completion](#2):** How the plugin monitors the editor and manages the context ring buffer.
*   **[Chat Interface](#3):** Deep dive into the ChatManager, streaming responses, and the SQLite storage layer.
*   **[LLM Tool System](#5):** Documentation on how the LLM interacts with the filesystem and project build system.
*   **[IDE Integration Points](#7):** Details on the Locator filter, status bar, and project panels.

Sources: [llamaplugin.cpp:1-127](), [CMakeLists.txt:1-107](), [README.md:1-104]()

---

