# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llamasettings.cpp](llamasettings.cpp)
- [llamasettings.h](llamasettings.h)
- [screenshots/qtcreator-llamacpp-chat.webp](screenshots/qtcreator-llamacpp-chat.webp)
- [screenshots/qtcreator-llamacpp-quick@2x.webp](screenshots/qtcreator-llamacpp-quick@2x.webp)
- [screenshots/qtcreator-llamacpp-settings.png](screenshots/qtcreator-llamacpp-settings.png)
- [screenshots/qtcreator-llamacpp-settings@2x.webp](screenshots/qtcreator-llamacpp-settings@2x.webp)
- [screenshots/qtcreator-llamacpp-text.png](screenshots/qtcreator-llamacpp-text.png)
- [screenshots/qtcreator-llamacpp-text@2x.webp](screenshots/qtcreator-llamacpp-text@2x.webp)
- [screenshots/qtcreator-llamacpp-widgets@2x.webp](screenshots/qtcreator-llamacpp-widgets@2x.webp)
- [toolsettingswidget.cpp](toolsettingswidget.cpp)
- [toolsettingswidget.h](toolsettingswidget.h)

</details>



This guide provides a technical walkthrough for setting up the `llama.qtcreator` plugin. It covers the external dependencies, model requirements, and the internal configuration structures required to enable LLM-assisted features within Qt Creator.

## Prerequisites: llama.cpp Server

The plugin acts as a client to a `llama.cpp` server instance. The server must be accessible via HTTP (defaulting to `http://127.0.0.1:8012`) to handle Fill-In-the-Middle (FIM) and Chat requests.

### Installation
*   **macOS**: `brew install llama.cpp` [README.md:40-40]()
*   **Windows**: `winget install llama.cpp` [README.md:45-45]()
*   **Other**: Build from source or download binaries from the [official releases](https://github.com/ggml-org/llama.cpp/releases). [README.md:51-51]()

### Recommended Models and VRAM Tiers
The plugin requires **FIM-compatible** models for code completion. The following `llama-server` configurations are recommended based on available hardware:

| VRAM Tier | Recommended Command | Model Series |
| :--- | :--- | :--- |
| **> 16GB** | `llama-server --fim-qwen-7b-default` | Qwen 7B [README.md:60-61]() |
| **< 16GB** | `llama-server --fim-qwen-3b-default` | Qwen 3B [README.md:66-67]() |
| **< 8GB** | `llama-server --fim-qwen-1.5b-default` | Qwen 1.5B [README.md:72-73]() |

## Configuration Architecture

Settings are managed via the `LlamaSettings` class, which inherits from `Utils::AspectContainer`. This architecture allows settings to be treated as "Aspects" (e.g., `BoolAspect`, `StringAspect`) that handle their own default values, UI labels, and persistence.

### Natural Language to Code Entity Mapping: Settings
The following diagram bridges the user-facing settings UI to the internal `LlamaSettings` member variables.

**Diagram: Settings Entity Mapping**
```mermaid
graph TD
    subgraph "UI Settings Page"
        UI_Endpoint["'Endpoint' LineEdit"]
        UI_AutoFIM["'Auto FIM' Checkbox"]
        UI_Tools["'Tools' TreeView"]
    end

    subgraph "Code Entity Space (LlamaSettings)"
        direction LR
        S_Class["LlamaSettings Class"]
        S_Endpoint["endpoint (StringAspect)"]
        S_AutoFIM["autoFim (BoolAspect)"]
        S_Tools["enabledToolsList (StringListAspect)"]
    end

    UI_Endpoint -->|binds to| S_Endpoint
    UI_AutoFIM -->|binds to| S_AutoFIM
    UI_Tools -->|populates| S_Tools
    S_Class --- S_Endpoint
    S_Class --- S_AutoFIM
    S_Class --- S_Tools
```
**Sources:** [llamasettings.h:12-67](), [llamasettings.cpp:46-176]()

## First-Run Setup

### 1. Plugin Installation
After building the plugin, it must be enabled within Qt Creator. The core entry point for the settings UI is the `ToolsSettingsPage`, which registers itself under the `LlamaCpp` category. [llamasettings.cpp:18-25]()

### 2. Connection Settings
Navigate to `Tools > Options > LlamaCpp`.
*   **Endpoint**: Set to your `llama-server` infill address (default: `http://127.0.0.1:8012/infill`). [llamasettings.cpp:55-59]()
*   **API Key**: Optional field for authenticated server instances. [llamasettings.cpp:63-68]()

### 3. FIM Parameters
The Fill-In-the-Middle (FIM) behavior is governed by prefix/suffix line counts:
*   **nPrefix**: Number of lines before the cursor (Default: 256). [llamasettings.cpp:71-77]()
*   **nSuffix**: Number of lines after the cursor (Default: 64). [llamasettings.cpp:79-85]()
*   **tMaxPredictMs**: Maximum time allowed for prediction (Default: 1000ms). [llamasettings.cpp:112-117]()

### 4. Tool System Configuration
The plugin includes an agentic tool system. Tools must be explicitly enabled in the "Tools" sub-page of the settings.

**Diagram: Tool Initialization Flow**
```mermaid
sequenceDiagram
    participant U as User (UI)
    participant W as ToolsSettingsWidget
    participant F as ToolFactory
    participant S as LlamaSettings

    U->>W: Opens Tools Settings
    W->>F: instance().creatorsList()
    F-->>W: List of available tools
    W->>W: fillModel()
    W->>S: enabledToolsList()
    S-->>W: Current enabled tools
    W->>W: updateModelFromEnabledTools()
    U->>W: Toggles Checkbox
    W->>S: enabledToolsList.setValue()
    U->>W: Clicks Apply
    W->>S: writeSettings()
```
**Sources:** [toolsettingswidget.cpp:50-87](), [toolsettingswidget.cpp:163-177](), [llamasettings.cpp:18-25]()

## Project-Specific Overrides

The plugin supports per-project configuration via `LlamaProjectSettings`. This allows developers to disable the plugin for specific projects or override global defaults.

*   **useGlobalSettings**: A `BoolAspect` determining if the project should fall back to global plugin settings. [llamasettings.h:82-82]()
*   **enableLlamaCpp**: A project-level toggle to completely silence the plugin for the current session. [llamasettings.h:81-81]()

**Sources:** [llamasettings.h:71-83]()

## Summary of Key Classes

| Class | Role |
| :--- | :--- |
| `LlamaSettings` | Container for all global plugin configurations (FIM, Chat, Sampling). [llamasettings.h:12-67]() |
| `LlamaProjectSettings` | Handles per-project `.user` file persistence for plugin state. [llamasettings.h:71-83]() |
| `ToolsSettingsPage` | Implementation of `Core::IOptionsPage` for Qt Creator integration. [llamasettings.cpp:18-25]() |
| `ToolsSettingsWidget` | The UI component for enabling/disabling LLM tools. [toolsettingswidget.h:16-53]() |

**Sources:** [llamasettings.h:1-92](), [toolsettingswidget.h:1-56]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE](LICENSE)
- [LlamaCpp.json.in](LlamaCpp.json.in)
- [llama.qrc](llama.qrc)
- [llamaconstants.h](llamaconstants.h)
- [llamaicons.h](llamaicons.h)
- [llamaplugin.cpp](llamaplugin.cpp)
- [llamaplugin.h](llamaplugin.h)
- [llamaprojectpanel.cpp](llamaprojectpanel.cpp)
- [llamaprojectpanel.h](llamaprojectpanel.h)
- [llamatr.h](llamatr.h)

</details>



The **llama.qtcreator** plugin is built as a native extension for Qt Creator, leveraging the `ExtensionSystem` to integrate LLM-powered features directly into the IDE's workflow. It follows the standard Qt Creator plugin lifecycle, utilizing a central entry point to orchestrate various subsystems including FIM (Fill-In-the-Middle) completion, a threaded chat interface, and an agentic tool system.

## Plugin Entry Point: LlamaPlugin

The `LlamaPlugin` class is the central hub of the extension. It inherits from `ExtensionSystem::IPlugin` and manages the initialization of UI components, network communication, and event filtering for the text editor.

### Lifecycle and Initialization
1.  **Metadata**: The plugin defines its identity and dependencies in `LlamaCpp.json.in` [LlamaCpp.json.in:1-15](), which is processed into the `Q_PLUGIN_METADATA` macro [llamaplugin.h:35-35]().
2.  **Initialize**: During `LlamaPlugin::initialize()`, the plugin registers its translation files [llamaplugin.cpp:99-106](), creates the "llama.cpp" menu in the Tools container [llamaplugin.cpp:112-116](), and sets up core actions like "New Conversation" and "Request Suggestion" [llamaplugin.cpp:118-141]().
3.  **Delayed Initialization**: The plugin uses `delayedInitialize()` to perform non-critical setup after the main IDE UI is visible.

### Key Integration Components
The plugin hooks into several Qt Creator subsystems:
*   **Core**: Uses `ActionManager` for command registration and `EditorManager` to handle chat document types [llamaplugin.cpp:119-127]().
*   **ProjectExplorer**: Integrates per-project settings via `LlamaCppProjectPanelFactory` [llamaprojectpanel.cpp:57-71]().
*   **TextEditor**: Monitors cursor movements and document changes to trigger FIM requests [llamaplugin.cpp:68-73]().

**Sources:** [llamaplugin.h:32-43](), [llamaplugin.cpp:97-178](), [llamaprojectpanel.cpp:57-71]()

## Build System and Libraries

The project uses CMake and the `add_qtc_plugin` macro provided by the Qt Creator build environment. It bundles specific 3rd-party logic as static libraries to maintain a clean dependency graph.

### CMake Layout
The `CMakeLists.txt` defines three primary targets:
1.  **md4c**: A static library wrapping the `md4c` C parser for Markdown processing [CMakeLists.txt:32-38]().
2.  **LlamaSpinner**: A static Qt Designer plugin used for the animated loading indicators in the chat interface [CMakeLists.txt:40-46]().
3.  **LlamaCpp**: The main plugin binary which links against `QtCreator::Core`, `QtCreator::TextEditor`, and `QtCreator::ProjectExplorer` [CMakeLists.txt:48-61]().

### Plugin Structure Diagram
This diagram shows how the `LlamaPlugin` acts as the coordinator between the IDE's internal services and the plugin's internal subsystems.

**Plugin-to-IDE Integration**
```mermaid
graph TD
    subgraph "Qt Creator Core"
        ActionManager["Core::ActionManager"]
        EditorManager["Core::EditorManager"]
        ProjectManager["ProjectExplorer::ProjectManager"]
    end

    subgraph "LlamaPlugin Entry Point"
        LP["LlamaPlugin [llamaplugin.cpp]"]
        LPS["LlamaProjectSettings [llamaprojectpanel.cpp]"]
    end

    subgraph "Internal Subsystems"
        FIM["FIM Completion Logic"]
        CM["ChatManager [llamachatmanager.cpp]"]
        Storage["LlamaStorage [llamastorage.cpp]"]
    end

    LP -->|Registers Actions| ActionManager
    LP -->|Opens LLAMACPP_VIEWER_ID| EditorManager
    LPS -->|Hooks| ProjectManager
    LP -->|Triggers| FIM
    LP -->|Orchestrates| CM
    CM -->|Persists Data| Storage
```
**Sources:** [CMakeLists.txt:1-103](), [llamaplugin.cpp:1-50](), [llamaprojectpanel.cpp:7-13]()

## Integration Points

The plugin integrates into the IDE through several distinct "Contexts" and "Factories."

| Integration Point | Implementation Class | Purpose |
| :--- | :--- | :--- |
| **Global Settings** | `LlamaSettings` | Manages server URLs, API keys, and sampling parameters [llamasettings.h](). |
| **Project Settings** | `LlamaProjectSettings` | Enables/disables the plugin on a per-project basis [llamaprojectpanel.cpp:32-54](). |
| **Editor Type** | `LlamaChatEditor` | Provides a custom editor for `.qtcreator` chat files [llamachateditor.h](). |
| **Sidebar** | `ConversationsView` | A navigation widget for browsing chat history [llamaconversationsview.h](). |
| **Locator** | `LlamaLocatorFilter` | Adds the `ll` filter to the Ctrl+K locator for quick prompts [llamalocatorfilter.h](). |

### Data Flow: FIM and Network
The plugin maintains its own `QNetworkAccessManager` to communicate with the `llama.cpp` server. FIM requests are debounced using a `QTimer` (`m_positionChangedTimer`) to prevent flooding the server during rapid typing [llamaplugin.cpp:69-73]().

**FIM Request Entity Mapping**
```mermaid
sequenceDiagram
    participant Editor as "TextEditor::TextEditorWidget"
    participant LP as "LlamaPlugin [llamaplugin.cpp]"
    participant NAM as "QNetworkAccessManager"
    participant Server as "llama.cpp Server"

    Editor->>LP: handleCursorPositionChanged()
    LP->>LP: start m_positionChangedTimer (Debounce)
    Note over LP: Timer Expires
    LP->>LP: fim_ctx_local() [Extract Context]
    LP->>NAM: post(QNetworkRequest)
    NAM->>Server: /infill JSON Payload
    Server-->>NAM: JSON Response
    NAM-->>LP: fim_on_response()
    LP->>Editor: fim_render() [Inject TextSuggestion]
```
**Sources:** [llamaplugin.cpp:63-76](), [llamaplugin.h:56-62](), [llamaplugin.h:107-111]()

## Static Assets and Resources
The plugin utilizes a Qt Resource file (`llama.qrc`) to manage its visual identity:
*   **Icons**: High-resolution PNGs and SVGs for the "Llama" logo used in menus and settings [llama.qrc:3-6]().
*   **Fonts**: Includes `heroicons_outline.ttf` to provide iconography for the chat input interface (e.g., Send, Stop, and Attachment buttons) [llama.qrc:7]().
*   **Translations**: Loaded dynamically based on the IDE's UI language settings [llamaplugin.cpp:101-106]().

**Sources:** [llama.qrc:1-10](), [llamaplugin.cpp:75-75](), [llamaicons.h:1-7]()

---

# Page: FIM Code Completion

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

# Page: FIM Request Lifecycle

# FIM Request Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamaconstants.h](llamaconstants.h)
- [llamaplugin.cpp](llamaplugin.cpp)
- [llamaplugin.h](llamaplugin.h)

</details>



The Fill-In-the-Middle (FIM) request lifecycle is the core mechanism by which `llama.qtcreator` provides real-time code completions. It manages the transition from a user's cursor movement in the Qt Creator `TextEditor` to a structured inference request sent to a `llama.cpp` server, and finally to the rendering of ghost text suggestions.

## Lifecycle Overview

The lifecycle is orchestrated by the `LlamaPlugin` class and follows a strict sequence of event filtering, debouncing, context preparation, and asynchronous network communication.

### 1. Trigger and Debounce
The lifecycle begins when the user moves the cursor or types in an active editor. `LlamaPlugin` connects to the `cursorPositionChanged` signal of the current `TextEditorWidget` [llamaplugin.cpp:210-213]().

To prevent flooding the server with requests during rapid typing, a debounce mechanism is employed:
1.  `handleCursorPositionChanged` is triggered [llamaplugin.cpp:323-333]().
2.  The `m_positionChangedTimer` is started with a delay (default 250ms) [llamaplugin.cpp:69-73]().
3.  If another movement occurs before the timer fires, the timer is reset.
4.  Upon timeout, `handleCursorPositionChangedDelayed` is executed [llamaplugin.cpp:335-348]().

### 2. Context Extraction (FIM Context)
Once debounced, the plugin extracts the "Prefix" and "Suffix" relative to the cursor. This is handled by `fim_ctx_local` [llamaplugin.cpp:557-560]().

*   **Prefix:** Text preceding the cursor, limited by `settings().nPrefix()` [llamaplugin.cpp:616-621]().
*   **Suffix:** Text following the cursor, limited by `settings().nSuffix()` [llamaplugin.cpp:623-628]().
*   **Local Line Info:** The plugin also captures the current line content (`line_cur`) and splits it into `line_cur_prefix` and `line_cur_suffix` to assist in rendering heuristics [llamaplugin.h:74-76]().

### 3. Payload Construction and Request
The `fim` function [llamaplugin.cpp:388-392]() constructs a JSON payload for the `llama.cpp` `/completion` endpoint.

**Key JSON Fields:**
| Field | Source / Value | Purpose |
| :--- | :--- | :--- |
| `prompt` | `FIM_PREFIX + prefix + FIM_SUFFIX + suffix + FIM_MIDDLE` | Standard FIM prompt format. |
| `n_predict` | `settings().nPredict()` | Max tokens to generate. |
| `stream` | `false` | FIM uses non-streaming for simpler cache management. |
| `cache_prompt` | `true` | Enables KV cache reuse on the server. |
| `stop` | `["\n\n", "<|file_separator|>"]` | Prevents the model from hallucinating multiple files. |

**Source:** [llamaplugin.cpp:446-474]()

### 4. Network Transmission
The request is sent via `QNetworkAccessManager` [llamaplugin.cpp:484-489](). The plugin tracks the active request in `m_fimReply`. If a new request is triggered while one is pending, the previous request is aborted to save resources [llamaplugin.cpp:425-427]().

### 5. Response Handling
When the server responds, `fim_on_response` is called [llamaplugin.cpp:495-498]().
1.  **Validation:** It checks if the cursor is still at the same position where the request started [llamaplugin.cpp:506-510]().
2.  **Caching:** The result is stored in `m_cacheData` (a `QCache`) using a SHA256 hash of the prefix and suffix as the key [llamaplugin.cpp:520-524]().
3.  **Rendering:** If valid, it calls `fim_render` to display the suggestion [llamaplugin.cpp:538-542]().

## Data Flow Diagram: Natural Language to Code Entities

This diagram maps the logical stages of a FIM request to the specific classes and methods in the codebase.

Title: FIM Data Flow and Entity Mapping
```mermaid
graph TD
    User["User Types/Moves Cursor"] -->|Signal| Editor["TextEditorWidget"]
    Editor -->|cursorPositionChanged| Plugin["LlamaPlugin::handleCursorPositionChanged"]
    
    subgraph Debounce_Logic ["Debounce Logic"]
        Plugin --> Timer["m_positionChangedTimer (QTimer)"]
        Timer -->|timeout| Delayed["LlamaPlugin::handleCursorPositionChangedDelayed"]
    end

    subgraph Context_Preparation ["Context Preparation"]
        Delayed --> FimCtx["LlamaPlugin::fim_ctx_local"]
        FimCtx --> Prefix["FimContext::prefix"]
        FimCtx --> Suffix["FimContext::suffix"]
    end

    subgraph Network_Communication ["Network Communication"]
        Prefix & Suffix --> FimReq["LlamaPlugin::fim"]
        FimReq -->|POST /completion| Server["llama.cpp Server"]
        Server -->|JSON Response| OnResp["LlamaPlugin::fim_on_response"]
    end

    subgraph UI_Injection ["UI Injection"]
        OnResp --> Render["LlamaPlugin::fim_render"]
        Render --> Mark["TextEditor::TextMark"]
    end
```
**Sources:** [llamaplugin.cpp:63-76](), [llamaplugin.cpp:335-348](), [llamaplugin.cpp:446-474](), [llamaplugin.h:69-77]()

## Implementation Detail: Request State Machine

The following diagram illustrates the internal state of the `LlamaPlugin` during a single FIM lifecycle, specifically focusing on how it manages `QNetworkReply` and the `TextMark` for ghost text.

Title: FIM Request State Machine
```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Debouncing : handleCursorPositionChanged
    Debouncing --> Idle : New Movement (Reset Timer)
    Debouncing --> Requesting : Timer Timeout (fim)
    
    state Requesting {
        direction LR
        PrepareJSON --> SendRequest
        SendRequest --> m_fimReply_Active
    }
    
    Requesting --> Idle : Abort (New Request)
    Requesting --> ProcessingResponse : QNetworkReply::finished
    
    state ProcessingResponse {
        direction TB
        CheckCursorPos --> CacheResult
        CacheResult --> RenderGhostText
    }
    
    ProcessingResponse --> Idle : Completion Finished
```
**Sources:** [llamaplugin.cpp:425-427](), [llamaplugin.cpp:484-493](), [llamaplugin.cpp:495-510](), [llamaplugin.cpp:538-542]()

## Key Implementation Details

### Cache Key Generation
To avoid redundant network calls, the plugin generates a unique hash for every context:
*   The hash is a `QCryptographicHash::Sha256` of the combined `prefix` and `suffix` [llamaplugin.cpp:430-435]().
*   Before sending a request, `fim` checks if `m_cacheData.contains(hash)` [llamaplugin.cpp:437-442]().

### Cursor Validation
Because LLM inference is asynchronous, the user may move the cursor while a request is in flight. In `fim_on_response`, the plugin compares the current cursor `pos_x` and `pos_y` with the coordinates captured when the request was initiated [llamaplugin.cpp:506-508](). If they do not match, the response is discarded to prevent "jumping" ghost text.

### Stop Sequences
The plugin explicitly requests stop sequences to ensure the model does not generate beyond the current logical scope:
*   `\n\n`: Stops the model from generating multiple paragraphs or functions if only a line is expected [llamaplugin.cpp:468]().
*   `<|file_separator|>`: Specific to models like StarCoder/CodeLlama to prevent hallucinating new files [llamaplugin.cpp:469]().

**Sources:**
*   `LlamaPlugin` class definition: [llamaplugin.h:32-122]()
*   FIM logic: [llamaplugin.cpp:388-555]()
*   Context extraction: [llamaplugin.cpp:557-633]()

---

# Page: Context Ring Buffer

# Context Ring Buffer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamaconstants.h](llamaconstants.h)
- [llamaplugin.cpp](llamaplugin.cpp)
- [llamaplugin.h](llamaplugin.h)

</details>



The Context Ring Buffer is a specialized subsystem within the `LlamaPlugin` designed to provide the LLM with relevant local code context beyond the immediate prefix and suffix of the current file. It maintains a collection of "chunks" from recently visited files and the system clipboard, synchronizing them with the `llama.cpp` server's Key-Value (KV) cache to improve completion quality through Retrieval-Augmented Generation (RAG) principles.

## Architecture Overview

The system operates by monitoring editor activity and periodically flushing gathered code fragments to the server. It manages two distinct buffers: `m_ringQueued` (pending chunks) and `m_ringChunks` (active context).

### Data Flow: Code to Context
The following diagram illustrates how code fragments from various sources are processed and sent to the `llama.cpp` server.

**Diagram: Context Collection and Synchronization**
```mermaid
graph TD
    subgraph "Natural Language Space (User Activity)"
        Editor["User Types/Navigates"]
        Clipboard["User Copies Code"]
        Timer["Periodic Sync (ringUpdateMs)"]
    end

    subgraph "Code Entity Space (LlamaPlugin)"
        LlamaPlugin_pick_chunk["LlamaPlugin::pick_chunk()"]
        LlamaPlugin_pick_cursor["LlamaPlugin::pick_chunk_at_cursor()"]
        m_ringQueued["m_ringQueued (QList<Chunk>)"]
        m_ringChunks["m_ringChunks (QList<Chunk>)"]
        LlamaPlugin_ring_update["LlamaPlugin::ring_update()"]
        chunk_sim["chunk_sim() Heuristic"]
    end

    Editor -->|handleCursorPositionChanged| LlamaPlugin_pick_cursor
    LlamaPlugin_pick_cursor -->|Extract Lines| LlamaPlugin_pick_chunk
    Clipboard -->|QClipboard::text| LlamaPlugin_pick_chunk
    
    LlamaPlugin_pick_chunk -->|Deduplicate via| chunk_sim
    chunk_sim -->|New Chunk| m_ringQueued
    
    Timer --> LlamaPlugin_ring_update
    LlamaPlugin_ring_update -->|Move| m_ringQueued
    m_ringQueued -->|Slot into| m_ringChunks
    m_ringChunks -->|JSON Payload| Server["llama.cpp Server KV Cache"]
    
    style m_ringQueued stroke-dasharray: 5 5
```
**Sources:** [llamaplugin.cpp:64-73](), [llamaplugin.cpp:635-645](), [llamaplugin.cpp:712-730](), [llamaplugin.h:95-103]()

---

## Chunk Management

The fundamental unit of context is the `Chunk` struct, which stores a list of lines, the raw string, a timestamp, and the source filename [llamaplugin.h:95-101]().

### Chunk Extraction (`pick_chunk`)
Chunks are extracted in several scenarios:
1.  **Cursor Movement**: When the cursor stays idle, `pick_chunk_at_cursor` captures a window of lines around the current position [llamaplugin.cpp:635-645]().
2.  **Clipboard**: When text is copied, it is treated as a high-relevance context chunk [llamaplugin.cpp:655-660]().
3.  **File Loading**: As files are opened or switched, their content is sampled.

### Similarity Deduplication (`chunk_sim`)
To prevent the ring buffer from being flooded with redundant information, the plugin uses a similarity check before adding a chunk to `m_ringQueued`. It compares the new chunk against existing ones in `m_ringChunks` [llamaplugin.cpp:665-680]().
*   If a chunk is too similar (based on a line-by-line comparison), it is rejected.
*   If the buffer is full (defined by `ringNChunks` in settings), the oldest chunk is evicted [llamaplugin.cpp:685-695]().

**Sources:** [llamaplugin.cpp:635-695](), [llamaplugin.h:82-84]()

---

## Server Synchronization (`ring_update`)

The `m_ringUpdateTimer` triggers the `ring_update` function at intervals defined by the `ringUpdateMs` setting [llamaplugin.cpp:64-68](). This function synchronizes the local state with the remote `llama.cpp` server.

### The Synchronization Pipeline
1.  **Queue Processing**: Any chunks in `m_ringQueued` are moved into the primary `m_ringChunks` list [llamaplugin.cpp:715-720]().
2.  **Slot Assignment**: Each chunk is assigned a "slot" index in the server's KV cache.
3.  **Network Request**: A POST request is sent to the server's `/extras` or context endpoint containing the updated chunk data.
4.  **Eviction Tracking**: The `m_ringNEvict` counter tracks how many slots need to be cleared on the server side to make room for new context [llamaplugin.h:104]().

**Diagram: Server KV Cache Slot Mapping**
```mermaid
sequenceDiagram
    participant LP as LlamaPlugin
    participant Q as m_ringQueued
    participant C as m_ringChunks
    participant S as llama.cpp Server

    Note over LP, S: ring_update() triggered
    LP->>Q: Check for new chunks
    Q-->>LP: return NewChunks
    LP->>C: Append NewChunks
    loop For each NewChunk
        LP->>LP: Assign Slot ID (0 to ringNChunks)
    end
    LP->>S: POST /context (JSON with chunks & slot IDs)
    S-->>LP: 200 OK (KV Cache Updated)
    LP->>Q: Clear m_ringQueued
```
**Sources:** [llamaplugin.cpp:712-740](), [llamaplugin.h:102-104]()

---

## FIM Context Integration

When a Fill-In-the-Middle (FIM) request is initiated via `fim()`, the ring buffer provides the "external" context that is prepended to the prompt.

### `fim_ctx_local` Implementation
The `fim_ctx_local` function constructs the final payload for the LLM [llamaplugin.cpp:555-560](). It combines:
1.  **Immediate Prefix**: Lines immediately preceding the cursor.
2.  **Immediate Suffix**: Lines immediately following the cursor.
3.  **Ring Context**: Chunks from `m_ringChunks` are formatted and included if the `ringScope` setting is enabled [llamaplugin.cpp:570-585]().

### Context Formatting
Chunks are typically injected into the prompt using specific tags (e.g., `<context>` or similar, depending on the model template) to help the LLM distinguish between the file being edited and the background context provided by the ring buffer.

| Component | Source | Purpose |
| :--- | :--- | :--- |
| `prefix` | Current Editor | Code before cursor [llamaplugin.h:71]() |
| `suffix` | Current Editor | Code after cursor [llamaplugin.h:73]() |
| `chunks` | `m_ringChunks` | Relevant code from other files/clipboard [llamaplugin.h:102]() |

**Sources:** [llamaplugin.cpp:555-585](), [llamaplugin.h:69-81]()

---

# Page: Suggestion Rendering and Caching

# Suggestion Rendering and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamaconstants.h](llamaconstants.h)
- [llamaplugin.cpp](llamaplugin.cpp)
- [llamaplugin.h](llamaplugin.h)

</details>



The Suggestion Rendering and Caching system manages the final stages of the Fill-In-the-Middle (FIM) lifecycle. This includes validating LLM output through specialized heuristics, managing a local performance cache to minimize redundant network requests, and injecting visual feedback into the Qt Creator editor via the `TextSuggestion` API.

## Rendering Pipeline and Heuristics

The `fim_render` function is the primary entry point for transforming a raw LLM response into an editor suggestion. Before a suggestion is displayed, it undergoes several filtering steps to ensure it is contextually appropriate and non-disruptive.

### Selection and Whitespace Management
The plugin suppresses suggestions under specific editor states to avoid interfering with user intent:
*   **Selection Suppression**: If the user has an active text selection, `fim_render` returns immediately without showing a hint [llamaplugin.cpp:520-522]().
*   **Whitespace Filtering**: Suggestions consisting entirely of whitespace are ignored using a static regular expression `s_whitespace_regex` [llamaplugin.cpp:61](), [llamaplugin.cpp:542-544]().

### Repetition and Content Filtering
To prevent "hallucinated" repetitions or redundant code, the renderer applies the following logic:
*   **Suffix Matching**: If the suggested content matches the text immediately following the cursor (the suffix), the suggestion is discarded [llamaplugin.cpp:547-550]().
*   **Single-Line Truncation**: For auto-FIM requests, if the suggestion contains multiple lines, it is often truncated to a single line to maintain a non-intrusive "ghost text" appearance [llamaplugin.cpp:557-564]().
*   **Duplicate Lines**: If the suggestion is a single line that already exists in the local context (e.g., the line immediately above), it is filtered out [llamaplugin.cpp:567-573]().

### TextSuggestion Injection
Once validated, the suggestion is wrapped in a `TextEditor::TextSuggestion` object and passed to the editor widget [llamaplugin.cpp:588-593](). This uses Qt Creator's native ghost-text mechanism, allowing the user to accept the suggestion by pressing `Tab`.

### Suggestion Flow Logic
The following diagram illustrates the flow from receiving a network response to rendering the suggestion in the UI.

**Figure 1: FIM Response to Editor Injection**
```mermaid
graph TD
    subgraph "Network Space"
        REPLY["QNetworkReply (fim_on_response)"]
    end

    subgraph "Logic Space (LlamaPlugin)"
        HASH["SHA256 Hash Generation"]
        CACHE_CHECK{"m_cacheData.contains?"}
        RENDER["fim_render()"]
        HEURISTIC{"Validation Heuristics"}
    end

    subgraph "Code Entity Space (Qt Creator)"
        EDITOR["TextEditor::TextEditorWidget"]
        SUGGESTION["TextEditor::TextSuggestion"]
        MARK["TextEditor::TextMark"]
    end

    REPLY --> HASH
    HASH --> CACHE_CHECK
    CACHE_CHECK -- "No" --> RENDER
    CACHE_CHECK -- "Yes" --> RENDER
    RENDER --> HEURISTIC
    HEURISTIC -- "Valid" --> SUGGESTION
    SUGGESTION --> EDITOR
    RENDER --> MARK
```
*Sources: [llamaplugin.cpp:455-475](), [llamaplugin.cpp:513-596](), [llamaplugin.h:57-62]()*

---

## Caching with m_cacheData

To improve performance and reduce server load, the plugin implements a SHA256-keyed cache for FIM responses.

### Implementation Details
*   **Data Structure**: The cache is implemented as `QCache<QByteArray, QByteArray> m_cacheData` [llamaplugin.h:91]().
*   **Key Generation**: When a FIM request is prepared, a SHA256 hash is generated based on the combined `prefix` and `suffix` context [llamaplugin.cpp:425-429]().
*   **Storage**: Successful responses from the `llama.cpp` server are stored in the cache using this hash as the key [llamaplugin.cpp:468-470]().
*   **Speculative FIM**: When the cursor moves, `fim_try_hint` checks `m_cacheData` for the current context hash. If a match is found, the suggestion is rendered instantly without a network round-trip [llamaplugin.cpp:498-508]().

### Cache Data Flow
The cache bridges the gap between the asynchronous network layer and the synchronous editor interaction.

**Figure 2: Cache Key Generation and Retrieval**
```mermaid
graph LR
    subgraph "Context Extraction"
        PREFIX["FimContext::prefix"]
        SUFFIX["FimContext::suffix"]
    end

    subgraph "Caching Mechanism"
        QC_HASH["QCryptographicHash (Sha256)"]
        MCACHE["m_cacheData (QCache)"]
    end

    subgraph "Execution Path"
        TRY_HINT["fim_try_hint()"]
        ON_RESP["fim_on_response()"]
    end

    PREFIX & SUFFIX --> QC_HASH
    QC_HASH -- "Hash Key" --> MCACHE
    TRY_HINT -- "Lookup" --> MCACHE
    ON_RESP -- "Insert" --> MCACHE
```
*Sources: [llamaplugin.cpp:425-430](), [llamaplugin.cpp:498-508](), [llamaplugin.h:91]()*

---

## Performance Annotations (TextMarks)

The plugin provides visual feedback regarding the performance of the LLM generation using `TextEditor::TextMark`.

### Annotation Types
When a suggestion is rendered, a `TextMark` is created at the cursor's line [llamaplugin.cpp:577-580](). This mark displays metadata extracted from the LLM response via `getShowInfoStats` [llamaplugin.cpp:603-625]():
1.  **Tokens Per Second (t/s)**: Indicates the generation speed.
2.  **Timing**: Total time taken for the request.
3.  **Model Info**: (Optional) The name of the model used if provided by the server.

### Visual Configuration
The display of these annotations is togglable via the `showTokensPerSecond` setting [llamasettings.cpp:115](). If enabled, the information appears as a tooltip or line annotation in the editor's gutter, managed by `m_textMark` [llamaplugin.h:114]().

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Performance Mark** | `m_textMark` | Stores the `TextMark` instance for the current suggestion [llamaplugin.h:114](). |
| **Stats Extraction** | `getShowInfoStats` | Parses JSON response for `t/s` and `ms` values [llamaplugin.cpp:603](). |
| **Auto-Clear** | `hideCompletionHint` | Removes the mark when the suggestion is accepted or invalidated [llamaplugin.cpp:598-601](). |

*Sources: [llamaplugin.cpp:577-586](), [llamaplugin.cpp:603-625](), [llamasettings.cpp:110-120]()*

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamachateditor.cpp](llamachateditor.cpp)
- [llamachatmanager.cpp](llamachatmanager.cpp)
- [llamachatmanager.h](llamachatmanager.h)
- [llamaconversationsview.cpp](llamaconversationsview.cpp)

</details>



The Chat Interface provides a full-featured LLM interaction environment within Qt Creator. It allows users to engage in multi-modal conversations with an LLM, utilizing a tree-based branching message structure. The interface is split between a central editor for active conversations, a sidebar for management, and a backend manager that orchestrates communication with the `llama.cpp` server.

## System Overview

The chat system is built on four primary components that manage the lifecycle of a conversation from persistence to UI rendering.

| Component | Responsibility |
| :--- | :--- |
| **ChatManager** | A singleton that handles network requests, SSE streaming, and tool execution. |
| **ChatEditor** | A custom Qt Creator editor type (`LLAMACPP_VIEWER_ID`) that hosts the chat UI. |
| **ChatInput** | A specialized widget for text composition and multi-modal file attachments. |
| **ConversationsView** | A sidebar navigation widget for managing and filtering saved conversations. |

### Component Interaction

The following diagram illustrates how user input flows through the UI components into the backend manager and out to the `llama.cpp` server.

**Data Flow: User Input to Server Response**
```mermaid
graph TD
    subgraph "UI Space (Qt Widgets)"
        Input["ChatInput (Widget)"]
        Editor["ChatEditor (IEditor)"]
        MsgWidget["ChatMessage (Widget)"]
    end

    subgraph "Orchestration Space"
        Manager["ChatManager (Singleton)"]
        Storage["Storage (SQLite)"]
    end

    subgraph "External"
        Server["llama.cpp Server"]
    end

    Input -- "sendRequested()" --> Editor
    Editor -- "sendMessage()" --> Manager
    Manager -- "appendMessage()" --> Storage
    Manager -- "HTTP POST /chat/completions" --> Server
    Server -- "SSE Stream (Chunks)" --> Manager
    Manager -- "pendingMessageChanged()" --> Editor
    Editor -- "updateText()" --> MsgWidget
```
Sources: [llamachateditor.cpp:170-171](), [llamachatmanager.cpp:177-181](), [llamachatmanager.cpp:253-260]()

---

## ChatManager — Backend Orchestration

The `ChatManager` class acts as the central hub for all LLM operations. It manages the `QNetworkAccessManager` used for Server-Sent Events (SSE) streaming and tracks the state of active generations via `m_pendingMessages` and `m_abortControllers`.

Key features include:
- **Conversation Lifecycle**: Creating, renaming, and deleting conversations via `m_storage` [llamachatmanager.cpp:555-580]().
- **Streaming**: Handling partial JSON chunks from the server and updating the UI in real-time [llamachatmanager.cpp:322-350]().
- **Tool Pipeline**: Detecting tool calls in the LLM output and executing local code or filesystem operations [llamachatmanager.cpp:450-480]().
- **Server Sync**: Periodically fetching `/props` to determine server capabilities like vision or audio support [llamachatmanager.cpp:132-157]().

For details, see [ChatManager — Backend Orchestration](#3.1).

---

## Chat Editor and Message Widgets

The `ChatEditor` is a specialized implementation of `Core::IEditor` [llamachateditor.cpp:45-48](). Unlike standard text editors, it uses a `QScrollArea` to contain a vertical layout of `ChatMessage` widgets.

- **Branching**: Supports conversation branching. When a user edits an old message, a new branch is created, and the `leafNodeId` is updated [llamachateditor.cpp:345-360]().
- **Message Roles**: Renders different styles for `user`, `assistant`, and `tool` messages.
- **Threading**: Provides navigation controls to switch between sibling messages in a branch.
- **Search**: Includes a `SearchToolbar` for finding text within the conversation history [llamachateditor.cpp:92-114]().

For details, see [Chat Editor and Message Widgets](#3.2).

---

## Chat Input Widget

The `ChatInput` widget is the primary entry point for user interaction. It handles complex input scenarios beyond simple text:

- **Multi-modal Support**: Users can attach images, audio files, or text snippets. Images are encoded as Base64 URLs for the LLM [llamachatmanager.cpp:515-530]().
- **Project Integration**: Supports dragging and dropping files from the Qt Creator project tree directly into the chat [llamachateditor.cpp:172]().
- **State Management**: A state machine manages the "Send" vs "Stop" button behavior based on whether the `ChatManager` is currently generating [llamachatmanager.h:28]().

For details, see [Chat Input Widget](#3.3).

---

## Conversations View and Storage

The `ConversationsView` is integrated into the Qt Creator sidebar (Navigation Pane). It provides a high-level overview of all stored chats.

**Entity Mapping: Storage to UI**
```mermaid
classDiagram
    class Storage {
        <<Singleton>>
        +getMessages(convId)
        +getOneConversation(convId)
        +saveMessage(Message)
    }
    class ConversationsModel {
        <<QAbstractTableModel>>
        +m_conversations: QList~Conversation~
        +data(index, role)
    }
    class ConversationsView {
        <<QWidget>>
        +m_conversationsView: NavigationTreeView
        +newConversation()
    }
    ConversationsView --> ConversationsModel : uses
    ConversationsModel --> Storage : fetches from
```
Sources: [llamaconversationsview.cpp:103-110](), [llamaconversationsmodel.h:15-25](), [llamastorage.h:18-30]()

- **Persistence**: Uses a SQLite backend via the `Storage` class to persist `Conversation` and `Message` entities [llamachatmanager.cpp:100]().
- **Filtering**: A `ConversationsFilterModel` allows users to search through conversation titles [llamaconversationsview.cpp:37-57]().
- **Management**: Context menus provide actions for renaming, deleting, or exporting a conversation as Markdown [llamaconversationsview.cpp:73-80]().

For details, see [Conversations View and Storage](#3.4).

---

# Page: ChatManager — Backend Orchestration

# ChatManager — Backend Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamachatmanager.cpp](llamachatmanager.cpp)
- [llamachatmanager.h](llamachatmanager.h)
- [llamaconversationsview.cpp](llamaconversationsview.cpp)
- [llamathinkingsectionparser.cpp](llamathinkingsectionparser.cpp)
- [llamathinkingsectionparser.h](llamathinkingsectionparser.h)
- [llamatypes.h](llamatypes.h)

</details>



The `ChatManager` is a singleton class that serves as the central orchestrator for the LLM chat functionality. It manages the lifecycle of conversations, handles network communication with the `llama.cpp` server via SSE (Server-Sent Events) streaming, coordinates tool execution, and maintains the branching message tree structure.

## Conversation Lifecycle and Branching

Conversations in `llama.qtcreator` are structured as a tree of `Message` nodes. This allows for "branching," where editing an earlier message creates a new path in the conversation without deleting the original history.

### Key Lifecycle Operations
*   **Creation:** `createConversation(name)` generates a new unique ID and persists a "root" message node [llamachatmanager.cpp:187-194]().
*   **Branching:** When a user edits a message, `replaceMessageAndGenerate` is called. It identifies the parent node and creates a new sibling branch [llamachatmanager.cpp:211-230]().
*   **Leaf Tracking:** The `Conversation` struct tracks a `currNode`, which is the ID of the leaf node representing the currently active branch [llamatypes.h:113-119]().
*   **Traversal:** The function `filterByLeafNodeId` traverses from a leaf node up to the root to reconstruct the linear history for the API or UI [llamachatmanager.cpp:170-175]().

### Data Flow: Conversation Tree
The following diagram illustrates how the `ChatManager` interacts with `Storage` to manage the tree structure.

**Conversation Branching Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["'What is Qt?'"]
        BotMsg["'Qt is a framework...'"]
        UserEdit["'Actually, tell me about QML'"]
    end

    subgraph "Code Entity Space (ChatManager / Storage)"
        direction TB
        Root["Message (type='root')"]
        M1["Message (id: 1, role: 'user')"]
        M2["Message (id: 2, role: 'assistant')"]
        M3["Message (id: 3, role: 'user', parent: 1)"]
        
        Root --> M1
        M1 --> M2
        M1 --> M3
        
        CM["ChatManager::replaceMessageAndGenerate()"]
        ST["Storage::filterByLeafNodeId()"]
    end

    UserMsg --> M1
    BotMsg --> M2
    UserEdit --> M3
    M3 -- "Creates Sibling" --> M2
    CM -- "Triggers" --> M3
    ST -- "Walks up to Root" --> Root
```
Sources: [llamatypes.h:28-74](), [llamachatmanager.cpp:170-175](), [llamachatmanager.cpp:211-230]()

## Generation and SSE Streaming

Generation is handled via `sendChatRequest`, which communicates with the `/chat/completions` endpoint of the `llama.cpp` server.

### The Pipeline
1.  **Payload Preparation:** `normalizeMsgsForAPI` converts the internal `Message` objects (including multi-modal extras like images or audio) into the JSON format expected by the server [llamachatmanager.cpp:337-375]().
2.  **Network Request:** A `POST` request is initiated with `"stream": true` [llamachatmanager.cpp:453]().
3.  **SSE Parsing:** The `ChatManager` listens to `readyRead` on the `QNetworkReply`. It parses incoming chunks (prefixed with `data: `) and updates a "pending" message object [llamachatmanager.cpp:484-510]().
4.  **Thinking Section Handling:** If the model outputs `<think>` tags, the `ThinkingSectionParser` identifies these blocks to format them as expandable HTML details in the UI [llamathinkingsectionparser.cpp:19-35]().

### Abort Controllers
The `m_abortControllers` hash maps `convId` to active `QNetworkReply` objects. Calling `stopGenerating(convId)` triggers `reply->abort()`, immediately terminating the stream [llamachatmanager.cpp:114-116](), [llamachatmanager.cpp:203-209]().

Sources: [llamachatmanager.cpp:441-520](), [llamathinkingsectionparser.cpp:62-110](), [llamachatmanager.h:114-114]()

## Tool Execution Pipeline

`ChatManager` implements a multi-step loop for tool calling (agentic behavior).

| Step | Function / Entity | Description |
| :--- | :--- | :--- |
| **Discovery** | `addToolsToPayload` | Iterates through `ToolFactory` and adds enabled tool definitions to the API request [llamachatmanager.cpp:53-90](). |
| **Detection** | `sendChatRequest` | Detects `tool_calls` in the JSON response from the server [llamachatmanager.cpp:525-540](). |
| **Execution** | `executeToolAndSendResult` | Instantiates the specific `Tool` subclass and runs its logic [llamachatmanager.cpp:286-310](). |
| **Feedback** | `sendMessage` | Appends the tool result as a message with `role: "tool"` and triggers a new generation to let the LLM process the result [llamachatmanager.cpp:315-335](). |

**Tool Execution Sequence**
```mermaid
sequenceDiagram
    participant S as llama.cpp Server
    participant CM as ChatManager
    participant TF as ToolFactory
    participant T as Tool (e.g., readfile_tool)

    CM->>S: POST /chat/completions (with tools definitions)
    S-->>CM: SSE Chunk (tool_calls: [...])
    CM->>TF: create(toolName)
    TF-->>CM: Tool Instance
    CM->>T: execute(arguments)
    T-->>CM: result (JSON/Text)
    CM->>S: POST /chat/completions (role: "tool", content: result)
    S-->>CM: SSE Chunk (Assistant Response)
```
Sources: [llamachatmanager.cpp:53-90](), [llamachatmanager.cpp:286-335](), [tools/factory.h]()

## Server Synchronization

To ensure the UI and generation parameters match the server's capabilities, `ChatManager` synchronizes state using the `/props` endpoint.

*   **`initServerProps()`:** Fetches model metadata including the model path, context size (`n_ctx`), and supported modalities (vision/audio) [llamachatmanager.cpp:132-157]().
*   **`addCommonPayloadParams()`:** Injects global settings (temperature, top_k, penalties) into every request payload [llamachatmanager.cpp:28-51]().
*   **Modality Detection:** If `m_serverProps.modalities.vision` is false, the UI can use this information to disable image attachments [llamatypes.h:127-138](), [llamachatmanager.cpp:150-152]().

Sources: [llamachatmanager.cpp:132-157](), [llamatypes.h:127-138]()

## Summary of Key Functions

| Function | Role |
| :--- | :--- |
| `instance()` | Accesses the singleton instance [llamachatmanager.cpp:92-96](). |
| `sendMessage()` | Primary entry point for user input; handles storage and triggers generation [llamachatmanager.cpp:177-185](). |
| `generateMessage()` | Internal method to start the network request for a specific leaf node [llamachatmanager.cpp:239-245](). |
| `summarizeConversationTitle()` | Uses the LLM to generate a short title based on the first few messages [llamachatmanager.cpp:588-600](). |
| `followUpQuestions()` | Requests suggested follow-up questions from the model after a response [llamachatmanager.cpp:640-655](). |

Sources: [llamachatmanager.cpp:92-655]()

---

# Page: Chat Editor and Message Widgets

# Chat Editor and Message Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamachateditor.cpp](llamachateditor.cpp)
- [llamachateditor.h](llamachateditor.h)
- [llamachatmessage.cpp](llamachatmessage.cpp)
- [llamachatmessage.h](llamachatmessage.h)
- [llamasearchtoolbar.cpp](llamasearchtoolbar.cpp)
- [llamasearchtoolbar.h](llamasearchtoolbar.h)

</details>



The Chat Interface in the llama.qtcreator plugin is implemented as a custom Qt Creator editor type. It provides a rich, threaded conversation view that supports streaming LLM responses, tool execution feedback, and multi-modal attachments.

## ChatEditor Implementation

The `ChatEditor` class inherits from `Core::IEditor` and is registered with the `LLAMACPP_VIEWER_ID` [llamachateditor.cpp:48-51](). Unlike standard text editors, it uses a `QScrollArea` containing a vertical layout of `ChatMessage` widgets to represent the conversation [llamachateditor.cpp:56-67]().

### UI Structure and Data Flow

The editor acts as a controller that synchronizes the UI with the `ChatManager` backend. When a user opens a conversation, the `ChatEditor` retrieves the message history and populates the `m_messageLayout` [llamachateditor.cpp:183-188]().

| Component | Class | Responsibility |
| :--- | :--- | :--- |
| **Editor Shell** | `ChatEditor` | Handles Qt Creator editor lifecycle, search, and scrolling [llamachateditor.h:26-98](). |
| **Message Container** | `QWidget` / `QVBoxLayout` | Manages the vertical stacking of individual messages [llamachateditor.cpp:63-66](). |
| **Input Area** | `ChatInput` | Composition of text and attachments (see Section 3.3) [llamachateditor.cpp:69-75](). |
| **Search Bar** | `SearchToolbar` | Floating widget for finding text within the conversation [llamachateditor.cpp:92](). |

### Code Entity Relationship: Editor View
The following diagram shows how the UI components map to the underlying data structures and backend signals.

**Editor and Backend Synchronization**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User types prompt"]
        LLMResponse["Assistant streams text"]
    end

    subgraph "Code Entity Space"
        ChatEditor["ChatEditor (IEditor)"]
        ChatManager["ChatManager (Singleton)"]
        ChatInput["ChatInput (QWidget)"]
        ChatMessage["ChatMessage (QWidget)"]
        
        ChatInput -- "sendRequested()" --> ChatEditor
        ChatEditor -- "appendMessage()" --> ChatManager
        ChatManager -- "messageAppended()" --> ChatEditor
        ChatManager -- "pendingMessageChanged()" --> ChatEditor
        ChatEditor -- "new ChatMessage()" --> ChatMessage
    end

    UserPrompt --> ChatInput
    ChatManager -- "SSE Stream" --> LLMResponse
    LLMResponse -- "Update Content" --> ChatMessage
```
**Sources:** [llamachateditor.cpp:115-122](), [llamachateditor.h:26-30](), [llamachatmanager.h:1-20]()

## Message Widgets and Roles

Each message in the conversation is rendered by a `ChatMessage` widget. The widget's appearance and functionality change based on the `role` defined in the `Message` struct [llamachatmessage.cpp:57-59]().

### Message Roles
*   **User**: Rendered with a distinct bubble style, right-aligned. Supports editing and file attachment previews [llamachatmessage.cpp:83-99]().
*   **Assistant**: Left-aligned. Supports regeneration and sibling navigation for branched conversations [llamachatmessage.cpp:100-103]().
*   **Tool**: Displays execution status and results from the LLM tool system [llamachatmessage.cpp:58]().

### Threading and Sibling Navigation
The plugin supports branching conversations. When a user edits a previous message, a new branch is created. `ChatMessage` handles this via sibling navigation buttons (`m_prevButton`, `m_nextButton`) and a label showing the current branch index (e.g., "2/3") [llamachatmessage.cpp:211-235]().

**Message Interaction Flow**
```mermaid
graph LR
    subgraph "ChatMessage Actions"
        Edit["Edit Clicked"]
        Regen["Regenerate Clicked"]
        Nav["Sibling Nav (Prev/Next)"]
        Copy["Copy Code Block"]
    end

    subgraph "State Transitions"
        Edit -->|"onEditRequested()"| EditorState["Input moves to edit mode"]
        Regen -->|"onRegenerateRequested()"| ManagerState["ChatManager triggers new completion"]
        Nav -->|"onSiblingChanged()"| UIUpdate["ChatEditor refreshes branch"]
    end
```
**Sources:** [llamachatmessage.cpp:542-565](), [llamachateditor.cpp:322-340]()

## Streaming and State Transitions

As the LLM generates text, the `ChatManager` emits `pendingMessageChanged`. The `ChatEditor` identifies the active `ChatMessage` widget and calls `renderMarkdown` to update the view in real-time [llamachateditor.cpp:258-271]().

1.  **Appended State**: A new `ChatMessage` is created when `messageAppended` is fired [llamachateditor.cpp:238-256]().
2.  **Streaming State**: The `MarkdownLabel` inside the widget processes incremental tokens. A `LlamaSpinner` animation is displayed if the LLM is "thinking" [llamachatmessage.cpp:468-472]().
3.  **Completion**: Once the stream ends, the widget transitions to a final state where actions like "Regenerate" or "Copy" become available [llamachatmessage.cpp:484-500]().

## Search and Markdown Export

### Search Toolbar
The `SearchToolbar` is a floating widget triggered by the standard Qt Creator search shortcuts [llamachateditor.cpp:92-113]().
*   **Implementation**: It performs a case-insensitive search across all `ChatMessage` widgets [llamachateditor.cpp:445-470]().
*   **Navigation**: `ChatEditor::jumpToResult` calculates the position of the hit and scrolls the `QScrollArea` to ensure the match is visible [llamachateditor.cpp:472-494]().

### Markdown Export
Conversations can be exported to local files. The `ChatEditor` facilitates this by iterating through the message tree and serializing the content into a standard Markdown format, which is then saved via `QFileDialog` [llamachateditor.cpp:551-590]().

**Sources:**
*   `ChatEditor` class and layout: [llamachateditor.cpp:45-78](), [llamachateditor.h:26-98]()
*   Message widget logic: [llamachatmessage.cpp:49-106](), [llamachatmessage.h:17-88]()
*   Search functionality: [llamachateditor.cpp:445-515](), [llamasearchtoolbar.cpp:14-53]()
*   Branching/Siblings: [llamachatmessage.cpp:211-240](), [llamachateditor.cpp:322-340]()

---

# Page: Chat Input Widget

# Chat Input Widget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamachatinput.cpp](llamachatinput.cpp)
- [llamachatinput.h](llamachatinput.h)

</details>



The `ChatInput` widget is the primary interface for user interaction within the LLM chat system. It facilitates text composition, multi-modal file attachments (images, audio, and text), and provides state-managed controls for triggering generation or interrupting active inference.

## Component Overview

`ChatInput` is a specialized `QWidget` that integrates a `QTextEdit` for message entry with a set of action buttons and a dynamic attachment bar. It handles complex input scenarios including drag-and-drop from the Qt Creator project tree and automatic categorization of file types for the LLM context.

### Key Responsibilities
*   **Text Composition**: Provides a multi-line editor with `Enter-to-send` and `Shift+Enter` for new lines [llamachatinput.cpp:73-78]().
*   **File Attachment Lifecycle**: Manages a list of attached files (`m_attachedFiles`), encoding them as Base64 or reading raw text depending on the MIME type [llamachatinput.cpp:240-278]().
*   **State Management**: Toggles between "Send" and "Stop" states based on whether the `ChatManager` is currently generating a response [llamachatinput.cpp:154-163]().
*   **Tool Control**: Provides a toggle for the agentic tool system, persisting the preference to the plugin settings [llamachatinput.cpp:84-98]().

## Input Lifecycle and Event Handling

The widget utilizes an event filter to intercept keyboard input and specialized event handlers for drag-and-drop operations.

### Enter-to-Send Logic
The `eventFilter` is installed on the internal `QTextEdit` [llamachatinput.cpp:78](). It distinguishes between a standard `Enter` (which triggers `onSendClicked`) and `Shift+Enter` (which inserts a newline) [llamachatinput.cpp:325-340]().

### Drag-and-Drop Integration
`ChatInput` supports dropping files directly from the OS or the Qt Creator Project Explorer.
1.  **`dragEnterEvent`**: Validates that the `QMimeData` contains URLs [llamachatinput.cpp:305-312]().
2.  **`dropEvent`**: Extracts local file paths and passes them to `addFilesFromLocalPaths` [llamachatinput.cpp:314-323]().

### UI State Machine
The "Send/Stop" button changes its icon and functionality based on the `m_isGenerating` boolean.

| State | Icon (Heroicons) | Tooltip | Action |
| :--- | :--- | :--- | :--- |
| **Idle** | `B` (Send) | "Send message to assistant" | `onSendClicked()` |
| **Generating** | `I` (Stop) | "Stop assistant answer generation" | `onStopClicked()` |

Sources: [llamachatinput.cpp:109-115](), [llamachatinput.cpp:154-163](), [llamachatinput.h:46-51]()

## File Attachment System

The widget maintains an internal list of attachments in `m_attachedFiles` (a list of pairs containing the file name and raw data) [llamachatinput.h:53](). These are visualized in `m_attachedFilesBar`, a `QTabBar` configured to look like removable chips [llamachatinput.cpp:124-132]().

### Categorization and Encoding
When a file is added via `addFilesFromLocalPaths`, it is categorized based on its extension:

*   **Images**: Supported formats include `png`, `jpg`, `jpeg`, `webp`, and `svg` [llamachatinput.cpp:27-31]().
*   **Audio**: Supported formats include `wav` and `mp3` [llamachatinput.cpp:33-37]().
*   **Text**: Any file not matching image/audio criteria is treated as a text attachment.

### Data Flow: File to API Payload
The conversion from local files to the JSON-compatible `extra` payload occurs in `getExtraFromAttachedFiles`.

```mermaid
graph TD
    A["Local File Path"] --> B{"File Type Check"}
    B -- "Image" --> C["Read & Base64 Encode"]
    B -- "Audio" --> D["Read & Base64 Encode"]
    B -- "Text" --> E["Read Raw Content"]
    
    C --> F["imageFile Map"]
    D --> G["audioFile Map"]
    E --> H["textFile Map"]
    
    F & G & H --> I["QList<QVariantMap> (extra)"]
    I --> J["Signal: sendRequested(text, extra)"]
```

Sources: [llamachatinput.cpp:240-278](), [llamachatinput.cpp:39-54](), [llamachatinput.h:23-26]()

## UI Implementation Details

### Styling and Theme Integration
The widget uses a custom stylesheet that leverages `llamatheme.h` to resolve "Token" colors (e.g., `Token_Background_Muted`) into RGB values compatible with the current Qt Creator theme [llamachatinput.cpp:165-238]().

### Tool Buttons
The widget uses a specialized icon font (`heroicons_outline.ttf`) for its buttons [llamachatinput.cpp:182-188]().
*   **Tools Button (`O`)**: Toggles `settings().toolsEnabled`. When checked, the icon color changes to the theme's accent color [llamachatinput.cpp:84-98]().
*   **Attach Button (`G`)**: Opens a `QFileDialog` to select files [llamachatinput.cpp:100-107]().

### Class Relationship Diagram
This diagram illustrates how the `ChatInput` entities interact with the broader chat system and Qt framework.

```mermaid
classDiagram
    class ChatInput {
        -QTextEdit* m_txt
        -QToolButton* m_sendStopButton
        -QTabBar* m_attachedFilesBar
        -QList<QPair<QString, QByteArray>> m_attachedFiles
        +onSendClicked()
        +getExtraFromAttachedFiles()
        +setIsGenerating(bool)
    }

    class ChatManager {
        <<Singleton>>
        +appendMessage(text, extra)
        +abort()
    }

    class QTabBar {
        <<Qt Component>>
        +addTab(name)
        +removeTab(index)
    }

    ChatInput --> QTabBar : manages "chips" for
    ChatInput ..> ChatManager : signals sendRequested
    ChatInput ..> LlamaSettings : reads/writes toolsEnabled
```

Sources: [llamachatinput.h:12-54](), [llamachatinput.cpp:87-94](), [llamachatinput.cpp:109-115]()

## Key Functions

### `onSendClicked()`
This function orchestrates the final message assembly. It:
1.  Retrieves the text from `m_txt`.
2.  Collects all attachments via `getExtraFromAttachedFiles()`.
3.  Emits the `sendRequested` signal [llamachatinput.cpp:280-288]().
4.  Calls `cleanUp()` to reset the text box and clear the attachment bar [llamachatinput.cpp:290-303]().

### `addFilesFromLocalPaths(const QStringList &filePaths)`
Handles the ingestion of files. For each path, it:
1.  Reads the file content into a `QByteArray`.
2.  Adds a new tab to `m_attachedFilesBar` with the file's base name and an icon from `FileIconProvider` [llamachatinput.cpp:342-364]().
3.  Stores the data in `m_attachedFiles`.

Sources: [llamachatinput.cpp:280-303](), [llamachatinput.cpp:342-364]()

---

# Page: Conversations View and Storage

# Conversations View and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamachatmanager.h](llamachatmanager.h)
- [llamaconversationsmodel.cpp](llamaconversationsmodel.cpp)
- [llamaconversationsview.cpp](llamaconversationsview.cpp)
- [llamastorage.cpp](llamastorage.cpp)
- [llamastorage.h](llamastorage.h)

</details>



The Conversations View and Storage subsystem provides the persistence and navigation layer for the chat interface. It manages a SQLite database for long-term storage of message trees and provides a sidebar integration for Qt Creator to browse, filter, and manage these conversations.

## Conversations View Sidebar

The `ConversationsView` is the primary UI component for navigating chat history. It is integrated into Qt Creator as a `Core::INavigationWidgetFactory` [llamaconversationsview.cpp:90-101]().

### UI Components and Filtering
The view consists of a `FancyLineEdit` for searching and a `NavigationTreeView` for displaying the list of conversations [llamaconversationsview.cpp:139-149]().

*   **ConversationsFilterModel**: A `QSortFilterProxyModel` subclass that implements client-side filtering. It overrides `filterAcceptsRow` to perform case-insensitive regex matching against conversation titles [llamaconversationsview.cpp:37-57]().
*   **NavigationTreeView**: Displays the filtered list. Double-clicking a row triggers `EditorManager::openEditorWithContents` using the `LLAMACPP_VIEWER_ID`, which opens the corresponding `ChatEditor` [llamaconversationsview.cpp:153-168]().
*   **Context Menu**: Provides management actions including Rename, Delete, Summarize (via LLM), and Export to Markdown [llamaconversationsview.cpp:73-80]().

### Data Flow: UI to Model
The diagram below illustrates how user interactions in the sidebar translate into model updates and persistence calls.

**Sidebar Interaction Flow**
```mermaid
graph TD
    subgraph "Navigation Sidebar (UI Space)"
        "ConversationsView" -- "doubleClicked()" --> "openEditorWithContents()"
        "ConversationsView" -- "customContextMenuRequested()" --> "contextMenuAtPoint()"
        "FancyLineEdit" -- "textChanged()" --> "ConversationsFilterModel"
    end

    subgraph "Data Model Space"
        "ConversationsFilterModel" -- "proxies" --> "ConversationsModel"
        "ConversationsModel" -- "setData(Qt::EditRole)" --> "ChatManager::renameConversation()"
    end

    subgraph "Persistence Space"
        "ChatManager::renameConversation()" -- "calls" --> "Storage::renameConversation()"
        "Storage::renameConversation()" -- "SQL UPDATE" --> "llamacpp.db"
    end
```
**Sources:** [llamaconversationsview.cpp:134-168](), [llamaconversationsmodel.cpp:53-64](), [llamastorage.cpp:205-214]()

## ConversationsModel

The `ConversationsModel` is a `QAbstractTableModel` that serves as the bridge between the `ChatManager`'s in-memory data and the UI [llamaconversationsmodel.cpp:7-9]().

*   **Roles**: It defines custom roles such as `TimestampRole` (raw epoch) and `ConversationIdRole` (internal UUID string) [llamaconversationsmodel.cpp:96-103]().
*   **Columns**: The model exposes three columns: Name, Date, and Conversation ID [llamaconversationsmodel.cpp:66-81]().
*   **Editing**: Inline renaming is supported via `setData` with `Qt::EditRole`, which delegates the update to the `ChatManager` [llamaconversationsmodel.cpp:53-64]().

**Sources:** [llamaconversationsmodel.cpp:23-51](), [llamaconversationsmodel.cpp:96-103]()

## Storage Persistence Layer

The `Storage` class is a singleton that manages a SQLite database located at `llamacpp.db` in the Qt Creator cache directory [llamastorage.cpp:73-87]().

### Schema
The database uses two primary tables [llamastorage.cpp:92-106]():
1.  **`conversations`**: Stores `id`, `name`, `lastModified`, and `currNode` (the ID of the active leaf message).
2.  **`messages`**: Stores individual messages with fields for `role`, `content`, `timings` (JSON), `extra` (JSON attachments), and `parent` (ID of the parent message for branching).

### Key Functions
| Function | Description |
| :--- | :--- |
| `createConversation` | Inserts a new conversation and an initial "root" system message [llamastorage.cpp:153-182](). |
| `appendMsg` | Inserts a message and updates the parent message's `children` JSON array to maintain the tree structure [llamastorage.cpp:278-310](). |
| `filterByLeafNodeId` | Recursively traverses the message tree from a leaf node back to the root to reconstruct a specific linear branch [llamastorage.cpp:388-416](). |
| `deleteMessageBranch` | Recursively deletes a message and all its descendants [llamastorage.cpp:337-360](). |

### Persistence Data Flow
The following diagram maps the logical message branching to the physical SQLite implementation.

**Message Tree Persistence Architecture**
```mermaid
graph TD
    subgraph "Logical Branching (Natural Language Space)"
        "UserMsg_A" --> "Assistant_B1"
        "UserMsg_A" --> "Assistant_B2 (Regenerated)"
    end

    subgraph "Code Entity Space"
        "Assistant_B1" -- "id: 101, parent: 100" --> "Storage::appendMsg()"
        "Assistant_B2" -- "id: 102, parent: 100" --> "Storage::appendMsg()"
        
        subgraph "SQLite Table: messages"
            "db_row_101"["{id: 101, role: 'assistant', parent: 100}"]
            "db_row_102"["{id: 102, role: 'assistant', parent: 100}"]
        end

        "ChatManager::filterByLeafNodeId(102)" -- "Recursive SQL" --> "db_row_102"
        "db_row_102" -- "parent_id" --> "db_row_100"
    end
```
**Sources:** [llamastorage.cpp:105-112](), [llamastorage.cpp:278-310](), [llamastorage.cpp:388-416](), [llamachatmanager.h:30-32]()

## CRUD Operations

### Message Branch Deletion
When a user deletes a message, the system performs a recursive cleanup. `Storage::deleteMessageBranch` fetches all children of the target message and calls itself recursively before deleting the target record from the `messages` table [llamastorage.cpp:337-360]().

### Serialization
Non-primitive data types are serialized to JSON strings before being stored in SQLite:
*   **Extras**: `QList<QVariantMap>` (images, file attachments) are serialized using `QJsonDocument` [llamastorage.cpp:18-24]().
*   **Timings**: Performance metrics (`TimingReport`) are stored as compact JSON objects [llamastorage.cpp:39-49]().

**Sources:** [llamastorage.cpp:18-71](), [llamastorage.cpp:337-360]()

---

# Page: Markdown Rendering

# Markdown Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamamarkdownwidget.cpp](llamamarkdownwidget.cpp)
- [llamamarkdownwidget.h](llamamarkdownwidget.h)
- [llamasyntaxhighligher.cpp](llamasyntaxhighligher.cpp)
- [llamasyntaxhighlighter.h](llamasyntaxhighlighter.h)
- [markdownrenderer.cpp](markdownrenderer.cpp)
- [markdownrenderer.h](markdownrenderer.h)

</details>



The Markdown rendering pipeline in `llama.qtcreator` is responsible for transforming raw LLM output—often streamed token-by-token—into a rich, interactive UI within the chat interface. This system integrates the high-performance `md4c` C parser with Qt's `QTextDocument` architecture to support GitHub-flavored Markdown, syntax highlighting, and custom interactive elements like collapsible "thinking" sections and code block overlays.

### System Architecture

The pipeline follows a "parse-and-replay" model to handle streaming content efficiently. As new text arrives, it is parsed into a sequence of `MarkdownOp` instructions, which are then compared against previous states to perform incremental updates to the display widget.

#### High-Level Component Relationship
The following diagram illustrates how the core classes interact to transform Markdown text into a rendered widget.

**Markdown Rendering Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Stream (Markdown/HTML)"]
    end

    subgraph "Code Entity Space"
        B["MarkdownLabel (Widget)"]
        C["MarkdownRenderer (Base)"]
        D["md4c (C Parser)"]
        E["SyntaxHighlighter"]
        F["ThinkingSectionParser"]
    end

    A -->|"feed()"| B
    B -->|"setMarkdown()"| C
    C -->|"md_parse()"| D
    D -->|"callbacks"| C
    C -->|"processChunk()"| E
    B -.->|"pre-process"| F
    E -->|"MarkdownOp"| C
    C -->|"applyOpToCursor()"| G["QTextDocument"]
```
Sources: [llamamarkdownwidget.cpp:115-136](), [markdownrenderer.cpp:91-110](), [markdownrenderer.h:130-150]()

### Core Components

| Component | Responsibility |
| :--- | :--- |
| **`MarkdownRenderer`** | The engine that bridges `md4c` and `QTextDocument`. It manages the state of the parser and converts Markdown blocks/spans into `MarkdownOp` instructions. |
| **`MarkdownLabel`** | The user-facing widget (derived from `MarkdownRenderer`). It handles UI-specific logic like streaming throttles, animated spinners, and theme-aware color palettes. |
| **`SyntaxHighlighter`** | Integrates `KSyntaxHighlighting` to provide IDE-grade highlighting for code blocks within the chat. |
| **`ThinkingSectionParser`** | A specialized utility that detects `<think>` tags and converts them into collapsible HTML sections. |

### The Rendering Lifecycle

1.  **Throttled Ingestion**: `MarkdownLabel` receives updates but limits conversion to ~30 FPS (33ms) to prevent UI freezes during high-speed streaming [llamamarkdownwidget.cpp:118-121]().
2.  **Instruction Generation**: The `MarkdownRenderer` uses `md4c` to parse the buffer. For every Markdown element (headings, lists, code blocks), it generates a `MarkdownOp` [markdownrenderer.cpp:161-184]().
3.  **Divergence Detection**: To avoid flickering, the renderer compares the new list of operations with `m_lastOps`. It only replays operations from the point where the new text differs from the old [markdownrenderer.cpp:117-150]().
4.  **Interactive Overlays**: For code blocks, the renderer dynamically places `QFrame` overlays containing "Copy" and "Save" buttons on top of the `QTextBrowser` viewport [markdownrenderer.cpp:88-89](), [markdownrenderer.h:119]().

### Visual Integration

The system maps standard Markdown elements to Qt-specific visual representations:

**Entity Mapping**
```mermaid
graph LR
    subgraph "Markdown Source"
        MS1["# Heading"]
        MS2["```cpp ... ```"]
        MS3["&lt;think&gt; ... &lt;/think&gt;"]
        MS4["| Table |"]
    end

    subgraph "Qt Implementation"
        QI1["QTextBlockFormat (Heading)"]
        QI2["SyntaxHighlighter + Overlay"]
        QI3["details-toggle (HTML/CSS)"]
        QI4["QTextTable"]
    end

    MS1 --> QI1
    MS2 --> QI2
    MS3 --> QI3
    MS4 --> QI4
```
Sources: [markdownrenderer.cpp:173-184](), [markdownrenderer.cpp:212-230](), [llamamarkdownwidget.cpp:90-107]()

---

### Child Pages

For detailed technical implementation of the components mentioned above, refer to the following sub-pages:

*   **[MarkdownRenderer and md4c Integration](#4.1)**: Details on the `MarkdownOp` instruction system, the `md4c` callback implementation, and the logic for rendering complex structures like tables and nested lists.
*   **[MarkdownLabel Widget](#4.2)**: Details on the consumer widget, including the `spinner://` URI scheme for animated loading icons, link handling for local files, and dynamic height calculation for chat layouts.
*   **[Thinking Section Parser](#4.3)**: Documentation on the specialized parser used to handle `<think>` tags, including how it integrates with the renderer to create interactive "Thought Process" blocks.

---

# Page: MarkdownRenderer and md4c Integration

# MarkdownRenderer and md4c Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/md4c/CMakeLists.txt](3rdparty/md4c/CMakeLists.txt)
- [3rdparty/md4c/src/md4c.h](3rdparty/md4c/src/md4c.h)
- [llamasyntaxhighligher.cpp](llamasyntaxhighligher.cpp)
- [llamasyntaxhighlighter.h](llamasyntaxhighlighter.h)
- [markdownrenderer.cpp](markdownrenderer.cpp)
- [markdownrenderer.h](markdownrenderer.h)

</details>



The `MarkdownRenderer` is a specialized `QTextBrowser` subclass designed to render Markdown content generated by LLMs in real-time. It leverages the `md4c` C library for high-performance parsing and implements a custom instruction replay system (`MarkdownOp`) to handle streaming updates efficiently without full document re-renders.

### Architecture Overview

The rendering pipeline follows a "Parse-Compare-Replay" pattern. When new data arrives, the `md4c` parser generates a sequence of atomic operations (`MarkdownOp`). These operations are compared against the previous state to find a divergence point, after which the `QTextDocument` is updated incrementally.

#### Component Interaction Diagram
This diagram shows the relationship between the C parser, the instruction buffer, and the Qt UI components.

```mermaid
graph TD
    subgraph "Natural Language Space (Markdown)"
        A["Raw Markdown Stream"]
    end

    subgraph "Code Entity Space"
        B["md4c (C Parser)"]
        C["MarkdownParserContext"]
        D["MarkdownOp (Instruction)"]
        E["MarkdownRenderer (QTextBrowser)"]
        F["SyntaxHighlighter"]
        G["QTextDocument"]
    end

    A -->|feed| B
    B -->|callbacks| C
    C -->|generates| D
    D -->|diff/replay| E
    E -->|updates| G
    F -->|highlights| D
    E -.->|manages| F
```
Sources: [markdownrenderer.h:25-28](), [markdownrenderer.cpp:91-110](), [markdownrenderer.h:130-150]()

---

### Instruction Replay System (MarkdownOp)

To support streaming (where text is appended or modified as the LLM generates it), the renderer does not simply convert Markdown to HTML. Instead, it converts Markdown into a vector of `MarkdownOp` structures.

| Operation Type | Description | Data Fields |
| :--- | :--- | :--- |
| `InsertText` | Appends standard text with specific formatting. | `content`, `charFmt` |
| `InsertCodeBlock` | Creates a block for preformatted code. | `blockFmt`, `charFmt` |
| `InsertTable` | Initializes a `QTextTable`. | `tableRows`, `tableCols` |
| `InsertDetails` | Creates a toggleable section (collapsible). | `content` (summary text) |
| `InsertHeading` | Inserts a block with heading styles. | `blockFmt` |

**Divergence Detection:**
The `feed()` function compares the new `MarkdownOp` vector with `m_lastOps`. It identifies the first index where instructions differ, reverts the `QTextCursor` to that document position, and replays only the new/changed operations.

Sources: [markdownrenderer.h:132-152](), [markdownrenderer.cpp:112-154]()

---

### md4c Parser Integration

The `md4c` library is integrated via static callbacks that populate the `MarkdownParserContext`.

*   **Dialect:** The renderer uses `MD_DIALECT_GITHUB` to support tables, task lists, and strikethroughs [markdownrenderer.cpp:69]().
*   **Callbacks:**
    *   `md_enter_block`: Handles structural elements like `MD_BLOCK_P` (paragraph), `MD_BLOCK_CODE` (code blocks), and `MD_BLOCK_TABLE` [markdownrenderer.cpp:70-71]().
    *   `md_enter_span`: Handles inline elements like `MD_SPAN_STRONG` or `MD_SPAN_A` [markdownrenderer.cpp:72-73]().
    *   `md_text`: Processes the raw text content within blocks or spans [markdownrenderer.cpp:74]().

#### Data Flow: Parser to Document
```mermaid
sequenceDiagram
    participant MR as MarkdownRenderer
    participant MD as md4c Parser
    participant CTX as MarkdownParserContext
    participant OP as MarkdownOp Vector

    MR->>MD: md_parse(buffer)
    MD->>MR: md_enter_block(MD_BLOCK_CODE)
    MR->>CTX: handleCodeBlock()
    CTX->>OP: push(InsertCodeBlock)
    MD->>MR: md_text("void main()...")
    MR->>CTX: handleText()
    CTX->>OP: push(InsertText)
    MR->>MR: applyOpToCursor(op)
```
Sources: [markdownrenderer.cpp:68-74](), [markdownrenderer.cpp:110-154](), [markdownrenderer.h:182-208]()

---

### Syntax Highlighting

Code blocks are highlighted using `KSyntaxHighlighting`. The `SyntaxHighlighter` class (a subclass of `KSyntaxHighlighting::AbstractHighlighter`) processes text chunks and maps editor themes to Markdown rendering styles.

*   **Line-by-Line Processing:** To support streaming, `SyntaxHighlighter::processChunk` buffers partial lines in `m_leftover` until a newline is encountered [llamasyntaxhighlighter.cpp:152-166]().
*   **Theme Mapping:** The `categoryForTextStyle` function maps `KSyntaxHighlighting::Theme` roles to `TextEditor::TextStyle` categories (e.g., `C_KEYWORD`, `C_STRING`, `C_COMMENT`) to ensure consistency with the Qt Creator editor theme [llamasyntaxhighlighter.cpp:22-90]().

Sources: [llamasyntaxhighlighter.h:15-18](), [llamasyntaxhighlighter.cpp:118-150]()

---

### UI Enhancements and Overlays

The `MarkdownRenderer` adds interactive elements on top of the `QTextDocument` layout.

#### Code Block Overlays
For every detected code block, the renderer creates a `QFrame` overlay containing "Copy" and "Save" buttons.
*   **Geometry Tracking:** Since `QTextBrowser` is a scrollable area, the renderer overrides `resizeEvent` and connects to scrollbar signals to call `updateAllOverlaysGeometry()`, ensuring buttons stay pinned to their respective blocks [markdownrenderer.cpp:76-84](), [markdownrenderer.cpp:153]().
*   **Data Extraction:** The `collectCodeById` function retrieves the verbatim text from the `QTextDocument` using the `BlockCodeIdProp` property [markdownrenderer.h:56]().

#### Details/Summary Toggles
The renderer supports `<details>` sections (often used for "Thinking" processes).
*   **State Management:** Toggle states are stored in `m_toggleDetails` [markdownrenderer.h:117]().
*   **Interaction:** `mousePressEvent` detects clicks on summary lines by checking the `DetailsToggleBlockProp` text property and triggers `toggleSection()`, which rebuilds the affected part of the document [markdownrenderer.cpp:84](), [markdownrenderer.h:54]().

#### Table Rendering
Tables are mapped to `QTextTable`. The renderer manages a `m_tableStack` to handle nested structures and applies background colors for alternating rows (`TableOddRow`/`TableEvenRow`) based on the current theme [markdownrenderer.h:114](), [markdownrenderer.cpp:48-50]().

Sources: [markdownrenderer.h:53-58](), [markdownrenderer.cpp:38-66](), [markdownrenderer.cpp:88-103]()

---

# Page: MarkdownLabel Widget

# MarkdownLabel Widget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamamarkdownwidget.cpp](llamamarkdownwidget.cpp)
- [llamamarkdownwidget.h](llamamarkdownwidget.h)
- [llamaspinner.cpp](llamaspinner.cpp)
- [llamaspinner.h](llamaspinner.h)
- [llamaspinner.json](llamaspinner.json)

</details>



The `MarkdownLabel` class is a specialized consumer widget derived from `MarkdownRenderer`. It is designed to display streaming Markdown content within the Chat Interface, providing optimized rendering for real-time LLM outputs, animated loading indicators, and IDE-integrated link handling.

### Core Implementation

`MarkdownLabel` extends `MarkdownRenderer` to provide a read-only, interactive text surface that automatically adjusts its geometry based on content. It uses a `QTextDocument` backend and enforces specific interaction flags to behave like a label while allowing text selection and link interaction.

| Feature | Implementation Detail |
| :--- | :--- |
| **Interaction** | Set to `Qt::TextBrowserInteraction` for selection and link support [llamamarkdownwidget.cpp:60](). |
| **Scrolling** | Scrollbars are disabled (`Qt::ScrollBarAlwaysOff`) to allow the widget to be managed by external layouts [llamamarkdownwidget.cpp:70-71](). |
| **Sizing** | Implements `heightForWidth` to allow dynamic height calculation based on word-wrapped text [llamamarkdownwidget.cpp:145-152](). |
| **Throttling** | Limits Markdown conversion to ~30fps (33ms) to prevent UI thread saturation during high-speed streaming [llamamarkdownwidget.cpp:118-121](). |

**Sources:** [llamamarkdownwidget.h:13-54](), [llamamarkdownwidget.cpp:57-73]()

---

### Streaming and Throttling

To maintain UI responsiveness during rapid LLM token generation, `MarkdownLabel` implements a temporal throttle. When `setMarkdown` is called, it checks a `QElapsedTimer` (`m_markdownConversionTimer`). If less than 33ms have passed since the last update, the request is ignored unless explicitly marked as `completed`.

**Data Flow: Markdown Update**
1. **Input**: New markdown string and completion status.
2. **Throttle**: Check `m_markdownConversionTimer.elapsed() < 33` [llamamarkdownwidget.cpp:118]().
3. **Pre-process**: `adjustMinimumWidth` calculates the space needed for the longest non-wrapped line [llamamarkdownwidget.cpp:126]().
4. **Theming**: `updateColorPalette` synchronizes the widget with the current Qt Creator theme [llamamarkdownwidget.cpp:128]().
5. **Render**: Calls `feed()` to parse via `md4c` and `finish()` if the message is complete [llamamarkdownwidget.cpp:130-132]().

**Sources:** [llamamarkdownwidget.cpp:115-136](), [llamamarkdownwidget.h:50]()

---

### Animated Spinner (spinner:// URI)

The widget supports a custom URI scheme `spinner://` to render animated loading indicators. This is used by the `ThinkingSectionParser` to indicate that an LLM is still processing a thought block.

**Code Entity Space: Spinner Integration**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Animated Loading Icon"]
        B["Custom URI Scheme"]
    end

    subgraph "Code Entity Space"
        C["MarkdownLabel::loadResource"]
        D["QMovie (m_spinner)"]
        E["SpinnerHandler (QImageIOHandler)"]
        F["spinner:// scheme"]
    end

    A --- D
    B --- F
    F --> C
    C --> D
    D --> E
```

- **Resource Loading**: When the `QTextDocument` encounters an image with the `spinner://` scheme, `MarkdownLabel::loadResource` intercepts it [llamamarkdownwidget.cpp:191]().
- **Animation Loop**: A `QMovie` backed by the `SpinnerPlugin` generates frames [llamamarkdownwidget.cpp:80-84]().
- **Frame Updates**: `onSpinnerFrameChanged` triggers a document resource update and a viewport repaint whenever the movie advances [llamamarkdownwidget.cpp:215-222]().
- **Implementation**: The `SpinnerHandler` draws a rotating arc using `QPainter` with theme-aware colors derived from `Token_Text_Default` [llamaspinner.cpp:28-101]().

**Sources:** [llamamarkdownwidget.cpp:189-213](), [llamaspinner.cpp:19-47](), [llamaspinner.h:20-47]()

---

### Link Handling and HoverFilter

`MarkdownLabel` distinguishes between different types of interactive elements through a combination of an event filter and URL scheme detection.

#### Hover Detection
The `HoverFilter` class is installed on the widget's viewport to track mouse movements [llamamarkdownwidget.cpp:77-78]().
- It uses `cursorForPosition` to identify if the mouse is over an anchor [llamamarkdownwidget.cpp:40-43]().
- It emits `linkHovered`, which triggers a `QToolTip` showing the URL or a specific description for internal commands like `details-toggle` [llamamarkdownwidget.cpp:86-94]().

#### Navigation Logic
The `anchorClicked` signal is handled to provide IDE integration:
- **Local Files**: If the URL is a local file, it opens via `Core::EditorManager::openEditor` [llamamarkdownwidget.cpp:102-103]().
- **Web URLs**: Standard web links are opened in the system's default browser via `QDesktopServices` [llamamarkdownwidget.cpp:105]().
- **Internal Commands**: Schemes like `details-toggle` are ignored by the standard navigation logic as they are handled by the `MarkdownRenderer` overlay system [llamamarkdownwidget.cpp:101]().

**Sources:** [llamamarkdownwidget.cpp:25-55](), [llamamarkdownwidget.cpp:96-107]()

---

### Dynamic Height and Layout

Because `MarkdownLabel` is often used inside a scrollable list (like `ChatMessage`), it must accurately report its height requirements to the Qt Layout system.

```mermaid
graph TD
    subgraph "Layout Engine"
        GEOM["QLayout / QScrollArea"]
    end

    subgraph "MarkdownLabel (Code Entities)"
        HFW["heightForWidth(int w)"]
        DOC["QTextDocument"]
        SZ["sizeHint()"]
        UPG["updateGeometry()"]
    end

    GEOM --> HFW
    HFW --> DOC
    DOC -- "size().height()" --> HFW
    HFW -- "return height" --> GEOM
    UPG -- "triggers" --> GEOM
```

- **heightForWidth**: This override temporarily sets the `QTextDocument` width to the proposed layout width `w`, calculates the resulting document height, and adds an optional `m_heightAdjustment` [llamamarkdownwidget.cpp:145-152]().
- **Size Hint**: Returns a width based on the `minimumWidth` calculated during `adjustMinimumWidth` to ensure code blocks or long lines don't get prematurely clipped [llamamarkdownwidget.cpp:159-164]().

**Sources:** [llamamarkdownwidget.cpp:138-152](), [llamamarkdownwidget.cpp:224-230]()

---

# Page: Thinking Section Parser

# Thinking Section Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamathinkingsectionparser.cpp](llamathinkingsectionparser.cpp)
- [llamathinkingsectionparser.h](llamathinkingsectionparser.h)
- [llamatypes.h](llamatypes.h)

</details>



The `ThinkingSectionParser` class is a utility component responsible for detecting, extracting, and formatting "thought" or "reasoning" blocks within LLM responses. These blocks, typically generated by reasoning models (like DeepSeek-R1 or O1), are delimited by `` tags. The parser transforms these raw tags into interactive HTML `<details>` elements, allowing the chat interface to display reasoning processes as expandable sections with specialized status indicators.

## Implementation Overview

The parser operates as a static utility class. It handles both fully completed responses and streaming responses where a thinking block might still be open.

### Token Detection and Extraction
The parser identifies sections using hardcoded tokens:
- **Start Token**: `` [[llamathinkingsectionparser.cpp:7-7]()]

The core logic differentiates between two states:
1.  **Completed Block**: Both start and end tokens are present. The content between them is extracted as thinking content [[llamathinkingsectionparser.cpp:24-28]()].
2.  **Streaming Block**: A start token is present but no end token exists yet. The parser treats everything from the start token to the end of the current string as the active thinking content [[llamathinkingsectionparser.cpp:29-32]()].

### HTML Transformation
The parser converts raw text into HTML that the `MarkdownLabel` can render.
- **Finished Sections**: Uses a static icon from the `heroicons_outline` font (character 'Q') and the label "Thought Process" [[llamathinkingsectionparser.cpp:51-52]()].
- **In-Progress Sections**: Uses an animated spinner via the `spinner://tool` URI scheme and the label "Thinking" [[llamathinkingsectionparser.cpp:54-55]()].

The resulting structure is a `<details>` element, which provides a native UI toggle for the content [[llamathinkingsectionparser.cpp:58-59]()].

### Logical Flow: Content Processing
The following diagram illustrates how the `ThinkingSectionParser` processes a raw string containing reasoning tokens into a formatted output.

**Diagram: Thinking Section Transformation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Raw Stream)"
        A["Raw LLM Output Stream"]
    end

    subgraph "Code Entity Space: ThinkingSectionParser"
        B["replaceThinkingSections(src, completed)"]
        C{"hasThinkingSection?"}
        D["indexOf(' Result: 42"
    CM->>M: Update content
    M->>TSP: replaceThinkingSections(content, true)
    TSP-->>M: "<details><summary>...Thought Process</summary>Calculating...Done.</details> Result: 42"
    M->>ML: Set Markdown/HTML
    Note over ML: Renders Static Icon
```
**Sources:** [[llamathinkingsectionparser.cpp:62-110](), [llamathinkingsectionparser.h:18-19](), [llamatypes.h:58-74]()]

## UI Integration Details

### Spinner Integration
The parser uses the internal `spinner://` protocol:
- **URI**: `spinner://tool` [[llamathinkingsectionparser.cpp:54]()]
- **Mechanism**: The `MarkdownLabel` (via `MarkdownRenderer`) intercepts this URI and replaces it with an animated `LlamaSpinner` widget or cached animation frame. This provides visual feedback that the LLM is still "thinking" even if no new text is currently being appended to the thinking block.

### Localization
Labels are wrapped in the `Tr::tr()` macro for internationalization support:
- `Tr::tr("Thought Process")` [[llamathinkingsectionparser.cpp:52]()]
- `Tr::tr("Thinking")` [[llamathinkingsectionparser.cpp:55]()]

**Sources:** [[llamathinkingsectionparser.cpp:45-60]()]

---

# Page: LLM Tool System

# LLM Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [tools/factory.h](tools/factory.h)
- [tools/tool.cpp](tools/tool.cpp)
- [tools/tool.h](tools/tool.h)

</details>



The LLM Tool System provides an agentic framework that allows the Assistant to interact directly with the host environment and the Qt Creator IDE. By leveraging a structured registry of specialized tools, the system enables the LLM to perform complex tasks such as reading/writing code, executing builds, and searching the filesystem.

## Architecture Overview

The tool system is built on a decoupled architecture where tools are defined as independent entities and registered into a central factory. This allows `ChatManager` to dynamically instantiate and execute tools based on the LLM's function-calling responses.

### Tool Execution Flow

When the LLM decides to use a tool, it emits a structured JSON response. `ChatManager` parses this request and orchestrates the execution through the following components:

1.  **`Tool` Base Class**: Defines the interface for all executable actions, including metadata for the LLM (JSON schema) and execution logic.
2.  **`ToolFactory`**: A singleton registry that maps tool names (e.g., `"edit_file"`) to their concrete implementations.
3.  **`ChatManager`**: Handles the lifecycle of a tool call, from instantiation via the factory to updating the conversation state with the tool's output.

### System Interaction Diagram

The following diagram illustrates how the "Natural Language Space" (LLM Generation) transitions into "Code Entity Space" (Tool Execution) within the plugin.

```mermaid
sequenceDiagram
    participant LLM as "LLM (llama.cpp server)"
    participant CM as "LlamaCpp::ChatManager"
    participant TF as "LlamaCpp::ToolFactory"
    participant T as "LlamaCpp::Tool Implementation"

    LLM->>CM: SSE Stream (tool_call: "read_file")
    CM->>TF: create("read_file")
    TF-->>CM: std::unique_ptr<Tool>
    CM->>T: run(arguments, callback)
    Note over T: Interacts with Qt Creator APIs<br/>(Core::DocumentManager, etc.)
    T-->>CM: callback(output, success)
    CM->>LLM: Send "role: tool" message with output
```
**Sources:** [llamachatmanager.cpp:1-100](), [tools/factory.h:10-45](), [tools/tool.h:9-39]()

---

## Core Components

### The Tool Base Class
Every tool in the system inherits from the `Tool` abstract base class. This class ensures that the tool provides both the technical requirements for the LLM and the UI requirements for the Chat view.

| Method | Purpose |
| :--- | :--- |
| `name()` | Returns the identifier used in JSON schemas (e.g., `list_dir`). |
| `toolDefinition()` | Returns the JSON schema describing the tool's parameters to the LLM. |
| `oneLineSummary()` | Provides a human-readable string for the `<summary>` tag in the chat UI. |
| `detailsMarkdown()` | Formats the tool's output (e.g., diffs or tables) for the chat display. |
| `run()` | The asynchronous execution logic of the tool. |

**Sources:** [tools/tool.h:9-39](), [tools/tool.cpp:5-13]()

### ToolFactory Registry
The `ToolFactory` manages the availability of tools. Concrete tool implementations register themselves using a creator lambda, typically within their own `.cpp` file to maintain modularity.

```mermaid
classDiagram
    class ToolFactory {
        +instance() ToolFactory$
        +registerCreator(name, lambda)
        +create(name) std::unique_ptr~Tool~
        +creatorsList() QStringList
    }
    class Tool {
        <<interface>>
        +name()*
        +run()*
    }
    ToolFactory "1" o-- "n" Tool : creates
```
**Sources:** [tools/factory.h:10-45]()

---

## Tool Categories

The system divides tools into two primary categories based on their interaction level with the host environment and the IDE.

### Filesystem and Code Tools
These tools provide the LLM with "eyes and hands" on the local filesystem. They allow the assistant to explore the codebase and apply modifications. Key tools include:
*   `readfile_tool`: Retrieves content from specific files.
*   `editfile_tool`: Performs sophisticated file manipulations (insert, replace, delete) and generates diffs.
*   `regexsearch_tool`: Allows the LLM to find patterns across the entire project.

For details on implementation and JSON schemas, see **[Filesystem and Code Tools](#5.1)**.

### Project and IDE Tools
These tools integrate with the Qt Creator `ProjectExplorer` and `Core` systems to understand the project structure and execution state. Key tools include:
*   `list_project_tool`: Enumerates all files currently tracked by the IDE project.
*   `build_project_tool` / `run_project_tool`: Triggers the IDE's build/run pipelines and captures output.
*   `list_issues_tool`: Pulls current compiler errors and warnings into the chat context.

For details on IDE integration points, see **[Project and IDE Tools](#5.2)**.

---

## Summary of Available Tools

The following table lists the tools defined in the codebase and their corresponding source locations.

| Tool Name | Class / File | Description |
| :--- | :--- | :--- |
| `read_file` | `tools/readfile_tool.h` | Read file contents |
| `edit_file` | `tools/editfile_tool.h` | Create/Edit files with diffs |
| `list_dir` | `tools/listdir_tool.h` | List directory contents |
| `regex_search` | `tools/regexsearch_tool.h` | Search codebase via regex |
| `build_project`| `tools/build_project_tool.h` | Trigger Qt Creator build |
| `run_project`  | `tools/run_project_tool.h` | Run project and capture output |
| `ask_user`     | `tools/askuser_tool.h` | Prompt user for clarification |

**Sources:** [CMakeLists.txt:87-100](), [tools/factory.h:35-39]()

---

# Page: Filesystem and Code Tools

# Filesystem and Code Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/llamatools_test.cpp](tests/llamatools_test.cpp)
- [tools/askuser_tool.h](tools/askuser_tool.h)
- [tools/create_directory_tool.cpp](tools/create_directory_tool.cpp)
- [tools/editfile_tool.cpp](tools/editfile_tool.cpp)
- [tools/editfile_tool.h](tools/editfile_tool.h)
- [tools/listdir_tool.cpp](tools/listdir_tool.cpp)
- [tools/listdir_tool.h](tools/listdir_tool.h)
- [tools/open_project_tool.cpp](tools/open_project_tool.cpp)
- [tools/readfile_tool.cpp](tools/readfile_tool.cpp)
- [tools/regexsearch_tool.cpp](tools/regexsearch_tool.cpp)
- [tools/tool_utils.cpp](tools/tool_utils.cpp)
- [tools/tool_utils.h](tools/tool_utils.h)

</details>



The Filesystem and Code Tools provide the LLM with the ability to navigate, inspect, and modify the local codebase. These tools bridge the gap between the LLM's natural language reasoning and the physical file system managed by Qt Creator.

### Overview of Tools

The tools are implemented as subclasses of the `Tool` base class and are registered with the `ToolFactory` [tools/factory.h](). They utilize `Utils::FilePath` for cross-platform path handling and integrate with Qt Creator's `ProjectManager` to resolve relative paths against the active project.

| Tool Name | Class | Primary Function |
| :--- | :--- | :--- |
| `read_file` | `ReadFileTool` | Reads specific line ranges or entire files. |
| `edit_file` | `EditFileTool` | Atomic file operations (replace, insert, delete, create). |
| `list_directory` | `ListDirTool` | Lists directory contents with file sizes and metadata. |
| `create_directory` | `CreateDirectoryTool` | Idempotent directory creation. |
| `regex_search` | `RegexSearchTool` | Asynchronous codebase-wide pattern matching. |

**Sources:** [tools/readfile_tool.cpp:20-25](), [tools/editfile_tool.cpp:20-25](), [tools/listdir_tool.cpp:11-14](), [tools/create_directory_tool.cpp:23-26](), [tools/regexsearch_tool.cpp:28-31]()

---

### Path Resolution Logic

Most filesystem tools use the helper function `absoluteProjectPath` to resolve paths provided by the LLM. This ensures that relative paths are correctly mapped to either the active project's root or the global projects directory.

**Logic Flow:**
1. Check if the provided path is absolute; if so, use it directly [tools/tool_utils.cpp:18-19]().
2. Retrieve the `Core::DocumentManager::projectsDirectory()` as a fallback [tools/tool_utils.cpp:11-11]().
3. If a startup project exists via `ProjectManager::startupProject()`, use its directory as the primary base [tools/tool_utils.cpp:14-15]().
4. Prefer the path relative to the project if it exists on disk; otherwise, use the general projects directory [tools/tool_utils.cpp:19-21]().

**Sources:** [tools/tool_utils.cpp:9-23]()

---

### File Inspection and Navigation

#### ReadFileTool
The `ReadFileTool` allows the LLM to read file contents with a safety limit of 250 lines per request to prevent context window overflow [tools/readfile_tool.cpp:97-100](). It supports reading specific line ranges (`first_line` to `last_line_inclusive`) or the entire file if explicitly requested [tools/readfile_tool.cpp:32-40]().

#### ListDirTool
`ListDirTool` provides structural context. It iterates through directory entries using `Utils::FileFilter` [tools/listdir_tool.cpp:53-57](). It returns a formatted list containing:
*   Entry type (e.g., `[DIR]`) [tools/listdir_tool.cpp:65-65]().
*   Human-readable file sizes (B, KiB, MiB, GiB) [tools/listdir_tool.cpp:71-78]().
*   Last modified timestamps in ISO format [tools/listdir_tool.cpp:80-81]().

**Sources:** [tools/readfile_tool.cpp:60-115](), [tools/listdir_tool.cpp:42-86]()

---

### Codebase Searching

The `RegexSearchTool` performs asynchronous text searches across the project. It integrates with Qt Creator's search infrastructure to remain performant on large codebases.

#### RegexSearch Execution Diagram

```mermaid
sequenceDiagram
    participant LLM as "LLM (Assistant)"
    participant RS as "RegexSearchTool::run"
    participant PM as "ProjectManager"
    participant UF as "Utils::findInFiles"
    participant FW as "QFutureWatcher"

    LLM->>RS: Call regex_search(regex, include_pattern)
    RS->>PM: Get startupProject() directory [tools/regexsearch_tool.cpp:82-83]
    RS->>UF: Start async search [tools/regexsearch_tool.cpp:94-94]
    UF-->>RS: Return QFuture<SearchResultItems>
    RS->>FW: Set future and connect finished() [tools/regexsearch_tool.cpp:97-101]
    Note over FW: Searching files...
    FW->>RS: finished() signal
    RS->>RS: Format matches "file:line: content" [tools/regexsearch_tool.cpp:126-127]
    RS-->>LLM: Return search results
```

**Key Implementation Details:**
*   **Default Exclusions:** Automatically ignores `.git`, `.qtcreator`, and `build` directories [tools/regexsearch_tool.cpp:88-89]().
*   **Result Limits:** Caps output at 100 matches by default to protect the LLM's context, unless `provide_all_results` is true [tools/regexsearch_tool.cpp:78-79]().
*   **Path Relativization:** Converts absolute paths from the search engine back to relative paths for the LLM [tools/regexsearch_tool.cpp:119-121]().

**Sources:** [tools/regexsearch_tool.cpp:69-143]()

---

### File Modification: EditFileTool

The `EditFileTool` is the primary mechanism for the LLM to apply changes. It supports five operations: `replace`, `insert`, `delete`, `create`, and `delete_file` [tools/editfile_tool.cpp:43-49]().

#### Operation Implementation

| Operation | Implementation Logic |
| :--- | :--- |
| **create** | Ensures file doesn't exist, creates parent directories if needed, and writes content [tools/editfile_tool.cpp:124-143](). |
| **replace** | Splices `QStringList` of file lines by removing `endIdx - startIdx` and inserting new text [tools/editfile_tool.cpp:190-200](). |
| **insert** | Inserts text at `line - 1` without removing any existing lines [tools/editfile_tool.cpp:202-210](). |
| **delete** | Removes the range of lines from the internal `QStringList` [tools/editfile_tool.cpp:212-220](). |
| **delete_file** | Uses `Utils::FilePath::removeFile()` to delete from disk [tools/editfile_tool.cpp:145-156](). |

#### Data Flow: Natural Language to File System

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM JSON Request"] -- "operation: 'replace'" --> B["EditFileTool::run"]
        A -- "line: 10, end_line: 12" --> B
    end

    subgraph "Code Entity Space"
        B -- "absoluteProjectPath()" --> C["Utils::FilePath"]
        C -- "fileContents()" --> D["QStringList (fileLines)"]
        D -- "QStringList::replace()" --> E["Modified QStringList"]
        E -- "writeFileContents()" --> F["Local Disk"]
    end

    style B stroke-width:2px
    style C stroke-width:2px
    style F stroke-width:2px
```

**Testing:** The integrity of these operations is verified in `LlamaToolsTest`, which uses `QTemporaryDir` to simulate a project environment and asserts on file content after tool execution [tests/llamatools_test.cpp:62-140]().

**Sources:** [tools/editfile_tool.cpp:158-230](), [tests/llamatools_test.cpp:40-58](), [tools/tool_utils.cpp:9-23]()

---

# Page: Project and IDE Tools

# Project and IDE Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamalocatorfilter.cpp](llamalocatorfilter.cpp)
- [tools/askuser_tool.cpp](tools/askuser_tool.cpp)
- [tools/build_project_tool.cpp](tools/build_project_tool.cpp)
- [tools/build_project_tool.h](tools/build_project_tool.h)
- [tools/create_directory_tool.h](tools/create_directory_tool.h)
- [tools/list_issues_tool.cpp](tools/list_issues_tool.cpp)
- [tools/list_issues_tool.h](tools/list_issues_tool.h)
- [tools/list_project_tool.cpp](tools/list_project_tool.cpp)
- [tools/list_project_tool.h](tools/list_project_tool.h)
- [tools/open_project_tool.h](tools/open_project_tool.h)
- [tools/python_tool.cpp](tools/python_tool.cpp)
- [tools/python_tool.h](tools/python_tool.h)
- [tools/run_project_tool.cpp](tools/run_project_tool.cpp)
- [tools/run_project_tool.h](tools/run_project_tool.h)

</details>



This section documents the agentic tools that interact directly with the Qt Creator IDE environment. These tools allow the LLM to manage projects, trigger builds, execute code, and retrieve diagnostic information (errors/warnings) directly from the IDE's internal state.

## Overview of IDE Integration Tools

The project tools leverage the `ProjectExplorer` and `Core` namespaces of Qt Creator to bridge the gap between the LLM's text generation and the IDE's functional capabilities.

### Data Flow: LLM to IDE
1. **Tool Definition**: Each tool provides a JSON schema via `toolDefinition()` [tools/build_project_tool.cpp:34-53]().
2. **Invocation**: `ChatManager` receives a tool call from the LLM and invokes the `run()` method [tools/build_project_tool.cpp:62-63]().
3. **IDE Interaction**: The tool uses Qt Creator's singletons (e.g., `ProjectManager`, `BuildManager`, `TaskHub`) to perform actions.
4. **Callback**: The result is passed back to the LLM via a `done` callback [tools/build_project_tool.cpp:114]().

### IDE Tool Mapping
| Tool Name | Class | Primary IDE Interface |
| :--- | :--- | :--- |
| `build_project` | `BuildProjectTool` | `ProjectExplorer::BuildManager` |
| `run_project` | `RunProjectTool` | `ProjectExplorer::RunControl` |
| `list_project_files` | `ListProjectFilesTool` | `ProjectExplorer::Project` |
| `list_issues` | `ListIssuesTool` | `ProjectExplorer::TaskHub` |
| `ask_user` | `AskUserTool` | `QDialog` / `QTextEdit` |

**Sources:** [tools/build_project_tool.cpp:17-25](), [tools/run_project_tool.cpp:16-26](), [tools/list_issues_tool.cpp:89-93](), [tools/askuser_tool.cpp:18-22]().

---

## Project Management Tools

### Build and Open Projects
The `BuildProjectTool` and `ListProjectFilesTool` handle project lifecycle. If a project path is provided that is not currently open, these tools attempt to open it using `ProjectExplorerPlugin::openProject()` [tools/list_project_tool.cpp:78-84]().

*   **`build_project`**: Triggers a build for a specific project file. It connects to the `BuildManager::buildQueueFinished` signal to capture the result asynchronously [tools/build_project_tool.cpp:103-115]().
*   **`list_project_files`**: Enumerates all files known to the project (e.g., via `.pro` or `CMakeLists.txt`) using `project->files(Project::AllFiles)` [tools/list_project_tool.cpp:93-97]().

### Run Project and Capture Output
The `RunProjectTool` executes the project's active run configuration. Unlike a standard "Run" in the IDE, it captures `stdout` and `stderr` to return to the LLM.

**Execution Logic:**
1. It retrieves the `RunConfiguration` from the active project [tools/run_project_tool.cpp:81]().
2. It creates a `RunControl` object with `NORMAL_RUN_MODE` [tools/run_project_tool.cpp:88]().
3. It uses `QtTaskTree::Storage` and a `modifier` lambda to hook into `Process::readyReadStandardOutput` and `Process::readyReadStandardError` [tools/run_project_tool.cpp:104-116]().
4. The output is buffered and returned once the `Process::done` signal is emitted [tools/run_project_tool.cpp:118-138]().

**Sources:** [tools/build_project_tool.cpp:62-118](), [tools/run_project_tool.cpp:64-147](), [tools/list_project_tool.cpp:61-101]().

---

## Diagnostic and Interaction Tools

### List Issues (Compiler Errors/Warnings)
Because Qt Creator does not provide a direct public API to iterate over all current tasks in the "Issues" pane, the plugin implements an `IssueCollector` singleton [tools/list_issues_tool.cpp:27-35]().

**Implementation of `IssueCollector`:**
*   It listens to `TaskHub::taskAdded`, `TaskHub::taskRemoved`, and `TaskHub::tasksCleared` [tools/list_issues_tool.cpp:42-64]().
*   It maintains an internal `QVector<Task> m_tasks` to mirror the IDE's state [tools/list_issues_tool.cpp:84]().
*   The `ListIssuesTool` queries this collector to format issues into a string: `file_path:line_number: [TYPE] description` [tools/list_issues_tool.cpp:191-198]().

### Ask User
The `AskUserTool` allows the LLM to pause generation and request clarification.
*   **Thread Safety**: Since LLM tools may run in background threads, the tool uses `QMetaObject::invokeMethod` with `Qt::QueuedConnection` to ensure the dialog is opened on the GUI thread [tools/askuser_tool.cpp:101-109]().
*   **UI**: Displays a `QDialog` containing a read-only `QLabel` for the question and a `QTextEdit` for the user's multi-line response [tools/askuser_tool.cpp:57-82]().

**Sources:** [tools/list_issues_tool.cpp:27-85](), [tools/askuser_tool.cpp:57-112]().

---

## Architecture Diagrams

### IDE Tool Execution Flow
This diagram shows how a tool request from the Natural Language Space (LLM) interacts with specific Code Entities in the IDE.

```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        A["Tool Call: 'build_project'"]
    end

    subgraph "Code Entity Space (Plugin Tools)"
        B["LlamaCpp::Tools::BuildProjectTool::run()"]
        C["LlamaCpp::IssueCollector"]
        D["LlamaCpp::Tools::RunProjectTool::run()"]
    end

    subgraph "Qt Creator ProjectExplorer Space"
        E["ProjectExplorer::BuildManager"]
        F["ProjectExplorer::TaskHub"]
        G["ProjectExplorer::RunControl"]
        H["ProjectExplorer::ProjectManager"]
    end

    A --> B
    B --> E
    B --> H
    F -- "signals (taskAdded)" --> C
    D --> G
    G -- "Process::readyRead" --> D
```
**Sources:** [tools/build_project_tool.cpp:117](), [tools/list_issues_tool.cpp:42-46](), [tools/run_project_tool.cpp:88-110]().

### Task Monitoring Data Flow
This diagram details how the `IssueCollector` maintains a synchronized state of IDE diagnostics.

```mermaid
graph LR
    subgraph "Qt Creator Internals"
        TH["ProjectExplorer::TaskHub"]
    end

    subgraph "Llama.qtcreator Tool System"
        IC["LlamaCpp::IssueCollector"]
        LIT["LlamaCpp::ListIssuesTool"]
        TM["m_tasks (QVector<Task>)"]
    end

    TH -- "taskAdded(Task)" --> IC
    TH -- "tasksCleared(Id)" --> IC
    IC -- "updates" --> TM
    LIT -- "queries" --> TM
    LIT -- "returns string to" --> LLM["ChatManager / LLM"]
```
**Sources:** [tools/list_issues_tool.cpp:42-65](), [tools/list_issues_tool.cpp:176-178]().

---

## Python Interpreter Tool
The `PythonTool` provides a sandbox-like environment for the LLM to execute logic.
*   **Process**: It spawns `python3 -u -c "<code>"` using `QProcess` [tools/python_tool.cpp:63-65]().
*   **Working Directory**: Defaults to the current startup project's directory or the global projects directory [tools/python_tool.cpp:66-69]().
*   **Output**: Captures both `stdout` and `stderr`. If the exit code is non-zero, `stderr` is appended to the result returned to the LLM [tools/python_tool.cpp:73-84]().

**Sources:** [tools/python_tool.cpp:58-88]().

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamaconstants.h](llamaconstants.h)
- [llamaplugin.cpp](llamaplugin.cpp)
- [llamaplugin.h](llamaplugin.h)
- [llamasettings.cpp](llamasettings.cpp)
- [llamasettings.h](llamasettings.h)
- [toolsettingswidget.cpp](toolsettingswidget.cpp)
- [toolsettingswidget.h](toolsettingswidget.h)

</details>



The llama.qtcreator plugin provides a comprehensive configuration system built on the Qt Creator `Utils::AspectContainer` framework. Settings are divided into global application-level configurations (FIM, Chat, and Sampling) and per-project overrides.

The configuration is primarily managed by the `LlamaSettings` class [llamasettings.h:12-67](), which defines the various "aspects" (individual settings) and their default values.

### Configuration Architecture

The plugin uses a hierarchical approach to settings, where global defaults can be overridden by project-specific logic.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Interface" --> "Global Settings Dialog"
        "User Interface" --> "Project Settings Sidebar"
    end

    subgraph "Code Entity Space"
        "Global Settings Dialog" --> "LlamaCpp::ToolsSettingsPage"
        "Project Settings Sidebar" --> "LlamaCpp::LlamaProjectSettings"
        
        "LlamaCpp::ToolsSettingsPage" --> "LlamaCpp::ToolsSettingsWidget"
        "LlamaCpp::ToolsSettingsWidget" --> "LlamaCpp::LlamaSettings"
        
        "LlamaCpp::LlamaSettings" -- "Persists to" --> "LlamaCpp.ini"
        "LlamaCpp::LlamaProjectSettings" -- "Persists to" --> "Project.user"
        
        "LlamaCpp::LlamaPlugin" -- "Reads" --> "LlamaCpp::LlamaSettings"
        "LlamaCpp::ChatManager" -- "Reads" --> "LlamaCpp::LlamaSettings"
    end

    style "LlamaCpp::LlamaSettings" stroke-width:2px
    style "LlamaCpp::LlamaProjectSettings" stroke-width:2px
```
**Sources:** [llamasettings.h:12-92](), [llamaplugin.cpp:143-178](), [toolsettingswidget.cpp:17-48]()

---

## 6.1 Global Settings (FIM and Chat)

Global settings are registered under the `ZY.LlamaCpp` category [llamaconstants.h:17]() and appear in the Qt Creator **Tools > Options** dialog. These settings control the core behavior of the LLM integration.

### Fill-In-the-Middle (FIM) Parameters
These settings define how the plugin requests code completions from the `llama.cpp` server.
*   **Endpoint:** The URL for the infill completion (default: `http://127.0.0.1:8012/infill`) [llamasettings.cpp:59]().
*   **Context Control:** `nPrefix` and `nSuffix` determine how many lines of code around the cursor are sent to the model [llamasettings.cpp:71-85]().
*   **Timing Limits:** `tMaxPredictMs` limits how long the plugin waits for a prediction before timing out [llamasettings.cpp:115]().
*   **Context Ring:** Parameters like `ringNChunks` and `ringChunkSize` control the RAG-like (Retrieval-Augmented Generation) context gathered from other open files [llamasettings.cpp:149-164]().

### Chat and Sampling Parameters
These settings control the behavior of the Chat interface and the LLM's creativity/determinism.
*   **Sampling:** Includes `temperature`, `top_k`, `top_p`, `min_p`, and `dry_penalty` aspects [llamasettings.h:44-60]().
*   **System Message:** The default prompt used to define the AI's persona [llamasettings.h:41]().
*   **Performance:** `showTokensPerSecond` toggles the display of generation speed in the chat UI [llamasettings.h:63]().

For details on specific parameter ranges and internal logic, see **[Global Settings (FIM and Chat)](#6.1)**.

**Sources:** [llamasettings.cpp:46-245](), [llamasettings.h:12-67]()

---

## 6.2 Per-Project Settings and Tools Configuration

The plugin allows users to enable or disable features on a per-project basis and fine-tune which agentic tools the LLM is permitted to use.

### Project Overrides
The `LlamaProjectSettings` class [llamasettings.h:71-83]() manages settings stored in the `.user` file of a Qt Creator project.
*   **Enable/Disable:** Projects can explicitly disable the plugin even if it is globally enabled [llamasettings.h:81]().
*   **Global Override:** The `useGlobalSettings` aspect determines if the project should ignore local overrides and follow the main plugin configuration [llamasettings.h:82]().

### Tools Configuration
The `ToolsSettingsPage` [llamasettings.cpp:18-25]() provides a UI for managing agentic tools.
*   **Tool Selection:** Users can toggle individual tools (e.g., `readfile_tool`, `editfile_tool`) via the `ToolsSettingsWidget` [toolsettingswidget.cpp:17-48]().
*   **JSON Definitions:** The widget displays the JSON schema that will be sent to the LLM for each tool, helping users understand what the model "sees" [toolsettingswidget.cpp:89-102]().

```mermaid
classDiagram
    class LlamaSettings {
        +BoolAspect enableLlamaCpp
        +StringAspect endpoint
        +IntegerAspect nPredict
        +DoubleAspect temperature
        +StringListAspect enabledToolsList
    }
    class LlamaProjectSettings {
        +Project project
        +BoolAspect enableLlamaCpp
        +BoolAspect useGlobalSettings
        +isEnabled() bool
    }
    LlamaSettings <|-- LlamaProjectSettings : logical-dependency
```

For details on the tool registry and project integration, see **[Per-Project Settings and Tools Configuration](#6.2)**.

**Sources:** [llamasettings.h:71-90](), [toolsettingswidget.cpp:50-87](), [llamaconstants.h:5-7]()

---

# Page: Global Settings (FIM and Chat)

# Global Settings (FIM and Chat)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamasettings.cpp](llamasettings.cpp)
- [llamasettings.h](llamasettings.h)
- [toolsettingswidget.cpp](toolsettingswidget.cpp)
- [toolsettingswidget.h](toolsettingswidget.h)

</details>



This page details the configuration infrastructure of the llama.qtcreator plugin. All global settings are managed by the `LlamaSettings` class, which acts as a centralized container for Fill-In-the-Middle (FIM) parameters, Chat interface configurations, and LLM sampling logic.

## Configuration Architecture

The plugin utilizes the `Utils::AspectContainer` pattern from the Qt Creator API to manage settings. This allows for automatic serialization, type-safe access, and integration with the Qt Creator Options dialog.

### Settings Lifecycle
The `LlamaSettings` class is instantiated as a singleton through the `LlamaCpp::settings()` function [llamasettings.cpp:38-44](). Settings are grouped under the `LlamaCpp` key in the IDE's configuration files [llamasettings.cpp:48]().

### Data Flow Diagram
This diagram illustrates how user-defined settings in the "Natural Language Space" (UI Dialogs) map to the "Code Entity Space" (Aspects and Network Payloads).

```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        A["Settings Dialog"] -- "User Input" --> B["ToolsSettingsPage"]
    end

    subgraph "Code Entity Space"
        B -- "setSettingsProvider" --> C["LlamaSettings (Singleton)"]
        C -- "Utils::StringAspect" --> D["endpoint / chatEndpoint"]
        C -- "Utils::IntegerAspect" --> E["nPredict / nPrefix / nSuffix"]
        C -- "Utils::DoubleAspect" --> F["temperature / top_p"]
        
        D -- "JSON Construction" --> G["Network Request"]
        E -- "Context Slicing" --> G
        F -- "Sampling Params" --> G
    end

    G -- "HTTP POST" --> H["llama.cpp Server"]
```
Sources: [llamasettings.h:12-67](), [llamasettings.cpp:18-44]()

---

## Fill-In-the-Middle (FIM) Settings

FIM settings control the behavior of the real-time code completion engine. These parameters determine how much code context is sent to the server and how the suggestions are triggered.

| Setting | Aspect Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `endpoint` | `StringAspect` | `.../infill` | The network URL for the llama.cpp infill service [llamasettings.cpp:59](). |
| `nPrefix` | `IntegerAspect` | `256` | Lines of code before the cursor sent as prefix context [llamasettings.cpp:74](). |
| `nSuffix` | `IntegerAspect` | `64` | Lines of code after the cursor sent as suffix context [llamasettings.cpp:82](). |
| `nPredict` | `IntegerAspect` | `128` | Maximum tokens the model is allowed to generate per completion [llamasettings.cpp:90](). |
| `autoFim` | `BoolAspect` | `true` | Enables automatic triggering on cursor movement [llamasettings.cpp:130](). |
| `maxLineSuffix`| `IntegerAspect` | `8` | Suppresses FIM if more than N characters exist to the right of the cursor [llamasettings.cpp:137](). |
| `maxCacheKeys` | `IntegerAspect` | `250` | Size limit for the `m_cacheData` SHA256 completion cache [llamasettings.cpp:145](). |

### Timing and Info Limits
*   **tMaxPredictMs**: Maximum time (default 1000ms) allowed for the server to generate a prediction [llamasettings.cpp:115]().
*   **showInfo**: Controls UI verbosity (0: disabled, 1: status bar, 2: inline text marks) [llamasettings.cpp:122-125]().

Sources: [llamasettings.cpp:55-147](), [llamasettings.h:19-32]()

---

## Context Ring Parameters

The "Ring" system provides additional context beyond the immediate file prefix/suffix by pulling chunks from other open documents and the clipboard.

```mermaid
graph LR
    subgraph "Ring Buffer Logic"
        R1["ringNChunks"] -- "Max Chunks" --> RB["Context Assembler"]
        R2["ringChunkSize"] -- "Lines per Chunk" --> RB
        R3["ringScope"] -- "Search Range" --> RB
        R4["ringUpdateMs"] -- "Sync Frequency" --> RB
    end
    
    RB --> P["Prompt Payload"]
    P --> S["llama.cpp Server KV Cache"]
```

*   **ringNChunks**: Limits the total number of external code fragments sent (default 16) [llamasettings.cpp:152]().
*   **ringChunkSize**: The maximum number of lines per fragment (default 64) [llamasettings.cpp:160]().
*   **ringScope**: The line range around the cursor used to gather chunks after a FIM event (default 1024) [llamasettings.cpp:170]().
*   **ringUpdateMs**: Frequency of background context synchronization (default 1000ms) [llamasettings.cpp:176]().

Sources: [llamasettings.cpp:149-178](), [llamasettings.h:33-36]()

---

## Chat and Sampling Parameters

Chat settings define the behavior of the conversational LLM interface and the mathematical constraints on token generation.

### Endpoint and System Prompt
*   **chatEndpoint**: The URL for the chat completion API (e.g., `/v1/chat/completions`) [llamasettings.h:39]().
*   **systemMessage**: The default system prompt used to initialize new conversations [llamasettings.h:41]().
*   **showTokensPerSecond**: Toggles the display of generation speed in the chat UI [llamasettings.h:63]().

### Sampling Logic
The plugin supports a wide array of sampling parameters to fine-tune model creativity and coherence:

| Parameter | Aspect | Default | Purpose |
| :--- | :--- | :--- | :--- |
| `temperature` | `DoubleAspect` | `0.8` | Randomness of the output [llamasettings.h:44](). |
| `top_p` | `DoubleAspect` | `0.95` | Nucleus sampling threshold [llamasettings.h:48](). |
| `min_p` | `DoubleAspect` | `0.05` | Minimum probability relative to the most likely token [llamasettings.h:49](). |
| `dry_multiplier`| `DoubleAspect` | `0.8` | Penalty for repetitive semantic patterns (DRY) [llamasettings.h:57](). |
| `xtc_threshold` | `DoubleAspect` | `0.1` | Threshold for "Exclude Top Choices" sampling [llamasettings.h:51](). |
| `max_tokens` | `IntegerAspect` | `-1` | Hard limit on chat response length [llamasettings.h:61](). |

Sources: [llamasettings.h:38-63](), [llamasettings.cpp:180-240]()

---

## Tools Configuration

The `ToolsSettingsPage` manages the registration and activation of agentic tools (e.g., `readfile_tool`, `editfile_tool`).

### Tool Management Implementation
1.  **Discovery**: The `ToolsSettingsWidget` queries the `ToolFactory` for all registered creators [toolsettingswidget.cpp:54]().
2.  **Definition**: For each tool, the widget instantiates a temporary instance to retrieve its JSON schema via `toolDefinition()` [toolsettingswidget.cpp:56-57]().
3.  **Persistence**: Enabled tools are stored as a `QStringList` in the `enabledToolsList` aspect [toolsettingswidget.cpp:176]().

### Tool Settings UI Structure
The UI consists of a `QTreeView` for selection and a `QTextEdit` for viewing the raw JSON schema sent to the LLM.

```mermaid
classDiagram
    class ToolsSettingsWidget {
        -QTreeView* m_view
        -TreeModel* m_model
        -QTextEdit* m_detailEdit
        +apply()
        +cancel()
        -updateEnabledToolsFromModel()
    }
    class ToolItem {
        -QString m_name
        -Qt::CheckState m_checkState
        +data(column, role)
    }
    ToolsSettingsWidget *-- ToolItem : contains
    ToolItem --|> Utils::TreeItem
```
Sources: [toolsettingswidget.h:16-53](), [toolsettingswidget.cpp:17-48]()

---

# Page: Per-Project Settings and Tools Configuration

# Per-Project Settings and Tools Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamaicons.h](llamaicons.h)
- [llamalocatorfilter.cpp](llamalocatorfilter.cpp)
- [llamaprojectpanel.cpp](llamaprojectpanel.cpp)
- [llamaprojectpanel.h](llamaprojectpanel.h)
- [llamasettings.cpp](llamasettings.cpp)
- [llamasettings.h](llamasettings.h)
- [llamatr.h](llamatr.h)
- [tools/run_project_tool.cpp](tools/run_project_tool.cpp)
- [tools/run_project_tool.h](tools/run_project_tool.h)
- [toolsettingswidget.cpp](toolsettingswidget.cpp)
- [toolsettingswidget.h](toolsettingswidget.h)

</details>



This page details the configuration systems within the llama.qtcreator plugin that allow for granular control over LLM behavior. It covers the per-project override mechanism, the management of agentic tools, and the integration of the Locator filter for quick LLM prompting.

## LlamaProjectSettings: Per-Project Overrides

The plugin implements a hierarchical settings system where global defaults can be overridden at the project level. This is managed by the `LlamaProjectSettings` class and integrated into the Qt Creator Project Panel.

### Implementation and Logic
`LlamaProjectSettings` inherits from `Utils::AspectContainer` [llamasettings.h:71-72](). It tracks two primary states for a specific `ProjectExplorer::Project`:
1.  **`useGlobalSettings`**: A boolean flag determining if the project should ignore local overrides and follow the global plugin configuration [llamasettings.h:82]().
2.  **`enableLlamaCpp`**: A local toggle to enable or disable the plugin features specifically for the current project [llamasettings.h:81]().

The `LlamaCppProjectSettingsWidget` provides the UI in the project sidebar, allowing users to toggle between global and local configurations [llamaprojectpanel.cpp:17-25]().

### Per-Project Data Flow
The following diagram illustrates how the IDE determines if the plugin is active for a given file based on the project it belongs to.

**Plugin Enablement Resolution**
```mermaid
graph TD
    "ProjectManager" -- "get active project" --> P["ProjectExplorer::Project"]
    P -- "context" --> LPS["LlamaProjectSettings"]
    LPS -- "read" --> UGS{"useGlobalSettings?"}
    
    UGS -- "Yes" --> GS["LlamaSettings::enableLlamaCpp"]
    UGS -- "No" --> LPS_E["LlamaProjectSettings::enableLlamaCpp"]
    
    GS -- "Value" --> RESULT["Effective Enabled State"]
    LPS_E -- "Value" --> RESULT
```
**Sources:** [llamasettings.h:71-83](), [llamaprojectpanel.cpp:27-55]()

---

## Tools Configuration

The plugin supports agentic tools (e.g., `run_project`, `read_file`) that the LLM can invoke. These tools must be explicitly enabled by the user in the global settings.

### ToolsSettingsPage and Widget
The `ToolsSettingsPage` [llamasettings.cpp:18-25]() provides a dedicated section in the Qt Creator Options dialog. It hosts the `ToolsSettingsWidget`, which displays a list of available tools registered in the `ToolFactory` [toolsettingswidget.cpp:54-55]().

-   **Discovery**: The widget queries `ToolFactory::instance().creatorsList()` to populate the view [toolsettingswidget.cpp:54]().
-   **Schema Visualization**: Selecting a tool in the `QTreeView` updates a `QTextEdit` with the raw JSON definition of the tool, retrieved via `Tool::toolDefinition()` [toolsettingswidget.cpp:89-102]().
-   **Persistence**: Enabled tools are stored as a `QStringList` in the `enabledToolsList` aspect of the global `LlamaSettings` [llamasettings.h:65]().

### Data Structures for Tools
| Class | Role |
| :--- | :--- |
| `ToolsSettingsPage` | `IOptionsPage` implementation for the Qt Creator settings tree [llamasettings.cpp:18](). |
| `ToolsSettingsWidget` | The UI container managing the tool list and JSON preview [toolsettingswidget.h:16](). |
| `ToolItem` | A `TreeItem` subclass representing a single tool with a checkbox state [toolsettingswidget.h:36](). |

**Sources:** [llamasettings.cpp:18-25](), [toolsettingswidget.cpp:17-48](), [llamasettings.h:65-66]()

---

## Locator Filter Configuration

The `LocatorFilter` (invoked via the `ll` shortcut) allows users to send the current text selection to the LLM using predefined or custom prompts [llamalocatorfilter.cpp:58-64]().

### Predefined Prompts
The filter contains a set of hardcoded templates that automatically wrap the current editor selection in Markdown code blocks [llamalocatorfilter.cpp:43-50](). These include:
-   `Create a summary of {selection}`
-   `Explain the code in {selection}`
-   `Generate test cases for {selection}`

### Selection and Language Detection
When a prompt is accepted via `LocatorFilter::acceptPrompt`, the plugin performs the following steps:
1.  **Selection Capture**: Retrieves the current selection from `TextEditorWidget` [llamalocatorfilter.cpp:121-122]().
2.  **MIME Detection**: Identifies the language of the file to provide a hint to the LLM (e.g., mapping `text/x-cmake-project` to `cmake`) [llamalocatorfilter.cpp:124-133]().
3.  **Injection**: Replaces the `{selection}` placeholder in the prompt with a fenced Markdown block containing the code and language ID [llamalocatorfilter.cpp:135]().

### History and State Persistence
The locator maintains a history of custom prompts entered by the user, capped at 50 entries [llamalocatorfilter.cpp:52-53](). This state is persisted across IDE restarts via `saveState` and `restoreState`, which serialize the history into a `QJsonObject` [llamalocatorfilter.cpp:153-163]().

**Locator Prompt Lifecycle**
```mermaid
sequenceDiagram
    participant U as User (Locator 'll')
    participant LF as LocatorFilter
    participant TE as TextEditorWidget
    participant CM as ChatManager
    
    U->>LF: Selects Prompt (e.g., "Explain {selection}")
    LF->>TE: selectedText()
    LF->>TE: textDocument()->mimeType()
    LF->>LF: acceptPrompt() -> Format Markdown
    LF->>CM: createConversation()
    LF->>CM: sendMessage()
    LF->>LF: update history & saveState()
```
**Sources:** [llamalocatorfilter.cpp:116-151](), [llamalocatorfilter.cpp:153-163]()

---

## Configuration Classes Reference

### LlamaSettings (Global)
The singleton `LlamaSettings` object contains all global aspects. Key fields related to this section:
-   `enabledToolsList`: `Utils::StringListAspect` containing names of active tools [llamasettings.h:65]().
-   `toolsEnabled`: `Utils::BoolAspect` global toggle for the tool system [llamasettings.h:66]().

### LlamaProjectSettings (Per-Project)
-   `useGlobalSettings`: If true, `isEnabled()` returns the global `enableLlamaCpp` value [llamasettings.h:82]().
-   `enableLlamaCpp`: Local override for plugin functionality [llamasettings.h:81]().

**Sources:** [llamasettings.h:12-67](), [llamasettings.h:71-83]()

---

# Page: IDE Integration Points

# IDE Integration Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamachatmanager.h](llamachatmanager.h)
- [llamaconstants.h](llamaconstants.h)
- [llamaconversationsview.cpp](llamaconversationsview.cpp)
- [llamalocatorfilter.cpp](llamalocatorfilter.cpp)
- [llamaplugin.cpp](llamaplugin.cpp)
- [llamaplugin.h](llamaplugin.h)
- [tools/run_project_tool.cpp](tools/run_project_tool.cpp)
- [tools/run_project_tool.h](tools/run_project_tool.h)

</details>



The `llama.qtcreator` plugin integrates with the Qt Creator IDE by hooking into several core extensibility points. These integrations allow the plugin to surface LLM capabilities through standard UI paradigms such as the Tools menu, the Locator (Quick Open), sidebar navigation panels, and the status bar.

## UI Integration Overview

The plugin's primary entry point is the `LlamaPlugin` class, which orchestrates the registration of actions, menus, and views during the IDE's initialization phase [llamaplugin.cpp:97-178]().

### Menu Actions and Commands
The plugin registers a dedicated "llama.cpp" menu under the standard "Tools" menu [llamaplugin.cpp:112-116](). Key actions include:
*   **New Conversation**: Opens a new chat editor [llamaplugin.cpp:118-127]().
*   **Request Suggestion**: Manually triggers a FIM (Fill-In-the-Middle) completion at the cursor (Default: `Ctrl+G`) [llamaplugin.cpp:129-141]().
*   **Toggle Auto FIM**: Enables or disables the real-time completion engine (Default: `Ctrl+Shift+G`) [llamaplugin.cpp:153-170]().

### Status Bar and Indicators
The plugin utilizes `Core::StatusBarManager` to provide visual feedback on LLM activity, such as generation status or server connectivity [llamaplugin.cpp:8]().

### Component Relationship
The following diagram illustrates how the code entities within the plugin map to the Qt Creator UI components.

**UI to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Qt Creator UI Space"
        M["Tools Menu"]
        L["Locator (ll)"]
        S["Sidebar Panel"]
        E["Editor Area"]
    end

    subgraph "Llama Plugin Code Space"
        LP["LlamaPlugin"]
        LF["LlamaLocatorFilter"]
        CV["ConversationsView"]
        CE["ChatEditor"]
    end

    M -->|Registers Actions| LP
    L -->|Implements| LF
    S -->|Provides Widget| CV
    E -->|Custom Editor Type| CE
    
    LP -.->|Creates| CE
    LF -.->|Triggers| LP
    CV -.->|Opens| CE
```
**Sources:** [llamaplugin.cpp:112-141](), [llamalocatorfilter.cpp:56-67](), [llamaconversationsview.cpp:103-149]().

## Locator Filter (Shortcut 'll')

The `LlamaLocatorFilter` provides a quick-access interface for sending code snippets to the LLM. By typing the shortcut `ll` followed by a prompt, users can transform the current editor selection.

*   **Predefined Templates**: Includes common tasks like "Explain the code", "Create a summary", and "Generate test cases" [llamalocatorfilter.cpp:43-50]().
*   **Context Injection**: Automatically replaces the `{selection}` placeholder in prompts with the current editor's selected text, wrapped in Markdown code blocks [llamalocatorfilter.cpp:121-135]().
*   **Language Detection**: Detects the programming language of the selection using MIME types to provide context to the LLM [llamalocatorfilter.cpp:124-133]().

For details, see [Locator Filter](#7.1).

**Sources:** [llamalocatorfilter.cpp:28-54](), [llamalocatorfilter.cpp:116-151]().

## Project Panel and Conversations Navigation

The plugin integrates into the Qt Creator sidebar to provide management for ongoing LLM interactions.

*   **Conversations View**: A navigation widget registered via `INavigationWidgetFactory` [llamaconversationsview.cpp:90-101](). It displays a searchable list of all stored chat sessions [llamaconversationsview.cpp:139-149]().
*   **Project Settings**: The plugin adds a "LlamaCpp" category to the Project settings, allowing per-project overrides for LLM behavior [llamaconstants.h:5-7]().
*   **Persistence**: Double-clicking a conversation in the sidebar opens the `ChatEditor` (Viewer ID: `LlamaCpp.ChatViewer`) and restores the message history from the SQLite backend [llamaconversationsview.cpp:153-168]().

For details, see [Project Panel and Conversations Navigation](#7.2).

**Sources:** [llamaconversationsview.cpp:59-88](), [llamaconstants.h:20-25]().

## System Integration Diagram

This diagram shows how high-level IDE requests flow through the integration points into the core logic.

**Request Flow through Integration Points**
```mermaid
sequenceDiagram
    participant UI as Qt Creator UI
    participant LF as LlamaLocatorFilter
    participant CM as ChatManager
    participant CE as ChatEditor
    participant S as Storage

    UI->>LF: User types 'll explain {selection}'
    LF->>CM: createConversation()
    CM->>S: INSERT INTO conversations
    LF->>CM: sendMessage(message + selection)
    CM->>UI: openEditorWithContents(LLAMACPP_VIEWER_ID)
    UI->>CE: Initialize View
    CM-->>CE: Stream LLM response
```
**Sources:** [llamalocatorfilter.cpp:137-143](), [llamachatmanager.h:34-57](), [llamaconversationsview.cpp:188-194]().

---

# Page: Locator Filter

# Locator Filter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamalocatorfilter.cpp](llamalocatorfilter.cpp)
- [llamalocatorfilter.h](llamalocatorfilter.h)
- [tools/run_project_tool.cpp](tools/run_project_tool.cpp)
- [tools/run_project_tool.h](tools/run_project_tool.h)

</details>



The `LlamaLocatorFilter` provides a quick-access interface for interacting with the LLM using the Qt Creator Locator (shortcut `Ctrl+K` or the plugin-specific `ll`). It allows users to execute predefined prompt templates, such as code explanations or unit test generation, against the currently selected text in the editor.

## Overview and Registration

The filter is implemented in the `LocatorFilter` class, which inherits from `Core::ILocatorFilter` [llamalocatorfilter.cpp:28-29](). It is registered with the ID `Constants::LLAMACPP_LOCATOR_ID` and defaults to the shortcut prefix `ll` [llamalocatorfilter.cpp:58-64]().

### Predefined Templates
The plugin provides several built-in prompt templates that automatically inject the current editor selection [llamalocatorfilter.cpp:43-50]():
*   **Summary**: "Create a summary of {selection}"
*   **Commit Message**: "Create a commit message for {selection}"
*   **Explain**: "Explain the code in {selection}"
*   **Fix**: "Do spell checking and fix any typos in {selection}"
*   **Tests**: "Generate test cases for {selection}. Output only code. No explanations"
*   **Translation**: "Update translation in {selection}. Provide the full translation file as output"

**Sources:** [llamalocatorfilter.cpp:28-67]()

## Data Flow: From Locator to Chat

When a user selects an entry or types a custom prompt in the Locator, the `acceptPrompt` function handles the transition from the Locator UI to the Chat interface.

### Context Injection and Language Detection
The filter automatically wraps the selected text in Markdown code blocks. It attempts to detect the programming language to provide better context to the LLM [llamalocatorfilter.cpp:116-133]():
1.  It retrieves the current selection from `TextEditorWidget::currentTextEditorWidget()` [llamalocatorfilter.cpp:121-122]().
2.  It identifies the language suffix via `mimeType.preferredSuffix()` [llamalocatorfilter.cpp:125]().
3.  It contains manual overrides for specific IDE contexts, such as mapping `text/x-cmake-project` to `cmake` or detecting the `Git::Constants::GIT_LOG_EDITOR_ID` to set the language to `diff` [llamalocatorfilter.cpp:128-132]().

### Conversation Creation
Once the prompt is prepared by replacing the `{selection}` placeholder [llamalocatorfilter.cpp:135](), the filter:
1.  Creates a new `Conversation` via `ChatManager::createConversation()` [llamalocatorfilter.cpp:137]().
2.  Dispatches the message using `ChatManager::sendMessage()` [llamalocatorfilter.cpp:138]().
3.  Opens the `ChatEditor` (view ID `Constants::LLAMACPP_VIEWER_ID`) to display the results [llamalocatorfilter.cpp:140-143]().

### Diagram: Locator Request Lifecycle
This diagram shows how the `LocatorFilter` bridges the "Natural Language Space" (user input) with the "Code Entity Space" (Editor and Chat Manager).

```mermaid
sequenceDiagram
    participant U as User (Locator UI)
    participant LF as LlamaCpp::LocatorFilter
    participant TEW as TextEditor::TextEditorWidget
    participant CM as LlamaCpp::ChatManager
    participant EM as Core::EditorManager

    U->>LF: Selects prompt / Press Enter
    LF->>TEW: selectedText()
    LF->>TEW: textDocument()->mimeType()
    LF->>LF: languageDetection(mimeType)
    LF->>LF: message.replace("{selection}", text)
    LF->>CM: createConversation(prompt)
    LF->>CM: sendMessage(convId, nodeId, message)
    LF->>EM: openEditorWithContents(LLAMACPP_VIEWER_ID)
```
**Sources:** [llamalocatorfilter.cpp:116-151]()

## History and Persistence

The `LocatorFilter` maintains a history of custom prompts entered by the user, separate from the predefined templates.

*   **Capacity**: The filter stores up to 50 entries [llamalocatorfilter.cpp:53]().
*   **Deduplication**: If a prompt is reused, it is moved to the top of the history list [llamalocatorfilter.cpp:146-148]().
*   **Persistence**: History is serialized to and from JSON via `saveState` and `restoreState`, allowing prompts to persist across Qt Creator sessions [llamalocatorfilter.cpp:153-163]().

### Diagram: State Management
This diagram illustrates how the `LocatorFilter` manages its internal prompt list and interacts with the Qt Creator settings system.

```mermaid
graph TD
    subgraph "LlamaCpp::LocatorFilter"
        M_PRE [m_predefined]
        M_HIST [m_history]
        ACC [acceptPrompt]
    end

    subgraph "Persistence"
        JSON [QJsonObject]
    end

    M_PRE -->|matchers| UI[Locator UI List]
    M_HIST -->|matchers| UI
    UI -->|accepts| ACC
    ACC -->|if custom| M_HIST
    
    M_HIST -->|saveState| JSON
    JSON -->|restoreState| M_HIST
```
**Sources:** [llamalocatorfilter.cpp:43-54](), [llamalocatorfilter.cpp:69-114](), [llamalocatorfilter.cpp:153-163]()

## Technical Implementation Details

| Component | Responsibility |
| :--- | :--- |
| `matchers()` | Generates the list of `LocatorFilterEntry` items by combining predefined prompts, history, and the current user input [llamalocatorfilter.cpp:69-114](). |
| `MatchLevel` | Ranks results (Best, Better, Good) based on whether the input matches the start of the prompt or a substring [llamalocatorfilter.cpp:80-99](). |
| `acceptPrompt()` | The core logic for extracting editor text, detecting language, and triggering the `ChatManager` [llamalocatorfilter.cpp:116-151](). |
| `setupLocatorFilter()` | A helper function to instantiate the static filter instance [llamalocatorfilter.cpp:165-168](). |

**Sources:** [llamalocatorfilter.cpp:69-168]()

---

# Page: Project Panel and Conversations Navigation

# Project Panel and Conversations Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamachatmanager.h](llamachatmanager.h)
- [llamaconversationsmodel.cpp](llamaconversationsmodel.cpp)
- [llamaconversationsview.cpp](llamaconversationsview.cpp)
- [llamaicons.h](llamaicons.h)
- [llamaprojectpanel.cpp](llamaprojectpanel.cpp)
- [llamaprojectpanel.h](llamaprojectpanel.h)
- [llamatr.h](llamatr.h)

</details>



This page covers the integration of llama.qtcreator into the Qt Creator sidebar and project settings. It details the `LlamaProjectPanel` for per-project configuration and the `ConversationsView` for managing LLM chat sessions.

## Conversations Navigation Pane

The plugin integrates a dedicated navigation widget into the Qt Creator sidebar (typically the left or right panel). This is implemented via the `ConversationsViewFactory`, which inherits from `Core::INavigationWidgetFactory` [llamaconversationsview.cpp:90-91]().

### ConversationsView Architecture

The sidebar UI is managed by the `ConversationsView` class [llamaconversationsview.cpp:59-60](). It utilizes a model-view-proxy architecture to display and filter historical chats stored in the local SQLite database.

| Component | Class / Symbol | Responsibility |
| :--- | :--- | :--- |
| **View** | `Utils::NavigationTreeView` | The tree-like list UI that displays conversations [llamaconversationsview.cpp:106](). |
| **Model** | `ConversationsModel` | Provides data from `ChatManager` to the view [llamaconversationsview.cpp:107](). |
| **Proxy** | `ConversationsFilterModel` | Implements regex-based filtering for the search bar [llamaconversationsview.cpp:37-42](). |
| **Factory** | `ConversationsViewFactory` | Registers the widget with Qt Creator's `INavigationWidgetFactory` system [llamaconversationsview.cpp:90](). |

### User Actions and Data Flow

The navigation pane provides several lifecycle actions for conversations:
*   **New Conversation**: Triggered by the `m_addAction` [llamaconversationsview.cpp:112](). It calls `ChatManager::createConversation` and opens a new `ChatEditor` [llamaconversationsview.cpp:186-194]().
*   **Rename**: Handled via `ConversationsModel::setData` when the `Qt::EditRole` is invoked on the name column [llamaconversationsmodel.cpp:53-62]().
*   **Open Chat**: Double-clicking an entry in the tree triggers `Core::EditorManager::openEditorWithContents` using the `Constants::LLAMACPP_VIEWER_ID` [llamaconversationsview.cpp:163-167]().
*   **Refresh**: The view listens to signals from `ChatManager` (e.g., `conversationCreated`, `conversationDeleted`) to stay synchronized [llamaconversationsview.cpp:118-129]().

### Sidebar Integration Diagram

This diagram illustrates how the Navigation Pane interacts with the core Chat Management systems.

**Sidebar to Chat Engine Navigation**
```mermaid
graph TD
    subgraph "Navigation Pane (UI)"
        CV["ConversationsView"]
        CFM["ConversationsFilterModel"]
        FLE["FancyLineEdit (Search)"]
    end

    subgraph "Data Management"
        CM["ChatManager (Singleton)"]
        CMOD["ConversationsModel"]
    end

    subgraph "Editor Space"
        CE["ChatEditor (LLAMACPP_VIEWER_ID)"]
    end

    FLE -- "setFilterRegularExpression" --> CFM
    CFM -- "mapToSource" --> CMOD
    CMOD -- "allConversations()" --> CM
    CV -- "doubleClicked" --> CE
    CM -- "conversationCreated()" --> CV
```
Sources: [llamaconversationsview.cpp:134-144](), [llamaconversationsview.cpp:153-168](), [llamaconversationsview.cpp:118-121](), [llamaconversationsmodel.cpp:1-10]()

## Project Settings Integration

The `LlamaProjectPanel` allows users to enable or disable the plugin on a per-project basis, or defer to global settings.

### LlamaCppProjectPanelFactory

The panel is registered via `LlamaCppProjectPanelFactory`, which inherits from `ProjectExplorer::ProjectPanelFactory` [llamaprojectpanel.cpp:57-58](). It is initialized during plugin setup via `setupLlamaCppProjectPanel()` [llamaprojectpanel.cpp:68-71]().

### Project Settings Logic

The widget created by `createLlamaCppProjectPanel` manages the relationship between global and local configurations:
1.  **Global Override**: A checkbox allows the project to follow the global settings defined in the main Options dialog [llamaprojectpanel.cpp:23]().
2.  **State Management**: If "Use Global Settings" is checked, the per-project `enableLlamaCpp` toggle is disabled [llamaprojectpanel.cpp:41-46]().
3.  **Persistence**: The `LlamaProjectSettings` object handles the actual storage of these preferences within the project's `.user` file [llamaprojectpanel.cpp:32-33]().

### Project Panel Entity Mapping

**Project Settings System Map**
```mermaid
graph LR
    subgraph "Qt Creator Project Explorer"
        PPF["ProjectPanelFactory"]
        PSV["ProjectSettingsWidget"]
    end

    subgraph "Llama Plugin Integration"
        LPPF["LlamaCppProjectPanelFactory"]
        LPSW["LlamaCppProjectSettingsWidget"]
        LPS["LlamaProjectSettings"]
    end

    LPPF -- "inherits" --> PPF
    LPSW -- "inherits" --> PSV
    LPPF -- "creates" --> LPSW
    LPSW -- "manages" --> LPS
    LPS -- "targets" --> Project["ProjectExplorer::Project"]
```
Sources: [llamaprojectpanel.cpp:57-66](), [llamaprojectpanel.cpp:17-25](), [llamaprojectpanel.cpp:27-33]()

## Key Implementation Details

### Context Menu Actions
The `ConversationsView` implements a custom context menu [llamaconversationsview.cpp:73]() providing the following functions:
*   **Summarize**: Uses the LLM to generate a title for the conversation based on content [llamaconversationsview.cpp:79]().
*   **Export**: Saves the conversation history as a Markdown file using `QFileDialog` [llamaconversationsview.cpp:80]().
*   **Delete**: Removes the conversation from the `ChatManager` and underlying storage [llamaconversationsview.cpp:77]().

### Model Data Roles
The `ConversationsModel` defines specific roles for accessing conversation metadata beyond simple display text:
*   `TimestampRole`: Returns the `lastModified` epoch value for sorting [llamaconversationsmodel.cpp:41-43]().
*   `ConversationIdRole`: Returns the unique UUID string used to identify the session in the `ChatManager` [llamaconversationsmodel.cpp:44-45]().

Sources: [llamaconversationsview.cpp:1-100](), [llamaconversationsmodel.cpp:33-51](), [llamaprojectpanel.cpp:1-74]()

---

# Page: Data Models and Types

# Data Models and Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamachatmanager.h](llamachatmanager.h)
- [llamaconversationsview.cpp](llamaconversationsview.cpp)
- [llamastorage.cpp](llamastorage.cpp)
- [llamastorage.h](llamastorage.h)
- [llamathinkingsectionparser.cpp](llamathinkingsectionparser.cpp)
- [llamathinkingsectionparser.h](llamathinkingsectionparser.h)
- [llamatypes.h](llamatypes.h)

</details>



This page serves as a technical reference for the core data structures and models used within the `llama.qtcreator` plugin. These types facilitate communication between the UI, the SQLite storage layer, and the `llama.cpp` server.

## Overview of Core Types

The plugin relies on a set of C++ structures defined primarily in `llamatypes.h` to represent chat entities and server state.

### Messaging and Conversation Entities
*   **`Message`**: Represents a single turn in a conversation (user, assistant, tool, or system) [llamatypes.h:58-74]().
*   **`Conversation`**: Metadata for a chat session, including its unique ID and the current active branch pointer [llamatypes.h:113-119]().
*   **`ViewingChat`**: A convenience container pairing a `Conversation` with its filtered list of `Message` objects for UI display [llamatypes.h:121-125]().

### Server and Performance Metadata
*   **`LlamaCppServerProps`**: Contains hardware and model capabilities retrieved from the server, such as context size and multi-modal support (vision/audio) [llamatypes.h:127-138]().
*   **`TimingReport`**: Detailed performance metrics (tokens per second, prompt processing time) returned by the LLM [llamatypes.h:12-18]().
*   **`PromptProgress`**: Real-time status of the prompt ingestion, including cache hits and processed token counts [llamatypes.h:20-26]().

### System Entity Mapping
The following diagram bridges the conceptual "Chat Space" to the specific "Code Entities" that implement them.

**Diagram: Chat Concept to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Chat Session"]
        B["Chat History"]
        C["Attachments"]
        D["AI Performance"]
    end

    subgraph "Code Entity Space"
        A --> E["LlamaCpp::Conversation"]
        B --> F["LlamaCpp::Message"]
        C --> G["LlamaCpp::MessageExtra"]
        D --> H["LlamaCpp::TimingReport"]
        
        E -- "tracks" --> I["currNode (leafId)"]
        F -- "stored in" --> J["llamacpp.db (SQLite)"]
        G -- "serialized to" --> K["normalizeMsgsForAPI()"]
    end
```
**Sources:** [llamatypes.h:58-138](), [llamachatmanager.h:99-99](), [llamastorage.cpp:84-106]()

---

## Conversation Tree Model

The plugin uses a node-based branching structure for conversations. Instead of a flat list, messages are stored as nodes in a tree where each `Message` contains a `parent` ID and a list of `children` IDs [llamatypes.h:71-72](). This allows users to "branch" a conversation by editing an earlier message, creating a new path without deleting the original history.

The `Conversation` struct maintains a `currNode` field [llamatypes.h:117](), which points to the "leaf" of the currently active branch. When the UI renders a chat, `ChatManager` uses the `filterByLeafNodeId` algorithm to traverse the tree from that leaf back to the root, reconstructing the linear history for that specific branch [llamachatmanager.h:30-32]().

For details on tree traversal and sibling navigation, see **[Conversation Tree Model (#8.1)]()**.

**Sources:** [llamatypes.h:28-56](), [llamastorage.h:27-29]()

---

## Message Extras and Attachments

The `Message` struct includes a `QList<QVariantMap> extra` field [llamatypes.h:68](). This is a flexible variant system used to store multi-modal data and external context without bloating the primary `content` string.

### Supported Extra Types
| Type | Purpose | Key Fields |
| :--- | :--- | :--- |
| `textFile` | Raw text from attached project files | `name`, `content` |
| `imageFile` | Base64 encoded images for vision models | `name`, `base64Url` |
| `audioFile` | Base64 encoded audio for transcription/speech | `name`, `base64Data`, `mimeType` |
| `context` | External metadata (e.g., compiler errors) | `name`, `content` |

These extras are serialized into JSON for storage in the `messages` table [llamastorage.cpp:18-24]() and are transformed into the appropriate API payload format (e.g., `image_url` objects) by `ChatManager::normalizeMsgsForAPI` [llamachatmanager.h:99-99]().

For details on multi-modal handling, see **[Message Extras and Multi-modal Attachments (#8.2)]()**.

**Sources:** [llamatypes.h:76-103](), [llamastorage.cpp:26-37]()

---

## Thinking Section Parser

To support models that output internal reasoning (like DeepSeek-R1 or OpenAI o1), the plugin includes a `ThinkingSectionParser`. This utility identifies `` tokens within a message's stream [llamathinkingsectionparser.h:12-13]().

The parser extracts this content and wraps it in a collapsible HTML `<details>` block for the UI [llamathinkingsectionparser.cpp:58-60]().

**Diagram: Streaming Thought Processing**
```mermaid
graph LR
    subgraph "Stream Processing"
        direction LR
        A["Raw SSE Chunk"] --> B["ChatManager"]
        B --> C["ThinkingSectionParser::hasThinkingSection"]
        C -- "True" --> D["formatThinkingHtml"]
        D --> E["MarkdownLabel (UI)"]
    end
    
    subgraph "States"
        D -- "In Progress" --> F["'Thinking' + Spinner"]
        D -- "Completed" --> G["'Thought Process' + Icon"]
    end
```
**Sources:** [llamathinkingsectionparser.cpp:19-60](), [llamathinkingsectionparser.h:16-21]()

---

## Data Persistence (SQLite)

The `Storage` class handles the mapping between C++ structures and the `llamacpp.db` SQLite database [llamastorage.cpp:84-87]().

### Table Schema Overview
*   **`conversations`**: `id` (PK), `lastModified`, `currNode`, `name` [llamastorage.cpp:93-94]().
*   **`messages`**: `id` (PK), `convId` (FK), `type`, `timestamp`, `role`, `content`, `timings` (JSON), `extra` (JSON), `parent`, `children` (JSON) [llamastorage.cpp:97-106]().

The `Storage` singleton provides CRUD operations, including `deleteMessageBranch`, which recursively removes a node and all its descendants to maintain database integrity [llamastorage.h:32-32]().

**Sources:** [llamastorage.cpp:73-112](), [llamastorage.h:12-44]()

---

# Page: Conversation Tree Model

# Conversation Tree Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamaconversationsmodel.cpp](llamaconversationsmodel.cpp)
- [llamastorage.cpp](llamastorage.cpp)
- [llamastorage.h](llamastorage.h)
- [llamathinkingsectionparser.cpp](llamathinkingsectionparser.cpp)
- [llamathinkingsectionparser.h](llamathinkingsectionparser.h)
- [llamatypes.h](llamatypes.h)

</details>



The **Conversation Tree Model** is a node-based data structure used to manage chat history, supporting non-linear "branching" conversations. This architecture allows users to edit previous messages, creating new alternative paths while preserving the original dialogue history.

## Tree Structure and Node Relationships

Conversations are represented as a directed acyclic graph (DAG) of `Message` nodes. Every conversation begins with a hidden **root** message that acts as the anchor for the entire tree.

### Key Data Entities

| Entity | Code Symbol | Description |
| :--- | :--- | :--- |
| **Conversation** | `LlamaCpp::Conversation` | Contains metadata like `id`, `name`, and `currNode` (the active leaf). |
| **Message** | `LlamaCpp::Message` | A single node containing `role`, `content`, and tree pointers (`parent`, `children`). |
| **Viewing Chat** | `LlamaCpp::ViewingChat` | A container used to pass a specific branch (flattened list) to the UI. |

### Node Linkage
Each `Message` maintains a reference to its parent and a list of its children:
*   **Parent**: A `qint64` ID pointing to the message immediately preceding it [llamatypes.h:71-71]().
*   **Children**: A `QList<qint64>` containing IDs of all messages that branch off from this node [llamatypes.h:72-72]().
*   **Root Node**: A special message with `type = "root"` and `role = "system"`. It has a parent ID of `-1` [llamastorage.cpp:173-179]().

### Visualizing Code Entities to Logical Structure

The following diagram maps the `Storage` and `Message` entities to the logical branching structure.

**Conversation Branching Logic**
```mermaid
graph TD
    subgraph "Code Entity Space (LlamaCpp::Message)"
        Root["Root Node (id: 101, parent: -1)"]
        M1["Message 1 (id: 102, parent: 101)"]
        M2["Message 2 (id: 103, parent: 102)"]
        M3["Message 3 (id: 104, parent: 103)"]
        M4["Message 4 (id: 105, parent: 102)"]
    end

    Root --> M1
    M1 --> M2
    M2 --> M3
    M1 --> M4

    subgraph "Active Branch Tracking"
        C["LlamaCpp::Conversation"]
        C -- "currNode: 104" --> M3
        C -- "currNode: 105" --> M4
    end

    style Root stroke-dasharray: 5 5
```
Sources: [llamatypes.h:38-56](), [llamatypes.h:58-74](), [llamatypes.h:113-119]()

## Active Branch Management

The `Conversation` struct uses the `currNode` field to track which "leaf" node is currently active [llamatypes.h:117-117](). A "leaf" is any node that the user is currently viewing or where the LLM is currently appending text.

### Leaf Node Traversal (`filterByLeafNodeId`)
When the UI needs to display a conversation, it does not show the entire tree. Instead, it requests a specific branch. The `Storage::filterByLeafNodeId` algorithm performs a reverse traversal from a given leaf ID back to the root [llamastorage.h:27-29]().

1.  Start at the `leafNodeId`.
2.  Follow the `parent` pointer of the current message.
3.  Collect all messages in a list.
4.  Reverse the list to provide a chronological sequence (Root -> ... -> Leaf).

### Sibling Navigation
When a message has multiple entries in its `children` list, those children are considered **siblings** [llamatypes.h:45-51](). In the UI, this is typically represented by "1/2" or "2/2" pagination arrows, allowing the user to swap the `currNode` of the conversation to a different branch.

## Persistence and Data Flow

The conversation tree is persisted in a SQLite database (`llamacpp.db`) managed by the `Storage` singleton [llamastorage.cpp:73-90]().

### Database Schema
The structure is maintained via two primary tables [llamastorage.cpp:93-106]():
*   **conversations**: Stores `id`, `name`, and the current active leaf (`currNode`).
*   **messages**: Stores the content, `parent` ID, and a serialized JSON array of `children` IDs.

**Storage Data Flow**
```mermaid
sequenceDiagram
    participant UI as ChatEditor
    participant CM as ChatManager
    participant S as Storage (SQLite)

    UI->>CM: Edit Message (msgId)
    CM->>S: createConversation / appendMsg
    Note over S: Creates new Message node<br/>with parent = msgId
    S->>S: Update parent's 'children' list
    S->>S: Update conversation 'currNode'
    S-->>UI: signal: messageAppended
    UI->>S: filterByLeafNodeId(newLeafId)
    S-->>UI: Returns flattened branch
```
Sources: [llamastorage.cpp:153-203](), [llamastorage.h:26-32]()

## Implementation Details

### Creating a New Conversation
When `Storage::createConversation` is called, it performs three atomic steps:
1.  Inserts a new entry into the `conversations` table [llamastorage.cpp:158-166]().
2.  Creates a "root" message node with `role: "system"` [llamastorage.cpp:169-182]().
3.  Sets the conversation's `currNode` to this new root ID [llamastorage.cpp:188-192]().

### Branch Deletion
Deleting a branch via `Storage::deleteMessageBranch` is a recursive operation. Deleting a node will trigger the removal of all its descendant nodes in the tree to maintain referential integrity [llamastorage.h:32-32]().

### Message Content and Extras
While the tree structure handles the "where" of a message, the content is stored in the `content` field. Metadata like tool outputs, file attachments, or images are stored in the `extra` field, which is a serialized JSON array of `MessageExtra` variants [llamatypes.h:68-68](), [llamastorage.cpp:18-24]().

Sources: [llamatypes.h:58-74](), [llamastorage.cpp:91-112](), [llamastorage.cpp:153-203](), [llamastorage.h:12-44]()

---

# Page: Message Extras and Multi-modal Attachments

# Message Extras and Multi-modal Attachments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamachatinput.cpp](llamachatinput.cpp)
- [llamachatinput.h](llamachatinput.h)
- [llamachatmanager.cpp](llamachatmanager.cpp)
- [llamathinkingsectionparser.cpp](llamathinkingsectionparser.cpp)
- [llamathinkingsectionparser.h](llamathinkingsectionparser.h)
- [llamatypes.h](llamatypes.h)

</details>



This page documents the `MessageExtra` system, which allows the LLM chat interface to handle rich data beyond simple text. This includes raw source code files, images, audio, and external context, as well as the logic for serializing these structures into multi-modal payloads for the llama.cpp server.

## Overview of Message Extras

The `Message` struct contains a field `extra`, which is a `QList<QVariantMap>` [llamatypes.h:68-68](). Each entry in this list represents an attachment or metadata associated with the message. These are categorized into four primary types defined as structs in the codebase:

| Type | Struct | Purpose |
| :--- | :--- | :--- |
| `textFile` | `MessageExtraTextFile` | Raw text content of a file (e.g., source code). [llamatypes.h:76-81]() |
| `imageFile` | `MessageExtraImageFile` | Visual data encoded as a Base64 URL. [llamatypes.h:83-88]() |
| `audioFile` | `MessageExtraAudioFile` | Sound data with Base64 encoding and specific MIME type. [llamatypes.h:90-96]() |
| `context` | `MessageExtraContext` | External information or metadata injected into the prompt. [llamatypes.h:98-103]() |

### Data Flow: Attachment to Payload
The following diagram illustrates how a file dropped into the UI becomes part of an API request.

**Multi-modal Data Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        A["ChatInput Drop Event"] -- "Local Path" --> B["addFilesFromLocalPaths"]
        B -- "Read & Base64" --> C["m_attachedFiles (QList)"]
    end

    subgraph "Code Entity Space (Data Models)"
        C -- "onSendClicked" --> D["getExtraFromAttachedFiles"]
        D -- "QVariantMap" --> E["Message::extra"]
        E -- "Storage::appendMessage" --> F[("SQLite DB")]
    end

    subgraph "API Serialization"
        E -- "ChatManager::sendMessage" --> G["normalizeMsgsForAPI"]
        G -- "Multi-modal Part" --> H["APIMessage::content"]
        H -- "JSON Payload" --> I["/v1/chat/completions"]
    end
```
**Sources:** [llamachatinput.cpp:405-415](), [llamachatinput.cpp:241-260](), [llamatypes.h:58-74](), [llamachatmanager.cpp:177-181]()

---

## Attachment Lifecycle in ChatInput

The `ChatInput` class manages the acquisition and categorization of multi-modal attachments. 

### 1. File Identification
When files are added via drag-and-drop or the file dialog, the system determines their type based on file extensions:
- **Images:** `.png`, `.jpg`, `.jpeg`, `.webp`, `.svg` [llamachatinput.cpp:27-31]()
- **Audio:** `.wav`, `.mp3` [llamachatinput.cpp:33-37]()
- **Text:** All other extensions are treated as text files [llamachatinput.cpp:430-435]()

### 2. Processing and Encoding
Attachments are stored internally in `m_attachedFiles` as pairs of filenames and raw byte arrays [llamachatinput.h:53-53](). 
- For images and audio, the data is converted to Base64 strings [llamachatinput.cpp:250-258]().
- For text files, the raw content is read and stored as a UTF-8 string [llamachatinput.cpp:433-435]().

### 3. Serialization to MessageExtra
The function `getExtraFromAttachedFiles` iterates through the internal list and creates `QVariantMap` objects compatible with the `MessageExtra` structs [llamachatinput.cpp:241-261]().

**Sources:** [llamachatinput.cpp:27-54](), [llamachatinput.cpp:241-261](), [llamachatinput.cpp:420-440]()

---

## API Payload Construction

The `ChatManager` is responsible for transforming the `Message` tree and its `extra` attachments into a format the llama.cpp server understands. This is handled by `normalizeMsgsForAPI`.

### Multi-modal Payload Structure
If a message contains extras (specifically images or audio), the API payload switches from a simple `content: "text"` string to an array of parts [llamatypes.h:105-111]().

| Attachment Type | API Part Type | JSON Key |
| :--- | :--- | :--- |
| `imageFile` | `image_url` | `url: "data:<mime>;base64,..."` |
| `audioFile` | `input_audio` | `data: "<base64>", format: "<ext>"` |
| `textFile` | `text` | Injected into text content as Markdown block |

### Normalization Logic
1. **Text Injection:** For `textFile` and `context` types, the content is appended to the main message text, usually wrapped in triple backticks with the filename as a header [llamachatmanager.cpp:295-305]().
2. **Vision/Audio Support:** The `ChatManager` checks `m_serverProps.modalities` to ensure the server supports vision or audio before including those parts in the payload [llamachatmanager.cpp:150-153]().
3. **Branching Context:** Only messages belonging to the current leaf node's ancestry are included in the payload, ensuring the LLM only sees the active conversation branch [llamachatmanager.cpp:170-175]().

**Payload Mapping Diagram**
```mermaid
classDiagram
    class Message {
        +QString content
        +QList<QVariantMap> extra
    }
    class APIMessage {
        +QString role
        +QVariant content
    }
    class APIMessageContentPart {
        +QString type
        +QString text
        +QJsonObject image_url
        +QJsonObject input_audio
    }

    Message --|> APIMessage : "normalizeMsgsForAPI()"
    APIMessage "1" *-- "many" APIMessageContentPart : "if multi-modal"
```
**Sources:** [llamachatmanager.cpp:280-320](), [llamatypes.h:105-112](), [llamachatmanager.cpp:145-155]()

---

## Special Content Handling: Thinking Sections

While not an "attachment" in the traditional sense, the plugin handles a special type of content extra: the `` tokens [llamathinkingsectionparser.cpp:21-22]().
- **UI Rendering:** Converts the thinking content into an HTML `<details>` block with a "Thought Process" label [llamathinkingsectionparser.cpp:58-60]().
- **Streaming Support:** If a message is still generating and the end token is missing, it renders the section with a "Thinking" label and an animated spinner [llamathinkingsectionparser.cpp:54-56]().

**Sources:** [llamathinkingsectionparser.cpp:19-35](), [llamathinkingsectionparser.cpp:45-60](), [llamathinkingsectionparser.cpp:62-110]()

---

# Page: Build, CI/CD, and Testing

# Build, CI/CD, and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_cmake.yml](.github/workflows/build_cmake.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/llamatools_test.cpp](tests/llamatools_test.cpp)
- [tools/askuser_tool.h](tools/askuser_tool.h)
- [tools/editfile_tool.h](tools/editfile_tool.h)
- [tools/listdir_tool.h](tools/listdir_tool.h)
- [translations/CMakeLists.txt](translations/CMakeLists.txt)
- [translations/llamacpp_en.ts](translations/llamacpp_en.ts)

</details>



This section provides a high-level overview of the infrastructure supporting the `llama.qtcreator` plugin. It covers the CMake-based build system, the automated GitHub Actions pipeline for multi-platform distribution, and the test suite used to verify LLM-driven file operations.

## Build System Overview

The plugin uses **CMake** (minimum version 3.20) as its primary build system [CMakeLists.txt:1](). It is designed to be built against the Qt Creator plugin API and requires **C++20** [CMakeLists.txt:8-9](). 

The build is structured around a main plugin target, `LlamaCpp`, and two internal static libraries:
*   `md4c`: A C-based Markdown parser used for rendering LLM responses [CMakeLists.txt:32-38]().
*   `LlamaSpinner`: A specialized Qt static plugin providing the animated loading indicator [CMakeLists.txt:40-46]().

The system integrates with `Qt6` (Widgets, Sql, Test, Linguist) and `QtCreator` (Core, TextEditor, ProjectExplorer) components [CMakeLists.txt:12-13]().

### Build Configuration Logic
The following diagram illustrates the relationship between the CMake targets and the external dependencies:

**Build Target Hierarchy**
```mermaid
graph TD
    subgraph ["External Dependencies"]
        Qt6["Qt6::Widgets/Sql/Test"]
        QTC["QtCreator::Core/TextEditor/ProjectExplorer"]
        KSYN["QtCreator::KSyntaxHighlighting"]
    end

    subgraph ["Internal Static Libs"]
        MD4C["md4c (3rdparty/md4c)"]
        SPIN["LlamaSpinner (llamaspinner.cpp)"]
    end

    subgraph ["Main Plugin"]
        PLUGIN["LlamaCpp Plugin (llamaplugin.cpp)"]
    end

    PLUGIN --> MD4C
    PLUGIN --> SPIN
    PLUGIN --> Qt6
    PLUGIN --> QTC
    PLUGIN --> KSYN
    
    TEST["llamatools_test"] -.-> PLUGIN
    TEST --> Qt6
```
Sources: [CMakeLists.txt:1-61](), [tests/CMakeLists.txt:1-14]()

For details on configuration flags and library linking, see [CMake Build System](#9.1).

---

## CI/CD Pipeline

The project utilizes **GitHub Actions** to automate the build and packaging process across different operating systems and architectures. The workflow is triggered on every push [ .github/workflows/build_cmake.yml:3]().

### Matrix Strategy
The pipeline uses a build matrix to generate binaries for:
*   **Windows**: x64 and arm64 (using MSVC 2022) [ .github/workflows/build_cmake.yml:22-35]().
*   **Linux**: x64 and arm64 (using GCC on Ubuntu) [ .github/workflows/build_cmake.yml:37-47]().
*   **macOS**: Universal binaries (using Clang) [ .github/workflows/build_cmake.yml:49-53]().

The CI environment pins specific versions of tools to ensure reproducibility, including **Qt 6.10.2** and **Qt Creator 19.0.0** [ .github/workflows/build_cmake.yml:7-8]().

For details on the packaging logic and artifact generation, see [CI/CD Pipeline](#9.2).

---

## Testing Infrastructure

Testing is centered around verifying the reliability of the **LLM Tool System**, specifically the filesystem operations that the AI can perform. Tests are enabled by passing `-DWITH_TESTS=ON` to CMake [CMakeLists.txt:18-19]().

### LlamaToolsTest
The primary test suite, `LlamaToolsTest`, focuses on the `EditFileTool` and associated utility functions [tests/llamatools_test.cpp:40-58](). It uses `QTemporaryDir` to create a sandboxed environment for file manipulations, ensuring that tests do not affect the host system [tests/llamatools_test.cpp:62-71]().

**Tool Testing Flow**
```mermaid
sequenceDiagram
    participant T as "LlamaToolsTest"
    participant E as "EditFileTool"
    participant D as "Core::DocumentManager"
    participant F as "Filesystem"

    T->>T: "initTestCase()" (Creates QTemporaryDir)
    T->>D: "setProjectsDirectory(tempPath)"
    T->>E: "run(operation: 'replace', line: 2, ...)"
    E->>F: "Read/Write File"
    F-->>E: "Success"
    E-->>T: "Done callback (output, ok)"
    T->>T: "QCOMPARE(fileContent, expected)"
```
Sources: [tests/llamatools_test.cpp:62-109](), [tools/editfile_tool.h:6-15]()

### Test Coverage
The suite includes tests for:
*   **File Modification**: Creating, replacing, inserting, and deleting text within files [tests/llamatools_test.cpp:79-140]().
*   **Diff Generation**: Verifying that `diffForEditFile` produces valid unified diff headers and hunks for LLM feedback [tests/llamatools_test.cpp:153-202]().
*   **Mocking**: The tests use `Core::DocumentManager` stubs to redirect IDE file operations to the temporary test directory [tests/llamatools_test.cpp:70]().

For details on running the test suite and adding new test cases, see [Testing Infrastructure](#9.3).

---

## Internationalization (i18n)

The build system integrates the **Qt Linguist** workflow. Translation source files (`.ts`) are managed in the `translations/` directory and compiled into `.qm` files during the build [translations/CMakeLists.txt:1-8]().

*   **Supported Locales**: Includes `zh_CN`, `ja`, `de`, `fr`, `ru`, and others [translations/CMakeLists.txt:1]().
*   **English Source**: A manual `llamacpp_en.ts` is maintained for fixing spelling errors in default strings [translations/llamacpp_en.ts:1-14]().

Sources: [translations/CMakeLists.txt:1-9](), [translations/llamacpp_en.ts:1-14]()

---

# Page: CMake Build System

# CMake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_cmake.yml](.github/workflows/build_cmake.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [translations/CMakeLists.txt](translations/CMakeLists.txt)
- [translations/llamacpp_en.ts](translations/llamacpp_en.ts)

</details>



The `llama.qtcreator` plugin utilizes a modern CMake build system (minimum version 3.20) to manage its complex dependencies on the Qt Creator IDE framework, Qt6 libraries, and third-party parsing components. The build configuration is designed to produce a standard Qt Creator plugin while maintaining cross-platform compatibility for Windows, Linux, and macOS.

### Core Configuration and Requirements

The project enforces strict C++20 standards to leverage modern language features used throughout the asynchronous LLM communication and tool execution logic.

*   **C++ Standard**: Set to C++20 `[CMakeLists.txt:8-10]()`.
*   **Qt Automation**: `CMAKE_AUTOMOC`, `CMAKE_AUTORCC`, and `CMAKE_AUTOUIC` are enabled to handle Qt's meta-object system, resources, and UI files automatically `[CMakeLists.txt:5-7]()`.
*   **Plugin Metadata**: The plugin's metadata is defined in `LlamaCpp.json.in` and processed by the build system `[CMakeLists.txt:84]()`.

### Dependency Management

The build system integrates three primary layers of dependencies: the Qt Creator IDE SDK, the Qt6 framework, and internal static libraries.

#### 1. Qt Creator SDK
The plugin links against core IDE components to provide editor integration and project management capabilities.
*   **Required Packages**: `Core`, `TextEditor`, `ProjectExplorer` `[CMakeLists.txt:12]()`.
*   **Internal Dependencies**: `ExtensionSystem`, `Utils`, and `KSyntaxHighlighting` (used for LLM code block rendering) `[CMakeLists.txt:57-59]()`.

#### 2. Qt6 Modules
The plugin relies on several Qt6 modules for its UI and backend functionality:
*   **Widgets**: Primary UI components for chat and settings `[CMakeLists.txt:13]()`.
*   **Sql**: Used by `LlamaStorage` for conversation persistence `[CMakeLists.txt:13]()`.
*   **Network**: Handles SSE streaming and REST requests to the `llama.cpp` server `[CMakeLists.txt:13]()`.
*   **Test**: Optional dependency for the test suite `[CMakeLists.txt:23]()`.

#### 3. Static Library Targets
To keep the plugin self-contained, specific features are compiled as static libraries:
*   **md4c**: A C-based Markdown parser located in `3rdparty/md4c`. It is compiled as a static library to power the `MarkdownRenderer` `[CMakeLists.txt:32-38]()`.
*   **LlamaSpinner**: A custom Qt static plugin that provides the animated loading indicator used during LLM "thinking" phases `[CMakeLists.txt:40-46]()`.

### Build System Architecture

The following diagram illustrates how the various CMake targets and dependencies converge into the final `LlamaCpp` plugin.

**Build Target Hierarchy**
```mermaid
graph TD
    subgraph "External Dependencies"
        Qt6["Qt6 (Widgets, Sql, Network, Test)"]
        QtC_SDK["Qt Creator SDK (Core, TextEditor, ProjectExplorer)"]
    end

    subgraph "Internal Static Libraries"
        md4c["md4c (C Markdown Parser)"]
        LlamaSpinner["LlamaSpinner (Qt Static Plugin)"]
    end

    subgraph "Main Plugin Target"
        LlamaCpp["add_qtc_plugin(LlamaCpp)"]
    end

    Qt6 --> LlamaCpp
    QtC_SDK --> LlamaCpp
    md4c --> LlamaCpp
    LlamaSpinner --> LlamaCpp
    
    LlamaCpp --> Sources["Source Files (llamaplugin.cpp, llamachatmanager.cpp, etc.)"]
    LlamaCpp --> Resources["llama.qrc (Icons, Fonts)"]
```
Sources: `[CMakeLists.txt:1-103]()`

### Testing and Translations

#### WITH_TESTS Option
The build system includes a toggle for developer testing. By passing `-DWITH_TESTS=ON`, the system enables `ctest` and adds the `tests` subdirectory `[CMakeLists.txt:15-30]()`. This triggers the inclusion of `Qt::Test` as an implicit dependency for the plugin targets `[CMakeLists.txt:26]()`.

#### Translation Integration
The plugin supports multiple locales through the Qt Linguist system. The `translations/CMakeLists.txt` file defines the target languages and manages the generation of `.qm` files.
*   **Supported Languages**: `cs`, `da`, `de`, `fr`, `hr`, `ja`, `pl`, `ru`, `sl`, `sv`, `uk`, `zh_CN`, `zh_TW` `[translations/CMakeLists.txt:1]()`.
*   **Logic**: The `add_translation_targets` macro handles the mapping from `.ts` source files to the final binary directory `[translations/CMakeLists.txt:2-8]()`.

### CI/CD and Versioning
The GitHub Actions workflow (`build_cmake.yml`) mirrors the CMake requirements by pinning specific versions of the environment:
*   **Qt Version**: 6.10.2 `[.github/workflows/build_cmake.yml:7]()`.
*   **Qt Creator Version**: 19.0.0 `[.github/workflows/build_cmake.yml:8]()`.
*   **Platform Support**: Matrix builds for Windows (MSVC), Linux (GCC), and macOS (Clang) across both x64 and arm64 architectures `[.github/workflows/build_cmake.yml:20-54]()`.

**CI Build Pipeline Flow**
```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant CMake as CMake Build System
    participant Qt as Qt Framework
    participant QtC as Qt Creator SDK

    GH->>GH: Set ENV (QT_VERSION=6.10.2, CMAKE_VERSION=3.29.6)
    GH->>Qt: download_qt(platform)
    GH->>QtC: Locate SDK Headers/Libs
    GH->>CMake: cmake -B build -DWITH_TESTS=OFF
    CMake->>CMake: add_qtc_library(md4c)
    CMake->>CMake: add_qtc_library(LlamaSpinner)
    CMake->>CMake: add_qtc_plugin(LlamaCpp)
    GH->>CMake: cmake --build build
    CMake-->>GH: LlamaCpp.dll / libLlamaCpp.so
```
Sources: `[.github/workflows/build_cmake.yml:5-182]()`, `[CMakeLists.txt:105-106]()`, `[translations/CMakeLists.txt:1-8]()`

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/workflows/build_cmake.yml](.github/workflows/build_cmake.yml)
- [translations/CMakeLists.txt](translations/CMakeLists.txt)
- [translations/llamacpp_en.ts](translations/llamacpp_en.ts)

</details>



The `llama.qtcreator` project utilizes GitHub Actions to automate the building, testing, and packaging of the plugin across multiple operating systems and architectures. The pipeline is designed to ensure compatibility with specific versions of Qt and Qt Creator, providing pre-built binaries for Windows, Linux, and macOS.

## Pipeline Architecture

The workflow is defined in [.github/workflows/build_cmake.yml:1-1]() and triggers on every `push` to the repository [.github/workflows/build_cmake.yml:3-3](). It utilizes a build matrix to handle cross-platform compilation and environment-specific configurations.

### Matrix Configurations
The pipeline builds for five distinct target configurations:

| Name | OS Runner | Platform Key | Architecture | Compiler |
| :--- | :--- | :--- | :--- | :--- |
| Windows Latest MSVC | `windows-latest` | `windows_x64` | x64 | `cl` |
| Windows Latest MSVC Arm64 | `windows-11-arm` | `windows_arm64` | arm64 | `cl` |
| Ubuntu Latest GCC | `ubuntu-latest` | `linux_x64` | x64 | `gcc` |
| Ubuntu Latest GCC Arm64 | `ubuntu-24.04-arm` | `linux_arm64` | arm64 | `gcc` |
| macOS Latest Clang | `macos-latest` | `mac_x64` | Universal (x64/ARM64) | `clang` |

**Sources:** [.github/workflows/build_cmake.yml:19-53]()

### Dependency Pinning
To ensure stability and compatibility with the Qt Creator plugin SDK, the following versions are pinned in the environment:
*   **Qt Version:** `6.10.2` [.github/workflows/build_cmake.yml:7-7]()
*   **Qt Creator Version:** `19.0.0` [.github/workflows/build_cmake.yml:8-8]()
*   **CMake:** `3.29.6` [.github/workflows/build_cmake.yml:10-10]()
*   **Ninja:** `1.12.1` [.github/workflows/build_cmake.yml:11-11]()

## Build Process Flow

The pipeline follows a structured sequence of steps to prepare the environment, compile the plugin, and package the results.

### 1. Environment Setup
The workflow first determines if the current run is associated with a Git tag. If a tag (e.g., `v1.0.0`) is present, it extracts the version; otherwise, it uses the `github.run_id` as a fallback tag [.github/workflows/build_cmake.yml:61-65]().

### 2. Qt and Qt Creator Acquisition
Unlike standard CI setups that use pre-installed Qt, this pipeline contains a custom `download_qt` function [.github/workflows/build_cmake.yml:95-182](). This function:
1.  Constructs a download URL based on the `platform` and `QT_VERSION` [.github/workflows/build_cmake.yml:124-124]().
2.  Fetches `Updates.xml` to resolve the exact package version [.github/workflows/build_cmake.yml:125-129]().
3.  Downloads and extracts essential Qt modules: `qtbase`, `qtdeclarative`, `qttools`, `qt5compat`, and `qtshadertools` [.github/workflows/build_cmake.yml:147-161]().
4.  On Linux, it additionally downloads `icu` libraries required by the `uic` tool [.github/workflows/build_cmake.yml:164-179]().

### 3. Compilation and Testing
The project is configured using CMake with the `Ninja` generator.
*   **Compiler Selection:** The matrix `cc` and `cxx` variables are used to set `CMAKE_C_COMPILER` and `CMAKE_CXX_COMPILER`.
*   **Windows Environment:** For MSVC builds, the pipeline executes the appropriate `vcvars` script (e.g., `vcvars64.bat` or `vcvarsarm64.bat`) to initialize the developer command prompt environment [.github/workflows/build_cmake.yml:27-27](), [.github/workflows/build_cmake.yml:34-34]().

### CI/CD Logical Flow
The following diagram illustrates the relationship between the GitHub Action triggers, the build matrix, and the resulting artifacts.

**Pipeline Execution Logic**
```mermaid
graph TD
    Trigger["push event"] --> GitAction["Checkout & Tag Detection"]
    GitAction --> Matrix{"Build Matrix"}
    
    subgraph Compilation["Platform Jobs"]
        Matrix --> W64["Windows x64 (MSVC)"]
        Matrix --> WARM["Windows Arm64 (MSVC)"]
        Matrix --> L64["Linux x64 (GCC)"]
        Matrix --> LARM["Linux Arm64 (GCC)"]
        Matrix --> MAC["macOS Universal (Clang)"]
    end
    
    W64 --> DQ["download_qt function"]
    DQ --> Build["CMake Build (Ninja)"]
    Build --> Test["Run Tests (ctest)"]
    Test --> Pack["Archive Artifacts"]
    
    Pack --> Release["GitHub Release (if tagged)"]
```
**Sources:** [.github/workflows/build_cmake.yml:1-53](), [.github/workflows/build_cmake.yml:95-145]()

## Artifact Packaging and Releases

The pipeline produces platform-specific archives containing the compiled plugin and necessary metadata.

### Artifact Naming
Artifacts are named based on the `artifact` key in the matrix [.github/workflows/build_cmake.yml:23-49]():
*   `LlamaCpp-Windows-x64.zip`
*   `LlamaCpp-Linux-arm64.tar.gz`
*   `LlamaCpp-macOS-universal.zip`

### Release Logic
The workflow distinguishes between standard branch pushes and tag-based releases. When a tag matching `v*` is pushed:
1.  The `tag` output is set to the version number [.github/workflows/build_cmake.yml:62-62]().
2.  The build artifacts are collected.
3.  A GitHub Release is automatically created (or updated) containing the binaries for all matrix targets.

**CI Entity Mapping**
This diagram maps the CI configuration variables to the specific build entities they control.

```mermaid
classDiagram
    class GitHubWorkflow {
        +env: QT_VERSION
        +env: QT_CREATOR_VERSION
        +matrix: platform
    }
    class BuildStep {
        +download_qt()
        +cmake_configure()
        +ninja_build()
    }
    class Artifact {
        +PLUGIN_NAME: LlamaCpp
        +archive_name: artifact
    }
    
    GitHubWorkflow --> BuildStep : "provides versions"
    BuildStep --> Artifact : "produces"
    
    note for GitHubWorkflow "Defined in build_cmake.yml"
    note for BuildStep "Uses CMAKE_VERSION and NINJA_VERSION"
```
**Sources:** [.github/workflows/build_cmake.yml:5-11](), [.github/workflows/build_cmake.yml:22-53](), [.github/workflows/build_cmake.yml:95-100]()

## Internationalization in CI
The CI process ensures that all translations are compiled into the final plugin package. The `translations/CMakeLists.txt` file defines the supported languages (e.g., `cs`, `da`, `de`, `zh_CN`) [.translations/CMakeLists.txt:1-1](). The `add_translation_targets` macro is called during the build to generate `.qm` files and place them in the correct `INSTALL_DESTINATION` within the plugin bundle [.translations/CMakeLists.txt:2-8]().

**Sources:** [.translations/CMakeLists.txt:1-8](), [.github/workflows/build_cmake.yml:1-10]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/coreplugin/documentmanager.h](tests/coreplugin/documentmanager.h)
- [tests/llamatools_test.cpp](tests/llamatools_test.cpp)
- [tests/projectexplorer/project.h](tests/projectexplorer/project.h)
- [tests/projectexplorer/projectmanager.h](tests/projectexplorer/projectmanager.h)
- [tools/askuser_tool.h](tools/askuser_tool.h)
- [tools/editfile_tool.h](tools/editfile_tool.h)
- [tools/listdir_tool.h](tools/listdir_tool.h)

</details>



The testing infrastructure for the `llama.qtcreator` plugin is designed to validate the core logic of the LLM tool system, specifically the file manipulation capabilities of the `EditFileTool`. It utilizes the Qt Test framework and provides mock implementations of Qt Creator's internal APIs to allow tests to run in a standalone environment without requiring a full IDE instance.

## LlamaToolsTest Suite

The primary test suite is `LlamaToolsTest`, defined in `tests/llamatools_test.cpp`. This suite focuses on the correctness of file operations and the generation of unified diffs used for user confirmation in the chat interface.

### Test Environment Setup
The test suite uses `QTemporaryDir` to create a sandboxed filesystem for each test run. This ensures that file operations do not affect the developer's actual environment.

*   **Initialization**: `initTestCase()` creates a `QTemporaryDir` and redirects the mocked `Core::DocumentManager` to use this path as the project root [tests/llamatools_test.cpp:62-71]().
*   **Cleanup**: `cleanupTestCase()` ensures the temporary directory is deleted after all tests complete [tests/llamatools_test.cpp:73-77]().

### Core Test Operations
The suite tests the `editFile` and `diffForEditFile` helper functions, which wrap the logic of the `EditFileTool`.

| Test Case | Purpose | Verified Logic |
| :--- | :--- | :--- |
| `editCreate` | Create a new file | Verifies file existence and exact content match [tests/llamatools_test.cpp:79-94](). |
| `editReplace` | Replace a line range | Validates 1-based line indexing and multi-line replacement [tests/llamatools_test.cpp:96-109](). |
| `editDelete` | Remove lines | Ensures lines are removed and subsequent lines shift correctly [tests/llamatools_test.cpp:111-124](). |
| `editInsert` | Insert before a line | Checks that new content is injected at the correct offset [tests/llamatools_test.cpp:126-139](). |
| `editDeleteFile` | Remove a file | Confirms the file is deleted from the filesystem [tests/llamatools_test.cpp:141-151](). |

### Diff Generation Testing
The `diff*` variants (e.g., `diffReplace`, `diffInsert`) verify that the tool generates valid Unified Diff format strings. This is critical for the `detailsMarkdown` implementation in `EditFileTool`, which shows the user what the LLM intends to change [tools/editfile_tool.h:14]().

*   **Header Verification**: Checks for `--- a/` and `+++ b/` markers [tests/llamatools_test.cpp:159-160]().
*   **Hunk Headers**: Validates the `@@ -L,l +L,l @@` format [tests/llamatools_test.cpp:161]().
*   **Context Integrity**: Ensures that non-modified lines (context) are preserved in the diff output [tests/llamatools_test.cpp:199]().

**Sources:**
* [tests/llamatools_test.cpp:40-58]()
* [tests/llamatools_test.cpp:60-77]()
* [tools/editfile_tool.h:6-15]()

## Mock Infrastructure

To decouple the tests from the complex Qt Creator environment, the plugin includes minimal "mock stubs" that replicate the signatures of Qt Creator's internal classes.

### Core and ProjectExplorer Stubs
The tests rely on simplified versions of `Core::DocumentManager` and `ProjectExplorer::ProjectManager`. These mocks allow the `editfile_tool.cpp` logic to resolve file paths as if it were running inside the IDE.

*   **`Core::DocumentManager`**: Provides a static `projectsDirectory()` and `setProjectsDirectory()` to control the base path for relative file operations [tests/coreplugin/documentmanager.h:4-11]().
*   **`ProjectExplorer::ProjectManager`**: Returns a null `startupProject()` to simulate a clean state where the global project directory is the fallback [tests/projectexplorer/projectmanager.h:4-9]().

### Data Flow: Test to Filesystem
The following diagram illustrates how the test suite interacts with the mock classes and the filesystem via the `EditFileTool` logic.

**Test Execution Data Flow**
```mermaid
graph TD
    subgraph "Test Space"
        A["LlamaToolsTest::editReplace()"] --> B["editFile() Helper"]
    end

    subgraph "Logic Under Test (editfile_tool.cpp)"
        B --> C["Resolve Absolute Path"]
        C --> D["Read Original File"]
        D --> E["Apply String Manipulation"]
        E --> F["Write Updated File"]
    end

    subgraph "Mock Space"
        C -.-> G["Core::DocumentManager::projectsDirectory()"]
    end

    subgraph "Filesystem Space"
        F --> H["QTemporaryDir (gTempDir)"]
        H --> I["replace.txt"]
    end
```

**Sources:**
* [tests/coreplugin/documentmanager.h:1-13]()
* [tests/projectexplorer/projectmanager.h:1-10]()
* [tests/llamatools_test.cpp:12-27]()

## Build System Integration

The tests are integrated into the CMake build system via the `add_qtc_test` macro, which handles the necessary includes and dependencies for Qt Creator plugin testing.

### CMake Configuration
The `tests/CMakeLists.txt` file defines the `llamatools_test` target. It includes the source files for the tools themselves to ensure they are compiled into the test executable.

*   **Dependencies**: Requires `Qt::Test`, `Qt::Core`, `Qt::Gui`, and `QtCreator::Utils` [tests/CMakeLists.txt:5-8]().
*   **Source Inclusion**: The test executable directly compiles `editfile_tool.cpp`, `tool.cpp`, and `tool_utils.cpp` to facilitate white-box testing [tests/CMakeLists.txt:11-13]().

### Running Tests
Tests are executed using `ctest` or by running the resulting binary directly.

**System Component Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["'Create a file named test.txt'"]
        NL2["'Replace line 2 with new code'"]
    end

    subgraph "Code Entity Space"
        NL1 --> T1["EditFileTool::run(args)"]
        NL2 --> T1
        T1 --> F1["editFile(...)"]
        F1 --> TEST1["LlamaToolsTest::editCreate()"]
        F1 --> TEST2["LlamaToolsTest::editReplace()"]
    end
    
    subgraph "Build System"
        TEST1 --> C1["add_qtc_test(llamatools_test)"]
        TEST2 --> C1
    end
```

**Sources:**
* [tests/CMakeLists.txt:1-14]()
* [tests/llamatools_test.cpp:1-6]()

---

# Page: Internationalization and Assets

# Internationalization and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [LlamaCpp.json.in](LlamaCpp.json.in)
- [images/heroicons_outline.ttf](images/heroicons_outline.ttf)
- [images/llama.png](images/llama.png)
- [images/llama.svg](images/llama.svg)
- [images/llama@2x.png](images/llama@2x.png)
- [images/settingscategory_llama.png](images/settingscategory_llama.png)
- [images/settingscategory_llama@2x.png](images/settingscategory_llama@2x.png)
- [llama.qrc](llama.qrc)
- [translations/llamacpp_cs.ts](translations/llamacpp_cs.ts)

</details>



This section provides a high-level overview of how the `llama.qtcreator` plugin handles multi-language support and manages static resources such as icons and fonts. The plugin leverages standard Qt mechanisms (`Qt Linguist` and `Qt Resource System`) to ensure a native look and feel across different locales and desktop environments.

### System Overview: Assets and Localization

The plugin's assets are centralized in the `llama.qrc` resource file, while translations are managed through `.ts` (XML-based) source files that are compiled into binary `.qm` files during the build process.

#### Translation Flow to Code Entity Mapping
The following diagram illustrates how natural language translation files relate to the C++ source code via the `tr()` macro and the Qt build system.

**Translation Integration Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        TS_CS["llamacpp_cs.ts (Czech)"]
        TS_ZH["llamacpp_zh_CN.ts (Chinese)"]
        TS_UN["llamacpp_untranslated.ts"]
    end

    subgraph "Code Entity Space"
        PLUGIN_CPP["llamaplugin.cpp"]
        SETTINGS_CPP["llamasettings.cpp"]
        L_NAME["LlamaCpp Context"]
    end

    subgraph "Build System"
        CMAKE_TRANS["translations/CMakeLists.txt"]
        LRELEASE["lrelease tool"]
    end

    PLUGIN_CPP -- "uses tr()" --> L_NAME
    SETTINGS_CPP -- "uses tr()" --> L_NAME
    TS_UN -- "Source for" --> TS_CS
    TS_UN -- "Source for" --> TS_ZH
    TS_CS -- "Compiled by" --> LRELEASE
    LRELEASE -- "Driven by" --> CMAKE_TRANS
    L_NAME -- "Matches context in" --> TS_UN
```
**Sources:** [translations/llamacpp_cs.ts:1-10](), [translations/CMakeLists.txt:1-20](), [llamaplugin.cpp:121-125]()

---

### Translations

The plugin supports a wide array of locales, including Czech (cs), Danish (da), German (de), English (en), French (fr), Croatian (hr), Japanese (ja), Polish (pl), Russian (ru), Slovenian (sl), Swedish (sv), Ukrainian (uk), and Chinese (zh_CN, zh_TW). 

Translations are scoped under the `LlamaCpp` context [translations/llamacpp_cs.ts:4-5](). This context covers UI strings for:
*   **Menu Actions:** Such as "Request llama.cpp Suggestion" [translations/llamacpp_cs.ts:13-15]().
*   **Settings Labels:** Including "Endpoint", "API Key", and "Max Token Predictions" [translations/llamacpp_cs.ts:75-150]().
*   **Error Messages:** Handling network or server-side completion failures [translations/llamacpp_cs.ts:52-55]().

For details on adding new languages or updating existing ones, see [Translations](#10.1).

**Sources:** [translations/llamacpp_cs.ts:1-190](), [LlamaCpp.json.in:1-15]()

---

### Icons and Image Assets

Visual assets are compiled into the plugin binary using the `llama.qrc` resource file [llama.qrc:1-9](). This ensures that icons are available regardless of the user's local filesystem structure.

#### Resource Mapping
The plugin utilizes several types of assets:
*   **Branding Icons:** `llama.png` and `llama.svg` are used for the main plugin identification [llama.qrc:5-6]().
*   **Settings Icons:** `settingscategory_llama.png` provides the visual anchor in the Qt Creator Options dialog [llama.qrc:3-4]().
*   **Icon Fonts:** The plugin bundles `heroicons_outline.ttf` [llama.qrc:7](). This font is specifically used within the `ChatInput` widget to render UI controls (like the "Send" or "Stop" buttons) using specific character mappings [images/heroicons_outline.ttf:1-3]().

**Asset to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Asset Files"
        ICON_PNG["llama.png"]
        ICON_SVG["llama.svg"]
        FONT_TTF["heroicons_outline.ttf"]
        QRC["llama.qrc"]
    end

    subgraph "UI Components"
        CHAT_INPUT["ChatInput Widget"]
        SET_PAGE["LlamaSettingsPage"]
        PROJ_PANEL["LlamaProjectPanel"]
    end

    QRC -- "Bundles" --> ICON_PNG
    QRC -- "Bundles" --> FONT_TTF
    ICON_PNG -- "Icon for" --> SET_PAGE
    ICON_PNG -- "Icon for" --> PROJ_PANEL
    FONT_TTF -- "Provides Glyphs for" --> CHAT_INPUT
```
**Sources:** [llama.qrc:1-9](), [images/llama.svg:1-100](), [images/heroicons_outline.ttf:1-23]()

For details on resolution-independent SVG usage and the `LlamaSpinner` animation system, see [Icons and Image Assets](#10.2).

**Sources:** [llama.qrc:1-9](), [images/llama.svg:1-100](), [images/settingscategory_llama.png:1-4]()

---

# Page: Translations

# Translations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_cmake.yml](.github/workflows/build_cmake.yml)
- [translations/CMakeLists.txt](translations/CMakeLists.txt)
- [translations/llamacpp_cs.ts](translations/llamacpp_cs.ts)
- [translations/llamacpp_de.ts](translations/llamacpp_de.ts)
- [translations/llamacpp_en.ts](translations/llamacpp_en.ts)
- [translations/llamacpp_zh_CN.ts](translations/llamacpp_zh_CN.ts)

</details>



The llama.qtcreator plugin utilizes the standard Qt Linguist translation system to provide a localized user interface for its settings, chat views, and FIM completion status messages. The system manages the extraction of translatable strings from C++ source files, their mapping to various locales, and the compilation into binary `.qm` files for runtime use.

## Supported Locales

The plugin currently supports 14 locales in addition to the default English source. These are defined in the build system and correspond to `.ts` (XML source) and `.qm` (compiled binary) files.

| Language Code | Language Name | Source File |
| :--- | :--- | :--- |
| `cs` | Czech | `translations/llamacpp_cs.ts` |
| `da` | Danish | `translations/llamacpp_da.ts` |
| `de` | German | `translations/llamacpp_de.ts` |
| `fr` | French | `translations/llamacpp_fr.ts` |
| `hr` | Croatian | `translations/llamacpp_hr.ts` |
| `ja` | Japanese | `translations/llamacpp_ja.ts` |
| `pl` | Polish | `translations/llamacpp_pl.ts` |
| `ru` | Russian | `translations/llamacpp_ru.ts` |
| `sl` | Slovenian | `translations/llamacpp_sl.ts` |
| `sv` | Swedish | `translations/llamacpp_sv.ts` |
| `uk` | Ukrainian | `translations/llamacpp_uk.ts` |
| `zh_CN` | Chinese (Simplified) | `translations/llamacpp_zh_CN.ts` |
| `zh_TW` | Chinese (Traditional) | `translations/llamacpp_zh_TW.ts` |
| `en` | English (Override) | `translations/llamacpp_en.ts` |

Sources: `[translations/CMakeLists.txt:1-1]`(), `[translations/llamacpp_cs.ts:3-3]`(), `[translations/llamacpp_de.ts:3-3]`(), `[translations/llamacpp_zh_CN.ts:3-3]`()

## Translation Workflow and Data Flow

The translation process bridges the "Natural Language Space" (where translators work) to the "Code Entity Space" (where developers use `tr()` calls).

### Data Flow Diagram
This diagram illustrates how strings move from source code to the final installed plugin.

"Translation System Data Flow"
```mermaid
graph TD
    subgraph "Code Entity Space"
        SRC["C++ Source Files (.cpp)"]
        TR_CALLS["tr('string') calls"]
    end

    subgraph "Natural Language Space"
        UNTRANSLATED["llamacpp_untranslated.ts"]
        LOCALE_TS["llamacpp_*.ts (e.g., _de.ts, _zh_CN.ts)"]
        LINGUIST["Qt Linguist GUI"]
    end

    subgraph "Build & Deployment"
        LUPDATE["lupdate tool"]
        LRELEASE["lrelease tool"]
        QM_FILES["llamacpp_*.qm (Binary)"]
        INSTALL_DIR["IDE_DATA_PATH/translations"]
    end

    SRC -- "contains" --> TR_CALLS
    TR_CALLS -- "extracted by" --> LUPDATE
    LUPDATE -- "updates" --> UNTRANSLATED
    UNTRANSLATED -- "copied/merged to" --> LOCALE_TS
    LOCALE_TS -- "edited in" --> LINGUIST
    LINGUIST -- "saves" --> LOCALE_TS
    LOCALE_TS -- "compiled by" --> LRELEASE
    LRELEASE -- "generates" --> QM_FILES
    QM_FILES -- "installed to" --> INSTALL_DIR
```
Sources: `[translations/CMakeLists.txt:1-8]`(), `[translations/llamacpp_en.ts:3-14]`()

### Mapping Code to UI
The translation files map specific line numbers in C++ files to localized strings.

"Entity Mapping: Code to TS File"
```mermaid
graph LR
    subgraph "llamaplugin.cpp"
        L121["Line 121: tr('llama.cpp conversation')"]
        L131["Line 131: tr('Request llama.cpp Suggestion')"]
    end

    subgraph "llamasettings.cpp"
        L32["Line 32: tr('Enable llama.cpp')"]
    end

    subgraph "llamacpp_cs.ts"
        CS_MSG1["'Konverzace s llama.cpp'"]
        CS_MSG2["'Požádat o návrh llama.cpp'"]
    end

    subgraph "llamacpp_de.ts"
        DE_MSG1["'llama.cpp-Konversation'"]
        DE_MSG3["'llama.cpp-Integration aktivieren'"]
    end

    L121 --> CS_MSG1
    L121 --> DE_MSG1
    L131 --> CS_MSG2
    L32 --> DE_MSG3
```
Sources: `[translations/llamacpp_cs.ts:7-15]`(), `[translations/llamacpp_de.ts:7-15]`(), `[translations/llamacpp_de.ts:68-72]`()

## Build System Integration

The `translations/CMakeLists.txt` file handles the automation of the translation pipeline using the `add_translation_targets` macro.

- **`languages` variable**: Defines the list of target locales to be processed `[translations/CMakeLists.txt:1-1]()`.
- **`TS_LANGUAGES`**: Specifies which `.ts` source files to manage `[translations/CMakeLists.txt:3-3]()`.
- **`QM_LANGUAGES`**: Adds `en` to the list of compiled outputs, allowing for English spelling corrections via `llamacpp_en.ts` without changing the base source code `[translations/CMakeLists.txt:4-4]()`.
- **`OUTPUT_DIRECTORY`**: Compiled `.qm` files are placed in the build directory under `${IDE_DATA_PATH}/translations` `[translations/CMakeLists.txt:5-5]()`.
- **`INSTALL_DESTINATION`**: Ensures the translations are bundled with the plugin in the Qt Creator installation `[translations/CMakeLists.txt:6-6]()`.

Sources: `[translations/CMakeLists.txt:1-8]`()

## Special Files

### `llamacpp_en.ts`
This file is unique as it is created by hand rather than generated. Its purpose is to fix spelling errors in the default English strings without changing the `tr()` calls in the source code immediately. Changes here are considered temporary until they can be merged into the actual C++ source before a "string freeze" `[translations/llamacpp_en.ts:2-14]()`.

### `llamacpp_untranslated.ts`
While not explicitly provided in the file list, this serves as the template generated by `lupdate` that contains all strings marked with `tr()` in the codebase, which are then distributed to the specific locale files.

## Adding a New Language

To add support for a new language (e.g., Italian `it`):

1.  Add the language code to the `languages` list in `translations/CMakeLists.txt` `[translations/CMakeLists.txt:1-1]()`.
2.  Run the `lupdate` tool (usually via a build target like `llamacpp_lupdate`) to generate `translations/llamacpp_it.ts`.
3.  Open the new `.ts` file in **Qt Linguist**.
4.  Translate the strings extracted from files like `llamaplugin.cpp` and `llamasettings.cpp` `[translations/llamacpp_cs.ts:7-100]()`.
5.  Rebuild the project; the `add_translation_targets` macro will automatically call `lrelease` to generate the `.qm` file `[translations/CMakeLists.txt:2-8]()`.

Sources: `[translations/CMakeLists.txt:1-8]`(), `[translations/llamacpp_cs.ts:1-20]`()

---

# Page: Icons and Image Assets

# Icons and Image Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [LlamaCpp.json.in](LlamaCpp.json.in)
- [images/heroicons_outline.ttf](images/heroicons_outline.ttf)
- [images/llama.png](images/llama.png)
- [images/llama.svg](images/llama.svg)
- [images/llama@2x.png](images/llama@2x.png)
- [images/settingscategory_llama.png](images/settingscategory_llama.png)
- [images/settingscategory_llama@2x.png](images/settingscategory_llama@2x.png)
- [llama.qrc](llama.qrc)
- [llamaspinner.cpp](llamaspinner.cpp)
- [llamaspinner.h](llamaspinner.h)
- [llamaspinner.json](llamaspinner.json)

</details>



This page documents the visual assets and image processing logic used by the `llama.qtcreator` plugin. The plugin utilizes a combination of traditional raster/vector icons, a custom TrueType icon font for UI controls, and a specialized Qt Image IO plugin for rendering procedural animations.

## Resource Bundle (llama.qrc)

The plugin bundles its static assets using the Qt Resource System. These assets are compiled into the plugin binary and accessed via the `:` prefix.

| Asset Path | Description |
| :--- | :--- |
| `:/images/llama.png` | Standard resolution plugin icon (16x16). |
| `:/images/llama@2x.png` | High-DPI plugin icon (32x32). |
| `:/images/llama.svg` | Vector source for the Llama logo. |
| `:/images/settingscategory_llama.png` | Icon for the Qt Creator Options/Settings category (24x24). |
| `:/images/settingscategory_llama@2x.png` | High-DPI version of the settings category icon (48x48). |
| `:/images/heroicons_outline.ttf` | Custom icon font used for UI buttons. |

**Sources:** [llama.qrc:1-9](), [images/llama.svg:1-99](), [images/llama.png:1-16](), [images/llama@2x.png:1-6](), [images/settingscategory_llama.png:1-4](), [images/settingscategory_llama@2x.png:1-5]()

## Icon Font: Heroicons Integration

The plugin uses a subset of the **Heroicons Outline** set, packaged as a TrueType font (`heroicons_outline.ttf`). This allows for resolution-independent, theme-aware icons in the Chat interface.

### Character Mappings
The `ChatInput` and `ChatMessage` components map specific Unicode characters to visual glyphs. While the `.ttf` file contains the binary font data, the application logic typically references these characters to display icons for:
*   **O**: Often used for "Open" or "Options".
*   **G**: Often used for "Generate" or "Send".
*   **B**: Often used for "Back" or "Branch".
*   **I**: Often used for "Information" or "Image/Attachment".

**Sources:** [images/heroicons_outline.ttf:1-23](), [llama.qrc:7-7]()

## LlamaSpinner Animated Image Plugin

To provide a native-feeling loading indicator without relying on heavy GIF files, the codebase implements a custom `QImageIOPlugin` called `LlamaSpinner`. This plugin allows the UI to treat a procedurally drawn animation as a standard `QImage` sequence.

### Implementation Details
The spinner is registered under the `spinner` key and handles the `image/spinner` MIME type [llamaspinner.json:1-5]().

*   **`SpinnerPlugin`**: A factory class that creates instances of `SpinnerHandler` [llamaspinner.h:9-18]().
*   **`SpinnerHandler`**: Inherits from `QImageIOHandler`. It manages the state of the animation, including the `frameIndex` [llamaspinner.h:20-47]().
*   **Procedural Drawing**: The `read()` function uses `QPainter` to draw a "track" (25% opacity) and a rotating 90° arc (100% opacity) [llamaspinner.cpp:36-110]().

### Animation State Machine
The spinner advances its rotation by 36° per frame (360° / 10 frames), though the `imageCount` is defined as 25 to ensure a smooth loop [llamaspinner.cpp:81-83](), [llamaspinner.cpp:125-128]().

### Visual Data Flow: Spinner Rendering
The following diagram illustrates how the `SpinnerHandler` translates internal state into a rendered frame.

"Spinner Rendering Pipeline"
```mermaid
graph TD
    subgraph "InternalState [SpinnerHandler]"
        idx["frameIndex (int)"]
        clr["foregroundColor (QColor)"]
    end

    subgraph "DrawingLogic [read()]"
        calc["Calculate rotationDeg: (frameIndex % 25) * 14.4°"]
        paint["QPainter::drawArc"]
        dpr["QApplication::devicePixelRatio()"]
    end

    subgraph "Output"
        img["QImage (physicalSize)"]
    end

    idx --> calc
    clr --> paint
    dpr --> paint
    calc --> paint
    paint --> img
```
**Sources:** [llamaspinner.h:20-47](), [llamaspinner.cpp:36-110](), [llamaspinner.cpp:125-128]()

## Metadata and Branding

The plugin's identity is defined in the metadata template, which references the vendor and naming used in the assets.

*   **Plugin ID**: `llamacpp` [LlamaCpp.json.in:2-2]()
*   **Vendor**: `ggml-org` [LlamaCpp.json.in:6-6]()
*   **Copyright**: Includes "The llama.qtcreator Contributors" [LlamaCpp.json.in:8-8]() and references the MIT License [LICENSE:1-25]().

### Asset Association Diagram
This diagram maps logical UI categories to their corresponding code-defined resource paths.

"UI to Asset Mapping"
```mermaid
graph LR
    subgraph "Qt Creator UI"
        S["Settings Dialog"]
        P["Plugin Manager"]
        C["Chat View"]
    end

    subgraph "Resource Path [llama.qrc]"
        R1[":/images/settingscategory_llama.png"]
        R2[":/images/llama.png"]
        R3[":/images/heroicons_outline.ttf"]
        R4["image/spinner"]
    end

    subgraph "Code Entity"
        E1["LlamaCpp::SpinnerHandler"]
        E2["LlamaCpp::SpinnerPlugin"]
    end

    S --> R1
    P --> R2
    C --> R3
    C --> R4
    R4 --> E2
    E2 --> E1
```
**Sources:** [LlamaCpp.json.in:1-15](), [llama.qrc:1-9](), [llamaspinner.h:7-18](), [llamaspinner.json:1-5]()

## Technical Summary of Assets

| Component | File/Class | Key Functionality |
| :--- | :--- | :--- |
| **Logo** | `llama.svg` | Scalable source for branding. |
| **Settings Icon** | `settingscategory_llama.png` | Visual anchor in Qt Creator's Options tree. |
| **Icon Font** | `heroicons_outline.ttf` | Provides vector icons for the chat interface buttons. |
| **Animated Spinner** | `LlamaSpinner` | Procedural `QImage` generator for "thinking" states. |
| **Theme Sync** | `replaceThemeColorNamesWithRGBNames` | Used by `SpinnerHandler` to match IDE colors [llamaspinner.cpp:28-29](). |

**Sources:** [llamaspinner.cpp:26-30](), [llama.qrc:1-9](), [LlamaCpp.json.in:1-15]()

---

# Page: Glossary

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