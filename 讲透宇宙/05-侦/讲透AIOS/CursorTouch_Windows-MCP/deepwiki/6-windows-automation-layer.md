<!-- source: DeepWiki mcp.deepwiki.com · repo CursorTouch/Windows-MCP · page 6 Windows Automation Layer · fetched 2026-11-16 -->

# Windows Automation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/windows_mcp/uia/__init__.py](src/windows_mcp/uia/__init__.py)
- [src/windows_mcp/uia/core.py](src/windows_mcp/uia/core.py)
- [src/windows_mcp/uia/enums.py](src/windows_mcp/uia/enums.py)
- [src/windows_mcp/uia/exceptions.py](src/windows_mcp/uia/exceptions.py)

</details>



## Purpose and Scope

The Windows Automation Layer is a Python wrapper around Microsoft's UI Automation (UIA) COM API and Win32 APIs. It provides the low-level foundation that enables Windows-MCP to inspect, query, and manipulate Windows UI elements. This layer abstracts the complexity of COM interop and direct Win32 API calls, exposing a Pythonic interface for UI automation.

This page provides an overview of the layer's architecture and components. For detailed information about specific subsystems:
- Core automation client and Win32 bindings: [UI Automation Core](#6.1)
- Control class hierarchy and element navigation: [UI Automation Controls](#6.2)
- Pattern interfaces for specialized control interactions: [UI Automation Patterns](#6.3)
- Performance optimization through caching: [Cache Optimization](#6.4)
- Virtual desktop tracking: [Virtual Desktop Manager](#6.5)

For information about how higher-level services use this layer, see [Core Services](#5).

## Architecture Overview

The Windows Automation Layer sits between the Python application services and the Windows operating system, translating high-level automation requests into COM API calls and Win32 system calls.

### Layer Stack Diagram

```mermaid
graph TB
    subgraph ApplicationLayer["Python Application Layer"]
        MCPTools["MCP Tools<br/>(Click, Type, Snapshot)"]
        DesktopSvc["Desktop Service<br/>(desktop/service.py)"]
        TreeSvc["Tree Service<br/>(tree/service.py)"]
    end
    
    subgraph AutomationLayer["Windows Automation Layer (uia/)"]
        Core["core.py<br/>_AutomationClient<br/>Mouse/Keyboard Input<br/>System Queries"]
        Controls["controls.py<br/>Control Class<br/>40+ Control Types<br/>Search & Navigation"]
        Patterns["patterns.py<br/>InvokePattern<br/>ValuePattern<br/>WindowPattern<br/>20+ Patterns"]
        Enums["enums.py<br/>ControlType<br/>PropertyId<br/>PatternId<br/>Keys"]
    end
    
    subgraph COMInterop["COM Interop"]
        Comtypes["comtypes library"]
    end
    
    subgraph WindowsAPI["Windows APIs"]
        UIACOM["IUIAutomation<br/>COM Interface"]
        Win32["Win32 APIs<br/>user32.dll<br/>kernel32.dll"]
    end
    
    MCPTools --> DesktopSvc
    MCPTools --> TreeSvc
    DesktopSvc --> Core
    DesktopSvc --> Controls
    TreeSvc --> Controls
    TreeSvc --> Patterns
    
    Core --> Comtypes
    Controls --> Comtypes
    Patterns --> Comtypes
    Controls -.uses.-> Enums
    Patterns -.uses.-> Enums
    
    Comtypes --> UIACOM
    Core --> Win32
    
    UIACOM --> WindowsUI["Windows UI Elements"]
    Win32 --> WindowsUI
```

Sources: [src/windows_mcp/uia/core.py:1-78](), [src/windows_mcp/uia/controls.py:1-50]()

### Data Flow Through Layers

```mermaid
graph LR
    subgraph Services["Service Layer"]
        Desktop["Desktop.click()"]
        Tree["Tree.get_state()"]
    end
    
    subgraph UIALayer["UIA Layer"]
        Control["Control<br/>.Click()"]
        Element["IUIAutomationElement"]
        Pattern["InvokePattern<br/>.Invoke()"]
    end
    
    subgraph Win32Layer["Win32 Layer"]
        MouseEvent["mouse_event()"]
        SetCursor["SetCursorPos()"]
    end
    
    subgraph WindowsCOM["Windows COM"]
        IUIAuto["IUIAutomation<br/>COM Object"]
    end
    
    Desktop --> Control
    Tree --> Control
    Control --> Element
    Control --> MouseEvent
    Control --> SetCursor
    Pattern --> IUIAuto
    Element --> IUIAuto
```

Sources: [src/windows_mcp/uia/controls.py:1309-1333](), [src/windows_mcp/uia/core.py:250-275]()

## Core Components

The Windows Automation Layer consists of five primary modules located in `src/windows_mcp/uia/`:

### Module Overview

| Module | Primary Responsibility | Key Classes/Functions |
|--------|----------------------|----------------------|
| `core.py` | Singleton automation client, Win32 API bindings, input simulation | `_AutomationClient`, `Click()`, `SendKeys()`, `GetScreenSize()` |
| `controls.py` | Control class hierarchy, element search and navigation | `Control`, `ButtonControl`, `EditControl`, 40+ control types |
| `patterns.py` | UI Automation pattern wrappers | `InvokePattern`, `ValuePattern`, `WindowPattern`, 20+ patterns |
| `enums.py` | COM enumeration constants and typed error codes | `ControlType`, `PropertyId`, `PatternId`, `UIAError` |
| `exceptions.py` | UIA-specific exception hierarchy | `UIAException`, `UIADeadElementError`, `from_com_error` |

Sources: [src/windows_mcp/uia/core.py:1-78](), [src/windows_mcp/uia/controls.py:1-50](), [src/windows_mcp/uia/exceptions.py:1-72]()

## _AutomationClient Singleton

The `_AutomationClient` class is the central entry point to the Windows UI Automation API. It initializes the COM interface on first access and provides the root automation object.

### Initialization Flow

```mermaid
graph TD
    Start["Module Import"] --> CheckInstance{"Instance<br/>Exists?"}
    CheckInstance -->|No| CoInit["ctypes.windll.ole32<br/>.CoInitialize(None)"]
    CheckInstance -->|Yes| Return["Return Existing<br/>Instance"]
    
    CoInit --> GetModule["comtypes.client<br/>.GetModule<br/>UIAutomationCore.dll"]
    GetModule --> CreateObj["comtypes.client.CreateObject<br/>CLSID: ff48dba4-60ef-4201"]
    CreateObj --> SetWalker["Set ViewWalker =<br/>RawViewWalker"]
    SetWalker --> StoreInstance["Store in<br/>_AutomationClient._instance"]
    StoreInstance --> Return
```

Sources: [src/windows_mcp/uia/core.py:52-82]()

### Key Properties

The singleton instance provides critical interfaces:
- **`IUIAutomation`**: The main `IUIAutomation` COM interface [src/windows_mcp/uia/core.py:71-74]().
- **`ViewWalker`**: Tree walker for navigating the UI element tree, defaults to `RawViewWalker` [src/windows_mcp/uia/core.py:75]().
- **`UIAutomationCore`**: The loaded COM type library module [src/windows_mcp/uia/core.py:70]().

## Win32 API Bindings

The `core.py` module exposes extensive Win32 API functionality through `ctypes`, providing direct access to system-level operations.

### Input Simulation
The layer provides low-level input functions such as `mouse_event` [src/windows_mcp/uia/core.py:250-275]() and `keybd_event` [src/windows_mcp/uia/core.py:1307-1330](). Higher-level wrappers like `Click(x, y)` and `SendKeys(text)` use these to simulate user interaction.

### Window and Screen Management
Comprehensive window manipulation is provided through bindings to `user32.dll` and `kernel32.dll`, including `GetForegroundWindow` [src/windows_mcp/uia/core.py:88](), `ShowWindow` [src/windows_mcp/uia/core.py:715-740](), and screen coordinate queries like `GetScreenSize` [src/windows_mcp/uia/core.py:575-585]().

## Control Class Hierarchy

The `Control` class is the fundamental abstraction for UI elements. It wraps `IUIAutomationElement` and provides a Pythonic interface.

- **Hierarchy**: Specialized classes like `ButtonControl`, `EditControl`, and `WindowControl` inherit from the base `Control` class [src/windows_mcp/uia/controls.py:50-203]().
- **Lazy Resolution**: Controls can be initialized with search criteria and are resolved via `Refind()` only when the underlying `Element` property is accessed [src/windows_mcp/uia/controls.py:956-967]().

For details, see [UI Automation Controls](#6.2).

## Pattern System

UI Automation Patterns expose specialized capabilities of controls (e.g., clicking a button, scrolling a list).

- **Wrappers**: `patterns.py` provides Python wrappers for interfaces like `IUIAutomationInvokePattern` and `IUIAutomationValuePattern` [src/windows_mcp/uia/patterns.py:1-50]().
- **Access**: Patterns are retrieved via `GetPattern(patternId)` on a `Control` instance [src/windows_mcp/uia/controls.py:890-905]().

For details, see [UI Automation Patterns](#6.3).

## Performance and Caching

To reduce expensive COM round-trips, the layer implements caching strategies:
- **Cache Requests**: `CacheRequestFactory` allows pre-fetching multiple properties in a single call [src/windows_mcp/uia/controls.py:2145-2175]().
- **Pattern Caching**: Controls maintain an internal `_supportedPatterns` dict to reuse retrieved pattern objects [src/windows_mcp/uia/controls.py:976-997]().

For details, see [Cache Optimization](#6.4).

## Error Handling

The layer features a typed exception hierarchy in `exceptions.py` that maps COM HRESULTs to Python exceptions [src/windows_mcp/uia/exceptions.py:72-95]().

- **`from_com_error(e)`**: Converts a `ctypes.COMError` into a specific type like `UIADeadElementError` or `UIARetryableError` [src/windows_mcp/uia/exceptions.py:98-102]().
- **Dead Elements**: `UIADeadElementError` covers scenarios where a window or element no longer exists (e.g., `UIA_E_ELEMENTNOTAVAILABLE`) [src/windows_mcp/uia/exceptions.py:21-28]().

## Virtual Desktop Manager

The Virtual Desktop Manager (VDM) tracks and manipulates Windows virtual desktops.
- **Implementation**: Uses registry keys and COM interfaces to filter windows based on the currently active desktop.
- **Usage**: Critical for ensuring the `Tree Service` only processes elements visible on the user's current workspace.

For details, see [Virtual Desktop Manager](#6.5).

Sources: [src/windows_mcp/uia/core.py:1-101](), [src/windows_mcp/uia/controls.py:50-1000](), [src/windows_mcp/uia/exceptions.py:1-103](), [src/windows_mcp/uia/enums.py:41-176]()

---

