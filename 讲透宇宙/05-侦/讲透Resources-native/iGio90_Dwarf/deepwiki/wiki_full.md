# Page: Overview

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

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dwarf_debugger/lib/core.js](dwarf_debugger/lib/core.js)
- [dwarf_debugger/strace.py](dwarf_debugger/strace.py)
- [dwarf_debugger/ui/device_window.py](dwarf_debugger/ui/device_window.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [strace.py](strace.py)

</details>



This page covers how to install Dwarf from source using `setup.py`, what Python packages are required and why, and which non-Python files are bundled with the distribution. For an overview of what Dwarf is and how its components relate to each other, see the [Overview](#1). For usage examples after installation, see the [Quickstart](#1.2).

---

## Installing from Source

Dwarf is packaged as a standard Python distribution via `setup.py`. The canonical installation method is:

```sh
git clone https://github.com/iGio90/Dwarf
cd Dwarf
pip install .
```

Or in development/editable mode:

```sh
pip install -e .
```

Both methods will:
1. Install all declared Python dependencies.
2. Register the five console-script entry points on `PATH`.
3. Copy `lib/core.js` and `assets/` alongside the Python package files.

Python 3 is required. The `python_requires='>=3'` constraint is declared at [setup.py:37]().

Sources: [setup.py:1-69]()

---

## Python Dependencies

The `install_requires` list is declared at [setup.py:42-45]() and mirrors `requirements.txt` [requirements.txt:1-5](). Note that `requirements.txt` pins `PyQt5==5.13.*`, which is narrower than the `>=5.11.3` floor in `setup.py`.

| Package | Version constraint (`setup.py`) | Role in Dwarf |
|---|---|---|
| `frida` | `>=12.8.0` | Core instrumentation API. Used to attach/spawn processes, inject `core.js`, and exchange messages with the target. |
| `PyQt5` | `>=5.11.3` | GUI framework for the main debugger window, all panels, dialogs, and the signal/slot event bus. |
| `capstone` | `>=4.0.1` | Disassembly engine. Used in the Data/disassembly panels to decode native instructions from target memory. |
| `requests` | `>=2.22.0` | HTTP client. Used for checking Frida server version updates and downloading Frida server binaries for Android. |
| `pyperclip` | `>=1.7.0` | Cross-platform clipboard access. Used to copy addresses, values, or disassembly from UI panels. |

**Dependency-to-subsystem mapping:**

```mermaid
graph LR
    subgraph "Python Dependencies"
        frida["frida"]
        PyQt5["PyQt5"]
        capstone["capstone"]
        requests["requests"]
        pyperclip["pyperclip"]
    end

    subgraph "Dwarf Subsystems"
        DwarfCore["dwarf_debugger/lib/core.py\n(Dwarf class)"]
        GluePy["dwarf_debugger/lib/glue.py\n(CLI bootstrap)"]
        AppWindow["dwarf_debugger/ui/app_window.py\n(AppWindow)"]
        AdbPy["dwarf_debugger/lib/adb.py\n(Adb class)"]
        DataPanel["dwarf_debugger/ui/panels/\n(Data / disassembly panels)"]
        UIWidgets["dwarf_debugger/ui/\n(copy-to-clipboard actions)"]
    end

    frida --> DwarfCore
    frida --> GluePy
    PyQt5 --> AppWindow
    capstone --> DataPanel
    requests --> AdbPy
    pyperclip --> UIWidgets
```

Sources: [setup.py:42-45](), [requirements.txt:1-5]()

---

## Bundled Package Data

In addition to Python source files, `setup.py` declares `package_data` so that non-Python files are included in the installed package:

```python
package_data={'': ['assets/*', 'assets/icons/*', 'lib/core.js']}
```

[setup.py:38]()

| File / Glob | Purpose |
|---|---|
| `lib/core.js` | The compiled Frida JavaScript agent injected into every target process. It is loaded by `Dwarf.attach()` / `Dwarf.spawn()` in `core.py` and by `glue.load_script()` in `glue.py`. |
| `assets/*` | Static UI assets (stylesheets, fonts, etc.) used by the PyQt5 window. |
| `assets/icons/*` | Icon files used throughout the UI panels and toolbar. |

`core.js` is particularly critical: it is the default Frida JS agent that powers all instrumentation. If the file is absent from the installed package, the `Dwarf` class raises `CoreScriptNotFoundError` at runtime. The `zip_safe=False` flag at [setup.py:39]() ensures the file is always extracted to the filesystem rather than left inside a zip archive, which is necessary for Frida to read it at runtime.

For a detailed description of what `core.js` contains and how it is built, see [JavaScript Agent (core.js)](#2.2).

**Package data flow at install and runtime:**

```mermaid
flowchart TD
    subgraph "Source Tree"
        coreJS["dwarf_debugger/lib/core.js"]
        assets["dwarf_debugger/assets/"]
        icons["dwarf_debugger/assets/icons/"]
    end

    subgraph "setup.py"
        pkgdata["package_data entry\n'': ['assets/*','assets/icons/*','lib/core.js']"]
        zipSafe["zip_safe=False"]
    end

    subgraph "Installed Package"
        instCore["site-packages/dwarf_debugger/lib/core.js"]
        instAssets["site-packages/dwarf_debugger/assets/"]
    end

    subgraph "Runtime Consumers"
        CorePy["core.py — Dwarf.attach() / Dwarf.spawn()\nreads core.js path via pkg_resources"]
        GluePy2["glue.py — load_script()\nreads core.js path"]
    end

    coreJS --> pkgdata
    assets --> pkgdata
    icons --> pkgdata
    pkgdata --> instCore
    pkgdata --> instAssets
    zipSafe --> instCore
    instCore --> CorePy
    instCore --> GluePy2
```

Sources: [setup.py:38-39](), [dwarf_debugger/lib/core.js:1-19]()

---

## Registered Console Scripts

`setup.py` registers five executable entry points via the `entry_points` mechanism [setup.py:47-54](). After installation these commands are available on `PATH`:

| Command | Module path | Entry function |
|---|---|---|
| `dwarf` | `dwarf_debugger.dwarf` | `main` |
| `dwarf-creator` | `dwarf_debugger.creator` | `main` |
| `dwarf-injector` | `dwarf_debugger.injector` | `main` |
| `dwarf-trace` | `dwarf_debugger.trace` | `main` |
| `dwarf-strace` | `dwarf_debugger.strace` | `main` |

Each command is documented in the [CLI Reference](#3).

Sources: [setup.py:47-54]()

---

# Page: Quickstart

# Quickstart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dwarf.py](dwarf.py)
- [dwarf_debugger/injector.py](dwarf_debugger/injector.py)
- [dwarf_debugger/lib/glue.py](dwarf_debugger/lib/glue.py)
- [dwarf_debugger/lib/tool.py](dwarf_debugger/lib/tool.py)
- [dwarf_debugger/trace.py](dwarf_debugger/trace.py)
- [trace.py](trace.py)

</details>



This page covers the most common invocation patterns for Dwarf. It provides copy-pasteable commands for each supported session type and CLI tool. It does not cover installation (see [1.1](#1.1)), the full argument reference for each tool (see [3](#3) and its sub-pages), or the GUI component structure (see [5](#5)).

---

## Prerequisites

- Dwarf installed: `pip3 install dwarf-debugger`
- For Android targets: a USB-connected device with the Frida server running and ADB accessible
- For iOS targets: a USB-connected device with the Frida server running
- For local targets: a locally accessible binary

---

## Entrypoint Overview

Dwarf installs five console scripts. The table below maps each command to its backing Python class and the typical use case.

| Command | Backing class / module | Use case |
|---|---|---|
| `dwarf` | `dwarf_debugger.dwarf.run_dwarf` | Full debugging GUI |
| `dwarf-trace` | `Trace` in [dwarf_debugger/trace.py:21-182]() | CLI Java / native function tracer |
| `dwarf-strace` | `Strace` (arm64 syscall tracer) | CLI syscall tracer |
| `dwarf-injector` | `Injector` in [dwarf_debugger/injector.py:21-47]() | Inject a JS script into a target |
| `dwarf-creator` | Interactive project scaffolding tool | IDE project + typings generator |

All CLI tools (`dwarf-trace`, `dwarf-strace`, `dwarf-injector`) share the same argument base provided by `initialize_arg_parser()` in [dwarf_debugger/lib/glue.py:20-32]() and delegate actual Frida session management to `attach_spawn_target()` in [dwarf_debugger/lib/glue.py:186-239]().

**Command routing diagram:**

```mermaid
flowchart TD
    dwarf["\"dwarf\""]
    trace["\"dwarf-trace\""]
    strace["\"dwarf-strace\""]
    injector["\"dwarf-injector\""]
    creator["\"dwarf-creator\""]

    dwarf -->|"no args"| wizard["\"Interactive DeviceWindow wizard\""]
    dwarf -->|"\"-t android pkg\""| android["\"Attach/spawn Android process\""]
    dwarf -->|"\"-t local /path args\""| local["\"Attach/spawn local binary\""]
    dwarf -->|"\"-t ios pid\""| ios["\"Attach iOS process\""]
    dwarf -->|"\"-s agent.js\""| custom["\"Custom Frida agent\""]

    trace -->|"\"--java method target\""| Trace["\"Trace class\nget_script() -> hookJavaMethod JS\""]
    trace -->|"\"--native addr target\""| TraceN["\"Trace class\nget_script() -> Interceptor.attach JS\""]
    strace -->|"\"-m module target\""| Strace["\"Strace class\nget_script() -> syscall hook JS\""]
    injector -->|"\"-s script.js target\""| Injector["\"Injector class\nget_script() -> reads file\""]
    creator -->|"\"interactive prompts\""| Creator["\"scaffold IDE project\noptionally invokes dwarf-injector\""]

    Trace --> glue["\"glue.attach_spawn_target()\""]
    TraceN --> glue
    Strace --> glue
    Injector --> glue
```

Sources: [README.md:28-96](), [dwarf_debugger/lib/glue.py:186-239](), [dwarf_debugger/lib/tool.py:1-26]()

---

## Using the GUI (`dwarf`)

### Interactive wizard (no arguments)

```
dwarf
```

Launches the PyQt5 `AppWindow`, which immediately opens the `DeviceWindow` dialog so you can select a device and process interactively.

### Attach directly — Android package name

```
dwarf -t android com.facebook.katana
```

Spawns (or attaches to) the named package on the USB-connected Android device.

### Attach directly — Android PID

```
dwarf -t android 2145
```

Attaches to a running Android process by its numeric PID.

### Attach directly — iOS PID

```
dwarf -t ios 2145
```

### Attach directly — local binary

```
dwarf -t local /usr/bin/cat /etc/shadow
```

Spawns `/usr/bin/cat` with the argument `/etc/shadow`. Additional arguments after the target path are forwarded to the spawned process.

### Attach with a custom Frida agent

```
dwarf -t android -s /path/to/agent.js com.facebook.katana
dwarf -t local  -s /path/to/agent.js /usr/bin/cat /etc/shadow
```

The `-s` flag supplies a JavaScript file that is evaluated inside the Frida agent via `script.exports.api(0, 'evaluateFunction', [user_script])` after `core.js` is loaded. See [dwarf_debugger/lib/glue.py:162-163]().

**Session type to Frida device mapping:**

| `-t` value | Frida API call | Notes |
|---|---|---|
| `local` | `frida.get_local_device()` | Default if `-t` is omitted |
| `android` | `frida.get_usb_device(5)` | Requires USB + Frida server |
| `ios` | `frida.get_usb_device(5)` | Requires USB + Frida server |
| `remote` | `frida.get_remote_device()` | Connects to a remote Frida server |
| _(device serial)_ | `frida.get_device(id=...)` | Specified via `--device` flag |

Sources: [README.md:28-48](), [dwarf_debugger/lib/glue.py:196-207]()

---

## Java Method Tracing (`dwarf-trace --java`)

```
dwarf-trace -t android --java java.io.File.$init com.facebook.katana
```

Expected output:

```
* Trying to spawn com.facebook.katana
* Dwarf attached to 19337
java.io.File $init
    /data  - java.io.File
    misc

java.io.File $init
    /data/misc  - java.io.File
    user
```

The argument to `--java` must be a fully qualified `ClassName.method` string. The `Trace` class in [dwarf_debugger/trace.py:53-83]() splits on the last `.` to separate the class from the method name. If the method is `$init`, it uses `hookJavaConstructor`; otherwise it uses `hookJavaMethod`.

**Argument format examples:**

| Argument | Meaning |
|---|---|
| `java.io.File.$init` | Hook `File` constructor |
| `android.app.Activity.onCreate` | Hook `Activity.onCreate` |

Sources: [README.md:74-89](), [dwarf_debugger/trace.py:53-83]()

---

## Native Function Tracing (`dwarf-trace --native`)

The `--native` flag accepts several address formats. Use `--native-registers` to specify a comma-separated list of CPU registers to print on each entry.

```
# Absolute address
dwarf-trace -t android --native --native-registers x0,x1,sp 0xdc00d0d0

# Exported symbol
dwarf-trace -t android --native --native-registers x0,x1,sp open

# Symbol + offset
dwarf-trace -t android --native --native-registers x0,x1,sp open+0x32

# Module @ offset
dwarf-trace -t android --native --native-registers x0,x1,sp targetModule@0x1234
```

**Native address format lookup table:**

| Format | Example | Resolution method |
|---|---|---|
| Hex address | `0xdc00d0d0` | Used directly as integer |
| Symbol name | `open` | `Module.findExportByName(null, name)` |
| Symbol + offset | `open+0x32` | `findExportByName` result `.add(offset)` |
| Module @ offset | `libc.so@0x1234` | `Process.findModuleByName(mod).base.add(offset)` |

Sources: [README.md:91-96](), [dwarf_debugger/trace.py:84-177]()

---

## Script Injection (`dwarf-injector`)

```
dwarf-injector -t android -s /path/to/myscript.js com.example.app
dwarf-injector -t android -s /path/to/myscript.js -bs com.example.app
```

| Flag | Meaning |
|---|---|
| `-s` / `--script` | Path to a JS file to inject after `core.js` loads |
| `-bs` / `--break-start` | Break at process start (`break_at_start=True` in `exports.init`) |
| `-ds` / `--debug-script` | Enable verbose Frida agent debug output |

The `Injector` class reads the file at the path given to `-s` and returns its contents from `get_script()`. This string is then passed to `glue.attach_spawn_target()` as `user_script`. See [dwarf_debugger/injector.py:39-44]() and [dwarf_debugger/lib/glue.py:162-163]().

Sources: [dwarf_debugger/injector.py:21-47](), [dwarf_debugger/lib/glue.py:150-163]()

---

## IDE Project Scaffolding (`dwarf-creator`)

```
$ dwarf-creator
project path (/home/user/myproject):
> 
project name (myproject):
> 
Session type (local)
[*] L (local)
[*] A (android)
[*] I (iOS)
[*] R (remote)

append i to use dwarf-injector (ai | android inject)
> ai
target package (com.whatsapp)
> com.whatsapp
```

Selecting a session type ending in `i` (e.g. `ai` for Android inject) configures the project to use `dwarf-injector` as the run command. The generated project includes Frida and Dwarf API typings for IDE autocompletion.

After scaffolding, open the project directory in your IDE and edit the generated agent script. The generated run configuration calls `dwarf-injector` with the appropriate flags.

Sources: [README.md:51-71]()

---

## How a Session Starts: Common Code Path

The diagram below shows how the common `-t android pkg` invocation flows through the code to reach the Frida agent in the target process.

```mermaid
sequenceDiagram
    participant CLI as "dwarf / dwarf-trace / dwarf-injector"
    participant glue as "glue.attach_spawn_target()"
    participant spawn_fn as "glue.spawn()"
    participant load_fn as "glue.load_script()"
    participant frida as "frida Python API"
    participant agent as "core.js agent (in target)"

    CLI->>glue: "attach_spawn_target(args, user_script)"
    glue->>frida: "frida.get_usb_device(5)"
    frida-->>glue: "device"
    glue->>spawn_fn: "spawn(args, device, user_script)"
    spawn_fn->>frida: "device.spawn(package)"
    frida-->>spawn_fn: "pid"
    spawn_fn->>frida: "device.attach(pid)"
    frida-->>spawn_fn: "process"
    spawn_fn->>load_fn: "load_script(args, process, user_script, spawned=True)"
    load_fn->>frida: "process.create_script(core.js, runtime='v8')"
    load_fn->>frida: "script.load()"
    load_fn->>agent: "script.exports.init(break_start, is_debug, spawned)"
    load_fn->>agent: "script.exports.api(0, 'evaluateFunction', [user_script])"
    spawn_fn->>frida: "device.resume(pid)"
```

Sources: [dwarf_debugger/lib/glue.py:87-115](), [dwarf_debugger/lib/glue.py:127-183](), [dwarf_debugger/lib/glue.py:186-239]()

---

## Quick Reference Card

```
# Full GUI — wizard
dwarf

# Full GUI — direct attach
dwarf -t android com.example.app
dwarf -t android 1234
dwarf -t ios 1234
dwarf -t local /path/to/binary arg1 arg2
dwarf -t remote com.example.app

# Full GUI — custom agent
dwarf -t android -s agent.js com.example.app

# Java method trace (CLI, no GUI)
dwarf-trace -t android --java full.Class.Method com.example.app

# Native trace (CLI, no GUI)
dwarf-trace -t android --native symbol+offset --native-registers x0,x1 com.example.app

# Syscall trace — arm64 only
dwarf-strace -t android -m libssl.so com.example.app

# Script injection
dwarf-injector -t android -s script.js com.example.app
dwarf-injector -t android -s script.js -bs com.example.app   # break at start

# Project scaffold
dwarf-creator
```

Sources: [README.md:28-96](), [dwarf_debugger/lib/glue.py:20-32]()

---

# Page: Architecture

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

# Page: Frida Integration

# Frida Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dwarf_debugger/injector.py](dwarf_debugger/injector.py)
- [dwarf_debugger/lib/core.js](dwarf_debugger/lib/core.js)
- [dwarf_debugger/lib/core.py](dwarf_debugger/lib/core.py)
- [dwarf_debugger/lib/glue.py](dwarf_debugger/lib/glue.py)
- [dwarf_debugger/lib/session/session.py](dwarf_debugger/lib/session/session.py)
- [dwarf_debugger/lib/tool.py](dwarf_debugger/lib/tool.py)
- [dwarf_debugger/strace.py](dwarf_debugger/strace.py)
- [dwarf_debugger/trace.py](dwarf_debugger/trace.py)
- [dwarf_debugger/ui/device_window.py](dwarf_debugger/ui/device_window.py)
- [setup.py](setup.py)
- [strace.py](strace.py)
- [trace.py](trace.py)

</details>



This page documents how Dwarf uses the Frida Python API at each stage of a debugging session: selecting a device, attaching to or spawning a process, loading `core.js` into the target, calling agent functions through script exports, and routing events from the agent back to the Python host via the message handler.

This page focuses on the Python ↔ Frida boundary. For the internals of the JavaScript agent that runs inside the target process, see the JavaScript Agent page (2.2). For how the `Session` and `Dwarf` classes manage the full session lifecycle, see the Core Debugger Engine pages (4.1, 4.2, 4.3).

---

## Overview: Two Frida Integration Paths

Dwarf has two distinct code paths that both ultimately drive the same Frida API:

| Path | Entry Point | Key File | Used By |
|---|---|---|---|
| **GUI path** | `Dwarf.attach()` / `Dwarf.spawn()` | `dwarf_debugger/lib/core.py` | `dwarf` interactive UI |
| **CLI path** | `glue.attach_spawn_target()` | `dwarf_debugger/lib/glue.py` | `dwarf-trace`, `dwarf-strace`, `dwarf-injector` |

Both paths converge at a `create_script` → `load` → `exports.init` sequence and share the same `on_message` callback contract.

**Frida Integration Paths: Code Entities**

```mermaid
flowchart TD
    GUIEntry["Session.start()\ndwarf_debugger/lib/session/session.py"]
    CLIEntry["Tool.__init__()\ndwarf_debugger/lib/tool.py"]

    DwarfAttach["Dwarf.attach()\ncore.py:257"]
    DwarfSpawn["Dwarf.spawn()\ncore.py:400"]
    GlueAttach["glue.attach()\nglue.py:35"]
    GlueSpawn["glue.spawn()\nglue.py:87"]

    DwarfLoad["Dwarf.load_script()\ncore.py:331"]
    GlueLoad["glue.load_script()\nglue.py:127"]

    FridaCreate["frida.Session.create_script()"]
    FridaLoad["script.load()"]
    ExportsInit["script.exports.init()"]

    GUIEntry --> DwarfAttach
    GUIEntry --> DwarfSpawn
    CLIEntry --> GlueAttach
    CLIEntry --> GlueSpawn

    DwarfAttach --> DwarfLoad
    DwarfSpawn --> DwarfLoad
    GlueAttach --> GlueLoad
    GlueSpawn --> GlueLoad

    DwarfLoad --> FridaCreate
    GlueLoad --> FridaCreate
    FridaCreate --> FridaLoad
    FridaLoad --> ExportsInit
```

Sources: [dwarf_debugger/lib/core.py:257-427](), [dwarf_debugger/lib/glue.py:35-183](), [dwarf_debugger/lib/tool.py:1-21]()

---

## Device Selection

Before any attach or spawn can happen, Dwarf must obtain a `frida.Device` object.

### GUI Path

`DeviceWindow` in `dwarf_debugger/ui/device_window.py` is the modal dialog that handles device selection. Its constructor maps a `device` string parameter to a Frida device object:

| `device` parameter | Frida API call |
|---|---|
| `'local'` | `frida.get_local_device()` |
| `'usb'` (Android) | `frida.get_usb_device(5)` |
| `'ios'` | `frida.get_usb_device()` |
| `'remote'` | `frida.get_remote_device()` |
| explicit device ID via `--device` | `frida.get_device(id=...)` |

[dwarf_debugger/ui/device_window.py:52-68]()

When the user selects a process or chooses a spawn target in the dialog, the `onSelectedProcess` or `onSpawnSelected` signal fires with the device object included in the payload. `Session.start()` assigns that device to `Dwarf.device` before calling `attach()` or `spawn()`.

[dwarf_debugger/lib/session/session.py:110-143]()

### CLI Path

`glue.attach_spawn_target()` performs equivalent device resolution inline, using the `-t`/`--target` and `-dev`/`--device` arguments:

[dwarf_debugger/lib/glue.py:186-237]()

The `initialize_arg_parser()` function at [dwarf_debugger/lib/glue.py:20-32]() registers the standard `-t local|android|ios|remote` and optional `--device <serial>` arguments that all CLI tools inherit through the `Tool` base class.

---

## Process Attach and Spawn

### Attach

**GUI path** — `Dwarf.attach()` ([dwarf_debugger/lib/core.py:257-317]()):

1. Calls `self.device.attach(pid)` to obtain a Frida session (`frida.core.Session`).
2. Registers `_on_detached` on the session's `'detached'` event.
3. Stores the process in `self._process` and the pid in `self._pid`.
4. Emits `onProcessAttached` with `[pid, name]`.
5. Calls `self.load_script()`.

**CLI path** — `glue.attach()` ([dwarf_debugger/lib/glue.py:35-84]()) follows the same structure but without signals: it calls `device.attach(pid)` and then `load_script()`.

Both paths handle the same Frida error classes explicitly:

| Exception | Meaning |
|---|---|
| `frida.ProcessNotFoundError` | Target PID does not exist |
| `frida.ProcessNotRespondingError` | Target is unresponsive |
| `frida.TimedOutError` | Operation timed out |
| `frida.ServerNotRunningError` | Frida server is not running on the device |
| `frida.TransportError` | Communication failure |

### Spawn

**GUI path** — `Dwarf.spawn()` ([dwarf_debugger/lib/core.py:400-427]()):

1. Calls `self.device.spawn([package] + args)` for local targets, or `self.device.spawn(package)` for remote targets (which do not support extra arguments).
2. Immediately calls `self.device.attach(self._pid)` on the newly spawned PID.
3. Sets `self._spawned = True`.
4. Calls `self.load_script(spawned=True, break_at_start=...)`.
5. `load_script` → `resume_proc()` calls `self.device.resume(self._pid)` after the script is loaded and initialised, unless `break_at_start` is set.

**CLI path** — `glue.spawn()` ([dwarf_debugger/lib/glue.py:87-115]()) mirrors this logic. After `load_script()` it calls `device.resume(_pid)` directly.

The special target value `'-'` causes both paths to attach to the current Python process itself rather than spawning a new one.

---

## Script Loading

`load_script()` is where the bundled `core.js` agent is created, loaded, and initialised inside the target process.

**Script Loading Sequence**

```mermaid
sequenceDiagram
    participant P as "Python (load_script)"
    participant F as "Frida Python API"
    participant A as "core.js agent (in target)"

    P->>P: "read lib/core.js from disk"
    P->>F: "process.create_script(content, runtime='v8')"
    F-->>P: "script object"
    P->>F: "script.on('message', _on_message)"
    P->>F: "script.on('destroyed', _on_script_destroyed)"
    P->>F: "script.load()"
    F->>A: "agent starts executing in target"
    P->>F: "script.exports.init(break_at_start, is_debug, spawned, True)"
    A-->>P: "agent sends set_context / modules / ranges messages"
    P->>P: "inject plugin agents via dwarf_api('evaluateFunction', ...)"
    P->>P: "inject user_script via dwarf_api('evaluateFunction', ...)"
    P->>P: "emit onScriptLoaded"
```

Sources: [dwarf_debugger/lib/core.py:331-393](), [dwarf_debugger/lib/glue.py:127-164]()

### Core Script Resolution

Both paths locate `core.js` via `utils.resource_path('lib/core.js')`. The file is shipped alongside the Python package via the `package_data` entry in `setup.py`:

```
package_data={'': ['assets/*', 'assets/icons/*', 'lib/core.js']}
```

[setup.py:38]()

If the file is missing, the GUI path raises `Dwarf.CoreScriptNotFoundError`; the CLI path prints an error and exits.

### `create_script` Runtime

The script is always created with `runtime='v8'`:

```python
self._script = self._process.create_script(script_content, runtime="v8")
```

[dwarf_debugger/lib/core.py:339]()

This selects Frida's V8 JavaScript engine, which is required because `core.js` uses ES6+ syntax and the Babel/Browserify polyfills compiled into it depend on V8 features.

---

## The `exports.init` Call

After `script.load()` the Python host calls `exports.init` to pass session-level configuration to the agent:

**GUI path signature:**
```python
self._script.exports.init(break_at_start, is_debug, spawned, True)
```
[dwarf_debugger/lib/core.py:350]()

**CLI path signature:**
```python
_script.exports.init(break_start, is_debug, spawned)
```
[dwarf_debugger/lib/glue.py:150]()

| Argument | Source (GUI) | Purpose |
|---|---|---|
| `break_at_start` | `dwarf_args.break_start` or `break_at_start` param | Halt at process entry point |
| `is_debug` | `dwarf_args.debug_script` | Verbose agent-side logging |
| `spawned` | `True` when called from `spawn()` | Tells agent whether process was spawned or attached |
| 4th arg (`True`) | hardcoded | GUI-specific flag (absent in CLI path) |

The `is_debug` flag is exposed by `dwarf-injector` via its `--debug-script` / `-ds` argument ([dwarf_debugger/injector.py:34-37]()) and by `dwarf-trace` and `dwarf-strace` via the same `Tool` base class argument parsing.

---

## The `exports.api` Protocol (`dwarf_api`)

After initialisation, all ongoing commands from Python to the agent go through a single RPC call: `script.exports.api(tid, api_name, args)`.

The `Dwarf.dwarf_api()` method is the single authorised wrapper for this call in the GUI path:

[dwarf_debugger/lib/core.py:471-500]()

**`dwarf_api` call flow:**

```mermaid
flowchart TD
    Caller["Caller\n(UI panel, Session menu, etc.)"]
    DwarfAPI["Dwarf.dwarf_api(api, args, tid)\ncore.py:471"]
    PostMsg["script.post({'type': str(tid)})"]
    ExportsAPI["script.exports.api(tid, api, args)"]
    Agent["core.js agent\nroutes to named function"]

    Caller -->|"e.g. dwarf_api('putBreakpoint', ptr)"| DwarfAPI
    DwarfAPI --> PostMsg
    DwarfAPI --> ExportsAPI
    ExportsAPI --> Agent
```

Sources: [dwarf_debugger/lib/core.py:471-500]()

### Thread ID (`tid`) semantics

`dwarf_api` accepts an optional `tid` argument (default `0`):

- When `tid == 0` and the call is not a `'release'` operation, it is set to `self.context_tid` (the currently breakpointed thread).
- When `tid == 0` and the call is `'release'`, the method iterates all entries in `self.contexts` and releases each thread individually.
- An explicit non-zero `tid` targets that specific thread context in the agent.

The `script.post({"type": str(tid)})` call before `exports.api` is a synchronisation signal to the agent, allowing it to unblock if it is waiting for a Python-side response on that thread.

### Common API names

| API name | Triggered by |
|---|---|
| `putBreakpoint` | `Dwarf.breakpoint_native()`, `breakpoint_java()`, `breakpoint_objc()` |
| `putModuleInitializationBreakpoint` | `Dwarf.breakpoint_module_initialization()` |
| `putJavaClassInitializationBreakpoint` | `Dwarf.breakpoint_java_class_initialization()` |
| `addWatchpoint` / `removeWatchpoint` | `Dwarf.add_watchpoint()` / `remove_watchpoint()` |
| `evaluateFunction` | plugin injection, user script injection |
| `memoryScan` / `memoryScanList` | `Dwarf.search()` / `search_list()` |
| `release` | thread resume from UI |
| `_step` / `_step call` / `_step block` | Session process menu |
| `_detach` | `Dwarf.detach()` |

### CLI path usage

In the CLI path, `exports.api` is called directly (without the `dwarf_api` wrapper) to inject plugin and user scripts:

```python
_script.exports.api(0, 'evaluateFunction', [plugin_instance.__get_agent__()])
_script.exports.api(0, 'evaluateFunction', [user_script])
```

[dwarf_debugger/lib/glue.py:157-163]()

---

## The `on_message` Handler

The agent sends all events back to Python as Frida messages through the `send()` JS API. The Python side handles these in a callback registered with `script.on('message', ...)`.

### Message format

All agent messages use a string payload with a `:::` delimiter:

```
<command>:::<arg1>:::<arg2>:::...
```

The `_on_message` handler splits on `:::` and dispatches by the leading `cmd` token.

[dwarf_debugger/lib/core.py:608-619]()

### Message Routing Map

**`_on_message` dispatch: command → Python signal/action**

```mermaid
flowchart LR
    MSG["message payload\ncmd:::data"]

    subgraph "Process / Context"
        set_context["set_context → onApplyContext\nonSetModules\nonSetRanges\nonBackTrace"]
        resume["resume → resume_proc()"]
        release["release → onThreadResumed"]
        release_js["release_js → onRequestJsThreadResume"]
    end

    subgraph "Breakpoints"
        bp_native["breakpoint_native_callback → onAddNativeBreakpoint"]
        bp_java["breakpoint_java_callback → onAddJavaBreakpoint"]
        bp_objc["breakpoint_objc_callback → onAddObjCBreakpoint"]
        bp_modinit["module_initialization_callback → onAddModuleInitializationBreakpoint"]
        bp_classinit["java_class_initialization_callback → onAddJavaClassInitializationBreakpoint"]
        bp_deleted["breakpoint_deleted → onDeleteBreakpoint"]
    end

    subgraph "Enumeration"
        enum_java_start["enumerate_java_classes_start → onEnumerateJavaClassesStart"]
        enum_java_match["enumerate_java_classes_match → onEnumerateJavaClassesMatch"]
        enum_java_done["enumerate_java_classes_complete → onEnumerateJavaClassesComplete"]
        enum_objc["enumerate_objc_* → onEnumerateObjC*"]
    end

    subgraph "Misc"
        log_cmd["log → onLogToConsole"]
        java_trace["java_trace → onJavaTraceEvent"]
        backtrace["backtrace → onBackTrace"]
        module_loaded["module_initialized → onModuleLoaded"]
    end

    MSG --> set_context
    MSG --> resume
    MSG --> release
    MSG --> release_js
    MSG --> bp_native
    MSG --> bp_java
    MSG --> bp_objc
    MSG --> bp_modinit
    MSG --> bp_classinit
    MSG --> bp_deleted
    MSG --> enum_java_start
    MSG --> enum_java_match
    MSG --> enum_java_done
    MSG --> enum_objc
    MSG --> log_cmd
    MSG --> java_trace
    MSG --> backtrace
    MSG --> module_loaded
```

Sources: [dwarf_debugger/lib/core.py:608-780]()

### GUI vs CLI `on_message`

| | GUI (`Dwarf._on_message`) | CLI (`glue.on_message`) |
|---|---|---|
| Location | `core.py:608` | `glue.py:118` |
| Dispatches to | PyQt5 signals | Plugin `on_frida_message()` callbacks only |
| Command parsing | Full `cmd:::data` dispatch table | None — delegates entirely to plugins |
| PyQt5 dependency | Yes (`QApplication.processEvents()`) | No |

The CLI `on_message` in `glue.py` is intentionally minimal: it only forwards every message to any loaded plugins. Full command interpretation is only available in the GUI path through `Dwarf._on_message`.

[dwarf_debugger/lib/glue.py:118-124]()

---

## Error Handling Summary

Both the GUI and CLI paths catch the same set of Frida exceptions at two points: during `attach`/`spawn` and during `load_script`. The GUI path surfaces errors via `utils.show_message_box()` and emits signals; the CLI path prints to stdout and calls `exit()`.

The `Dwarf` class additionally defines two custom exceptions used internally:

| Exception | Raised when |
|---|---|
| `Dwarf.NoDeviceAssignedError` | `attach()` or `spawn()` is called with `self._device == None` |
| `Dwarf.CoreScriptNotFoundError` | `lib/core.js` cannot be found on disk in `load_script()` |

[dwarf_debugger/lib/core.py:41-47]()

---

# Page: JavaScript Agent (core.js)

# JavaScript Agent (core.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dwarf_debugger/injector.py](dwarf_debugger/injector.py)
- [dwarf_debugger/lib/core.js](dwarf_debugger/lib/core.js)
- [dwarf_debugger/lib/glue.py](dwarf_debugger/lib/glue.py)
- [dwarf_debugger/lib/tool.py](dwarf_debugger/lib/tool.py)
- [dwarf_debugger/strace.py](dwarf_debugger/strace.py)
- [dwarf_debugger/trace.py](dwarf_debugger/trace.py)
- [dwarf_debugger/ui/device_window.py](dwarf_debugger/ui/device_window.py)
- [setup.py](setup.py)
- [strace.py](strace.py)
- [trace.py](trace.py)

</details>



This page describes `dwarf_debugger/lib/core.js`: its role as the default Frida JavaScript agent, the build toolchain that produced it, the polyfill and helper libraries it bundles, and the export surface it presents to the Python host layer. This page covers only the agent itself. For how the Python layer loads it into a target process, see the Frida Integration page ([2.1](#2.1)). For how the Python-side `Dwarf` class calls agent exports at runtime, see the Dwarf Class page ([4.1](#4.1)).

---

## Role of core.js

`core.js` is the primary Frida JavaScript agent for Dwarf. It is injected into every target process during session startup, regardless of whether the GUI or a CLI tool is driving the session. Once running inside the target, it provides:

- A **runtime API** accessible from Python via Frida's `script.exports` mechanism.
- The underlying implementation of breakpoints, watchpoints, memory operations, Java hooks, and other instrumentation primitives.
- A message bus for sending events back to the Python host.

The file ships inside the Python package as data. The `setup.py` entry `package_data={'': ['assets/*', 'assets/icons/*', 'lib/core.js']}` ensures it is installed alongside the Python modules.

Sources: [setup.py:38](), [dwarf_debugger/lib/glue.py:129-136]()

---

## Build Toolchain

`core.js` is a **Browserify bundle** with **Babel transpilation**. This is evident from:

- The outer IIFE wrapper that implements a CommonJS module loader, characteristic of Browserify output. [dwarf_debugger/lib/core.js:19]()
- The presence of Babel runtime helpers as named modules within the bundle (`_classCallCheck`, `_createClass`, `_interopRequireDefault`, `_typeof`). [dwarf_debugger/lib/core.js:40-97]()
- The inclusion of `core-js` 2.6.10 polyfill modules. [dwarf_debugger/lib/core.js:226]()

The bundle runs under Frida's V8 runtime. The loader in `glue.py` explicitly requests `runtime='v8'` when creating the script.

Sources: [dwarf_debugger/lib/glue.py:136](), [dwarf_debugger/lib/core.js:19-97]()

**Diagram: Build pipeline to runtime**

```mermaid
flowchart LR
    subgraph "Build Time"
        src["source JS\n(ES6+ classes)"]
        babel["Babel\n(transpile ES6+)"]
        browserify["Browserify\n(bundle modules)"]
        corejs["core-js 2.6.10\n(polyfills)"]
        out["lib/core.js\n(single-file bundle)"]
    end
    subgraph "Install Time"
        pkg["Python package\n(setup.py package_data)"]
    end
    subgraph "Runtime"
        glue["glue.load_script()\nor Dwarf.spawn()/attach()"]
        v8["Frida V8 runtime\nin target process"]
    end

    src --> babel --> browserify
    corejs --> browserify
    browserify --> out
    out --> pkg
    pkg --> glue
    glue -->|"create_script(runtime=v8)"| v8
```

Sources: [dwarf_debugger/lib/core.js:19](), [dwarf_debugger/lib/glue.py:133-136](), [setup.py:38]()

---

## Bundled Libraries

### core-js Polyfills

The bundle includes a curated subset of `core-js` 2.6.10 in its "library" (non-global-pollution) mode. The included polyfills are re-exported as the first ten modules in the bundle:

| Module index | Polyfill |
|---|---|
| 1 | `Date.now` |
| 2 | `getIterator` |
| 3 | `JSON.stringify` |
| 4 | `Object.assign` |
| 5 | `Object.defineProperty` |
| 6 | `Object.getOwnPropertyNames` |
| 7 | `Object.keys` |
| 8 | `parseInt` |
| 9 | `Symbol` |
| 10 | `Symbol.iterator` |

Modules 15–100 contain the implementation internals of these polyfills (e.g., `_core`, `_global`, `_export`, `_hide`, `_object-dp`, etc.).

Sources: [dwarf_debugger/lib/core.js:19-151]()

### Babel Helpers

Four Babel transformation helpers are bundled as self-contained modules:

| Module index | Export name | Purpose |
|---|---|---|
| 11 | `_classCallCheck` | Guards against calling a class constructor without `new` |
| 12 | `_createClass` | Defines prototype and static methods on a class |
| 13 | `_interopRequireDefault` | Normalises CommonJS and ES module default exports |
| 14 | `_typeof` | Polyfills `typeof` to correctly identify `Symbol` values |

Sources: [dwarf_debugger/lib/core.js:40-97]()

---

## Export Surface

The agent exposes two named exports to the Python host over Frida's RPC bridge. These are called synchronously from Python using `script.exports.<name>(...)`.

### `exports.init(break_at_start, debug, spawned)`

Called once immediately after `script.load()` to initialize the agent state.

| Parameter | Type | Description |
|---|---|---|
| `break_at_start` | bool | If `True`, the agent halts the target at the first instruction |
| `debug` | bool | If `True`, enables verbose logging from within the agent |
| `spawned` | bool | `True` when the target was spawned (vs. attached to an existing process) |

Sources: [dwarf_debugger/lib/glue.py:150]()

### `exports.api(tid, function_name, args)`

The general-purpose RPC dispatch function. All subsequent Python-to-agent calls go through this single endpoint.

| Parameter | Type | Description |
|---|---|---|
| `tid` | int | Thread ID context for the call (0 for non-thread-specific calls) |
| `function_name` | str | Name of the agent-side function to invoke |
| `args` | list | Positional arguments forwarded to the named function |

The most commonly used `function_name` value from Python is `'evaluateFunction'`, which causes the agent to `eval` the JavaScript string passed in `args[0]`. This is the mechanism used to inject plugin agent code and user scripts after the initial load.

Sources: [dwarf_debugger/lib/glue.py:157-163]()

---

## Loading Sequence

The following diagram maps the exact code path from file-on-disk to a live agent with user code evaluated.

**Diagram: core.js loading sequence (code entities)**

```mermaid
sequenceDiagram
    participant L as "glue.load_script()"
    participant R as "utils.resource_path('lib/core.js')"
    participant F as "frida.Session.create_script(runtime='v8')"
    participant S as "script.exports"
    participant A as "core.js agent (V8)"

    L->>R: "resolve path"
    R-->>L: "absolute path to core.js"
    L->>F: "script_content, runtime='v8'"
    F-->>L: "script object"
    L->>S: "script.load()"
    S->>A: "agent initialises"
    L->>S: "exports.init(break_start, is_debug, spawned)"
    A-->>S: "agent ready"
    L->>S: "exports.api(0, 'evaluateFunction', [plugin_agent])"
    Note over L,A: "repeated for each plugin"
    L->>S: "exports.api(0, 'evaluateFunction', [user_script])"
    Note over L,A: "only if user_script is not None"
```

Sources: [dwarf_debugger/lib/glue.py:127-163]()

---

## Distribution

The file is declared in `setup.py` under `package_data` so that `pip install` and similar tooling include it in the installed package tree:

```
package_data={'': ['assets/*', 'assets/icons/*', 'lib/core.js']}
```

At runtime, `glue.load_script` resolves its path using `utils.resource_path('lib/core.js')` and exits with an error message if the file is not found. [dwarf_debugger/lib/glue.py:129-131]()

Sources: [setup.py:38](), [dwarf_debugger/lib/glue.py:129-131]()

---

## Relationship to User Scripts and Plugins

`core.js` is always the **primary** script. User-supplied scripts (via `-s` on CLI tools) and plugin agent scripts are injected *after* `core.js` is loaded and initialised, by calling `exports.api(0, 'evaluateFunction', [...])` with the script content as a string argument. This means user code runs in the same V8 context as `core.js` and has access to everything the agent exposes.

**Diagram: script composition in the V8 context**

```mermaid
flowchart TD
    subgraph "V8 context in target process"
        core["core.js\n(always present)"]
        plugin1["plugin.__get_agent__()\nvia exports.api(0, 'evaluateFunction', ...)"]
        plugin2["... additional plugins ..."]
        user["user_script\nvia exports.api(0, 'evaluateFunction', ...)"]
    end

    glue["glue.load_script()"] -->|"create_script + load + exports.init"| core
    glue -->|"exports.api per plugin"| plugin1
    glue -->|"exports.api per plugin"| plugin2
    glue -->|"exports.api if user_script != None"| user

    core -.->|"shared context"| plugin1
    core -.->|"shared context"| plugin2
    core -.->|"shared context"| user
```

Sources: [dwarf_debugger/lib/glue.py:152-163]()

---

# Page: CLI Reference

# CLI Reference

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



This page is an index of all command-line entrypoints installed by the `dwarf_debugger` package. It covers the five `console_scripts` registered in `setup.py` and provides the one-line summary and implementation location for each. For architectural detail on how these commands connect to the Frida bridge and the JavaScript agent, see the Architecture page ([2](#2)). For the core debugger engine that underpins the `dwarf` GUI, see [4](#4).

---

## Installed Commands

All five commands are declared in [setup.py:47-54]() under the `entry_points` → `console_scripts` key.

| Command | Entry point | Implementation module | Purpose |
|---|---|---|---|
| `dwarf` | `dwarf_debugger.dwarf:main` | `dwarf_debugger/dwarf.py` | Full PyQt5 debugger UI; attach wizard or direct attach/spawn |
| `dwarf-creator` | `dwarf_debugger.creator:main` | `dwarf_debugger/creator.py` | Interactive project scaffolding with Frida+Dwarf typings |
| `dwarf-injector` | `dwarf_debugger.injector:main` | `dwarf_debugger/injector.py` | Inject a custom Frida JS script into a target process |
| `dwarf-trace` | `dwarf_debugger.trace:main` | `dwarf_debugger/trace.py` | Trace Java methods or native functions with live output |
| `dwarf-strace` | `dwarf_debugger.strace:main` | `dwarf_debugger/strace.py` | Intercept syscalls within a named module (arm64 only) |

Sources: [setup.py:47-54]()

---

## Command Relationships

The following diagram maps each installed script to its implementation class and the shared infrastructure it uses.

**Command-to-Class Mapping**

```mermaid
flowchart TD
    subgraph "Installed Console Scripts"
        C1["dwarf"]
        C2["dwarf-creator"]
        C3["dwarf-injector"]
        C4["dwarf-trace"]
        C5["dwarf-strace"]
    end

    subgraph "Implementation Modules"
        M1["dwarf_debugger/dwarf.py\nrun_dwarf()"]
        M2["dwarf_debugger/creator.py\nCreator class"]
        M3["dwarf_debugger/injector.py\nInjector class"]
        M4["dwarf_debugger/trace.py\nTrace class"]
        M5["dwarf_debugger/strace.py\nStrace class"]
    end

    subgraph "Shared Base"
        T["dwarf_debugger/lib/tool.py\nTool base class"]
        G["dwarf_debugger/lib/glue.py\nglue.load_script()"]
    end

    subgraph "GUI Layer"
        A["dwarf_debugger/ui/app_window.py\nAppWindow"]
    end

    C1 --> M1
    C2 --> M2
    C3 --> M3
    C4 --> M4
    C5 --> M5

    M1 --> A
    M3 --> T
    M4 --> T
    M5 --> T
    T --> G
```

Sources: [setup.py:47-54](), [dwarf.py:1-25](), [dwarf_debugger/strace.py:1-69]()

---

## Session Type Flags

All commands that connect to a target process accept a `-t` / `--target` flag (registered by the `Tool` base class via `glue.initialize_arg_parser()`). The valid session type strings are:

| `-t` value | Device | Notes |
|---|---|---|
| `local` | Host machine | Spawn or attach to a local binary |
| `android` | USB Android device | Requires `adb` and a running Frida server |
| `ios` | USB iOS device | Requires a jailbroken device with Frida |
| `remote` | Remote Frida server | Connect via `frida.get_remote_device()` |

For the `dwarf-creator` interactive prompts, these same types are entered as single-letter codes (`L`, `A`, `I`, `R`). Appending `i` to a code (e.g. `ai`) selects the injector workflow instead of the full GUI. See [3.5](#3.5) for details.

---

## Argument Routing Diagram

The following diagram shows how each command branches on its arguments to reach a specific execution path.

**Argument Routing per Command**

```mermaid
flowchart TD
    C1["dwarf"]
    C2["dwarf-creator"]
    C3["dwarf-injector"]
    C4["dwarf-trace"]
    C5["dwarf-strace"]

    C1 -->|"no args"| W["DeviceWindow\n(attach wizard)"]
    C1 -->|"-t android pkg_or_pid"| AA["Android attach/spawn"]
    C1 -->|"-t ios pid"| AI["iOS attach"]
    C1 -->|"-t local path args"| AL["Local binary spawn"]
    C1 -->|"-s agent.js"| AS["Custom Frida agent loaded\nalongside core.js"]

    C2 -->|"prompts: path, name, type"| SC["Project scaffold\n(typings + IDE files)"]
    C2 -->|"type ends with i\ne.g. ai"| INJ2["Calls dwarf-injector"]

    C3 -->|"-s script.js target"| INJ["Injector.get_script()\nloaded via glue.load_script()"]
    C3 -->|"-bs"| BS["break_at_start=True\npassed to exports.init()"]

    C4 -->|"--java method target"| TJ["Java method tracer\nTrace.get_script() Java path"]
    C4 -->|"--native addr_or_sym"| TN["Native function tracer\nTrace.get_script() native path"]
    C4 -->|"--native-registers x0,x1"| TR["Registers captured at hook site"]

    C5 -->|"-m module_name"| TS["Strace.get_script()\narm64 syscall scan"]
```

Sources: [README.md:28-96](), [setup.py:47-54](), [dwarf_debugger/strace.py:21-65]()

---

## Quick-Reference Examples

```
# Full debugger UI — interactive wizard
dwarf

# Full debugger UI — direct attach
dwarf -t android com.facebook.katana
dwarf -t android 2145
dwarf -t ios 2145
dwarf -t local /usr/bin/cat /etc/shadow

# Full debugger UI — with custom Frida agent
dwarf -t android -s /path/to/agent.js com.facebook.katana

# Java method trace
dwarf-trace -t android --java java.io.File.$init com.facebook.katana

# Native trace with register capture
dwarf-trace -t android --native --native-registers x0,x1,sp open+0x32
dwarf-trace -t android --native --native-registers x0,x1,sp targetModule@0x1234
dwarf-trace -t android --native --native-registers x0,x1,sp 0xdc00d0d0
dwarf-trace -t android --native --native-registers x0,x1,sp popen

# Syscall trace (arm64 only)
dwarf-strace -t android -m libc.so com.example.target

# Script injection
dwarf-injector -t android -s hook.js com.example.target

# Project scaffolding (interactive)
dwarf-creator
```

Sources: [README.md:28-96]()

---

## Sub-pages

Each command is documented in full detail on its own page:

| Page | Command | Key topics covered |
|---|---|---|
| [3.1](#3.1) | `dwarf` | Attach wizard, `-t` flag, `-s` flag, `run_dwarf()` delegation |
| [3.2](#3.2) | `dwarf-trace` | `--java` mode, `--native` mode, `--native-registers`, address formats |
| [3.3](#3.3) | `dwarf-strace` | `-m`/`--module`, arm64 constraint, `Strace.get_script()` payload |
| [3.4](#3.4) | `dwarf-injector` | `-s`/`--script`, `-bs`/`--break-at-start`, `-ds`/`--debug-script` |
| [3.5](#3.5) | `dwarf-creator` | Interactive prompts, session type codes, IDE scaffold output |

---

# Page: dwarf

# dwarf

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dwarf.py](dwarf.py)
- [dwarf_debugger/lib/adb.py](dwarf_debugger/lib/adb.py)
- [dwarf_debugger/ui/app.py](dwarf_debugger/ui/app.py)
- [dwarf_debugger/ui/panels/panel_java_trace.py](dwarf_debugger/ui/panels/panel_java_trace.py)
- [dwarf_debugger/ui/widgets/device_bar.py](dwarf_debugger/ui/widgets/device_bar.py)
- [dwarf_debugger/version.py](dwarf_debugger/version.py)

</details>



This page documents the `dwarf` console-script entrypoint: its command-line arguments, accepted session types, and how it delegates to the Python application layer. This covers only the CLI entry point and argument routing. For details on the full debugging session lifecycle, see the [Core Debugger Engine](#4). For the UI that this command launches, see the [Application Window](#5.1).

---

## Overview

`dwarf` is the primary command-line entrypoint for the interactive graphical debugger. It is defined in `setup.py` as a console script pointing to `dwarf.py`, which immediately delegates to `dwarf_debugger.dwarf.run_dwarf()`.

The command either opens an interactive attach wizard when called with no arguments, or skips straight into a debugging session when the `-t` flag is provided.

Sources: [dwarf.py:1-25]()

---

## Entry Point Delegation

**Diagram: dwarf command delegation chain**

```mermaid
flowchart TD
    A["dwarf\n(console script)"] --> B["dwarf.py\nmain block"]
    B -->|"import + call"| C["dwarf_debugger.dwarf.run_dwarf()"]
    C -->|"parse args\ncreate QApplication"| D["AppWindow.__init__(dwarf_args)"]
    D -->|"dwarf_args.any == ''"| E["WelcomeDialog\n(interactive wizard)"]
    D -->|"dwarf_args.any != ''"| F["_start_session(dwarf_args.target)"]
    F --> G["SessionManager.create_session()"]
    G --> H["Session + Dwarf core"]
```

Sources: [dwarf.py:1-25](), [dwarf_debugger/ui/app.py:44-173]()

`dwarf.py` contains only a Python version check and the delegation call:

```
if __name__ == '__main__':
    if sys.version_info.major < 3:
        exit('Python3 required!')
    run_dwarf()
```

`run_dwarf()` in `dwarf_debugger/dwarf.py` is responsible for argument parsing, constructing the `QApplication`, and instantiating `AppWindow`.

Sources: [dwarf.py:18-25]()

---

## Command-Line Arguments

| Flag | Long form | Value | Description |
|------|-----------|-------|-------------|
| `-t` | `--target` | `android`, `ios`, `local`, `remote` | Session type to use for attach or spawn |
| `-s` | `--script` | `<path>` | Path to a custom Frida JS agent file, used instead of (or alongside) the bundled `core.js` |
| _(positional)_ | `any` | package name, PID, or binary path | The target to attach to or spawn |

When no positional argument (and no `-t`) is provided, `dwarf_args.any` is an empty string, triggering the interactive wizard path.

Sources: [dwarf_debugger/ui/app.py:157-173]()

---

## Session Types

The `-t` flag sets the session type string, which `AppWindow` passes to `SessionManager.create_session()` to select the appropriate `Session` subclass.

| Value | Target format | Description |
|-------|--------------|-------------|
| `android` | package name or PID (integer) | Attaches to or spawns an Android process via USB Frida server |
| `ios` | PID (integer) | Attaches to an iOS process via USB Frida server |
| `local` | binary path + optional arguments | Spawns or attaches to a process on the local machine |
| `remote` | host:port or similar | Connects to a remote Frida server |

When `-t android` or `-t ios` is used, the UI also surfaces the `DeviceBar` widget for managing the Frida server on the connected device. See [Device Window and Device Bar](#5.2) for details.

Sources: [dwarf_debugger/ui/app.py:701-715](), [README.md:38-48]()

---

## No-Argument Mode (Attach Wizard)

When `dwarf` is run with no arguments, `AppWindow` detects that `dwarf_args.any == ''` and creates a `WelcomeDialog`. The main window hides itself until the user selects a session type and target from the wizard.

**Diagram: AppWindow startup decision**

```mermaid
flowchart LR
    A["AppWindow.__init__"] --> B{"dwarf_args.any == ''?"}
    B -->|"Yes"| C["WelcomeDialog\n(modal)\nonSessionSelected → _start_session"]
    B -->|"No"| D["print('* Starting new Session')\n_start_session(dwarf_args.target)"]
    C --> E["self.hide()"]
    D --> F["session_manager.create_session(session_type)"]
```

Sources: [dwarf_debugger/ui/app.py:156-173]()

The `WelcomeDialog.onSessionSelected` signal is wired to `AppWindow._start_session`, passing the chosen session type string as its argument.

---

## Custom Frida Agent (`-s` flag)

When `-s <path>` is provided, the path is stored in `dwarf_args.script`. This is used in two places:

1. **Script loading:** `run_dwarf()` / the `Dwarf` core passes the script content alongside `core.js` to the Frida session during attach or spawn.
2. **Console panel pre-population:** In `AppWindow._create_ui_elem('console')`, if `dwarf_args.script` is a valid path, the JS console is pre-loaded with the file's content so the user can edit and re-run it interactively.

Sources: [dwarf_debugger/ui/app.py:538-541]()

---

## Argument-to-Code Entity Mapping

**Diagram: dwarf_args fields to AppWindow behaviour**

```mermaid
flowchart TD
    CLI["dwarf CLI invocation"] --> P["run_dwarf()\nargument parser"]
    P --> AA["dwarf_args.any\n(positional target)"]
    P --> AT["dwarf_args.target\n(session type string)"]
    P --> AS["dwarf_args.script\n(custom JS path)"]
    P --> AD["dwarf_args.debug_script\n(bool)"]

    AA -->|"empty string"| W["WelcomeDialog shown\nAppWindow.hide()"]
    AA -->|"non-empty"| S["_start_session(dwarf_args.target)"]

    AT --> SM["SessionManager.create_session(session_type)"]

    AS --> C1["Dwarf.spawn() / Dwarf.attach()\n(loads alongside core.js)"]
    AS --> C2["ConsoleWidget\n(pre-populates JS editor)"]

    AD --> DM["'Debug' menu added to menu bar\n(_menu_reload_core, _menu_debug_dwarf_js)"]
```

Sources: [dwarf_debugger/ui/app.py:44-173](), [dwarf_debugger/ui/app.py:284-288](), [dwarf_debugger/ui/app.py:538-541]()

---

## Usage Examples

The following examples are drawn directly from the project README.

**Interactive wizard (no arguments):**
```
dwarf
```

**Attach to an Android package by name:**
```
dwarf -t android com.facebook.katana
```

**Attach to an Android process by PID:**
```
dwarf -t android 2145
```

**Attach to an iOS process by PID:**
```
dwarf -t ios 2145
```

**Spawn a local binary with arguments:**
```
dwarf -t local /usr/bin/cat /etc/shadow
```

**Spawn with a custom Frida agent:**
```
dwarf -t android -s /path/to/agent.js com.facebook.katana
dwarf -t local -s /path/to/agent.js /usr/bin/cat /etc/shadow
```

Sources: [README.md:29-48]()

---

## Related Commands

The following related commands are documented on their own pages. They share the same underlying Frida integration but have distinct purposes:

| Command | Page | Purpose |
|---------|------|---------|
| `dwarf-trace` | [3.2](#3.2) | CLI-only Java and native function tracing |
| `dwarf-strace` | [3.3](#3.3) | CLI-only syscall tracing (arm64) |
| `dwarf-injector` | [3.4](#3.4) | Inject a JS script into a running process |
| `dwarf-creator` | [3.5](#3.5) | Scaffold a typed IDE project for Frida/Dwarf scripting |

---

# Page: dwarf-trace

# dwarf-trace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dwarf.py](dwarf.py)
- [dwarf_debugger/injector.py](dwarf_debugger/injector.py)
- [dwarf_debugger/lib/glue.py](dwarf_debugger/lib/glue.py)
- [dwarf_debugger/lib/tool.py](dwarf_debugger/lib/tool.py)
- [dwarf_debugger/trace.py](dwarf_debugger/trace.py)
- [trace.py](trace.py)

</details>



## Purpose and Scope

This page documents the `dwarf-trace` CLI command: its argument surface, the two tracing modes it supports (Java method tracing and native function tracing), the JavaScript it generates for each mode, and how it integrates with the shared CLI infrastructure.

`dwarf-trace` is a headless tool — it does not open the Dwarf GUI. For the interactive debugging UI, see [dwarf](#3.1). For syscall-level tracing, see [dwarf-strace](#3.3). For injecting arbitrary scripts, see [dwarf-injector](#3.4).

Sources: [dwarf_debugger/trace.py:1-183](), [README.md:74-96]()

---

## Entry Point and Class Hierarchy

The `dwarf-trace` console script maps to `dwarf_debugger.trace:main` (registered in `setup.py`). The `main()` function simply instantiates the `Trace` class.

**Execution flow diagram:**

```mermaid
flowchart TD
    entry["dwarf-trace (console script)"]
    main["main() in dwarf_debugger/trace.py"]
    TraceInit["Trace.__init__() via Tool.__init__()"]
    ParseArgs["glue.initialize_arg_parser()\n+ Trace.parse_arguments()"]
    GetScript["Trace.get_script()"]
    Attach["glue.attach_spawn_target(args, user_script)"]
    FridaSession["Frida session\n(spawn or attach)"]
    ScriptLoad["glue.load_script()\n-> script.exports.api(evaluateFunction)"]

    entry --> main
    main --> TraceInit
    TraceInit --> ParseArgs
    ParseArgs --> GetScript
    GetScript --> Attach
    Attach --> FridaSession
    FridaSession --> ScriptLoad
```

Sources: [dwarf_debugger/trace.py:181-182](), [dwarf_debugger/lib/tool.py:1-21](), [dwarf_debugger/lib/glue.py:186-239]()

---

## Tool Base Class

`Trace` extends `Tool` ([dwarf_debugger/lib/tool.py:1-21]()). `Tool.__init__` drives the entire lifecycle:

| Step | What happens |
|------|-------------|
| 1 | `glue.initialize_arg_parser()` creates the shared `ArgParser` with `-t`, `-dev`, and positional `any`/`args` |
| 2 | `Trace.parse_arguments(parser)` adds the trace-specific flags |
| 3 | `self.arguments_parser.parse_args()` resolves all flags |
| 4 | `Trace.get_script()` builds the Frida JS payload |
| 5 | `glue.attach_spawn_target(self.arguments, user_script)` spawns or attaches and injects the script |

The script returned by `get_script()` is passed to `glue.load_script()`, which injects it via `script.exports.api(0, 'evaluateFunction', [user_script])` after `core.js` is initialized.

Sources: [dwarf_debugger/lib/tool.py:1-21](), [dwarf_debugger/lib/glue.py:127-163]()

---

## Arguments Reference

### Shared arguments (from `glue.initialize_arg_parser`)

| Flag | Type | Description |
|------|------|-------------|
| `-t`, `--target` | `str` | Session type: `local`, `android`, `ios`, `remote`. Default: `local` |
| `-dev`, `--device` | `str` | ADB device serial (when multiple devices are connected) |
| `any` | positional | Path, PID, or package name of the target |
| `args` | positional (variadic) | Extra arguments forwarded to the spawned process (local targets only) |

### Trace-specific arguments (from `Trace.parse_arguments`)

| Flag | Short | Type | Description |
|------|-------|------|-------------|
| `--java` | `-j` | `str` | Fully-qualified Java method to trace (e.g. `java.io.File.$init`) |
| `--native` | `-n` | `str` | Native address or symbol to trace (see address formats below) |
| `--native-registers` | `-nr` | `str` | Comma-separated list of register names to read on each hit |

Exactly one of `--java` or `--native` must be provided. If neither is given, the tool prints help and exits with code 2.

Sources: [dwarf_debugger/trace.py:22-49](), [dwarf_debugger/lib/glue.py:20-32]()

---

## Java Tracing Mode (`--java`)

### Input format

The argument must be a fully-qualified class path with the method appended as the last component, separated by dots:

```
java.io.File.$init
android.app.Activity.onCreate
com.example.MyClass.someMethod
```

### Script generation logic

[dwarf_debugger/trace.py:53-83]() performs the following:

1. Split the argument on `.` — the last component is the method name; the rest rejoin as the class name.
2. If the method is `$init` (constructor), emit `hookJavaConstructor('<class>')`. Otherwise, emit `hookJavaMethod('<class>', '<method>')`.
3. The callback logs `this.$className` and `this.method`, then iterates `arguments[]` printing each argument's `.toString()` value and `.$className` (if defined).

### Output format

```
java.io.File $init
    /data  - java.io.File
    misc

java.io.File $init
    /data/misc  - java.io.File
    user
```

Each block contains:
- Header line: `<$className> <method>`
- One line per argument: `<value> - <argClassName>` (the `- <argClassName>` part is omitted when the argument has no `$className`)
- A trailing blank line separating invocations

### Java script generation flow

```mermaid
flowchart TD
    Input["--java java.io.File.$init"]
    Split["Split on '.' -> clazz=['java','io','File'], method='$init'"]
    Check["method == '$init'?"]
    Constructor["fnc = 'hookJavaConstructor'\nfmt_args = ['java.io.File']"]
    Method["fnc = 'hookJavaMethod'\nfmt_args = ['java.io.File', method]"]
    Emit["Emit JS: fnc + callback template\nwith '.'.join(fmt_args)"]

    Input --> Split
    Split --> Check
    Check -->|"yes"| Constructor
    Check -->|"no"| Method
    Constructor --> Emit
    Method --> Emit
```

Sources: [dwarf_debugger/trace.py:53-83]()

---

## Native Tracing Mode (`--native`)

### Supported address formats

`--native` accepts four distinct input forms. The parsing logic ([dwarf_debugger/trace.py:84-177]()) selects the appropriate JS resolution strategy based on the string shape:

| Format | Example | Resolution strategy |
|--------|---------|---------------------|
| Absolute hex address | `0xdc00d0d0` | Direct `trace(<int>)` call |
| Module @ offset | `libtarget.so@0x1234` | `Process.findModuleByName()` + `hookModuleInitialization` fallback |
| Symbol name | `popen` | `Module.findExportByName(null, exportName)` |
| Symbol + offset | `open+0x32` | `Module.findExportByName` then `.add(offset)` |

### Address parsing flowchart

```mermaid
flowchart TD
    Input["--native <target_address_str>"]
    CheckHex["starts with '0x'?"]
    AbsAddr["Parse as int(target, 16)\ntrace(absolute_address)"]
    CheckAt["contains '@'?"]
    ModuleAt["Split on '@'\nmoduleName + offset\nProcess.findModuleByName()\n-> hookModuleInitialization if null"]
    SymbolPlus["Split on '+'\nsymbolName + optional offset\nModule.findExportByName(null, exportName)\n-> s.add(offset)"]

    Input --> CheckHex
    CheckHex -->|"yes"| AbsAddr
    CheckHex -->|"no"| CheckAt
    CheckAt -->|"yes"| ModuleAt
    CheckAt -->|"no"| SymbolPlus
```

Sources: [dwarf_debugger/trace.py:104-146]()

### The `trace()` function

All four address formats converge into a call to a locally-defined `trace(address)` function emitted in the script. That function calls `Interceptor.attach(address, { onEnter, onLeave })`:

- **`onEnter`**: prints `-->` followed by `this.context.pc`. For each register listed in `--native-registers`, prints the register name, its raw value, and attempts `rVal.readUtf8String()` (suppressed on error, only attempted when `rVal.toInt32() > 0`).
- **`onLeave`**: prints `<--` followed by `retVal`.

### Register capture

`--native-registers` / `-nr` accepts a comma-separated string, e.g. `x0,x1,sp`. The string is passed verbatim into the emitted JS as:

```js
var tracedRegisters = 'x0,x1,sp';
tracedRegisters = tracedRegisters.split(',');
```

Register names must match the names exposed by Frida's `CpuContext` for the target architecture (e.g. `x0`–`x28`, `sp`, `pc` on arm64; `rax`, `rbx`, `rsp` on x86-64).

### Example native output

```
--> 0x7f9a3c0012
  x0 0x7fff5fbff8a0 /etc/shadow
  x1 0x0
  sp 0x7fff5fbff860
 <-- 0x5
```

Sources: [dwarf_debugger/trace.py:148-177]()

---

## Module-Not-Yet-Loaded Handling

When using `module@offset` format and the module is not currently loaded, the emitted script calls `hookModuleInitialization(moduleName, callback)`. Inside the callback, after the module loads, it calls `removeModuleInitializationBreakpoint(moduleName)` and then resolves the final address as `m.base.add(offset)`. Both `hookModuleInitialization` and `removeModuleInitializationBreakpoint` are functions provided by the `core.js` agent at runtime.

Sources: [dwarf_debugger/trace.py:116-129]()

---

## Script Injection Pipeline

The script returned by `Trace.get_script()` flows through the shared glue infrastructure before reaching the target:

```mermaid
sequenceDiagram
    participant T as "Trace.get_script()"
    participant G as "glue.attach_spawn_target()"
    participant S as "glue.spawn() / glue.attach()"
    participant L as "glue.load_script()"
    participant F as "Frida script (core.js)"
    participant Agent as "core.js agent in target"

    T->>G: "user_script (JS string)"
    G->>S: "args, device, user_script"
    S->>L: "proc, user_script, spawned"
    L->>F: "create_script(core.js)"
    F->>Agent: "script.load() -> exports.init()"
    L->>Agent: "exports.api(0, 'evaluateFunction', [user_script])"
    Agent-->>Agent: "eval trace callback, attach Interceptor"
    Agent-->>L: "console.log output via send()"
```

Sources: [dwarf_debugger/lib/glue.py:127-183](), [dwarf_debugger/lib/tool.py:19-20]()

---

## Usage Examples

### Java constructor tracing (Android)

```sh
dwarf-trace -t android --java java.io.File.$init com.facebook.katana
```

### Java method tracing (Android)

```sh
dwarf-trace -t android --java android.app.Activity.onCreate com.example.app
```

### Native symbol tracing with registers (Android arm64)

```sh
dwarf-trace -t android --native --native-registers x0,x1,sp open+0x32 com.example.app
dwarf-trace -t android --native --native-registers x0,x1,sp popen com.example.app
```

### Native tracing by module offset (Android)

```sh
dwarf-trace -t android --native --native-registers x0,x1,sp libtarget.so@0x1234 com.example.app
```

### Native tracing by absolute address (Android)

```sh
dwarf-trace -t android --native --native-registers x0,x1,sp 0xdc00d0d0 com.example.app
```

### Local binary tracing

```sh
dwarf-trace -t local --native --native-registers rax,rsp open /usr/bin/cat /etc/shadow
```

Sources: [README.md:74-96]()

---

## Error Conditions

| Condition | Behaviour |
|-----------|-----------|
| Neither `--java` nor `--native` provided | Prints help and exits with code 2 |
| `--java` argument has fewer than 2 dot-separated components | Prints usage hint and exits with code 2 |
| `--native` value is not parseable (bad hex, bad format) | Calls internal `die()`: prints error message and exits with code 2 |
| Export symbol not found at runtime | JS logs `"<exportName> not found in exports"` to the Frida console |
| Module not found at runtime (non-`@` format) | No fallback; the symbol search silently returns null and logs accordingly |

Sources: [dwarf_debugger/trace.py:44-50](), [dwarf_debugger/trace.py:88-102](), [dwarf_debugger/trace.py:140-145]()

---

# Page: dwarf-strace

# dwarf-strace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dwarf_debugger/injector.py](dwarf_debugger/injector.py)
- [dwarf_debugger/lib/core.js](dwarf_debugger/lib/core.js)
- [dwarf_debugger/lib/glue.py](dwarf_debugger/lib/glue.py)
- [dwarf_debugger/lib/tool.py](dwarf_debugger/lib/tool.py)
- [dwarf_debugger/strace.py](dwarf_debugger/strace.py)
- [dwarf_debugger/trace.py](dwarf_debugger/trace.py)
- [dwarf_debugger/ui/device_window.py](dwarf_debugger/ui/device_window.py)
- [setup.py](setup.py)
- [strace.py](strace.py)
- [trace.py](trace.py)

</details>



This page documents the `dwarf-strace` command: its purpose, arguments, architecture-specific constraints, and the Frida JavaScript payload it generates to intercept system calls within a target module.

For information about the shared CLI infrastructure all tools (including `dwarf-strace`) are built on, see [4.3](#4.3). For the other CLI tracing tool that covers Java and native function tracing, see [3.2](#3.2).

---

## Overview

`dwarf-strace` is a CLI tool that traces system calls (syscalls) made from within a specified loaded module in a target process. It works by scanning the module's executable memory ranges for the arm64 `svc #0` instruction and attaching Frida interceptors to each site. When a traced site is hit, the syscall number is read from register `x8` and resolved against a built-in lookup table.

> **Architecture note:** `dwarf-strace` is currently **arm64 only**. Attempting to use it on any other architecture will print an error and produce no trace output.

---

## Entry Point and Class Structure

The command is registered in `setup.py` as:

```
dwarf-strace = dwarf_debugger.strace:main
```

[setup.py:53]()

The `main()` function simply instantiates the `Strace` class:

[dwarf_debugger/strace.py:68-69]()

`Strace` inherits from `Tool`, which handles the full lifecycle — argument parsing, target resolution, Frida session setup, and script injection — in its constructor. `Strace` only needs to implement two methods:

| Method | Responsibility |
|---|---|
| `parse_arguments(parser)` | Register the `-m`/`--module` argument |
| `get_script()` | Return the Frida JS payload as a string |

[dwarf_debugger/lib/tool.py:1-26]()

---

## Execution Flow

**Diagram: dwarf-strace execution path from entrypoint to Frida**

```mermaid
flowchart TD
    main["main()"] --> Strace["Strace.__init__()"]
    Strace --> Tool["Tool.__init__()"]
    Tool --> glue_init["glue.initialize_arg_parser()"]
    glue_init --> parse_args["Strace.parse_arguments(parser)\nadds -m / --module"]
    parse_args --> argparse["argparse.parse_args()"]
    argparse --> get_script["Strace.get_script()\nreturns JS string"]
    get_script --> attach_spawn["glue.attach_spawn_target(args, user_script)"]
    attach_spawn --> device["frida.get_local_device()\nor get_usb_device()\nor get_remote_device()"]
    device --> load_script["glue.load_script()\nloads core.js + strace JS into target"]
```

Sources: [dwarf_debugger/strace.py:21-69](), [dwarf_debugger/lib/tool.py:1-26](), [dwarf_debugger/lib/glue.py:186-239]()

---

## Arguments

`dwarf-strace` inherits the standard arguments from `glue.initialize_arg_parser()` and adds one of its own.

| Argument | Type | Required | Description |
|---|---|---|---|
| `-t` / `--target` | `str` | No (default: `local`) | Session type: `local`, `android`, `ios`, `remote` |
| `--device` | `str` | No | ADB device serial for multi-device setups |
| `any` | positional | Yes | PID, package name, or binary path |
| `-m` / `--module` | `str` | Yes | Name of the module to trace syscalls in |

If `-m` is omitted, `get_script()` prints an error, calls `arguments_parser.print_help()`, and exits with code 2.

[dwarf_debugger/strace.py:22-34]()

### Example Usage

```sh
# Trace syscalls in libc.so of a locally spawned binary
dwarf-strace -t local -m libc.so /path/to/binary

# Trace syscalls in libssl.so of an Android process
dwarf-strace -t android -m libssl.so com.example.app
```

---

## Generated Frida Script

`get_script()` returns a multi-part JavaScript string that is injected into the target process via `glue.load_script()` → `script.exports.api(0, 'evaluateFunction', [user_script])`.

[dwarf_debugger/strace.py:30-65]()

### Script Structure

**Diagram: Structure of the generated strace JS payload**

```mermaid
flowchart LR
    subgraph "Strace.get_script() JS output"
        table["table\ndict: syscall_number -> name\n(arm64, 0-292)"]
        strace_fn["strace(fridaModule)\n1. fridaModule.enumerateRanges('--x')\n2. Memory.scanSync(range.base, range.size,\n   '01 00 00 d4')\n3. Interceptor.attach(match.address, ...)"]
        arch_check["if Process.arch === 'arm64'\n  resolve module by name\n  call strace(m)"]
        deferred["hookModuleInitialization(moduleName, ...)\ncalls strace() after module loads"]
        not_impl["else: console.log(arch + ' not implemented')"]
    end

    table --> strace_fn
    strace_fn --> arch_check
    arch_check -->|"module already loaded"| strace_fn
    arch_check -->|"module not yet loaded"| deferred
    deferred --> strace_fn
    arch_check -->|"wrong arch"| not_impl
```

Sources: [dwarf_debugger/strace.py:36-65]()

### Syscall Detection Mechanism

The script does not use a Frida API like `Stalker`. Instead, it performs a raw memory scan:

1. **`fridaModule.enumerateRanges('--x')`** — lists all executable memory ranges belonging to the module.
2. **`Memory.scanSync(range.base, range.size, '01 00 00 d4')`** — scans each range for the 4-byte little-endian encoding of the arm64 `svc #0` instruction (opcode `0xd4000001`), which is the standard user-space syscall instruction on arm64.
3. **`Interceptor.attach(match.address, ...)`** — installs an `onEnter` hook at every match site.

On each invocation:
- Register `x8` is read as an integer: `parseInt(this.context['x8'])`
- The integer is resolved against `table` to get the syscall name
- Output format: `syscall N <number> [<name>]`

[dwarf_debugger/strace.py:39-48]()

### Syscall Table

The `table` constant is a JavaScript object literal embedded directly in the script, mapping integer syscall numbers to their string names. It covers the arm64 Linux syscall ABI, from `0: 'io_setup'` through `292: 'syscalls'`.

A representative sample:

| Number | Name |
|---|---|
| 56 | `openat` |
| 57 | `close` |
| 63 | `read` |
| 64 | `write` |
| 198 | `socket` |
| 203 | `connect` |
| 221 | `execve` |
| 222 | `mmap` |
| 278 | `getrandom` |

[dwarf_debugger/strace.py:37]()

### Deferred Module Handling

If `Process.findModuleByName(moduleName)` returns `null` or `undefined` at script load time, the script calls `hookModuleInitialization(moduleName, callback)`. This function is part of the Dwarf core agent (`lib/core.js`) and sets a breakpoint that fires when the module is first mapped. When it fires, `removeModuleInitializationBreakpoint(moduleName)` is called to clean up, and then `strace()` is invoked against the freshly loaded module.

[dwarf_debugger/strace.py:53-60]()

---

## Relationship to Other CLI Tools

All CLI tools share the `Tool` base class and the `glue` layer. The primary difference between `dwarf-strace` and `dwarf-trace` is the nature of the generated script:

| Tool | Class | Hook mechanism | Scope |
|---|---|---|---|
| `dwarf-strace` | `Strace` | `Memory.scanSync` + `Interceptor.attach` | arm64 syscall sites in one module |
| `dwarf-trace` | `Trace` | `Interceptor.attach` or `Java.use` | Single native address or Java method |
| `dwarf-injector` | `Injector` | User-provided `.js` file | Arbitrary |

Sources: [dwarf_debugger/strace.py:21-69](), [dwarf_debugger/trace.py:21-182](), [dwarf_debugger/injector.py:21-47](), [dwarf_debugger/lib/tool.py:1-26]()

---

# Page: dwarf-injector

# dwarf-injector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dwarf.py](dwarf.py)
- [dwarf_debugger/injector.py](dwarf_debugger/injector.py)
- [dwarf_debugger/lib/glue.py](dwarf_debugger/lib/glue.py)
- [dwarf_debugger/lib/tool.py](dwarf_debugger/lib/tool.py)
- [dwarf_debugger/trace.py](dwarf_debugger/trace.py)
- [trace.py](trace.py)

</details>



This page documents the `dwarf-injector` command-line tool: its arguments, execution flow, and how it uses the shared CLI infrastructure to inject a JavaScript file into a target process via Frida.

For details on the glue layer that handles Frida session setup (device selection, attach/spawn, and script loading), see [Glue Layer](#4.3). For the `dwarf-creator` tool that can invoke `dwarf-injector` indirectly, see [dwarf-creator](#3.5).

---

## Purpose

`dwarf-injector` attaches to (or spawns) a target process and evaluates a user-supplied JavaScript file inside it. The script runs within the Frida agent environment alongside the bundled `core.js` agent, giving it access to both the Frida JS API and the Dwarf API surface.

It is the recommended path for iterative scripting workflows where a project is scaffolded by `dwarf-creator` and the user edits a `.js` file that gets injected on each run.

---

## Invocation Paths

There are two ways `dwarf-injector` is reached at runtime:

**Invocation flow diagram**

```mermaid
flowchart TD
    A["dwarf-injector (console script)"] --> B["dwarf_debugger/injector.py : main()"]
    C["dwarf-creator (console script)"] -->|"session type suffix 'i'\ne.g. 'ai'" | B
    B --> D["Injector.__init__() via Tool.__init__()"]
    D --> E["glue.initialize_arg_parser()"]
    D --> F["Injector.parse_arguments(parser)"]
    D --> G["Injector.get_script()"]
    G --> H["open(arguments.script).read()"]
    D --> I["glue.attach_spawn_target(arguments, user_script)"]
```

Sources: [dwarf_debugger/injector.py:46-47](), [dwarf_debugger/lib/tool.py:1-20](), [dwarf_debugger/lib/glue.py:186-239]()

---

## Command-Line Arguments

`dwarf-injector` inherits the base arguments registered by `glue.initialize_arg_parser()` and adds three of its own via `Injector.parse_arguments()`.

### Inherited arguments (from `glue.initialize_arg_parser`)

| Argument | Long form | Type | Description |
|---|---|---|---|
| `-t` | `--target` | `str` | Session type: `local`, `android`, `ios`, `remote`. Default: `local` |
| `-dev` | `--device` | `str` | ADB device serial, for multi-device setups |
| *(positional)* | `any` | `str` | Target: path, PID, or package name |
| *(positional)* | `args` | `list` | Extra arguments forwarded to spawned process (local only) |

Sources: [dwarf_debugger/lib/glue.py:20-32]()

### Injector-specific arguments (from `Injector.parse_arguments`)

| Argument | Long form | Action | Description |
|---|---|---|---|
| `-s` | `--script` | `store` (str) | Path to a `.js` file to inject into the target |
| `-bs` | `--break-start` | `store_true` | Pass `break_at_start=True` to `exports.init()`, suspending execution at entry |
| `-ds` | `--debug-script` | `store_true` | Pass `is_debug=True` to `exports.init()`, enabling verbose output from the Frida agent |

Sources: [dwarf_debugger/injector.py:22-37]()

---

## Class Structure

**Code entity diagram**

```mermaid
classDiagram
    class Tool {
        +arguments_parser
        +arguments
        +__init__()
        +parse_arguments(parser)
        +get_script()
    }
    class Injector {
        +parse_arguments(parser)
        +get_script()
    }
    Tool <|-- Injector
    Tool ..> glue_initialize_arg_parser : "calls"
    Tool ..> glue_attach_spawn_target : "calls"
    Injector ..> os_path_exists : "checks script path"
```

Sources: [dwarf_debugger/injector.py:21-43](), [dwarf_debugger/lib/tool.py:1-20]()

- `Injector` is defined in [dwarf_debugger/injector.py:21-47]() and subclasses `Tool` from [dwarf_debugger/lib/tool.py:1-20]().
- `Tool.__init__` orchestrates the full lifecycle: parse args → call `get_script()` → call `glue.attach_spawn_target()`.
- `Injector.parse_arguments` registers the three injector-specific flags onto the shared parser object.
- `Injector.get_script` reads the file at `arguments.script` and returns its content as a string. If `--script` was not provided, or the path does not exist, it returns `None`.

---

## Script Injection Flow

Once `get_script()` returns the user script content, control passes to `glue.attach_spawn_target()`, which resolves a Frida device, decides between attach and spawn, and delegates to `glue.load_script()`.

**Detailed injection sequence**

```mermaid
sequenceDiagram
    participant INJ as "Injector (injector.py)"
    participant TOOL as "Tool.__init__ (tool.py)"
    participant GLUE as "glue.attach_spawn_target (glue.py)"
    participant FRIDA as "frida Python API"
    participant AGENT as "core.js agent (in target)"

    INJ->>TOOL: Injector() triggers Tool.__init__()
    TOOL->>GLUE: glue.initialize_arg_parser()
    TOOL->>INJ: parse_arguments(parser)
    TOOL->>INJ: get_script() -> user_script str or None
    TOOL->>GLUE: attach_spawn_target(arguments, user_script)
    GLUE->>FRIDA: frida.get_local/usb/remote_device()
    GLUE->>FRIDA: device.attach(pid) or device.spawn(pkg)
    GLUE->>GLUE: load_script(args, proc, user_script)
    GLUE->>FRIDA: proc.create_script(core.js, runtime='v8')
    GLUE->>FRIDA: script.load()
    GLUE->>AGENT: script.exports.init(break_start, is_debug, spawned)
    GLUE->>AGENT: script.exports.api(0, 'evaluateFunction', [user_script])
    GLUE->>GLUE: sys.stdin.read()  [blocks until interrupted]
```

Sources: [dwarf_debugger/lib/tool.py:1-20](), [dwarf_debugger/lib/glue.py:127-183](), [dwarf_debugger/lib/glue.py:186-239]()

Key steps in `glue.load_script` ([dwarf_debugger/lib/glue.py:127-183]()):

1. Reads `lib/core.js` from the package resource path.
2. Creates and loads a Frida script with V8 runtime.
3. Calls `script.exports.init(break_start, is_debug, spawned)` — the values of `--break-start` and `--debug-script` propagate here.
4. Loads any registered plugin agents via `script.exports.api(0, 'evaluateFunction', [...])`.
5. If `user_script` is not `None`, evaluates it in the agent context with the same `evaluateFunction` call.
6. Returns; the parent `attach_spawn_target` blocks on `sys.stdin.read()` to keep the process alive.

---

## Flag Behavior Details

### `--break-start` (`-bs`)

Corresponds to the `break_start` variable read at [dwarf_debugger/lib/glue.py:145-148](). When `True`, it is forwarded as the first argument to `exports.init()`, which instructs the Frida agent in `core.js` to suspend execution at process entry before any user code runs.

### `--debug-script` (`-ds`)

Corresponds to the `is_debug` variable read at [dwarf_debugger/lib/glue.py:141-144](). When `True`, it enables verbose diagnostic output from the agent. Useful when the injected script or `core.js` internals are misbehaving.

### `--script` (`-s`)

`Injector.get_script()` ([dwarf_debugger/injector.py:39-43]()) checks `os.path.exists` before reading the file. If the path does not exist, it silently returns `None` and no user script is evaluated — only `core.js` and any plugin agents load.

---

## Usage Examples

Spawn an Android package and inject a script, breaking at start:

```
dwarf-injector -t android -s ./my_agent.js -bs com.example.app
```

Attach to a local binary by PID:

```
dwarf-injector -t local -s ./hook.js 1234
```

Inject with debug output from the Frida agent:

```
dwarf-injector -t android -s ./hook.js -ds com.example.app
```

Use a specific USB device (multiple devices connected):

```
dwarf-injector -t android -dev emulator-5554 -s ./hook.js com.example.app
```

Sources: [README.md:51-72](), [dwarf_debugger/injector.py:21-47]()

---

## Indirect Invocation via `dwarf-creator`

`dwarf-creator` accepts session type codes with an `i` suffix (e.g., `ai` for Android inject, `li` for local inject). When such a type is selected, `dwarf-creator` scaffolds a project with Frida and Dwarf API typings and generates a launch script that calls `dwarf-injector` with the appropriate `-t` and `-s` arguments.

The README workflow ([README.md:51-72]()) illustrates this pattern: the user runs `dwarf-creator`, selects `ai`, and the tool wires up the project so that the normal run command invokes `dwarf-injector` with the scaffolded `.js` file.

Sources: [README.md:51-72]()

---

# Page: dwarf-creator

# dwarf-creator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dwarf.py](dwarf.py)

</details>



`dwarf-creator` is an interactive CLI tool for scaffolding a Dwarf/Frida scripting project. It walks through a short set of prompts to produce a directory with IDE-ready autocompletion typings for both the Frida and Dwarf APIs, and optionally wires up `dwarf-injector` for inject-mode sessions. This page covers only the `dwarf-creator` entrypoint. For the injector that inject-mode sessions delegate to, see [dwarf-injector](#3.4). For the main debugger UI, see [dwarf](#3.1).

---

## What It Does

`dwarf-creator` creates a local project directory containing:

- A starter script file ready for Frida/Dwarf scripting
- Frida API type definitions (for IDE autocompletion)
- Dwarf API type definitions
- A launcher that invokes `dwarf` or `dwarf-injector` with the correct session type and target

The result is a project that can be opened in IntelliJ IDEA or VS Code and immediately provides inline documentation and autocompletion for both `frida` and `dwarf` APIs.

Sources: [README.md:52-72]()

---

## Interactive Prompt Flow

When invoked with no arguments, `dwarf-creator` presents a sequential set of prompts. Each prompt shows a default value derived from the current directory name or common defaults.

**Prompt sequence:**

| Prompt | Default | Accepts |
|---|---|---|
| `project path` | Current working directory | Absolute or relative path |
| `project name` | Basename of the project path | Any string |
| `Session type` | `local` | `L`, `A`, `I`, `R`, or an inject variant |
| `target package` *(inject only)* | Example package | Package name or PID |

**Session type codes:**

| Code | Full Name | Description |
|---|---|---|
| `L` | local | Attach to a local binary on the host machine |
| `A` | android | Attach to an Android process via USB/ADB |
| `I` | iOS | Attach to an iOS process via USB |
| `R` | remote | Attach to a remote Frida server |

Appending `i` to any session code selects **inject mode**, which routes execution through `dwarf-injector` instead of the standard `dwarf` debugger UI.

**Inject mode examples:**

| Input | Meaning |
|---|---|
| `ai` | Android inject |
| `li` | Local inject |
| `ii` | iOS inject |
| `ri` | Remote inject |

Sources: [README.md:52-72]()

---

## Session Type Routing

The session type entered at the prompt determines which tool is ultimately used to run the project.

**Session routing diagram:**

```mermaid
flowchart TD
    start["dwarf-creator (interactive prompts)"]
    typeInput["Session type input\n(L / A / I / R / ai / li / ii / ri)"]
    
    start --> typeInput
    
    typeInput -->|"L, A, I, or R\n(no trailing i)"| dwarfUI["dwarf (debugger UI)\nSession type passed as -t flag"]
    typeInput -->|"Lx + trailing i\n(e.g., ai, li)"| injector["dwarf-injector\nSession type + target package\npassed as arguments"]
    
    dwarfUI --> launchL["dwarf -t local <path>"]
    dwarfUI --> launchA["dwarf -t android <package>"]
    dwarfUI --> launchI["dwarf -t ios <pid>"]
    dwarfUI --> launchR["dwarf -t remote <target>"]
    
    injector --> injectTarget["Target package or PID\ncollected at 'target package' prompt"]
```

Sources: [README.md:52-72]()

---

## Project Scaffold Contents

After prompts are answered, `dwarf-creator` writes the project to the specified path. The scaffold is designed to be immediately usable in any IDE that supports TypeScript or JavaScript type definitions.

**Scaffold structure diagram:**

```mermaid
flowchart TD
    root["&lt;project_path&gt;/&lt;project_name&gt;/"]
    
    root --> typings["typings/\n(API type definitions)"]
    root --> script["agent.js\n(starter script)"]
    root --> launcher["dwarf launcher script\nor dwarf-injector config"]
    
    typings --> fridaTypings["frida.d.ts\n(Frida API typings)"]
    typings --> dwarfTypings["dwarf.d.ts\n(Dwarf API typings)"]
```

The typings files enable IDEs to provide autocompletion and inline documentation when writing Frida interceptor code that also calls Dwarf's API surface.

Sources: [README.md:52-72]()

---

## Full Example Session

The following is a complete example of a `dwarf-creator` session creating an Android inject project:

```
$ dwarf-creator
project path (/home/igio90/test):
> 
project name (test):
> 
Session type (local)
[*] L (local)
[*] A (android)
[*] I (iOS)
[*] R (remote)

append i to use dwarf-injector (ai | android inject)
> ai
target package (com.whatsapp)
> com.whatsapp
```

After this, the project directory is created and can be opened in an IDE:

```
$ (./intelliJ || ./vsCode).open(/home/igio90/test)
    .echo('enjoy scripting with frida and dwarf api autocompletition and in-line doc')

$ ./dwarf if myOs == 'unix' else 'dwarf.bat'
```

In this example:
- Session type `ai` = Android + inject → `dwarf-injector` is used as the launcher
- Target package `com.whatsapp` is passed as the injection target
- The resulting project opens in IntelliJ or VS Code with full autocompletion

Sources: [README.md:52-72]()

---

## Relationship to Other CLI Tools

`dwarf-creator` is distinct from the other entrypoints in that it does not attach to any process itself. It is a one-time project generator. The actual debugging or injection is performed by the generated launcher.

**Entrypoint relationships:**

```mermaid
flowchart LR
    creator["dwarf-creator\n(setup.py entrypoint)"]
    
    subgraph "Generated project launcher"
        dwarfLauncher["dwarf\n(standard session types)"]
        injectorLauncher["dwarf-injector\n(inject session types)"]
    end
    
    creator -->|"non-inject: L, A, I, R"| dwarfLauncher
    creator -->|"inject: li, ai, ii, ri"| injectorLauncher
    
    injectorLauncher -->|"-s agent.js"| target["Target process\n(via Frida)"]
    dwarfLauncher -->|"-t <type> <target>"| target
```

For details on the arguments accepted by the generated launchers:
- `dwarf` launcher arguments: see [dwarf](#3.1)
- `dwarf-injector` launcher arguments: see [dwarf-injector](#3.4)

Sources: [README.md:52-72]()

---

## Notes

- The `project path` default is based on the current working directory at the time `dwarf-creator` is invoked.
- The `project name` default is the basename of the resolved project path.
- Inject mode (`ai`, `li`, etc.) triggers an additional `target package` prompt not shown for non-inject sessions.
- The generated typings are static copies shipped with the `dwarf_debugger` package, not fetched at runtime.

---

# Page: Core Debugger Engine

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

# Page: Dwarf Class

# Dwarf Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dwarf_debugger/lib/adb.py](dwarf_debugger/lib/adb.py)
- [dwarf_debugger/lib/core.py](dwarf_debugger/lib/core.py)
- [dwarf_debugger/lib/session/session.py](dwarf_debugger/lib/session/session.py)
- [dwarf_debugger/ui/app.py](dwarf_debugger/ui/app.py)
- [dwarf_debugger/ui/panels/panel_java_trace.py](dwarf_debugger/ui/panels/panel_java_trace.py)
- [dwarf_debugger/ui/widgets/device_bar.py](dwarf_debugger/ui/widgets/device_bar.py)
- [dwarf_debugger/version.py](dwarf_debugger/version.py)

</details>



The `Dwarf` class is the core Python-side debugger engine. It owns the Frida session, manages script loading, maintains all breakpoint and watchpoint state, tracks thread contexts, and emits PyQt5 signals that drive UI updates. Every active debugging session holds exactly one `Dwarf` instance.

This page covers `dwarf_debugger/lib/core.py` exclusively. For the `Session` class that instantiates `Dwarf` and wires it to the UI, see [Session Management](#4.2). For the glue layer used by CLI tools, see [Glue Layer](#4.3). For the UI that subscribes to `Dwarf`'s signals, see [Application Window](#5.1).

---

## Class Overview

`Dwarf` subclasses `QObject` so that it can declare and emit PyQt5 signals. It is instantiated by `Session.__init__` and stored as `Session._dwarf`.

[dwarf_debugger/lib/core.py:40-161]()

**Constructor signature:**

```python
Dwarf(session=None, parent=None, device=None)
```

| Parameter | Type | Purpose |
|-----------|------|---------|
| `session` | `Session` | Owning session (unused directly at construction; passed for context) |
| `parent` | `AppWindow` | The main PyQt5 window; stored as `self._app_window` |
| `device` | `frida.core.Device` | Initial Frida device; may be `None` and set later via `device` setter |

Sources: [dwarf_debugger/lib/core.py:110-160]()

---

## Nested Exceptions

Two exception classes are defined directly inside `Dwarf`:

| Exception | Raised when |
|-----------|-------------|
| `Dwarf.NoDeviceAssignedError` | `attach()` or `spawn()` is called but `self._device` is `None` |
| `Dwarf.CoreScriptNotFoundError` | `load_script()` cannot find `lib/core.js` on disk |

Sources: [dwarf_debugger/lib/core.py:41-47]()

---

## Instance State

The constructor initializes state across several logical groups:

**Frida session state**

| Field | Type | Purpose |
|-------|------|---------|
| `_device` | `frida.core.Device` | Active Frida device |
| `_pid` | `int` | PID of attached process (`0` when idle) |
| `_package` | `str` or `None` | Package/binary name when spawned |
| `_process` | `frida.core.Session` | Live Frida session object |
| `_script` | `frida.core.Script` | Loaded Frida script object |
| `_spawned` | `bool` | `True` if Dwarf spawned the process (vs. attach) |
| `_resumed` | `bool` | `True` once `device.resume()` has been called |

**Breakpoint dictionaries**

| Field | Key type | Value type |
|-------|----------|------------|
| `breakpoints` | `int` (address) | `Breakpoint` (BREAKPOINT_NATIVE) |
| `java_breakpoints` | `str` (class.method) | `Breakpoint` (BREAKPOINT_JAVA) |
| `objc_breakpoints` | `str` (class:::method) | `Breakpoint` (BREAKPOINT_OBJC) |
| `module_initialization_breakpoints` | `str` (module name) | `Breakpoint` (BREAKPOINT_INITIALIZATION) |
| `java_class_initialization_breakpoints` | `str` (class name) | `Breakpoint` (BREAKPOINT_INITIALIZATION) |
| `watchpoints` | `str` (hex address) | `Watchpoint` |

**Context / thread state**

| Field | Type | Purpose |
|-------|------|---------|
| `contexts` | `dict[str, Context]` | Maps `str(tid)` → `Context` for each paused thread |
| `context_tid` | `int` | TID of the currently focused thread |
| `_arch` | `str` | Target architecture (e.g. `arm64`, `x64`) |
| `_platform` | `str` | Target OS platform |
| `_pointer_size` | `int` | Pointer size in bytes |
| `java_available` | `bool` | Whether the target has a JVM |

**Subsystem references**

| Field | Class | Purpose |
|-------|-------|---------|
| `database` | `Database` | In-memory module info store |
| `io` | `IO` | Memory read helpers |
| `disassembler` | `Disassembler` | Capstone-backed disassembly |
| `_kernel` | `Kernel` | Kernel-mode helpers |

Sources: [dwarf_debugger/lib/core.py:113-161]()

---

## Session Lifecycle

### Diagram: Session Lifecycle Methods

```mermaid
sequenceDiagram
    participant "Session" as Sess
    participant "Dwarf" as D
    participant "frida.Device" as Dev
    participant "frida.Script" as Script
    participant "core.js" as Agent

    Sess->>D: "attach(pid) or spawn(package)"
    D->>Dev: "device.attach(pid) / device.spawn(package)"
    Dev-->>D: "_process (frida.core.Session)"
    D->>D: "emit onProcessAttached([pid, name])"
    D->>D: "load_script()"
    D->>Script: "process.create_script(core.js, runtime='v8')"
    D->>Script: "script.load()"
    D->>Agent: "script.exports.init(break_at_start, debug, spawned, True)"
    D->>D: "resume_proc()"
    D->>Agent: "dwarf_api('evaluateFunction', plugin_agent)"
    D->>D: "emit onScriptLoaded()"

    Note over D: On breakpoint/event:
    Agent-->>D: "on_message(payload='cmd:::args')"
    D->>D: "_on_message() dispatches signal"

    Sess->>D: "detach()"
    D->>Agent: "dwarf_api('_detach')"
    D->>Script: "script.unload()"
    D->>Dev: "process.detach()"
    D->>D: "reinitialize()"
```

Sources: [dwarf_debugger/lib/core.py:257-427]()

### `attach(pid, script=None, print_debug_error=True)`

Attaches to an already-running process.

- `pid` may be an `int`, a `[pid, name]` list, or a process name string (resolved via `device.get_process()`).
- Raises `NoDeviceAssignedError` if `_device` is `None`.
- On success: emits `onProcessAttached([pid, name])`, then calls `load_script()`.
- On Frida errors (`ProcessNotFoundError`, `TimedOutError`, etc.) raises a plain `Exception` with the error text.

Sources: [dwarf_debugger/lib/core.py:257-317]()

### `spawn(package, args=None, script=None, break_at_start=False)`

Spawns a new process and immediately attaches.

- On local devices, passes `[package] + args` to `device.spawn()`; on remote devices, passes only `package`.
- Sets `_spawned = True`, which causes `detach()` to also call `device.kill(pid)`.
- Special case: `package == '-'` attaches to Dwarf's own Python PID.
- Emits `onProcessAttached([pid, package])`, then calls `load_script(spawned=True, break_at_start=break_at_start)`.
- Returns the spawned PID.

Sources: [dwarf_debugger/lib/core.py:400-427]()

### `load_script(script=None, spawned=False, break_at_start=False)`

Injects `lib/core.js` into the target.

1. Reads `core.js` from the package's `lib/` directory (raises `CoreScriptNotFoundError` if absent).
2. Calls `process.create_script(content, runtime="v8")`.
3. Registers `_on_message` and `_on_script_destroyed` handlers.
4. Calls `script.exports.init(break_at_start, is_debug, spawned, True)` — the fourth argument (`True`) is fixed.
5. Calls `resume_proc()` immediately.
6. Injects each plugin's agent via `dwarf_api('evaluateFunction', plugin_agent)`.
7. If `script` path is provided, reads it and calls `dwarf_api('evaluateFunction', user_script)`.
8. Emits `onScriptLoaded()`.

Sources: [dwarf_debugger/lib/core.py:331-393]()

### `detach()`

Gracefully tears down the session:

1. Calls `dwarf_api('_detach')` to notify the agent.
2. Calls `_script.unload()`.
3. Calls `_process.detach()`.
4. If `_spawned`, calls `device.kill(pid)` (ignoring `ProcessNotFoundError`).

Sources: [dwarf_debugger/lib/core.py:319-329]()

### `resume_proc()`

Calls `device.resume(pid)` exactly once. Guards against double-resume using `_spawned` and `_resumed` flags. Silently ignores `frida.InvalidOperationError`.

Sources: [dwarf_debugger/lib/core.py:429-436]()

### `reinitialize()`

Resets all session-level state back to defaults without destroying the `Dwarf` object itself. Called from `_on_detached` and `_on_script_destroyed`.

Sources: [dwarf_debugger/lib/core.py:162-189]()

---

## `dwarf_api()` — Frida Export Dispatcher

```python
dwarf_api(api, args=None, tid=0)
```

This is the single gateway for calling any function exposed by the `core.js` agent.

**Behavior:**
1. Returns early if `_pid == 0` or `_process is None`.
2. If `tid == 0` (default), uses `self.context_tid` as the target thread — except when `api == 'release'`, which iterates and releases all threads in `self.contexts`.
3. Normalises `args` to a list if it is not already.
4. Posts `{"type": str(tid)}` to the script to unblock waiting JS threads.
5. Calls `self._script.exports.api(tid, api, args)` and returns the result.
6. On any exception, calls `self.log_event(str(e))` and returns `None`.

### Diagram: `dwarf_api` Call Path

```mermaid
flowchart TD
    caller["Caller (Python UI or Dwarf method)"]
    dwarf_api["dwarf_api(api, args, tid)"]
    guard["pid==0 or process is None?"]
    release_check["api == 'release'?"]
    multi_release["Iterate self.contexts\nPost + release each tid"]
    single_call["script.post({'type': str(tid)})\nscript.exports.api(tid, api, args)"]
    error_handler["log_event(str(e))\nreturn None"]
    result["Return result"]

    caller --> dwarf_api
    dwarf_api --> guard
    guard -- "Yes" --> result
    guard -- "No" --> release_check
    release_check -- "Yes + tid==0" --> multi_release
    release_check -- "No" --> single_call
    multi_release --> result
    single_call --> result
    single_call -- "Exception" --> error_handler
```

Sources: [dwarf_debugger/lib/core.py:471-500]()

---

## Breakpoint Management

All breakpoint operations follow the pattern: validate input → call `dwarf_api()` → the agent fires a callback message → `_on_message` updates `self.breakpoints` (or equivalent dict) and emits an `onAdd*` signal.

### Breakpoint Methods

| Method | Agent API called | Dict updated | Signal emitted |
|--------|-----------------|--------------|----------------|
| `breakpoint_native(input_)` | `putBreakpoint` | `breakpoints` | `onAddNativeBreakpoint` |
| `breakpoint_java(input_)` | `putBreakpoint` | `java_breakpoints` | `onAddJavaBreakpoint` |
| `breakpoint_objc(input_)` | `putBreakpoint` | `objc_breakpoints` | `onAddObjCBreakpoint` |
| `breakpoint_module_initialization(input_)` | `putModuleInitializationBreakpoint` | `module_initialization_breakpoints` | `onAddModuleInitializationBreakpoint` |
| `breakpoint_java_class_initialization(input_)` | `putJavaClassInitializationBreakpoint` | `java_class_initialization_breakpoints` | `onAddJavaClassInitializationBreakpoint` |

All methods accept an optional `input_` string. If omitted, they open an `InputDialog` to prompt the user.

The `breakpoint_deleted` message from the agent removes the corresponding entry and emits `onDeleteBreakpoint`.

Sources: [dwarf_debugger/lib/core.py:502-556](), [dwarf_debugger/lib/core.py:691-704]()

---

## Watchpoint Management

| Method | Agent API | Effect |
|--------|-----------|--------|
| `add_watchpoint(ptr=None)` | `addWatchpoint` | Prompts if `ptr` is `None`; emits `onWatchpointAdded` via message callback |
| `remove_watchpoint(ptr)` | `removeWatchpoint` | Emits `onWatchpointRemoved` via message callback |
| `is_address_watched(ptr)` | — | Returns `True` if `hex(ptr)` is in `self.watchpoints` |

Sources: [dwarf_debugger/lib/core.py:438-443](), [dwarf_debugger/lib/core.py:582-583](), [dwarf_debugger/lib/core.py:250-255]()

---

## Thread Context Tracking

When the agent hits a breakpoint, it sends a `set_context` message payload. `_on_apply_context` handles it:

- **On first context** (`reason == -1`): Initialises `_arch`, `_platform`, `_pointer_size`, `java_available`.
- **On subsequent contexts**: Creates a `Context` object from `context_data['context']` and stores it as `self.contexts[str(tid)]`.
- Sets `self.context_tid` to the first arriving TID if not already set.

`current_context()` returns `self.contexts[str(context_tid)]` or `None`.

When the agent sends `release`, the corresponding entry is deleted from `self.contexts` and `onThreadResumed` is emitted.

Sources: [dwarf_debugger/lib/core.py:803-832](), [dwarf_debugger/lib/core.py:241-245]()

---

## Message Dispatch (`_on_message`)

`_on_message` is registered as the `message` event handler on the Frida script. Every message from `core.js` arrives here.

**Payload format:** `cmd:::arg1:::arg2:::...`

The method splits on `:::` and dispatches on `cmd`. All dispatch is synchronous within `QApplication.processEvents()`.

### Diagram: `_on_message` Dispatch Map

```mermaid
flowchart LR
    msg["message payload\ncmd:::args"]

    msg --> A["api_ping_timeout\n→ script.post(tid)"]
    msg --> B["backtrace\n→ onBackTrace.emit()"]
    msg --> C["set_context\n→ onSetModules / onSetRanges\n   onBackTrace / onApplyContext"]
    msg --> D["breakpoint_native_callback\n→ breakpoints[addr] = Breakpoint\n   onAddNativeBreakpoint.emit()"]
    msg --> E["breakpoint_java_callback\n→ java_breakpoints[name] = Breakpoint\n   onAddJavaBreakpoint.emit()"]
    msg --> F["breakpoint_objc_callback\n→ objc_breakpoints[name] = Breakpoint\n   onAddObjCBreakpoint.emit()"]
    msg --> G["module_initialization_callback\n→ module_initialization_breakpoints[name]\n   onAddModuleInitializationBreakpoint.emit()"]
    msg --> H["breakpoint_deleted\n→ remove from dict\n   onDeleteBreakpoint.emit()"]
    msg --> I["watchpoint_added\n→ watchpoints[hex] = Watchpoint\n   onWatchpointAdded.emit()"]
    msg --> J["watchpoint_removed\n→ watchpoints.pop(hex)\n   onWatchpointRemoved.emit()"]
    msg --> K["release\n→ contexts.pop(tid)\n   onThreadResumed.emit()"]
    msg --> L["release_js\n→ onRequestJsThreadResume.emit()"]
    msg --> M["java_trace\n→ onJavaTraceEvent.emit()"]
    msg --> N["update_modules / update_ranges\n→ onSetModules / onSetRanges"]
    msg --> O["enumerate_java_classes_*\n→ onEnumerate* signals"]
    msg --> P["memoryscan_result\n→ onMemoryScanResult.emit()"]
    msg --> Q["log\n→ onLogToConsole.emit()"]
    msg --> R["module_initialized\n→ database.put_module_info()\n   onModuleLoaded.emit()"]
```

Sources: [dwarf_debugger/lib/core.py:608-801]()

---

## Signals Reference

### Process Signals

| Signal | Payload | Emitted when |
|--------|---------|--------------|
| `onProcessAttached` | `[pid, name]` | `attach()` or `spawn()` succeeds |
| `onProcessDetached` | `[process, reason, crash_log]` | Frida `detached` event fires |
| `onScriptLoaded` | — | `load_script()` completes |
| `onScriptDestroyed` | — | Frida `destroyed` event fires on the script |

### Breakpoint Signals

| Signal | Payload | Emitted when |
|--------|---------|--------------|
| `onAddNativeBreakpoint` | `Breakpoint` | Agent confirms native breakpoint set |
| `onAddJavaBreakpoint` | `Breakpoint` | Agent confirms Java breakpoint set |
| `onAddObjCBreakpoint` | `Breakpoint` | Agent confirms ObjC breakpoint set |
| `onAddModuleInitializationBreakpoint` | `Breakpoint` | Agent confirms module init breakpoint |
| `onAddJavaClassInitializationBreakpoint` | `Breakpoint` | Agent confirms Java class init breakpoint |
| `onDeleteBreakpoint` | `list` (parts from payload) | Agent confirms breakpoint deletion |
| `onHitModuleInitializationBreakpoint` | `[tid, data]` | Module init breakpoint fires |
| `onHitJavaClassInitializationBreakpoint` | `str` (class name) | Java class init breakpoint fires |

### Context / Thread Signals

| Signal | Payload | Emitted when |
|--------|---------|--------------|
| `onApplyContext` | `dict` | `set_context` message arrives |
| `onContextChanged` | `str, str` (property, value) | `set_context_value` message arrives |
| `onThreadResumed` | `int` (tid) | Thread is released from a breakpoint |
| `onRequestJsThreadResume` | `int` (tid) | Agent requests Python to release thread |

### Data / Memory Signals

| Signal | Payload | Emitted when |
|--------|---------|--------------|
| `onSetModules` | `list` | Module list arrives (`set_context` or `update_modules`) |
| `onSetRanges` | `list` | Range list arrives |
| `onSearchableRanges` | `list` | Searchable ranges arrive |
| `onWatchpointAdded` | `Watchpoint` | Watchpoint confirmed by agent |
| `onWatchpointRemoved` | `str` (hex address) | Watchpoint removed by agent |
| `onMemoryScanResult` | `list` | Memory scan completes |
| `onSetData` | `list` | `set_data` message arrives (binary or plain) |
| `onBackTrace` | `dict` | Backtrace data arrives |
| `onModuleLoaded` | `list` | New module loaded in process |

### Logging Signals

| Signal | Payload | Purpose |
|--------|---------|---------|
| `onLogToConsole` | `str` | Routes `log` messages to the JS console panel |
| `onLogEvent` | `str` | Routes internal events to the events console |
| `onReceiveCmd` | `[message, data]` | Raw message before dispatch (for plugins) |

### Java / ObjC Enumeration Signals

| Signal | Purpose |
|--------|---------|
| `onEnumerateJavaClassesStart` / `Match` / `Complete` | Incremental Java class listing |
| `onEnumerateJavaMethodsComplete` | Java method listing complete |
| `onEnumerateObjCModules` | ObjC module list |
| `onEnumerateObjCClassesStart` / `Match` / `Complete` | ObjC class listing |
| `onEnumerateObjCMethodsStart` / `Match` / `Complete` | ObjC method listing |
| `onJavaTraceEvent` | Java method trace event |

Sources: [dwarf_debugger/lib/core.py:49-106]()

---

## Properties

| Property | Type | Notes |
|----------|------|-------|
| `arch` | `str` | Set from first `set_context` message |
| `pid` | `int` | `0` when no process is attached |
| `platform` | `str` | Set from first `set_context` message |
| `pointer_size` | `int` | Set from first `set_context` message |
| `process` | `frida.core.Session` | Raw Frida session object |
| `device` | `frida.core.Device` | Validated via `isinstance(value, frida.core.Device)` |
| `script` | `frida.core.Script` | Raw Frida script object |
| `package` | `str` | Package name when spawned |
| `resumed` | `bool` | `True` after first `resume_proc()` call |
| `kernel` | `Kernel` | Kernel subsystem instance |

Sources: [dwarf_debugger/lib/core.py:193-246]()

---

## Memory and Search Helpers

These are thin wrappers that delegate to `IO` or the agent:

| Method | Delegates to | Notes |
|--------|-------------|-------|
| `read_memory(ptr, length)` | `self.io.read()` | Returns bytes |
| `read_memory_async(ptr, length, callback)` | `self.io.read_async()` | `callback(ptr, data)` |
| `read_range(ptr)` | `self.io.read_range()` | Reads the full memory range containing `ptr` |
| `read_range_async(ptr, callback)` | `self.io.read_range_async()` | `callback(base, data, offset)` |
| `dump_memory(file_path, ptr, length)` | `read_memory()` + file I/O | Opens `QFileDialog` if `file_path` is `None` |
| `search(start, size, pattern)` | `dwarf_api('memoryScan', ...)` | Pattern is space-separated hex bytes |
| `search_list(ranges_list, pattern)` | `dwarf_api('memoryScanList', ...)` | Scans multiple ranges |

Sources: [dwarf_debugger/lib/core.py:564-595]()

---

## Session Persistence

Two methods support session save/restore:

- **`dump_session()`** — Returns `{'session': session_type, 'package': package, 'user_script': js_content}`. The JS content comes from `console_panel.get_js_console().function_content`.
- **`restart_proc()`** — Calls `dump_session()`, then `reinitialize()`, then `_app_window._restore_session(session)` to respawn/reattach with the same configuration.

Sources: [dwarf_debugger/lib/core.py:837-851]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dwarf_debugger/lib/core.py](dwarf_debugger/lib/core.py)
- [dwarf_debugger/lib/session/session.py](dwarf_debugger/lib/session/session.py)

</details>



This page documents the `Session` class defined in [dwarf_debugger/lib/session/session.py](), which manages the lifecycle of a single debugging engagement: from device and process selection through script loading, running, and final detachment.

Session Management sits between the UI layer and the core debugger engine. For details on the `Dwarf` class that `Session` wraps and delegates to, see [4.1](#4.1). For documentation on how `AppWindow` reacts to session signals, see [5.1](#5.1).

---

## Overview

`Session` is a thin coordination layer. Its responsibilities are:

1. Instantiating a `Dwarf` core object and assigning a Frida device to it.
2. Either showing a `DeviceWindow` dialog (interactive mode) or immediately attaching/spawning (CLI mode).
3. Building the **Process** main menu with keyboard shortcuts.
4. Emitting lifecycle signals (`onCreated`, `onStopped`, `onClosed`) so `AppWindow` can react.

`Session` does **not** own the Frida session object directly — that is held by `Dwarf`. `Session` acts as the bridge between UI intent and `Dwarf` operations.

Sources: [dwarf_debugger/lib/session/session.py:31-187]()

---

## Class and Exception Reference

| Symbol | Kind | Location |
|---|---|---|
| `Session` | `QObject` subclass | [dwarf_debugger/lib/session/session.py:31]() |
| `SessionUINotReadyException` | Exception | [dwarf_debugger/lib/session/session.py:26-28]() |
| `Dwarf` | Core engine instantiated by `Session` | [dwarf_debugger/lib/core.py:40]() |
| `DeviceWindow` | Modal dialog shown by `Session` | [dwarf_debugger/ui/device_window.py]() |

`SessionUINotReadyException` is declared as a module-level exception for use by `Session` subclasses when the UI is not yet ready to receive events.

Sources: [dwarf_debugger/lib/session/session.py:26-48]()

---

## Signals

`Session` emits three PyQt5 signals. All three carry no payload.

| Signal | When emitted |
|---|---|
| `onCreated` | After `initialize()` finishes setting up menus |
| `onStopped` | After `stop()` calls `dwarf.detach()` |
| `onClosed` | Immediately after `onStopped`, unconditionally |

```
onCreated = pyqtSignal(name='onCreated')
onStopped = pyqtSignal(name='onStopped')
onClosed  = pyqtSignal(name='onClosed')
```

Sources: [dwarf_debugger/lib/session/session.py:32-34]()

---

## Constructor

**`Session.__init__(parent=None, session_type='')`**

[dwarf_debugger/lib/session/session.py:36-46]()

At construction time:

1. A `Dwarf` instance is created with `self` as the `session` argument and `parent` (the `AppWindow`) as the Qt parent.
2. `session_type` is stored as `_session_type`.
3. If `args.any` is empty (no target specified on the command line), a `DeviceWindow` is constructed with `self.device_manager_type` as the device type hint. Subclasses override `device_manager_type` to pre-filter the device list (e.g. to USB-only for Android).

The `_menu` list, which accumulates `QMenu` objects for the main menu bar, is initialized to an empty list.

Sources: [dwarf_debugger/lib/session/session.py:36-46]()

---

## Properties

| Property | Type | Description |
|---|---|---|
| `dwarf` | `Dwarf` | The core debugger engine instance |
| `session_type` | `str` | The session type string (e.g. `'android'`, `'local'`) |
| `device_manager_type` | `str` | Device type filter for `DeviceWindow`; base class returns `''` |
| `main_menu` | `list[QMenu]` | Menu list populated by `_setup_menu()` |
| `session_ui_sections` | `list[str]` | Names of UI panels this session activates |
| `frida_device` | `None` | Overridden by subclasses to return a pre-selected `frida.Device` |

`session_ui_sections` returns the list `['breakpoints', 'bookmarks', 'threads', 'registers', 'console', 'watchpoints', 'backtrace', 'debug']` in the base class. Subclasses may extend or restrict this list.

Sources: [dwarf_debugger/lib/session/session.py:51-78]()

---

## Lifecycle

### Initialization Flow

**`Session.initialize()`** [dwarf_debugger/lib/session/session.py:89-93]()

Called by `AppWindow` after it has set up its UI panels. It:

1. Calls `_setup_menu()` to build the `QMenu` objects.
2. Emits `onCreated`.

**`Session._setup_menu()`** [dwarf_debugger/lib/session/session.py:95-108]()

Builds a single `QMenu` labelled `&Process` containing:

| Action | Keyboard Shortcut | Callback |
|---|---|---|
| Resume | F5 | `_on_proc_resume` |
| Restart | F9 | `_on_proc_restart` |
| Detach | F10 | `_on_detach` |
| *(separator)* | | |
| Step | F7 | `dwarf.dwarf_api('_step')` |
| Step call | F8 | `dwarf.dwarf_api('_step', 'call')` |
| Step block | *(none)* | `dwarf.dwarf_api('_step', 'block')` |

The populated `QMenu` is appended to `self._menu`. `AppWindow` reads `main_menu` and inserts these menus into its menu bar.

### Start Flow

**`Session.start(args)`** [dwarf_debugger/lib/session/session.py:110-144]()

`args` is the parsed argument namespace from the CLI (see [3.1](#3.1)). The method:

1. Connects `dwarf.onScriptDestroyed` → `self.stop`, so a script crash or external detach triggers the stop sequence.
2. Resolves the Frida device: if `args.device` is set, uses `frida.get_device(id=args.device)`; otherwise falls back to `self.frida_device` (subclass-provided).
3. **Interactive path** (`args.any == ''`): wires up `DeviceWindow` signals and calls `_device_window.show()`.
4. **Direct attach path** (`args.pid > 0`): calls `dwarf.attach(pid, script, False)` directly.
5. **Spawn path** (otherwise): calls `dwarf.spawn(args.any, args=args.args, script=args.script)`.

On failure in either direct path, `stop()` is called and the process exits.

### Stop Flow

**`Session.stop()`** [dwarf_debugger/lib/session/session.py:146-156]()

1. Calls `dwarf.detach()`. Catches `frida.InvalidOperationError` (device already gone) and `frida.PermissionDeniedError` (no kill permission) silently.
2. Emits `onStopped`.
3. Emits `onClosed`.

Sources: [dwarf_debugger/lib/session/session.py:89-156]()

---

## Session Lifecycle Diagram

**Diagram: Session lifecycle from construction to teardown**

```mermaid
stateDiagram-v2
    [*] --> "Constructed": "Session.__init__()"
    "Constructed" --> "Initialized": "Session.initialize()\n→ _setup_menu()\n→ emit onCreated"
    "Initialized" --> "WaitingForDevice": "start(args) — args.any == ''"
    "Initialized" --> "Attaching": "start(args) — args.pid > 0"
    "Initialized" --> "Spawning": "start(args) — args.any != ''"
    "WaitingForDevice" --> "Attaching": "DeviceWindow.onSelectedProcess"
    "WaitingForDevice" --> "Spawning": "DeviceWindow.onSpawnSelected"
    "WaitingForDevice" --> "Stopped": "DeviceWindow.onClosed"
    "Attaching" --> "Running": "dwarf.attach() succeeds"
    "Spawning" --> "Running": "dwarf.spawn() succeeds"
    "Attaching" --> "Stopped": "attach() raises Exception"
    "Spawning" --> "Stopped": "spawn() raises Exception"
    "Running" --> "Stopped": "stop() called\nor onScriptDestroyed"
    "Stopped" --> [*]: "emit onStopped + onClosed"
```

Sources: [dwarf_debugger/lib/session/session.py:36-156]()

---

## Device Window Wiring

When `args.any` is empty, `Session.start()` connects three `DeviceWindow` signals before calling `show()`:

| `DeviceWindow` signal | `Session` handler | Effect |
|---|---|---|
| `onSelectedProcess` | `_on_proc_selected(data)` | Extracts `(device, pid)`, sets `dwarf.device`, calls `dwarf.attach(pid)` |
| `onSpawnSelected` | `_on_spawn_selected(data)` | No-op in base class; subclasses override this |
| `onClosed` | `_on_device_dialog_closed()` | Calls `self.stop()` |

**`_on_proc_selected`** [dwarf_debugger/lib/session/session.py:170-179]() calls `utils.show_message_box` and then `stop()` if attachment fails, preventing the UI from hanging in a broken state.

**`_on_spawn_selected`** [dwarf_debugger/lib/session/session.py:182-183]() is intentionally empty in the base `Session`. Platform-specific subclasses (e.g. the Android session) implement the actual spawn logic here, since spawning a process on Android requires different parameters than on a local device.

Sources: [dwarf_debugger/lib/session/session.py:110-186]()

---

## Menu Action Callbacks

| Method | Frida/Dwarf call | Notes |
|---|---|---|
| `_on_proc_resume(tid=0)` | `dwarf.dwarf_api('resume')` then `dwarf.dwarf_api('release', tid)` | Skips `resume` if process already resumed |
| `_on_proc_restart()` | `dwarf.restart_proc()` | Delegates to `Dwarf`; see [dwarf_debugger/lib/core.py:837-844]() |
| `_on_detach()` | `dwarf.detach()` | Direct passthrough |

`_on_proc_resume` checks `dwarf.resumed` before issuing the `resume` API call, avoiding a double-resume error on an already-running process.

Sources: [dwarf_debugger/lib/session/session.py:158-168]()

---

## Relationship to `Dwarf` and `AppWindow`

**Diagram: Object ownership and signal connections at runtime**

```mermaid
flowchart TD
    AW["AppWindow\n(parent QWidget)"]
    SM["session_manager\n(holds Session)"]
    S["Session\n(session.py)"]
    D["Dwarf\n(core.py)"]
    DW["DeviceWindow\n(device_window.py)"]
    FR["frida.Device"]

    AW --> SM
    SM --> S
    S -->|"_dwarf"| D
    S -->|"_device_window"| DW

    DW -->|"onSelectedProcess"| S
    DW -->|"onSpawnSelected"| S
    DW -->|"onClosed"| S

    S -->|"onCreated\nonStopped\nonClosed"| AW

    D -->|"onProcessAttached\nonProcessDetached\nonScriptLoaded\n... (many signals)"| AW

    D -->|"device.attach / device.spawn"| FR

    D -->|"onScriptDestroyed → stop()"| S
```

Key ownership facts:
- `Session` owns `Dwarf` (creates it, holds `_dwarf`).
- `AppWindow` owns `Session` via `session_manager`.
- `Dwarf` holds a back-reference to `AppWindow` as `_app_window` (passed as `parent` at construction).
- `Dwarf.restart_proc()` [dwarf_debugger/lib/core.py:837-844]() reaches back into `AppWindow.session_manager` to reset `_session`, then calls `_app_window.session_stopped()` and `_app_window._restore_session(session)` — the one place the layering runs in reverse.

Sources: [dwarf_debugger/lib/session/session.py:36-48](), [dwarf_debugger/lib/core.py:837-851]()

---

## Session Dump and Restore

`Dwarf.dump_session()` [dwarf_debugger/lib/core.py:846-851]() captures the minimal state needed to reopen the same session:

```
{
    'session': session_manager.session.session_type,
    'package': self._package,
    'user_script': console_panel.get_js_console().function_content
}
```

This dictionary is produced by `restart_proc()` before tearing down the current state, and is passed back to `AppWindow._restore_session()` to relaunch.

Sources: [dwarf_debugger/lib/core.py:837-851]()

---

# Page: Glue Layer

# Glue Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dwarf_debugger/injector.py](dwarf_debugger/injector.py)
- [dwarf_debugger/lib/glue.py](dwarf_debugger/lib/glue.py)
- [dwarf_debugger/lib/tool.py](dwarf_debugger/lib/tool.py)
- [dwarf_debugger/trace.py](dwarf_debugger/trace.py)
- [trace.py](trace.py)

</details>



## Purpose and Scope

This page documents `dwarf_debugger/lib/glue.py`, which is the shared Frida session bootstrap used by all CLI tool entrypoints (`dwarf-trace`, `dwarf-strace`, `dwarf-injector`). It provides a common argument parser, device resolution, process attach/spawn helpers, script loading, and the agent message handler.

This page does **not** cover:
- The GUI-side attach/spawn flow used by the `dwarf` command — see [Dwarf Class](#4.1) and [Session Management](#4.2).
- The individual CLI tools that call into glue — see [CLI Reference](#3).
- Plugin system internals beyond how they are invoked here.

---

## Role in the System

All CLI tools inherit from the `Tool` base class ([dwarf_debugger/lib/tool.py:1-26]()). `Tool.__init__()` calls `glue.initialize_arg_parser()` to set up the argument parser, then calls `glue.attach_spawn_target()` with the parsed arguments and the tool-specific script string. This makes `glue.py` the single point responsible for bootstrapping a Frida session for all non-GUI workflows.

**Figure: Glue Layer in the CLI Call Stack**

```mermaid
flowchart TD
    CLI1["dwarf-trace\n(Trace class)"]
    CLI2["dwarf-strace\n(Strace class)"]
    CLI3["dwarf-injector\n(Injector class)"]

    Tool["Tool.__init__()\ndwarf_debugger/lib/tool.py"]

    IAP["glue.initialize_arg_parser()"]
    AST["glue.attach_spawn_target()"]
    ATT["glue.attach()"]
    SPN["glue.spawn()"]
    LS["glue.load_script()"]
    OM["glue.on_message()"]

    FridaDevice["frida.Device"]
    FridaProcess["frida.Session (process)"]
    CoreJS["lib/core.js"]
    UserScript["user_script (tool get_script())"]
    PluginAgents["plugin agent JS strings"]

    CLI1 --> Tool
    CLI2 --> Tool
    CLI3 --> Tool
    Tool --> IAP
    Tool --> AST
    AST --> ATT
    AST --> SPN
    ATT --> LS
    SPN --> LS
    AST --> FridaDevice
    FridaDevice --> ATT
    FridaDevice --> SPN
    LS --> CoreJS
    LS --> PluginAgents
    LS --> UserScript
    LS --> FridaProcess
    LS --> OM
```

Sources: [dwarf_debugger/lib/glue.py:1-240](), [dwarf_debugger/lib/tool.py:1-26]()

---

## `initialize_arg_parser()`

[dwarf_debugger/lib/glue.py:20-32]()

Returns a configured `ArgParser` instance (a thin subclass of `argparse.ArgumentParser` that prints help and exits on error). The following arguments are registered as the standard baseline shared by all tools:

| Argument | Flag | Type | Default | Description |
|---|---|---|---|---|
| `target` | `-t` / `--target` | `str` | `'local'` | Session type: `android`, `ios`, `local`, `remote` |
| `device` | `-dev` / `--device` | `str` | — | ADB device serial (optional, for multi-device setups) |
| `any` | positional | `str` | `''` | Path, PID, or package name of the target |
| `args` | positional (variadic) | `list` | `['']` | Additional arguments passed to spawned processes |

Each `Tool` subclass calls `parse_arguments(parser)` after `initialize_arg_parser()` to add its own tool-specific flags on top of these.

Sources: [dwarf_debugger/lib/glue.py:13-32](), [dwarf_debugger/lib/tool.py:1-10]()

---

## `attach_spawn_target()`

[dwarf_debugger/lib/glue.py:186-239]()

This is the top-level entry point called by `Tool.__init__()`. It:

1. Validates that `-t` or `-dev` has been supplied; exits if not.
2. Validates that a non-empty target (`any`) has been given.
3. Resolves the Frida `Device` object based on `args.target` or `args.device`:

| `args.target` value | Frida API called |
|---|---|
| `'local'` | `frida.get_local_device()` |
| `'android'` or `'ios'` | `frida.get_usb_device(5)` |
| `'remote'` | `frida.get_remote_device()` |
| — (only `--device` given) | `frida.get_device(id=args.device)` |

4. Attempts to parse `args.any` as an integer PID. If successful, calls `attach()`; otherwise calls `spawn()`.
5. After attach/spawn completes, blocks on `sys.stdin.read()` to keep the process alive.

Sources: [dwarf_debugger/lib/glue.py:186-239]()

---

## `attach()`

[dwarf_debugger/lib/glue.py:35-84]()

Attaches Frida to an already-running process. The `args.pid` field may arrive as:

- A string process name → resolved to a PID via `device.get_process(pid)`
- A list `[pid, name]` → the integer `pid` is extracted from index 0
- An `int` → used directly

Frida error conditions are caught and re-raised as plain `Exception` with a human-readable message. On success, calls `load_script()`.

**Handled Frida exceptions:**

| Exception | Message |
|---|---|
| `frida.ProcessNotFoundError` | `'Process not found (ProcessNotFoundError)'` |
| `frida.ProcessNotRespondingError` | `'Process not responding (ProcessNotRespondingError)'` |
| `frida.TimedOutError` | `'Frida timeout (TimedOutError)'` |
| `frida.ServerNotRunningError` | `'Frida not running (ServerNotRunningError)'` |
| `frida.TransportError` | `'Frida timeout was reached (TransportError)'` |

Sources: [dwarf_debugger/lib/glue.py:35-84]()

---

## `spawn()`

[dwarf_debugger/lib/glue.py:87-115]()

Spawns a new process and attaches to it. Behavior depends on device type:

- **Local device** (`device.type == 'local'`): calls `device.spawn([package] + package_args)`, supporting additional CLI arguments.
- **Remote device** (Android / iOS): calls `device.spawn(package)` only — extra args are not forwarded.
- **Special case `'-'`**: if `args.any` is `'-'`, attaches to the current Python process (`os.getpid()`) instead of spawning.

After attach, calls `load_script(..., spawned=True)` and then `device.resume(_pid)` to unpause the newly spawned process.

Sources: [dwarf_debugger/lib/glue.py:87-115]()

---

## `load_script()`

[dwarf_debugger/lib/glue.py:127-183]()

This is the core of the glue layer. It loads `core.js` into the target, initialises the agent, injects all plugin agents, and optionally evaluates the tool's `user_script`.

**Figure: `load_script()` Execution Flow**

```mermaid
sequenceDiagram
    participant GS as "glue.load_script()"
    participant FS as "frida.Session (proc)"
    participant SC as "frida.Script"
    participant PM as "plugin_manager (PluginManager)"
    participant AG as "core.js agent (in target)"

    GS->>GS: "read lib/core.js via utils.resource_path()"
    GS->>FS: "proc.create_script(script_content, runtime='v8')"
    FS-->>GS: "_script"
    GS->>SC: "_script.on('message', on_message)"
    GS->>SC: "_script.load()"
    SC->>AG: "agent initialised in target"
    GS->>SC: "_script.exports.init(break_start, is_debug, spawned)"
    AG-->>GS: "agent ready"
    GS->>PM: "plugin_manager.reload_plugins()"
    loop "for each plugin"
        PM-->>GS: "plugin_instance.__get_agent__()"
        GS->>SC: "_script.exports.api(0, 'evaluateFunction', [agent_js])"
        GS->>PM: "plugin_instance.set_script(_script)"
    end
    alt "user_script is not None"
        GS->>SC: "_script.exports.api(0, 'evaluateFunction', [user_script])"
    end
```

### Step-by-step breakdown

| Step | Code action |
|---|---|
| 1. Locate `core.js` | `utils.resource_path('lib/core.js')` — exits if not found |
| 2. Create script | `proc.create_script(script_content, runtime='v8')` |
| 3. Register message handler | `_script.on('message', on_message)` |
| 4. Load script | `_script.load()` |
| 5. Initialise agent | `_script.exports.init(break_start, is_debug, spawned)` |
| 6. Reload plugins | `plugin_manager.reload_plugins()` |
| 7. Inject plugin agents | `_script.exports.api(0, 'evaluateFunction', [plugin_js])` per plugin |
| 8. Set script reference | `plugin_instance.set_script(_script)` per plugin |
| 9. Inject user script | `_script.exports.api(0, 'evaluateFunction', [user_script])` if provided |

The `break_start` and `is_debug` values are read from `args.break_start` and `args.debug_script` respectively; both silently default to `False` if the attribute does not exist on the `args` object (accommodating tools that do not expose those flags).

Sources: [dwarf_debugger/lib/glue.py:127-183]()

---

## `on_message()`

[dwarf_debugger/lib/glue.py:118-124]()

The Frida message handler registered with `_script.on('message', on_message)`. Every message emitted by the agent calls this function. It iterates over all loaded plugins and calls `plugin_instance.on_frida_message(message, payload)` for each one. Failures are silently swallowed with a bare `except` to prevent one bad plugin from disrupting others.

```python
# dwarf_debugger/lib/glue.py:118-124
def on_message(message, payload):
    for plugin in plugin_manager.plugins:
        plugin_instance = plugin_manager.plugins[plugin]
        try:
            plugin_instance.on_frida_message(message, payload)
        except:
            pass
```

Note: in the CLI path there is no equivalent of the PyQt5 signal bus used in the GUI path (`Dwarf.onLogToConsole`, etc.). Agent output surfaces only through plugin handlers or via `console.log` statements that Frida prints to stdout.

Sources: [dwarf_debugger/lib/glue.py:118-124]()

---

## `PluginManager` at Module Level

[dwarf_debugger/lib/glue.py:10]()

A single `PluginManager(None)` instance is created at module import time and held as a module-level variable. Passing `None` as the parent means it operates without a GUI context. `load_script()` calls `plugin_manager.reload_plugins()` each time a session is started, so plugins are always freshly enumerated.

Sources: [dwarf_debugger/lib/glue.py:10]()

---

## `Tool` Base Class Integration

[dwarf_debugger/lib/tool.py:1-26]()

The `Tool` class is the bridge between individual CLI tools and `glue.py`. Its constructor is the only caller of `glue.initialize_arg_parser()` and `glue.attach_spawn_target()` in the CLI path.

**Figure: Tool subclass → glue.py function mapping**

```mermaid
flowchart LR
    subgraph "dwarf_debugger/lib/tool.py"
        TC["Tool.__init__()"]
        PA["Tool.parse_arguments(parser)\n(override in subclass)"]
        GS["Tool.get_script()\n(override in subclass)"]
    end

    subgraph "dwarf_debugger/lib/glue.py"
        IAP["initialize_arg_parser()"]
        AST["attach_spawn_target(args, user_script)"]
    end

    subgraph "CLI tools"
        INJ["Injector\ninjector.py"]
        TRC["Trace\ntrace.py"]
    end

    INJ -->|"inherits"| TC
    TRC -->|"inherits"| TC
    TC --> IAP
    TC --> PA
    TC --> GS
    TC --> AST
```

Each `Tool` subclass implements two methods:

| Method | Purpose |
|---|---|
| `parse_arguments(parser)` | Adds tool-specific flags to the shared `ArgParser` |
| `get_script()` | Returns a JavaScript string to inject as the `user_script`, or `None` |

Sources: [dwarf_debugger/lib/tool.py:1-26](), [dwarf_debugger/injector.py:21-44](), [dwarf_debugger/trace.py:21-182]()

---

## Error Handling Summary

`load_script()` catches the same set of Frida exceptions as `attach()`, but instead of re-raising them, it calls `utils.show_message_box(error_msg)` (a no-op or GUI dialog depending on context) and returns `1`. A return value of `0` signals success. The caller (`attach()` or `spawn()`) does not inspect the return value, so failures here do not propagate further up the call stack.

Sources: [dwarf_debugger/lib/glue.py:165-183]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dwarf_debugger/lib/adb.py](dwarf_debugger/lib/adb.py)
- [dwarf_debugger/ui/app.py](dwarf_debugger/ui/app.py)
- [dwarf_debugger/ui/panels/panel_java_trace.py](dwarf_debugger/ui/panels/panel_java_trace.py)
- [dwarf_debugger/ui/widgets/device_bar.py](dwarf_debugger/ui/widgets/device_bar.py)
- [dwarf_debugger/version.py](dwarf_debugger/version.py)
- [requirements.txt](requirements.txt)

</details>



This page describes the PyQt5 UI layer of Dwarf: how the main window is structured, how panels and dock widgets are created and destroyed during a session lifecycle, and how PyQt5 signals wire the UI components to the core debugger engine.

For documentation on the `Dwarf` core engine and its signal catalogue, see [Core Debugger Engine](#4). For the session lifecycle managed by `SessionManager`, see [Session Management](#4.2). For Android-specific UI elements like `DeviceBar`, see also [Device Window and Device Bar](#5.2).

---

## Overview

The UI layer is built on PyQt5 and centers on `AppWindow`, a `QMainWindow` subclass defined in [dwarf_debugger/ui/app.py](). `AppWindow` holds a central `QTabWidget` (`main_tabs`) and several `QDockWidget` panels arranged around it. All panels are created **lazily** — they are only instantiated when first requested, either by the session configuration or by an incoming debugger event.

UI elements are wired to the `Dwarf` core exclusively through PyQt5 signals. `AppWindow` subscribes to signals emitted by the `Dwarf` instance and routes data to the relevant panel without direct inter-panel coupling.

---

## Window Structure

**Diagram: AppWindow layout and component placement**

```mermaid
graph TD
    subgraph "AppWindow (QMainWindow)"
        MB["MenuBar\n_setup_main_menu()"]
        SB["StatusBar + QProgressBar\nprogressbar / statusbar"]

        subgraph "main_tabs (QTabWidget)"
            T1["debug\nQDebugPanel"]
            T2["modules\nModulesPanel"]
            T3["ranges\nRangesPanel"]
            T4["jvm-tracer\nJavaTracePanel"]
            T5["jvm-debugger\nJavaExplorerPanel"]
            T6["jvm-inspector\nJavaInspector"]
            T7["objc-inspector\nObjCInspector"]
            T8["data\nDataPanel"]
            T9["search\nSearchPanel"]
            T10["smali\nSmaliPanel"]
        end

        subgraph "DockWidgets (Left)"
            DL1["watchpoints_dwidget\nWatchpointsWidget"]
            DL2["breakpoint_dwiget\nBreakpointsWidget"]
            DL3["bookmarks_dwiget\nBookmarksWidget"]
        end

        subgraph "DockWidgets (Right)"
            DR1["registers_dock\nContextWidget"]
            DR2["backtrace_dock\nBacktraceWidget"]
            DR3["threads_dock\nThreadsWidget"]
        end

        subgraph "DockWidgets (Bottom)"
            DB1["console_dock\nConsoleWidget"]
        end
    end
```

Sources: [dwarf_debugger/ui/app.py:60-92](), [dwarf_debugger/ui/app.py:458-616]()

---

## Lazy UI Element Creation

All panels and dock widgets are created on demand by `_create_ui_elem(elem: str)`. The `elem` string is a lowercase key such as `"modules"`, `"registers"`, `"console"`, etc. Each created widget is tracked in the `_ui_elems` list.

**Diagram: _create_ui_elem dispatch map**

```mermaid
flowchart LR
    subgraph "AppWindow._create_ui_elem(elem)"
        Input["elem: str"]
    end

    Input -- "watchpoints" --> A["WatchpointsWidget\naddDockWidget(Left)"]
    Input -- "breakpoints" --> B["BreakpointsWidget\naddDockWidget(Left)"]
    Input -- "bookmarks" --> C["BookmarksWidget\naddDockWidget(Left)"]
    Input -- "registers" --> D["ContextWidget\naddDockWidget(Right)"]
    Input -- "console" --> E["ConsoleWidget\naddDockWidget(Bottom)"]
    Input -- "backtrace" --> F["BacktraceWidget\naddDockWidget(Right)"]
    Input -- "threads" --> G["ThreadsWidget\naddDockWidget(Right)"]
    Input -- "debug" --> H["QDebugPanel\nmain_tabs.addTab"]
    Input -- "modules" --> I["ModulesPanel\nmain_tabs.addTab"]
    Input -- "ranges" --> J["RangesPanel\nmain_tabs.addTab"]
    Input -- "jvm-tracer" --> K["JavaTracePanel\nmain_tabs.addTab"]
    Input -- "jvm-debugger" --> L["JavaExplorerPanel\nmain_tabs.addTab"]
    Input -- "jvm-inspector" --> M["JavaInspector\nmain_tabs.addTab"]
    Input -- "objc-inspector" --> N["ObjCInspector\nmain_tabs.addTab"]
    Input -- "data" --> O["DataPanel\nmain_tabs.addTab"]
    Input -- "search" --> P["SearchPanel\nmain_tabs.addTab"]
    Input -- "smali" --> Q["SmaliPanel\nmain_tabs.addTab"]
```

Sources: [dwarf_debugger/ui/app.py:458-616]()

Panels not in `_ui_elems` are imported locally at creation time (e.g., `from dwarf_debugger.ui.panels.panel_modules import ModulesPanel`). This avoids unnecessary imports at startup.

After creation, `onSystemUIElementCreated` is emitted with the element name and the widget instance, allowing plugins to receive a reference.

---

## Session Lifecycle Integration

`AppWindow` holds a `SessionManager` instance and connects to its three lifecycle signals:

| Signal | Handler | Effect |
|---|---|---|
| `sessionCreated` | `session_created()` | Builds menu, creates session UI elements, connects `Dwarf` signals |
| `sessionStopped` | `session_stopped()` | Clears tabs and dock widgets, resets `_ui_elems` |
| `sessionClosed` | `session_closed()` | Hides main window, re-shows `WelcomeDialog` if available |

On `session_created`, the session's `session_ui_sections` list determines which elements are immediately created. Dwarf core signals are also connected at this point.

Sources: [dwarf_debugger/ui/app.py:717-813]()

---

## Dwarf Core Signal Subscriptions

After a session is created, `AppWindow.session_created()` connects to the following signals on the `Dwarf` instance:

**Diagram: Dwarf → AppWindow signal wiring**

```mermaid
flowchart LR
    subgraph "Dwarf (core.py)"
        S1["onProcessAttached"]
        S2["onProcessDetached"]
        S3["onScriptLoaded"]
        S4["onSetRanges"]
        S5["onSetModules"]
        S6["onAddNativeBreakpoint"]
        S7["onApplyContext"]
        S8["onThreadResumed"]
        S9["onHitModuleInitializationBreakpoint"]
        S10["onSetData"]
        S11["onLogToConsole"]
        S12["onLogEvent"]
    end

    subgraph "AppWindow handlers"
        H1["_on_attached()\nsetWindowTitle"]
        H2["_on_detached()\nQDialogDetached or stop session"]
        H3["_on_script_loaded()\nrestore_session"]
        H4["_on_setranges()\nshow ranges tab"]
        H5["_on_setmodules()\nshow modules tab"]
        H6["_on_add_breakpoint()\nadd memory highlight"]
        H7["_apply_context()\nupdate registers/backtrace/jvm"]
        H8["on_tid_resumed()\nclear context widgets"]
        H9["_on_hit_module_initialization_breakpoint()\njump to module base"]
        H10["_on_set_data()\nshow data tab"]
        H11["_log_js_output()\nConsoleWidget.log"]
        H12["_log_event()\nevents_console.log"]
    end

    S1 --> H1
    S2 --> H2
    S3 --> H3
    S4 --> H4
    S5 --> H5
    S6 --> H6
    S7 --> H7
    S8 --> H8
    S9 --> H9
    S10 --> H10
    S11 --> H11
    S12 --> H12
```

Sources: [dwarf_debugger/ui/app.py:725-738](), [dwarf_debugger/ui/app.py:888-1082]()

---

## Menu Structure

The menu bar is built by `_setup_main_menu()` each time a session is created. It is cleared on `session_stopped`.

| Menu | Contents |
|---|---|
| **Dwarf** | Theme submenu (Black/Dark/Light), Update (if newer version), Close |
| **Session menu** | Provided by `session.main_menu`; contains Resume, Restart, Detach, Step actions |
| **Plugins** | One sub-menu per loaded plugin, populated via `plugin_instance.__get_top_menu_actions__()` |
| **View** | Panels submenu (Search, Modules, Ranges), Debug submenu, Hide/Show all dock widgets |
| **Debug** | Only shown when `dwarf_args.debug_script` is set; contains Reload core, Debug dwarf js |
| **Tools** | Populated from `prefs.get('tools')`; each entry launches an external command |
| **About** | Links to GitHub, documentation, API, Slack; Info dialog via `AboutDialog` |

Sources: [dwarf_debugger/ui/app.py:207-317]()

---

## `AppWindow` Signals

`AppWindow` itself emits three signals that plugins and external components can subscribe to:

| Signal | Signature | When emitted |
|---|---|---|
| `onRestart` | `()` | After a Dwarf self-update completes |
| `onSystemUIElementCreated` | `(str, QWidget)` | After any panel is created via `_create_ui_elem` |
| `onSystemUIElementRemoved` | `(str)` | When a tab is closed via `_on_close_tab` |
| `switchTabRequest` | `(str)` | Available for external callers to request tab switches |

Sources: [dwarf_debugger/ui/app.py:39-42]()

---

## `show_main_tab` and Tab Navigation

`show_main_tab(name: str)` is the primary method for switching the active tab. If the named element has not yet been created, it calls `_create_ui_elem` first. It maps the string key to a panel reference and calls `main_tabs.setCurrentIndex`.

```
show_main_tab('modules')   # creates ModulesPanel if needed, then focuses it
show_main_tab('jvm-tracer')
show_main_tab('data')
```

`jump_to_address(ptr, view=0, show_panel=True)` is a convenience wrapper that switches to the `debug` tab and delegates to `debug_panel.jump_to_address`.

Sources: [dwarf_debugger/ui/app.py:400-432]()

---

## Theme and Font

On construction, `AppWindow` reads the `dwarf_ui_theme` preference (defaulting to `"dark"`) and calls `utils.set_theme`. Three fonts are loaded from assets: `Anton.ttf`, `OpenSans-Regular.ttf`, and `OpenSans-Bold.ttf`. Font size defaults to 12px and is read from the `dwarf_ui_font_size` preference.

Window geometry and dock layout are persisted via `QSettings` to `dwarf_window_pos.ini` and restored on `session_created`. They are saved in `closeEvent`.

Sources: [dwarf_debugger/ui/app.py:99-130](), [dwarf_debugger/ui/app.py:816-834]()

---

## `DeviceBar` Widget

`DeviceBar` ([dwarf_debugger/ui/widgets/device_bar.py]()) is a `QWidget` used in the `DeviceWindow` dialog during the Android attach flow. It is only active when `device_type == 'usb'`.

It uses two `QThread` subclasses for background operations:

| Thread class | Signal(s) | Purpose |
|---|---|---|
| `DevicesUpdateThread` | `onAddDevice(dict)`, `onDevicesUpdated` | Calls `frida.get_device_manager().enumerate_devices()` and emits one `onAddDevice` per result |
| `FridaUpdateThread` | `onStatusUpdate(str)`, `onFinished`, `onError(str)` | Downloads frida-server `.xz`, extracts it, pushes to device via `Adb`, and starts the server |

The bar surface shows a status label and up to four context-sensitive buttons:

| Button | Condition shown |
|---|---|
| `_install_btn` ("Install Frida") | Frida not found on device |
| `_start_btn` ("Start Frida") | Frida present but not running |
| `_update_btn` ("Update Frida") | Older version running, newer available |
| `_restart_btn` ("Restart Frida") | Latest version already running |

`DeviceBar` emits three signals:

| Signal | Payload | Meaning |
|---|---|---|
| `onDeviceUpdated` | `str` (device id) | Frida is running and ready on the selected device |
| `onDeviceSelected` | `str` (device id) | User confirmed a device selection |
| `onDeviceChanged` | `str` (device id) | User changed the active device in the combo box |

Sources: [dwarf_debugger/ui/widgets/device_bar.py:32-496]()

---

## `JavaTracePanel`

`JavaTracePanel` ([dwarf_debugger/ui/panels/panel_java_trace.py:240-403]()) is the tab-hosted panel for Java method tracing. It is composed of two modes controlled by `setup_splitter` visibility:

- **Setup mode**: A horizontal splitter showing `trace_list` (classes selected for tracing) alongside `class_list` (all enumerated classes). Double-clicking a class in `class_list` moves it to `trace_list`.
- **Trace mode**: `setup_splitter` is hidden and `events_list` (`JavaTraceView`) is shown.

### Control Methods

| Method | Action |
|---|---|
| `start_trace()` | Calls `dwarf_api('startJavaTracer', [trace_classes])`, switches to trace mode |
| `pause_trace()` | Calls `dwarf_api('stopJavaTracer')`, stays in trace mode |
| `stop_trace()` | Calls `dwarf_api('stopJavaTracer')`, switches back to setup mode and clears events |

### Signal Connections

| Dwarf signal | Handler | Effect |
|---|---|---|
| `onJavaTraceEvent` | `on_event(data)` | Appends event dict to `JavaTraceView.data` |
| `onEnumerateJavaClassesStart` | `on_enumeration_start()` | Clears `class_list` |
| `onEnumerateJavaClassesMatch` | `on_enumeration_match(java_class)` | Adds class to `class_list`; auto-adds prefixed classes to `trace_list` |
| `onEnumerateJavaClassesComplete` | `on_enumeration_complete()` | Sorts both lists |

### Event Data Format

`on_event` receives a 4-tuple `(trace, event, clazz, data)`:

| Field | Type | Description |
|---|---|---|
| `trace` | `str` | Expected value: `"java_trace"` |
| `event` | `str` | `"enter"` (method called) or `"leave"` (method returned) |
| `clazz` | `str` | Fully qualified class and method name |
| `data` | `str` | Argument values (enter) or return value (leave), as a comma-separated string |

### `JavaTraceView` Custom Renderer

`JavaTraceView` (`QAbstractScrollArea`) renders trace events by painting directly in `paintEvent`. `enter` events are drawn as a right-pointing arrow polygon in `yellowgreen`; `leave` events as a left-pointing polygon in `crimson`. Auto-scroll to the bottom is disabled once the user manually scrolls up; it resumes when the user scrolls back to the bottom.

Sources: [dwarf_debugger/ui/panels/panel_java_trace.py:27-403]()

---

# Page: Application Window

# Application Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dwarf_debugger/lib/adb.py](dwarf_debugger/lib/adb.py)
- [dwarf_debugger/lib/core.py](dwarf_debugger/lib/core.py)
- [dwarf_debugger/lib/session/session.py](dwarf_debugger/lib/session/session.py)
- [dwarf_debugger/ui/app.py](dwarf_debugger/ui/app.py)
- [dwarf_debugger/ui/panels/panel_java_trace.py](dwarf_debugger/ui/panels/panel_java_trace.py)
- [dwarf_debugger/ui/widgets/device_bar.py](dwarf_debugger/ui/widgets/device_bar.py)
- [dwarf_debugger/version.py](dwarf_debugger/version.py)

</details>



This page documents `AppWindow`, the top-level `QMainWindow` subclass that owns all visible UI elements in the Dwarf GUI. It covers class construction, menu layout, panel and dock widget lifecycle, `SessionManager` integration, `PluginManager` integration, and the complete set of `Dwarf` signals that `AppWindow` subscribes to.

For information on how sessions are created and managed internally, see the Session Management page ([4.2](#4.2)). For the `Dwarf` core class and its signal catalogue, see the Dwarf Class page ([4.1](#4.1)). For individual panel descriptions, see Debug Panels ([5.3](#5.3)) and Java Trace Panel ([5.4](#5.4)).

---

## Overview

`AppWindow` lives in [dwarf_debugger/ui/app.py]() and subclasses `QMainWindow`. It is the root of the Qt widget tree. Every panel, dock widget, and menu item is either created by `AppWindow` directly or discovered through `SessionManager`.

`AppWindow` is constructed once per process (inside `run_dwarf()`). It holds references to:

- A `SessionManager` instance for session lifecycle
- A `PluginManager` instance for plugin discovery and injection
- A central `QTabWidget` (`main_tabs`) that hosts tab panels
- A collection of `QDockWidget` wrappers around the side panels
- A `QStatusBar` with an embedded `QProgressBar`

UI panels are **created lazily**: they do not exist until `_create_ui_elem(name)` is called. This means the memory and widget trees for panels like `RangesPanel` or `SmaliPanel` are only allocated once they are first needed.

Sources: [dwarf_debugger/ui/app.py:38-174]()

---

## Construction Sequence

**`AppWindow.__init__(dwarf_args, flags=None)`**

The diagram below shows the construction order and branches taken depending on whether a target was specified on the command line.

**Diagram: AppWindow Initialization Flow**

```mermaid
flowchart TD
    A["AppWindow.__init__()"] --> B["Create SessionManager\nconnect sessionCreated/Stopped/Closed"]
    B --> C["Create QProgressBar + QStatusBar"]
    C --> D["Create main_tabs (QTabWidget)\nset as central widget"]
    D --> E["Create PluginManager\ncall reload_plugins()"]
    E --> F{"dwarf_args.any == ''"}
    F -- "yes" --> G["Create WelcomeDialog\nconnect onSessionSelected → _start_session\nhide AppWindow\nshow WelcomeDialog"]
    F -- "no" --> H["call _start_session(dwarf_args.target)"]
```

Sources: [dwarf_debugger/ui/app.py:44-173]()

Key constructor details:

| Step | Code entity | Notes |
|---|---|---|
| Session lifecycle | `SessionManager(self)` | Signals: `sessionCreated`, `sessionStopped`, `sessionClosed` |
| Progress indicator | `QProgressBar` embedded in `QStatusBar` | Visible range set to `(0, 0)` (indeterminate); hidden by default |
| Central widget | `main_tabs = QTabWidget` | `setTabsClosable(True)`, `setMovable(False)` |
| Plugin loading | `PluginManager(self).reload_plugins()` | Loads any installed plugins immediately |
| Window geometry | `QSettings('dwarf_window_pos.ini')` | Restored in `session_created()`, saved in `closeEvent()` |
| Welcome dialog | `WelcomeDialog` | Only when no target; emits `onSessionSelected` to start a session |

Sources: [dwarf_debugger/ui/app.py:44-173]()

---

## Session Lifecycle Hooks

`AppWindow` connects three `SessionManager` signals at construction time and responds to each with a distinct method.

**Diagram: Session Lifecycle in AppWindow**

```mermaid
sequenceDiagram
    participant SM as "SessionManager"
    participant AW as "AppWindow"
    participant D as "Dwarf (core.py)"

    SM->>AW: "sessionCreated → session_created()"
    AW->>AW: "_setup_main_menu()"
    AW->>AW: "_create_ui_elem() × N (session_ui_sections)"
    AW->>D: "connect onProcessAttached, onProcessDetached,\nonScriptLoaded, onSetRanges, onSetModules,\nonAddNativeBreakpoint, onApplyContext,\nonThreadResumed, onHitModuleInitializationBreakpoint,\nonSetData"
    AW->>SM: "start_session(dwarf_args)"
    AW->>AW: "restoreGeometry / restoreState"
    AW->>AW: "showMaximized()"

    SM->>AW: "sessionStopped → session_stopped()"
    AW->>AW: "menu.clear()"
    AW->>AW: "main_tabs.clear()"
    AW->>AW: "removeDockWidget() × N"
    AW->>AW: "_initialize_ui_elements() (reset all panel refs to None)"

    SM->>AW: "sessionClosed → session_closed()"
    AW->>AW: "hide()"
    AW->>AW: "welcome_window.exec() OR close()"
```

Sources: [dwarf_debugger/ui/app.py:717-813]()

### `session_created()`

Called when `SessionManager` emits `sessionCreated`. This method:

1. Calls `_setup_main_menu()` to build the full menu bar.
2. Iterates `session.session_ui_sections` (default: `['breakpoints', 'bookmarks', 'threads', 'registers', 'console', 'watchpoints', 'backtrace', 'debug']`) and calls `_create_ui_elem()` for each.
3. Connects all Dwarf signals to local handlers.
4. Calls `session_manager.start_session(dwarf_args)` to trigger attach or spawn.
5. Restores saved window geometry from `QSettings`.
6. Calls `showMaximized()`.

### `session_stopped()`

Clears the menu bar and the tab widget, then tears down each dock widget that was created. All panel instance variables are reset to `None` by `_initialize_ui_elements()`.

### `session_closed()`

Hides the main window and re-shows the `WelcomeDialog` if one exists. If no welcome dialog was created (i.e. a target was specified at launch), the window closes entirely.

Sources: [dwarf_debugger/ui/app.py:717-813]()

---

## Menu Bar

`_setup_main_menu()` is called inside `session_created()` and rebuilds the menu bar from scratch each time a session starts.

**Diagram: Menu Bar Structure**

```mermaid
graph TD
    MB["menuBar()"]

    MB --> DwarfMenu["QMenu 'Dwarf'"]
    DwarfMenu --> Theme["QMenu 'Theme' (Black/Dark/Light)\n→ _set_theme()"]
    DwarfMenu --> Update["Action 'Update' (if _is_newer_dwarf)"]
    DwarfMenu --> Close["Action 'Close'"]

    MB --> SessionMenus["session.main_menu\n(list of QMenu)"]
    SessionMenus --> ProcMenu["QMenu '&Process'\nResume F5, Restart F9\nDetach F10\nStep F7, Step call F8, Step block"]

    MB --> PluginsMenu["QMenu 'Plugins'\n(one submenu per plugin)"]

    MB --> ViewMenu["QMenu 'View'"]
    ViewMenu --> PanelsMenu["QMenu 'Panels'\nSearch Ctrl+F3, Modules, Ranges"]
    ViewMenu --> DebugViewMenu["QMenu 'Debug' (debug_view_menu)"]
    ViewMenu --> HideAll["Action 'Hide all' Ctrl+F1\n→ _hide_all_widgets()"]
    ViewMenu --> ShowAll["Action 'Show all' Ctrl+F2\n→ _show_all_widgets()"]

    MB --> DebugMenu["QMenu 'Debug' (if debug_script)\nReload core, Debug dwarf js core"]

    MB --> ToolsMenu["QMenu 'Tools'\n(from prefs 'tools' key)"]

    MB --> AboutMenu["QMenu 'About'\nGitHub, Documentation, Api, Slack, Info"]
```

Sources: [dwarf_debugger/ui/app.py:207-317]()

The `Session` base class (`session.py`) always contributes a `Process` menu with F-key shortcuts for resume, restart, detach, and step operations.

---

## Panel and Dock Widget Inventory

All panels and dock widgets are created lazily through `_create_ui_elem(elem: str)`. The `elem` string is the canonical name used throughout the code. Calling `show_main_tab(name)` or iterating `session.session_ui_sections` triggers creation.

**Diagram: AppWindow Panel Hierarchy (code entities)**

```mermaid
graph TD
    AW["AppWindow (QMainWindow)"]

    AW --> MT["main_tabs (QTabWidget)"]
    AW --> SB["statusbar (QStatusBar)\n+ progressbar (QProgressBar)"]

    MT --> DP["debug_panel\n(QDebugPanel)\n'debug'"]
    MT --> JE["java_explorer_panel\n(JavaExplorerPanel)\n'jvm-debugger'"]
    MT --> JI["java_inspector_panel\n(JavaInspector)\n'jvm-inspector'"]
    MT --> OI["objc_inspector_panel\n(ObjCInspector)\n'objc-inspector'"]
    MT --> MP["modules_panel\n(ModulesPanel)\n'modules'"]
    MT --> RP["ranges_panel\n(RangesPanel)\n'ranges'"]
    MT --> SP["search_panel\n(SearchPanel)\n'search'"]
    MT --> DtP["data_panel\n(DataPanel)\n'data'"]
    MT --> JTP["java_trace_panel\n(JavaTracePanel)\n'jvm-tracer'"]
    MT --> SMP["smali_panel\n(SmaliPanel)\n'smali'"]

    AW --> WDW["watchpoints_dwidget\n(QDockWidget) Left"]
    WDW --> WP["watchpoints_panel\n(WatchpointsWidget)"]

    AW --> BDW["breakpoint_dwiget\n(QDockWidget) Left"]
    BDW --> BP["breakpoints_panel\n(BreakpointsWidget)"]

    AW --> BkDW["bookmarks_dwiget\n(QDockWidget) Left"]
    BkDW --> BkP["bookmarks_panel\n(BookmarksWidget)"]

    AW --> RDW["registers_dock\n(QDockWidget) Right"]
    RDW --> CP["context_panel\n(ContextWidget)"]

    AW --> CDW["console_dock\n(QDockWidget) Bottom"]
    CDW --> ConP["console_panel\n(ConsoleWidget)"]

    AW --> BtDW["backtrace_dock\n(QDockWidget) Right"]
    BtDW --> BtP["backtrace_panel\n(BacktraceWidget)"]

    AW --> TDW["threads_dock\n(QDockWidget) Right"]
    TDW --> CLP["contexts_list_panel\n(ThreadsWidget)"]
```

Sources: [dwarf_debugger/ui/app.py:458-618]()

### Tab Panels

| `elem` key | Instance variable | Class | Tab label |
|---|---|---|---|
| `debug` | `debug_panel` | `QDebugPanel` | Debug |
| `jvm-debugger` | `java_explorer_panel` | `JavaExplorerPanel` | JVM debugger |
| `jvm-inspector` | `java_inspector_panel` | `JavaInspector` | JVM inspector |
| `objc-inspector` | `objc_inspector_panel` | `ObjCInspector` | ObjC inspector |
| `modules` | `modules_panel` | `ModulesPanel` | Modules |
| `ranges` | `ranges_panel` | `RangesPanel` | Ranges |
| `search` | `search_panel` | `SearchPanel` | Search |
| `data` | `data_panel` | `DataPanel` | Data |
| `jvm-tracer` | `java_trace_panel` | `JavaTracePanel` | JVM tracer |
| `smali` | `smali_panel` | `SmaliPanel` | Smali |

### Dock Widgets

| `elem` key | Dock variable | Panel variable | Class | Dock area |
|---|---|---|---|---|
| `watchpoints` | `watchpoints_dwidget` | `watchpoints_panel` | `WatchpointsWidget` | Left |
| `breakpoints` | `breakpoint_dwiget` | `breakpoints_panel` | `BreakpointsWidget` | Left |
| `bookmarks` | `bookmarks_dwiget` | `bookmarks_panel` | `BookmarksWidget` | Left |
| `registers` | `registers_dock` | `context_panel` | `ContextWidget` | Right |
| `console` | `console_dock` | `console_panel` | `ConsoleWidget` | Bottom |
| `backtrace` | `backtrace_dock` | `backtrace_panel` | `BacktraceWidget` | Right |
| `threads` | `threads_dock` | `contexts_list_panel` | `ThreadsWidget` | Right |

Each dock widget's toggle action is added to the `View` menu via `view_menu.addAction(dock.toggleViewAction())`.

Sources: [dwarf_debugger/ui/app.py:458-618]()

---

## Dwarf Signal Subscriptions

`session_created()` connects a set of `Dwarf` signals to `AppWindow` handlers. Additional connections are made inside `_create_ui_elem()` when specific panels are instantiated.

**Diagram: Dwarf Signal → AppWindow Handler → Panel**

```mermaid
flowchart LR
    subgraph CoreSignals["Dwarf signals (core.py)"]
        S1["onProcessAttached"]
        S2["onProcessDetached"]
        S3["onScriptLoaded"]
        S4["onSetRanges"]
        S5["onSetModules"]
        S6["onAddNativeBreakpoint"]
        S7["onApplyContext"]
        S8["onThreadResumed"]
        S9["onHitModuleInitializationBreakpoint"]
        S10["onSetData"]
        S11["onLogToConsole"]
        S12["onLogEvent"]
    end

    subgraph AWHandlers["AppWindow handlers"]
        H1["_on_attached()"]
        H2["_on_detached()"]
        H3["_on_script_loaded()"]
        H4["_on_setranges()"]
        H5["_on_setmodules()"]
        H6["_on_add_breakpoint()"]
        H7["_apply_context()"]
        H8["on_tid_resumed()"]
        H9["_on_hit_module_initialization_breakpoint()"]
        H10["_on_set_data()"]
        H11["_log_js_output()"]
        H12["_log_event()"]
    end

    subgraph Panels["Panels"]
        P1["ranges_panel (RangesPanel)"]
        P2["modules_panel (ModulesPanel)"]
        P3["breakpoints_panel (BreakpointsWidget)"]
        P4["context_panel (ContextWidget)"]
        P5["contexts_list_panel (ThreadsWidget)"]
        P6["data_panel (DataPanel)"]
        P7["console_panel (ConsoleWidget)\nget_js_console()"]
        P8["console_panel (ConsoleWidget)\nget_events_console()"]
    end

    S1 --> H1
    S2 --> H2
    S3 --> H3
    S4 --> H4 --> P1
    S5 --> H5 --> P2
    S6 --> H6 --> P3
    S7 --> H7 --> P4
    S8 --> H8 --> P5
    S9 --> H9
    S10 --> H10 --> P6
    S11 --> H11 --> P7
    S12 --> H12 --> P8
```

Sources: [dwarf_debugger/ui/app.py:725-738](), [dwarf_debugger/ui/app.py:541-548](), [dwarf_debugger/ui/app.py:560-570](), [dwarf_debugger/ui/app.py:888-898]()

### Additional panel-level connections made inside `_create_ui_elem`

| Panel | Signal connected | Target |
|---|---|---|
| `ConsoleWidget` (`console`) | `dwarf.onLogToConsole` | `_log_js_output()` |
| `ConsoleWidget` (`console`) | `dwarf.onLogEvent` | `_log_event()` |
| `ThreadsWidget` (`threads`) | `dwarf.onThreadResumed` | `contexts_list_panel.resume_tid` |

Sources: [dwarf_debugger/ui/app.py:541-570]()

---

## `show_main_tab(name)` and Lazy Panel Creation

`show_main_tab(name: str)` is the public API for switching to a named tab. It ensures the panel exists before switching to it.

```
show_main_tab('modules')   # Creates ModulesPanel if not yet created, then activates its tab
show_main_tab('jvm-tracer') # Creates JavaTracePanel if not yet created
```

`_create_ui_elem(elem)` is the underlying factory. It:
1. Creates the widget and its dock or tab container.
2. Appends `elem` to `self._ui_elems` (the tracker list).
3. Emits `onSystemUIElementCreated(elem, widget)` so plugins can observe new panels.

Closing a tab triggers `_on_close_tab(index)`, which removes the tab, removes `elem` from `_ui_elems`, and emits `onSystemUIElementRemoved(elem)`.

Sources: [dwarf_debugger/ui/app.py:400-427](), [dwarf_debugger/ui/app.py:458-618](), [dwarf_debugger/ui/app.py:341-351]()

---

## Plugin Manager Integration

`PluginManager` is created in `__init__` and `reload_plugins()` is called immediately. It does not depend on a session being active.

Plugins interact with `AppWindow` at two points:

1. **Menu**: `_setup_main_menu()` checks `plugin_manager.plugins` and adds a `Plugins` menu with one sub-menu per plugin. Each plugin's `__get_top_menu_actions__()` result is added to its sub-menu. [dwarf_debugger/ui/app.py:233-254]()

2. **Agent injection**: When a script is loaded by `Dwarf.load_script()`, it iterates `app_window.plugin_manager.plugins` and calls `dwarf_api('evaluateFunction', plugin.__get_agent__())` for each plugin. This happens in `core.py`, not in `AppWindow` directly. [dwarf_debugger/lib/core.py:358-363]()

---

## `dwarf` Property

`AppWindow.dwarf` is a convenience property that returns the active `Dwarf` core instance through the session chain:

```python
@property
def dwarf(self):
    if self.session_manager.session is not None:
        return self.session_manager.session.dwarf
    else:
        return None
```

Returns `None` when no session is active. All signal connections in `session_created()` use this property, so they must be established after the session object exists.

Sources: [dwarf_debugger/ui/app.py:686-691]()

---

## Window Close Handling

`closeEvent(event)` performs cleanup before the Qt event loop exits:

1. Calls `session_manager.session.stop()` if a session is active.
2. Saves window geometry and state to `QSettings` (`dwarf_ui_state`, `dwarf_ui_window`).
3. Calls `dwarf.detach()` to cleanly release the Frida session.
4. Calls the parent `closeEvent`.

Sources: [dwarf_debugger/ui/app.py:816-834]()

---

## Own Signals

`AppWindow` defines three signals of its own used primarily for plugin extensibility:

| Signal | Signature | Purpose |
|---|---|---|
| `onRestart` | `()` | Emitted when a Dwarf self-update completes; triggers process restart |
| `onSystemUIElementCreated` | `(str, QWidget)` | Emitted after `_create_ui_elem()` creates a panel; carries `elem` name and widget reference |
| `onSystemUIElementRemoved` | `(str)` | Emitted when a tab is closed; carries `elem` name |
| `switchTabRequest` | `(str)` | Declared but reserved for external tab-switch requests |

Sources: [dwarf_debugger/ui/app.py:39-42]()

---

# Page: Device Window and Device Bar

# Device Window and Device Bar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dwarf_debugger/lib/adb.py](dwarf_debugger/lib/adb.py)
- [dwarf_debugger/lib/core.js](dwarf_debugger/lib/core.js)
- [dwarf_debugger/strace.py](dwarf_debugger/strace.py)
- [dwarf_debugger/ui/app.py](dwarf_debugger/ui/app.py)
- [dwarf_debugger/ui/device_window.py](dwarf_debugger/ui/device_window.py)
- [dwarf_debugger/ui/panels/panel_java_trace.py](dwarf_debugger/ui/panels/panel_java_trace.py)
- [dwarf_debugger/ui/widgets/device_bar.py](dwarf_debugger/ui/widgets/device_bar.py)
- [dwarf_debugger/version.py](dwarf_debugger/version.py)
- [setup.py](setup.py)
- [strace.py](strace.py)

</details>



This page documents two cooperating UI components: `DeviceWindow`, the modal dialog that lets the user pick a device and a target process before a session starts, and `DeviceBar`, the inline status bar embedded inside `DeviceWindow` for Android (USB) sessions that manages Frida server discovery and installation. Both live in the GUI layer described in [User Interface](#5); for session lifecycle details see [Session Management](#4.2).

---

## Overview

When a new debugging session is initiated the application needs the user to choose a Frida device and then either spawn or attach to a process. `DeviceWindow` is the modal dialog that collects that choice. For Android (USB) sessions, where the Frida device cannot be known until ADB reports one, `DeviceBar` is embedded at the top of `DeviceWindow` and handles the asynchronous device-discovery and Frida-server management workflow.

---

## DeviceWindow

**File:** [dwarf_debugger/ui/device_window.py:31-173]()

`DeviceWindow` is a `QDialog` subclass (via `DwarfDialog`) that is shown modally before each session.

### Constructor

```python
DeviceWindow(parent=None, device='local')
```

The `device` parameter determines which Frida device is fetched at construction time and controls whether `DeviceBar` is embedded.

| `device` value | Frida call | `DeviceBar` shown? | Window title |
|---|---|---|---|
| `'local'` | `frida.get_local_device()` | No | `Local Session` |
| `'usb'` | *(deferred to DeviceBar)* | Yes | `Android Session` |
| `'ios'` | `frida.get_usb_device()` | No | `iOS Session` |
| `'remote'` | `frida.get_remote_device()` | No | `Remote Session` |

[dwarf_debugger/ui/device_window.py:52-69]()

When `device` is `'usb'`, `self.device` is initially `None`. `DeviceBar` discovers the actual Frida device asynchronously and calls back to `_update_device`, which sets `self.device` on both the `ProcessList` and `SpawnsList` child widgets.

### Signals

| Signal | Payload | When emitted |
|---|---|---|
| `onSelectedProcess` | `[frida.Device, pid]` | User double-clicks a running process in `ProcessList` |
| `onSpawnSelected` | `[frida.Device, package_name, break_at_start]` | User double-clicks an app in `SpawnsList` |
| `onClosed` | *(none)* | Dialog `closeEvent` fires |

[dwarf_debugger/ui/device_window.py:32-34]()

### Layout

**Diagram: DeviceWindow widget tree**

```mermaid
graph TD
    DeviceWindow["DeviceWindow\n(DwarfDialog)"]
    main_wrap["main_wrap\n(QVBoxLayout)"]
    DeviceBar["DeviceBar\n(only when device==usb)"]
    inner_hbox["inner_hbox\n(QHBoxLayout)"]
    spawns_vbox["spawns_vbox\n(QVBoxLayout)"]
    procs_vbox["procs_vbox\n(QVBoxLayout)"]
    SpawnsList["SpawnsList"]
    ProcessList["ProcessList"]

    DeviceWindow --> main_wrap
    main_wrap --> DeviceBar
    main_wrap --> inner_hbox
    inner_hbox --> spawns_vbox
    inner_hbox --> procs_vbox
    spawns_vbox --> SpawnsList
    procs_vbox --> ProcessList
```

Sources: [dwarf_debugger/ui/device_window.py:83-143]()

### Internal Signal Wiring

**Diagram: DeviceWindow signal flow**

```mermaid
sequenceDiagram
    participant DB as "DeviceBar"
    participant DW as "DeviceWindow"
    participant PL as "ProcessList"
    participant SL as "SpawnsList"
    participant Caller as "Session (caller)"

    DB-->>DW: "onDeviceUpdated(device_id) → _update_device"
    DW->>PL: "device = frida.get_device(device_id)"
    DW->>SL: "device = frida.get_device(device_id)"
    DB-->>DW: "onDeviceChanged(device_id) → _changed_device"
    DW->>PL: "clear()"
    DW->>SL: "clear()"
    PL-->>DW: "onProcessSelected(pid) → _pid_selected"
    DW-->>Caller: "onSelectedProcess([device, pid])"
    SL-->>DW: "onProcessSelected(spawn) → _spawn_selected"
    DW-->>Caller: "onSpawnSelected([device, pkg, break_at_start])"
    DW-->>Caller: "onClosed() on closeEvent"
```

Sources: [dwarf_debugger/ui/device_window.py:79-173]()

---

## DeviceBar

**File:** [dwarf_debugger/ui/widgets/device_bar.py:206-495]()

`DeviceBar` is a `QWidget` displayed at the top of `DeviceWindow` exclusively for USB (Android) sessions. It:

1. Polls Frida's device manager to find USB devices.
2. Runs ADB checks against the selected device to determine root status and Frida server state.
3. Exposes action buttons to install, start, update, or restart the Frida server on the device.
4. Emits signals that `DeviceWindow` uses to set the active Frida device on its child lists.

The constructor raises an `Exception` immediately if `device_type != 'usb'` or if ADB is unavailable.

[dwarf_debugger/ui/widgets/device_bar.py:220-280]()

### Signals

| Signal | Payload | Meaning |
|---|---|---|
| `onDeviceUpdated` | `device_id: str` | Frida server confirmed running; device is ready to use |
| `onDeviceSelected` | `device_id: str` | *(declared but not used internally; reserved for callers)* |
| `onDeviceChanged` | `device_id: str` | User switched to a different device in the combo box |

[dwarf_debugger/ui/widgets/device_bar.py:216-218]()

### UI Elements

The bar renders as a single `QLabel` (`update_label`) with buttons positioned absolutely on top of it.

| Widget | Purpose | Visible when |
|---|---|---|
| `update_label` | Status text; turns yellowgreen when ready, crimson otherwise | Always |
| `_devices_combobox` | Selects between multiple USB devices | More than one USB device found |
| `_install_btn` (`Install Frida`) | Triggers download + push of frida-server | Frida not found on device |
| `_start_btn` (`Start Frida`) | Calls `adb.start_frida()` | Frida found but not running |
| `_update_btn` (`Update Frida`) | Triggers download + push of newer frida-server | Old Frida running, update available |
| `_restart_btn` (`Restart Frida`) | Calls `adb.start_frida(restart=True)` | Frida running at latest version |

[dwarf_debugger/ui/widgets/device_bar.py:281-318]()

### State Machine

**Diagram: DeviceBar device-check state transitions**

```mermaid
stateDiagram-v2
    [*] --> "Waiting"
    "Waiting" --> "DeviceFound": "DevicesUpdateThread.onDevicesUpdated\n(device in list)"
    "DeviceFound" --> "NoADB": "_adb.available() == False\nand non_root_available() == False"
    "DeviceFound" --> "NoRoot": "_adb.non_root_available() == True\nbut not available()"
    "DeviceFound" --> "FridaNotFound": "_adb.get_frida_version() == None"
    "DeviceFound" --> "FridaOutdated": "version != updated_frida_version"
    "DeviceFound" --> "FridaNotRunning": "version matches but not running"
    "DeviceFound" --> "FridaReady": "version matches and is_frida_running()"
    "NoRoot" --> "FridaReady": "onDeviceUpdated emitted"
    "FridaNotFound" --> "Waiting": "_install_btn clicked → FridaUpdateThread"
    "FridaOutdated" --> "FridaReady": "old version running → onDeviceUpdated emitted"
    "FridaOutdated" --> "Waiting": "_update_btn clicked → FridaUpdateThread"
    "FridaNotRunning" --> "FridaReady": "_start_btn clicked → start_frida()"
    "FridaReady" --> "Waiting": "_restart_btn clicked → start_frida(restart=True)"
```

Sources: [dwarf_debugger/ui/widgets/device_bar.py:343-377]()

---

## Background Threads

Both threads are `QThread` subclasses that do their work in `run()`.

### DevicesUpdateThread

**File:** [dwarf_debugger/ui/widgets/device_bar.py:184-203]()

Calls `frida.get_device_manager().enumerate_devices()` and emits one `onAddDevice` signal per device found, then emits `onDevicesUpdated`. `DeviceBar` starts this thread periodically from its `QTimer` callback (`_on_timer`) while waiting for a USB device.

| Signal | Payload |
|---|---|
| `onAddDevice` | `dict` with keys `id`, `name`, `type` |
| `onDevicesUpdated` | *(none)* |

### FridaUpdateThread

**File:** [dwarf_debugger/ui/widgets/device_bar.py:32-181]()

Performs the full Frida server update sequence:

1. Downloads `frida-server-<version>-android-<arch>.xz` via HTTP (`requests.get`).
2. Extracts the `.xz` archive using `lzma`.
3. Calls `adb.mount_system()` to remount `/system` as read-write.
4. Pushes the binary to `/sdcard/`, copies it to `/system/xbin/frida-server` (or `/system/bin/frida-server`), sets ownership and permissions via `adb.su_cmd`.
5. Calls `adb.kill_frida()` then `adb.start_frida()`.

| Signal | Payload | When |
|---|---|---|
| `onStatusUpdate` | `str` | Progress messages during download/install |
| `onFinished` | *(none)* | Successfully completed |
| `onError` | `str` | Any failure during the process |

Required properties that must be set before `start()`:

| Property | Type | Setter validation |
|---|---|---|
| `adb` | `Adb` | Must be an `Adb` instance |
| `frida_update_url` | `str` | Must start with `'http'` |

---

## Component Relationships

**Diagram: Class relationships and signal connections**

```mermaid
graph TD
    Session["Session\n(lib/session/)"]
    DeviceWindow["DeviceWindow\n(ui/device_window.py)"]
    DwarfDialog["DwarfDialog\n(ui/dialogs/dwarf_dialog.py)"]
    DeviceBar["DeviceBar\n(ui/widgets/device_bar.py)"]
    ProcessList["ProcessList\n(ui/widgets/process_list.py)"]
    SpawnsList["SpawnsList\n(ui/widgets/spawns_list.py)"]
    DevicesUpdateThread["DevicesUpdateThread\n(ui/widgets/device_bar.py)"]
    FridaUpdateThread["FridaUpdateThread\n(ui/widgets/device_bar.py)"]
    Adb["Adb\n(lib/adb.py)"]
    Git["Git\n(lib/git.py)"]
    FridaDevMgr["frida.get_device_manager()"]

    Session -->|"instantiates"| DeviceWindow
    DeviceWindow -->|"inherits"| DwarfDialog
    DeviceWindow -->|"contains (usb only)"| DeviceBar
    DeviceWindow -->|"contains"| ProcessList
    DeviceWindow -->|"contains"| SpawnsList
    DeviceBar -->|"spawns"| DevicesUpdateThread
    DeviceBar -->|"spawns"| FridaUpdateThread
    DeviceBar -->|"uses"| Adb
    DeviceBar -->|"uses"| Git
    DevicesUpdateThread -->|"calls"| FridaDevMgr

    DeviceBar -->|"onDeviceUpdated"| DeviceWindow
    DeviceBar -->|"onDeviceChanged"| DeviceWindow
    DeviceWindow -->|"onSelectedProcess\nonSpawnSelected\nonClosed"| Session
```

Sources: [dwarf_debugger/ui/device_window.py:31-173](), [dwarf_debugger/ui/widgets/device_bar.py:184-495]()

---

## Frida Version Management

At construction time `DeviceBar` calls `Git.get_frida_version()` to fetch the latest Frida release metadata from GitHub. It stores the tag name and a map from architecture names to download URLs:

```
updated_frida_version       # e.g. "16.3.3"
updated_frida_assets_url    # e.g. {"arm64": "https://...", "arm": "https://..."}
```

When the install or update button is pressed, `_on_install_btn` calls `adb.get_device_arch()`, maps the architecture string (`arm64-v8a` → `arm64`, `armeabi-v7a` → `arm`) to the correct download URL, sets `FridaUpdateThread.frida_update_url`, and starts the thread.

[dwarf_debugger/ui/widgets/device_bar.py:258-280](), [dwarf_debugger/ui/widgets/device_bar.py:433-465]()

---

## Timer-Driven Device Polling

`DeviceBar` uses a `QTimer` firing every 500 ms (`_on_timer`) to animate a waiting indicator and to periodically restart `DevicesUpdateThread` if no device has been found yet. Once a device is detected (`is_waiting` becomes `False`) the timer step is set to `-1` and the timer stops.

Frida's device manager `'added'` and `'removed'` events are also connected to `_on_device`, which resets the waiting state and restarts the animation.

[dwarf_debugger/ui/widgets/device_bar.py:239-245](), [dwarf_debugger/ui/widgets/device_bar.py:399-431]()

---

## Error Handling

| Scenario | Handling |
|---|---|
| `frida.TimedOutError` in constructor | `self.device = None`; bar is shown for USB, dialog still opens |
| ADB not available in `DeviceBar.__init__` | `Exception('Adb missing or no Device')` raised immediately |
| Download failure in `FridaUpdateThread` | `onError` emitted; `_install_btn` becomes visible again |
| `lzma.LZMAError` during extraction | `onError` emitted with `'Failed to extract frida.xz'` |
| Spawn list refresh failure | `_on_spawn_error` shows a message box via `utils.show_message_box` |
| Process list refresh failure | `_on_proc_error` shows a message box via `utils.show_message_box` |

Sources: [dwarf_debugger/ui/device_window.py:67-69](), [dwarf_debugger/ui/widgets/device_bar.py:76-180](), [dwarf_debugger/ui/device_window.py:169-173]()

---

# Page: Debug Panels

# Debug Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dwarf_debugger/lib/adb.py](dwarf_debugger/lib/adb.py)
- [dwarf_debugger/ui/app.py](dwarf_debugger/ui/app.py)
- [dwarf_debugger/ui/panels/panel_java_trace.py](dwarf_debugger/ui/panels/panel_java_trace.py)
- [dwarf_debugger/ui/widgets/device_bar.py](dwarf_debugger/ui/widgets/device_bar.py)
- [dwarf_debugger/version.py](dwarf_debugger/version.py)
- [requirements.txt](requirements.txt)

</details>



This page documents every panel hosted inside the `AppWindow` during a live debugging session: what each panel displays, which signals it consumes, which signals it emits, and what user actions it exposes. This covers both tab-based panels (hosted inside `main_tabs`) and dock-widget panels (attached to the main window frame).

For the overall window structure and how sessions are created, see the [Application Window page](#5.1). For the Java Trace panel specifically, which has significant standalone complexity, see [Java Trace Panel](#5.4).

---

## Panel Taxonomy

Panels fall into two structural categories determined at creation time inside `_create_ui_elem` in [dwarf_debugger/ui/app.py:458-615]().

**Tab panels** are added as tabs inside the central `main_tabs` (`QTabWidget`). They are closeable by the user.

**Dock widgets** are wrapped in a `QDockWidget` and attached to a fixed dock area. Their visibility is togglable via the View menu.

**Panel Layout Overview**

```mermaid
graph TD
    AppWindow["AppWindow"]

    subgraph "main_tabs (QTabWidget)"
        T1["Debug\n(QDebugPanel)"]
        T2["Modules\n(ModulesPanel)"]
        T3["Ranges\n(RangesPanel)"]
        T4["Data\n(DataPanel)"]
        T5["JVM tracer\n(JavaTracePanel)"]
        T6["JVM debugger\n(JavaExplorerPanel)"]
        T7["JVM inspector\n(JavaInspector)"]
        T8["ObjC inspector\n(ObjCInspector)"]
        T9["Search\n(SearchPanel)"]
        T10["Smali\n(SmaliPanel)"]
    end

    subgraph "Left Dock Widgets"
        L1["Watchpoints\n(WatchpointsWidget)"]
        L2["Breakpoints\n(BreakpointsWidget)"]
        L3["Bookmarks\n(BookmarksWidget)"]
    end

    subgraph "Right Dock Widgets"
        R1["Context\n(ContextWidget)"]
        R2["Backtrace\n(BacktraceWidget)"]
        R3["Threads\n(ThreadsWidget)"]
    end

    subgraph "Bottom Dock Widget"
        B1["Console\n(ConsoleWidget)"]
    end

    AppWindow --> T1
    AppWindow --> L1
    AppWindow --> L2
    AppWindow --> L3
    AppWindow --> R1
    AppWindow --> R2
    AppWindow --> R3
    AppWindow --> B1
```

Sources: [dwarf_debugger/ui/app.py:458-615]()

---

## Panel Creation and Lifecycle

Panels are created lazily via `AppWindow._create_ui_elem(elem)`. The `elem` string key controls which class is instantiated. Each session type declares a list of panels to pre-create in `session.session_ui_sections`; additional panels are created on demand (e.g. `modules` is created the first time `dwarf.onSetModules` fires).

| `elem` key | Class | Module | Location |
|---|---|---|---|
| `debug` | `QDebugPanel` | `panels/panel_debug` | Tab |
| `modules` | `ModulesPanel` | `panels/panel_modules` | Tab |
| `ranges` | `RangesPanel` | `panels/panel_ranges` | Tab |
| `data` | `DataPanel` | `panels/panel_data` | Tab |
| `jvm-tracer` | `JavaTracePanel` | `panels/panel_java_trace` | Tab |
| `jvm-debugger` | `JavaExplorerPanel` | `panels/panel_java_explorer` | Tab |
| `jvm-inspector` | `JavaInspector` | `panels/panel_java_inspector` | Tab |
| `objc-inspector` | `ObjCInspector` | `panels/panel_objc_inspector` | Tab |
| `search` | `SearchPanel` | `panels/panel_search` | Tab |
| `smali` | `SmaliPanel` | `panels/panel_smali` | Tab |
| `registers` | `ContextWidget` | `session_widgets/context` | Right dock |
| `backtrace` | `BacktraceWidget` | `session_widgets/backtrace` | Right dock |
| `threads` | `ThreadsWidget` | `session_widgets/threads` | Right dock |
| `console` | `ConsoleWidget` | `session_widgets/console` | Bottom dock |
| `watchpoints` | `WatchpointsWidget` | `session_widgets/watchpoints` | Left dock |
| `breakpoints` | `BreakpointsWidget` | `session_widgets/breakpoints` | Left dock |
| `bookmarks` | `BookmarksWidget` | `session_widgets/bookmarks` | Left dock |

Sources: [dwarf_debugger/ui/app.py:458-615]()

---

## Signal Flow Between Core and Panels

**Dwarf Core → Panel Signal Routing**

```mermaid
flowchart LR
    subgraph "Dwarf (core.py)"
        S1["onSetModules"]
        S2["onSetRanges"]
        S3["onSetData"]
        S4["onApplyContext"]
        S5["onThreadResumed"]
        S6["onLogToConsole"]
        S7["onLogEvent"]
        S8["onAddNativeBreakpoint"]
        S9["onJavaTraceEvent"]
        S10["onEnumerateJavaClassesStart\nonEnumerateJavaClassesMatch\nonEnumerateJavaClassesComplete"]
    end

    subgraph "AppWindow (app.py)"
        H1["_on_setmodules"]
        H2["_on_setranges"]
        H3["_on_set_data"]
        H4["_apply_context"]
        H5["on_tid_resumed"]
        H6["_log_js_output"]
        H7["_log_event"]
        H8["_on_add_breakpoint"]
    end

    subgraph "Panels"
        P1["ModulesPanel\n.set_modules()"]
        P2["RangesPanel\n.set_ranges()"]
        P3["DataPanel\n.append_data()"]
        P4["ContextWidget\n.set_context()"]
        P5["BacktraceWidget\n.set_backtrace()"]
        P6["ThreadsWidget\n.add_context()"]
        P7["ConsoleWidget\n.get_js_console().log()"]
        P8["ConsoleWidget\n.get_events_console().log()"]
        P9["BreakpointsWidget\n(highlight in debug_panel)"]
        P10["JavaTracePanel\n.on_event()"]
        P11["JavaTracePanel\n.on_enumeration_*()"]
    end

    S1 --> H1 --> P1
    S2 --> H2 --> P2
    S3 --> H3 --> P3
    S4 --> H4 --> P4
    S4 --> H4 --> P5
    S4 --> H4 --> P6
    S5 --> H5
    S6 --> H6 --> P7
    S7 --> H7 --> P8
    S8 --> H8 --> P9
    S9 --> P10
    S10 --> P11
```

Sources: [dwarf_debugger/ui/app.py:725-738](), [dwarf_debugger/ui/app.py:888-984](), [dwarf_debugger/ui/panels/panel_java_trace.py:245-251]()

---

## Tab Panels

### Debug Panel (`QDebugPanel`)

The Debug tab is the primary memory inspection view. It is the default landing tab.

- **Class:** `QDebugPanel`, imported from `dwarf_debugger.ui.panels.panel_debug`
- **Created by:** `_create_ui_elem('debug')` — always created at session start
- **Sub-components:**
  - `memory_panel` — a hex/memory view used to display and highlight raw memory
  - `disassembly_panel` — disassembly view; navigated on breakpoint hit

**Key interactions from `AppWindow`:**

| Method | Trigger |
|---|---|
| `debug_panel.on_context_setup()` | Context received with `reason == -1` (initial setup) |
| `debug_panel.memory_panel.add_highlight(HighLight('breakpoint', ...))` | `dwarf.onAddNativeBreakpoint` |
| `debug_panel.memory_panel.add_highlight(HighLight('watchpoint', ...))` | `watchpoints_panel.onItemAdded` |
| `debug_panel.memory_panel.remove_highlight(ptr)` | Breakpoint or watchpoint removed |
| `debug_panel.jump_to_address(ptr, view)` | `AppWindow.jump_to_address()` — called on context apply |

`view=0` navigates the memory panel; `view=1` navigates the disassembly panel.

Sources: [dwarf_debugger/ui/app.py:512-515](), [dwarf_debugger/ui/app.py:429-432](), [dwarf_debugger/ui/app.py:935-971](), [dwarf_debugger/ui/app.py:976-988]()

---

### Modules Panel (`ModulesPanel`)

Displays the list of loaded modules (libraries and the main executable) in the target process.

- **Class:** `ModulesPanel`, imported from `dwarf_debugger.ui.panels.panel_modules`
- **Created by:** `_create_ui_elem('modules')` — triggered automatically the first time `dwarf.onSetModules` fires, or from View → Panels → Modules
- **Populated by:** `modules_panel.set_modules(modules)` called inside `_on_setmodules`

**Signals emitted by `ModulesPanel`:**

| Signal | Handler in `AppWindow` | Effect |
|---|---|---|
| `onModuleSelected` | `_on_module_dblclicked` | Jumps to module base address in Debug panel |
| `onModuleFuncSelected` | `_on_modulefunc_dblclicked` | Jumps to function address in Debug panel |
| `onAddBreakpoint` | `_on_addmodule_breakpoint` | Calls `dwarf.breakpoint_native(input_=ptr)` |
| `onDumpBinary` | `_on_dump_module` | Calls `dwarf.dump_memory(ptr, length)` |

Sources: [dwarf_debugger/ui/app.py:572-582](), [dwarf_debugger/ui/app.py:861-881](), [dwarf_debugger/ui/app.py:912-922]()

---

### Ranges Panel (`RangesPanel`)

Displays the virtual memory map of the target process, including base address, size, and permissions for each range.

- **Class:** `RangesPanel`, imported from `dwarf_debugger.ui.panels.panel_ranges`
- **Created by:** `_create_ui_elem('ranges')` — triggered automatically the first time `dwarf.onSetRanges` fires, or from View → Panels → Ranges
- **Populated by:** `ranges_panel.set_ranges(ranges)` called inside `_on_setranges`

**Signals emitted by `RangesPanel`:**

| Signal | Handler in `AppWindow` | Effect |
|---|---|---|
| `onItemDoubleClicked` | `_range_dblclicked` | Jumps to range base address in Debug panel |
| `onDumpBinary` | `_on_dump_module` | Calls `dwarf.dump_memory(ptr, length)` |
| `onAddWatchpoint` | `watchpoints_panel.do_addwatchpoint_dlg` | Opens watchpoint dialog pre-filled with the range address |

Sources: [dwarf_debugger/ui/app.py:583-593](), [dwarf_debugger/ui/app.py:882-886](), [dwarf_debugger/ui/app.py:900-911]()

---

### Data Panel (`DataPanel`)

Displays structured data pushed from the Frida agent using the `setData` API.

- **Class:** `DataPanel`, imported from `dwarf_debugger.ui.panels.panel_data`
- **Created by:** `_create_ui_elem('data')` — triggered automatically the first time `dwarf.onSetData` fires
- **Populated by:** `data_panel.append_data(data[0], data[1], data[2])` inside `_on_set_data`

The `_on_set_data` handler receives a three-element list carried by the `dwarf.onSetData` signal. The three positional arguments correspond to a key, a type tag, and the value to display.

Sources: [dwarf_debugger/ui/app.py:599-603](), [dwarf_debugger/ui/app.py:1020-1028]()

---

### JVM Debugger Panel (`JavaExplorerPanel`)

Displays the Java object/class state at the current breakpoint when a Java context is active.

- **Class:** `JavaExplorerPanel`, imported from `dwarf_debugger.ui.panels.panel_java_explorer`
- **Created by:** `_create_ui_elem('jvm-debugger')` — triggered from `_apply_context` when `context['is_java'] == True`
- **Lifecycle:**
  - `java_explorer_panel.init()` — called when a Java context is applied
  - `java_explorer_panel.clear_panel()` — called when the thread that hit the breakpoint resumes (`on_tid_resumed`)

Sources: [dwarf_debugger/ui/app.py:517-523](), [dwarf_debugger/ui/app.py:951-956](), [dwarf_debugger/ui/app.py:1013-1015]()

---

### JVM Inspector Panel (`JavaInspector`)

An interactive panel for browsing the live Java class hierarchy in the target process.

- **Class:** `JavaInspector`, imported from `dwarf_debugger.ui.panels.panel_java_inspector`
- **Created by:** `_create_ui_elem('jvm-inspector')` — on session start if included in `session_ui_sections`, or via View menu

Sources: [dwarf_debugger/ui/app.py:524-528]()

---

### ObjC Inspector Panel (`ObjCInspector`)

Provides Objective-C class inspection for iOS targets.

- **Class:** `ObjCInspector`, imported from `dwarf_debugger.ui.panels.panel_objc_inspector`
- **Created by:** `_create_ui_elem('objc-inspector')`

Sources: [dwarf_debugger/ui/app.py:529-533]()

---

### Search Panel (`SearchPanel`)

A memory search panel, accessible via View → Panels → Search or `Ctrl+F3`.

- **Class:** `SearchPanel`, imported from `dwarf_debugger.ui.panels.panel_search`
- **Created by:** `_create_ui_elem('search')`

Sources: [dwarf_debugger/ui/app.py:594-598](), [dwarf_debugger/ui/app.py:258-261]()

---

### Smali Panel (`SmaliPanel`)

Displays Smali bytecode disassembly.

- **Class:** `SmaliPanel`, imported from `dwarf_debugger.ui.panels.panel_smali`
- **Created by:** `_create_ui_elem('smali')`

Sources: [dwarf_debugger/ui/app.py:609-613]()

---

### JVM Tracer Panel (`JavaTracePanel`)

Documented in full on the [Java Trace Panel](#5.4) page. Summary:

- **Class:** `JavaTracePanel`, `dwarf_debugger.ui.panels.panel_java_trace`
- **Created by:** `_create_ui_elem('jvm-tracer')`
- Subscribes directly to `dwarf.onJavaTraceEvent` and the three `onEnumerateJavaClasses*` signals in its own constructor [dwarf_debugger/ui/panels/panel_java_trace.py:245-251]()

---

## Dock Widget Panels

### Context / Registers Panel (`ContextWidget`)

Shows CPU register values (native mode) or Java frame variables (Java mode) for the currently selected thread.

- **Class:** `ContextWidget`, imported from `dwarf_debugger.ui.session_widgets.context`
- **Dock:** Right dock area, labeled **"Context"**
- **Created by:** `_create_ui_elem('registers')`

**Key calls from `AppWindow._apply_context`:**

| Call | Condition |
|---|---|
| `context_panel.set_context(ptr, 0, context['context'])` | Native context (`is_java == False`) |
| `context_panel.set_context(ptr, 1, context['context'])` | Java context (`is_java == True`) |
| `context_panel.clear()` | Thread resumes (`on_tid_resumed`) |

The second argument to `set_context` is the mode: `0` = native registers, `1` = Java frame.

Sources: [dwarf_debugger/ui/app.py:503-511](), [dwarf_debugger/ui/app.py:935-971](), [dwarf_debugger/ui/app.py:1008-1010]()

---

### Backtrace Panel (`BacktraceWidget`)

Displays the call stack for the currently stopped thread.

- **Class:** `BacktraceWidget`, imported from `dwarf_debugger.ui.session_widgets.backtrace`
- **Dock:** Right dock area, labeled **"Backtrace"**
- **Created by:** `_create_ui_elem('backtrace')`
- **Populated by:** `backtrace_panel.set_backtrace(context['backtrace'])` inside `_apply_context`, only when the `'backtrace'` key is present in the context payload
- **Cleared by:** `backtrace_panel.clear()` when the thread resumes

**Signals emitted by `BacktraceWidget`:**

| Signal | Handler | Effect |
|---|---|---|
| `onShowMemoryRequest` | `_on_showmemory_request` | Jumps memory view (`view=0`) or disassembly (`view=1`) depending on caller |

Sources: [dwarf_debugger/ui/app.py:549-558](), [dwarf_debugger/ui/app.py:972-974](), [dwarf_debugger/ui/app.py:994-1001](), [dwarf_debugger/ui/app.py:1069-1081]()

---

### Threads Panel (`ThreadsWidget`)

Lists all threads currently stopped at a breakpoint or watchpoint.

- **Class:** `ThreadsWidget`, imported from `dwarf_debugger.ui.session_widgets.threads`
- **Dock:** Right dock area, labeled **"Threads"**
- **Created by:** `_create_ui_elem('threads')`
- **Populated by:** `contexts_list_panel.add_context(context)` from `_apply_context` (only on non-manual context apply)
- **Updated by:** `contexts_list_panel.resume_tid(tid)` — connected directly to `dwarf.onThreadResumed`

**Signals emitted by `ThreadsWidget`:**

| Signal | Handler | Effect |
|---|---|---|
| `onItemDoubleClicked` | `_manually_apply_context` | Re-applies context for the selected thread; triggers UI update as if a new breakpoint was hit |

Sources: [dwarf_debugger/ui/app.py:559-571](), [dwarf_debugger/ui/app.py:935-958](), [dwarf_debugger/ui/app.py:1002-1005]()

---

### Console Panel (`ConsoleWidget`)

A dual-console dock widget providing a JavaScript REPL and a structured event log.

- **Class:** `ConsoleWidget`, imported from `dwarf_debugger.ui.session_widgets.console`
- **Dock:** Bottom dock area, labeled **"Console"**
- **Created by:** `_create_ui_elem('console')`

The widget exposes two sub-consoles:

| Accessor | Sub-console | Signal Source |
|---|---|---|
| `get_js_console()` | JavaScript REPL and log output | `dwarf.onLogToConsole` |
| `get_events_console()` | Structured event log | `dwarf.onLogEvent` |

If a `--script` (`-s`) argument was supplied to the `dwarf` command, the JS console is pre-loaded with the script file's content on creation [dwarf_debugger/ui/app.py:538-541]().

Sources: [dwarf_debugger/ui/app.py:534-548](), [dwarf_debugger/ui/app.py:889-898]()

---

### Watchpoints Panel (`WatchpointsWidget`)

Lists active memory watchpoints.

- **Class:** `WatchpointsWidget`, imported from `dwarf_debugger.ui.session_widgets.watchpoints`
- **Dock:** Left dock area, labeled **"Watchpoints"**
- **Created by:** `_create_ui_elem('watchpoints')`

**Signals emitted by `WatchpointsWidget`:**

| Signal | Handler | Effect |
|---|---|---|
| `onItemAdded` | `_on_watchpoint_added` | Adds a `HighLight('watchpoint', ptr, pointer_size)` to `debug_panel.memory_panel` |
| `onItemRemoved` | `_on_watchpoint_removeditem` | Removes the corresponding highlight from `debug_panel.memory_panel` |

`do_addwatchpoint_dlg` is called directly by the Ranges panel's `onAddWatchpoint` signal.

Sources: [dwarf_debugger/ui/app.py:469-483](), [dwarf_debugger/ui/app.py:836-859]()

---

### Breakpoints Panel (`BreakpointsWidget`)

Lists active native breakpoints.

- **Class:** `BreakpointsWidget`, imported from `dwarf_debugger.ui.session_widgets.breakpoints`
- **Dock:** Left dock area, labeled **"breakpoint"** (as set in `QDockWidget` title)
- **Created by:** `_create_ui_elem('breakpoints')`

**Signals emitted by `BreakpointsWidget`:**

| Signal | Handler | Effect |
|---|---|---|
| `onBreakpointRemoved` | `_on_breakpoint_removed` | Calls `debug_panel.memory_panel.remove_highlight(ptr)` |

Breakpoints are added to this panel when `dwarf.onAddNativeBreakpoint` fires; the handler `_on_add_breakpoint` also adds a `HighLight('breakpoint', ...)` to the memory panel.

Sources: [dwarf_debugger/ui/app.py:484-493](), [dwarf_debugger/ui/app.py:976-988]()

---

### Bookmarks Panel (`BookmarksWidget`)

Stores named address bookmarks for quick navigation.

- **Class:** `BookmarksWidget`, imported from `dwarf_debugger.ui.session_widgets.bookmarks`
- **Dock:** Left dock area, labeled **"Boomarks"** (note the typo in the source)
- **Created by:** `_create_ui_elem('bookmarks')`
- **Populated by:** `bookmarks_panel._create_bookmark(ptr=hex(ptr))` called from `AppWindow.on_add_bookmark(ptr)`

Sources: [dwarf_debugger/ui/app.py:494-502](), [dwarf_debugger/ui/app.py:1062-1067]()

---

## Hide / Show All Dock Widgets

`AppWindow` provides two convenience methods for toggling all dock widgets at once:

- `_hide_all_widgets()` — hides watchpoints, breakpoints, bookmarks, context, console, backtrace, and threads docks. Bound to **Ctrl+F1**.
- `_show_all_widgets()` — shows all the same docks. Bound to **Ctrl+F2**.

These actions are registered in the View menu [dwarf_debugger/ui/app.py:277-278]().

Sources: [dwarf_debugger/ui/app.py:374-390]()

---

## Context Application Flow

The most important multi-panel operation is context application, which occurs when a breakpoint or watchpoint is hit. It drives updates to several panels simultaneously.

**Context Application (`_apply_context`) Panel Update Sequence**

```mermaid
sequenceDiagram
    participant "dwarf.onApplyContext" as Signal
    participant "_apply_context()" as Handler
    participant "ThreadsWidget" as Threads
    participant "ContextWidget" as Context
    participant "BacktraceWidget" as Backtrace
    participant "JavaExplorerPanel" as JVMDebugger
    participant "QDebugPanel" as Debug

    Signal->>"_apply_context()": context dict
    "_apply_context()"->>Threads: "add_context(context)"
    "_apply_context()"->>Context: "set_context(ptr, mode, context['context'])"
    "_apply_context()"->>Backtrace: "set_backtrace(context['backtrace'])"

    alt "is_java == True"
        "_apply_context()"->>JVMDebugger: "init()"
        "_apply_context()"->>Debug: "show_main_tab('jvm-debugger')"
    else "is_java == False, reason == 0 (breakpoint)"
        "_apply_context()"->>Debug: "jump_to_address(pc, view=1)"
    else "is_java == False, reason == 3 (step)"
        "_apply_context()"->>Debug: "jump_to_address(ptr, view=1)"
    end
```

Sources: [dwarf_debugger/ui/app.py:935-974]()

---

# Page: Java Trace Panel

# Java Trace Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dwarf_debugger/lib/adb.py](dwarf_debugger/lib/adb.py)
- [dwarf_debugger/ui/app.py](dwarf_debugger/ui/app.py)
- [dwarf_debugger/ui/panels/panel_java_trace.py](dwarf_debugger/ui/panels/panel_java_trace.py)
- [dwarf_debugger/ui/widgets/device_bar.py](dwarf_debugger/ui/widgets/device_bar.py)
- [dwarf_debugger/version.py](dwarf_debugger/version.py)
- [requirements.txt](requirements.txt)

</details>



This page covers the `JavaTracePanel` and `JavaTraceView` classes in `dwarf_debugger/ui/panels/panel_java_trace.py`. These components provide a UI for selecting Java classes to trace, controlling a live trace session, and visualizing the resulting method entry/exit events.

For information about how Frida events flow from the target process into the Python host, see the Architecture page ([2]()), or the Dwarf Class signal catalogue ([4.1]()). For the CLI equivalent of Java tracing, see `dwarf-trace` ([3.2]()).

---

## Overview

The Java Trace Panel operates in two distinct phases:

1. **Setup phase** — the user selects which Java classes to trace from an enumerated class list.
2. **Active trace phase** — the panel displays live method entry/exit events as a custom-painted scrolling view.

These two phases are visually separated: the setup widgets (`setup_splitter`) are hidden when a trace is active, and the `JavaTraceView` (`events_list`) is shown in their place.

---

## Component Hierarchy

**Title: JavaTracePanel widget structure**

```mermaid
graph TD
    JavaTracePanel["JavaTracePanel\n(QWidget)"]
    toolbar["_tool_bar\n(QToolBar)"]
    start["Start action"]
    pause["Pause action"]
    stop["Stop action"]
    label["_entries_lbl\n(QLabel: 'Events: N')"]
    splitter["setup_splitter\n(QSplitter)\n[setup phase only]"]
    trace_list["trace_list\n(DwarfListView)\n[classes to trace]"]
    class_list["class_list\n(DwarfListView)\n[all enumerated classes]"]
    events_list["events_list\n(JavaTraceView)\n[active trace only]"]

    JavaTracePanel --> toolbar
    toolbar --> start
    toolbar --> pause
    toolbar --> stop
    toolbar --> label
    JavaTracePanel --> splitter
    splitter --> trace_list
    splitter --> class_list
    JavaTracePanel --> events_list
```

Sources: [dwarf_debugger/ui/panels/panel_java_trace.py:240-321]()

---

## Signal Connections

`JavaTracePanel.__init__` wires itself to four signals on the `Dwarf` core object. These connections are established unconditionally at construction time.

| Signal (on `app.dwarf`) | Handler in `JavaTracePanel` | Purpose |
|---|---|---|
| `onJavaTraceEvent` | `on_event` | Receive a single trace entry/exit event |
| `onEnumerateJavaClassesStart` | `on_enumeration_start` | Clear the class list before enumeration |
| `onEnumerateJavaClassesMatch` | `on_enumeration_match` | Append a discovered class to `class_list` |
| `onEnumerateJavaClassesComplete` | `on_enumeration_complete` | Sort both list models after enumeration |

Sources: [dwarf_debugger/ui/panels/panel_java_trace.py:245-251]()

---

## Control Methods

**Title: JavaTracePanel control flow and Frida API calls**

```mermaid
sequenceDiagram
    participant User as "User"
    participant Panel as "JavaTracePanel"
    participant View as "JavaTraceView (events_list)"
    participant Dwarf as "Dwarf.dwarf_api()"

    User->>Panel: "click Start"
    Panel->>Dwarf: "dwarf_api('startJavaTracer', [trace_classes])"
    Panel->>Panel: "setup_splitter.setVisible(False)"
    Panel->>View: "events_list.setVisible(True)"

    User->>Panel: "click Pause"
    Panel->>Dwarf: "dwarf_api('stopJavaTracer')"
    Note over Panel: "tracing = False; view stays visible"

    User->>Panel: "click Stop"
    Panel->>Dwarf: "dwarf_api('stopJavaTracer')"
    Panel->>View: "events_list.clear()"
    Panel->>Panel: "setup_splitter.setVisible(True)"
    Panel->>View: "events_list.setVisible(False)"
```

Sources: [dwarf_debugger/ui/panels/panel_java_trace.py:363-394]()

### `start_trace()`

[dwarf_debugger/ui/panels/panel_java_trace.py:375-387]()

Reads all rows from `trace_list_model`, builds a `trace_classes` list, and calls `dwarf_api('startJavaTracer', [trace_classes])`. If `trace_classes` is empty, returns immediately without starting. Switches view to `events_list`.

### `pause_trace()`

[dwarf_debugger/ui/panels/panel_java_trace.py:363-365]()

Calls `dwarf_api('stopJavaTracer')` and sets `self.tracing = False`. **Does not** clear the event view or switch back to the setup splitter — trace events remain visible.

### `stop_trace()`

[dwarf_debugger/ui/panels/panel_java_trace.py:389-394]()

Calls `dwarf_api('stopJavaTracer')`, switches back to `setup_splitter`, hides `events_list`, and calls `events_list.clear()` to discard all buffered events.

---

## Class Enumeration Flow

When the Frida agent enumerates Java classes in the target process, events arrive as a sequence of signals. The panel handles them as follows:

1. `on_enumeration_start`: calls `class_list.clear()` to reset the list.
2. `on_enumeration_match(java_class)`: appends `java_class` to `class_list_model`. If the class is also in `_prefixed_classes`, it is automatically added to `trace_list_model` as well.
3. `on_enumeration_complete`: sorts both `class_list_model` and `trace_list_model` alphabetically.

The `_prefixed_classes` list is a hardcoded set of commonly interesting classes:

```
android.util.Base64
java.security.MessageDigest
java.util.zip.GZIPOutputStream
```

Sources: [dwarf_debugger/ui/panels/panel_java_trace.py:256-261](), [dwarf_debugger/ui/panels/panel_java_trace.py:333-348]()

### User Interaction with Class Lists

- **Double-clicking** a row in `class_list` moves the class into `trace_list` (if not already present).
- **Double-clicking** a row in `trace_list` removes it.
- Right-clicking `class_list` opens a context menu with a **Search** option.

Sources: [dwarf_debugger/ui/panels/panel_java_trace.py:323-331](), [dwarf_debugger/ui/panels/panel_java_trace.py:396-397]()

---

## Event Data Structure

`on_event` receives a 4-tuple from the `onJavaTraceEvent` signal:

```
(trace, event, clazz, data)
```

| Field | Type | Values / Notes |
|---|---|---|
| `trace` | `str` | Must equal `'java_trace'` to be processed |
| `event` | `str` | `'enter'` (method called) or `'leave'` (method returned) |
| `clazz` | `str` | Fully-qualified class and method name, e.g. `com.example.Foo.bar` |
| `data` | `str` or JSON object | Argument values (enter) or return value (leave). Comma-separated values in `data` have commas replaced with `', '` before storage. |

The dict stored in `events_list.data` per event:

```python
{
    'event': event,    # 'enter' or 'leave'
    'class': clazz,    # method identifier string
    'data': data       # string or parsed dict
}
```

Sources: [dwarf_debugger/ui/panels/panel_java_trace.py:350-361]()

---

## JavaTraceView — Custom Rendering

`JavaTraceView` is a `QAbstractScrollArea` subclass that renders trace events using a custom `paintEvent`. It does not use standard Qt item model/view machinery.

**Title: JavaTraceView paintEvent rendering logic**

```mermaid
flowchart TD
    start["paintEvent called"]
    fill["Fill background (#181818)"]
    scroll["Compute visible slice\n(data_start..data_end)"]
    loop["For each line in slice"]
    parse["If data starts with '{',\nparse as JSON"]
    enter_or_leave{"event == 'enter'\nor 'leave'?"}
    draw_arrow_enter["Draw yellowgreen\nforward-pointing polygon"]
    draw_arrow_leave["Draw crimson\nbackward-pointing polygon"]
    draw_class["Draw class+method name text"]
    data_str{"data is str?"}
    draw_str["Draw raw string in #888"]
    draw_dict["For each key in dict:\ndraw 'arg_N:' or 'retval:' label\nthen draw value text"]
    advance["Advance drawing_pos_y"]

    start --> fill --> scroll --> loop --> parse --> enter_or_leave
    enter_or_leave -->|"enter"| draw_arrow_enter --> draw_class
    enter_or_leave -->|"leave"| draw_arrow_leave --> draw_class
    draw_class --> data_str
    data_str -->|"yes"| draw_str --> advance
    data_str -->|"no"| draw_dict --> advance
    advance --> loop
```

Sources: [dwarf_debugger/ui/panels/panel_java_trace.py:80-233]()

### Scroll Behavior

The view auto-scrolls to the bottom as new events arrive. If the user manually scrolls up (`_has_scrolled = True`), auto-scroll is suspended. Scrolling back to the bottom re-enables auto-scroll.

| Condition | `_has_scrolled` | Behavior |
|---|---|---|
| New events arrive, user at bottom | `False` | View auto-scrolls to latest event |
| User scrolls up | `True` | Auto-scroll suspended |
| User scrolls back to bottom | `False` | Auto-scroll resumes |

Sources: [dwarf_debugger/ui/panels/panel_java_trace.py:58-68]()

---

## Integration with AppWindow

The panel is lazily created in `AppWindow._create_ui_elem` when the element key `'jvm-tracer'` is requested. It is added to `main_tabs` with the tab label `'JVM tracer'`. The `AppWindow` holds a reference as `self.java_trace_panel`.

On session stop, `AppWindow.session_stopped` sets `self.java_trace_panel = None` directly ([dwarf_debugger/ui/app.py:755-756]()) rather than calling `close()` on it — this is noted in an inline comment as a known issue requiring refactor.

Sources: [dwarf_debugger/ui/app.py:604-608](), [dwarf_debugger/ui/app.py:755-756]()

---

## Known Issues and Limitations

| Issue | Location | Notes |
|---|---|---|
| Trace depth / indentation incomplete | [dwarf_debugger/ui/panels/panel_java_trace.py:104-110](), [dwarf_debugger/ui/panels/panel_java_trace.py:124-126]() | `trace_depth` tracking code is commented out throughout `paintEvent`. All events render at the same indentation level regardless of call nesting. |
| `_data_height` never updated | [dwarf_debugger/ui/panels/panel_java_trace.py:233-234]() | The line `self._data_height += drawing_pos_y` is commented out. The scrollbar range calculation in `add_event` falls back to a line-count-based estimate, which can cause distorted scrolling when individual events take multiple lines to render. |
| Raw weakref / handle in data | [dwarf_debugger/ui/panels/panel_java_trace.py:184-231]() | The Frida agent may deliver Java object references as opaque handle strings rather than resolved values. The panel renders whatever string the agent sends without any resolution step. |
| `pause_trace` and `stop_trace` call the same Frida API | [dwarf_debugger/ui/panels/panel_java_trace.py:363-365](), [dwarf_debugger/ui/panels/panel_java_trace.py:389-391]() | Both call `dwarf_api('stopJavaTracer')`. The distinction between pause and stop is purely local UI state. |

---

# Page: Android Integration

# Android Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dwarf_debugger/lib/adb.py](dwarf_debugger/lib/adb.py)
- [dwarf_debugger/lib/core.js](dwarf_debugger/lib/core.js)
- [dwarf_debugger/strace.py](dwarf_debugger/strace.py)
- [dwarf_debugger/ui/app.py](dwarf_debugger/ui/app.py)
- [dwarf_debugger/ui/device_window.py](dwarf_debugger/ui/device_window.py)
- [dwarf_debugger/ui/panels/panel_java_trace.py](dwarf_debugger/ui/panels/panel_java_trace.py)
- [dwarf_debugger/ui/widgets/device_bar.py](dwarf_debugger/ui/widgets/device_bar.py)
- [dwarf_debugger/version.py](dwarf_debugger/version.py)
- [setup.py](setup.py)
- [strace.py](strace.py)

</details>



This page describes how Dwarf manages Android devices: how it combines ADB shell commands with the Frida device manager to locate a USB device, verify root access, install or start the Frida server, and finally expose that device to the session layer for process attach or spawn. The scope covers the `Adb` class, the `DeviceBar` UI widget, and the two background worker threads that drive device enumeration and Frida server updates.

For a detailed reference on every public method of the `Adb` class, see [ADB Layer](#6.1). For how the resulting device object is consumed during session lifecycle (attach/spawn), see [Session Management](#4.2) and [Device Window and Device Bar](#5.2).

---

## Overview

Android support in Dwarf is built from three cooperating layers:

| Layer | Primary class | File |
|---|---|---|
| ADB shell bridge | `Adb` | `dwarf_debugger/lib/adb.py` |
| Device status UI + Frida lifecycle | `DeviceBar` | `dwarf_debugger/ui/widgets/device_bar.py` |
| Process/spawn selection dialog | `DeviceWindow` | `dwarf_debugger/ui/device_window.py` |
| Frida binary installer | `FridaUpdateThread` | `dwarf_debugger/ui/widgets/device_bar.py` |
| Frida device enumerator | `DevicesUpdateThread` | `dwarf_debugger/ui/widgets/device_bar.py` |

When the `android` session type is selected, `DeviceWindow` is constructed with `device='usb'`. Because no Frida device is available yet (the device is `None`), `DeviceBar` is inserted into the dialog to handle detection and server management before the process list can be populated.

**Component relationship diagram**

```mermaid
graph TD
    DW["DeviceWindow\n(device_window.py)"] -->|"device_type=usb, device=None"| DB["DeviceBar\n(device_bar.py)"]
    DB -->|"Adb()"| ADB["Adb\n(adb.py)"]
    DB -->|"Git().get_frida_version()"| GIT["Git\n(lib/git.py)"]
    DB --> DUT["DevicesUpdateThread\n(device_bar.py)"]
    DB --> FUT["FridaUpdateThread\n(device_bar.py)"]
    FUT --> ADB
    DUT -->|"frida.get_device_manager()\n.enumerate_devices()"| FridaDM["frida DeviceManager"]
    ADB -->|"adb -s serial shell ..."| ADBBIN["adb binary (host PATH)"]
    DW --> PL["ProcessList\n(ui/widgets/process_list.py)"]
    DW --> SL["SpawnsList\n(ui/widgets/spawns_list.py)"]
```

Sources: [dwarf_debugger/ui/device_window.py:31-78](), [dwarf_debugger/ui/widgets/device_bar.py:206-258](), [dwarf_debugger/lib/adb.py:24-49]()

---

## Android Session Type

In `DeviceWindow.__init__`, the `device` parameter determines which Frida handle to acquire at construction time:

| `device` argument | Frida call | DeviceBar shown? |
|---|---|---|
| `'local'` | `frida.get_local_device()` | No |
| `'usb'` | — (`self.device = None`) | **Yes** |
| `'ios'` | `frida.get_usb_device()` | No |
| `'remote'` | `frida.get_remote_device()` | No |

For `'usb'`, `self.device` starts as `None` and is only assigned after `DeviceBar` emits `onDeviceUpdated` with a confirmed device ID. Until then, `ProcessList` and `SpawnsList` have no device to query.

Sources: [dwarf_debugger/ui/device_window.py:52-68](), [dwarf_debugger/ui/device_window.py:91-95]()

---

## DeviceBar

`DeviceBar` is a `QWidget` subclass that only activates when `device_type == 'usb'`; for all other session types, `__init__` returns early without creating any widgets.

[dwarf_debugger/ui/widgets/device_bar.py:220-225]()

On construction, `DeviceBar`:
1. Instantiates `Adb()` and checks `self._adb.min_required` — raises an exception if ADB is unavailable or no device is reachable.
2. Calls `Git().get_frida_version()` to fetch the latest Frida release metadata from GitHub. The resulting download URLs are stored in `updated_frida_assets_url`, keyed by architecture (e.g. `'arm64'`, `'arm'`, `'x86'`).
3. Registers callbacks on `frida.get_device_manager()` for `'added'` and `'removed'` events so the UI reacts to hotplug.
4. Starts a polling `QTimer` (500ms interval) that periodically launches `DevicesUpdateThread` while no device has been confirmed.

### DeviceBar signals

| Signal | Emitted when |
|---|---|
| `onDeviceUpdated(str)` | Frida server confirmed running; passes device ID |
| `onDeviceSelected(str)` | (declared but not emitted in current code) |
| `onDeviceChanged(str)` | User changes device selection in combobox |

`DeviceWindow` connects `onDeviceUpdated` to its `_update_device()` slot, which calls `frida.get_device(device_id)` and assigns the result to both `proc_list.device` and `spawn_list.device`, unlocking the process/spawn lists.

Sources: [dwarf_debugger/ui/widgets/device_bar.py:206-260](), [dwarf_debugger/ui/device_window.py:145-153]()

### Device state machine and button visibility

`_check_device(frida_device)` is the core decision method. It calls `Adb.available()` and `Adb.is_frida_running()` to determine which action button to expose:

**DeviceBar._check_device state diagram**

```mermaid
flowchart TD
    A["_check_device(frida_device) called"] --> B{"Adb.available()\nadb + dev + (root or su)"}
    B -->|"False"| C{"Adb.non_root_available()\nadb + dev only"}
    C -->|"True"| D["Label: Device name + NOROOT\nonDeviceUpdated.emit()"]
    C -->|"False"| E["No action, label unchanged"]
    B -->|"True"| F["Label: Device name\nAdb.get_frida_version()"]
    F --> G{"frida version\nfound on device?"}
    G -->|"None"| H["Show _install_btn"]
    G -->|"Found"| I{"version matches\nupdated_frida_version?"}
    I -->|"No match"| J{"Adb.is_frida_running()?"}
    J -->|"Running"| K["Show _update_btn\nonDeviceUpdated.emit()"]
    J -->|"Not running"| L["Show _start_btn"]
    I -->|"Matches"| M{"Adb.is_frida_running()?"}
    M -->|"Not running"| N["Show _start_btn"]
    M -->|"Running"| O["Show _restart_btn\nonDeviceUpdated.emit()"]
```

Sources: [dwarf_debugger/ui/widgets/device_bar.py:343-377]()

---

## DevicesUpdateThread

`DevicesUpdateThread` is a `QThread` that calls `frida.get_device_manager().enumerate_devices()` and emits each discovered device via `onAddDevice`. When complete, it emits `onDevicesUpdated`.

`DeviceBar` connects `onAddDevice` to `on_add_deviceitem`, which filters for devices matching `wait_for_devtype` (`'usb'`). Once at least one device is found, the timer stops its polling cycle.

`onDevicesUpdated` triggers `_on_devices_finished()`: if a single device was found it calls `_check_device()` directly; if multiple devices are found, it populates `_devices_combobox` and lets the user choose.

Sources: [dwarf_debugger/ui/widgets/device_bar.py:184-203](), [dwarf_debugger/ui/widgets/device_bar.py:383-397]()

---

## FridaUpdateThread

`FridaUpdateThread` handles the full Frida server installation pipeline as a `QThread`. It is configured with two properties before `.start()` is called:

| Property | Type | Description |
|---|---|---|
| `adb` | `Adb` | Device bridge, used for push/mount/exec |
| `frida_update_url` | `str` | `.xz` download URL from GitHub releases |

**FridaUpdateThread.run() sequence**

```mermaid
sequenceDiagram
    participant FUT as "FridaUpdateThread.run()"
    participant Net as "requests.get(url)"
    participant FS as "local filesystem"
    participant ADB as "Adb instance"

    FUT->>Net: "GET frida-server-VERSION-android-ARCH.xz"
    Net-->>FS: "write frida.xz"
    FUT->>FS: "lzma.open(frida.xz) -> frida-server"
    FUT->>ADB: "mount_system() -> rw"
    FUT->>ADB: "push('frida-server', '/sdcard/')"
    FUT->>ADB: "su_cmd('cp /sdcard/frida-server /system/xbin/frida-server')"
    FUT->>ADB: "su_cmd('chown root:root ...')"
    FUT->>ADB: "su_cmd('chmod 06755 ...')"
    FUT->>ADB: "kill_frida()"
    FUT->>ADB: "get_frida_version() -> confirm binary"
    FUT->>ADB: "start_frida()"
    FUT-->>FUT: "onFinished.emit()"
```

The binary is placed in `/system/xbin/frida-server` (falling back to `/system/bin/frida-server` if `xbin` does not exist). After the thread completes, `DeviceBar._frida_updated()` re-runs `_on_devices_finished()` to refresh device state.

Signals emitted during the run:

| Signal | When |
|---|---|
| `onStatusUpdate(str)` | At each major step (download, extract, push, start) |
| `onFinished()` | On success |
| `onError(str)` | On any failure (no network, write error, start failure) |

Sources: [dwarf_debugger/ui/widgets/device_bar.py:32-181]()

---

## Frida Server Lifecycle (via Adb)

`DeviceBar` delegates all shell-level Frida operations to `Adb`. The three methods used directly by `DeviceBar` and `FridaUpdateThread` are:

| Method | What it does |
|---|---|
| `Adb.is_frida_running()` | Checks for a running frida/frida-server process using `pidof` or `ps` |
| `Adb.start_frida(daemonize=True, restart=False)` | Runs `frida -D` or `frida-server -D` via `su_cmd` |
| `Adb.kill_frida()` | Sends `kill -9` to the frida process via `killall` or `pidof` + `kill` |

`Adb` also exposes `get_frida_version()`, which calls `shell frida --version` (or `shell frida-server --version`) to determine the installed version and sets `_alternate_frida_name = True` when only `frida-server` is found. This flag affects all subsequent `start_frida`, `kill_frida`, and `is_frida_running` calls.

Port forwarding (`adb forward tcp:27042 tcp:27042`) is set up automatically during `Adb._check_requirements()` once a device serial is confirmed.

For a full reference on `Adb` method internals, root detection, and package/file operations, see [ADB Layer](#6.1).

Sources: [dwarf_debugger/lib/adb.py:319-456](), [dwarf_debugger/lib/adb.py:258-261]()

---

## Full Android Session Startup Flow

**From device plug-in to process attach**

```mermaid
sequenceDiagram
    participant U as "User"
    participant DW as "DeviceWindow"
    participant DB as "DeviceBar"
    participant DUT as "DevicesUpdateThread"
    participant ADB as "Adb"
    participant FUT as "FridaUpdateThread"
    participant FR as "frida Python API"
    participant PL as "ProcessList / SpawnsList"

    U->>DW: "selects Android session"
    DW->>DB: "DeviceBar(device_type='usb')"
    DB->>ADB: "Adb() -> _check_min_required()"
    DB->>DB: "QTimer starts (500ms)"
    DB->>DUT: "DevicesUpdateThread.start()"
    DUT->>FR: "frida.get_device_manager().enumerate_devices()"
    FR-->>DUT: "device list"
    DUT-->>DB: "onAddDevice(dict)"
    DUT-->>DB: "onDevicesUpdated()"
    DB->>ADB: "_adb.device = frida_device.id"
    Note over ADB: "_check_requirements(): root, su,\nSDK version, port forward"
    DB->>ADB: "get_frida_version()"
    alt "Frida not installed"
        DB->>U: "Show _install_btn"
        U->>DB: "clicks Install Frida"
        DB->>FUT: "FridaUpdateThread.start(url, adb)"
        FUT-->>DB: "onFinished()"
    else "Frida installed, not running"
        DB->>U: "Show _start_btn"
        U->>DB: "clicks Start Frida"
        DB->>ADB: "start_frida()"
    else "Frida running"
        DB->>DB: "onDeviceUpdated.emit(device_id)"
    end
    DB-->>DW: "onDeviceUpdated(device_id)"
    DW->>FR: "frida.get_device(device_id)"
    DW->>PL: "proc_list.device = device\nspawn_list.device = device"
    U->>PL: "selects process or app"
    PL-->>DW: "onSelectedProcess / onSpawnSelected"
    DW-->>DW: "onSelectedProcess.emit([device, pid])"
```

Sources: [dwarf_debugger/ui/device_window.py:83-168](), [dwarf_debugger/ui/widgets/device_bar.py:206-496](), [dwarf_debugger/lib/adb.py:80-274]()

---

## Architecture Notes

- `DeviceBar` only exists for `device_type == 'usb'` sessions. The widget returns from `__init__` without creating any child widgets for any other type. [dwarf_debugger/ui/widgets/device_bar.py:222-226]()
- The `Adb` class is also instantiated directly by `DeviceBar`, separate from any global state. Each `DeviceBar` instance owns its own `Adb` instance.
- `Adb.available()` requires all three: `_adb_available`, `_dev_emu`, and (`_is_root` or `_is_su`). `non_root_available()` requires only `_adb_available` and `_dev_emu`. When only non-root is available, `DeviceBar` still emits `onDeviceUpdated` (allowing a Frida server that was started externally to be used), but shows `(NOROOT!)` in the label. [dwarf_debugger/lib/adb.py:300-309](), [dwarf_debugger/ui/widgets/device_bar.py:379-381]()
- Architecture detection for the Frida binary download uses `Adb.get_device_arch()` (`getprop ro.product.cpu.abi`) and maps `arm64-v8a` → `arm64`, `armeabi-v7a` → `arm`. [dwarf_debugger/ui/widgets/device_bar.py:438-451]()

---

# Page: ADB Layer

# ADB Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dwarf_debugger/lib/adb.py](dwarf_debugger/lib/adb.py)
- [dwarf_debugger/ui/app.py](dwarf_debugger/ui/app.py)
- [dwarf_debugger/ui/panels/panel_java_trace.py](dwarf_debugger/ui/panels/panel_java_trace.py)
- [dwarf_debugger/ui/widgets/device_bar.py](dwarf_debugger/ui/widgets/device_bar.py)
- [dwarf_debugger/version.py](dwarf_debugger/version.py)

</details>



This page documents the `Adb` class in `dwarf_debugger/lib/adb.py`, which is Dwarf's wrapper around the `adb` command-line tool. It handles device detection, root/su privilege probing, Frida server lifecycle management, package enumeration, and file transfer to/from a connected Android device or emulator.

For information about the UI component that drives `Adb` interactively (device selection, Frida version checking, one-click install/update/restart), see the Device Window and Device Bar page ([5.2](#5.2)). For the broader Android session type and how ADB fits into the full debugging session lifecycle, see [6](#6).

---

## Role in the System

The `Adb` class sits between the UI layer and the raw shell, providing a typed Python interface over `adb` shell commands. It is instantiated by `DeviceBar` and also referenced indirectly by `FridaUpdateThread` when pushing a new Frida server binary to the device.

**Class**: `Adb` ([dwarf_debugger/lib/adb.py:24-611]())  
**Base class**: `QObject` (PyQt5)

**System context diagram:**

```mermaid
flowchart TD
    DeviceBar["DeviceBar\n(device_bar.py)"] -->|"instantiates"| Adb["Adb\n(adb.py)"]
    FridaUpdateThread["FridaUpdateThread\n(device_bar.py)"] -->|"uses .adb property"| Adb
    Adb -->|"calls"| utils_do_shell["utils.do_shell_command()"]
    utils_do_shell -->|"executes"| adb_binary["adb binary\n(system PATH)"]
    Adb -->|"uses"| AndroidPackage["AndroidPackage\n(android.py)"]
```

Sources: [dwarf_debugger/lib/adb.py:1-50](), [dwarf_debugger/ui/widgets/device_bar.py:229-253]()

---

## Constructor and Initialization

```
Adb.__init__(parent=None)
```

The constructor initializes all instance flags to safe defaults and immediately calls `_check_min_required()`.

| Instance variable | Type | Default | Meaning |
|---|---|---|---|
| `_adb_available` | `bool` | `False` | `adb` binary found and at least one device listed |
| `_dev_emu` | `bool` | `False` | A device or emulator is currently reachable |
| `_is_root` | `bool` | `False` | Shell is already running as root (uid=0) |
| `_is_su` | `bool` | `False` | `su` binary is available on the device |
| `_have_pidof` | `bool` | `False` | `pidof` command is available |
| `_have_killall` | `bool` | `False` | `killall` command is available |
| `_device_serial` | `str\|None` | `None` | ADB device serial number |
| `_android_version` | `str` | `''` | Value of `ro.build.version.release` |
| `_sdk_version` | `str` | `''` | Value of `ro.build.version.sdk` |
| `_oreo_plus` | `bool` | `False` | Android version ≥ 8 (Oreo); affects `ps` command syntax |
| `_alternate_su_binary` | `bool` | `False` | `su` uses `su 0 <cmd>` form instead of `su -c <cmd>` |
| `_alternate_frida_name` | `bool` | `False` | Frida binary is named `frida-server` rather than `frida` |
| `_syspart_name` | `str` | `'/system'` | Resolved system partition path (Magisk-aware) |

Sources: [dwarf_debugger/lib/adb.py:29-48]()

---

## Properties

### `min_required`

```python
@property
def min_required(self) -> bool
```

Returns `_adb_available`. This is checked before any further operation to gate whether the `Adb` instance is usable at all. `FridaUpdateThread` checks this property before starting ([dwarf_debugger/ui/widgets/device_bar.py:82-84]()).

### `device`

```python
@property
def device(self) -> str | None

@device.setter
def device(self, value: str)
```

Getting the property returns `_device_serial`. Setting it to a string value triggers `_check_requirements()`, which re-probes root access and all device properties for the newly assigned serial. Setting a non-string or raises `ValueError` resets to `None`.

Sources: [dwarf_debugger/lib/adb.py:53-68](), [dwarf_debugger/lib/adb.py:70-76]()

---

## Availability Checks

Three methods establish layered availability:

| Method | Returns `True` when |
|---|---|
| `is_adb_available()` | `_adb_available` is `True` |
| `non_root_available()` | `_adb_available` and `_dev_emu` |
| `available()` | `_adb_available` and `_dev_emu` and (`_is_root` or `_is_su`) |

Most file-transfer and package methods only require `is_adb_available()`. Frida management methods require full `available()`.

Sources: [dwarf_debugger/lib/adb.py:300-309](), [dwarf_debugger/lib/adb.py:382-385]()

---

## Initialization Flow

### `_check_min_required()`

Called once in `__init__`. Sets `_adb_available` to `True` only if:
1. `adb --version` output contains `'Android Debug Bridge'`, and
2. `adb devices` returns at least one non-header, non-daemon line.

If the `adb` binary is not found, the resulting `IOError` (errno 2) is caught silently.

### `_check_requirements()`

Called when `device` is set. Probes the device for all capabilities in sequence:

**Initialization sequence diagram:**

```mermaid
sequenceDiagram
    participant caller as "caller (DeviceBar)"
    participant Adb as "Adb"
    participant shell as "adb shell"

    caller->>Adb: "adb.device = serial"
    Adb->>shell: "shell date"
    shell-->>Adb: "date output or error"
    Adb->>shell: "shell su -c date"
    shell-->>Adb: "su date output"
    Note over Adb: "Detects _is_su, _is_root, _alternate_su_binary"
    Adb->>shell: "shell mount | grep system"
    shell-->>Adb: "mount output"
    Note over Adb: "Resolves _syspart_name (Magisk paths)"
    Adb->>shell: "shell getenforce"
    shell-->>Adb: "Enforcing | Permissive | Disabled"
    Note over Adb: "Calls setenforce 0 if enforcing"
    Adb->>shell: "shell getprop ro.build.version.sdk"
    shell-->>Adb: "SDK version"
    Adb->>shell: "shell getprop ro.build.version.release"
    shell-->>Adb: "Android version"
    Note over Adb: "Sets _oreo_plus flag"
    Adb->>shell: "adb forward tcp:27042 tcp:27042"
    Adb->>shell: "shell pidof -s pidof"
    shell-->>Adb: "result"
    Note over Adb: "Sets _have_pidof, _have_killall"
```

Sources: [dwarf_debugger/lib/adb.py:123-274]()

---

## Shell Command Helpers

### `_do_adb_command(cmd, timeout=60)`

The low-level wrapper. Checks `is_adb_available()` and delegates to `utils.do_shell_command()`, prepending `adb -s <serial>`. Returns `None` if no device is found. All other methods go through this helper.

### `su_cmd(cmd, timeout=60)`

Wraps `_do_adb_command` to execute a command with elevated privileges. Requires `available()`.

| State | Command issued |
|---|---|
| `_is_su` and not `_alternate_su_binary` | `adb shell su -c <cmd>` |
| `_is_su` and `_alternate_su_binary` | `adb shell su 0 <cmd>` |
| `_is_root` (no su binary needed) | `adb shell <cmd>` |

If `su -c` returns `'Unknown id:'`, `_alternate_su_binary` is flipped and the call retries automatically.

**Command execution map:**

```mermaid
flowchart TD
    su_cmd["su_cmd(cmd)"] --> check_avail{"available()?"}
    check_avail -->|"No"| ret_none["return None"]
    check_avail -->|"Yes"| is_su{"_is_su?"}
    is_su -->|"Yes, alternate"| alt_cmd["adb shell su 0 cmd\n(_do_adb_command)"]
    is_su -->|"Yes, standard"| std_cmd["adb shell su -c cmd\n(_do_adb_command)"]
    std_cmd -->|"Unknown id: error"| flip["_alternate_su_binary = True\nretry su_cmd"]
    is_su -->|"No"| is_root{"_is_root?"}
    is_root -->|"Yes"| root_cmd["adb shell cmd\n(_do_adb_command)"]
    is_root -->|"No"| ret_none2["return None"]
```

Sources: [dwarf_debugger/lib/adb.py:285-298](), [dwarf_debugger/lib/adb.py:585-611]()

---

## Frida Server Management

These methods all require `available()` (root or su).

### `get_frida_version()`

Runs `frida --version` on the device. If the binary is not found, retries with `frida-server --version` and sets `_alternate_frida_name = True` if found. Parses the version string as `major.minor.patch` and returns it as a string, or `None` if not found or unparseable.

### `is_frida_running()`

Checks whether a Frida process is currently running:

1. If `_have_pidof`: calls `su_cmd('pidof -s frida[-server]')` and checks for a valid integer PID.
2. Falls back to `su_cmd('ps [-A] | grep frida')` (uses `-A` for Oreo+).

### `kill_frida()`

Kills the Frida server process:

| Condition | Command used |
|---|---|
| `_have_killall` | `killall -9 frida[-server]` |
| `_have_pidof` | `pidof -s frida`, then `kill -9 <pid>` |
| Oreo+ fallback | `kill -9 $(ps -A \| grep frida \| awk '{ print $1 }')` |
| Pre-Oreo fallback | `kill -9 $(ps \| grep frida \| awk '{ print $2 }')` |

Returns `not is_frida_running()`.

### `start_frida(daemonize=True, restart=False)`

Starts the Frida server. If already running and `restart=False`, returns `True` immediately. If `restart=True`, calls `kill_frida()` first. Launches with `-D` flag when `daemonize=True` (with a 5-second timeout to avoid blocking on emulators). Returns `is_frida_running()`.

**Frida lifecycle state machine:**

```mermaid
stateDiagram-v2
    [*] --> "Stopped"
    "Stopped" --> "Running" : "start_frida()"
    "Running" --> "Stopped" : "kill_frida()"
    "Running" --> "Stopped" : "start_frida(restart=True)\nkills then restarts"
    "Stopped" --> "Running" : "start_frida(restart=True)"
```

Sources: [dwarf_debugger/lib/adb.py:319-421](), [dwarf_debugger/lib/adb.py:423-456]()

---

## Package Management

### `list_packages()`

Runs `adb shell pm list packages -f`. Parses each output line into an `AndroidPackage` object (from `dwarf_debugger/lib/android.py`) with `.path` (APK path) and `.package` (package name). Returns a list of `AndroidPackage` instances or `None` if ADB is unavailable.

### `package_path(package_name)`

Runs `adb shell pm path <package>` and parses the `package:/path/to/app.apk` output. Handles new Android package directory formats (strips trailing `apkpackage` suffix). Returns the path string or `None`.

### `kill_package(package)`

Runs `adb shell am force-stop <package>`. Only requires `is_adb_available()`.

### `install(path)`

Runs `adb install <path>`. Only requires `is_adb_available()`.

Sources: [dwarf_debugger/lib/adb.py:458-564]()

---

## File Transfer

Both methods only require `is_adb_available()`.

| Method | ADB command |
|---|---|
| `push(path, dest)` | `adb -s <serial> push <path> <dest>` |
| `pull(path, dest)` | `adb -s <serial> pull <path> <dest>` |

These are used by `FridaUpdateThread` when deploying a downloaded Frida server binary to the device:

```python
# From FridaUpdateThread.run():
self._adb.push('frida-server', '/sdcard/')
```

Sources: [dwarf_debugger/lib/adb.py:566-583](), [dwarf_debugger/ui/widgets/device_bar.py:144-146]()

---

## System Partition Mounting

### `mount_system()`

Attempts to remount the system partition read-write in order to install the Frida server binary to `/system/xbin` or `/system/bin`. The resolution order:

1. `su_cmd('mount -o rw,remount <syspart_name>')`
2. If that fails: `su_cmd('mount -o rw,remount /')`
3. If that also fails: `_do_adb_command('root')` + `_do_adb_command('remount')` (Android SDK emulator path)

Each attempt is verified by `_check_mounted_system()`, which creates and removes a test file at `/system/.dwarf_check`.

`_syspart_name` is resolved during `_check_requirements()` by examining `adb shell mount | grep system`:

| Mount output contains | `_syspart_name` set to |
|---|---|
| `/sbin/.magisk/block/system /` | `/sbin/.magisk/mirror/system` |
| `/system_root` | `/system_root` |
| `/sbin/.magisk/block/system_root /` | `/sbin/.magisk/mirror/system_root` |
| _(none of the above)_ | `/system` (default) |

Sources: [dwarf_debugger/lib/adb.py:196-203](), [dwarf_debugger/lib/adb.py:512-553]()

---

## Diagnostics

### `get_states_string()`

Returns a human-readable summary of all availability flags:

```
adb: True
dev/emu: True
su: True
root: True

at least 3x True required
```

### `get_device_arch()`

Returns the value of `ro.product.cpu.abi` from the device (e.g., `arm64-v8a`, `armeabi-v7a`, `x86_64`). Used by `DeviceBar` to select the correct Frida server download URL for the device architecture.

Sources: [dwarf_debugger/lib/adb.py:275-283](), [dwarf_debugger/lib/adb.py:311-317](), [dwarf_debugger/ui/widgets/device_bar.py:438-450]()

---

## Method Summary

```mermaid
flowchart LR
    subgraph "Adb (adb.py)"
        subgraph "Availability"
            min_required["min_required\n(property)"]
            is_adb_available["is_adb_available()"]
            non_root_available["non_root_available()"]
            available["available()"]
        end
        subgraph "Shell Helpers"
            do_adb["_do_adb_command(cmd)"]
            su_cmd_m["su_cmd(cmd)"]
        end
        subgraph "Frida Lifecycle"
            get_frida_ver["get_frida_version()"]
            is_frida_running["is_frida_running()"]
            kill_frida["kill_frida()"]
            start_frida["start_frida()"]
        end
        subgraph "Packages"
            list_pkgs["list_packages()"]
            pkg_path["package_path()"]
            kill_pkg["kill_package()"]
            install_m["install()"]
        end
        subgraph "Files"
            push_m["push()"]
            pull_m["pull()"]
        end
        subgraph "System"
            mount_sys["mount_system()"]
            get_arch["get_device_arch()"]
        end
    end
```

Sources: [dwarf_debugger/lib/adb.py:1-611]()