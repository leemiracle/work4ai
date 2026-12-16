<!-- source: DeepWiki mcp.deepwiki.com · repo HyperDbg/HyperDbg · page 11 Configuration and Build System · fetched 2026-11-16 -->

# Configuration and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [hyperdbg/hyperdbg.sln](hyperdbg/hyperdbg.sln)
- [hyperdbg/libhyperdbg/code/debugger/commands/debugging-commands/settings.cpp](hyperdbg/libhyperdbg/code/debugger/commands/debugging-commands/settings.cpp)
- [hyperdbg/libhyperdbg/code/debugger/commands/meta-commands/dump.cpp](hyperdbg/libhyperdbg/code/debugger/commands/meta-commands/dump.cpp)
- [utils/counter.py](utils/counter.py)

</details>



## Purpose and Scope

This document provides an overview of HyperDbg's build system and runtime configuration mechanisms. It covers the Visual Studio solution structure, project dependencies, external libraries integrated via Git submodules, and the runtime settings system that allows users to customize debugger behavior.

For detailed information about the build process and dependency management, see [Build System and Dependencies](#11.1). For comprehensive documentation on runtime configuration options and the INI file format, see [Runtime Settings and Configuration](#11.2).

---

## Solution Structure Overview

HyperDbg is organized as a Visual Studio 2022 solution file located at [hyperdbg/hyperdbg.sln:1-337](). The solution contains multiple projects organized into logical groups, supporting both x64 debug and release configurations.

### Project Organization

The solution is structured into several logical folder hierarchies:

| Folder Category | Purpose | Projects |
|----------------|---------|----------|
| **User-Mode Applications** | End-user executables and test harness | `hyperdbg-cli`, `hyperdbg-test` |
| **User-Mode Libraries** | SDK and supporting libraries | `libhyperdbg`, `script-engine`, `symbol-parser`, `kdserial`, `pdbex` |
| **Kernel Drivers** | Kernel-mode drivers | `hyperkd`, `hyperlog`, `hypertrace`, `hyperevade` |
| **Hypervisor** | VMM component (DLL for linking) | `hyperhv` |
| **Examples** | Sample code for SDK usage | `hyperdbg_app`, `hyperdbg_driver` |
| **Include Hierarchy** | Shared headers and SDK definitions | Virtual folders for organization |

The solution file defines explicit project dependencies to ensure correct build order. For example, `hyperdbg-cli` depends on `libhyperdbg`, `kdserial`, `script-engine`, and `hyperdbg-test` [hyperdbg/hyperdbg.sln:6-12]().

---

## Project Dependency Graph

The following diagram illustrates the dependency relationships between projects, which determines the build order:

**Figure 1: Project Build Dependencies**

```mermaid
graph TB
    subgraph "Executables"
        CLI["hyperdbg-cli<br/>(Application)"]
        TEST["hyperdbg-test<br/>(Test Suite)"]
        EXAMPLE_APP["hyperdbg_app<br/>(Example)"]
    end
    
    subgraph "User-Mode Libraries"
        LIBHYPERDBG["libhyperdbg<br/>(DLL)"]
        SCRIPT_ENGINE["script-engine<br/>(LIB)"]
        SYMBOL_PARSER["symbol-parser<br/>(LIB)"]
        KDSERIAL["kdserial<br/>(LIB)"]
        PDBEX["pdbex<br/>(LIB)"]
    end
    
    subgraph "Kernel Drivers"
        HYPERKD["hyperkd.sys<br/>(Driver)"]
        HYPERLOG["hyperlog.sys<br/>(Driver)"]
        HYPERTRACE["hypertrace.sys<br/>(Driver)"]
        HYPEREVADE["hyperevade.sys<br/>(Driver)"]
        EXAMPLE_DRV["hyperdbg_driver<br/>(Example)"]
    end
    
    subgraph "Hypervisor"
        HYPERHV["hyperhv<br/>(DLL for linking)"]
    end
    
    CLI --> LIBHYPERDBG
    CLI --> KDSERIAL
    CLI --> SCRIPT_ENGINE
    CLI --> TEST
    
    TEST --> LIBHYPERDBG
    EXAMPLE_APP --> LIBHYPERDBG
    
    LIBHYPERDBG --> PDBEX
    LIBHYPERDBG --> SCRIPT_ENGINE
    
    SCRIPT_ENGINE --> SYMBOL_PARSER
    SYMBOL_PARSER --> PDBEX
    
    HYPERKD --> HYPERTRACE
    HYPERKD --> HYPERLOG
    HYPERKD --> HYPERHV
    
    HYPERHV --> KDSERIAL
    HYPERHV --> HYPEREVADE
    
    HYPEREVADE --> HYPERLOG
    
    EXAMPLE_DRV --> HYPERHV
```

**Sources:** [hyperdbg/hyperdbg.sln:6-238]()

This dependency graph ensures that:
- Base libraries (`pdbex`, `hyperlog`, `hypertrace`) build first
- Intermediate libraries (`symbol-parser`, `hyperevade`) build after their dependencies
- High-level libraries (`script-engine`, `hyperhv`, `libhyperdbg`) build after their dependencies
- Applications (`hyperdbg-cli`, `hyperkd`, examples) build last

---

## External Dependencies

HyperDbg integrates several external libraries and tools as Git submodules, managed in [.gitmodules:1-16]().

### Git Submodules

| Submodule | Path | Purpose |
|-----------|------|---------|
| **pdbex** | `hyperdbg/dependencies/pdbex` | Advanced PDB (Program Database) parsing library for symbol resolution |
| **script-engine-test** | `hyperdbg/tests/script-engine-test` | Test suite for validating script engine grammar and execution |
| **pciids** | `hyperdbg/miscellaneous/constants/pciid` | PCI vendor/device ID database for hardware identification |
| **ia32-doc** | `hyperdbg/dependencies/ia32-doc` | Intel Architecture 32-bit documentation and definitions |
| **zydis** | `hyperdbg/dependencies/zydis` | Fast and lightweight x86/x86-64 disassembler library |

**Sources:** [.gitmodules:1-16]()

### Additional Third-Party Libraries

Beyond Git submodules, HyperDbg includes headers for:

- **Keystone**: Assembler engine (headers in `include/keystone/`) [hyperdbg/hyperdbg.sln:190-203]()
- **Zydis**: Disassembler (export config in `include/zydis/`) [hyperdbg/hyperdbg.sln:184-188]()
- **inipp**: INI file parser for configuration management (used in settings implementation)
- **DbgHelp**: Microsoft symbol engine API (used by `symbol-parser`)

These libraries are referenced through include directories configured in individual project files.

---

## Runtime Configuration System

HyperDbg provides a persistent configuration system that allows users to customize debugger behavior across sessions. The configuration is stored in an INI file and managed through the `settings` command.

### Configuration Architecture

**Figure 2: Runtime Settings System**

```mermaid
graph TB
    USER["User Command<br/>'settings syntax intel'"]
    CMD_HANDLER["CommandSettings()<br/>settings.cpp:553"]
    
    subgraph "Settings Handlers"
        SYNTAX["CommandSettingsSyntax()<br/>settings.cpp:471"]
        AUTOFLUSH["CommandSettingsAutoFlush()<br/>settings.cpp:341"]
        AUTOUNPAUSE["CommandSettingsAutoUpause()<br/>settings.cpp:406"]
        ADDRCONV["CommandSettingsAddressConversion()<br/>settings.cpp:274"]
    end
    
    subgraph "Config File Operations"
        GET_VALUE["CommandSettingsGetValueFromConfigFile()<br/>settings.cpp:60"]
        SET_VALUE["CommandSettingsSetValueFromConfigFile()<br/>settings.cpp:115"]
        LOAD_DEFAULT["CommandSettingsLoadDefaultValuesFromConfigFile()<br/>settings.cpp:161"]
    end
    
    subgraph "Storage"
        CONFIG_PATH["GetConfigFilePath()<br/>Returns path to config.ini"]
        INI_FILE["config.ini<br/>[DEFAULT] section"]
    end
    
    subgraph "Runtime State"
        G_SYNTAX["g_DisassemblerSyntax<br/>(UINT32)"]
        G_AUTOFLUSH["g_AutoFlush<br/>(BOOLEAN)"]
        G_AUTOUNPAUSE["g_AutoUnpause<br/>(BOOLEAN)"]
        G_ADDRCONV["g_AddressConversion<br/>(BOOLEAN)"]
    end
    
    USER --> CMD_HANDLER
    CMD_HANDLER --> SYNTAX
    CMD_HANDLER --> AUTOFLUSH
    CMD_HANDLER --> AUTOUNPAUSE
    CMD_HANDLER --> ADDRCONV
    
    SYNTAX --> SET_VALUE
    AUTOFLUSH --> SET_VALUE
    AUTOUNPAUSE --> SET_VALUE
    ADDRCONV --> SET_VALUE
    
    SET_VALUE --> CONFIG_PATH
    GET_VALUE --> CONFIG_PATH
    LOAD_DEFAULT --> GET_VALUE
    
    CONFIG_PATH --> INI_FILE
    
    LOAD_DEFAULT --> G_SYNTAX
    LOAD_DEFAULT --> G_AUTOFLUSH
    LOAD_DEFAULT --> G_AUTOUNPAUSE
    LOAD_DEFAULT --> G_ADDRCONV
    
    SYNTAX --> G_SYNTAX
    AUTOFLUSH --> G_AUTOFLUSH
    AUTOUNPAUSE --> G_AUTOUNPAUSE
    ADDRCONV --> G_ADDRCONV
```

**Sources:** [hyperdbg/libhyperdbg/code/debugger/commands/debugging-commands/settings.cpp:1-638]()

### Configuration File Format

The configuration file uses standard INI format with a `[DEFAULT]` section. Settings are stored as key-value pairs:

```ini
[DEFAULT]
AsmSyntax = intel
AutoUnpause = on
AutoFlush = off
AddrConv = on
```

### Supported Configuration Options

| Setting Name | Type | Values | Purpose |
|-------------|------|--------|---------|
| **AsmSyntax** | string | `intel`, `att`, `masm` | Disassembly syntax for `u` and `!u` commands |
| **AutoUnpause** | boolean | `on`, `off` | Automatically unpause debuggee after handling events |
| **AutoFlush** | boolean | `on`, `off` | Automatically flush event buffers |
| **AddrConv** | boolean | `on`, `off` | Enable address-to-symbol conversion in output |

**Sources:** [hyperdbg/libhyperdbg/code/debugger/commands/debugging-commands/settings.cpp:172-263]()

### Configuration Lifecycle

**On Debugger Startup:**
1. `CommandSettingsLoadDefaultValuesFromConfigFile()` is called [hyperdbg/libhyperdbg/code/debugger/commands/debugging-commands/settings.cpp:161-264]()
2. The function calls `GetConfigFilePath()` to locate the INI file
3. If the file exists, settings are parsed using the `inipp::Ini` parser
4. Global variables (`g_DisassemblerSyntax`, `g_AutoUnpause`, etc.) are initialized

**When User Modifies Settings:**
1. User executes `settings <option> <value>` command
2. `CommandSettings()` dispatches to the appropriate handler [hyperdbg/libhyperdbg/code/debugger/commands/debugging-commands/settings.cpp:553-637]()
3. Handler updates the global variable
4. `CommandSettingsSetValueFromConfigFile()` persists the change to the INI file [hyperdbg/libhyperdbg/code/debugger/commands/debugging-commands/settings.cpp:115-153]()

---

## Build Configurations

The solution supports two build configurations across a single platform:

| Configuration | Platform | Purpose |
|--------------|----------|---------|
| **debug** | x64 | Development builds with debug symbols and assertions enabled |
| **release** | x64 | Optimized production builds |

All projects are configured to build for x64 architecture. The solution file defines explicit build configurations for each project [hyperdbg/hyperdbg.sln:240-296]().

### Output Artifacts

Build artifacts are generated in the following structure:
- User-mode executables: `hyperdbg-cli.exe`
- User-mode libraries: `libhyperdbg.dll`, `script-engine.lib`, `symbol-parser.lib`, `kdserial.lib`, `pdbex.lib`
- Kernel drivers: `hyperkd.sys`, `hyperlog.sys`, `hypertrace.sys`, `hyperevade.sys`
- Hypervisor component: `hyperhv.dll` (linked into kernel drivers)

---

## Code Metrics and Statistics

HyperDbg includes a utility script for analyzing codebase size and composition. The [utils/counter.py:1-39]() script traverses the repository and counts lines of code across multiple file types.

**Supported File Types:**
- C/C++ source and headers: `.c`, `.h`, `.cpp`
- Assembly: `.asm`
- Scripts: `.py`, `.sh`, `.bat`
- Hardware description: `.v`, `.sv`, `.vhd`, `.scala`
- Documentation: `.md`, `.txt`
- Configuration: `.config`, `.tcl`, `.xdc`

The script excludes external dependencies (`dependencies/zydis`, `dependencies/ia32-doc`) and build outputs (`build/bin`) from the count [utils/counter.py:11]().

**Usage:**
```bash
python utils/counter.py
```

**Sources:** [utils/counter.py:1-39]()

---

## Project File Organization

The solution file organizes projects using virtual folders for improved navigation:

**Figure 3: Solution Folder Structure**

```mermaid
graph TB
    ROOT["hyperdbg.sln"]
    
    subgraph "Virtual Folders"
        INCLUDE["include/"]
        SDK_FOLDER["SDK/"]
        EXAMPLES["examples/"]
        COMPONENTS["components/"]
        PLATFORM["platform/"]
        IMPORTS["imports/"]
        MODULES["modules/"]
        MACROS["macros/"]
        SCRIPT_EVAL["script-eval/"]
        EXTERNAL["External libraries"]
    end
    
    subgraph "SDK Headers"
        SDK_MAIN["HyperDbgSdk.h"]
        SDK_HEADERS["Headers/<br/>BasicTypes.h<br/>DataTypes.h<br/>Events.h<br/>Ioctls.h<br/>etc."]
    end
    
    subgraph "Components"
        SPINLOCK["spinlock/<br/>Spinlock.c/h"]
        OPTIMIZATIONS["optimizations/<br/>AvlTree<br/>BinarySearch<br/>InsertionSort"]
    end
    
    subgraph "Platform Abstraction"
        PLATFORM_USER["user/<br/>Environment.h"]
        PLATFORM_KERNEL["kernel/<br/>Environment.h<br/>PlatformMem.c/h<br/>PlatformTypes.h"]
    end
    
    subgraph "Script Engine"
        SCRIPT_HEADER["header/<br/>ScriptEngineHeader.h"]
        SCRIPT_CODE["code/<br/>Functions.c<br/>Keywords.c<br/>Regs.c<br/>PseudoRegisters.c"]
    end
    
    ROOT --> INCLUDE
    INCLUDE --> SDK_FOLDER
    INCLUDE --> COMPONENTS
    INCLUDE --> PLATFORM
    INCLUDE --> IMPORTS
    INCLUDE --> MODULES
    INCLUDE --> MACROS
    INCLUDE --> SCRIPT_EVAL
    INCLUDE --> EXTERNAL
    
    SDK_FOLDER --> SDK_MAIN
    SDK_FOLDER --> SDK_HEADERS
    
    COMPONENTS --> SPINLOCK
    COMPONENTS --> OPTIMIZATIONS
    
    PLATFORM --> PLATFORM_USER
    PLATFORM --> PLATFORM_KERNEL
    
    SCRIPT_EVAL --> SCRIPT_HEADER
    SCRIPT_EVAL --> SCRIPT_CODE
    
    EXAMPLES --> EXAMPLES_USER["user/<br/>hyperdbg_app"]
    EXAMPLES --> EXAMPLES_KERNEL["kernel/<br/>hyperdbg_driver"]
    
    EXTERNAL --> ZYDIS["zydis/"]
    EXTERNAL --> KEYSTONE["keystone/"]
    EXTERNAL --> HYPERV["hyper-v/"]
```

**Sources:** [hyperdbg/hyperdbg.sln:20-236]()

This organization provides:
- **SDK Separation**: Public headers isolated in `SDK/` folder for external developers
- **Platform Abstraction**: User/kernel code separation for cross-environment compilation
- **Component Reusability**: Shared components (spinlocks, data structures) in dedicated folders
- **Import Management**: Centralized import definitions for user/kernel module integration
- **Script Engine Isolation**: Script evaluation code separated for maintainability

The virtual folder structure does not affect the physical file layout but improves Visual Studio solution navigation.

---

