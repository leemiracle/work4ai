<!-- source: DeepWiki mcp.deepwiki.com · repo eteran/edb-debugger · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [appveyor.yml](appveyor.yml)
- [cmake/Modules/AddWarnings.cmake](cmake/Modules/AddWarnings.cmake)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [pkg/deb/create-deb-qt5.sh](pkg/deb/create-deb-qt5.sh)
- [plugins/CMakeLists.txt](plugins/CMakeLists.txt)
- [plugins/DebuggerCore/CMakeLists.txt](plugins/DebuggerCore/CMakeLists.txt)
- [plugins/FasLoader/Fas/fas.txt](plugins/FasLoader/Fas/fas.txt)
- [plugins/ODbgRegisterView/CMakeLists.txt](plugins/ODbgRegisterView/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/main.cpp](src/main.cpp)
- [src/res/translations/.gitkeep](src/res/translations/.gitkeep)
- [src/session/SessionError.cpp](src/session/SessionError.cpp)
- [src/session/SessionError.h](src/session/SessionError.h)
- [src/session/SessionManager.cpp](src/session/SessionManager.cpp)
- [src/session/SessionManager.h](src/session/SessionManager.h)

</details>



This page provides a comprehensive guide for building, installing, and running the edb debugger. It covers the essential steps needed to get edb operational on your system, from satisfying dependencies through your first debugging session.

For detailed information about edb's internal architecture and design patterns, see [Core Architecture](#3). For platform-specific implementation details, see [Platform Support](#4).

## Prerequisites and Dependencies

Before building edb, you must install several required dependencies. The build system uses CMake and requires a C++17-compatible compiler.

### Required Dependencies

| Dependency | Version Required | Purpose |
|------------|------------------|---------|
| GCC/Clang | Supporting C++17 | Compilation |
| Qt5 | >= 5.9 | GUI framework and core utilities |
| Capstone | >= 3.0 | Disassembly engine |
| CMake | >= 3.15 | Build system |

### Optional Dependencies

| Dependency | Version Required | Purpose |
|------------|------------------|---------|
| Graphviz | >= 2.38.0 | Function call graph visualization |
| double-conversion | Any | Optimized floating-point display |

The build system automatically detects these optional dependencies and enables features accordingly. Without Graphviz, graph-based analysis features will be disabled. Without double-conversion, floating-point values display with maximum precision instead of shortest representation.

**Sources:** [CMakeLists.txt:38-57](), [README.md:35-43]()

## Repository Setup

edb uses git submodules for some dependencies. Always clone with the `--recursive` flag:

```bash
git clone --recursive https://github.com/eteran/edb-debugger.git
```

If you've already cloned without `--recursive`, initialize the submodules:

```bash
git submodule update --init --recursive
```

The build system checks for missing submodules and provides clear error messages if they're not present.

### Submodule Dependencies

```mermaid
graph TB
    EDB["edb-debugger Repository"]
    QHEX["src/qhexview Submodule"]
    GDTOA["lib/gdtoa-desktop Submodule"]
    
    EDB --> QHEX
    EDB --> GDTOA
    
    QHEX --> HEXVIEW["Hex Editor Widget"]
    GDTOA --> FLOAT["Floating Point Conversion"]
```

**Sources:** [CMakeLists.txt:6-8](), [.gitmodules:1-6](), [README.md:23-30]()

## Build System Architecture

edb uses CMake with a hierarchical build structure. The main `CMakeLists.txt` configures platform detection, dependency finding, and global settings, then delegates to subdirectories.

### CMake Build Flow

```mermaid
graph TD
    ROOT["CMakeLists.txt"]
    SRC["src/CMakeLists.txt"]
    PLUGINS["plugins/CMakeLists.txt"]
    LIB["lib/CMakeLists.txt"]
    
    ROOT --> SRC
    ROOT --> PLUGINS  
    ROOT --> LIB
    
    SRC --> EDB_EXE["edb executable"]
    PLUGINS --> DEBUGGER_CORE["DebuggerCore plugin"]
    PLUGINS --> OTHER_PLUGINS["Analysis plugins"]
    LIB --> LIBELF["libELF"]
    LIB --> LIBPE["libPE"]
    
    DEBUGGER_CORE --> LINUX_IMPL["Linux ptrace implementation"]
    DEBUGGER_CORE --> WIN_IMPL["Windows Debug API implementation"]
    DEBUGGER_CORE --> BSD_IMPL["BSD implementations"]
```

The build system automatically configures architecture-specific code and platform-specific implementations based on the target system.

**Sources:** [CMakeLists.txt:103-105](), [src/CMakeLists.txt:244](), [plugins/CMakeLists.txt:5-24]()

## Building from Source

### Basic Build (Development)

For development or running from the build directory:

```bash
mkdir build
cd build
cmake ..
make
./edb
```

This creates a build that can run directly from the build directory without installation.

### Installation Build

For system-wide installation:

```bash
mkdir build
cd build
cmake -DCMAKE_INSTALL_PREFIX=/usr/local ..
make
sudo make install
edb
```

### Platform-Specific Configuration

The build system automatically detects your platform and architecture, configuring appropriate preprocessor definitions:

| Platform | Definitions | Include Paths |
|----------|-------------|---------------|
| Linux | Target-specific macros | `include/os/unix/linux` |
| Windows | Target-specific macros | `include/os/win32` |
| FreeBSD | Target-specific macros | `include/os/unix` |

| Architecture | Definitions | Include Paths |
|--------------|-------------|---------------|
| x86 | `EDB_X86`, `EDB_IS_32_BIT=true` | `include/arch/x86-generic` |
| x86-64 | `EDB_X86_64`, `EDB_IS_64_BIT=true` | `include/arch/x86-generic` |
| ARM32 | `EDB_ARM32`, `EDB_IS_32_BIT=true` | `include/arch/arm-generic` |
| ARM64 | `EDB_ARM64`, `EDB_IS_64_BIT=true` | `include/arch/arm-generic` |

**Sources:** [CMakeLists.txt:63-92](), [README.md:52-73]()

## Plugin System Initialization

edb's functionality is built around a plugin architecture. Understanding the plugin loading process is essential for troubleshooting startup issues.

### Plugin Loading Sequence

```mermaid
sequenceDiagram
    participant MAIN as "main()"
    participant LOADER as "load_plugins()"
    participant CORE as "DebuggerCore"
    participant PLUGINS as "Other Plugins"
    participant DEBUGGER as "Debugger Class"
    
    MAIN->>LOADER: "load_plugins(config.plugin_path)"
    LOADER->>CORE: "Load DebuggerCore plugin"
    CORE->>LOADER: "Register as IDebugger"
    LOADER->>PLUGINS: "Load additional plugins"
    PLUGINS->>LOADER: "Register as IPlugin"
    MAIN->>DEBUGGER: "Create main window"
    DEBUGGER->>CORE: "Initialize debugging backend"
```

The `load_plugins()` function in `main.cpp` searches for shared libraries in the plugin directory and attempts to load them. The DebuggerCore plugin must load successfully for edb to function.

### Plugin Directory Resolution

The plugin loading follows this search order:
1. Path specified in configuration (`edb::v1::config().plugin_path`)
2. Directory relative to executable (`plugins/` in build directory)
3. System installation path (`/usr/local/lib/edb` by default)

**Sources:** [src/main.cpp:113-147](), [src/main.cpp:322-323](), [CMakeLists.txt:278-283]()

## First Run and Configuration

### Command Line Options

edb supports several command line options for different debugging scenarios:

```bash
# Attach to running process
edb --attach <pid>

# Launch program for debugging  
edb --run <program> [args...]

# Redirect program I/O
edb --stdin <file> --stdout <file> --run <program>

# Version information
edb --version
edb --dump-version
```

### Initial Plugin Configuration

On first run, if the DebuggerCore plugin cannot be loaded, edb displays a configuration dialog. This typically happens when:
- Plugin path is incorrectly configured
- Required dependencies are missing
- Architecture mismatch between edb and plugins

The configuration dialog (`edb::v1::dialog_options()`) allows you to specify the correct plugin directory path.

### Session Management

edb automatically creates session files for each debugged program, storing:
- Breakpoints and comments
- Plugin-specific state
- UI layout preferences

Session files use JSON format and are stored alongside the debugged executable with a `.edb` extension.

**Sources:** [src/main.cpp:63-89](), [src/main.cpp:169-185](), [src/session/SessionManager.cpp:117-150]()

## Basic Debugging Workflow

### Starting a Debugging Session

1. **Launch edb**: Run `edb` from command line or desktop
2. **Load target**: Use File → Open or `--run` parameter
3. **Set breakpoints**: Click in disassembly view margin
4. **Start execution**: Press F9 or use Debug menu
5. **Examine state**: Use register and memory views

### Essential UI Components

| Component | Purpose | Plugin |
|-----------|---------|--------|
| Disassembly View | Main code view and control | Core UI |
| Register View | CPU register display/editing | ODbgRegisterView |
| Memory View | Raw memory examination | Core UI |
| Stack View | Call stack and local variables | Core UI |

### Plugin Integration

The main debugger window (`Debugger` class) integrates with plugins through the `edb::v1` API. Essential plugins include:

- **DebuggerCore**: Platform-specific debugging backend
- **ODbgRegisterView**: Register display and editing
- **Analyzer**: Code analysis and function detection
- **References**: Cross-reference analysis

**Sources:** [src/main.cpp:156-194](), [src/Debugger.h](), [plugins/ODbgRegisterView/Plugin.h]()

## Troubleshooting

### Common Build Issues

**Missing submodules**: Ensure `git submodule update --init --recursive` was run
**Qt version**: Verify Qt5 >= 5.9 is installed and in PATH
**Capstone**: Install development packages (`libcapstone-dev` on Ubuntu/Debian)

### Runtime Issues

**Plugin loading failures**: Check plugin path in configuration
**Permission denied**: Ensure ptrace permissions on Linux (`echo 0 | sudo tee /proc/sys/kernel/yama/ptrace_scope`)
**Architecture mismatch**: Verify edb and target have compatible architectures

### Platform-Specific Notes

**Linux**: Requires ptrace permissions for debugging
**Windows**: Requires Debug API access rights
**macOS**: May require additional security permissions

The build system includes platform detection that configures appropriate backends automatically.

**Sources:** [CMakeLists.txt:23-25](), [README.md:45-50](), [src/main.cpp:169-185]()

---

