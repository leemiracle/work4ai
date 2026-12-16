<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.qtcreator · page 7 IDE Integration Points · fetched 2026-11-18 -->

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

