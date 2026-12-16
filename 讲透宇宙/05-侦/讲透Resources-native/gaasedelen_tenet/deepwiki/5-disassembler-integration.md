<!-- source: DeepWiki mcp.deepwiki.com · repo gaasedelen/tenet · page 5 Disassembler Integration · fetched 2026-11-16 -->

# Disassembler Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/integration/api/api.py](plugins/tenet/integration/api/api.py)
- [plugins/tenet/integration/ida_integration.py](plugins/tenet/integration/ida_integration.py)

</details>



This document provides a comprehensive overview of Tenet's disassembler integration architecture. It explains how Tenet interfaces with disassemblers like IDA Pro, the abstraction layer that enables potential multi-platform support, and the specific integration points with IDA Pro's UI and event systems. For specific details about IDA Pro integration, see [IDA Pro Integration](#5.1).

## Disassembler Integration Architecture

Tenet is designed with a layered architecture that separates core functionality from disassembler-specific implementations. This design allows the plugin to remain largely disassembler-agnostic, with potential support for multiple platforms through the abstract API layer.

```mermaid
graph TD
    subgraph "Tenet Core"
        TenetCore["TenetCore"]
        TenetContext["TenetContext"]
        Subsystems["Subsystems<br/>(Controllers, UI, etc.)"]
    end
    
    subgraph "Integration Layer"
        DisAPI["DisassemblerCoreAPI<br/>(Abstract)"]
        DisCtxAPI["DisassemblerContextAPI<br/>(Abstract)"]
        IDAIntegration["TenetIDA<br/>(IDA Implementation)"]
        IDAHooks["IDA Hooks<br/>(DbgHooks, UIHooks)"]
    end
    
    subgraph "Disassembler"
        IDA["IDA Pro"]
    end
    
    TenetCore --> DisAPI
    TenetContext --> Subsystems
    TenetCore --> TenetContext
    
    DisAPI --> IDAIntegration
    DisCtxAPI --> IDAIntegration
    IDAIntegration --> IDAHooks
    IDAHooks --> IDA
    IDAIntegration --> TenetCore
```

Sources: [plugins/tenet/integration/ida_integration.py:27-31](), [plugins/tenet/integration/api/api.py:28-31]()

## Abstract Disassembler API

Tenet employs an abstraction layer to decouple its core functionality from specific disassembler implementations. This abstraction is defined through two primary abstract classes:

```mermaid
classDiagram
    class DisassemblerCoreAPI {
        <<abstract>>
        +NAME: string
        +version_major()
        +version_minor()
        +version_patch()
        +headless()
        +execute_read()
        +execute_write()
        +execute_ui()
        +get_disassembler_user_directory()
        +get_disassembly_background_color()
        +message()
        +create_dockable()
    }
    
    class DisassemblerContextAPI {
        <<abstract>>
        +busy: bool
        +is_64bit()
        +get_current_address()
        +get_database_directory()
        +get_function_addresses()
        +get_function_name_at()
        +navigate()
    }
    
    class TenetIDA {
        +hook()
        +unhook()
        +get_context()
        +_install_actions()
        +_breakpoint_changed_hook()
        +_render_lines()
    }
    
    DisassemblerCoreAPI <|-- TenetIDA
```

The abstraction layer provides:

1. **Core API** - Universal operations like threading, UI synchronization, and platform features
2. **Context API** - Database-specific operations like navigation, address resolution, and function management

Sources: [plugins/tenet/integration/api/api.py:28-326]()

## IDA Pro Integration Implementation

The current implementation focuses on IDA Pro integration through the `TenetIDA` class, which inherits from `TenetCore` and implements the abstract disassembler API.

| Component | Purpose |
|-----------|---------|
| `TenetIDA` | Main integration class that extends `TenetCore` |
| `IDACtxEntry` | Helper for integrating with IDA's action system |
| `DbgHooks` | Debugger event hooks for breakpoint changes |
| `UIHooks` | UI event hooks for rendering and context menus |

### Key Integration Points

1. **Plugin Context Management**: The integration layer maintains a global context for IDA Pro sessions, as IDA can only have one binary open at a time.

   ```python
   def get_context(self, dctx, startup=True):
       assert dctx is IDA_GLOBAL_CTX
       # ...
       if dctx not in self.contexts:
           pctx = TenetContext(self, dctx)
           # ...
       return self.contexts[dctx]
   ```

2. **UI Action Registration**: The integration adds custom actions to IDA's menu system.

3. **Event Hooks**: Tenet hooks into IDA's event system to intercept user interactions.

Sources: [plugins/tenet/integration/ida_integration.py:89-116](), [plugins/tenet/integration/ida_integration.py:128-286]()

## Event Handling System

Tenet integrates with IDA's event system via hooks that capture and process user interactions:

```mermaid
graph TD
    subgraph "IDA Events"
        Breakpoint["Breakpoint Events"]
        UIEvents["UI Events"]
        Popup["Context Menu Events"]
        Rendering["Line Rendering Events"]
    end
    
    subgraph "Hook Implementations"
        DbgHooks["DbgHooks"]
        UIHooks["UIHooks"]
    end
    
    subgraph "Event Processing"
        TenetIDA["TenetIDA"]
        BreakpointHandler["_breakpoint_changed_hook"]
        PopupHandler["_popup_hook"]
        RenderHandler["_render_lines"]
    end
    
    subgraph "Tenet Core"
        Callbacks["Event Callbacks"]
        TraceNav["Trace Navigation"]
        Highlighting["Code Highlighting"]
    end
    
    Breakpoint --> DbgHooks
    UIEvents --> UIHooks
    Popup --> UIHooks
    Rendering --> UIHooks
    
    DbgHooks --> BreakpointHandler
    UIHooks -- "popup events" --> PopupHandler
    UIHooks -- "rendering events" --> RenderHandler
    
    BreakpointHandler --> Callbacks
    PopupHandler --> Callbacks
    RenderHandler --> Highlighting
    
    Callbacks --> TraceNav
```

Sources: [plugins/tenet/integration/ida_integration.py:292-472](), [plugins/tenet/integration/ida_integration.py:515-525]()

## UI Integration

Tenet integrates with IDA's UI through several mechanisms:

1. **Menu Entries**: Custom actions in IDA's menus for trace navigation and loading.

2. **Context Menus**: Navigation options in the right-click menu:
   - Go to next execution
   - Go to previous execution
   - Go to first execution
   - Go to final execution

3. **Visual Highlighting**: Code highlighting for execution paths:
   ```
   _highlight_disassesmbly() applies visual highlighting to show:
   - Current execution point
   - Forward execution trail
   - Backward execution trail
   ```

4. **Custom Icons**: For navigation actions:
   ```python
   icon_data = self.palette.gen_arrow_icon(self.palette.arrow_next, 0)
   self._icon_id_next_execution = ida_kernwin.load_custom_icon(data=icon_data)
   ```

Sources: [plugins/tenet/integration/ida_integration.py:118-127](), [plugins/tenet/integration/ida_integration.py:311-390](), [plugins/tenet/integration/ida_integration.py:402-472]()

## Callback System

Tenet implements a callback registration system to handle events from IDA:

```mermaid
graph LR
    subgraph "IDA Events"
        BPEvent["IDA Breakpoint Change"]
    end
    
    subgraph "TenetIDA"
        BPHandler["_breakpoint_changed_hook"]
        BPNotify["_notify_ui_breakpoint_changed"]
    end
    
    subgraph "Callback System"
        Registration["ui_breakpoint_changed"]
        Callbacks["_ui_breakpoint_changed_callbacks"]
    end
    
    subgraph "Tenet Components"
        Subscriber1["Subscriber Component"]
        Subscriber2["Subscriber Component"]
    end
    
    BPEvent --> BPHandler
    BPHandler --> BPNotify
    BPNotify --> Callbacks
    
    Subscriber1 -- "register" --> Registration
    Subscriber2 -- "register" --> Registration
    Registration --> Callbacks
    
    Callbacks -- "notify" --> Subscriber1
    Callbacks -- "notify" --> Subscriber2
```

This callback system allows Tenet components to respond to disassembler events without tight coupling.

Sources: [plugins/tenet/integration/ida_integration.py:477-481](), [plugins/tenet/integration/ida_integration.py:296-308]()

## Extending to Other Disassemblers

While Tenet currently focuses on IDA Pro, its architecture supports extension to other disassemblers:

1. Implement the abstract `DisassemblerCoreAPI` and `DisassemblerContextAPI` classes
2. Create appropriate hook mechanisms for the target disassembler
3. Map disassembler-specific events to Tenet's event system

The abstract API classes document requirements for supporting new disassemblers:

```
"By subclassing the templated classes below, the plugin can support other 
disassembler plaforms relatively easily. at the moment, implementing these
subclasses is ~50% of the work that is required to add support for this 
plugin to any given interactive disassembler."
```

Sources: [plugins/tenet/integration/api/api.py:8-26]()

## Summary

Tenet's disassembler integration:

1. Uses an abstract API layer to separate core functionality from disassembler-specific code
2. Implements IDA Pro integration through the `TenetIDA` class
3. Hooks into IDA's event system for UI interaction and visual enhancements
4. Provides a callback system for internal components to react to disassembler events
5. Supports extension to other disassemblers through the abstraction layer

The design prioritizes clean separation of concerns, making the codebase maintainable and extensible while providing a seamless integration with the host disassembler.

---

