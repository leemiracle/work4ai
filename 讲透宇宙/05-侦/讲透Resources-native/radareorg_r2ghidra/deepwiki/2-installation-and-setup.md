<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ghidra · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configure](configure)
- [configure.acr](configure.acr)
- [meson.build](meson.build)
- [src/Makefile](src/Makefile)

</details>



This document provides comprehensive guidance for installing r2ghidra and configuring it for use with radare2. It covers the three primary installation methods (r2pm package manager, manual compilation, and pre-built binaries), platform-specific setup procedures, and configuration of runtime options.

For information about building r2ghidra from source using different build systems, see [Build System](#6). For troubleshooting installation issues, see [Debugging and Troubleshooting](#8.1).

---

## Overview of Installation Paths

r2ghidra supports multiple installation approaches to accommodate different user needs and system configurations:

```mermaid
graph TB
    User[User]
    
    subgraph "Installation Methods"
        R2PM["r2pm Package Manager<br/>r2pm -ci r2ghidra"]
        Manual["Manual Build<br/>Meson or ACR/Make"]
        Prebuilt["Pre-built Binaries<br/>GitHub Releases"]
    end
    
    subgraph "Build Systems"
        Meson["Meson/Ninja Build"]
        ACR["ACR/Make Build"]
        CMake["CMake Build"]
    end
    
    subgraph "Installation Targets"
        UserPlugins["User Installation<br/>R2_USER_PLUGINS"]
        SystemPlugins["System Installation<br/>R2_LIBR_PLUGINS"]
    end
    
    subgraph "Plugin Files"
        CorePlugin["core_r2ghidra.so/dll/dylib"]
        Sleigh["r2ghidra_sleigh/<br/>Processor Specs"]
    end
    
    User --> R2PM
    User --> Manual
    User --> Prebuilt
    
    R2PM --> UserPlugins
    Manual --> Meson
    Manual --> ACR
    Manual --> CMake
    Prebuilt --> UserPlugins
    
    Meson --> SystemPlugins
    Meson --> UserPlugins
    ACR --> SystemPlugins
    ACR --> UserPlugins
    
    UserPlugins --> CorePlugin
    SystemPlugins --> CorePlugin
    UserPlugins --> Sleigh
    SystemPlugins --> Sleigh
```

**Sources:** [README.md:12-19](), [README.md:88-130](), [meson.build:30-36](), [configure.acr:18-20]()

---

## Installation Methods

### r2pm Package Manager (Recommended)

The r2pm package manager provides the simplest installation method and automatically handles dependencies, build configuration, and SLEIGHHOME setup:

```bash
# Update r2pm package index
r2pm -U

# Install r2ghidra for current user
r2pm -ci r2ghidra

# Install system-wide (requires root/admin)
r2pm -g -ci r2ghidra
```

The r2pm installation automatically:
- Downloads the latest compatible version
- Compiles from source with appropriate flags
- Installs to `R2_USER_PLUGINS` directory
- Configures SLEIGHHOME path
- Installs precompiled Sleigh processor specifications

**Verification:**

```bash
# Check plugin installation
r2 -H R2_USER_PLUGINS
ls $(r2 -H R2_USER_PLUGINS)/core_r2ghidra.*

# Test decompilation
r2 /bin/ls
[0x00000000]> aaa  # Analyze
[0x00000000]> s main
[0x00000000]> pdg  # Decompile
```

**Sources:** [README.md:14-21](), [README.md:90-91]()

### Manual Build with Meson

Meson provides a modern, cross-platform build system with good Windows support:

```bash
# Clone repository and submodules
git clone --recurse-submodules https://github.com/radareorg/r2ghidra.git
cd r2ghidra

# Configure build
meson setup b

# Compile
meson compile -C b

# Install to system location (requires root)
meson install -C b

# Or install to user location
meson install -C b --destdir ~/.local/share/radare2
```

**Build Configuration:**

The `meson.build` file defines key build parameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `version` | 6.0.2 | Plugin version |
| `c_std` | c11 | C standard version |
| `cpp_std` | c++14 | C++ standard version |
| `r2_plugdir` | Auto-detected | Plugin installation directory |

The build system auto-detects the radare2 plugin directory using:
```bash
radare2 -HR2_LIBR_PLUGINS
```

If detection fails, it defaults to `${PREFIX}/lib/radare2/plugins`.

**Sources:** [README.md:122-130](), [meson.build:1-36](), [meson.build:69-76]()

### Manual Build with ACR/Make

The ACR/Make build system provides traditional autoconf-style configuration:

```bash
# Clone repository
git clone --recurse-submodules https://github.com/radareorg/r2ghidra.git
cd r2ghidra

# Optional: Download dependencies offline
./preconfigure

# Configure with radare2 prefix
./configure --prefix=$(r2 -H R2_PREFIX)

# Build
make -j$(nproc)

# Install system-wide
make install

# Or install to user directory
make user-install
```

**Configuration Detection:**

The `configure` script automatically detects:
- Build/host/target system types
- C++ compiler (CXX)
- pkg-config utility
- radare2 installation paths:
  - `R2_PREFIX` - radare2 installation prefix
  - `R2_USER_PLUGINS` - user plugin directory
  - `R2_LIBR_PLUGINS` - system plugin directory

**Sources:** [README.md:110-120](), [configure.acr:1-26](), [configure:480-506]()

### Pre-built Binaries (Windows)

Pre-compiled binaries are available for Windows users:

```bash
# 1. Download latest radare2 for Windows
# From: https://github.com/radareorg/radare2/releases

# 2. Identify plugin directory
r2.exe -hh | findstr R2_USER_PLUGINS

# 3. Download r2ghidra Windows release
# From: https://github.com/radareorg/r2ghidra/releases

# 4. Extract core_r2ghidra.dll to R2_USER_PLUGINS directory

# 5. Verify installation
r2.exe /path/to/binary.exe
[0x00000000]> pdg?
```

**Sources:** [README.md:92-104]()

---

## Platform-Specific Setup

### Dependencies

All platforms require:

| Dependency | Purpose | Detection Method |
|------------|---------|------------------|
| radare2 | Host framework | `pkg-config r_core` |
| pkg-config | Build configuration | `which pkg-config` |
| C++ compiler | Compilation | g++/clang++/MSVC |
| C compiler | Plugin wrappers | gcc/clang/MSVC |
| git | Submodule checkout | `which git` |
| patch | Applying patches | `which patch` |

**Radare2 Development Headers:**

The build requires radare2 development headers. Installation varies by distribution:

```bash
# Debian/Ubuntu
sudo apt install radare2 libradare2-dev

# Fedora/RHEL
sudo dnf install radare2 radare2-devel

# Arch Linux
sudo pacman -S radare2

# macOS (Homebrew)
brew install radare2

# From source (always includes headers)
git clone https://github.com/radareorg/radare2
cd radare2
sys/install.sh
```

**Sources:** [README.md:23-34](), [configure.acr:5-11]()

### Windows

Windows builds require Visual Studio and use Meson as the build system:

```cmd
REM Install prerequisites
REM - Visual Studio 2019 or later
REM - Git for Windows
REM - radare2 for Windows

REM Clone repository
git clone --recurse-submodules https://github.com/radareorg/r2ghidra.git
cd r2ghidra

REM Run preconfigure (sets up VS environment)
preconfigure.bat

REM Configure build
configure.bat

REM Build and package
make.bat
```

**MSVC-Specific Configuration:**

The Meson build detects MSVC and applies Windows-specific settings:

```cpp
// Preprocessor definitions added (meson.build:44-46)
-D_WINDOWS
-D_WIN32
-DZLIB_WINAPI
```

**Library Search Paths:**

```
radare2\lib
C:\radare2\lib
```

The build links against these radare2 libraries:
- r_core, r_io, r_bin, r_cons, r_asm
- r_esil, r_arch, r_flag, r_reg
- r_util, r_anal, r_config

**Sources:** [README.md:132-140](), [meson.build:39-64]()

### macOS

macOS builds work with both native clang and Homebrew gcc:

```bash
# Install Xcode Command Line Tools
xcode-select --install

# Install radare2 via Homebrew
brew install radare2

# Build r2ghidra
git clone --recurse-submodules https://github.com/radareorg/r2ghidra.git
cd r2ghidra
meson setup b
meson compile -C b
meson install -C b
```

**Code Signing:**

On macOS, plugin libraries must be code-signed. The Makefile automatically signs libraries after compilation:

```bash
# Automatic signing during build
codesign -f -s - *.dylib
```

This occurs during the `sign` target invocation.

**Sources:** [README.md:38-44](), [src/Makefile:91-96]()

### Linux

Linux systems use standard build procedures. Distribution-specific package names vary:

```bash
# Debian/Ubuntu
sudo apt install build-essential pkg-config git \
                 radare2 libradare2-dev meson ninja-build

# Fedora/RHEL
sudo dnf install gcc-c++ pkgconfig git \
                 radare2 radare2-devel meson ninja-build

# Arch Linux
sudo pacman -S base-devel git radare2 meson ninja

# Build
git clone --recurse-submodules https://github.com/radareorg/r2ghidra.git
cd r2ghidra
meson setup b
meson compile -C b
sudo meson install -C b
```

**Termux (Android):**

r2ghidra also works on Android via Termux:

```bash
pkg install radare2 clang git
git clone --recurse-submodules https://github.com/radareorg/r2ghidra.git
cd r2ghidra
meson setup b
meson compile -C b
meson install -C b
```

**Sources:** [README.md:38-44]()

---

## Configuration Options

### SLEIGHHOME Directory

The `SLEIGHHOME` directory contains Ghidra's processor specification files required for decompilation. This directory must contain compiled Sleigh files (`*.sla`) and associated language specification files.

**Directory Structure:**

```
SLEIGHHOME/
├── *.sla          # Compiled Sleigh processor specs
├── *.lspec        # Language specifications
├── *.pspec        # Processor specifications
├── *.cspec        # Compiler specifications
└── *.ldefs        # Language definition indices
```

**Configuration Methods:**

```bash
# 1. Set via radare2 config variable
e r2ghidra.sleighhome=/path/to/sleigh

# 2. Compile-time default (set during build)
# In src/Makefile:43
-DR2GHIDRA_SLEIGHHOME_DEFAULT=\"$(R2_USER_PLUGINS)/r2ghidra_sleigh\"

# 3. Environment variable (if needed)
export SLEIGHHOME=/path/to/sleigh
```

**Automatic Setup:**

r2pm and manual installation automatically configure SLEIGHHOME:

```bash
# Default user installation path
~/.local/share/radare2/plugins/r2ghidra_sleigh/

# System installation path
/usr/lib/radare2/plugins/r2ghidra_sleigh/
```

**Sources:** [README.md:84-86](), [src/Makefile:43]()

### Runtime Configuration Variables

r2ghidra behavior is controlled through radare2 configuration variables in the `r2ghidra.*` namespace:

```mermaid
graph LR
    subgraph "Output Formatting"
        Casts["r2ghidra.casts<br/>Show type casts"]
        CmtCpp["r2ghidra.cmt.cpp<br/>C++ comment style"]
        CmtIndent["r2ghidra.cmt.indent<br/>Comment indentation"]
        Indent["r2ghidra.indent<br/>Code indent increment"]
        LineLen["r2ghidra.linelen<br/>Max line length"]
    end
    
    subgraph "Decompiler Behavior"
        Lang["r2ghidra.lang<br/>Override Sleigh ID"]
        MaxImplRef["r2ghidra.maximplref<br/>Max expression refs"]
        RawPtr["r2ghidra.rawptr<br/>Show raw addresses"]
        RoProp["r2ghidra.roprop<br/>Constant propagation"]
    end
    
    subgraph "System Configuration"
        SleighHome["r2ghidra.sleighhome<br/>Processor specs path"]
        Timeout["r2ghidra.timeout<br/>Decompilation timeout"]
        Verbose["r2ghidra.verbose<br/>Warning messages"]
    end
```

**Configuration Variable Reference:**

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `r2ghidra.casts` | bool | true | Display type casts in output |
| `r2ghidra.cmt.cpp` | bool | false | Use C++ (`//`) vs C (`/* */`) comments |
| `r2ghidra.cmt.indent` | int | 4 | Spaces before comments |
| `r2ghidra.indent` | int | 4 | Spaces per indentation level |
| `r2ghidra.lang` | string | auto | Override Sleigh language ID (e.g., `x86:LE:32:default`) |
| `r2ghidra.linelen` | int | 120 | Maximum line length before wrapping |
| `r2ghidra.maximplref` | int | 2 | Max refs before creating explicit variable |
| `r2ghidra.rawptr` | bool | false | Show unknown globals as addresses vs variables |
| `r2ghidra.roprop` | int | 0 | Read-only constant propagation level (0-4) |
| `r2ghidra.sleighhome` | string | auto | Path to Sleigh processor specifications |
| `r2ghidra.timeout` | int | 0 | Kill decompilation after N seconds (0=disabled) |
| `r2ghidra.verbose` | bool | false | Show detailed warning messages |

**Usage Examples:**

```bash
# View all r2ghidra configuration
[0x00000000]> e?r2ghidra.

# Enable verbose output for debugging
[0x00000000]> e r2ghidra.verbose=true

# Force specific architecture
[0x00000000]> e r2ghidra.lang=ARM:LE:32:v8

# Adjust output formatting
[0x00000000]> e r2ghidra.indent=2
[0x00000000]> e r2ghidra.linelen=80
[0x00000000]> e r2ghidra.cmt.cpp=true

# Set custom SLEIGHHOME
[0x00000000]> e r2ghidra.sleighhome=/opt/ghidra/processors

# Enable aggressive constant propagation
[0x00000000]> e r2ghidra.roprop=4
```

**Sources:** [README.md:66-82]()

---

## Installation Verification

After installation, verify r2ghidra functionality:

```bash
# 1. Check plugin is loaded
r2 -
[0x00000000]> pdg?
Usage: pdg  # Native Ghidra decompiler plugin
| pdg           # Decompile current function
| pdga          # Side by side disasm and decompilation
| pdgj          # Dump JSON output
| pdgx          # Dump XML output
| pdgsd N       # Disassemble N instructions with Sleigh
| pdgs          # Display loaded Sleigh Languages
| pdgss         # Display auto-matched Sleigh Language ID
| pdgp          # Enable Sleigh-based plugins

# 2. Check Sleigh languages available
[0x00000000]> pdgs
Available Sleigh Languages:
  x86:LE:32:default
  x86:LE:64:default
  ARM:LE:32:v8
  ...

# 3. Test basic decompilation
[0x00000000]> o /bin/ls
[0x00000000]> aaa
[0x00000000]> s main
[0x00000000]> pdg

# 4. Check configuration
[0x00000000]> e r2ghidra.sleighhome
/home/user/.local/share/radare2/plugins/r2ghidra_sleigh
```

**Common Issues:**

| Symptom | Cause | Solution |
|---------|-------|----------|
| `pdg` command not found | Plugin not installed | Verify plugin in `R2_USER_PLUGINS` |
| No Sleigh languages | SLEIGHHOME not set | Set `r2ghidra.sleighhome` |
| Decompilation fails | Unsupported architecture | Check `pdgss` for matched language |
| Build errors | Missing dependencies | Install radare2-dev packages |

**Sources:** [README.md:46-64](), [README.md:98-104]()

---

## Directory Structure Post-Installation

```mermaid
graph TB
    subgraph "User Installation"
        UserBase["~/.local/share/radare2/plugins/"]
        UserPlugin["core_r2ghidra.so"]
        UserSleigh["r2ghidra_sleigh/"]
    end
    
    subgraph "System Installation"
        SysBase["/usr/lib/radare2/plugins/"]
        SysPlugin["core_r2ghidra.so"]
        SysSleigh["r2ghidra_sleigh/"]
    end
    
    subgraph "Sleigh Files"
        SLA["*.sla<br/>Compiled specs"]
        LSPEC["*.lspec<br/>Language specs"]
        PSPEC["*.pspec<br/>Processor specs"]
        CSPEC["*.cspec<br/>Compiler specs"]
        LDEFS["*.ldefs<br/>Language definitions"]
    end
    
    UserBase --> UserPlugin
    UserBase --> UserSleigh
    SysBase --> SysPlugin
    SysBase --> SysSleigh
    
    UserSleigh --> SLA
    UserSleigh --> LSPEC
    UserSleigh --> PSPEC
    UserSleigh --> CSPEC
    UserSleigh --> LDEFS
    
    SysSleigh --> SLA
    SysSleigh --> LSPEC
    SysSleigh --> PSPEC
    SysSleigh --> CSPEC
    SysSleigh --> LDEFS
```

**File Locations:**

```bash
# User installation
~/.local/share/radare2/plugins/core_r2ghidra.so
~/.local/share/radare2/plugins/r2ghidra_sleigh/

# System installation
/usr/lib/radare2/plugins/core_r2ghidra.so
/usr/lib/radare2/plugins/r2ghidra_sleigh/

# Query actual paths
r2 -H R2_USER_PLUGINS
r2 -H R2_LIBR_PLUGINS
```

**Sources:** [meson.build:30-36](), [configure.acr:18-20](), [src/Makefile:101-123]()

---

