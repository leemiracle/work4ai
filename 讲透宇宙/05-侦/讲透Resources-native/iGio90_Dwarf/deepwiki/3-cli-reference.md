<!-- source: DeepWiki mcp.deepwiki.com · repo iGio90/Dwarf · page 3 CLI Reference · fetched 2026-11-16 -->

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

