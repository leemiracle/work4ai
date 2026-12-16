<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.qtcreator · page 6 Settings and Configuration · fetched 2026-11-18 -->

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

