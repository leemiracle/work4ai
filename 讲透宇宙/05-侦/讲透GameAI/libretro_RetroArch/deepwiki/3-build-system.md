<!-- source: DeepWiki mcp.deepwiki.com · repo libretro/RetroArch · page 3 Build System · fetched 2026-11-12 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitlab-ci.yml
- Makefile
- Makefile.common
- Makefile.dingux
- Makefile.lfx000
- Makefile.libnx
- Makefile.msvc
- Makefile.orbis
- Makefile.rg350
- Makefile.rg350_odbeta
- Makefile.win
- configure
- griffin/griffin.c
- qb/config.comp.sh
- qb/config.libs.sh
- qb/config.moc.sh
- qb/config.params.sh
- qb/qb.comp.sh
- qb/qb.init.sh
- qb/qb.libs.sh
- qb/qb.make.sh
- qb/qb.moc.sh
- qb/qb.params.sh
- qb/qb.system.sh

</details>



## Overview

The RetroArch build system is a custom shell-based configure-and-make infrastructure designed to support cross-platform compilation across numerous operating systems and hardware configurations. The build system automatically detects available libraries, compiler capabilities, and platform features, then generates appropriate configuration files for compilation.

This page documents the build process orchestration and compilation configuration. For platform-specific implementation details, see [Platform-Specific Implementations](#8). For individual driver compilation, see [Driver Architecture](#4).

## Build System Architecture

The build system consists of three main layers: the **qb (quickbuild) configure system**, **Makefile infrastructure**, and **conditional compilation logic**.

```mermaid
graph TB
    User[Developer/User]
    Configure["configure script<br/>(qb/qb.*.sh)"]
    ConfigMk["config.mk<br/>(Makefile variables)"]
    ConfigH["config.h<br/>(C preprocessor defines)"]
    Makefile["Makefile<br/>(Build orchestration)"]
    MakefileCommon["Makefile.common<br/>(Conditional OBJ lists)"]
    Griffin["griffin/*.c<br/>(Unity builds)"]
    Compilation["Compilation Process"]
    
    User -->|"./configure --enable-X"| Configure
    Configure -->|generates| ConfigMk
    Configure -->|generates| ConfigH
    ConfigMk -->|included by| Makefile
    ConfigH -->|"#include config.h"| Compilation
    Makefile -->|includes| MakefileCommon
    MakefileCommon -->|"ifeq (HAVE_X, 1)"| Compilation
    Griffin -->|"optional unity build"| Compilation
    
    subgraph "qb System Components"
        QbInit["qb.init.sh<br/>Utility functions"]
        QbParams["qb.params.sh<br/>Parse arguments"]
        QbSystem["qb.system.sh<br/>OS detection"]
        QbComp["qb.comp.sh<br/>Compiler detection"]
        QbLibs["qb.libs.sh<br/>Library checking"]
        QbMoc["qb.moc.sh<br/>Qt MOC detection"]
        QbMake["qb.make.sh<br/>Generate configs"]
        
        Configure -.includes.-> QbInit
        Configure -.includes.-> QbParams
        Configure -.includes.-> QbSystem
        Configure -.includes.-> QbComp
        Configure -.includes.-> QbLibs
        Configure -.includes.-> QbMoc
        Configure -.includes.-> QbMake
    end
    
    subgraph "Configuration Libraries"
        ConfigLibs["config.libs.sh<br/>Feature detection"]
        ConfigParams["config.params.sh<br/>Default values"]
        ConfigComp["config.comp.sh<br/>Language settings"]
        ConfigMoc["config.moc.sh<br/>Qt configuration"]
        
        QbLibs -.sources.-> ConfigLibs
        QbParams -.sources.-> ConfigParams
        QbComp -.sources.-> ConfigComp
        QbMoc -.sources.-> ConfigMoc
    end
```
**Sources:** [configure:1-17](), [qb/qb.libs.sh:1-50](), [qb/qb.params.sh:1-165](), [Makefile:1-11]()

## Configure Script Execution Flow

The `configure` script (located at `configure`) is the entry point for setting up the build environment. It orchestrates a series of shell scripts (`qb/*.sh`) to detect system capabilities, compilers, and libraries. This process populates `HAVE_*` variables which determine the final build configuration.

```mermaid
sequenceDiagram
    participant User
    participant configure
    participant qb.params.sh
    participant qb.system.sh
    participant qb.comp.sh
    participant qb.libs.sh
    participant config.mk
    participant config.h
    
    User->>configure: ./configure --enable-vulkan --disable-qt
    configure->>qb.params.sh: parse_input()
    qb.params.sh->>qb.params.sh: Set USER_VULKAN=yes, USER_QT=no (from qb/config.params.sh)
    qb.params.sh-->>configure: Parsed options
    
    configure->>qb.system.sh: Detect OS
    qb.system.sh->>qb.system.sh: uname -s, check CROSS_COMPILE (from qb/qb.system.sh)
    qb.system.sh-->>configure: OS=Linux/Win32/Darwin/etc
    
    configure->>qb.comp.sh: Check compilers
    qb.comp.sh->>qb.comp.sh: test_compiler(CC, CXX) (from qb/qb.comp.sh)
    qb.comp.sh->>qb.comp.sh: Compile test programs (.tmp.c, .tmp.cxx)
    qb.comp.sh-->>configure: CC=gcc, CXX=g++, HAVE_CC=yes
    
    configure->>qb.libs.sh: Check libraries
    loop For each feature defined in qb/config.libs.sh
        qb.libs.sh->>qb.libs.sh: check_pkgconf() or check_lib()
        qb.libs.sh->>qb.libs.sh: Compile test program with -lvulkan (if applicable)
        qb.libs.sh->>qb.libs.sh: Set HAVE_VULKAN=yes/no
    end
    qb.libs.sh-->>configure: All HAVE_* variables set
    
    configure->>config.mk: create_config_make() (from qb/qb.make.sh)
    config.mk-->>configure: HAVE_VULKAN = 1, VULKAN_LIBS = -lvulkan
    
    configure->>config.h: create_config_header() (from qb/qb.make.sh)
    config.h-->>configure: #define HAVE_VULKAN 1
```
The `configure` script is a shell script that sources various `qb/*.sh` files to perform its tasks. For a detailed breakdown of how features are detected and `config.h`/`config.mk` are generated, see [Configure Script and Feature Detection](#3.1).
**Sources:** [configure:1-17](), [qb/qb.params.sh:89-165](), [qb/qb.libs.sh:207-267]()

## Feature Detection System

The `qb/` scripts are responsible for detecting system capabilities, available libraries, and compiler features. This detection process populates `HAVE_*` variables, which are then used for conditional compilation.

### Library Detection Functions

The `qb` system provides multiple functions for detecting libraries and capabilities:

| Function | Purpose | Detection Method |
|----------|---------|------------------|
| `check_pkgconf` | Find library via pkg-config | Queries `pkg-config --modversion` [qb/qb.libs.sh:207-267]() |
| `check_lib` | Direct library compilation test | Links test program with library [qb/qb.libs.sh:145-205]() |
| `check_header` | Check for header existence | Compiles include directive [qb/qb.libs.sh:269-299]() |
| `check_enabled` | Conditional feature enable | Checks dependency satisfaction [qb/qb.libs.sh:60-89]() |
| `check_platform` | Platform-specific feature | Validates OS compatibility [qb/qb.libs.sh:96-133]() |

For a detailed explanation of these functions and the `HAVE_` macro generation, see [Configure Script and Feature Detection](#3.1).
**Sources:** [qb/qb.libs.sh:60-299]()

## Configuration Output Files

The `configure` script generates two primary output files that drive the compilation process: `config.h` and `config.mk`.

### config.h Generation

The `config.h` header file contains preprocessor defines for all detected features. These `#define` statements are used throughout the C/C++ codebase for conditional compilation. The generation logic handles C89 compatibility by wrapping modern features in version checks, controlled by `C89_*` variables.
**Sources:** [qb/qb.libs.sh:385-429](), [qb/config.params.sh:1-160]()

### config.mk Generation

The `config.mk` file provides Makefile variables such as `CC`, `CFLAGS`, and `HAVE_*` toggles, allowing the main `Makefile` to include these settings. This file acts as an interface between the `configure` script's detections and the `make` utility.
**Sources:** [qb/qb.libs.sh:431-502](), [Makefile:11-11]()

## Makefile Structure

The core compilation logic is managed by a set of Makefiles, primarily `Makefile` and `Makefile.common`, along with platform-specific Makefiles.

### Main Makefile Components

```mermaid
graph LR
    Makefile["Makefile"]
    ConfigMk["config.mk<br/>(generated)"]
    MakefileCommon["Makefile.common"]
    ObjFiles["Object Files<br/>$(OBJDIR)/%.o"]
    Target["$(TARGET)<br/>(retroarch binary)"]
    
    Makefile -->|include| ConfigMk
    Makefile -->|include| MakefileCommon
    MakefileCommon -->|"OBJ += ..."| ObjFiles
    ConfigMk -->|"HAVE_* variables"| MakefileCommon
    MakefileCommon -->|"ifeq (HAVE_X, 1)"| ObjFiles
    ObjFiles -->|linked into| Target
    
    subgraph "Compilation Rules"
        CRule["$(OBJDIR)/%.o: %.c"]
        CxxRule["$(OBJDIR)/%.o: %.cpp"]
        ObjcRule["$(OBJDIR)/%.o: %.m"]
    end
    
    Makefile -.defines.-> CRule
    Makefile -.defines.-> CxxRule
    Makefile -.defines.-> ObjcRule
```
**Sources:** [Makefile:11-73](), [Makefile:254-268]()

### Build Variables and Flags

The `Makefile` sets up compilation variables based on detected features and debug mode:

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `TARGET` | Output binary name | `retroarch` or `retroarch_angle` [Makefile:18-22]() |
| `OBJDIR` | Object file directory | `obj-unix/release` or `obj-unix/debug` [Makefile:40-49]() |
| `DEF_FLAGS` | Default compiler flags | `-Wall -Wsign-compare -I.` [Makefile.common:7-16]() |
| `DEFINES` | Preprocessor defines | `-DHAVE_CONFIG_H -DRARCH_INTERNAL` [Makefile:28-33]() |

**Sources:** [Makefile:18-51]()

## Conditional Compilation in Makefile.common

The `Makefile.common` file is central to the build system's flexibility. It contains extensive conditional logic that dynamically constructs the list of object files (`OBJ`) and compiler flags (`DEFINES`, `LIBS`) based on the `HAVE_*` variables set by the `configure` script.

### Feature-Based Object File Selection

`Makefile.common` uses `ifeq ($(HAVE_FEATURE), 1)` directives to include or exclude source files from the build. This allows features to be compiled only when their dependencies are met and they are explicitly enabled.

```makefile
# Example of object selection from Makefile.common
ifeq ($(HAVE_NETLOGGER), 1)
   DEFINES += -DHAVE_LOGGER
   OBJ += network/net_logger.o
endif

ifeq ($(HAVE_PATCH), 1)
   DEFINES += -DHAVE_PATCH
   OBJ     += tasks/task_patch.o
   ifeq ($(HAVE_XDELTA), 1)
      DEFINES += -DHAVE_XDELTA
      OBJ     += $(LIBRETRO_COMM_DIR)/encodings/encoding_vcdiff.o
   endif
endif
```
**Sources:** [Makefile.common:118-121](), [Makefile.common:252-260]()

### Platform-Specific Compilation

`Makefile.common` also includes logic for platform-specific adjustments, such as adding framework libraries for macOS or specific object files for Linux. This ensures that the build adapts to the target operating system.

```makefile
# From Makefile.common:130-172
ifneq ($(findstring Darwin,$(OS)),)
   OSX := 1
   LIBS += -framework AppKit
   ARCHFLAGS=
   MINVERFLAGS=
   ifeq ($(shell uname -p),arm)
      MINVERFLAGS = -mmacosx-version-min=10.15 # macOS  (Metal, ARM 64bit)
   else ifeq ($(HAVE_METAL),1)
      MINVERFLAGS = -mmacosx-version-min=10.13 # macOS  (Metal, x86 64bit)
   endif
   DEF_FLAGS += $(MINVERFLAGS) $(ARCHFLAGS)
   LDFLAGS   += $(MINVERFLAGS) $(ARCHFLAGS)
else
   OSX := 0
endif

ifneq ($(findstring Linux,$(OS)),)
   LIBS += -lrt
   OBJ += input/drivers/linuxraw_input.o \
          input/common/linux_common.o \
          input/drivers_joypad/linuxraw_joypad.o
   HAVE_UNIX = 1
endif
```
For more details on how platform-specific compilation is handled, including the use of dedicated Makefiles like `Makefile.libnx` or `Makefile.orbis`, see [Platform Detection and Compilation](#3.2).
**Sources:** [Makefile.common:130-187]()

## Griffin Unity Build System

The Griffin build system provides an alternative compilation mode that combines many source files into a single translation unit for faster compilation. This strategy can significantly reduce build times by minimizing redundant header parsing and optimizing inter-file function calls.

### Griffin File Structure

The `griffin/griffin.c` file acts as a "unity build" master file. Instead of compiling each `.c` file individually, `griffin.c` directly `#include`s other `.c` files. This effectively merges them into one large source file for the compiler.

```c
// From griffin/griffin.c
#include "../verbosity.c"
#include "../compat/compat_getopt.c"
#include "../libretro-common/file/archive_file.c"
#ifdef HAVE_7ZIP
#include "../libretro-common/file/archive_file_7z.c"
#endif
```
When `GRIFFIN_BUILD` is enabled (e.g., in `Makefile.msvc` or `Makefile.orbis`), the build system compiles `griffin/griffin.c` and potentially `griffin/griffin_cpp.o` instead of the individual object files. This is particularly useful for platforms with slower I/O or compilers that benefit from larger translation units.
**Sources:** [griffin/griffin.c:76-219](), [Makefile.msvc:3-4](), [Makefile.msvc:187-189](), [Makefile.orbis:3-4](), [Makefile.orbis:34-42]()

## Git Version Integration

The build system automatically incorporates the current Git commit hash into the compiled binary for version identification. It checks for a `.git/index` to determine if it's building within a Git repository. To optimize builds, it caches the Git version in `git-version.cache` and only triggers a recompilation of `version_git.c` if the commit hash changes. This ensures that the version information is always up-to-date without unnecessary rebuilds.
**Sources:** [Makefile.common:206-232]()

## Summary

The RetroArch build system consists of:

1.  **qb configure system**: Shell-based feature detection generating `config.mk` and `config.h`. For details, see [Configure Script and Feature Detection](#3.1).
2.  **Makefile.common**: Conditional logic building the object file list based on `HAVE_*` variables.
3.  **Main Makefile**: Compilation rules, flags management, and installation targets.
4.  **Griffin unity builds**: Optional single-translation-unit compilation for faster builds.
5.  **Platform-specific logic**: Handles OS and architecture differences (e.g., macOS versioning, Linux drivers). For details, see [Platform Detection and Compilation](#3.2).
**Sources:** [configure:1-17](), [Makefile:1-11](), [Makefile.common:1-255](), [griffin/griffin.c:1-219]()

---

