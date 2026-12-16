<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/rz-ghidra · page 7 Build and Installation · fetched 2026-11-16 -->

# Build and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [assets/logo.svg](assets/logo.svg)

</details>



This document explains how to build and install rz-ghidra from source, including dependencies, CMake configuration options, and installation paths. For information about the internal Ghidra library build system and parser generation, see [Ghidra Library Components](#6). For information about the test infrastructure and running tests, see [Testing Infrastructure](#8).

## Prerequisites and Dependencies

rz-ghidra requires the following dependencies to build:

| Dependency | Requirement | Purpose |
|------------|-------------|---------|
| **Rizin** | Required | Core integration framework |
| **CMake** | ≥ 3.0 | Build system |
| **C++ Compiler** | C++11 support | Compilation of plugin code and Ghidra components |
| **Git** | Required | Submodule initialization for Ghidra components |
| **Cutter** | Optional | GUI plugin integration (only if `BUILD_CUTTER_PLUGIN=ON`) |
| **Bison/Flex** | Optional | Parser regeneration (only if `GENERATE_PARSERS=ON`) |

The Ghidra decompiler and Sleigh components are included as a Git submodule and do not require a separate Ghidra installation.

**Sources:** [README.md:42-62](), [CMakeLists.txt:1-30]()

## Build System Architecture

The rz-ghidra build system uses a hierarchical CMake structure that coordinates building both the Ghidra C++ libraries and the Rizin plugin wrappers.

```mermaid
graph TD
    subgraph "Source Repository"
        RootCMake["CMakeLists.txt<br/>(Root)"]
        GhidraSubmodule["ghidra/<br/>(Git Submodule)"]
        PluginSources["src/<br/>Plugin Sources"]
        ThirdParty["third-party/<br/>(pugixml)"]
    end
    
    subgraph "CMake Configuration Phase"
        FindRizin["find_package(Rizin)"]
        FindCutter["find_package(Cutter)<br/>(Optional)"]
        CMakeOptions["CMake Options<br/>BUILD_*"]
    end
    
    subgraph "Ghidra Library Build"
        GhidraCMake["ghidra/CMakeLists.txt"]
        GhidraBase["libghidra_base.a"]
        GhidraDecomp["libghidra_decompiler.a"]
        GhidraSleigh["libghidra_sleigh.a"]
        GhidraLibdecomp["libghidra_libdecomp.a"]
        SleighC["sleighc<br/>(Sleigh Compiler)"]
        SlaFiles["*.sla files<br/>(Compiled Specs)"]
    end
    
    subgraph "Plugin Compilation"
        CoreGhidra["core_ghidra.so"]
        AsmGhidra["asm_ghidra.so"]
        AnalysisGhidra["analysis_ghidra.so"]
        CutterPlugin["rz_ghidra_cutter.so"]
    end
    
    subgraph "Installation"
        RizinPlugDir["RIZIN_INSTALL_PLUGDIR"]
        CutterPlugDir["CUTTER_INSTALL_PLUGDIR"]
        SleighHome["SLEIGHHOME_DEFAULT"]
    end
    
    RootCMake --> FindRizin
    RootCMake --> FindCutter
    RootCMake --> CMakeOptions
    RootCMake --> GhidraCMake
    RootCMake --> ThirdParty
    
    GhidraCMake --> GhidraBase
    GhidraCMake --> GhidraDecomp
    GhidraCMake --> GhidraSleigh
    GhidraBase --> GhidraDecomp
    GhidraBase --> GhidraSleigh
    GhidraDecomp --> GhidraLibdecomp
    GhidraSleigh --> GhidraLibdecomp
    
    GhidraCMake --> SleighC
    SleighC --> SlaFiles
    
    PluginSources --> CoreGhidra
    PluginSources --> AsmGhidra
    PluginSources --> AnalysisGhidra
    
    GhidraLibdecomp --> CoreGhidra
    GhidraSleigh --> AsmGhidra
    GhidraSleigh --> AnalysisGhidra
    ThirdParty --> CoreGhidra
    
    FindCutter --> CutterPlugin
    CoreGhidra --> CutterPlugin
    
    CoreGhidra --> RizinPlugDir
    AsmGhidra --> RizinPlugDir
    AnalysisGhidra --> RizinPlugDir
    CutterPlugin --> CutterPlugDir
    SlaFiles --> SleighHome
```

**Build System Architecture**

The build process begins at the root `CMakeLists.txt`, which detects dependencies and delegates to subdirectories. The Ghidra submodule builds four static libraries in a dependency hierarchy, compiles Sleigh processor specifications, then the root build links these into shared plugin libraries that are installed to Rizin's plugin directory.

**Sources:** [CMakeLists.txt:1-144](), [README.md:42-74]()

## CMake Configuration Options

The root CMakeLists.txt provides several build configuration options that control which components are built:

```mermaid
graph LR
    subgraph "CMake Options"
        BuildCutter["BUILD_CUTTER_PLUGIN<br/>(Default: OFF)"]
        BuildSleigh["BUILD_SLEIGH_PLUGIN<br/>(Default: ON)"]
        BuildSlaspecs["BUILD_SLASPECS<br/>(Default: ON)"]
        BuildDecomp["BUILD_DECOMPILE_EXECUTABLE<br/>(Default: OFF)"]
        BuildDecompCli["BUILD_DECOMPILE_CLI_EXECUTABLE<br/>(Default: OFF)"]
        GenParsers["GENERATE_PARSERS<br/>(Default: OFF)"]
    end
    
    subgraph "Build Outputs"
        CutterOut["rz_ghidra_cutter.so<br/>Cutter GUI plugin"]
        SleighOut["asm_ghidra.so<br/>analysis_ghidra.so<br/>Sleigh plugins"]
        SlaOut["*.sla files<br/>Sleigh specs"]
        DecompExe["decompile<br/>executable"]
        DecompCliExe["decomp_dbg<br/>REPL"]
        Parsers["Regenerated parsers<br/>(Bison/Flex)"]
    end
    
    BuildCutter --> CutterOut
    BuildSleigh --> SleighOut
    BuildSlaspecs --> SlaOut
    BuildDecomp --> DecompExe
    BuildDecompCli --> DecompCliExe
    GenParsers --> Parsers
```

**CMake Build Options**

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_CUTTER_PLUGIN` | OFF | Build the Cutter GUI integration plugin. Requires Cutter to be installed. |
| `BUILD_SLEIGH_PLUGIN` | ON | Build `asm_ghidra` and `analysis_ghidra` plugins for Sleigh-based disassembly and analysis. |
| `BUILD_SLASPECS` | ON | Compile Sleigh processor specifications (`.slaspec` → `.sla`) using `sleighc`. |
| `BUILD_DECOMPILE_EXECUTABLE` | OFF | Build standalone `decompile` executable (Ghidra-compatible, not needed for Rizin). |
| `BUILD_DECOMPILE_CLI_EXECUTABLE` | OFF | Build `decomp_dbg` REPL decompiler (debugging tool, not needed for Rizin). |
| `GENERATE_PARSERS` | OFF | Regenerate parsers from grammar files using Bison/Flex instead of using pre-generated versions. |

**Sources:** [CMakeLists.txt:12-17](), [CMakeLists.txt:19-22](), [CMakeLists.txt:65-81](), [CMakeLists.txt:96-123]()

### Configuration Variables

Additional CMake variables control installation paths and build behavior:

| Variable | Purpose | Default/Detection |
|----------|---------|-------------------|
| `CMAKE_INSTALL_PREFIX` | Base installation directory | System-dependent (e.g., `/usr/local`) |
| `CMAKE_PREFIX_PATH` | Hint for finding Rizin/Cutter | Not set (auto-detection) |
| `RIZIN_INSTALL_PLUGDIR` | Rizin plugin installation directory | Detected from `Rizin_PLUGINDIR` |
| `CUTTER_INSTALL_PLUGDIR` | Cutter plugin installation directory | Detected from `Cutter_USER_PLUGINDIR` |
| `SLEIGHHOME_DEFAULT` | Default Sleigh specification directory | Set during Ghidra build |
| `CMAKE_INSTALL_LIBDIR` | Library installation directory | `lib` |
| `CMAKE_CXX_STANDARD` | C++ standard version | 11 (or via `-std=c++11` for CMake < 3.1) |

**Sources:** [CMakeLists.txt:8-10](), [CMakeLists.txt:24-30](), [CMakeLists.txt:133-143]()

## Plugin Build Configuration

The build system compiles three main Rizin plugins from source files, each with specific dependencies and linking requirements:

```mermaid
graph TD
    subgraph "core_ghidra Plugin Sources"
        CoreSrc1["core_ghidra.cpp"]
        CoreSrc2["RizinArchitecture.cpp/h"]
        CoreSrc3["RizinLoadImage.cpp/h"]
        CoreSrc4["RizinScope.cpp/h"]
        CoreSrc5["RizinTypeFactory.cpp/h"]
        CoreSrc6["RizinCommentDatabase.cpp/h"]
        CoreSrc7["CodeXMLParse.cpp/h"]
        CoreSrc8["ArchMap.cpp/h"]
        CoreSrc9["RizinPrintC.cpp/h"]
        CoreSrc10["RzCoreMutex.cpp/h"]
        CoreSrc11["PrettyXmlEncode.cpp/h"]
        CoreSrc12["PcodeFixupPreprocessor.cpp/h"]
        CoreSrc13["rz_ghidra.h"]
    end
    
    subgraph "asm_ghidra Plugin Sources"
        AsmSrc1["asm_ghidra.cpp"]
        AsmSrc2["SleighAsm.cpp/h"]
        AsmSrc3["SleighInstruction.cpp/h"]
    end
    
    subgraph "analysis_ghidra Plugin Sources"
        AnalysisSrc1["analysis_ghidra.cpp"]
        AnalysisSrc2["SleighAsm.cpp/h"]
        AnalysisSrc3["SleighInstruction.cpp/h"]
        AnalysisSrc4["SleighAnalysisValue.cpp/h"]
    end
    
    subgraph "Compiled Plugins"
        CoreLib["core_ghidra.so"]
        AsmLib["asm_ghidra.so"]
        AnalysisLib["analysis_ghidra.so"]
    end
    
    subgraph "Dependencies"
        GhidraLibdecomp["ghidra_libdecomp"]
        Pugixml["pugixml"]
        RizinCore["Rizin::Core"]
    end
    
    CoreSrc1 --> CoreLib
    CoreSrc2 --> CoreLib
    CoreSrc3 --> CoreLib
    CoreSrc4 --> CoreLib
    CoreSrc5 --> CoreLib
    CoreSrc6 --> CoreLib
    CoreSrc7 --> CoreLib
    CoreSrc8 --> CoreLib
    CoreSrc9 --> CoreLib
    CoreSrc10 --> CoreLib
    CoreSrc11 --> CoreLib
    CoreSrc12 --> CoreLib
    CoreSrc13 --> CoreLib
    
    AsmSrc1 --> AsmLib
    AsmSrc2 --> AsmLib
    AsmSrc3 --> AsmLib
    
    AnalysisSrc1 --> AnalysisLib
    AnalysisSrc2 --> AnalysisLib
    AnalysisSrc3 --> AnalysisLib
    AnalysisSrc4 --> AnalysisLib
    
    GhidraLibdecomp --> CoreLib
    Pugixml --> CoreLib
    RizinCore --> CoreLib
    
    CoreLib --> AsmLib
    CoreLib --> AnalysisLib
```

**Plugin Source Organization and Dependencies**

Each plugin is built as a shared library with the `PREFIX ""` property (removing the default `lib` prefix) and platform-specific RPATH settings for runtime library discovery.

**Sources:** [CMakeLists.txt:35-90](), [CMakeLists.txt:107-123]()

### RPATH Configuration

The build system configures runtime library search paths to ensure plugins can locate `core_ghidra.so` when loaded:

```mermaid
graph LR
    subgraph "Platform Detection"
        Darwin["macOS<br/>(Darwin)"]
        Other["Linux/BSD<br/>(Other)"]
    end
    
    subgraph "RPATH Values"
        DarwinPath["@loader_path<br/>(macOS loader path)"]
        OtherPath["$ORIGIN<br/>(Executable directory)"]
    end
    
    subgraph "Applied To"
        AsmRpath["asm_ghidra.so<br/>BUILD_RPATH + INSTALL_RPATH"]
        AnalysisRpath["analysis_ghidra.so<br/>BUILD_RPATH + INSTALL_RPATH"]
    end
    
    Darwin --> DarwinPath
    Other --> OtherPath
    
    DarwinPath --> AsmRpath
    DarwinPath --> AnalysisRpath
    OtherPath --> AsmRpath
    OtherPath --> AnalysisRpath
```

**Runtime Path Configuration**

This configuration allows `asm_ghidra.so` and `analysis_ghidra.so` to dynamically link against `core_ghidra.so` in the same directory at runtime.

**Sources:** [CMakeLists.txt:101-123]()

## Sleigh Specification Compilation

The build process compiles Sleigh processor specifications into binary `.sla` files that are installed alongside the plugins:

| File Type | Description | Location |
|-----------|-------------|----------|
| `*.slaspec` | Sleigh source specifications | `ghidra/Ghidra/Processors/*/data/languages/` |
| `*.cspec` | Compiler specification (calling conventions, etc.) | Same as `.slaspec` |
| `*.pspec` | Processor specification (endianness, address size, etc.) | Same as `.slaspec` |
| `*.ldef` | Language definition (maps processor to specs) | Same as `.slaspec` |
| `*.ldefs` | Language definitions manifest | Same as `.slaspec` |
| `*.opinion` | Binary format opinions | Same as `.slaspec` |
| `sleighc` | Sleigh compiler executable | Built in `ghidra/` |
| `*.sla` | Compiled Sleigh binary | Installed to `SLEIGHHOME_DEFAULT` |

The `SLEIGHHOME_DEFAULT` path is compiled into the plugins as a preprocessor definition and serves as the default value for the `ghidra.sleighhome` configuration variable.

**Sources:** [CMakeLists.txt:125-131]()

## Complete Build Process

The standard build and installation workflow follows these steps:

### 1. Initialize Git Submodule

```bash
git submodule init
git submodule update
```

This fetches the Ghidra decompiler components from the `ghidra/` submodule.

### 2. Create Build Directory

```bash
mkdir build
cd build
```

Out-of-source builds are recommended to keep the source tree clean.

### 3. Configure with CMake

**Basic configuration (core plugin only):**
```bash
cmake -DCMAKE_INSTALL_PREFIX=~/.local ..
```

**With Sleigh plugins (default):**
```bash
cmake -DCMAKE_INSTALL_PREFIX=~/.local \
      -DBUILD_SLEIGH_PLUGIN=ON ..
```

**With Cutter plugin:**
```bash
cmake -DCMAKE_INSTALL_PREFIX=~/.local \
      -DBUILD_CUTTER_PLUGIN=ON \
      -DCMAKE_PREFIX_PATH=/path/to/cutter/install ..
```

**Custom Rizin installation:**
```bash
cmake -DCMAKE_INSTALL_PREFIX=~/.local \
      -DCMAKE_PREFIX_PATH=/path/to/rizin/install ..
```

### 4. Build

```bash
make
```

Or with parallel builds:
```bash
make -j$(nproc)
```

### 5. Install

```bash
make install
```

This step is **required** for the plugin to work, as it installs the necessary Sleigh specification files alongside the plugin shared libraries.

**Sources:** [README.md:42-73]()

## Installation Directory Structure

After installation, files are placed in the following locations:

```mermaid
graph TD
    subgraph "CMAKE_INSTALL_PREFIX"
        IncludeDir["include/<br/>rz_ghidra.h"]
        LibDir["lib/pkgconfig/<br/>rz_ghidra.pc"]
    end
    
    subgraph "RIZIN_INSTALL_PLUGDIR"
        CorePlugin["core_ghidra.so"]
        AsmPlugin["asm_ghidra.so"]
        AnalysisPlugin["analysis_ghidra.so"]
    end
    
    subgraph "SLEIGHHOME_DEFAULT"
        SleighSpecs["Processors/<br/>x86/<br/>ARM/<br/>MIPS/<br/>..."]
        SlaFiles["*.sla<br/>*.ldef<br/>*.ldefs<br/>*.cspec<br/>*.pspec<br/>*.opinion"]
    end
    
    subgraph "CUTTER_INSTALL_PLUGDIR"
        CutterPlugin["rz_ghidra_cutter.so<br/>(if BUILD_CUTTER_PLUGIN=ON)"]
    end
    
    Install["make install"] --> IncludeDir
    Install --> LibDir
    Install --> CorePlugin
    Install --> AsmPlugin
    Install --> AnalysisPlugin
    Install --> SleighSpecs
    Install --> SlaFiles
    Install --> CutterPlugin
```

**Installation Directory Layout**

Typical installation paths (with `CMAKE_INSTALL_PREFIX=~/.local`):

| Component | Default Path |
|-----------|--------------|
| Plugins | `~/.local/lib/rizin/plugins/` (or `Rizin_PLUGINDIR`) |
| Sleigh Specs | Determined by Ghidra build (typically within plugin directory) |
| Public Header | `~/.local/include/rz_ghidra.h` |
| pkg-config | `~/.local/lib/pkgconfig/rz_ghidra.pc` |
| Cutter Plugin | User's home directory (Cutter-specific location) |

**Sources:** [CMakeLists.txt:137-143](), [README.md:60-73]()

## Platform-Specific Considerations

### C++ Standard Support

For CMake versions before 3.1, the build system explicitly adds `-std=c++11` for GNU compilers. Modern CMake versions use `CMAKE_CXX_STANDARD 11`.

**Sources:** [CMakeLists.txt:24-30]()

### RPATH Handling

- **macOS (Darwin):** Uses `@loader_path` to locate libraries relative to the plugin location
- **Linux/BSD:** Uses `$ORIGIN` for relative library paths

Both approaches enable the Sleigh plugins to find `core_ghidra.so` in the same directory without requiring `LD_LIBRARY_PATH` modifications.

**Sources:** [CMakeLists.txt:101-105]()

## Verification

After installation, verify the plugins are loaded by Rizin:

```bash
rizin -
[0x00000000]> Lc
# Should list core_ghidra
[0x00000000]> La
# Should list asm_ghidra (if BUILD_SLEIGH_PLUGIN=ON)
# Should list analysis_ghidra (if BUILD_SLEIGH_PLUGIN=ON)
```

Check the Sleigh home configuration:

```bash
[0x00000000]> e ghidra.sleighhome
# Should show the path to installed Sleigh specifications
```

Verify decompilation works:

```bash
[0x00000000]> pdg
# Should decompile the current function
```

**Sources:** [README.md:12-40]()

## Troubleshooting Common Build Issues

### Rizin Not Found

**Error:** `Could not find a package configuration file provided by "Rizin"`

**Solution:** Set `CMAKE_PREFIX_PATH` to the Rizin installation directory:
```bash
cmake -DCMAKE_PREFIX_PATH=/path/to/rizin/install ..
```

### Cutter Plugin Build Fails

**Error:** `Could not find a package configuration file provided by "Cutter"`

**Solution:** Ensure Cutter is installed and set `CMAKE_PREFIX_PATH`:
```bash
cmake -DBUILD_CUTTER_PLUGIN=ON \
      -DCMAKE_PREFIX_PATH=/path/to/cutter/install ..
```

### Submodule Not Initialized

**Error:** Missing Ghidra source files in `ghidra/` directory

**Solution:** Initialize and update the submodule:
```bash
git submodule init
git submodule update
```

### Plugin Not Loaded by Rizin

**Issue:** Plugins installed but not showing in `Lc` or `La`

**Solution:** Ensure `RIZIN_INSTALL_PLUGDIR` matches Rizin's plugin search path. Check with:
```bash
rizin -H RZ_LIBDIR
# Plugins should be in: <RZ_LIBDIR>/rizin/plugins/
```

### Sleigh Specifications Not Found

**Issue:** `ghidra.sleighhome` is empty or incorrect

**Solution:** Reinstall to ensure Sleigh files are placed correctly:
```bash
make install
```

The installation step is mandatory as it copies the compiled `.sla` files to the correct location.

**Sources:** [README.md:42-62](), [CMakeLists.txt:125-131]()

---

