<!-- source: DeepWiki mcp.deepwiki.com · repo iGio90/Dwarf · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dwarf.py](dwarf.py)
- [dwarf_debugger/lib/core.js](dwarf_debugger/lib/core.js)
- [dwarf_debugger/lib/core.py](dwarf_debugger/lib/core.py)
- [dwarf_debugger/lib/session/session.py](dwarf_debugger/lib/session/session.py)
- [dwarf_debugger/strace.py](dwarf_debugger/strace.py)
- [dwarf_debugger/ui/device_window.py](dwarf_debugger/ui/device_window.py)
- [setup.py](setup.py)
- [strace.py](strace.py)

</details>



This page describes the full three-layer architecture of the Dwarf debugger: the Python host layer (GUI and CLI tools), the Frida bridge, and the JavaScript agent running inside the target process. It explains how control and data flow across those layers via Frida script exports, PyQt5 signals, and the message bus.

For installation details see page [1.1](#1.1). For the individual CLI commands see page [3](#3). For the `Dwarf` class API see page [4.1](#4.1).

---

## Layers at a Glance

Dwarf operates across three distinct runtime environments that communicate through well-defined interfaces.

**Three-Layer Overview**

```mermaid
graph TD
    subgraph HostLayer["Python Host Layer"]
        GUI["AppWindow / Session\n(PyQt5 GUI)"]
        CLI["CLI Tools\n(Trace, Strace, Injector, Creator)"]
        DwarfCore["Dwarf class\n(dwarf_debugger/lib/core.py)"]
        Glue["glue.py\n(CLI Frida bootstrap)"]
    end

    subgraph FridaBridge["Frida Bridge"]
        FridaPyAPI["frida Python API\n(attach / spawn / create_script)"]
        ScriptExports["script.exports\n(init, api, keywords)"]
        MessageBus["on_message handler\n(_on_message in core.py)"]
    end

    subgraph AgentLayer["JavaScript Agent (in target process)"]
        CoreJS["lib/core.js\n(bundled Browserify bundle)"]
        FridaJS["Frida JS API\n(Interceptor, Memory, Process, Java)"]
        TargetMem["Target Memory / Code"]
    end

    GUI --> DwarfCore
    CLI --> Glue
    DwarfCore --> FridaPyAPI
    Glue --> FridaPyAPI
    FridaPyAPI -->|"create_script + load"| CoreJS
    DwarfCore -->|"script.exports.api(tid, fn, args)"| ScriptExports
    ScriptExports --> CoreJS
    CoreJS --> FridaJS
    FridaJS --> TargetMem
    CoreJS -->|"send(payload)"| MessageBus
    MessageBus --> DwarfCore
```

Sources: [dwarf_debugger/lib/core.py:331-393](), [dwarf_debugger/lib/session/session.py:110-144]()

---

## Layer 1: Python Host

The host layer is split between an interactive GUI path and a set of headless CLI tools. Both ultimately reach the Frida bridge through the same pattern: create a Frida session, load `core.js`, call `exports.init`, then exchange messages.

### GUI Path

| Class | File | Role |
|---|---|---|
| `AppWindow` | `dwarf_debugger/ui/app_window.py` | Top-level `QMainWindow`; subscribes to `Dwarf` signals |
| `Session` | `dwarf_debugger/lib/session/session.py` | Lifecycle owner; instantiates `Dwarf`, shows `DeviceWindow` |
| `Dwarf` | `dwarf_debugger/lib/core.py` | Core engine; wraps Frida session and script |
| `DeviceWindow` | `dwarf_debugger/ui/device_window.py` | Modal dialog for device/process selection |

The `Session` constructor instantiates `Dwarf` and, when no target is specified on the command line, creates a `DeviceWindow` to collect user input [dwarf_debugger/lib/session/session.py:39-46](). Once the user selects a process or spawn target, `Session.start()` delegates to `Dwarf.attach()` or `Dwarf.spawn()` [dwarf_debugger/lib/session/session.py:110-144]().

### CLI Path

| Command | Entry class | File |
|---|---|---|
| `dwarf-trace` | `Trace` | `dwarf_debugger/trace.py` |
| `dwarf-strace` | `Strace` | `dwarf_debugger/strace.py` |
| `dwarf-injector` | `Injector` | `dwarf_debugger/injector.py` |
| `dwarf-creator` | *(interactive prompts)* | `dwarf_debugger/creator.py` |

All CLI tools inherit from `Tool` (`dwarf_debugger/lib/tool.py`) and use `glue.py` as a shared Frida bootstrap rather than the full GUI stack. Each tool overrides `get_script()` to produce JavaScript that is injected alongside `core.js`.

Sources: [setup.py:47-54](), [dwarf_debugger/strace.py:21-65](), [dwarf_debugger/lib/session/session.py:36-46]()

---

## Layer 2: Frida Bridge

The Frida bridge is the interface between Python and the target process. It consists of two directions of communication.

**Frida Bridge Communication Model**

```mermaid
sequenceDiagram
    participant D as "Dwarf (core.py)"
    participant Fr as "frida.Session"
    participant S as "frida.Script"
    participant Agent as "core.js (in target)"

    D->>Fr: "device.attach(pid) or device.spawn(pkg)"
    Fr-->>D: "process object"
    D->>S: "process.create_script(core_js_content, runtime='v8')"
    D->>S: "script.on('message', _on_message)"
    D->>S: "script.load()"
    D->>S: "script.exports.init(break_at_start, is_debug, spawned, True)"
    Note over S,Agent: "Agent initializes hooks"
    Agent-->>D: "send('cmd:::payload')"
    D->>S: "script.exports.api(tid, 'putBreakpoint', [addr])"
    Agent-->>D: "send('breakpoint_native_callback:::0xaddr')"
```

Sources: [dwarf_debugger/lib/core.py:257-393]()

### Script Exports

The loaded script exposes three named exports callable from Python via `script.exports`:

| Export | Called from | Purpose |
|---|---|---|
| `init(break_at_start, debug, spawned, True)` | `Dwarf.load_script()` | Initialise agent state after load |
| `api(tid, fn_name, args)` | `Dwarf.dwarf_api()` | Invoke any agent function by name |
| `keywords()` | `Dwarf.dump_keywords()` | Retrieve agent API keyword list |

`dwarf_api()` [dwarf_debugger/lib/core.py:471-500]() is the single Python-side gateway for all outbound calls to the agent. It resolves the current thread ID, posts a sync token, and then calls `script.exports.api(tid, api_name, args)`.

### Message Bus (inbound)

The agent communicates back to Python exclusively through Frida's `send()` mechanism. Every payload follows the format:

```
cmd:::arg1:::arg2:::...
```

`_on_message` [dwarf_debugger/lib/core.py:608-750]() splits each incoming payload on `:::`, matches the `cmd` prefix, and emits the appropriate PyQt5 signal. Examples:

| `cmd` prefix | PyQt5 signal emitted |
|---|---|
| `breakpoint_native_callback` | `onAddNativeBreakpoint` |
| `breakpoint_java_callback` | `onAddJavaBreakpoint` |
| `enumerate_java_classes_match` | `onEnumerateJavaClassesMatch` |
| `java_trace` | `onJavaTraceEvent` |
| `log` | `onLogToConsole` |
| `set_context` | `onApplyContext` |
| `set_modules` | `onSetModules` |
| `set_ranges` | `onSetRanges` |

Sources: [dwarf_debugger/lib/core.py:608-750]()

---

## Layer 3: JavaScript Agent (`core.js`)

`core.js` [dwarf_debugger/lib/core.js]() is a self-contained Browserify bundle shipped as package data (`package_data={'': [..., 'lib/core.js']}` in [setup.py:38]()). It is the default Frida JS agent injected into every target process.

The bundle includes:
- **Babel runtime helpers** – `_classCallCheck`, `_createClass`, `_interopRequireDefault`, `_typeof` [dwarf_debugger/lib/core.js:40-97]()
- **core-js polyfills** – `Date.now`, `Object.assign`, `Object.keys`, `Symbol`, `JSON.stringify`, `parseInt`, and iterator support [dwarf_debugger/lib/core.js:19-150]()
- **Dwarf agent runtime** – implements the `api` export dispatcher, breakpoint logic, memory scanning, Java and ObjC enumeration, and syscall tracing hooks

The source of `core.js` is maintained in a separate repository (`DwarfCore`, referenced in `README.md`) and compiled with Browserify and Babel before being bundled here.

**Agent Initialisation Sequence**

```mermaid
flowchart LR
    CoreJSFile["lib/core.js\n(disk file)"]
    CreateScript["process.create_script()\nruntime='v8'"]
    ScriptLoad["script.load()"]
    ExportsInit["script.exports.init(\n  break_at_start,\n  is_debug,\n  spawned,\n  True\n)"]
    AgentReady["Agent ready:\nInterceptor hooks active,\nJava bridge available"]
    PluginEval["script.exports.api(\n  tid,\n  'evaluateFunction',\n  plugin_agent_js\n)"]
    UserScriptEval["script.exports.api(\n  tid,\n  'evaluateFunction',\n  user_script_js\n)"]

    CoreJSFile --> CreateScript --> ScriptLoad --> ExportsInit --> AgentReady
    AgentReady --> PluginEval
    AgentReady --> UserScriptEval
```

Sources: [dwarf_debugger/lib/core.py:331-373]()

---

## Signal Flow Across All Three Layers

The diagram below maps the full round-trip of a representative operation — setting a native breakpoint — across all three layers, with code entities labeled.

**Breakpoint Round-Trip: Code-Level Signal Flow**

```mermaid
sequenceDiagram
    participant UI as "AppWindow (PyQt5)"
    participant D as "Dwarf.dwarf_api()\ncore.py:471"
    participant SE as "script.exports.api()\nFrida Python API"
    participant Agent as "core.js agent\napi() dispatcher"
    participant Intercept as "Frida Interceptor\n(in target)"
    participant Msg as "Dwarf._on_message()\ncore.py:608"

    UI->>D: "breakpoint_native(ptr)"
    D->>SE: "api(tid, 'putBreakpoint', [ptr])"
    SE->>Agent: "putBreakpoint(ptr)"
    Agent->>Intercept: "Interceptor.attach(ptr, ...)"
    Agent-->>Msg: "send('breakpoint_native_callback:::0xptr')"
    Msg-->>UI: "onAddNativeBreakpoint.emit(Breakpoint)"
```

Sources: [dwarf_debugger/lib/core.py:471-500](), [dwarf_debugger/lib/core.py:608-685](), [dwarf_debugger/lib/core.py:523-529]()

---

## PyQt5 Signal Catalogue

`Dwarf` is a `QObject` subclass that emits signals consumed by the GUI. All cross-layer events ultimately surface as one of these signals.

| Signal | Payload | Trigger |
|---|---|---|
| `onProcessAttached` | `[pid, name]` | Frida attach/spawn succeeded |
| `onProcessDetached` | `[process, reason, crash_log]` | Frida session detached |
| `onScriptLoaded` | *(none)* | `load_script()` completed |
| `onScriptDestroyed` | *(none)* | Script unloaded |
| `onApplyContext` | `dict` | Agent reports a stopped thread context |
| `onAddNativeBreakpoint` | `Breakpoint` | Agent confirmed a native breakpoint |
| `onAddJavaBreakpoint` | `Breakpoint` | Agent confirmed a Java breakpoint |
| `onAddObjCBreakpoint` | `Breakpoint` | Agent confirmed an ObjC breakpoint |
| `onDeleteBreakpoint` | `list` | Agent removed a breakpoint |
| `onSetModules` | `list` | Agent enumerated modules |
| `onSetRanges` | `list` | Agent enumerated memory ranges |
| `onLogToConsole` | `str` | Agent or host logged output |
| `onJavaTraceEvent` | `list` | Java trace event received |
| `onEnumerateJavaClassesMatch` | `str` | One Java class found during enumeration |
| `onWatchpointAdded` | `Watchpoint` | Agent set a memory watchpoint |
| `onWatchpointRemoved` | `str` | Agent removed a memory watchpoint |
| `onMemoryScanResult` | `list` | Memory scan produced results |
| `onModuleLoaded` | `list` | A new module was loaded in target |
| `onBackTrace` | `dict` | Agent produced a backtrace |

Sources: [dwarf_debugger/lib/core.py:50-105]()

---

## Script Loading Pipeline

Both the GUI path (`Dwarf.load_script()`) and the CLI path (`glue.load_script()`) follow the same pipeline. The only difference is that the GUI path also injects plugin agents registered with `PluginManager`.

**Script Loading Pipeline**

```mermaid
flowchart TD
    A["lib/core.js\n(package_data)"]
    B["process.create_script(content, runtime='v8')"]
    C["script.on('message', _on_message)"]
    D["script.load()"]
    E["script.exports.init(\n  break_at_start, debug, spawned, True)"]
    F["device.resume(pid)\n(spawned only)"]
    G["script.exports.api(tid, 'evaluateFunction', plugin_js)\n(GUI path: one call per plugin)"]
    H["script.exports.api(tid, 'evaluateFunction', user_script_js)\n(if -s flag provided)"]
    I["onScriptLoaded.emit()"]

    A --> B --> C --> D --> E --> F --> G --> H --> I
```

Sources: [dwarf_debugger/lib/core.py:331-393]()

---

## Key Exceptions

The `Dwarf` class defines two custom exceptions used to signal configuration problems before a Frida session is established:

| Exception | Raised when |
|---|---|
| `Dwarf.NoDeviceAssignedError` | `attach()` or `spawn()` called with no `device` set |
| `Dwarf.CoreScriptNotFoundError` | `lib/core.js` is absent from the package installation |

`Session` defines:

| Exception | Raised when |
|---|---|
| `SessionUINotReadyException` | Session UI methods called before `onCreated` fires |

Sources: [dwarf_debugger/lib/core.py:41-47](), [dwarf_debugger/lib/session/session.py:26-28]()

---

