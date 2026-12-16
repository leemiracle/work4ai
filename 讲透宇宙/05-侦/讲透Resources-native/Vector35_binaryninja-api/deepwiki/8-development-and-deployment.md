<!-- source: DeepWiki mcp.deepwiki.com · repo Vector35/binaryninja-api · page 8 Development and Deployment · fetched 2026-11-16 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [arch/msp430/Cargo.lock](arch/msp430/Cargo.lock)
- [arch/riscv/Cargo.lock](arch/riscv/Cargo.lock)
- [docs/dev/batch.md](docs/dev/batch.md)
- [docs/dev/concepts.md](docs/dev/concepts.md)
- [docs/dev/cookbook.md](docs/dev/cookbook.md)
- [docs/dev/workflows.md](docs/dev/workflows.md)
- [docs/docs.css](docs/docs.css)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/guide/binexport.md](docs/guide/binexport.md)
- [docs/guide/index.md](docs/guide/index.md)
- [docs/guide/plugins.md](docs/guide/plugins.md)
- [docs/guide/settings.md](docs/guide/settings.md)
- [docs/guide/troubleshooting.md](docs/guide/troubleshooting.md)
- [docs/img/binexport-bdviewer.png](docs/img/binexport-bdviewer.png)
- [docs/img/binexport-success.png](docs/img/binexport-success.png)
- [docs/index.md](docs/index.md)
- [exceptions.cpp](exceptions.cpp)
- [mkdocs.yml](mkdocs.yml)
- [python/log.py](python/log.py)
- [python/scriptingprovider.py](python/scriptingprovider.py)
- [rust/CMakeLists.txt](rust/CMakeLists.txt)
- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/README.md](rust/README.md)
- [rust/binaryninjacore-sys/Cargo.toml](rust/binaryninjacore-sys/Cargo.toml)
- [rust/binaryninjacore-sys/build.rs](rust/binaryninjacore-sys/build.rs)
- [rust/examples/simple.rs](rust/examples/simple.rs)
- [rust/plugin_examples/README.md](rust/plugin_examples/README.md)

</details>



This page covers practical topics for developers building on Binary Ninja, including installation paths, build system configuration, headless automation, and deployment strategies. For information about writing plugins, see [Plugin and Extension System](#6). For API-specific programming patterns, see [Language API Reference](#7).

## Installation and Directory Structure

Binary Ninja maintains a clear separation between the application installation directory (binary path) and user-specific content (user folder). Understanding this structure is essential for plugin development and deployment.

### Installation Locations

Binary Ninja installs to platform-specific default locations:

| Platform | Default Installation Path |
|----------|---------------------------|
| macOS | `/Applications/Binary Ninja.app` |
| Windows (Global) | `C:\Program Files\Vector35\BinaryNinja` |
| Windows (User) | `%LOCALAPPDATA%\Vector35\BinaryNinja` |
| Linux | User-specified location (no standard) |

The installation directory contains the core binaries including:
- `binaryninjacore.so/dll/dylib` - Core analysis engine
- `binaryninja` executable - Main application binary
- Bundled plugins and architectures
- Documentation and examples

**Important**: Never place user content in the installation directory. The auto-update process will remove any files in these locations [docs/guide/index.md:21-23]().

Sources: [docs/getting-started.md:7-22](), [docs/guide/index.md:9-23]()

### User Folder Structure

The user folder stores all user-specific configuration, plugins, and data. The default location can be overridden using the `BN_USER_DIRECTORY` environment variable [docs/guide/index.md:26-27]().

```mermaid
graph TB
    UserFolder["User Folder<br/>~/.binaryninja (Linux)<br/>~/Library/Application Support/Binary Ninja (macOS)<br/>%APPDATA%\Binary Ninja (Windows)"]
    
    UserFolder --> lastrun["lastrun<br/>Path to last Binary Ninja installation"]
    UserFolder --> license["license.dat<br/>License file"]
    UserFolder --> settings["settings.json<br/>User settings"]
    UserFolder --> keybindings["keybindings.json<br/>Custom key bindings"]
    UserFolder --> startup["startup.py<br/>Console startup script"]
    
    UserFolder --> plugins["plugins/<br/>User-installed plugins"]
    UserFolder --> repositories["repositories/<br/>Plugin Manager plugins"]
    UserFolder --> signatures["signatures/<br/>User signatures"]
    UserFolder --> symbols["symbols/<br/>Downloaded PDBs"]
    UserFolder --> typelib["typelib/<br/>Type libraries"]
    UserFolder --> themes["themes/<br/>Custom themes"]
    UserFolder --> python["pythonVER/<br/>pip dependencies"]
    
    plugins --> plugin1["my_plugin.py<br/>or"]
    plugins --> plugin2["my_plugin/<br/>__init__.py"]
```

**Key Files and Directories:**

- `lastrun` - A text file containing the directory of the last Binary Ninja binary path, useful for plugins to resolve installation locations [docs/guide/index.md:33-35]().
- `license.dat` - License file [docs/guide/index.md:36]().
- `plugins/` - Folder containing all manually installed user plugins [docs/guide/index.md:37]().
- `repositories/` - Folder containing files managed by the `RepositoryManager` [docs/guide/index.md:38-39]().
- `pythonVER/` - Organizes pip dependencies by version (e.g., `python311`) [docs/guide/index.md:46-47]().
- `settings.json` - User settings file [docs/guide/index.md:40]().

Sources: [docs/guide/index.md:24-53](), [CMakeLists.txt:37-44](), [python/scriptingprovider.py:52]()

## Build System

Binary Ninja supports CMake-based C++ plugin development and Cargo-based Rust plugin development. Both systems must link against `binaryninjacore` to access the analysis engine.

### CMake Configuration for C++ Plugins

The API repository provides CMake modules to locate and link against Binary Ninja's core library.

```mermaid
graph LR
    subgraph "Plugin CMakeLists.txt"
        ProjectDef["project(my_plugin)"]
        FindCore["find_package(BinaryNinjaCore)"]
        CreateLib["add_library(my_plugin SHARED)"]
        LinkAPI["target_link_libraries(my_plugin binaryninjaapi)"]
    end
    
    subgraph "binaryninja-api"
        APILib["binaryninjaapi<br/>(static library)"]
        FindScript["cmake/FindBinaryNinjaCore.cmake"]
    end
    
    subgraph "Binary Ninja Installation"
        CoreLib["binaryninjacore.so/dll/dylib"]
        CoreHeader["binaryninjacore.h"]
    end
    
    ProjectDef --> FindCore
    FindCore --> FindScript
    FindScript --> CoreLib
    FindScript --> CoreHeader
    
    CreateLib --> LinkAPI
    LinkAPI --> APILib
    APILib --> CoreLib
```

**Basic Plugin CMakeLists.txt:**

```cmake
cmake_minimum_required(VERSION 3.15 FATAL_ERROR)
project(my_plugin CXX)

# Locate Binary Ninja Core
find_package(BinaryNinjaCore REQUIRED)

# Create plugin library
add_library(my_plugin SHARED plugin.cpp)

# Link against API (which transitively links binaryninjacore)
target_link_libraries(my_plugin binaryninjaapi)

# Set C++20 and PIC
set_target_properties(my_plugin PROPERTIES
    CXX_STANDARD 20
    POSITION_INDEPENDENT_CODE ON)

# Optional: Install to user plugins directory
bn_install_plugin(my_plugin)
```

The `bn_install_plugin()` function automatically installs the plugin to the user plugins directory on `cmake --install` [CMakeLists.txt:114-135]().

Sources: [CMakeLists.txt:1-154](), [docs/guide/plugins.md:1-3]()

### Cargo Configuration for Rust Plugins

Rust plugins use the `binaryninja` crate and configure their build system to link `binaryninjacore`.

```mermaid
graph LR
    subgraph "Plugin Cargo.toml"
        PluginDep["[dependencies]<br/>binaryninja"]
        PluginBuildDep["[build-dependencies]<br/>binaryninjacore-sys"]
        PluginLib["[lib]<br/>crate-type = ['cdylib']"]
    end
    
    subgraph "build.rs"
        GetPath["DEP_BINARYNINJACORE_PATH"]
        LinkLib["rustc-link-lib=dylib=binaryninjacore"]
        LinkSearch["rustc-link-search=path"]
        RPath["rustc-link-arg=-Wl,-rpath"]
    end
    
    subgraph "binaryninjacore-sys"
        Bindgen["bindgen<br/>binaryninjacore.h"]
        FindCore["Locate binaryninjacore<br/>via lastrun or env"]
        StubGen["generate_stubs.py<br/>(if BN not found)"]
    end
    
    PluginBuildDep --> GetPath
    GetPath --> LinkLib
    GetPath --> LinkSearch
    GetPath --> RPath
    
    FindCore --> Bindgen
    FindCore --> StubGen
```

**Minimal Rust Plugin Configuration:**

`Cargo.toml`:
```toml
[package]
name = "my_plugin"
version = "0.1.0"
edition = "2021"

[lib]
crate-type = ["cdylib"]

[dependencies]
binaryninja = { path = "path/to/binaryninja-api/rust" }
```

The `binaryninjacore-sys` crate handles locating the `binaryninjacore` library via the `lastrun` file or `BINARYNINJADIR` environment variable [rust/binaryninjacore-sys/build.rs:69-74]().

Sources: [rust/README.md:44-91](), [rust/Cargo.toml:1-38](), [rust/binaryninjacore-sys/build.rs:1-137]()

### Stub Generation for Development

When Binary Ninja is not installed, the API can generate stub implementations to satisfy the linker during development. This is controlled by the `BN_ALLOW_STUBS` CMake option [CMakeLists.txt:7]().

```mermaid
graph TB
    Header["binaryninjacore.h<br/>Function declarations"]
    
    subgraph "Stub Generation"
        ParseScript["generate_stubs.py<br/>Parse header"]
        GenStubs["stubs.cpp<br/>Generated stub functions"]
        CompileStubs["binaryninjacore_stubs<br/>Shared library"]
    end
    
    subgraph "Plugin Build"
        PluginCode["plugin.cpp/lib.rs"]
        LinkStubs["Link against stubs"]
        PluginLib["plugin.so/dll/dylib"]
    end
    
    Header --> ParseScript
    ParseScript --> GenStubs
    GenStubs --> CompileStubs
    
    PluginCode --> LinkStubs
    CompileStubs --> LinkStubs
    LinkStubs --> PluginLib
```

Stubs allow compilation without a full installation, but the resulting plugin will crash if executed without the real `binaryninjacore` library [CMakeLists.txt:52-60]().

Sources: [CMakeLists.txt:52-60](), [rust/Cargo.toml:16-18]()

## Headless Operation

Headless mode allows Binary Ninja to be used as a library for automation and batch processing. This requires a Commercial or Ultimate license [docs/dev/batch.md:3-4]().

### Session Management

The `binaryninja.load()` function is the primary entry point for headless analysis [docs/dev/batch.md:35-37]().

**Python Headless Example:**

```python
import binaryninja

# Load binary (analysis runs automatically)
with binaryninja.load("/bin/ls") as bv:
    print(f"Opening {bv.file.filename} which has {len(bv.functions)} functions")
```

If not using the `with` context manager, you **MUST** close the BinaryView manually via `bv.file.close()` to avoid memory leaks [docs/dev/batch.md:46-50]().

Sources: [docs/dev/batch.md:1-50](), [python/scriptingprovider.py:136-163]()

### Controlling Analysis

For fast scanning, automatic analysis can be deferred using the `update_analysis` parameter [docs/dev/batch.md:63-65]().

```python
# Load without full analysis for speed
with binaryninja.load(bin_path, update_analysis=False) as bv:
    print(f"Quickly parsed {bv.file.filename}")
```

To pause analysis and perform targeted operations, use `analysis.initialAnalysisHold` [docs/dev/batch.md:94-103]().

Sources: [docs/dev/batch.md:61-103]()

### In-Memory License

For environments where a license file cannot be stored on disk (e.g., Docker), the `core_set_license` API can be used to provide the license content as a string [docs/dev/batch.md:131-135]().

Sources: [docs/dev/batch.md:125-135]()

## Settings and Configuration

Binary Ninja's settings system supports hierarchical scopes (User, Project, Resource) [docs/guide/settings.md:9-16]().

### Settings Scopes

```mermaid
graph TB
    subgraph "Settings Hierarchy"
        Default["Default Settings<br/>Built-in"]
        User["User Settings<br/>settings.json"]
        Project["Project Settings<br/>.binaryninja/settings.json"]
        Resource["Resource Settings<br/>Stored in .bndb"]
    end
    
    subgraph "Resolution Order"
        Query["Setting Query"]
        CheckResource["Check Resource scope"]
        CheckProject["Check Project scope"]
        CheckUser["Check User scope"]
        UseDefault["Use Default"]
        Result["Return value"]
    end
    
    Default --> User
    User --> Project
    Project --> Resource
    
    Query --> CheckResource
    CheckResource -->|Not found| CheckProject
    CheckProject -->|Not found| CheckUser
    CheckUser -->|Not found| UseDefault
```

**Scope Descriptions:**
- **User Settings**: Global overrides stored in the user folder [docs/guide/settings.md:13]().
- **Project Settings**: Apply to files within a specific project folder [docs/guide/settings.md:14]().
- **Resource Settings**: Persist within a `.bndb` for a specific BinaryView or Function [docs/guide/settings.md:15]().

Sources: [docs/guide/settings.md:9-19](), [python/scriptingprovider.py:54-55]()

### Programmatic Settings Access

Settings are identified by unique identifier strings and can be accessed via the `Settings` class [docs/guide/settings.md:30-31]().

```python
from binaryninja.settings import Settings

# Read a setting
val = Settings().get_bool("analysis.autoNameVariables")

# Set a resource-scoped setting
Settings().set_bool("analysis.linearSweep.autorun", False, view=bv)
```

Sources: [docs/guide/settings.md:30-41](), [python/scriptingprovider.py:47]()

## Architecture Plugin Development

Architecture plugins implement the `Architecture` class interface to support new instruction sets [8.5].

### Core Architecture Interface

The architecture plugin must provide disassembly and lifting to LLIL [docs/dev/workflows.md:58]().

```mermaid
graph LR
    subgraph "Architecture Class"
        GetInstr["get_instruction_info()"]
        GetText["get_instruction_text()"]
        GetLLIL["get_instruction_low_level_il()"]
    end
    
    subgraph "Analysis Engine"
        Core["Binary Ninja Core"]
        LLIL["Low Level IL"]
    end
    
    GetInstr --> Core
    GetText --> Core
    GetLLIL --> LLIL
```

Sources: [docs/dev/workflows.md:21-23](), [docs/dev/concepts.md:45-46]()

---

