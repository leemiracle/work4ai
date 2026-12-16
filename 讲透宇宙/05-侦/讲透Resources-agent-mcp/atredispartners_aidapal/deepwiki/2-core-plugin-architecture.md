<!-- source: DeepWiki mcp.deepwiki.com · repo atredispartners/aidapal · page 2 Core Plugin Architecture · fetched 2026-11-16 -->

# Core Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-plugin.json](ida-plugin.json)
- [idapal.py](idapal.py)

</details>



This page documents the core architecture of the aiDAPal plugin, explaining how its components work together to enhance reverse engineering in IDA Pro through local Large Language Models (LLMs). For details on how the plugin integrates specifically with IDA Pro's interfaces, see [Plugin Integration with IDA Pro](#2.1). For information about how aiDAPal communicates with Ollama, see [Ollama LLM Integration](#2.2).

## Plugin Structure Overview

The aiDAPal plugin is built around a modular architecture that integrates with IDA Pro's plugin system, extracts code and data context, communicates with Ollama's LLM service, and presents analysis results through a custom UI.

### Core Components Architecture

```mermaid
flowchart TD
    subgraph "IDA Pro Environment"
        IDA["IDA Pro"]
        PLUGIN["idapal.py<br>(Entry Point)"]
        HOOKS["UI_Hooks"]
        ACTIONS["Action Handlers"]
        CTX["Context Management"]
        HELPERS["Helper Utilities"]
    end
    
    subgraph "External Systems"
        OLLAMA["Ollama API"]
        LLM["LLM Models"]
    end
    
    subgraph "UI Layer"
        UI["idapal_qt_interface"]
    end
    
    IDA <--> PLUGIN
    PLUGIN --> HOOKS
    HOOKS --> ACTIONS
    ACTIONS --> CTX
    ACTIONS --> HELPERS
    ACTIONS --> OLLAMA
    OLLAMA --> LLM
    OLLAMA --> PLUGIN
    PLUGIN --> UI
```

Sources: [idapal.py:1-340](), [ida-plugin.json:1-9]()

## Entry Point and Initialization

aiDAPal starts with the `idapal.py` module, which is identified as the entry point in the `ida-plugin.json` metadata file. The initialization process includes:

1. Loading required IDA Pro modules
2. Registering action handlers for different analysis types
3. Installing UI hooks for context menus
4. Setting up the Ollama API integration

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Plugin as "idapal.py"
    participant Hooks as "MyHooks Class"
    participant Actions as "Action Handlers"
    
    IDA->>Plugin: Load plugin (from ida-plugin.json)
    Plugin->>Plugin: Import dependencies
    Plugin->>Plugin: Configure logging
    Plugin->>Plugin: Define models and Ollama URL
    
    loop For each model
        Plugin->>Actions: Register "Full Function" action
        Plugin->>Actions: Register "Selection" action
        Plugin->>Actions: Register "Data" action
    end
    
    Plugin->>Hooks: Create UI_Hooks instance
    Plugin->>IDA: Install hooks
    
    Note over IDA, Plugin: Plugin is now loaded and ready
```

Sources: [idapal.py:1-40](), [idapal.py:273-330](), [ida-plugin.json:1-9]()

## Action Registration System

aiDAPal registers three types of actions for each configured model:

1. **Full Function Analysis** - Analyzes an entire function
2. **Selection Analysis** - Analyzes only selected code
3. **Data Analysis** - Analyzes data references

These actions are registered with IDA Pro and attached to popup menus in the pseudocode and disassembly views.

### Action Registration Process

```mermaid
flowchart LR
    subgraph "Action Registration"
        MODELS["models list"]
        REGISTER["register_action()"]
        FHANDLER["FunctionDecompilerHandler"]
        DHANDLER["DataAnalysisHandler"]
        ACTIONS["code_actions & data_actions lists"]
    end
    
    subgraph "UI Hook Integration"
        HOOKS["MyHooks class"]
        POPUP["finish_populating_widget_popup()"]
        ATTACH["attach_action_to_popup()"]
    end
    
    MODELS -->|iterate| REGISTER
    REGISTER -->|create| FHANDLER
    REGISTER -->|create| DHANDLER
    FHANDLER --> ACTIONS
    DHANDLER --> ACTIONS
    
    HOOKS -->|implements| POPUP
    POPUP -->|uses| ACTIONS
    POPUP -->|calls| ATTACH
```

Sources: [idapal.py:206-270](), [idapal.py:274-312](), [idapal.py:315-330]()

## Analysis Pipeline

When a user triggers an analysis action, aiDAPal follows a sequential pipeline to process the request:

1. Extract relevant code or data
2. Gather contextual information
3. Send to Ollama API for LLM analysis
4. Process the results
5. Display the results in a UI for user interaction

### Analysis Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant IDA as "IDA Pro"
    participant Handler as "Action Handler"
    participant Async as "async_call()"
    participant Analysis as "do_analysis()"
    participant Ollama as "Ollama API"
    participant UI as "aiDAPalUI"
    
    User->>IDA: Trigger action from context menu
    IDA->>Handler: Activate handler
    Handler->>Handler: Extract code/data context
    Handler->>Async: Start async thread with context
    
    Async->>Analysis: Send formatted prompt to LLM
    Analysis->>Ollama: POST request to Ollama API
    Ollama->>Analysis: Return JSON response
    Analysis->>Async: Parse and return result
    
    Async->>UI: Execute UI request to show results
    UI->>User: Display results dialog
    User->>UI: Accept/reject suggestions
    UI->>IDA: Update database if accepted
```

Sources: [idapal.py:52-64](), [idapal.py:112-134](), [idapal.py:206-270]()

## Context Management

The plugin uses a specialized context management system to gather relevant information for LLM analysis. This includes:

1. Manual context added by the user via `aidapal_add_context()` and `aidapal_get_context()`
2. Function context from decompiled code
3. Data references extracted via `get_function_data_ref_comments()`

### Context Flow

```mermaid
flowchart TD
    subgraph "Context Sources"
        MANUAL["aidapal_manual_juice<br>(Manual Context)"]
        FUNC["Current Function Code"]
        SEL["Selected Code (if any)"]
        DREF["Data References"]
    end
    
    subgraph "Context Processing"
        ADD["aidapal_add_context()"]
        GET["aidapal_get_context()"]
        DREFS["get_function_data_ref_comments()"]
        JUICE["context_juicer"]
    end
    
    subgraph "Analysis Integration"
        ASYNC["async_call()"]
        ANALYSIS["do_analysis()"]
    end
    
    ADD -->|append to| MANUAL
    MANUAL -->|read by| GET
    FUNC -->|passed to| ASYNC
    SEL -->|optional| ASYNC
    DREF -->|gathered by| DREFS
    DREFS -->|uses| JUICE
    GET -->|provides| DREFS
    DREFS -->|provides| ASYNC
    ASYNC -->|formats prompt| ANALYSIS
```

Sources: [idapal.py:35-50](), [idapal.py:112-134](), [idapal.py:185-203]()

## Code and Data Extraction

aiDAPal provides specialized functions for extracting code and data contexts:

1. `get_hexrays_selection()` - Extracts user-selected code in the decompiler view
2. `get_data_references_query()` - Extracts references to data throughout the binary
3. `get_function_data_ref_comments()` - Gathers references to data used by a function

### Extraction Mechanisms

```mermaid
flowchart TD
    subgraph "Code Extraction"
        SEL["get_hexrays_selection()"]
        WIDGET["get_widget_lines()"]
    end
    
    subgraph "Data Reference Extraction"
        DREFS["get_data_references_query()"]
        FUNC_REFS["get_function_data_ref_comments()"]
        JUICE["context_juicer.gather_unique_data_references()"]
    end
    
    subgraph "IDA Pro APIs"
        READ_SEL["read_selection()"]
        XREFS["XrefsTo()"]
        DECOMPILE["decompile()"]
    end
    
    SEL -->|uses| READ_SEL
    SEL -->|calls| WIDGET
    
    DREFS -->|uses| XREFS
    DREFS -->|uses| DECOMPILE
    
    FUNC_REFS -->|calls| JUICE
```

Sources: [idapal.py:72-109](), [idapal.py:132-184](), [idapal.py:185-203]()

## Ollama API Integration

The plugin communicates with Ollama through a simple HTTP API:

1. The Ollama endpoint is configured at `http://127.0.0.1:11434/api/generate`
2. Requests include the model name, prompt, and configuration parameters
3. Responses are expected to be in JSON format

### API Communication Flow

```mermaid
sequenceDiagram
    participant Plugin as "aiDAPal Plugin"
    participant API as "do_analysis()"
    participant Ollama as "Ollama API"
    participant LLM as "LLM Model"
    
    Plugin->>API: Call with code context and model name
    API->>API: Format JSON payload
    API->>Ollama: POST to /api/generate
    Ollama->>LLM: Process prompt with model
    LLM->>Ollama: Generate completion
    Ollama->>API: Return JSON response
    API->>API: Parse JSON response
    API->>Plugin: Return structured result
```

Sources: [idapal.py:28-30](), [idapal.py:52-64]()

## Action Handler Implementation

The plugin uses two main handler classes to process user actions:

1. `FunctionDecompilerHandler` - Processes function and selection analysis requests
2. `DataAnalysisHandler` - Processes data reference analysis requests

Both handlers follow the IDA Pro action handler pattern by implementing `activate()` and `update()` methods.

### Handler Class Structure

```mermaid
classDiagram
    class ida_kernwin_action_handler_t {
        +activate(ctx)
        +update(ctx)
    }
    
    class FunctionDecompilerHandler {
        -model: string
        -selection: boolean
        +__init__(model, selection)
        +activate(ctx)
        +update(ctx)
    }
    
    class DataAnalysisHandler {
        -model: string
        -selection: boolean
        +__init__(model, selection)
        +activate(ctx)
        +update(ctx)
    }
    
    ida_kernwin_action_handler_t <|-- FunctionDecompilerHandler
    ida_kernwin_action_handler_t <|-- DataAnalysisHandler
```

Sources: [idapal.py:206-271]()

## UI Integration

The plugin uses a custom UI class (`aiDAPalUIForm`) from the `idapal_qt_interface` module to display analysis results. The UI allows users to view and selectively apply suggested changes to:

1. Function names
2. Comments
3. Variable names and types

### UI Integration Flow

```mermaid
flowchart LR
    subgraph "Analysis Process"
        ASYNC["async_call()"]
        ANALYSIS["do_analysis()"]
        RESULT["Analysis Result"]
    end
    
    subgraph "UI Integration"
        SHOW["do_show_ui()"]
        UI["aiDAPalUI()"]
        REQUESTS["execute_ui_requests()"]
    end
    
    subgraph "IDA Pro Updates"
        UPDATE["Update IDA database"]
    end
    
    ANALYSIS -->|returns| RESULT
    RESULT -->|passed to| SHOW
    SHOW -->|creates| UI
    ASYNC -->|schedules| REQUESTS
    REQUESTS -->|executes| SHOW
    UI -->|if accepted| UPDATE
```

Sources: [idapal.py:67-69](), [idapal.py:125-129]()

## Error Handling

aiDAPal implements error handling through:

1. Logging framework to record operations and errors
2. Try/except blocks for critical operations
3. Checks for valid conditions before proceeding with operations

```
| Error Scenario | Handling Mechanism | Message |
|----------------|---------------------|---------|
| Invalid function | Check for null | not currently in a function - is ida view synced with hexrays view? |
| No selection | Check for null | no selection |
| Decompilation failure | Try/except | decompilation failed for function |
| JSON parsing error | Try/except | error unpacking response |
| No data references | Check for empty string | no data references found |
```

Sources: [idapal.py:24-25](), [idapal.py:52-64](), [idapal.py:206-270]()

## Plugin Lifecycle Management

The plugin implements proper lifecycle management:

1. Initialization when loaded by IDA Pro
2. Registration of actions and hooks
3. Proper unloading via the `unload_plugin()` function

### Plugin Lifecycle

```mermaid
flowchart TD
    subgraph "Initialization"
        LOAD["IDA loads plugin"]
        IMPORT["Import dependencies"]
        REGISTER["Register actions"]
        HOOK["Install hooks"]
    end
    
    subgraph "Operation"
        USER["User invokes actions"]
        PROCESS["Process requests"]
        DISPLAY["Display results"]
    end
    
    subgraph "Termination"
        UNLOAD["unload_plugin() called"]
        UNREG["Unregister actions"]
        UNHOOK["Remove hooks"]
    end
    
    LOAD --> IMPORT
    IMPORT --> REGISTER
    REGISTER --> HOOK
    
    HOOK --> USER
    USER --> PROCESS
    PROCESS --> DISPLAY
    
    DISPLAY --> UNLOAD
    UNLOAD --> UNREG
    UNREG --> UNHOOK
```

Sources: [idapal.py:273-340]()

## Threading Model

aiDAPal uses a threaded model to ensure the IDA Pro UI remains responsive during LLM analysis:

1. Main UI thread for user interaction
2. Background thread for LLM API calls
3. UI requests to update the interface with results

### Threading Structure

```mermaid
sequenceDiagram
    participant Main as "Main IDA Thread"
    participant Handler as "Action Handler"
    participant BG as "Background Thread"
    participant API as "Ollama API"
    participant UI as "UI Thread"
    
    Main->>Handler: User action
    Handler->>BG: Start thread with async_call
    Main->>Main: Continue UI responsiveness
    
    BG->>API: Send request to Ollama
    API->>BG: Return response
    
    BG->>Main: execute_ui_requests()
    Main->>UI: Show results dialog
    UI->>Main: Apply changes if accepted
```

Sources: [idapal.py:112-134](), [idapal.py:234-235](), [idapal.py:266-267]()

## Integration Points

aiDAPal integrates with several IDA Pro subsystems:

1. **UI Integration** - Context menus in pseudocode and disassembly views
2. **Decompiler Integration** - Access to decompiled functions
3. **Database Integration** - Reading and updating function names, comments, and types
4. **API Integration** - Using IDA APIs for cross-references and function analysis

Sources: [idapal.py:1-9](), [idapal.py:315-330]()

---

