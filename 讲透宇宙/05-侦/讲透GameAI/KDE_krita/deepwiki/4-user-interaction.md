<!-- source: DeepWiki mcp.deepwiki.com · repo KDE/krita · page 4 User Interaction · fetched 2026-11-12 -->

# User Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



This section documents how Krita handles user input and translates it into operations on the canvas. The User Interaction system is the bridge between raw input events (mouse, tablet, touch, keyboard) and the tools that manipulate documents. It provides a pluggable tool architecture where each tool can handle input events independently, with automatic tool switching based on input device and user selection.

For information about the painting-specific aspects of tools (brush engines, paint operations), see [Painting System](#6). For details about how actions are defined and bound to shortcuts, see [Actions and Commands](#4.2). For information about drawing assistants specifically, see [Drawing Assistants](#4.3).

---

## Architecture Overview

The User Interaction system implements a Model-View-Controller pattern where:
- **Model**: `KoToolBase` defines tool behavior [libs/flake/KoToolBase.h:56-500]()
- **View**: `KoCanvasBase` displays content and receives input [libs/flake/KoCanvasBase.h]()
- **Controller**: `KoToolManager` and `KoToolProxy` coordinate tool activation and event routing [libs/flake/KoToolManager.cpp:54-342](), [libs/flake/KoToolProxy.cpp:47-562]()

```mermaid
graph TB
    subgraph "Input Layer"
        MOUSE["QMouseEvent"]
        TABLET["QTabletEvent"]
        TOUCH["QTouchEvent"]
        KEYBOARD["QKeyEvent"]
    end
    
    subgraph "Event Processing"
        POINTER["KoPointerEvent<br/>Unified Event Wrapper"]
        PROXY["KoToolProxy<br/>Event Router"]
    end
    
    subgraph "Tool Management"
        MANAGER["KoToolManager<br/>Singleton Manager"]
        REGISTRY["KoToolRegistry<br/>Tool Factory Registry"]
        CANVASDATA["CanvasData<br/>Per-Canvas Tool State"]
    end
    
    subgraph "Tool Instances"
        ACTIVETOOL["Active KoToolBase<br/>Currently Handling Input"]
        OTHERTOOL1["Tool Instance 1<br/>Inactive"]
        OTHERTOOL2["Tool Instance 2<br/>Inactive"]
    end
    
    subgraph "Canvas Integration"
        CONTROLLER["KoCanvasController<br/>Canvas Container"]
        CANVAS["KoCanvasBase<br/>Display Surface"]
        DOCUMENT["KisDocument<br/>Image Data"]
    end
    
    MOUSE --> POINTER
    TABLET --> POINTER
    TOUCH --> POINTER
    KEYBOARD --> PROXY
    
    POINTER --> PROXY
    
    PROXY --> MANAGER
    MANAGER --> CANVASDATA
    CANVASDATA --> ACTIVETOOL
    
    MANAGER --> REGISTRY
    REGISTRY -.creates.-> OTHERTOOL1
    REGISTRY -.creates.-> OTHERTOOL2
    
    ACTIVETOOL --> CANVAS
    CANVAS --> DOCUMENT
    
    CONTROLLER --> CANVAS
    CONTROLLER --> PROXY
    MANAGER -.manages.-> CONTROLLER
```

**Diagram: User Interaction System Architecture**

Sources: [libs/flake/KoToolManager.cpp:54-342](), [libs/flake/KoToolProxy.cpp:47-562](), [libs/flake/KoToolBase.cpp:41-500](), [libs/flake/KoPointerEvent.cpp:91-565]()

---

## Tool Management

### KoToolManager Singleton

`KoToolManager` is the central singleton that manages all tool instances across all canvases in the application. It maintains one active tool per input device per canvas [libs/flake/KoToolManager.h:31-314]().

| Responsibility | Implementation |
|---|---|
| Tool Registry | Stores list of all available tool factories via `KoToolAction` [libs/flake/KoToolManager.cpp:54-342]() |
| Canvas Tracking | Maps `KoCanvasController` to `QList<CanvasData*>` for multi-device support [libs/flake/KoToolManager.cpp:57-187]() |
| Tool Activation | Switches active tool based on user selection or shape selection [libs/flake/KoToolManager.cpp:508-613]() |
| Input Device Handling | Maintains separate tool instances for mouse vs tablet input [libs/flake/KoToolManager.cpp:851-891]() |
| Action Management | Enables/disables tool-specific actions based on active tool [libs/flake/KoToolManager.cpp:508-613]() |

For more details on tool activation and device mapping, see **[Tool System](#4.1)**.

Sources: [libs/flake/KoToolManager.h:31-314](), [libs/flake/KoToolManager.cpp:54-342](), [libs/flake/KoToolManager_p.h:31-86]()

---

## Event Routing

### KoToolProxy Event Router

`KoToolProxy` sits between the canvas widget and the active tool, routing all input events. Each canvas has exactly one `KoToolProxy` instance [libs/flake/KoToolProxy.cpp:47-562]().

**Responsibilities:**

| Event Type | Handler Method | Behavior |
|---|---|---|
| Mouse Press/Move/Release | `mousePressEvent()`, `mouseMoveEvent()`, `mouseReleaseEvent()` | Forwards to active tool, handles auto-scroll [libs/flake/KoToolProxy.cpp:139-311]() |
| Tablet Events | `tabletEvent()` | Switches input device, forwards to tool [libs/flake/KoToolProxy.cpp:313-350]() |
| Touch Events | `touchEvent()` | Converts to pointer events [libs/flake/KoToolProxy.cpp:352-380]() |
| Key Press/Release | `keyPressEvent()`, `keyReleaseEvent()` | Forwards to active tool [libs/flake/KoToolProxy.cpp:400-450]() |

### KoPointerEvent Unified Events

`KoPointerEvent` wraps `QMouseEvent`, `QTabletEvent`, and `QTouchEvent` into a single unified interface, providing consistent access to pressure, tilt, and position [libs/flake/KoPointerEvent.h:34-229]().

```mermaid
graph TD
    START["Qt Input Event"] --> WIDGET["Canvas Widget"]
    WIDGET --> FILTER["Event Filter?"]
    
    FILTER -->|Mouse/Touch| CONVERT["Convert to KoPointerEvent"]
    FILTER -->|Tablet| TABLET["Process Tablet Event"]
    TABLET --> CONVERT
    
    CONVERT --> PROXY["KoToolProxy"]
    PROXY --> MULTICLICK["Multi-click Detection"]
    MULTICLICK --> TOOLMGR["KoToolManager:<br/>switchInputDevice if needed"]
    
    TOOLMGR --> AUTOSCROLL["Auto-scroll check"]
    AUTOSCROLL -->|Near edge| TIMER["Start scroll timer"]
    AUTOSCROLL -->|Normal| FORWARD["Forward to active tool"]
    
    FORWARD --> TOOL["KoToolBase::mousePressEvent/<br/>mouseMoveEvent/<br/>mouseReleaseEvent"]
```

**Diagram: Input Event Processing Flow**

Sources: [libs/flake/KoToolProxy.cpp:139-311](), [libs/flake/KoToolManager.cpp:851-891](), [libs/flake/KoPointerEvent.cpp:91-565]()

---

## Child Pages

### [Tool System](#4.1)
Explains `KoToolManager` architecture, tool activation/deactivation, `KoToolProxy` event routing, tool factories, and the relationship between tools and canvas controllers.

### [Actions and Commands](#4.2)
Details the action system defined in `krita.action` files, `KisActionManager` integration, command pattern implementation for undo/redo (using `KUndo2Command`), and layer operation commands.

### [Drawing Assistants](#4.3)
Covers the assistant system architecture: `KisAssistantTool`, `KisPaintingAssistant` base class, specific assistant implementations (perspective, vanishing point, rulers, ellipses), and assistant rendering/snapping.

### [Selection Tools and Transform](#4.4)
Covers the selection tool suite (rectangular, elliptical, outline, polygonal, contiguous, magnetic, similar), selection modifier mapping, and the transform tool with its strategies (free, warp, cage, liquify, mesh, perspective). Explains `KisToolTransform` architecture and animated transform mask support.

---

## Summary of Core Entities

| Entity | Role | Source |
|---|---|---|
| `KoToolBase` | Base class for all interactive tools. | [libs/flake/KoToolBase.h:56-500]() |
| `KoToolFactoryBase` | Registry factory for creating tool instances. | [libs/flake/KoToolFactoryBase.h:59-156]() |
| `KoToolManager` | Singleton coordinator for tool lifecycles. | [libs/flake/KoToolManager.h:31-314]() |
| `KoToolProxy` | Canvas-level event router to the active tool. | [libs/flake/KoToolProxy.h:47-198]() |
| `KoPointerEvent` | Unified wrapper for device-agnostic input. | [libs/flake/KoPointerEvent.h:34-229]() |

Sources: [libs/flake/KoToolManager.cpp](), [libs/flake/KoToolProxy.cpp](), [libs/flake/KoToolBase.cpp](), [libs/flake/KoToolFactoryBase.cpp]()

---

