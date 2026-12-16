<!-- source: DeepWiki mcp.deepwiki.com · repo JusticeRage/Gepetto · page 6 IDA Pro Integration · fetched 2026-11-16 -->

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gepetto/ida/handlers.py](gepetto/ida/handlers.py)
- [gepetto/ida/ui.py](gepetto/ida/ui.py)
- [gepetto/models/kluster.py](gepetto/models/kluster.py)

</details>



This document details how Gepetto integrates with IDA Pro at both the UI and API level. It explains the plugin's initialization process, how it interacts with IDA's pseudocode view, and how it processes user actions to leverage language models for reverse engineering tasks.

For information about specific features like function explanation or variable renaming, see [Features and Usage](#4). For details about the model management system, see [Model Management System](#3.2).

## Plugin Initialization

When IDA Pro loads the Gepetto plugin, a series of initialization steps occur to integrate with IDA's interface and check for requirements. The `GepettoPlugin` class in `gepetto/ida/ui.py` handles this process.

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Plugin as "GepettoPlugin"
    participant Decompiler as "HexRays Decompiler"
    participant Config as "Gepetto Config"
    participant ModelMgr as "Model Manager"
    participant UI as "IDA UI"
    
    IDA->>Plugin: Load plugin (init method)
    Plugin->>Decompiler: Check availability (ida_hexrays.init_hexrays_plugin)
    alt Decompiler unavailable
        Plugin-->>IDA: Return PLUGIN_SKIP
    end
    Plugin->>Config: Check for configured model
    alt No model available
        Plugin-->>IDA: Return PLUGIN_SKIP
    end
    
    Plugin->>Plugin: Register explain action
    Plugin->>Plugin: Register rename action
    Plugin->>Plugin: Register code generation actions
    Plugin->>Plugin: Attach actions to menus
    Plugin->>Plugin: Generate model selection menu
    Plugin->>Plugin: Register context menu hooks
    Plugin->>Plugin: Register CLI
    
    Plugin-->>IDA: Return PLUGIN_KEEP
```

The initialization process:

1. Checks if the HexRays decompiler is available
2. Verifies at least one language model is properly configured
3. Registers actions with IDA Pro (with hotkeys)
4. Attaches actions to the Edit menu
5. Creates the model selection submenu
6. Sets up context menu hooks
7. Registers the CLI interface

Sources: [gepetto/ida/ui.py:19-107]()

## UI Components

Gepetto integrates with IDA Pro's user interface through multiple components, providing a seamless user experience.

### Menu Integration

Gepetto adds the following items to IDA Pro's Edit menu:

```mermaid
graph TD
    subgraph "IDA Pro UI"
        EditMenu["Edit Menu"]
        ContextMenu["Context Menu"]
        CLI["Command Line"]
        Hotkeys["Hotkeys"]
    end
    
    subgraph "Gepetto Menu Items"
        GepettoMenu["Gepetto"]
        ExplainFunction["Explain function (Ctrl+Alt+G)"]
        RenameVars["Rename variables (Ctrl+Alt+R)"]
        GenCCode["Generate C Code (Ctrl+Alt+C)"]
        GenPyCode["Generate Python Code (Ctrl+Alt+P)"]
        SelectModel["Select model"]
        ModelProviders["Model providers..."]
    end
    
    EditMenu --> GepettoMenu
    GepettoMenu --> ExplainFunction
    GepettoMenu --> RenameVars
    GepettoMenu --> GenCCode
    GepettoMenu --> GenPyCode
    GepettoMenu --> SelectModel
    SelectModel --> ModelProviders
    
    ContextMenu --> GepettoMenu
    
    Hotkeys --> ExplainFunction
    Hotkeys --> RenameVars
    Hotkeys --> GenCCode
    Hotkeys --> GenPyCode
    
    CLI --> CLI_Queries["Direct LLM queries"]
```

The context menu provides a convenient way to access Gepetto features directly from the pseudocode view. Each feature is bound to a hotkey for quick access.

Sources: [gepetto/ida/ui.py:38-96](), [gepetto/ida/ui.py:179-188]()

### Model Selection Menu

The model selection menu is dynamically generated based on available LLM providers and models. It displays a checkmark next to the currently active model.

Sources: [gepetto/ida/ui.py:110-162]()

## Action Handlers

Gepetto uses IDA Pro's action handler system to process user requests and interact with language models. Each handler is responsible for a specific feature.

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant Handler as "Action Handler"
    participant Decompiler as "HexRays Decompiler"
    participant LLM as "Language Model"
    participant Callback as "Response Callback"
    
    User->>IDA: Select function in pseudocode view
    User->>IDA: Trigger action (menu/hotkey)
    IDA->>Handler: Activate handler
    Handler->>Decompiler: Get decompiled code (ida_hexrays.decompile)
    Handler->>LLM: Send query with decompiled code
    Note over Handler,LLM: Async operation
    LLM-->>Callback: Return LLM response
    Callback->>IDA: Process response (add comment/rename/save file)
    Callback->>IDA: Refresh view
```

### Explain Function Handler

The `ExplainHandler` class queries the LLM to explain what a function does and suggests a better name for it. The response is added as a function comment in IDA.

Sources: [gepetto/ida/handlers.py:63-86](), [gepetto/ida/handlers.py:15-41]()

### Rename Variables Handler

The `RenameHandler` class requests better variable names from the LLM and applies them in the decompiler view. It specifically requests JSON output from the model to facilitate parsing.

Sources: [gepetto/ida/handlers.py:131-155](), [gepetto/ida/handlers.py:91-126]()

### Code Generation Handlers

The `GenerateCCodeHandler` and `GeneratePythonCodeHandler` classes generate executable code based on the decompiled function. The generated code is saved to a file.

Sources: [gepetto/ida/handlers.py:184-263]()

### Model Switching

The `SwapModelHandler` class handles model switching. It attempts to instantiate the selected model and updates the configuration if successful.

Sources: [gepetto/ida/handlers.py:160-181]()

## IDA API Integration

Gepetto integrates with several key IDA Pro APIs to interact with decompiled code and enhance the user experience.

### Decompiler Integration

Gepetto interacts with the HexRays decompiler to:

1. Retrieve decompiled code for the selected function
2. Modify variable names
3. Add function comments
4. Refresh the decompiler view

A table of key IDA API functions used by Gepetto:

| API Function | Purpose | Used In |
|--------------|---------|---------|
| `ida_hexrays.decompile()` | Retrieve decompiled code | Action handlers |
| `ida_hexrays.get_widget_vdui()` | Get decompiler view interface | Action handlers |
| `idc.get_func_cmt()` | Get function comment | Comment callback |
| `idc.set_func_cmt()` | Set function comment | Comment callback |
| `ida_hexrays.rename_lvar()` | Rename variable | Rename callback |
| `idaapi.get_func_name()` | Get function name | Code generation callbacks |

Sources: [gepetto/ida/handlers.py:1-11]()

### User Interface Integration

Gepetto integrates with IDA's UI through:

1. Action registration and menu attachment
2. Context menu hooks
3. CLI integration
4. Decompiler view refreshing

This integration ensures that Gepetto's features are easily accessible and that results are properly displayed within IDA's interface.

```mermaid
graph TD
    subgraph "IDA Pro Components"
        IDA_API["IDA API"]
        Decompiler["HexRays Decompiler"]
        UI["IDA UI"]
    end
    
    subgraph "Gepetto Components"
        Plugin["GepettoPlugin"]
        UI_Hooks["ContextMenuHooks"]
        Handlers["Action Handlers"]
        CLI["CLI Interface"]
        LLM["Language Model"]
    end
    
    Plugin --> UI_Hooks
    Plugin --> Handlers
    Plugin --> CLI
    
    UI_Hooks --> UI
    Handlers --> IDA_API
    Handlers --> Decompiler
    CLI --> IDA_API
    
    Handlers --> LLM
    CLI --> LLM
```

The integration flow shows how Gepetto's components interact with IDA Pro's systems to enhance the reverse engineering workflow.

Sources: [gepetto/ida/ui.py:180-188](), [gepetto/ida/handlers.py:15-41](), [gepetto/ida/handlers.py:91-126]()

## Error Handling

Gepetto includes error handling to manage various failure scenarios:

1. Missing decompiler - plugin is skipped during initialization
2. No configured models - plugin is skipped during initialization 
3. Model switching failures - displays error message and keeps current model
4. LLM API errors - displayed in IDA's output window

For more detailed information about error handling, see [Error Handling and Debugging](#7.2).

Sources: [gepetto/ida/ui.py:39-46](), [gepetto/ida/handlers.py:171-175]()

## Summary

Gepetto's integration with IDA Pro provides a seamless user experience by leveraging IDA's UI components and API to enhance the reverse engineering workflow. The plugin uses the HexRays decompiler to extract function code, sends it to language models for analysis, and displays the results back in IDA's interface.

By understanding this integration, users can better utilize Gepetto's features, and developers can extend the plugin to support additional capabilities or LLM providers.

---

