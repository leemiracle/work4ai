<!-- source: DeepWiki mcp.deepwiki.com · repo atredispartners/aidapal · page 6 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aidapal_context/context.py](aidapal_context/context.py)
- [aidapal_helpers/context_juicer.py](aidapal_helpers/context_juicer.py)
- [idapal.py](idapal.py)
- [idapal_qt_interface.py](idapal_qt_interface.py)

</details>



This guide provides technical information for developers who want to extend or modify the aiDAPal plugin. It focuses on the internal architecture, extension points, and development approaches. For information about using the plugin as an end user, see the [User Guide](#5).

## Architecture Overview

aiDAPal is structured as a modular IDA Pro plugin with several key components that interact with each other to provide LLM-assisted reverse engineering capabilities.

```mermaid
graph TD
    A["idapal.py"] --> B["Core Plugin Functions"]
    A --> C["IDA Integration Hooks"]
    A --> D["Action Handlers"]
    A --> E["Ollama API Interface"]
    
    F["idapal_qt_interface.py"] --> G["UI Components"]
    G --> G1["aiDAPalUIForm"]
    G --> G2["FunctionNameWidget"]
    G --> G3["CommentWidget"]
    G --> G4["VariableWidget"]
    
    H["aidapal_context"] --> I["Context Class"]
    I --> I1["Context Management"]
    I --> I2["Comment Block Formatting"]
    
    J["aidapal_helpers"] --> K["context_juicer"]
    K --> K1["Data Reference Extraction"]
    
    A --> F
    A --> H
    A --> J
```

Sources: [idapal.py:1-340](), [idapal_qt_interface.py:1-295](), [aidapal_context/context.py:1-62](), [aidapal_helpers/context_juicer.py:1-119]()

## Component Responsibilities

Each component in the aiDAPal system has specific responsibilities:

| Component | File | Primary Responsibility |
|-----------|------|------------------------|
| Core Plugin | idapal.py | Entry point, IDA integration, LLM communication |
| UI System | idapal_qt_interface.py | Results display, user interaction, changes application |
| Context System | aidapal_context/context.py | Managing contextual information for LLM queries |
| Helper System | aidapal_helpers/context_juicer.py | Extracting data references and other analysis information |

Sources: [idapal.py:1-340](), [idapal_qt_interface.py:1-295](), [aidapal_context/context.py:1-62](), [aidapal_helpers/context_juicer.py:1-119]()

## Control Flow

This diagram illustrates the control flow for a typical analysis operation in aiDAPal:

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant Handler as "Action Handler"
    participant Thread as "Worker Thread"
    participant Context as "Context System"
    participant Ollama as "Ollama API"
    participant UI as "aiDAPalUIForm"
    participant IDADb as "IDA Database"
    
    User->>IDA: Select menu option
    IDA->>Handler: activate()
    Handler->>Handler: Extract function/selection/data
    Handler->>Context: Get context for query
    Handler->>Thread: Launch async processing
    Thread->>Ollama: Send query to LLM
    Ollama->>Thread: Return analysis results
    Thread->>UI: Display results form
    UI->>User: Show suggested changes
    User->>UI: Accept/reject changes
    UI->>IDADb: Apply accepted changes
    UI->>IDA: Refresh view
```

Sources: [idapal.py:52-64](), [idapal.py:112-130](), [idapal.py:206-269](), [idapal_qt_interface.py:152-284]()

## Extension Points

aiDAPal provides several extension points for developers to customize or add functionality.

### Adding New Models

The plugin supports multiple language models through Ollama. To add a new model:

1. Add the model name to the `models` list in [idapal.py:28]()
2. Ensure the model is properly configured in Ollama
3. The plugin automatically creates menu entries for all models in the list

```mermaid
graph TD
    A["models = ['aidapal']"] --> B["Add New Model Name"]
    B --> C["Plugin Registration"]
    C --> D["Menu Registration"]
    D --> E["New Model Available in Menu"]
```

Sources: [idapal.py:28](), [idapal.py:275-312]()

### Adding Custom Context

To provide additional context to the LLM:

1. Use the global `aidapal_manual_juice` array and `aidapal_add_context()` function to add custom information
2. Extend the `context_juicer.py` file to extract additional information types

```mermaid
graph LR
    A["aidapal_add_context()"] --> B["aidapal_manual_juice"]
    B --> C["get_function_data_ref_comments()"]
    C --> D["context_block + manual_juice"]
    D --> E["LLM Query"]
```

Sources: [idapal.py:35-50](), [idapal.py:185-203](), [aidapal_context/context.py:1-62]()

### Creating Custom Analysis Handlers

To add new types of analysis:

1. Create a new handler class extending `ida_kernwin.action_handler_t`
2. Register the new action with IDA Pro
3. Add the action to the appropriate context menus

Example structure for a new handler:

```mermaid
classDiagram
    class ida_kernwin.action_handler_t {
        +activate(ctx)
        +update(ctx)
    }
    
    class NewAnalysisHandler {
        -model: string
        +__init__(model)
        +activate(ctx)
        +update(ctx)
    }
    
    ida_kernwin.action_handler_t <|-- NewAnalysisHandler
```

Sources: [idapal.py:206-239](), [idapal.py:241-271](), [idapal.py:275-312]()

## UI System

The UI system is built using Qt widgets within IDA Pro's plugin framework.

### UI Components Hierarchy

```mermaid
graph TD
    A["ida_kernwin.PluginForm"] --> B["aiDAPalUIForm"]
    B --> C["Parent QWidget"]
    C --> D["QVBoxLayout"]
    D --> E["FunctionNameWidget"]
    D --> F["CommentWidget"]
    D --> G["VariableWidget"]
    D --> H["Accept/Cancel Buttons"]
    
    E --> E1["QGroupBox"]
    E1 --> E2["QHBoxLayout"]
    E2 --> E3["QCheckBox"]
    E2 --> E4["QLabel (function name)"]
    
    F --> F1["QGroupBox"]
    F1 --> F2["QHBoxLayout"]
    F2 --> F3["QCheckBox"]
    F2 --> F4["QScrollArea with QLabel"]
    
    G --> G1["QGroupBox"]
    G1 --> G2["QVBoxLayout"]
    G2 --> G3["QScrollArea"]
    G3 --> G4["QWidget with QGridLayout"]
    G4 --> G5["Multiple QFrame widgets"]
    G5 --> G6["QHBoxLayout with elements"]
```

Sources: [idapal_qt_interface.py:20-151](), [idapal_qt_interface.py:152-287]()

### UI Result Processing

The UI system collects user decisions and applies them to the IDA Pro database:

1. Function name updates via `ida_name.set_name()`
2. Comment updates via `ida_funcs.set_func_cmt()` or `ida_bytes.set_cmt()`
3. Variable renaming via `ida_hexrays.rename_lvar()`

Sources: [idapal_qt_interface.py:225-275]()

## Ollama API Integration

aiDAPal communicates with Ollama using HTTP requests to send prompts and receive responses.

```mermaid
sequenceDiagram
    participant Plugin as "idapal.py"
    participant API as "Ollama API"
    participant LLM as "Language Model"
    
    Plugin->>API: POST /api/generate
    Note over Plugin,API: JSON payload with model, prompt, and format
    API->>LLM: Process prompt
    LLM->>API: Generate response
    API->>Plugin: Return JSON response
    Plugin->>Plugin: Parse JSON response
```

Sources: [idapal.py:52-64](), [idapal.py:30]()

## Development Workflow

When developing extensions for aiDAPal, follow this workflow:

1. Modify the relevant parts of the codebase
2. Place the updated files in IDA Pro's plugins directory
3. Restart IDA Pro or reload the plugin
4. Test the changes with various binary samples

### Debugging Tips

- Enable debug logging with `logging.basicConfig(level=logging.DEBUG)`
- Use `logging.debug()` statements to trace execution
- The IDA Pro Output window displays log messages
- Use IDA Pro's script interpreter for testing small changes

Sources: [idapal.py:22-25](), [aidapal_context/context.py:1-4](), [aidapal_helpers/context_juicer.py:1-8]()

## Example: Adding Custom Analysis Type

Here's an example of adding a new analysis type for analyzing structure members:

1. Create a new handler class in idapal.py:

```python
class StructureAnalysisHandler(ida_kernwin.action_handler_t):
    model = ''
    def __init__(self, model):
        self.model = model
        ida_kernwin.action_handler_t.__init__(self)
    
    def activate(self, ctx):
        cur_addr = idaapi.get_screen_ea()
        # Extract structure information
        # Send to LLM for analysis
        # Display results
        
    def update(self, ctx):
        return ida_kernwin.AST_ENABLE_ALWAYS
```

2. Register the action and add it to context menus following the pattern in [idapal.py:275-312]()

Sources: [idapal.py:206-271]()

## Best Practices

When extending aiDAPal, consider these best practices:

1. **Asynchronous Processing**: Use threading for time-consuming operations to keep the UI responsive
2. **Error Handling**: Implement proper error handling and logging
3. **Context Management**: Use the existing context system rather than creating custom solutions
4. **UI Consistency**: Follow the existing UI patterns for consistency
5. **IDA API Usage**: Use IDA's API functions rather than direct database manipulation

Sources: [idapal.py:112-130](), [idapal.py:52-64](), [idapal_qt_interface.py:152-284]()

## Plugin Loading and Unloading

aiDAPal registers with IDA Pro when loaded and cleans up when unloaded:

```mermaid
graph TD
    A["Plugin Loaded"] --> B["Register Models"]
    B --> C["Register Actions"]
    C --> D["Install UI Hooks"]
    
    E["Plugin Unloaded"] --> F["Unregister Actions"]
    F --> G["Unhook UI Hooks"]
```

Sources: [idapal.py:275-330](), [idapal.py:332-339]()

## Further Development

To further enhance aiDAPal, consider:

1. Supporting additional LLM backends beyond Ollama
2. Adding batch processing capabilities for multiple functions
3. Implementing custom prompt templates for specific analysis tasks
4. Creating persistent configuration options for user preferences
5. Adding support for collaborative analysis with shared context