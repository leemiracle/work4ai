<!-- source: DeepWiki mcp.deepwiki.com · repo vivisect/vivisect · page 5 vtrace: Programmatic Debugger Framework · fetched 2026-11-16 -->

# vtrace: Programmatic Debugger Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [CHANGELOG.rst](CHANGELOG.rst)
- [envi/expression.py](envi/expression.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_dev.txt](requirements_dev.txt)
- [vdb/__init__.py](vdb/__init__.py)
- [vivisect/analysis/generic/switchcase.py](vivisect/analysis/generic/switchcase.py)
- [vtrace/__init__.py](vtrace/__init__.py)
- [vtrace/breakpoints.py](vtrace/breakpoints.py)
- [vtrace/notifiers.py](vtrace/notifiers.py)
- [vtrace/platforms/base.py](vtrace/platforms/base.py)
- [vtrace/platforms/linux.py](vtrace/platforms/linux.py)
- [vtrace/platforms/posix.py](vtrace/platforms/posix.py)
- [vtrace/tests/testbasic.py](vtrace/tests/testbasic.py)
- [vtrace/tests/tests_breakpoints.py](vtrace/tests/tests_breakpoints.py)

</details>



`vtrace` is a multi-platform, programmatic debugging framework written in Python. It provides a unified API for process manipulation, memory access, and event handling across different operating systems. It serves as the instrumentation engine for the `vdb` debugger and can be used independently to create custom analysis tools, fuzzers, or automated tracers.

## Architecture and the Trace Object

The core of `vtrace` is the `Trace` class, which is a complex object built using Python mixins to provide a consistent interface regardless of the underlying platform or architecture [vtrace/__init__.py:105-111]().

### The Trace Class Hierarchy
The `Trace` class inherits from several foundational `envi` and `vtrace` components:
*   **`envi.memory.IMemory`**: Provides the standard memory read/write API [vtrace/__init__.py:105]().
*   **`envi.registers.RegisterContext`**: Manages CPU register state [vtrace/__init__.py:105]().
*   **`envi.symstore.resolver.SymbolResolver`**: Handles symbol resolution and address lookups [vtrace/__init__.py:105]().
*   **`vtrace.platforms.base.TracerBase`**: (Inherited via mixins) Manages internal debugger state such as breakpoints, thread lists, and the event loop [vtrace/platforms/base.py:21-26]().

### Trace Execution Flow
The following diagram illustrates the relationship between the high-level `Trace` API and the internal platform-specific implementations.

**Trace Execution and Event Lifecycle**
```mermaid
graph TD
    subgraph "Public API (Trace)"
        A["execute(cmdline)"] --> B["platformExec(cmdline)"]
        C["attach(pid)"] --> D["platformAttach(pid)"]
        E["stepi()"] --> F["platformStepi()"]
        G["run()"] --> H["_doRun()"]
    end

    subgraph "Internal Engine (TracerBase)"
        H --> I["platformContinue()"]
        I --> J["wait()"]
        J --> K["_doWait()"]
        K --> L["platformWait()"]
        L --> M["platformProcessEvent(event)"]
        M --> N["fireNotifiers(event)"]
    end

    subgraph "Code Entities"
        B -- "Implemented in" --> PLAT_L["vtrace/platforms/linux.py"]
        B -- "Implemented in" --> PLAT_W["vtrace/platforms/win32.py"]
        N -- "Calls" --> NOTIF["vtrace/notifiers.py:Notifier.notify"]
    end
```
Sources: [vtrace/__init__.py:179-190](), [vtrace/platforms/base.py:131-181](), [vtrace/notifiers.py:39-49]()

---

## Core Components

The framework is divided into several functional areas that manage the lifecycle of a debugged process.

### Trace API and Notifiers
The API allows for fine-grained control of the target. Events (such as library loads, thread creation, or breakpoints) are broadcast to registered `Notifier` objects via the `NOTIFY_*` system [vtrace/notifiers.py:4-12]().
*   **Modes**: `vtrace` supports various operational modes like `RunForever`, `NonBlocking`, and `ThreadProxy` [vtrace/__init__.py:130-135]().
*   **Breakpoints**: Objects that encapsulate the logic of halting execution. Types include `OneTimeBreak`, `HookBreakpoint`, and `StopRunForeverBreak` [vtrace/breakpoints.py:16-23, 183-199]().

For details, see [vtrace Core: Trace API, Breakpoints, and Notifiers](#5.1).

### Platform Support
`vtrace` abstracts platform-specific debugging primitives (like `ptrace` on Linux or `DEBUG_EVENT` loops on Windows) into the unified `Trace` interface.
*   **Linux**: Uses `ptrace` and `/proc/<pid>/mem` for high-performance memory access [vtrace/platforms/linux.py:34-45, 52-69]().
*   **Windows**: Leverages `kernel32.dll` debugging APIs and `dbghelp.dll` for symbol management.
*   **POSIX**: Provides common logic for signal handling (`SIGTRAP`, `SIGSTOP`) and ELF parsing [vtrace/platforms/posix.py:25-30, 134-140]().

For details, see [Platform Implementations: Linux, Windows, and macOS](#5.2).

---

## vdb: The Interactive Debugger

`vdb` is the primary command-line application built on top of the `vtrace` framework. It extends the `envi.cli.EnviMutableCli` to provide a GDB-like experience with features tailored for reverse engineering [vdb/__init__.py:175-180]().

**vdb System Integration**
```mermaid
graph LR
    subgraph "vdb Console"
        VDB_CLI["vdb.Vdb"] -- "commands" --> VDB_CMD["do_stepi / do_go / do_bp"]
    end

    subgraph "Proxy Layer"
        VDB_CMD -- "proxies to" --> VDB_TRACE["vdb.VdbTrace"]
        VDB_TRACE -- "wraps" --> VT_TRACE["vtrace.Trace"]
    end

    subgraph "Data Storage"
        VT_TRACE -- "stores in" --> VDB_META["Trace.metadata"]
        VDB_CLI -- "configures" --> VDB_CFG["envi.config.EnviConfig"]
    end
```
Sources: [vdb/__init__.py:83-88, 175-185, 225-226]()

Key features of `vdb` include:
*   **Runcache**: A mechanism for persisting debugger state across sessions [vdb/__init__.py:199]().
*   **Stalker**: A code coverage and flow tracking tool [vdb/__init__.py:24]().
*   **Extensions**: A plugin system for adding custom commands and UI elements [vdb/__init__.py:25, 186]().

For details, see [vdb: Interactive Debugger](#5.3).

---

## Related Subsystems

| Component | Role | File Reference |
| :--- | :--- | :--- |
| **Snapshots** | Saving and restoring the state of a `Trace` object. | [vtrace/snapshot.py]() |
| **Watchpoints** | Hardware or software-based memory access breakpoints. | [vtrace/watchpoints.py]() |
| **RMI** | Remote Method Invocation for debugging over a network. | [vtrace/rmi.py]() |
| **Util** | Helper functions for process enumeration and platform detection. | [vtrace/util.py]() |

Sources: [vtrace/__init__.py:80-84]()

---

