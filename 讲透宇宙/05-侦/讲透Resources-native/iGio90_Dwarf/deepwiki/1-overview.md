<!-- source: DeepWiki mcp.deepwiki.com · repo iGio90/Dwarf · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dwarf.py](dwarf.py)
- [dwarf_debugger/lib/core.js](dwarf_debugger/lib/core.js)
- [dwarf_debugger/strace.py](dwarf_debugger/strace.py)
- [dwarf_debugger/ui/device_window.py](dwarf_debugger/ui/device_window.py)
- [setup.py](setup.py)
- [strace.py](strace.py)

</details>



This page covers the purpose, scope, and high-level component map of the Dwarf debugger. It is the starting point for understanding how the system is structured. For installation steps and dependency details, see [Installation and Dependencies](#1.1). For copy-pasteable usage examples, see [Quickstart](#1.2). For a deeper dive into the three-layer architecture, see [Architecture](#2).

---

## What is Dwarf?

Dwarf is a multi-architecture, multi-platform debugger aimed at reverse engineers, security analysts, and crackers. It is built on top of [PyQt5](https://pypi.org/project/PyQt5/) for its graphical interface and [Frida](https://frida.re/) as its dynamic instrumentation engine.

The package is distributed as `dwarf_debugger` on PyPI and installs five console-script entrypoints. Its core description from [setup.py:31-33]() reads:

> "Full featured multi arch/os debugger built on top of PyQt5 and frida"

**Supported target platforms:**

| Target Type | Flag | Example |
|---|---|---|
| Local binary | `-t local` | `dwarf -t local /usr/bin/cat /etc/shadow` |
| Android process/package | `-t android` | `dwarf -t android com.facebook.katana` |
| iOS process | `-t ios` | `dwarf -t ios 2145` |
| Remote Frida server | `-t remote` | `dwarf -t remote` |

Sources: [README.md:1-50](), [setup.py:30-54]()

---

## Installed Console Scripts

Five commands are registered as console scripts in [setup.py:47-54]():

| Command | Entry Point | Purpose |
|---|---|---|
| `dwarf` | `dwarf_debugger.dwarf:main` | Full PyQt5 debugging UI |
| `dwarf-creator` | `dwarf_debugger.creator:main` | Project scaffolding with typings |
| `dwarf-injector` | `dwarf_debugger.injector:main` | Inject a JS script into a target |
| `dwarf-trace` | `dwarf_debugger.trace:main` | Java/native method tracer |
| `dwarf-strace` | `dwarf_debugger.strace:main` | Syscall tracer (arm64) |

Each CLI tool is documented in detail under [CLI Reference](#3).

Sources: [setup.py:47-54]()

---

## Major Components

**Component map — associating system names with code entities:**

```mermaid
graph TD
    subgraph "CLI Entrypoints"
        dwarf_py["dwarf.py\n→ dwarf_debugger.dwarf:main"]
        strace_py["strace.py\n→ dwarf_debugger.strace:main"]
        CLI_tools["dwarf_debugger/trace.py\ndwarf_debugger/injector.py\ndwarf_debugger/creator.py"]
    end

    subgraph "Python Application Layer"
        AppWindow["AppWindow\n(dwarf_debugger/ui/app_window.py)"]
        Session["Session\n(dwarf_debugger/lib/session.py)"]
        Dwarf["Dwarf\n(dwarf_debugger/lib/core.py)"]
        Adb["Adb\n(dwarf_debugger/lib/android/adb.py)"]
        PluginManager["PluginManager\n(dwarf_debugger/lib/plugin_manager.py)"]
        Tool["Tool\n(dwarf_debugger/lib/tool.py)"]
        glue["glue.py\n(dwarf_debugger/lib/glue.py)"]
    end

    subgraph "Frida Bridge"
        FridaPy["frida Python API\nfrida.attach / frida.spawn\nfrida.Session.create_script"]
        CoreJS["dwarf_debugger/lib/core.js\n(bundled JS agent)"]
    end

    subgraph "Target Process"
        FridaJS["Frida JS Runtime\nInterceptor / Memory / Process"]
        TargetMem["Target Memory / Code"]
    end

    dwarf_py --> AppWindow
    AppWindow --> Session
    Session --> Dwarf
    Dwarf --> FridaPy
    Adb --> Dwarf
    PluginManager --> Dwarf

    strace_py --> Tool
    CLI_tools --> Tool
    Tool --> glue
    glue --> FridaPy

    FridaPy -->|"create_script + load"| CoreJS
    CoreJS --> FridaJS
    FridaJS --> TargetMem
```

Sources: [dwarf.py:1-25](), [setup.py:47-54](), [strace.py:1-25](), [dwarf_debugger/strace.py:1-69]()

---

## Three-Layer Architecture

Dwarf operates across three distinct layers. Understanding how they fit together is the foundation for understanding any sub-system.

**Layer overview:**

| Layer | Technologies | Key Files |
|---|---|---|
| Python Host | PyQt5, Python 3 | `dwarf_debugger/lib/core.py`, `dwarf_debugger/ui/app_window.py`, `dwarf_debugger/lib/glue.py` |
| Frida Bridge | `frida` Python package | `dwarf_debugger/lib/core.py` (`Dwarf.attach`, `Dwarf.spawn`), `dwarf_debugger/lib/glue.py` |
| JS Agent (in-process) | Frida JS API, Browserify, Babel, core-js | `dwarf_debugger/lib/core.js` |

**Data and control flow across layers:**

```mermaid
sequenceDiagram
    participant U as "User / CLI"
    participant PY as "Python Host\n(Dwarf / glue.py)"
    participant FR as "Frida API\n(frida.Session)"
    participant AG as "JS Agent\n(core.js in target)"
    participant TG as "Target Process"

    U->>PY: "dwarf -t android com.example.app"
    PY->>FR: "frida.get_usb_device().spawn(pkg)"
    FR-->>PY: "frida.Session object"
    PY->>FR: "session.create_script(core.js content)"
    PY->>FR: "script.load()"
    FR->>AG: "agent initialized in target"
    PY->>FR: "script.exports.init(break_at_start, debug, spawned)"
    AG->>TG: "Interceptor hooks / Java hooks / memory watches"
    AG-->>PY: "message events (on_message handler)"
    PY-->>U: "PyQt5 signals → UI update"

    U->>PY: "dwarf_api('setBreakpoint', args)"
    PY->>FR: "script.exports.api(tid, fn, args)"
    FR->>AG: "evaluateFunction in agent"
```

Sources: [dwarf_debugger/ui/device_window.py:52-68](), [dwarf_debugger/lib/core.js:1-19]()

---

## The JavaScript Agent (`core.js`)

`dwarf_debugger/lib/core.js` is a bundled, pre-built Frida JavaScript agent. It is produced by a Browserify/Babel toolchain (source lives at [https://github.com/iGio90/DwarfCore](https://github.com/iGio90/DwarfCore), branch `core1`) and ships alongside the Python package via the `package_data` entry in [setup.py:38]():

```python
package_data={'': ['assets/*', 'assets/icons/*', 'lib/core.js']}
```

The file embeds:
- **Babel helpers**: `_classCallCheck`, `_createClass`, `_interopRequireDefault`, `_typeof` — [dwarf_debugger/lib/core.js:40-97]()
- **core-js polyfills**: `Date.now`, `Object.assign`, `Object.keys`, `Symbol`, `JSON.stringify`, etc. — [dwarf_debugger/lib/core.js:19-151]()
- The main Dwarf agent runtime that exposes `init` and `api` as Frida script exports.

The Python host loads this file's content, passes it to `frida.Session.create_script()`, calls `script.load()`, then invokes `script.exports.init(...)` to start the agent. Subsequent interactions go through `script.exports.api(tid, functionName, args)`.

For a full description of the agent's API surface, see [JavaScript Agent (core.js)](#2.2).

Sources: [setup.py:38](), [dwarf_debugger/lib/core.js:1-97](), [README.md:98-100]()

---

## Signal Bus: Python ↔ UI

The `Dwarf` class (in `dwarf_debugger/lib/core.py`) emits PyQt5 signals that the `AppWindow` (in `dwarf_debugger/ui/app_window.py`) subscribes to. This decouples the debugger engine from the UI layer.

**Representative signals emitted by `Dwarf`:**

| Signal | Trigger |
|---|---|
| `onProcessAttached` | Successful attach or spawn |
| `onProcessDetached` | Target process detached |
| `onScriptLoaded` | `core.js` agent is loaded |
| `onApplyContext` | Thread context received (e.g., at breakpoint) |
| `onSetModules` | Module list available from agent |
| `onSetRanges` | Memory range list available |
| `onAddNativeBreakpoint` | Breakpoint confirmed by agent |
| `onLogToConsole` | Any log output from agent |

The `DeviceWindow` dialog (`dwarf_debugger/ui/device_window.py`) emits its own signals for process selection:

| Signal | Carries |
|---|---|
| `onSelectedProcess` | `[frida.Device, pid]` |
| `onSpawnSelected` | `[frida.Device, package, break_at_start]` |
| `onClosed` | _(no payload)_ |

For the full UI hierarchy and signal wiring, see [User Interface](#5) and [Application Window](#5.1).

Sources: [dwarf_debugger/ui/device_window.py:32-35]()

---

## CLI Tools and the `Tool` Base Class

All non-GUI CLI tools (`dwarf-trace`, `dwarf-strace`, `dwarf-injector`) share a common base class `Tool` in `dwarf_debugger/lib/tool.py`. Each subclass implements:
- `parse_arguments(parser)` — adds tool-specific argument definitions
- `get_script()` — returns the Frida JavaScript payload to inject

The `Tool` base class delegates to `glue.py` for session bootstrapping (device selection, `frida.attach`/`frida.spawn`, `script.load()`). `dwarf-strace` illustrates this pattern clearly in [dwarf_debugger/strace.py:21-69]():

```
Strace.parse_arguments → adds -m/--module
Strace.get_script      → returns arm64 syscall scanning JS
Strace (Tool.__init__) → calls glue.load_script(get_script())
```

For per-command documentation, see [CLI Reference](#3).

Sources: [dwarf_debugger/strace.py:21-69](), [strace.py:18-25]()

---

## Known Issues

As noted in [README.md:13-14]():

- `JavaTraceView` is distorted.
- `JavaTraceView` shows `weakref`/`handle` instead of resolved values.

These are tracked issues in active development toward Dwarf 2.0.

Sources: [README.md:12-16]()

---

