<!-- source: DeepWiki mcp.deepwiki.com · repo omnetpp/omnetpp · page 3 Build System and Environment Setup · fetched 2026-11-22 -->

# Build System and Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [Makefile.inc.in](Makefile.inc.in)
- [configure](configure)
- [configure.in](configure.in)
- [configure.user.dist](configure.user.dist)
- [include/omnetpp.h](include/omnetpp.h)
- [releng/build-omnetpp-ide-linux](releng/build-omnetpp-ide-linux)
- [releng/makedist-core](releng/makedist-core)
- [releng/makedist-linux.aarch64](releng/makedist-linux.aarch64)
- [releng/makedist-linux.x86_64](releng/makedist-linux.x86_64)
- [releng/makedist-macos.aarch64](releng/makedist-macos.aarch64)
- [releng/makedist-macos.x86_64](releng/makedist-macos.x86_64)
- [releng/makedist-win32.x86_64](releng/makedist-win32.x86_64)
- [releng/overlay/win32.x86_64/install_vcenv.sh](releng/overlay/win32.x86_64/install_vcenv.sh)
- [releng/overlay/win32.x86_64/mingwenv.cmd](releng/overlay/win32.x86_64/mingwenv.cmd)
- [releng/overlay/win32.x86_64/opp_shell.cmd](releng/overlay/win32.x86_64/opp_shell.cmd)
- [releng/overlay/win32.x86_64/tools/win32.x86_64/dev/mqueue/.empty](releng/overlay/win32.x86_64/tools/win32.x86_64/dev/mqueue/.empty)
- [releng/overlay/win32.x86_64/tools/win32.x86_64/dev/shm/.empty](releng/overlay/win32.x86_64/tools/win32.x86_64/dev/shm/.empty)
- [releng/overlay/win32.x86_64/tools/win32.x86_64/etc/profile.d/omnetpp.sh](releng/overlay/win32.x86_64/tools/win32.x86_64/etc/profile.d/omnetpp.sh)
- [releng/overlay/win32.x86_64/vcenv.cmd](releng/overlay/win32.x86_64/vcenv.cmd)
- [releng/overlay/win32.x86_64/vcpkg.json](releng/overlay/win32.x86_64/vcpkg.json)
- [src/cmdenv/Makefile](src/cmdenv/Makefile)
- [src/common/Makefile](src/common/Makefile)
- [src/envir/Makefile](src/envir/Makefile)
- [src/eventlog/Makefile](src/eventlog/Makefile)
- [src/layout/Makefile](src/layout/Makefile)
- [src/nedxml/Makefile](src/nedxml/Makefile)
- [src/qtenv/Makefile](src/qtenv/Makefile)
- [src/scave/Makefile](src/scave/Makefile)
- [src/sim/Makefile](src/sim/Makefile)
- [src/utils/Makefile](src/utils/Makefile)
- [src/utils/opp_makemake](src/utils/opp_makemake)
- [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/Makefile.TEMPLATE](ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/Makefile.TEMPLATE)

</details>



The OMNeT++ build system and environment setup encompass the entire lifecycle of preparing, configuring, building, and distributing the simulation framework. This includes dependency management, cross-platform configuration, compilation, and packaging for multiple operating systems (Linux, macOS, Windows) and architectures (x86_64, aarch64).

This page provides an overview of the build infrastructure. Detailed information is available in the following subsections:
- **[Configuration and Cross-Platform Building](#3.1)** — The autoconf-based configuration system and platform-specific build settings.
- **[Environment Setup (setenv, install.sh)](#3.2)** — The `setenv` script, `install.sh` dependency management, and NixOS integration.
- **[Distribution and Packaging](#3.3)** — Creating platform-specific distribution packages and Docker-based builds.

## Overview of the Build and Deployment Pipeline

The OMNeT++ build and deployment process involves multiple interconnected steps, from initial environment setup through distribution creation. The system relies on GNU Autoconf to generate a central `Makefile.inc` which is then consumed by both the framework's internal Makefiles and user-generated project Makefiles.

**Complete Build and Deployment Pipeline**

```mermaid
graph TD
    subgraph "1_Environment_Setup" ["1. Environment Setup"]
        ENV_A["setenv_script"]
        ENV_B["install_sh"]
        ENV_C["configure_user"]
    end
    
    subgraph "2_Configuration" ["2. Configuration"]
        CONF_A["configure_script_autoconf"]
        CONF_B["Makefile_inc_platform_settings"]
    end
    
    subgraph "3_Compilation" ["3. Compilation"]
        BUILD_A["Component_Makefiles"]
        BUILD_B["opp_makemake_model_builds"]
        BUILD_C["Libraries_and_Executables"]
    end
    
    subgraph "4_Distribution" ["4. Distribution"]
        DIST_A["makedist_scripts"]
        DIST_B["Platform_specific_packages"]
    end
    
    ENV_A -->|"sets_PATH_PYTHONPATH"| CONF_A
    ENV_B -->|"installs_dependencies"| CONF_A
    ENV_C -->|"user_overrides"| CONF_A
    CONF_A -->|"generates"| CONF_B
    CONF_B -->|"included_by"| BUILD_A
    CONF_B -->|"included_by"| BUILD_B
    BUILD_A -->|"produces"| BUILD_C
    BUILD_B -->|"produces"| BUILD_C
    BUILD_C -->|"packaged_by"| DIST_A
    DIST_A -->|"creates"| DIST_B
```

Sources: [configure.in:6-147](), [Makefile.inc.in:1-71](), [src/utils/opp_makemake:22-54]()

## Environment Setup: setenv and install.sh

Before building OMNeT++, the shell environment must be configured to include the framework's binaries and Python modules.

### The setenv Script
The `setenv` script is the primary tool for shell configuration. It sets critical environment variables such as `PATH`, `PYTHONPATH`, and `OMNETPP_ROOT_DIR`. The configuration process explicitly checks if these variables are correctly set before allowing `configure` to proceed [configure.in:129-135]().

### The install.sh Script
The `install.sh` script automates dependency management. It identifies the host Linux distribution or macOS environment and uses the native package manager (e.g., `apt`, `dnf`, `brew`) to install required development tools and libraries. For details, see [Environment Setup (setenv, install.sh)](#3.2).

Sources: [configure.in:129-135]()

## Configuration: autoconf and Platform Detection

The configuration system is built on `autoconf` [configure.in:6-18]() and generates the `Makefile.inc` file which defines the build environment for the entire project.

**Configuration Architecture**

```mermaid
graph LR
    subgraph "Input_Files" ["Input Files"]
        IN_A["configure.in"]
        IN_B["configure.user"]
    end
    
    subgraph "Configuration_Process" ["Configuration Process"]
        PROC_A["autoconf"]
        PROC_B["configure_script"]
    end
    
    subgraph "Platform_Detection" ["Platform Detection"]
        PLAT_A["Detect_host_linux_macos_win32"]
        PLAT_B["Detect_arch_x86_64_aarch64"]
        PLAT_C["Find_compilers_clang_gcc"]
        PLAT_D["Check_libraries_Qt_libxml2"]
    end
    
    subgraph "Output" ["Output"]
        OUT_A["Makefile.inc"]
        OUT_B["Platform_specific_variables"]
    end
    
    IN_A -->|"generates"| PROC_A
    PROC_A --> PROC_B
    IN_B -->|"user_settings"| PROC_B
    PROC_B --> PLAT_A
    PROC_B --> PLAT_B
    PROC_B --> PLAT_C
    PROC_B --> PLAT_D
    PLAT_A --> OUT_A
    PLAT_B --> OUT_A
    PLAT_C --> OUT_A
    PLAT_D --> OUT_A
    OUT_A -->|"defines"| OUT_B
```

Sources: [configure.in:112-160](), [configure.user.dist:1-63](), [Makefile.inc.in:130-174]()

### Makefile.inc: Central Build Configuration
The `Makefile.inc` file (generated from `Makefile.inc.in`) contains all platform-specific settings. It defines the compilers (`CC`, `CXX`), flags (`CFLAGS`, `LDFLAGS`), and enabled features (`WITH_QTENV`, `WITH_OSG`, `WITH_PYTHON`) [Makefile.inc.in:14-23](). It also manages different build modes (debug, release, sanitize, coverage, profile) by appending suffixes like `_dbg` or `_sanitize` to library names via the `$D` variable [Makefile.inc.in:42-65](). For details, see [Configuration and Cross-Platform Building](#3.1).

Sources: [Makefile.inc.in:1-215](), [configure.user.dist:21-32]()

## Compilation: Component Builds and opp_makemake

OMNeT++ compilation involves building the framework libraries and then using those libraries to build simulation models.

### Framework Component Libraries
The framework is composed of several core C++ libraries, each with its own `Makefile` that includes the global `Makefile.inc` [src/sim/Makefile:5-6]().

| Library | Directory | Key Components |
| :--- | :--- | :--- |
| `liboppsim` | `src/sim` | Simulation kernel, `cSimulation`, `cModule` [src/sim/Makefile:11-55]() |
| `liboppcommon` | `src/common` | Expression engine, unit conversion, `sqlite3` [src/common/Makefile:11-44]() |
| `liboppenvir` | `src/envir` | Environment base, ini file reader, `opp_run` [src/envir/Makefile:12-59]() |
| `liboppscave` | `src/scave` | Result file management, vector/scalar loaders [src/scave/Makefile:11-48]() |
| `liboppqtenv` | `src/qtenv` | Qt GUI environment and rendering [src/qtenv/Makefile:1-12]() |

### User Model Compilation with opp_makemake
For simulation models, the `opp_makemake` tool generates Makefiles automatically. This Python script analyzes the source directory and creates rules for compiling `.cc` files, generating code from `.msg` files using `opp_msgtool` (via the `MSGC` variable), and linking against the required OMNeT++ libraries [src/utils/opp_makemake:22-54](). It supports features like deep directory scanning (`--deep`), shared library creation (`-s`), and custom makefile fragments (`-i`) [src/utils/opp_makemake:34-52]().

Sources: [src/utils/opp_makemake:1-61](), [ui/org.omnetpp.cdt/src/org/omnetpp/cdt/build/Makefile.TEMPLATE:1-150]()

## Distribution and Packaging

The distribution process involves packaging the compiled binaries, the Eclipse-based IDE, and documentation into platform-specific installers or archives. The framework includes scripts in the `releng/` directory (e.g., `releng/build-omnetpp-ide-linux`) to handle creation of distribution packages for release [Makefile:116-121](). Platform-specific packaging scripts like `releng/makedist-win32.x86_64`, `releng/makedist-macos.x86_64`, `releng/makedist-macos.aarch64`, `releng/makedist-linux.x86_64`, and `releng/makedist-linux.aarch64` handle the final assembly for different operating systems and architectures. For details, see [Distribution and Packaging](#3.3).

Sources: [Makefile:116-121](), [releng/build-omnetpp-ide-linux:1-10](), [releng/makedist-win32.x86_64:1-10](), [releng/makedist-macos.x86_64:1-10](), [releng/makedist-macos.aarch64:1-10](), [releng/makedist-linux.x86_64:1-10](), [releng/makedist-linux.aarch64:1-10]()

## Summary of Tools

| Tool | Language | Purpose |
| :--- | :--- | :--- |
| `configure` | Shell | Autoconf script for system detection and `Makefile.inc` generation. [configure:1-132]() |
| `opp_makemake` | Python | Makefile generator for OMNeT++ simulation projects. [src/utils/opp_makemake:1-21]() |
| `MSGC` | C++ | Message compiler tool (often `opp_msgtool`) that generates C++ classes from `.msg` files. [src/sim/Makefile:170-174]() |
| `NEDTOOL` | C++ | Utility for processing and validating NED files. [Makefile.inc.in:159-159]() |

Sources: [configure:1-132](), [src/utils/opp_makemake:1-21](), [src/sim/Makefile:170-174](), [Makefile.inc.in:159-159]()

---

