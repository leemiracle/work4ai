<!-- source: DeepWiki mcp.deepwiki.com · repo gaasedelen/tenet · page 4 Controllers · fetched 2026-11-16 -->

# Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/breakpoints.py](plugins/tenet/breakpoints.py)
- [plugins/tenet/context.py](plugins/tenet/context.py)
- [plugins/tenet/hex.py](plugins/tenet/hex.py)
- [plugins/tenet/registers.py](plugins/tenet/registers.py)

</details>



The Controllers module in Tenet implements the controller portion of the Model-View-Controller (MVC) architecture. Controllers serve as intermediaries between data models and UI views, managing application state, handling user interactions, and coordinating data flow between subsystems. This page documents the controller architecture, primary controller types, and their interactions within the Tenet trace analysis system.

For information about the central context object that manages these controllers, see [Plugin Context](#4.1).

## Controller Architecture Overview

Tenet implements a classic MVC pattern across its subsystems. Each major feature of the plugin has a dedicated controller that follows a consistent design pattern:

```mermaid
classDiagram
    class "BaseController" {
        +pctx: TenetContext
        +model: DataModel
        +view: View
        +dockable: DockableWindow
        +show()
        +hide()
        +attach_reader(reader)
        +detach_reader()
    }
    
    "BaseController" <|-- "BreakpointController"
    "BaseController" <|-- "RegisterController"
    "BaseController" <|-- "HexController"
    "HexController" <|-- "MemoryController"
    "HexController" <|-- "StackController"
    
    "TenetContext" --> "BreakpointController" : creates
    "TenetContext" --> "RegisterController" : creates
    "TenetContext" --> "MemoryController" : creates
    "TenetContext" --> "StackController" : creates
```

Sources: [plugins/tenet/context.py:47-67](), [plugins/tenet/breakpoints.py:27-148](), [plugins/tenet/registers.py:18-278](), [plugins/tenet/hex.py:18-216]()

### Controller Lifecycle and Pattern

All controllers in Tenet follow a common pattern with these key responsibilities:

1. **State Management**: Maintain the state of their respective subsystem
2. **UI Integration**: Create and manage UI components when needed
3. **Trace Interaction**: Connect to and process trace data
4. **Event Handling**: Process user interactions and system events
5. **Cross-Controller Communication**: Coordinate with other controllers

The typical controller lifecycle includes:

```mermaid
sequenceDiagram
    participant TC as "TenetContext"
    participant C as "Controller"
    participant M as "Model"
    participant V as "View"
    participant TR as "TraceReader"
    
    TC->>+C: initialize()
    C->>+M: initialize()
    M-->>-C: 
    C-->>-TC: 
    
    TC->>+C: load_trace()
    C->>+TR: attach_reader(reader)
    TR->>C: idx_changed(callback)
    TR-->>-C: 
    C-->>-TC: 
    
    TC->>+C: show_ui()
    C->>+V: create_view()
    V-->>-C: 
    C-->>-TC: 
    
    TR->>+C: idx_changed(new_idx)
    C->>+M: update_data()
    M-->>-C: 
    C->>+V: refresh()
    V-->>-C: 
    C-->>-TR: 
    
    TC->>+C: close_trace()
    C->>+TR: detach_reader()
    TR-->>-C: 
    C->>+V: hide()
    V-->>-C: 
    C-->>-TC: 
```

Sources: [plugins/tenet/context.py:136-232](), [plugins/tenet/registers.py:36-103](), [plugins/tenet/hex.py:37-103]()

## Central Context and Controller Creation

The `TenetContext` class serves as the central manager for all controllers. It creates and maintains references to each controller, providing them with access to shared resources and coordinating their interactions.

```mermaid
flowchart TD
    subgraph "TenetContext"
        direction LR
        core["core"]
        reader["reader (TraceReader)"]
        arch["arch (ArchAMD64/ArchX86)"]
    end
    
    subgraph "Controllers"
        direction TB
        bp["breakpoints (BreakpointController)"]
        reg["registers (RegisterController)"]
        mem["memory (MemoryController)"]
        stack["stack (StackController)"]
        trace["trace (TraceDock)"]
    end
    
    TenetContext -- "creates" --> Controllers
    reader -- "attaches to" --> bp
    reader -- "attaches to" --> reg
    reader -- "attaches to" --> mem
    reader -- "attaches to" --> stack
    reader -- "attaches to" --> trace
```

The controller initialization happens during `TenetContext` creation:

```python
# Controllers are initialized in the TenetContext constructor
self.breakpoints = BreakpointController(self)
self.trace = TraceDock(self)  # TODO: port this one to MVC pattern
self.stack = StackController(self)
self.memory = MemoryController(self)
self.registers = RegisterController(self)
```

Sources: [plugins/tenet/context.py:63-67]()

## Core Controller Types

### BreakpointController

The `BreakpointController` manages breakpoints within the trace navigation system. It supports four types of breakpoints:

1. **Execution Breakpoints**: Break on instruction execution at a specific address
2. **Read Breakpoints**: Break on memory reads from a specific address
3. **Write Breakpoints**: Break on memory writes to a specific address
4. **Access Breakpoints**: Break on any memory access (read or write) at a specific address

The controller maintains mappings of addresses to breakpoint objects and handles synchronization between the UI breakpoints and trace navigation.

```python
# Adding various types of breakpoints
def add_execution_breakpoint(self, address):
    self.model.bp_exec[address] = TraceBreakpoint(address, BreakpointType.EXEC)
    self.model._notify_breakpoints_changed()

def add_read_breakpoint(self, address, length=1):
    self.model.bp_read[address] = TraceBreakpoint(address, BreakpointType.READ, length)
    self.model._notify_breakpoints_changed()
```

Sources: [plugins/tenet/breakpoints.py:27-148](), [plugins/tenet/breakpoints.py:149-196]()

### RegisterController

The `RegisterController` manages the register view and related functionality. It tracks register values and changes, handles register-focused navigation, and supports CPU register inspection.

Key features include:
- Displaying current register values at a trace position
- Highlighting changed registers (both from single-stepping and navigation)
- Supporting register-focused navigation and breakpoints
- Providing an IDX shell for trace position commands

```python
# Handle trace position change events
def _idx_changed(self, idx):
    """
    The trace position has been changed.
    """
    self.model.idx = idx
    self.set_registers(
        self.reader.registers, 
        self.reader.trace.get_reg_delta(idx).keys()
    )
```

Sources: [plugins/tenet/registers.py:18-278](), [plugins/tenet/registers.py:280-376]()

### HexController and Derivatives

The `HexController` provides a generic implementation for hex dump views. Both the `MemoryController` and `StackController` extend this base class, specializing it for different memory regions:

1. **MemoryController**: Displays arbitrary memory regions
2. **StackController**: Specifically displays the stack memory region

The hex controller manages:
- Memory data display and formatting
- Memory navigation and seeking
- Copy operations for selected memory
- Memory breakpoints (read/write/access)

```python
# Navigation in memory views
def navigate(self, address):
    """
    Navigate the hex view to a given address.
    """
    if address < 0:
        address = 0

    last_visible_address = address + self.model.data_size
    if last_visible_address > 0xFFFFFFFFFFFFFFFF:
        last_visible_address = 0xFFFFFFFFFFFFFFFF

    self.model.address = address
    self.refresh_memory()
```

Sources: [plugins/tenet/hex.py:18-216](), [plugins/tenet/hex.py:217-305]()

## Controller Communication Patterns

Controllers in Tenet communicate through several mechanisms:

### 1. Direct References

Controllers maintain references to other controllers through the shared `TenetContext` object:

```python
# Example of a controller accessing another controller
def follow_in_dump(self, reg_name):
    """
    Follow a given register value in the memory dump.
    """
    address = self.model.registers[reg_name]
    self.pctx.memory.navigate(address)
```

### 2. Signal/Callback Pattern

Controllers use a signal/callback pattern for event notification:

```mermaid
flowchart LR
    subgraph "Emitter"
        event["Event Occurs"]
        notify["_notify_callback()"]
    end
    
    subgraph "Subscriber"
        register["register_callback()"]
        handler["Handle Event"]
    end
    
    event --> notify
    register -. "Registers" .-> Emitter
    notify --> handler
```

Example from the `BreakpointModel`:

```python
# Signal registration
def breakpoints_changed(self, callback):
    """
    Subscribe a callback for a breakpoint changed event.
    """
    register_callback(self._breakpoints_changed_callbacks, callback)

# Signal emission
def _notify_breakpoints_changed(self):
    """
    Notify listeners of a breakpoint changed event.
    """
    notify_callback(self._breakpoints_changed_callbacks)
```

Sources: [plugins/tenet/breakpoints.py:185-195](), [plugins/tenet/registers.py:365-376]()

### 3. TraceReader as Central Bus

The `TraceReader` serves as a central event bus for trace navigation events:

```python
# Subscribing to trace reader events in a controller
def attach_reader(self, reader):
    """
    Attach a trace reader to this controller.
    """
    self.reader = reader
    
    # attach trace reader signals to this controller / window
    reader.idx_changed(self._idx_changed)
    
    # directly call our event handler with the current idx
    self._idx_changed(reader.idx)
```

Sources: [plugins/tenet/registers.py:87-103](), [plugins/tenet/hex.py:87-103]()

## Integration with UI and Trace System

Controllers serve as the bridge between the trace data system and the UI. This integration follows a consistent pattern across different controllers:

```mermaid
flowchart TD
    subgraph "Disassembler Integration"
        direction LR
        dctx["DisassemblerContextAPI"]
        ui_hooks["UI Hooks"]
    end
    
    subgraph "Trace System"
        direction LR
        reader["TraceReader"]
        analysis["TraceAnalysis"]
    end
    
    subgraph "Controller Layer"
        direction TB
        bp_ctrl["BreakpointController"]
        reg_ctrl["RegisterController"]
        mem_ctrl["MemoryController"]
        stack_ctrl["StackController"]
    end
    
    subgraph "UI Layer"
        direction TB
        reg_view["RegisterView"]
        mem_view["HexView (Memory)"]
        stack_view["HexView (Stack)"]
        trace_view["TraceView"]
    end
    
    reader -- "events" --> Controller Layer
    Controller Layer -- "updates" --> UI Layer
    UI Layer -- "events" --> Controller Layer
    Controller Layer -- "queries" --> reader
    Disassembler Integration -- "events" --> Controller Layer
    Controller Layer -- "commands" --> Disassembler Integration
```

### Controller UI Lifecycle

Controllers follow a consistent pattern for managing UI components:

1. **Lazy Initialization**: UI components are only created when needed
2. **Show/Hide Management**: Controllers handle showing and positioning UI windows
3. **UI Cleanup**: Controllers properly clean up UI resources when detached

```python
def show(self, target=None, position=0):
    """
    Make the window attached to this controller visible.
    """
    # if there is no Qt (eg, our UI framework...) then there is no UI
    if not QT_AVAILABLE:
        return

    # the UI has already been created, and is also visible. nothing to do
    if (self.dockable and self.dockable.visible):
        return

    # Create view and dockable window if needed
    self.view = RegisterView(self, self.model)
    new_dockable = DockableWindow("CPU Registers", self.view)
    
    # Position window appropriately
    if self.dockable:
        new_dockable.copy_dock_position(self.dockable)
    elif (target or position):
        new_dockable.set_dock_position(target, position)

    # make the dockable/widget visible
    self.dockable = new_dockable
    self.dockable.show()
```

Sources: [plugins/tenet/registers.py:36-71](), [plugins/tenet/hex.py:37-71]()

## Controller Interaction Table

This table summarizes the primary interactions between controllers:

| Controller | Interacts With | Interaction Type | Purpose |
|------------|----------------|------------------|---------|
| TenetContext | All Controllers | Creation, Management | Creates and coordinates all controllers |
| BreakpointController | TraceReader | Navigation | Navigates trace based on breakpoints |
| RegisterController | MemoryController | Navigation | "Follow in dump" feature - follow register value in memory |
| RegisterController | BreakpointController | Event Subscription | Updates when breakpoints change |
| MemoryController | BreakpointController | Event Subscription | Updates display when memory breakpoints change |
| StackController | BreakpointController | Event Subscription | Updates display when stack breakpoints change |

Sources: [plugins/tenet/context.py:136-232](), [plugins/tenet/registers.py:146-152](), [plugins/tenet/breakpoints.py:27-148]()

## Summary

Controllers in Tenet implement a clean MVC architecture that separates concerns between data management, business logic, and UI presentation. By following consistent patterns for lifecycle management, UI integration, and inter-component communication, the system achieves good separation of concerns while ensuring coordinated behavior across subsystems.

The controller architecture enables flexible navigation through execution traces using various reference points (code addresses, memory addresses, register values) while maintaining consistent state across all views.

Sources: [plugins/tenet/context.py:43-67](), [plugins/tenet/breakpoints.py:27-148](), [plugins/tenet/registers.py:18-278](), [plugins/tenet/hex.py:18-216]()

---

