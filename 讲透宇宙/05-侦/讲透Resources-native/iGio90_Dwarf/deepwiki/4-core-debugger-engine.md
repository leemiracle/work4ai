<!-- source: DeepWiki mcp.deepwiki.com · repo iGio90/Dwarf · page 4 Core Debugger Engine · fetched 2026-11-16 -->

# Core Debugger Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dwarf_debugger/injector.py](dwarf_debugger/injector.py)
- [dwarf_debugger/lib/core.py](dwarf_debugger/lib/core.py)
- [dwarf_debugger/lib/glue.py](dwarf_debugger/lib/glue.py)
- [dwarf_debugger/lib/session/session.py](dwarf_debugger/lib/session/session.py)
- [dwarf_debugger/lib/tool.py](dwarf_debugger/lib/tool.py)
- [dwarf_debugger/trace.py](dwarf_debugger/trace.py)
- [trace.py](trace.py)

</details>



This page covers the Python-side debugger engine: the three components that jointly manage a debugging session's full lifecycle — the `Dwarf` class, the `Session` class, and the `glue` module. These components sit between the user-facing CLI or GUI layer and the Frida bridge that communicates with the target process.

- For GUI components that *consume* signals emitted by this engine, see [User Interface](#5).
- For how the JavaScript agent running inside the target process is built, see [JavaScript Agent (core.js)](#2.2).
- For detailed per-class documentation, see [Dwarf Class](#4.1), [Session Management](#4.2), and [Glue Layer](#4.3).

---

## Component Overview

The engine is composed of three distinct units, each with a clear responsibility boundary:

| Component | Primary File | Role |
|---|---|---|
| `Dwarf` | `dwarf_debugger/lib/core.py` | Frida session owner; breakpoints, watchpoints, context, message routing |
| `Session` | `dwarf_debugger/lib/session/session.py` | Lifecycle controller; device selection, menu construction, start/stop |
| `glue` module | `dwarf_debugger/lib/glue.py` | CLI-path bootstrap; device resolution, script loading, plugin injection |

`Dwarf` and `Session` are used together in the GUI path. The `glue` module is an independent bootstrap used exclusively by CLI tools (`dwarf-trace`, `dwarf-strace`, `dwarf-injector`) via the `Tool` base class.

Sources: [dwarf_debugger/lib/core.py:1-50](), [dwarf_debugger/lib/session/session.py:1-50](), [dwarf_debugger/lib/glue.py:1-33](), [dwarf_debugger/lib/tool.py:1-21]()

---

## Architectural Position

**Diagram: Engine Components and Their Connections**

```mermaid
graph TD
    subgraph "CLI Path"
        Tool["Tool (tool.py)"]
        Trace["Trace (trace.py)"]
        Injector["Injector (injector.py)"]
        Trace --> Tool
        Injector --> Tool
        Tool -->|"attach_spawn_target()"| glue["glue.py\n(attach / spawn / load_script)"]
    end

    subgraph "GUI Path"
        AppWindow["AppWindow (app_window.py)"]
        SessionMgr["SessionManager"]
        Session["Session (session.py)\nonCreated / onStopped / onClosed"]
        Dwarf["Dwarf (core.py)\nQObject + pyqtSignals"]
        DeviceWindow["DeviceWindow\nonSelectedProcess / onSpawnSelected"]

        AppWindow --> SessionMgr
        SessionMgr --> Session
        Session --> Dwarf
        Session --> DeviceWindow
        DeviceWindow -->|"onSelectedProcess"| Session
        DeviceWindow -->|"onSpawnSelected"| Session
    end

    subgraph "Frida Bridge"
        FridaDevice["frida.Device"]
        FridaProcess["frida.Session (process)"]
        CoreJS["core.js agent\n(script.exports.init / api)"]
    end

    Dwarf -->|"device.attach() / device.spawn()"| FridaDevice
    FridaDevice --> FridaProcess
    FridaProcess -->|"create_script + load"| CoreJS
    CoreJS -->|"on_message events"| Dwarf
    glue -->|"device.attach() / device.spawn()"| FridaDevice
```

Sources: [dwarf_debugger/lib/core.py:110-161](), [dwarf_debugger/lib/session/session.py:31-93](), [dwarf_debugger/lib/glue.py:35-115](), [dwarf_debugger/lib/tool.py:1-21]()

---

## Session Lifecycle (GUI Path)

The GUI path starts with `AppWindow` creating a `Session` (via `SessionManager`). `Session` instantiates `Dwarf` and manages the progression from device selection through detachment.

**Diagram: GUI Session Lifecycle State Machine**

```mermaid
sequenceDiagram
    participant AppWindow as "AppWindow"
    participant Session as "Session.start(args)"
    participant DeviceWindow as "DeviceWindow"
    participant Dwarf as "Dwarf (core.py)"
    participant Frida as "frida.Device / frida.Session"
    participant CoreJS as "core.js exports"

    AppWindow->>Session: "instantiate Session(session_type)"
    Session->>Dwarf: "Dwarf(self, parent) — __init__"
    Session->>Session: "initialize() → _setup_menu() → onCreated.emit()"

    alt "no target in args (interactive)"
        Session->>DeviceWindow: "show()"
        DeviceWindow-->>Session: "onSelectedProcess [device, pid]"
        Session->>Dwarf: "attach(pid)"
    else "target in args"
        Session->>Dwarf: "attach(pid) or spawn(package)"
    end

    Dwarf->>Frida: "device.attach(pid) or device.spawn(pkg)"
    Dwarf->>Frida: "process.create_script(core.js)"
    Dwarf->>Frida: "script.load()"
    Dwarf->>CoreJS: "script.exports.init(break_at_start, is_debug, spawned)"
    CoreJS-->>Dwarf: "on_message events (_on_message)"
    Dwarf-->>AppWindow: "onProcessAttached.emit([pid, name])"
    Dwarf-->>AppWindow: "onScriptLoaded.emit()"

    Note over Dwarf,AppWindow: "Breakpoint hits, context updates,\nmodule/range updates flow via signals"

    AppWindow->>Session: "stop()"
    Session->>Dwarf: "detach()"
    Dwarf->>CoreJS: "dwarf_api('_detach')"
    Dwarf->>Frida: "script.unload() → process.detach()"
    Session-->>AppWindow: "onStopped.emit() / onClosed.emit()"
```

Sources: [dwarf_debugger/lib/session/session.py:89-156](), [dwarf_debugger/lib/core.py:257-394]()

---

## Session Lifecycle (CLI Path)

CLI tools bypass `Session` and `Dwarf` entirely. They use `Tool` as a base class, which delegates directly to `glue.attach_spawn_target()`.

**Diagram: CLI Bootstrap Flow**

```mermaid
flowchart TD
    CLI["dwarf-trace / dwarf-strace / dwarf-injector\n(console_scripts entry points)"]
    Tool["Tool.__init__()\ntool.py"]
    glue_parser["glue.initialize_arg_parser()\n-t, -dev, any, args"]
    tool_parse["Tool.parse_arguments(parser)\n(subclass adds flags)"]
    tool_script["Tool.get_script()\n(returns JS string)"]
    attach_spawn["glue.attach_spawn_target(args, user_script)"]
    glue_device["frida.get_local_device()\nfrida.get_usb_device()\nfrida.get_remote_device()"]
    glue_attach["glue.attach(args, device, user_script)"]
    glue_spawn["glue.spawn(args, device, user_script)"]
    load_script["glue.load_script(args, proc, user_script)"]
    plugin_loop["PluginManager.reload_plugins()\nscript.exports.api(0, evaluateFunction, agent)"]
    user_eval["script.exports.api(0, evaluateFunction, user_script)"]
    stdin["sys.stdin.read() — blocks until Ctrl-C"]

    CLI --> Tool
    Tool --> glue_parser
    glue_parser --> tool_parse
    tool_parse --> tool_script
    tool_script --> attach_spawn
    attach_spawn --> glue_device
    glue_device --> glue_attach
    glue_device --> glue_spawn
    glue_attach --> load_script
    glue_spawn --> load_script
    load_script --> plugin_loop
    plugin_loop --> user_eval
    user_eval --> stdin
```

Sources: [dwarf_debugger/lib/tool.py:1-21](), [dwarf_debugger/lib/glue.py:20-239]()

---

## Message Bus: Agent to Python

Once the Frida script is loaded, all communication from `core.js` back to Python flows through the `_on_message` handler in `Dwarf`. Messages are `:::` -delimited strings. The handler parses the command token and routes to the appropriate PyQt5 signal or internal method.

**Diagram: Message Routing in `_on_message`**

```mermaid
flowchart LR
    agent["core.js agent\n(send() calls)"]
    on_message["Dwarf._on_message(message, data)\ncore.py:608"]

    agent -->|"'payload' key"| on_message

    on_message --> cmd_set_context["set_context\n→ onApplyContext.emit(data)\n→ onSetModules / onSetRanges"]
    on_message --> cmd_bp_native["breakpoint_native_callback\n→ onAddNativeBreakpoint.emit(b)"]
    on_message --> cmd_bp_java["breakpoint_java_callback\n→ onAddJavaBreakpoint.emit(b)"]
    on_message --> cmd_bp_objc["breakpoint_objc_callback\n→ onAddObjCBreakpoint.emit(b)"]
    on_message --> cmd_bp_deleted["breakpoint_deleted\n→ onDeleteBreakpoint.emit(parts)"]
    on_message --> cmd_watchpoint["watchpoint_added\n→ onWatchpointAdded.emit(w)"]
    on_message --> cmd_release["release\n→ onThreadResumed.emit(tid)"]
    on_message --> cmd_log["log\n→ onLogToConsole.emit(str)"]
    on_message --> cmd_java_trace["java_trace\n→ onJavaTraceEvent.emit(parts)"]
    on_message --> cmd_modules["update_modules\n→ onSetModules.emit(modules)"]
    on_message --> cmd_scan["memoryscan_result\n→ onMemoryScanResult.emit(results)"]
    on_message --> cmd_module_init["module_initialization_callback\n→ onAddModuleInitializationBreakpoint.emit(b)"]
```

Sources: [dwarf_debugger/lib/core.py:608-801]()

---

## Signals Reference

`Dwarf` exposes a large catalogue of PyQt5 signals. The UI subscribes to these to update panels reactively, without polling.

| Signal | Payload Type | When Emitted |
|---|---|---|
| `onProcessAttached` | `list[pid, name]` | After `device.attach()` succeeds |
| `onProcessDetached` | `list[process, reason, crash_log]` | On Frida detach callback |
| `onScriptLoaded` | *(none)* | After `script.exports.init()` completes |
| `onScriptDestroyed` | *(none)* | When the Frida script is destroyed |
| `onApplyContext` | `dict` | On `set_context` message (breakpoint hit) |
| `onAddNativeBreakpoint` | `Breakpoint` | Native breakpoint confirmed by agent |
| `onAddJavaBreakpoint` | `Breakpoint` | Java breakpoint confirmed by agent |
| `onAddObjCBreakpoint` | `Breakpoint` | ObjC breakpoint confirmed by agent |
| `onAddModuleInitializationBreakpoint` | `Breakpoint` | Module init breakpoint set |
| `onAddJavaClassInitializationBreakpoint` | `Breakpoint` | Java class init breakpoint set |
| `onDeleteBreakpoint` | `list` | Breakpoint removed (any type) |
| `onHitModuleInitializationBreakpoint` | `list[tid, data]` | Module init breakpoint fired |
| `onHitJavaClassInitializationBreakpoint` | `str` (class name) | Java class init breakpoint fired |
| `onWatchpointAdded` | `Watchpoint` | Watchpoint confirmed by agent |
| `onWatchpointRemoved` | `str` (hex ptr) | Watchpoint removed |
| `onSetModules` | `list` | Module list updated |
| `onSetRanges` | `list` | Memory range list updated |
| `onSearchableRanges` | `list` | Searchable ranges updated |
| `onThreadResumed` | `int` (tid) | Thread released from breakpoint |
| `onJavaTraceEvent` | `list` | Java trace event from agent |
| `onEnumerateJavaClassesStart` | *(none)* | Java class enumeration started |
| `onEnumerateJavaClassesMatch` | `str` | One Java class found |
| `onEnumerateJavaClassesComplete` | *(none)* | Java class enumeration done |
| `onEnumerateJavaMethodsComplete` | `list` | Java method list for a class |
| `onEnumerateObjCModules` | `list` | ObjC module list |
| `onEnumerateObjCClassesMatch` | `str` | One ObjC class found |
| `onEnumerateObjCMethodsMatch` | `str` | One ObjC method found |
| `onBackTrace` | `dict` | Backtrace data received |
| `onSetData` | `list` | Data panel update |
| `onMemoryScanResult` | `list` | Memory scan completed |
| `onLogToConsole` | `str` | Log text for console panel |
| `onLogEvent` | `str` | Internal event log entry |
| `onContextChanged` | `str, str` | Single context register value changed |
| `onModuleLoaded` | `list` | A new module was loaded into the process |
| `onReceiveCmd` | `list` | Raw message received (for plugins) |

Sources: [dwarf_debugger/lib/core.py:49-106]()

---

## Breakpoint and Watchpoint State

`Dwarf` maintains in-memory dictionaries for all active breakpoints and watchpoints. These are populated when the agent confirms placement via message callbacks, and cleared when the agent reports deletion or when `reinitialize()` is called.

| Dictionary | Key Type | Value Type |
|---|---|---|
| `Dwarf.breakpoints` | `int` (pointer) | `Breakpoint(BREAKPOINT_NATIVE)` |
| `Dwarf.java_breakpoints` | `str` (class.method) | `Breakpoint(BREAKPOINT_JAVA)` |
| `Dwarf.objc_breakpoints` | `str` (class.method) | `Breakpoint(BREAKPOINT_OBJC)` |
| `Dwarf.module_initialization_breakpoints` | `str` (module name) | `Breakpoint(BREAKPOINT_INITIALIZATION)` |
| `Dwarf.java_class_initialization_breakpoints` | `str` (class name) | `Breakpoint(BREAKPOINT_INITIALIZATION)` |
| `Dwarf.watchpoints` | `str` (hex pointer) | `Watchpoint` |

Setting a breakpoint goes through `dwarf_api()`, which calls `script.exports.api(tid, 'putBreakpoint', args)`. Confirmation comes back asynchronously via `_on_message`.

Sources: [dwarf_debugger/lib/core.py:141-148](), [dwarf_debugger/lib/core.py:502-556](), [dwarf_debugger/lib/core.py:657-704]()

---

## `dwarf_api()` — Invoking Agent Exports

All commands sent *to* the agent flow through `Dwarf.dwarf_api()` ([dwarf_debugger/lib/core.py:471-500]()). It wraps `script.exports.api(tid, fn, args)` and handles the thread context selection:

- If `tid == 0` and the call is not `release`, it defaults to `self.context_tid` (the currently focused thread).
- For `release`, passing `tid=0` iterates all active contexts and releases each one.
- If no script is loaded, the call returns `None` silently.

```
dwarf_api(api_name, args=None, tid=0)
    → script.post({"type": str(tid)})
    → script.exports.api(tid, api_name, args)
```

Sources: [dwarf_debugger/lib/core.py:471-500]()

---

## `Session` — Menu Construction

`Session._setup_menu()` ([dwarf_debugger/lib/session/session.py:95-108]()) builds the **Process** menu that appears in `AppWindow`'s menu bar. The actions wired are:

| Menu Action | Key | Implementation |
|---|---|---|
| Resume | F5 | `dwarf_api('release', tid)` |
| Restart | F9 | `dwarf.restart_proc()` |
| Detach | F10 | `dwarf.detach()` |
| Step | F7 | `dwarf_api('_step')` |
| Step call | F8 | `dwarf_api('_step', 'call')` |
| Step block | *(none)* | `dwarf_api('_step', 'block')` |

Sources: [dwarf_debugger/lib/session/session.py:95-108]()

---

## Exceptions Defined

| Exception | Defined In | Raised When |
|---|---|---|
| `Dwarf.NoDeviceAssignedError` | `core.py:41-43` | `attach()` or `spawn()` called with no device assigned |
| `Dwarf.CoreScriptNotFoundError` | `core.py:45-47` | `lib/core.js` not found on disk in `load_script()` |
| `SessionUINotReadyException` | `session.py:26-28` | Session UI not yet created (guard exception) |

Sources: [dwarf_debugger/lib/core.py:41-47](), [dwarf_debugger/lib/session/session.py:26-28]()

---

