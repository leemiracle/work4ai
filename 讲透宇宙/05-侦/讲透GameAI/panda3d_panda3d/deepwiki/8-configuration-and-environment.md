<!-- source: DeepWiki mcp.deepwiki.com · repo panda3d/panda3d · page 8 Configuration and Environment · fetched 2026-11-12 -->

# Configuration and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- cmake/macros/BuildMetalib.cmake
- cmake/macros/Interrogate.cmake
- cmake/macros/PackageConfig.cmake
- cmake/macros/Python.cmake
- cmake/templates/win32_python/__init__.py
- direct/CMakeLists.txt
- direct/src/directbase/CMakeLists.txt
- dtool/CMakeLists.txt
- dtool/CompilerFlags.cmake
- dtool/Config.cmake
- dtool/LocalSetup.cmake
- dtool/Package.cmake
- dtool/dtool_config.h.in
- dtool/metalibs/dtool/CMakeLists.txt
- dtool/src/dconfig/CMakeLists.txt
- dtool/src/dtoolbase/CMakeLists.txt
- dtool/src/dtoolutil/CMakeLists.txt
- dtool/src/interrogatedb/CMakeLists.txt
- dtool/src/prc/CMakeLists.txt
- panda/CMakeLists.txt
- panda/src/audio/CMakeLists.txt
- panda/src/display/CMakeLists.txt
- panda/src/downloader/CMakeLists.txt
- panda/src/express/CMakeLists.txt
- panda/src/grutil/CMakeLists.txt
- panda/src/movies/CMakeLists.txt
- panda/src/ode/CMakeLists.txt
- panda/src/pandabase/CMakeLists.txt
- panda/src/pgraph/CMakeLists.txt
- panda/src/pipeline/CMakeLists.txt
- panda/src/pnmimage/CMakeLists.txt
- panda/src/putil/CMakeLists.txt

</details>



This document describes Panda3D's configuration and environment setup mechanisms. It covers the **PRC (Panda Runtime Configuration) system** for runtime configuration, **build-time configuration** through CMake, and key **environment variables** that control Panda3D's behavior. For detailed information about runtime configuration files and variables, see [Runtime Configuration](#8.1). For the Virtual File System that enables loading assets from archives, see [Virtual File System](#8.2).

## Configuration System Architecture

Panda3D employs a multi-layered configuration approach: build-time configuration compiled into the engine, runtime configuration through PRC files, and environment variables that override both.

```mermaid
graph TB
    subgraph "Build Time"
        CMake["CMake Configuration<br/>dtool/Config.cmake"]
        dtool_config["dtool_config.h<br/>Generated header"]
        prc_params["prc_parameters.h<br/>Generated header"]
    end
    
    subgraph "Environment"
        EnvVars["Environment Variables<br/>PANDA_PRC_DIR<br/>PANDA_PRC_PATH<br/>PATH"]
    end
    
    subgraph "Runtime - PRC System"
        ConfigPageManager["ConfigPageManager<br/>Manages config pages"]
        ConfigPage["ConfigPage<br/>*.prc files"]
        ConfigVariableManager["ConfigVariableManager<br/>Variable registry"]
        ConfigVariable["ConfigVariable<br/>ConfigVariableBool<br/>ConfigVariableInt<br/>ConfigVariableString"]
    end
    
    subgraph "Application"
        App["Application Code<br/>ShowBase, etc."]
        ConfigAccess["Config Access:<br/>config.GetBool()<br/>ConfigVariableInt()"]
    end
    
    CMake -->|generates| dtool_config
    CMake -->|generates| prc_params
    dtool_config -->|compiled into| ConfigVariable
    prc_params -->|defines defaults| ConfigPageManager
    
    EnvVars -->|read at startup| ConfigPageManager
    ConfigPageManager -->|loads| ConfigPage
    ConfigPage -->|declares values| ConfigVariableManager
    ConfigVariableManager -->|provides| ConfigVariable
    
    App -->|uses| ConfigAccess
    ConfigAccess -->|queries| ConfigVariable
```

**Sources:** [dtool/Config.cmake:70-214](), [dtool/src/prc/configPageManager.h](), [dtool/src/prc/configVariable.h]()

## PRC Configuration Discovery

The PRC system searches for configuration files at startup using a hierarchical search strategy controlled by environment variables and compiled-in defaults.

```mermaid
graph LR
    subgraph "Search Order"
        Step1["1. Check PANDA_PRC_DIR"]
        Step2["2. Check PANDA_PRC_PATH"]
        Step3["3. Check DEFAULT_PRC_DIR"]
    end
    
    subgraph "File Patterns"
        Pattern1["*.prc"]
        Pattern2["*.prc.pe<br/>encrypted"]
    end
    
    subgraph "Special Paths"
        AutoEtc["&lt;auto&gt;etc<br/>Search upward from<br/>libpandaexpress location"]
    end
    
    Step1 --> Pattern1
    Step2 --> Pattern1
    Step3 --> Pattern1
    Step1 --> Pattern2
    Step2 --> Pattern2
    Step3 --> Pattern2
    
    Step3 --> AutoEtc
    
    Pattern1 --> ConfigPageManager
    Pattern2 --> ConfigPageManager
    AutoEtc --> ConfigPageManager
    
    ConfigPageManager["ConfigPageManager<br/>loads all found files"]
```

**Sources:** [dtool/Config.cmake:70-150](), [dtool/src/prc/configPageManager.cxx]()

### PRC Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `PANDA_PRC_DIR` | Single directory to search for PRC files | - |
| `PANDA_PRC_PATH` | Multiple directories separated by `DEFAULT_PATHSEP` | - |
| `PANDA_PRC_XARGS` | Arguments for executable PRC files (if enabled) | - |

The search path separator is platform-dependent:
- **Windows:** `;` (semicolon)
- **Unix/Linux/macOS:** `:` (colon)

**Sources:** [dtool/Config.cmake:106-114](), [dtool/Config.cmake:63-67]()

### Default PRC Search Path

When no environment variables are set, Panda3D searches in `DEFAULT_PRC_DIR`:

```
Unix:    <auto>etc/panda3d
Windows: <auto>etc
```

The `<auto>` prefix triggers an automatic search starting from the directory containing the `libpandaexpress` shared library, looking upward for any directory named `etc` (or `etc/panda3d` on Unix).

**Sources:** [dtool/Config.cmake:87-95]()

## ConfigVariable Classes

The PRC system provides strongly-typed configuration variable classes that applications use to read configuration values.

```mermaid
graph TB
    ConfigVariableBase["ConfigVariableBase<br/>Base class for all config vars"]
    ConfigVariable["ConfigVariable<br/>Generic string variable"]
    
    ConfigVariableBool["ConfigVariableBool<br/>Boolean values"]
    ConfigVariableInt["ConfigVariableInt<br/>Integer values"]
    ConfigVariableInt64["ConfigVariableInt64<br/>64-bit integers"]
    ConfigVariableDouble["ConfigVariableDouble<br/>Floating-point values"]
    ConfigVariableString["ConfigVariableString<br/>String values"]
    ConfigVariableFilename["ConfigVariableFilename<br/>File paths"]
    ConfigVariableEnum["ConfigVariableEnum<br/>Enum values"]
    ConfigVariableList["ConfigVariableList<br/>Multiple values"]
    ConfigVariableSearchPath["ConfigVariableSearchPath<br/>Path lists"]
    
    ConfigVariableBase --> ConfigVariable
    ConfigVariableBase --> ConfigVariableBool
    ConfigVariableBase --> ConfigVariableInt
    ConfigVariableBase --> ConfigVariableInt64
    ConfigVariableBase --> ConfigVariableDouble
    ConfigVariableBase --> ConfigVariableString
    ConfigVariableBase --> ConfigVariableFilename
    ConfigVariableBase --> ConfigVariableEnum
    ConfigVariableBase --> ConfigVariableList
    ConfigVariableBase --> ConfigVariableSearchPath
    
    ConfigVariableCore["ConfigVariableCore<br/>Manages variable state"]
    ConfigVariableManager["ConfigVariableManager<br/>Global registry"]
    
    ConfigVariable -.->|uses| ConfigVariableCore
    ConfigVariableCore -.->|registered in| ConfigVariableManager
```

**Sources:** [dtool/src/prc/configVariableBase.h](), [dtool/src/prc/configVariableBool.h](), [dtool/src/prc/configVariableInt.h](), [dtool/src/prc/configVariableManager.h]()

### Usage Pattern

```cpp
// Declaration (typically in a .h file or at file scope)
static ConfigVariableInt max_texture_dimension
  ("max-texture-dimension", 2048, 
   PRC_DESC("Maximum texture dimension supported"));

// Usage
int max_dim = max_texture_dimension.get_value();
```

**Sources:** [dtool/src/prc/configVariableInt.h]()

## Build-time Configuration

CMake generates configuration headers that define compile-time constants and feature flags based on available dependencies and user options.

### Configuration Flow

```mermaid
graph LR
    subgraph "CMake Input"
        ConfigCmake["dtool/Config.cmake<br/>Configuration options"]
        PackageCmake["dtool/Package.cmake<br/>Third-party discovery"]
        LocalSetup["dtool/LocalSetup.cmake<br/>System detection"]
    end
    
    subgraph "Generated Headers"
        dtool_config["dtool_config.h<br/>HAVE_* defines"]
        prc_params["prc_parameters.h<br/>PRC settings"]
        pandaVersion["pandaVersion.h<br/>Version info"]
    end
    
    subgraph "Configuration Categories"
        Features["Feature Flags<br/>HAVE_PYTHON<br/>HAVE_OPENGL<br/>HAVE_AUDIO"]
        PRC["PRC Settings<br/>DEFAULT_PRC_DIR<br/>PRC_PATTERNS"]
        Debug["Debug Options<br/>DO_PSTATS<br/>DO_MEMORY_USAGE<br/>NOTIFY_DEBUG"]
        Threading["Threading<br/>HAVE_THREADS<br/>SIMPLE_THREADS"]
    end
    
    ConfigCmake --> dtool_config
    ConfigCmake --> prc_params
    PackageCmake --> dtool_config
    LocalSetup --> dtool_config
    
    dtool_config --> Features
    dtool_config --> Debug
    dtool_config --> Threading
    prc_params --> PRC
```

**Sources:** [dtool/Config.cmake:1-686](), [dtool/LocalSetup.cmake:1-237](), [dtool/dtool_config.h.in:1-255]()

### Key Configuration Options

#### Debug and Profiling Options

| CMake Option | Macro | Purpose |
|--------------|-------|---------|
| `DO_MEMORY_USAGE` | `DO_MEMORY_USAGE` | Track memory usage and leaks |
| `DO_COLLISION_RECORDING` | `DO_COLLISION_RECORDING` | Enable collision debugging |
| `DO_PSTATS` | `DO_PSTATS` | Enable PStats profiling |
| `DO_DCAST` | `DO_DCAST` | Safe typecast checking |
| `NOTIFY_DEBUG` | `NOTIFY_DEBUG` | Keep debug/spam messages |

**Sources:** [dtool/Config.cmake:323-356]()

#### Threading Configuration

| CMake Option | Macro | Purpose |
|--------------|-------|---------|
| `HAVE_THREADS` | `HAVE_THREADS` | Enable threading support |
| `SIMPLE_THREADS` | `SIMPLE_THREADS` | Use simulated threads |
| `DEBUG_THREADS` | `DEBUG_THREADS` | Enable thread debugging |
| `DO_PIPELINING` | `DO_PIPELINING` | Enable pipelined rendering |

**Sources:** [dtool/Config.cmake:625-672](), [dtool/dtool_config.h.in:88-139]()

#### Memory Allocation Options

| CMake Option | Purpose |
|--------------|---------|
| `USE_MEMORY_MIMALLOC` | Use mimalloc allocator (recommended on Windows) |
| `USE_MEMORY_DLMALLOC` | Use dlmalloc allocator |
| `USE_MEMORY_PTMALLOC2` | Use ptmalloc2 allocator |
| `USE_DELETED_CHAIN` | Fast re-use of allocated blocks |

**Sources:** [dtool/Config.cmake:361-426]()

## Python Environment Configuration

Panda3D's Python integration requires specific environment setup for module loading and installation paths.

### Python Path Configuration

```mermaid
graph TB
    subgraph "CMake Detection"
        FindPython["find_package(Python)<br/>dtool/Package.cmake"]
        PythonConfig["Python Configuration:<br/>PYTHON_EXECUTABLE<br/>PYTHON_INCLUDE_DIRS<br/>PYTHON_VERSION_STRING"]
    end
    
    subgraph "Installation Paths"
        LibDir["PYTHON_LIB_INSTALL_DIR<br/>Architecture-independent"]
        ArchDir["PYTHON_ARCH_INSTALL_DIR<br/>Architecture-dependent"]
        ExtSuffix["PYTHON_EXTENSION_SUFFIX<br/>.so / .pyd / .dylib"]
    end
    
    subgraph "Platform Detection"
        WheelPlatform["PYTHON_PLATFORM_TAG<br/>manylinux_*<br/>win-amd64<br/>macosx-*"]
    end
    
    FindPython --> PythonConfig
    PythonConfig --> LibDir
    PythonConfig --> ArchDir
    PythonConfig --> ExtSuffix
    PythonConfig --> WheelPlatform
    
    LibDir --> InstallPure["Install pure Python:<br/>direct/"]
    ArchDir --> InstallExt["Install extensions:<br/>panda3d.core"]
```

**Sources:** [dtool/Package.cmake:181-442]()

### Python Module Structure

Python extensions are built with specific naming and placement:

| Module | Type | Location | Suffix |
|--------|------|----------|--------|
| `panda3d.core` | Extension | `PYTHON_ARCH_INSTALL_DIR/panda3d/` | `PYTHON_EXTENSION_SUFFIX` |
| `panda3d.direct` | Extension | `PYTHON_ARCH_INSTALL_DIR/panda3d/` | `PYTHON_EXTENSION_SUFFIX` |
| `direct.*` | Pure Python | `PYTHON_LIB_INSTALL_DIR/direct/` | `.py` |
| `pandac.*` | Pure Python | `PYTHON_LIB_INSTALL_DIR/pandac/` | `.py` (deprecated) |

**Sources:** [dtool/Package.cmake:335-342](), [cmake/macros/Python.cmake:1-238]()

### Windows DLL Path Handling

On Windows, Python extensions need to locate dependent DLLs at runtime:

```python
# Generated in panda3d/__init__.py
def _fixup_dlls():
    # Add DLL directory for Python 3.8+
    if hasattr(os, 'add_dll_directory'):
        os.add_dll_directory(dll_path)
    else:
        # Add to PATH for older Python
        os.environ['PATH'] = dll_path + os.pathsep + os.environ['PATH']
```

**Sources:** [cmake/templates/win32_python/__init__.py:1-24](), [panda/CMakeLists.txt:113-128]()

## Platform-Specific Configuration

### Path Separators

```mermaid
graph LR
    Platform{"Platform"}
    
    Platform -->|Windows| Win["DEFAULT_PATHSEP = ;<br/>Uses semicolon"]
    Platform -->|Unix/Linux/macOS| Unix["DEFAULT_PATHSEP = :<br/>Uses colon"]
    
    Win --> Usage["Path lists:<br/>C:\path1;C:\path2"]
    Unix --> Usage2["Path lists:<br/>/path1:/path2"]
```

**Sources:** [dtool/Config.cmake:63-67]()

### Default PRC Directories

| Platform | Default Path | Meaning |
|----------|-------------|---------|
| Unix | `<auto>etc/panda3d` | Search upward for `etc/panda3d/` |
| Windows | `<auto>etc` | Search upward for `etc/` |

The `<auto>` mechanism locates the directory containing `libpandaexpress` (or `libpandaexpress.dll`) and searches parent directories for the `etc` folder.

**Sources:** [dtool/Config.cmake:82-91]()

## PRC Encryption and Security

The PRC system supports encrypted configuration files and signed PRC files for trusted configuration.

### Encrypted PRC Files

```mermaid
graph LR
    PlainPRC["*.prc<br/>Plain text"]
    EncryptedPRC["*.prc.pe<br/>Encrypted"]
    
    Key["PRC_ENCRYPTION_KEY<br/>Compile-time key"]
    
    PlainPRC --> ConfigPageManager
    EncryptedPRC --> Decrypt["Decrypt with key"]
    Key --> Decrypt
    Decrypt --> ConfigPageManager
    
    ConfigPageManager["ConfigPageManager<br/>Loads configuration"]
```

Configuration options:
- `PRC_ENCRYPTED_PATTERNS` - File patterns for encrypted files (default: `*.prc.pe`)
- `PRC_ENCRYPTION_KEY` - Encryption key compiled into the engine

**Sources:** [dtool/Config.cmake:124-136]()

### Signed PRC Files

Certain configuration variables can be restricted to signed PRC files only:

| Option | Purpose |
|--------|---------|
| `PRC_PUBLIC_KEYS_FILENAME` | Public key file for signature verification |
| `PRC_RESPECT_TRUST_LEVEL` | Enable trust level enforcement (default: ON in Release builds) |
| `PRC_DCONFIG_TRUST_LEVEL` | Trust level for legacy config variables |
| `PRC_INC_TRUST_LEVEL` | Global trust level increment |

**Sources:** [dtool/Config.cmake:161-214]()

## Configuration at Runtime

Applications access configuration through the PRC system's API:

### C++ Access

```cpp
// Using ConfigVariable classes
ConfigVariableBool show_frame_rate("show-frame-rate", false);
if (show_frame_rate) {
    // Display frame rate
}

// Direct lookup
ConfigPageManager *mgr = ConfigPageManager::get_global_ptr();
ConfigPage *page = mgr->make_explicit_page("my-config");
page->read_prc("win-size 1280 720");
```

### Python Access

```python
# Using loadPrcFile
from panda3d.core import loadPrcFile
loadPrcFile("/path/to/config.prc")

# Using loadPrcFileData
from panda3d.core import loadPrcFileData
loadPrcFileData("", "win-size 1280 720")

# Accessing variables
from panda3d.core import ConfigVariableBool
show_fps = ConfigVariableBool("show-frame-rate")
print(show_fps.get_value())
```

**Sources:** [dtool/src/prc/config_prc.h](), [panda/src/putil/load_prc_file.h]()

## Integration with Build System

The configuration system integrates with CMake's package discovery:

```mermaid
graph TB
    subgraph "Package Discovery"
        FindPackage["find_package()<br/>dtool/Package.cmake"]
        ThirdParty["THIRDPARTY_DIRECTORY<br/>Optional override"]
    end
    
    subgraph "Package Configuration"
        PackageOption["package_option()<br/>cmake/macros/PackageConfig.cmake"]
        PKGNS["PKG:: namespace<br/>Imported targets"]
    end
    
    subgraph "Generated Config"
        HAVE["HAVE_* macros<br/>dtool_config.h"]
        PandaPackages["Panda3DPackages.cmake<br/>For downstream projects"]
    end
    
    FindPackage --> PackageOption
    ThirdParty --> FindPackage
    PackageOption --> PKGNS
    PackageOption --> HAVE
    
    PKGNS --> ComponentLibs["Component Libraries<br/>link to PKG::*"]
    HAVE --> ConditionalCode["#ifdef HAVE_OPENGL<br/>Conditional compilation"]
    
    PackageOption --> PandaPackages
```

Each third-party dependency is wrapped in a `PKG::` namespace target that is always defined, even if the package is not found. This allows unconditional linking while enabling/disabling features at compile time.

**Sources:** [dtool/Package.cmake:1-924](), [cmake/macros/PackageConfig.cmake:1-504]()

### Package Option Example

```cmake
package_option(ZLIB
  "Enables support for compression of Panda assets."
  IMPORTED_AS ZLIB::ZLIB)

# Later, always safe to link:
target_link_libraries(p3express PKG::ZLIB)

# Conditional compilation in C++:
#ifdef HAVE_ZLIB
  // Compression code
#endif
```

**Sources:** [dtool/Package.cmake:481-488](), [cmake/macros/PackageConfig.cmake:70-231]()

## Summary

Panda3D's configuration system operates on three levels:

1. **Build-time:** CMake configures features, packages, and generates `dtool_config.h`
2. **Startup:** PRC system loads configuration files from environment-specified paths
3. **Runtime:** Applications query `ConfigVariable` objects for current values

This architecture allows:
- Compile-time feature selection based on available dependencies
- User-controlled runtime configuration through PRC files
- Dynamic configuration changes during execution
- Platform-specific defaults and paths
- Secure configuration through encryption and signing

For specific configuration variables and PRC file format, see [Runtime Configuration](#8.1). For asset loading from archives, see [Virtual File System](#8.2).

**Sources:** [dtool/Config.cmake](), [dtool/src/prc/](), [dtool/Package.cmake](), [cmake/macros/PackageConfig.cmake]()

---

