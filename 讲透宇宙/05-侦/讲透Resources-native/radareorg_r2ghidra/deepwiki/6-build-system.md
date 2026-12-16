<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ghidra · page 6 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COPYING](COPYING)
- [configure](configure)
- [configure.acr](configure.acr)
- [meson.build](meson.build)
- [src/Makefile](src/Makefile)

</details>



This document describes the build infrastructure for r2ghidra, including the supported build systems, dependency management, compilation targets, and installation procedures. The build system is responsible for compiling r2ghidra's C++ sources, linking against Ghidra's native decompiler libraries and radare2, and producing the final plugin binaries.

For information about the CI/CD pipeline and automated builds, see [CI/CD Pipeline](#6.4). For platform-specific installation instructions, see [Platform-Specific Setup](#2.2).

---

## Build System Overview

r2ghidra supports three distinct build systems to accommodate different development environments and packaging requirements:

| Build System | Primary Use Case | Status |
|--------------|-----------------|---------|
| **Meson** | Modern cross-platform builds, Windows MSVC | Primary |
| **ACR/Make** | Traditional Unix-like systems, packaging | Active |
| **CMake** | Alternative cross-platform option | Limited |

The dual Meson/ACR approach provides flexibility: Meson offers superior cross-platform support and MSVC integration, while ACR/Make provides a traditional autoconf-like experience for Unix users and package maintainers.

**Sources:** [meson.build:1-122](), [configure.acr:1-27](), [src/Makefile:1-126]()

---

## Build System Architecture

```mermaid
graph TB
    subgraph "Build Configuration"
        MesonBuild["meson.build<br/>Main build definition"]
        ConfigureACR["configure.acr<br/>ACR template"]
        ConfigureScript["configure<br/>Generated shell script"]
        SrcMakefile["src/Makefile<br/>Build rules"]
    end
    
    subgraph "Source Organization"
        R2GhidraSources["R2Architecture.cpp<br/>R2LoadImage.cpp<br/>R2Scope.cpp<br/>R2TypeFactory.cpp<br/>etc."]
        PluginSources["anal_ghidra.cpp<br/>core_ghidra.cpp<br/>anal_ghidra_plugin.c<br/>core_ghidra_plugin.c"]
    end
    
    subgraph "Dependency Management"
        Subprojects["Git Submodules"]
        GhidraNative["ghidra-native<br/>libdecomp_static.a<br/>slgh_static.a"]
        Pugixml["pugixml<br/>XML parsing"]
        Zlib["zlib<br/>Compression"]
    end
    
    subgraph "Dependency Detection"
        PkgConfig["pkg-config / pkgconf"]
        R2Detection["radare2 -H queries<br/>R2_LIBR_PLUGINS<br/>R2_USER_PLUGINS<br/>R2_PREFIX"]
    end
    
    subgraph "Build Outputs"
        CorePlugin["core_r2ghidra.so/.dylib/.dll<br/>Main plugin binary"]
        SleighC["sleighc<br/>Optional tool"]
        ConfigH["config.h<br/>Version info"]
    end
    
    MesonBuild --> R2GhidraSources
    MesonBuild --> PluginSources
    ConfigureACR --> ConfigureScript
    ConfigureScript --> SrcMakefile
    SrcMakefile --> R2GhidraSources
    SrcMakefile --> PluginSources
    
    MesonBuild --> GhidraNative
    MesonBuild --> Pugixml
    MesonBuild --> Zlib
    SrcMakefile --> GhidraNative
    SrcMakefile --> Pugixml
    
    MesonBuild --> PkgConfig
    ConfigureScript --> PkgConfig
    ConfigureScript --> R2Detection
    
    R2GhidraSources --> CorePlugin
    PluginSources --> CorePlugin
    GhidraNative --> CorePlugin
    Pugixml --> CorePlugin
    Zlib --> CorePlugin
    
    MesonBuild --> ConfigH
    ConfigureScript --> ConfigH
```

**Sources:** [meson.build:1-122](), [configure.acr:1-27](), [src/Makefile:1-126]()

---

## Meson Build System

### Configuration

The Meson build is defined in `meson.build` at the repository root. It declares the project with C++14 as the minimum standard:

[meson.build:1-8]()

The version is synchronized with the ACR configuration at `6.0.2`.

### Source Organization

r2ghidra sources are organized into two primary groups:

**Core r2ghidra Sources** (common components):
[meson.build:10-24]()

**Plugin Sources** (radare2 integration):
[meson.build:97-104]()

### Dependency Resolution

#### radare2 Detection

Meson detects the radare2 plugin directory by executing radare2 at configure time:

[meson.build:30-36]()

This determines where the compiled plugin will be installed.

#### Platform-Specific radare2 Linking

For MSVC on Windows, Meson manually links individual radare2 libraries since pkg-config may not be available:

[meson.build:39-64]()

On Unix-like systems, Meson uses the standard pkg-config dependency:

[meson.build:65-67]()

#### Subproject Dependencies

Meson handles dependencies through subprojects using the `subproject()` function:

**zlib** (with fallback to bundled version):
[meson.build:80-85]()

**ghidra-native** (Ghidra decompiler libraries):
[meson.build:88-93]()

**pugixml** (XML parsing):
[meson.build:95]()

### Build Target

The main build target is the shared library plugin:

[meson.build:112-120]()

Key aspects:
- Links with `libdecomp_static` from ghidra-native
- Includes Ghidra and r2ghidra headers
- Depends on r_core, zlib, and pugixml
- Installs to the detected radare2 plugin directory

### Version Configuration

Meson generates `config.h` from the template:

[meson.build:69-76]()

**Sources:** [meson.build:1-122]()

---

## ACR/Make Build System

### ACR Configuration

ACR (AutoConf Replacement) provides an autoconf-like configuration experience. The configuration template is defined in `configure.acr`:

[configure.acr:1-27]()

Key configuration checks:
- `LANG_CXX!` - Requires C++ compiler
- `PKGCFG!` - Checks for r_core, r_asm, r_anal via pkg-config
- `CHKPRG!` - Verifies git and r2 are available
- `EXEC!` - Executes radare2 to query installation paths

### Generated Configure Script

The `configure` shell script is generated from `configure.acr` using the ACR tool:

[configure:1-6]()

The configure script:
1. Detects the build/host/target system
2. Searches for required tools (C++ compiler, pkg-config, git, r2)
3. Queries radare2 for plugin directories using `-H` flags
4. Generates `config.mk` and `config.h` with detected values

### Makefile Build Rules

The main Makefile in `src/Makefile` defines the build process:

#### Source Variables

[src/Makefile:6-26]()

#### Dependency Handling

The Makefile includes `deps.mk` from the ghidra subdirectory:

[src/Makefile:4]()

And references pugixml sources:

[src/Makefile:28-35]()

#### Compilation Flags

[src/Makefile:43-57]()

Notable flags:
- `-DR2GHIDRA_SLEIGHHOME_DEFAULT` sets the default Sleigh directory
- `-fPIC` enables position-independent code for shared libraries
- C++11 standard required

#### Build Targets

**Main plugin target:**
[src/Makefile:83-85]()

**Additional targets:**
- `clean` - Removes build artifacts
- `plugins` - Builds plugin and runs code signing
- `asan` - Builds with AddressSanitizer for debugging
- `sign`/`macsign` - Code signs the binary on macOS

#### Installation Targets

[src/Makefile:103-125]()

Installation targets:
- `install` - System-wide installation to `$(PLUGDIR)`
- `user-install` - User-local installation to `$(R2_USER_PLUGINS)`
- `uninstall` / `user-uninstall` - Removal targets

**Sources:** [configure.acr:1-27](), [configure:1-568](), [src/Makefile:1-126]()

---

## Dependency Management

### Dependency Hierarchy

```mermaid
graph TB
    subgraph "External Dependencies"
        R2["radare2<br/>Required via pkg-config"]
        Git["git<br/>Required for submodules"]
        PkgConfig["pkg-config/pkgconf<br/>Dependency detection"]
    end
    
    subgraph "Git Submodules"
        GhidraNativeRepo["ghidra-native<br/>Git submodule"]
        PugixmlRepo["pugixml<br/>Git submodule"]
        ZlibRepo["zlib<br/>Git submodule"]
    end
    
    subgraph "Build Libraries"
        LibDecomp["libdecomp_static.a<br/>Ghidra decompiler"]
        SlghStatic["slgh_static.a<br/>Sleigh engine"]
        PugixmlLib["pugixml.o<br/>XML parser"]
        ZlibLib["zlib<br/>Compression"]
    end
    
    subgraph "r2ghidra Plugin"
        CorePlugin["core_r2ghidra.so"]
    end
    
    R2 --> CorePlugin
    Git --> GhidraNativeRepo
    Git --> PugixmlRepo
    Git --> ZlibRepo
    
    GhidraNativeRepo --> LibDecomp
    GhidraNativeRepo --> SlghStatic
    PugixmlRepo --> PugixmlLib
    ZlibRepo --> ZlibLib
    
    LibDecomp --> CorePlugin
    SlghStatic --> CorePlugin
    PugixmlLib --> CorePlugin
    ZlibLib --> CorePlugin
    
    PkgConfig --> R2
```

**Sources:** [meson.build:30-95](), [configure.acr:6-21](), [src/Makefile:4-35]()

### radare2 Dependencies

The build system requires several radare2 libraries, detected via pkg-config:

**Required packages:**
- `r_core` - Core radare2 functionality
- `r_asm` - Assembly/disassembly
- `r_anal` - Analysis framework

**MSVC-specific libraries** (when pkg-config unavailable):
[meson.build:51-63]()

### Subproject Dependencies

#### ghidra-native

The ghidra-native submodule provides Ghidra's decompiler and Sleigh engine as static libraries. Meson extracts these components:

[meson.build:88-93]()

Variables obtained:
- `ghidra_incs` - Include directories
- `libdecomp_static` - Static decompiler library
- `slgh_static` - Static Sleigh library

#### pugixml

Lightweight XML parser used for processing decompiled code output:

[meson.build:95]()
[src/Makefile:28-35]()

#### zlib

Compression library with fallback to bundled version:

[meson.build:80-85]()

**Sources:** [meson.build:30-95](), [configure.acr:9-21](), [src/Makefile:4-35]()

---

## Build Configuration and Detection

### radare2 Path Detection

Both build systems query radare2 to discover installation paths:

**Meson approach:**
[meson.build:30-36]()

**ACR approach:**
[configure.acr:18-20]()

These commands extract:
- `R2_PREFIX` - radare2 installation prefix
- `R2_USER_PLUGINS` - User plugin directory (`~/.local/share/radare2/plugins`)
- `R2_LIBR_PLUGINS` - System plugin directory (`/usr/lib/radare2/plugins`)

### Compiler Detection

**ACR/configure checks:**
[configure:326-343]()

The configure script:
1. Checks for a C++ compiler (with cross-compilation support)
2. Verifies the compiler can create executables
3. Tests the C preprocessor
4. Detects the host system type

### pkg-config Detection

[configure:380-412]()

The script searches for either `pkg-config` or `pkgconf` and verifies required packages are available.

**Sources:** [meson.build:30-36](), [configure.acr:9-20](), [configure:315-451]()

---

## Build Outputs and Installation

### Build Products

| Output | Description | Installation Path |
|--------|-------------|-------------------|
| `core_r2ghidra.so` (Linux) | Main plugin shared library | `$(R2_LIBR_PLUGINS)` or `$(R2_USER_PLUGINS)` |
| `core_r2ghidra.dylib` (macOS) | Main plugin shared library | `$(R2_LIBR_PLUGINS)` or `$(R2_USER_PLUGINS)` |
| `core_r2ghidra.dll` (Windows) | Main plugin DLL | `$(R2_LIBR_PLUGINS)` or `$(R2_USER_PLUGINS)` |
| `sleighc` | Optional Sleigh compiler tool | `$(BINDIR)` |
| `config.h` | Version configuration header | Build directory |

### Installation Paths

```mermaid
graph LR
    subgraph "Installation Modes"
        SystemInstall["System Install<br/>make install"]
        UserInstall["User Install<br/>make user-install"]
    end
    
    subgraph "System Paths"
        SysPlugins["R2_LIBR_PLUGINS<br/>/usr/lib/radare2/plugins"]
        SysBin["BINDIR<br/>/usr/bin"]
    end
    
    subgraph "User Paths"
        UserPlugins["R2_USER_PLUGINS<br/>~/.local/share/radare2/plugins"]
        UserBin["R2PM_BINDIR<br/>~/.local/share/radare2/prefix/bin"]
    end
    
    SystemInstall --> SysPlugins
    SystemInstall --> SysBin
    UserInstall --> UserPlugins
    UserInstall --> UserBin
```

### System Installation

[src/Makefile:103-113]()

System installation:
1. Installs `sleighc` to `$(BINDIR)`
2. Copies plugin to `$(PLUGDIR)` (defaults to `R2_LIBR_PLUGINS`)
3. Removes legacy `asm_*` and `anal_*` plugin variants
4. Code signs binaries on macOS

### User Installation

[src/Makefile:119-122]()

User installation:
1. Removes legacy plugin variants
2. Installs to `R2_USER_PLUGINS` instead of system directory
3. Installs `sleighc` to r2pm's bin directory

User installation is preferred for development and testing as it doesn't require root privileges.

**Sources:** [src/Makefile:59-125](), [meson.build:112-120]()

---

## Platform-Specific Handling

### Windows (MSVC)

Meson provides special handling for Microsoft Visual C++:

[meson.build:39-64]()

Windows-specific considerations:
- Defines `_WINDOWS`, `_WIN32`, `ZLIB_WINAPI` preprocessor macros
- Manually includes radare2 headers from `radare2/include/libr`
- Links individual radare2 libraries instead of using pkg-config
- Searches for libraries in `radare2\lib` and `C:\radare2\lib`

### macOS

**Code Signing:**
[src/Makefile:91-96]()

macOS builds automatically code sign the plugin using the `codesign` tool if available. This is required for the plugin to load on modern macOS versions with System Integrity Protection.

**Library Extension:**
[src/Makefile:59]()

The build system queries radare2 for the correct library extension (`.dylib` on macOS).

### Linux

Linux builds use standard shared library conventions (`.so` extension) and rely on pkg-config for dependency detection. No special handling is required beyond standard Unix conventions.

**Sources:** [meson.build:39-67](), [src/Makefile:59-96]()

---

## Build Flags and Options

### Compiler Flags

#### C/C++ Standards

[meson.build:7]()
[src/Makefile:54]()

Minimum standards:
- C11 for C code
- C++14 for Meson builds
- C++11 for Makefile builds

#### Warning and Debug Flags

[src/Makefile:44-52]()

Notable flags:
- `-fPIC` - Position-independent code for shared libraries
- `-Wshadow` - Warn about variable shadowing
- `-w` - Suppress warnings from dependencies

#### Preprocessor Defines

The Sleigh home directory is configured at compile time:

[src/Makefile:43]()

This defines where r2ghidra searches for Sleigh processor specifications by default.

### Build Variants

#### Debug Builds

Uncomment these lines for debug builds:

[src/Makefile:50-52]()

#### AddressSanitizer Builds

[src/Makefile:79-81]()

The `asan` target builds with AddressSanitizer enabled and automatically installs to user plugins for testing.

**Sources:** [meson.build:7-8](), [src/Makefile:43-81]()

---

## Build Process Flow

### Meson Build Flow

```mermaid
graph TB
    Setup["meson setup build"]
    Compile["meson compile -C build"]
    Install["meson install -C build"]
    
    Setup --> DetectR2["Query radare2 paths"]
    Setup --> ConfigSubprojects["Configure subprojects:<br/>ghidra-native<br/>pugixml<br/>zlib"]
    Setup --> GenConfigH["Generate config.h"]
    
    DetectR2 --> Compile
    ConfigSubprojects --> BuildGhidra["Build libdecomp_static.a<br/>slgh_static.a"]
    ConfigSubprojects --> BuildPugixml["Build pugixml.o"]
    ConfigSubprojects --> BuildZlib["Build zlib"]
    
    BuildGhidra --> Compile
    BuildPugixml --> Compile
    BuildZlib --> Compile
    GenConfigH --> Compile
    
    Compile --> CompileSources["Compile r2ghidra sources:<br/>R2Architecture.cpp<br/>R2Scope.cpp<br/>etc."]
    Compile --> CompilePlugins["Compile plugin sources:<br/>anal_ghidra.cpp<br/>core_ghidra.cpp"]
    
    CompileSources --> LinkPlugin["Link core_r2ghidra.so"]
    CompilePlugins --> LinkPlugin
    BuildGhidra --> LinkPlugin
    BuildPugixml --> LinkPlugin
    BuildZlib --> LinkPlugin
    
    LinkPlugin --> Install
    Install --> CopyPlugin["Copy to R2_LIBR_PLUGINS"]
```

**Sources:** [meson.build:1-122]()

### Make Build Flow

```mermaid
graph TB
    Configure["./configure"]
    Make["make"]
    Install["make install / user-install"]
    
    Configure --> CheckCompiler["Check C++ compiler"]
    Configure --> CheckTools["Check git, r2, pkg-config"]
    Configure --> CheckPkgs["Verify r_core, r_asm, r_anal"]
    Configure --> QueryR2["Query R2_PREFIX<br/>R2_USER_PLUGINS<br/>R2_LIBR_PLUGINS"]
    
    CheckCompiler --> GenConfig["Generate config.mk<br/>config.h<br/>Makefile"]
    CheckTools --> GenConfig
    CheckPkgs --> GenConfig
    QueryR2 --> GenConfig
    
    GenConfig --> Make
    Make --> BuildPugixml["Build pugixml.o"]
    Make --> BuildGhidra["Build Ghidra objects<br/>(via deps.mk)"]
    Make --> BuildR2Ghidra["Build r2ghidra objects"]
    Make --> BuildPlugins["Build plugin objects"]
    
    BuildPugixml --> Link["Link core_ghidra.so"]
    BuildGhidra --> Link
    BuildR2Ghidra --> Link
    BuildPlugins --> Link
    
    Link --> Sign["Code sign (macOS)"]
    Sign --> Install
    Install --> CopyFiles["Copy plugin to PLUGDIR<br/>Copy sleighc to BINDIR"]
```

**Sources:** [configure.acr:1-27](), [configure:1-568](), [src/Makefile:1-126]()

---

## Common Build Commands

### Meson

```bash
# Setup build directory
meson setup build

# Compile
meson compile -C build

# Install system-wide
sudo meson install -C build

# Install to user directory
meson install -C build --destdir ~/.local
```

### ACR/Make

```bash
# Configure
./configure

# Build
make -j$(nproc)

# Install system-wide
sudo make install

# Install to user directory
make user-install

# Clean
make clean
```

### Platform-Specific Examples

**Windows (Meson + MSVC):**
```bash
meson setup build --backend=vs
meson compile -C build
meson install -C build
```

**macOS (Make):**
```bash
./configure
make -j$(sysctl -n hw.ncpu)
make user-install
```

**Linux (Meson):**
```bash
meson setup build --prefix=/usr
ninja -C build
sudo ninja -C build install
```

**Sources:** [meson.build:1-122](), [src/Makefile:1-126]()

---

