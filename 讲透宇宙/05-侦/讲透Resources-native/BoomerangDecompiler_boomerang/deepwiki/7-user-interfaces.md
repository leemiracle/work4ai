<!-- source: DeepWiki mcp.deepwiki.com · repo BoomerangDecompiler/boomerang · page 7 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-cli/CommandlineDriver.cpp](src/boomerang-cli/CommandlineDriver.cpp)
- [src/boomerang-cli/CommandlineDriver.h](src/boomerang-cli/CommandlineDriver.h)
- [src/boomerang-cli/Main.cpp](src/boomerang-cli/Main.cpp)
- [src/boomerang-gui/Decompiler.h](src/boomerang-gui/Decompiler.h)
- [src/boomerang-gui/Main.cpp](src/boomerang-gui/Main.cpp)
- [src/boomerang-gui/MainWindow.cpp](src/boomerang-gui/MainWindow.cpp)
- [src/boomerang-gui/MainWindow.h](src/boomerang-gui/MainWindow.h)
- [src/boomerang-gui/MainWindow.ui](src/boomerang-gui/MainWindow.ui)
- [src/boomerang-gui/RTLEditor.cpp](src/boomerang-gui/RTLEditor.cpp)
- [src/boomerang-gui/RTLEditor.h](src/boomerang-gui/RTLEditor.h)
- [src/boomerang-gui/SettingsDlg.cpp](src/boomerang-gui/SettingsDlg.cpp)
- [src/boomerang-gui/SettingsDlg.h](src/boomerang-gui/SettingsDlg.h)
- [src/boomerang-gui/SettingsDlg.ui](src/boomerang-gui/SettingsDlg.ui)
- [src/boomerang/core/Settings.h](src/boomerang/core/Settings.h)
- [src/boomerang/core/Watcher.cpp](src/boomerang/core/Watcher.cpp)
- [src/boomerang/core/Watcher.h](src/boomerang/core/Watcher.h)
- [tests/unit-tests/boomerang-cli/CommandLineDriverTest.cpp](tests/unit-tests/boomerang-cli/CommandLineDriverTest.cpp)

</details>



The Boomerang decompiler provides two distinct front-end user interfaces built on top of the shared core library (`libboomerang`): a command-line interface (`boomerang-cli`) and a Qt-based graphical user interface (`boomerang-gui`). Both interfaces utilize the top-level `Project` and `Settings` infrastructure to drive binary loading, decoding, analysis, and code generation [src/boomerang-cli/CommandlineDriver.cpp:26-28](), [src/boomerang/core/Settings.h:25-26](), [src/boomerang-gui/Decompiler.h:32-33]().

---

## 7.1 Command Line Interface

The command-line interface is orchestrated by `CommandlineDriver` and entry point code in `Main.cpp`. It provides automated batch processing, option parsing for configuration flags, and an interactive console mode driven by user input or replay scripts [src/boomerang-cli/CommandlineDriver.cpp:104-199](), [src/boomerang-cli/CommandlineDriver.h:21-52](). 

For full technical details on command-line option parsing, `Main.cpp`, interactive console commands, and replay scripts, see [Command Line Interface](#7.1).

```mermaid
graph TD
    A["Main Entry Point"] --> B["CommandlineDriver"]
    B -->|Populates| C["Settings"]
    B -->|Drives| D["Project"]
    B -->|Optional| E["Console"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: CLI Control Flow and Code Entities*

**Sources:**
- `src/boomerang-cli/CommandlineDriver.cpp` [src/boomerang-cli/CommandlineDriver.cpp:26-32]()
- `src/boomerang-cli/CommandlineDriver.h` [src/boomerang-cli/CommandlineDriver.h:21-52]()
- `src/boomerang/core/Settings.h` [src/boomerang/core/Settings.h:25-103]()

---

## 7.2 Qt GUI

The graphical user interface (`boomerang-gui`) provides an interactive workstation environment for inspecting binaries, control flow graphs, RTLs, and decompiled C source code. It separates the heavy lifting of decompilation from the UI thread by executing tasks inside a threaded `Decompiler` worker object, which implements the `IWatcher` callback interface to report progress [src/boomerang-gui/MainWindow.cpp:27-40](), [src/boomerang-gui/Decompiler.h:32-48]().

For detailed coverage of `MainWindow`, the `Decompiler` background worker, `RTLEditor`, `SettingsDlg`, and the progress watcher interface, see [Qt GUI](#7.2).

```mermaid
graph TD
    A["MainWindow"] -->|Controls Thread| B["Decompiler Worker"]
    B -->|Implements| C["IWatcher"]
    A -->|Opens| D["RTLEditor"]
    A -->|Configures via| E["SettingsDlg"]
    B -->|Wraps| F["Project"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Qt GUI Architecture and Code Entities*

**Sources:**
- `src/boomerang-gui/MainWindow.cpp` [src/boomerang-gui/MainWindow.cpp:27-40]()
- `src/boomerang-gui/Decompiler.h` [src/boomerang-gui/Decompiler.h:32-48]()
- `src/boomerang-gui/RTLEditor.cpp` [src/boomerang-gui/RTLEditor.cpp:19-27]()
- `src/boomerang-gui/SettingsDlg.cpp` [src/boomerang-gui/SettingsDlg.cpp:24-28]()
- `src/boomerang/core/Watcher.h` [src/boomerang/core/Watcher.h:21-74]()

---

