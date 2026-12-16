<!-- source: DeepWiki mcp.deepwiki.com · repo igogo-x86/HexRaysPyTools · page 8 Extending HexRaysPyTools · fetched 2026-11-16 -->

# Extending HexRaysPyTools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/api.py](HexRaysPyTools/api.py)
- [HexRaysPyTools/callbacks/__init__.py](HexRaysPyTools/callbacks/__init__.py)
- [HexRaysPyTools/callbacks/actions.py](HexRaysPyTools/callbacks/actions.py)
- [HexRaysPyTools/callbacks/form_requests.py](HexRaysPyTools/callbacks/form_requests.py)
- [HexRaysPyTools/callbacks/guess_allocation.py](HexRaysPyTools/callbacks/guess_allocation.py)
- [HexRaysPyTools/callbacks/virtual_table_creation.py](HexRaysPyTools/callbacks/virtual_table_creation.py)

</details>



## Introduction

This page provides technical documentation for developers who want to extend HexRaysPyTools with new functionality. HexRaysPyTools is designed with extensibility in mind, offering several systems for adding new features without modifying the core codebase. This document focuses on the extension architecture, action system, callback system, and patterns for traversing and analyzing decompiler output.

For information about using the existing features of HexRaysPyTools, see [Overview](#1).

Sources: [HexRaysPyTools/callbacks/__init__.py:1-17]()

## Extension Architecture Overview

HexRaysPyTools provides several mechanisms for extending functionality:

1. **Action System**: Integrates with IDA Pro's action framework to add new menu items and keyboard shortcuts
2. **Callback System**: Hooks into Hex-Rays decompiler events to perform custom operations
3. **Visitor Pattern**: Provides traversal mechanisms for analyzing decompiled code
4. **API Classes**: Offers utility classes for structure and class reconstruction

The following diagram illustrates the extension architecture:

```mermaid
flowchart TD
    subgraph "Extension Architecture"
        A["ActionManager"] --> B["Action Registration"]
        A --> C["Popup Menu Integration"]
        
        D["CallbackManager"] --> E["Hex-Rays Events"]
        D --> F["IDA Events"]
        
        G["Visitor Classes"] --> H["Code Traversal"]
        G --> I["Object Analysis"]
        
        J["API Classes"] --> K["Structure Creation"]
        J --> L["Class Reconstruction"]
    end
    
    subgraph "Extension Points"
        M["New Actions"]
        N["Custom Callbacks"]
        O["Specialized Visitors"]
        P["New UI Components"]
    end
    
    B --> M
    C --> M
    E --> N
    F --> N
    H --> O
    I --> O
    K --> P
    L --> P
```

Sources: [HexRaysPyTools/callbacks/actions.py:1-92](), [HexRaysPyTools/callbacks/__init__.py:1-17]()

## Action System

The action system allows developers to add new menu items and keyboard shortcuts to IDA Pro's interface. Actions are registered with IDA Pro's action service and can appear in popup menus or be triggered via hotkeys.

### Action Classes Hierarchy

```mermaid
classDiagram
    class idaapi_action_handler_t {
        +activate(ctx)
        +update(ctx)
    }
    
    class Action {
        +String name
        +String description
        +String hotkey
        +activate(ctx)
        +update(ctx)
    }
    
    class HexRaysPopupAction {
        +activate(ctx)
        +check(hx_view)
        +update(ctx)
    }
    
    idaapi_action_handler_t <|-- Action
    Action <|-- HexRaysPopupAction
```

### Creating a New Action

To create a new action:

1. Subclass `Action` or `HexRaysPopupAction`
2. Implement the required methods
3. Register the action with the `action_manager`

The key methods to implement are:

- `activate(ctx)`: Executed when the action is triggered
- `update(ctx)`: Determines whether the action should be enabled
- `check(hx_view)`: For popup actions, determines whether to show the action in the context menu

Example from the codebase:

```
class CreateVtable(actions.Action):
    description = "Create Virtual Table"
    hotkey = "V"

    def __init__(self):
        super(CreateVtable, self).__init__()

    @staticmethod
    def check(ea):
        return ea != idaapi.BADADDR and VirtualTable.check_address(ea)

    def activate(self, ctx):
        ea = ctx.cur_ea
        if self.check(ea):
            vtable = VirtualTable(0, ea)
            vtable.import_to_structures(True)

    def update(self, ctx):
        if ctx.widget_type == idaapi.BWN_DISASM:
            if self.check(ctx.cur_ea):
                idaapi.attach_action_to_popup(ctx.widget, None, self.name)
                return idaapi.AST_ENABLE
            idaapi.detach_action_from_popup(ctx.widget, self.name)
            return idaapi.AST_DISABLE
        return idaapi.AST_DISABLE_FOR_WIDGET
```

Sources: [HexRaysPyTools/callbacks/actions.py:6-92](), [HexRaysPyTools/callbacks/virtual_table_creation.py:1-35]()

## Callback System

The callback system allows hooking into Hex-Rays decompiler events and IDA Pro events. This enables execution of custom code in response to user actions or system events.

### Callback Architecture

```mermaid
flowchart TD
    subgraph "Callback System"
        A["CallbackManager"] --> B["register()"]
        A --> C["unregister()"]
        A --> D["handle_event()"]
        
        E["HexRaysEventHandler"] --> F["handle()"]
        
        G["HexRaysPopupRequestHandler"] --> H["handle()"]
    end
    
    I["Hex-Rays Event"] --> D
    D --> F
    
    J["Popup Menu Event"] --> D
    D --> H
```

### Event Types

HexRaysPyTools primarily hooks into these Hex-Rays events:

- `hxe_populating_popup`: When right-click menu is being populated
- `hxe_maturity`: When decompilation reaches a certain stage
- Other events defined in `idaapi.hxe_*` constants

### Creating a Custom Handler

To create a custom event handler:

1. Subclass `HexRaysEventHandler`
2. Implement the `handle(event, *args)` method
3. Register the handler with `hx_callback_manager`

Example from the codebase:

```
class HexRaysPopupRequestHandler(HexRaysEventHandler):
    """
    This is wrapper around HexRaysPopupAction which allows to dynamically decide whether to add Action to popup
    menu or not.
    Register this in CallbackManager.
    """
    def __init__(self, action):
        super(HexRaysPopupRequestHandler, self).__init__()
        self.__action = action

    def handle(self, event, *args):
        form, popup, hx_view = args
        if self.__action.check(hx_view):
            idaapi.attach_action_to_popup(form, popup, self.__action.name, None)
        return 0
```

Sources: [HexRaysPyTools/callbacks/actions.py:78-92]()

## Visitor Pattern for Code Traversal

HexRaysPyTools provides a set of visitor classes for traversing and analyzing decompiled code (ctree). These visitors make it easier to find and manipulate code patterns.

### Visitor Classes Hierarchy

```mermaid
classDiagram
    class idaapi_ctree_parentee_t {
        +apply_to(item, parent)
        +visit_expr(cexpr)
        +leave_expr(cexpr)
    }
    
    class ObjectVisitor {
        +process()
        +set_callbacks()
        +_manipulate(cexpr, obj)
    }
    
    class ObjectDownwardsVisitor {
        +visit_expr(cexpr)
        +leave_expr(cexpr)
    }
    
    class ObjectUpwardsVisitor {
        +visit_expr(cexpr)
        +leave_expr(cexpr)
        +process()
    }
    
    class RecursiveObjectVisitor {
        +process()
        +_recursive_process()
        +_check_call(cexpr)
    }
    
    class RecursiveObjectDownwardsVisitor {
        +_check_call(cexpr)
        +_recursive_process()
    }
    
    class RecursiveObjectUpwardsVisitor {
        +_check_call(cexpr)
        +_recursive_process()
    }
    
    idaapi_ctree_parentee_t <|-- ObjectVisitor
    ObjectVisitor <|-- ObjectDownwardsVisitor
    ObjectVisitor <|-- ObjectUpwardsVisitor
    ObjectVisitor <|-- RecursiveObjectVisitor
    RecursiveObjectVisitor <|-- RecursiveObjectDownwardsVisitor
    RecursiveObjectVisitor <|-- RecursiveObjectUpwardsVisitor
```

### Visitor Types

- **ObjectVisitor**: Base class for traversing ctree
- **ObjectDownwardsVisitor**: Traverses assignments to track where values go
- **ObjectUpwardsVisitor**: Traverses assignments to track where values come from
- **RecursiveObjectVisitor**: Follows cross-function boundaries
- **RecursiveObjectDownwardsVisitor**: Follows values across function calls
- **RecursiveObjectUpwardsVisitor**: Follows values through call chains

### Creating a Custom Visitor

To create a custom visitor:

1. Subclass one of the visitor classes
2. Override the `_manipulate(cexpr, obj)` method
3. Optionally override other methods like `process()`, `visit_expr()`, etc.

Example from the codebase:

```
class _GuessAllocationVisitor(api.RecursiveObjectUpwardsVisitor):
    def __init__(self, cfunc, obj):
        super(_GuessAllocationVisitor, self).__init__(cfunc, obj, skip_after_object=True)
        self._data = []

    def _manipulate(self, cexpr, obj):
        if obj.id == api.SO_LOCAL_VARIABLE:
            parent = self.parent_expr()
            if parent.op == idaapi.cot_asg:
                alloc_obj = api.MemoryAllocationObject.create(self._cfunc, self.parent_expr().y)
                if alloc_obj:
                    self._data.append([alloc_obj.ea, obj.name, self._get_line(), "HEAP"])
            elif self.parent_expr().op == idaapi.cot_ref:
                self._data.append([helper.find_asm_address(cexpr, self.parents), obj.name, self._get_line(), "STACK"])
        elif obj.id == api.SO_GLOBAL_OBJECT:
            self._data.append([helper.find_asm_address(cexpr, self.parents), obj.name, self._get_line(), "GLOBAL"])

    def _finish(self):
        chooser = _StructAllocChoose(self._data)
        chooser.Show(False)
```

Sources: [HexRaysPyTools/api.py:211-580](), [HexRaysPyTools/callbacks/guess_allocation.py:24-44]()

## Creating UI Components

HexRaysPyTools provides mechanisms for creating custom UI components, such as dialogs, choosers, and forms.

### Common UI Components

- **Choose Dialogs**: For displaying lists of items
- **Forms**: For user input and displaying data
- **Graph Views**: For visualizing relationships

### UI Component Creation Process

```mermaid
sequenceDiagram
    participant A as "Developer Code"
    participant B as "Action Class"
    participant C as "Form/Dialog Class"
    participant D as "IDA Pro UI"
    
    A->>B: Register action
    B->>A: Action triggered
    A->>C: Create form/dialog
    C->>D: Show()
    D->>C: User interaction
    C->>A: Process result
```

Example from the codebase:

```
class ShowStructureBuilder(actions.HexRaysPopupAction):
    description = "Show Structure Builder"
    hotkey = "Alt+F8"

    def __init__(self):
        super(ShowStructureBuilder, self).__init__()

    def check(self, hx_view):
        return True

    def activate(self, ctx):
        tform = idaapi.find_widget("Structure Builder")
        if tform:
            idaapi.activate_widget(tform, True)
        else:
            StructureBuilder(cache.temporary_structure).Show()

    def update(self, ctx):
        return idaapi.AST_ENABLE_ALWAYS
```

Sources: [HexRaysPyTools/callbacks/form_requests.py:63-84]()

## Extension Workflow

The following diagram illustrates the complete workflow for extending HexRaysPyTools with a new feature:

```mermaid
flowchart TD
    A["1. Create Action Class"] --> B["2. Implement Activation Logic"]
    B --> C["3. Register with ActionManager"]
    
    D["1. Create Event Handler"] --> E["2. Implement Handle Method"]
    E --> F["3. Register with CallbackManager"]
    
    G["1. Create Visitor Class"] --> H["2. Implement Manipulation Logic"]
    H --> I["3. Create Action to Launch Visitor"]
    
    J["1. Define UI Component"] --> K["2. Connect to Data Model"]
    K --> L["3. Create Action to Show UI"]
    
    subgraph "Extension Types"
        A
        D
        G
        J
    end
    
    subgraph "Implementation"
        B
        E
        H
        K
    end
    
    subgraph "Registration"
        C
        F
        I
        L
    end
```

### Typical Extension Implementation Steps

1. **Identify the extension point**:
   - Menu action
   - Context menu
   - Keyboard shortcut
   - Automatic analysis
   
2. **Choose the appropriate class to extend**:
   - `Action` or `HexRaysPopupAction` for UI interactions
   - `HexRaysEventHandler` for event responses
   - One of the visitor classes for code analysis
   
3. **Implement the required methods**:
   - `activate()` for actions
   - `handle()` for event handlers
   - `_manipulate()` for visitors
   
4. **Register with the appropriate manager**:
   - `action_manager.register(your_action)`
   - `hx_callback_manager.register(event_type, your_handler)`

5. **Test your extension**

Sources: [HexRaysPyTools/callbacks/actions.py:6-92](), [HexRaysPyTools/callbacks/form_requests.py:10-84](), [HexRaysPyTools/callbacks/guess_allocation.py:46-65]()

## Complete Extension Example

The table below outlines the components you would typically create for a new feature:

| Component | Purpose | Base Class | Key Methods |
|-----------|---------|------------|-------------|
| Action | UI entry point | `HexRaysPopupAction` | `activate()`, `check()` |
| Visitor | Code analysis | `RecursiveObjectDownwardsVisitor` | `_manipulate()`, `_finish()` |
| UI Component | Result display | `MyChoose` or `Form` | `OnGetLine()`, `OnSelectLine()` |

The `guess_allocation.py` file provides a complete example of this pattern:

1. `GuessAllocation` class (action)
2. `_GuessAllocationVisitor` class (visitor)
3. `_StructAllocChoose` class (UI component)

When the user triggers the action, the visitor analyzes the code and populates data, which is then displayed in the chooser dialog.

Sources: [HexRaysPyTools/callbacks/guess_allocation.py:1-65]()

## Best Practices

1. **Use existing abstractions**:
   - Use the visitor pattern for code traversal
   - Use the action system for UI integration
   - Use the callback system for event handling

2. **Maintain separation of concerns**:
   - Actions should handle user interaction
   - Visitors should handle code analysis
   - UI components should handle data display

3. **Leverage the API**:
   - Use the `ScanObject` hierarchy for type information
   - Use the helper functions for common operations

4. **Follow naming conventions**:
   - Actions should have descriptive names
   - Include a clear description and hotkey if applicable
   - Use consistent class naming

5. **Handle errors gracefully**:
   - Check for `None` values
   - Validate input before processing
   - Provide feedback to the user

Sources: [HexRaysPyTools/api.py:13-185](), [HexRaysPyTools/callbacks/virtual_table_creation.py:1-35]()

## Related Pages

- [Callback System](#8.1) - Detailed information about the callback system
- [Action Management](#8.2) - Detailed information about the action system
- [Structure Reconstruction](#3) - Learn about the structure reconstruction system
- [Class Reconstruction](#4) - Learn about the class reconstruction system

---

