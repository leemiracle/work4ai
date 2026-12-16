<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/x64dbg · page 8 Cross-Platform and Auxiliary Tools · fetched 2026-11-16 -->

# Cross-Platform and Auxiliary Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cross/CMakeLists.txt](src/cross/CMakeLists.txt)
- [src/cross/cmake.toml](src/cross/cmake.toml)
- [src/cross/hex_viewer/DataTable.cpp](src/cross/hex_viewer/DataTable.cpp)
- [src/cross/hex_viewer/MainWindow.cpp](src/cross/hex_viewer/MainWindow.cpp)
- [src/cross/hex_viewer/MainWindow.h](src/cross/hex_viewer/MainWindow.h)
- [src/cross/hex_viewer/MiniHexDump.cpp](src/cross/hex_viewer/MiniHexDump.cpp)
- [src/cross/hex_viewer/main.cpp](src/cross/hex_viewer/main.cpp)
- [src/cross/minidump/MiniThreads.cpp](src/cross/minidump/MiniThreads.cpp)
- [src/cross/minidump/main.cpp](src/cross/minidump/main.cpp)
- [src/cross/release_notes/main.cpp](src/cross/release_notes/main.cpp)
- [src/cross/remote_table/main.cpp](src/cross/remote_table/main.cpp)
- [src/cross/widgets/CMakeLists.txt](src/cross/widgets/CMakeLists.txt)

</details>



The `src/cross` directory contains a suite of standalone tools, shared components, and alternative front-ends designed to provide debugger-like functionality outside the main `x64dbg` GUI process [src/cross/CMakeLists.txt:1-128](). Additionally, the automated test suite provides regression validation and automated execution verification [src/cross/CMakeLists.txt:42-45](). 

These auxiliary tools leverage a shared subset of GUI code known as `x64dbg::widgets` to deliver consistent binary inspection, disassembly, and hex dumping capabilities across platforms [src/cross/widgets/CMakeLists.txt:123-128]().

### Subtree Architecture

```mermaid
graph TD
    subgraph "Cross_Subtree_[src/cross]"
        hex_viewer["hex_viewer\n[src/cross/cmake.toml:80-96]"] --> widgets["x64dbg::widgets\n[src/cross/widgets/CMakeLists.txt:123-128]"]
        minidump["minidump\n[src/cross/cmake.toml:38-51]"] --> widgets
        remote_table["remote_table\n[src/cross/cmake.toml:53-64]"] --> widgets
        release_notes["release_notes\n[src/cross/cmake.toml:66-78]"] --> widgets
        debugger["debugger\n[src/cross/cmake.toml:107-124]"] --> ElfBug["ElfBug\n[src/cross/cmake.toml:98-106]"]
        debugger --> widgets
    end

    Sources["Sources: [src/cross/cmake.toml:38-124](), [src/cross/widgets/CMakeLists.txt:123-128]()"]
```

Sources: [src/cross/CMakeLists.txt:1-128](), [src/cross/widgets/CMakeLists.txt:123-128]()

---

## 8.1 Headless Mode

Headless mode provides a mechanism to execute the `dbg` engine and run script files or command sequences without launching the Qt graphical interface. It initializes via `_gui_guiinit` and establishes a command loop to process inputs from standard input or automated drivers.

State mirroring is handled via the `GuiState` struct, which tracks virtual addresses like disassembly (`disasm`), instruction pointers (`cip`), stack pointers (`csp`), and memory map references so that scripts expecting UI state remain compatible. 

For full details on console loops, script language registration, the Python test runner (`run.py`), and CI pipelines, see [Headless Mode](#8.1).

Sources: [src/cross/CMakeLists.txt:1-128]()

---

## 8.2 Cross-Platform Widgets and Hex Viewer

The `src/cross/widgets` library serves as the shared foundation for auxiliary tools, incorporating essential view components like `HexDump`, `Disassembly`, and `RegistersView`, along with accessibility adaptors via `CrossAccessible` [src/cross/widgets/CMakeLists.txt:30-117](). 

Key standalone binaries built upon this library include:
*   **hex_viewer**: A binary inspection tool integrated with `libpl` and pattern language parsing to analyze file structures [src/cross/cmake.toml:80-96](). The `MainWindow` class in `hex_viewer` manages the UI, including a `MiniHexDump` for hex display, a `CodeEditor` for pattern language, and a `DataTable` for inspecting selected data [src/cross/hex_viewer/MainWindow.h:22-64](), [src/cross/hex_viewer/DataTable.cpp:6-74]().
*   **minidump**: A cross-platform Windows minidump parser using `udmp-parser` and `linux-pe` to navigate dump contexts, memory maps, and threads [src/cross/cmake.toml:38-51](). The `minidump` application's `MainWindow` loads dump files and displays thread information using `MiniThreads` and map parsers [src/cross/minidump/MainWindow.h:18-49](), [src/cross/minidump/MainWindow.cpp:40-74]().
*   **remote_table**: A JSON-RPC WebSocket client and server pairing (`TableServer`, `OverlayFrame`) designed to render external tabular data inside an x64dbg-styled widget [src/cross/cmake.toml:53-64](). The `remote_table` application uses `QDarkApplication` for consistent theming [src/cross/remote_table/main.cpp:8-20]().
*   **release_notes**: A standalone dialog utility for viewing application change logs [src/cross/cmake.toml:66-78](). It uses `ReleaseNotesDialog` to display markdown content [src/cross/release_notes/main.cpp:6-31]().

**Auxiliary Tools Component Interaction**
```mermaid
graph TD
    subgraph "Applications"
        hv["hex_viewer\n[src/cross/cmake.toml:80-96]"]
        md["minidump\n[src/cross/cmake.toml:38-51]"]
        rt["remote_table\n[src/cross/cmake.toml:53-64]"]
        rn["release_notes\n[src/cross/cmake.toml:66-78]"]
    end

    subgraph "Shared_Framework"
        w["x64dbg::widgets\n[src/cross/widgets/CMakeLists.txt:123-128]"]
    end

    hv --> w
    md --> w
    rt --> w
    rn --> w

    Sources["Sources: [src/cross/cmake.toml:38-78](), [src/cross/widgets/CMakeLists.txt:123-128]()"]
```

For full details on widget hierarchies, standalone app implementations, and the Linux front-end, see [Cross-Platform Widgets and Hex Viewer](#8.2).

Sources: [src/cross/cmake.toml:38-96](), [src/cross/widgets/CMakeLists.txt:30-117](), [src/cross/hex_viewer/MainWindow.h:22-64](), [src/cross/hex_viewer/DataTable.cpp:6-74](), [src/cross/minidump/MainWindow.h:18-49](), [src/cross/minidump/MainWindow.cpp:40-74](), [src/cross/remote_table/main.cpp:8-20](), [src/cross/release_notes/main.cpp:6-31]()

---

## 8.3 ElfBug: Linux Debugger Core

`ElfBug` is a native Linux debugging engine implemented under `src/cross/ElfBug` [src/cross/cmake.toml:98-106](). It provides a low-level debug loop, signal handling, process/thread/memory abstractions, breakpoints, and register manipulation utilizing `ptrace` [src/cross/cmake.toml:98-106]().

The engine is wrapped by a Qt-based debugger front-end (`debugger`) that integrates `ElfBug` with `x64dbg::widgets` for cross-platform binary analysis on Linux [src/cross/cmake.toml:107-124]().

**ElfBug Architecture**
```mermaid
graph TD
    subgraph "Linux_Frontend"
        debugger["debugger (Qt)\n[src/cross/cmake.toml:107-124]"]
    end

    subgraph "ElfBug_Core"
        elfbug["ElfBug\n[src/cross/cmake.toml:98-106]"]
    end

    debugger --> elfbug

    Sources["Sources: [src/cross/cmake.toml:98-124]()"]
```

For full details on the debug loop, signal handling, abstractions, C API, and test harness, see [ElfBug: Linux Debugger Core](#8.3).

Sources: [src/cross/cmake.toml:98-124]()

---

