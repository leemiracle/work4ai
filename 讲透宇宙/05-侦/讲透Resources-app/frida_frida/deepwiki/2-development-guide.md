<!-- source: DeepWiki mcp.deepwiki.com · repo frida/frida · page 2 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BSDmakefile](BSDmakefile)
- [Makefile](Makefile)
- [README.md](README.md)
- [configure](configure)
- [configure.bat](configure.bat)
- [make.bat](make.bat)
- [tools/ensure-submodules.py](tools/ensure-submodules.py)

</details>



## Purpose and Scope

This guide provides an overview of the development process for contributors working on the Frida codebase itself. It covers the build system, dependency management, and general project organization at a high level.

For detailed build instructions including platform-specific requirements and configuration options, see [Building from Source](#2.1). For in-depth information about how dependencies are managed through submodules and wrap files, see [Dependency Management](#2.2). For understanding the repository structure and directory layout, see [Project Structure](#2.3).

If you are looking to *use* Frida for instrumentation rather than develop Frida itself, refer to [Installation](#1.2) for installing prebuilt binaries.

**Sources:** [README.md:1-28]()

## Prerequisites

Developers working on Frida need the following tools installed:

| Tool | Purpose | Version Notes |
|------|---------|---------------|
| Python 3 | Build system orchestration | Python 3.6+ recommended |
| Git | Version control and submodule management | Required for submodule operations |
| Make | Build entry point (Unix/Linux) | GNU Make or BSD Make |
| C/C++ Compiler | Native code compilation | Platform-specific (GCC, Clang, MSVC) |
| Meson | Underlying build system | Provided via `releng` submodule |

For Apple platforms (macOS, iOS, watchOS, tvOS), you additionally need:

- Xcode with command-line tools
- A valid code-signing certificate (see [Building from Source](#2.1) for details)

**Sources:** [README.md:1-59](), [Makefile:1-2]()

## Quick Start

The simplest way to build Frida from source:

```bash
git clone https://github.com/frida/frida.git
cd frida
make
```

This will automatically:
1. Check for and initialize required submodules via [tools/ensure-submodules.py]()
2. Delegate to the Python-based build system in the `releng` submodule
3. Build all components using Meson as the backend

For custom installation prefix or other build options:

```bash
./configure --prefix=/usr/local
make
```

**Sources:** [README.md:20-27](), [Makefile:1-14]()

## Build System Architecture

The Frida build system uses a multi-layered architecture that abstracts the underlying Meson build system behind Make-based entry points.

### Build Entry Point Flow

```mermaid
graph TB
    subgraph "Platform-Specific Entry Points"
        UnixMake["Makefile (Unix/Linux)"]
        BSDMake["BSDmakefile (FreeBSD)"]
        WinMake["make.bat (Windows)"]
        UnixConf["configure (Unix/Linux)"]
        WinConf["configure.bat (Windows)"]
    end
    
    subgraph "Submodule Bootstrap"
        CheckReleng{"releng/meson/meson.py exists?"}
        EnsureSub["tools/ensure-submodules.py"]
    end
    
    subgraph "Python Build Interface (releng submodule)"
        MesonMake["releng.meson_make.main()"]
        MesonConf["releng.meson_configure.main()"]
    end
    
    subgraph "Build Backend"
        Meson["Meson Build System"]
    end
    
    subgraph "Output Artifacts"
        Devkits["Development Kits<br/>frida-gum-devkit<br/>frida-gumjs-devkit<br/>frida-core-devkit"]
        Runtime["Runtime Components<br/>frida-server<br/>frida-gadget<br/>frida-portal<br/>frida-inject"]
        Bindings["Language Bindings<br/>Python wheels<br/>Node.js modules"]
    end
    
    UnixMake --> CheckReleng
    BSDMake --> |"delegates to gmake"| UnixMake
    WinMake --> CheckReleng
    UnixConf --> CheckReleng
    WinConf --> CheckReleng
    
    CheckReleng -->|No| EnsureSub
    EnsureSub --> |"initializes submodules"| CheckReleng
    
    CheckReleng -->|Yes| MesonMake
    CheckReleng -->|Yes| MesonConf
    
    UnixMake --> MesonMake
    WinMake --> MesonMake
    UnixConf --> MesonConf
    WinConf --> MesonConf
    
    MesonMake --> Meson
    MesonConf --> Meson
    
    Meson --> Devkits
    Meson --> Runtime
    Meson --> Bindings
```

**Sources:** [Makefile:1-14](), [BSDmakefile:1-7](), [make.bat:1-24](), [configure:1-14](), [configure.bat:1-23]()

### Key Build System Components

The build system consists of several layers that work together:

1. **Entry Point Layer**: Platform-specific wrappers ([Makefile](), [BSDmakefile](), [make.bat](), [configure](), [configure.bat]()) provide a consistent interface across platforms.

2. **Bootstrap Layer**: [tools/ensure-submodules.py]() ensures that required submodules are initialized before the build can proceed. It checks for the presence of [releng/meson/meson.py]() and initializes submodules if missing.

3. **Python Interface Layer**: The `releng` submodule provides two Python modules:
   - `releng.meson_make` - wraps Meson build operations
   - `releng.meson_configure` - wraps Meson configuration operations

4. **Build Backend**: Meson handles the actual compilation, linking, and artifact generation.

**Sources:** [Makefile:3-8](), [configure:7-13]()

## Build Entry Point Details

### Makefile Entry Point

The [Makefile:1-14]() serves as the primary entry point on Unix-like systems. It performs two key operations:

```makefile
PYTHON ?= $(shell which python3 >/dev/null && echo python3 || echo python)

all $(MAKECMDGOALS):
	@$(PYTHON) \
		-c "import sys; sys.path.insert(0, sys.argv[1]); from releng.meson_make import main; main()" \
		"$(shell pwd)" \
		./build \
		$(MAKECMDGOALS)
```

This delegates all targets to `releng.meson_make.main()`, passing:
- Current working directory as Python path
- `./build` as the build directory
- All make targets as arguments

The submodule check is handled via a conditional include:

```makefile
git-submodules:
	@[ ! -f releng/meson/meson.py ] && $(PYTHON) tools/ensure-submodules.py
-include git-submodules
```

**Sources:** [Makefile:1-14]()

### BSDmakefile Entry Point

FreeBSD systems use `make` which defaults to BSD Make rather than GNU Make. The [BSDmakefile:1-7]() wrapper delegates to GNU Make:

```makefile
.DEFAULT:
	@gmake ${.MAKEFLAGS} ${.TARGETS}
```

**Sources:** [BSDmakefile:1-7]()

### Windows Entry Points

Windows provides parallel `.bat` files ([make.bat](), [configure.bat]()) that replicate the Unix functionality. Both use the same pattern:

1. Set up environment variables
2. Check for [releng/meson/meson.py]()
3. Call [tools/ensure-submodules.py]() if needed
4. Delegate to the appropriate Python module in `releng`

**Sources:** [make.bat:1-24](), [configure.bat:1-23]()

## Submodule Management

Frida uses Git submodules extensively for dependency management. The [tools/ensure-submodules.py]() script automates their initialization.

### Submodule Initialization Flow

```mermaid
graph TB
    Start["Build command invoked<br/>(make, configure)"]
    CheckReleng{"releng/meson/meson.py<br/>exists?"}
    FetchReleng["git submodule update --init --depth 1 releng"]
    FetchRelengDeps["git submodule update --init --depth 1<br/>(in releng directory)"]
    CheckCore{"frida-gum/meson.build<br/>frida-core/meson.build<br/>exist?"}
    FetchCore["git submodule update --init --depth 1<br/>subprojects/frida-gum<br/>subprojects/frida-core"]
    Proceed["Proceed with build"]
    
    Start --> CheckReleng
    CheckReleng -->|No| FetchReleng
    FetchReleng --> FetchRelengDeps
    FetchRelengDeps --> CheckCore
    CheckReleng -->|Yes| CheckCore
    CheckCore -->|No| FetchCore
    FetchCore --> Proceed
    CheckCore -->|Yes| Proceed
```

**Sources:** [tools/ensure-submodules.py:1-43]()

### ensure-submodules.py Implementation

The script [tools/ensure-submodules.py:11-35]() implements a two-stage initialization:

1. **Stage 1 - releng submodule**: Checks for [releng/meson/meson.py]() and initializes the `releng` submodule if missing, including its own submodules.

2. **Stage 2 - core submodules**: Checks for [meson.build]() files in `frida-gum` and `frida-core` subprojects and initializes them if missing.

Default submodules initialized when no arguments are provided:
- `frida-gum` - Core instrumentation engine
- `frida-core` - Core infrastructure and APIs

The script uses shallow clones (`--depth 1`) to minimize download time and disk usage.

**Sources:** [tools/ensure-submodules.py:11-35]()

## Development Workflow

A typical development workflow for contributing to Frida:

```mermaid
graph TB
    Clone["git clone https://github.com/frida/frida.git"]
    Config["Optional: ./configure --prefix=..."]
    Build["make"]
    SubInit["Automatic submodule initialization<br/>(tools/ensure-submodules.py)"]
    MesonCfg["Meson configuration<br/>(releng.meson_configure)"]
    Compile["Compilation<br/>(releng.meson_make)"]
    Test["make test<br/>(Run test suite)"]
    Modify["Modify source code<br/>(in main repo or submodules)"]
    Rebuild["make<br/>(Incremental build)"]
    
    Clone --> Config
    Config --> Build
    Build --> SubInit
    SubInit --> MesonCfg
    MesonCfg --> Compile
    Compile --> Test
    Test --> Modify
    Modify --> Rebuild
    Rebuild --> Test
```

### Common Development Commands

| Command | Purpose | Notes |
|---------|---------|-------|
| `make` | Build all components | Incremental builds after first run |
| `make clean` | Remove build artifacts | Keeps configuration |
| `make distclean` | Full clean | Removes build directory |
| `./configure --prefix=/path` | Set installation prefix | Must run before `make` |
| `./configure --help` | Show all configuration options | Via `releng.meson_configure` |
| `make install` | Install built artifacts | To configured prefix |
| `make test` | Run test suite | Requires successful build |

**Sources:** [Makefile:3-8](), [README.md:20-28]()

## Platform-Specific Considerations

### Apple Platforms

Apple platforms require code signing for binaries. Developers must:

1. Create or identify an Apple Development certificate:
   ```bash
   security find-identity -v -p codesigning
   ```

2. Export certificate identifiers to environment variables before building:
   ```bash
   export MACOS_CERTID="Apple Development: user@example.com (TEAM_ID)"
   export IOS_CERTID="Apple Development: user@example.com (TEAM_ID)"
   export WATCHOS_CERTID="Apple Development: user@example.com (TEAM_ID)"
   export TVOS_CERTID="Apple Development: user@example.com (TEAM_ID)"
   ```

3. Run `make` with these variables set

For detailed certificate setup instructions, see [Building from Source](#2.1).

**Sources:** [README.md:36-58]()

### Windows

Windows developers should use the `.bat` entry points ([make.bat](), [configure.bat]()) which handle Windows-specific path and environment setup. Python must be in the system PATH.

**Sources:** [make.bat:1-24](), [configure.bat:1-23]()

### FreeBSD

FreeBSD systems automatically delegate from BSD Make to GNU Make via [BSDmakefile](). Ensure GNU Make is installed as `gmake`.

**Sources:** [BSDmakefile:1-7]()

## Repository Organization

The Frida repository follows a modular structure:

| Directory/File | Purpose |
|----------------|---------|
| `subprojects/` | Git submodules for core components (frida-gum, frida-core, bindings) |
| `releng/` | Release engineering submodule (build system, tooling) |
| `build/` | Build output directory (created by build system) |
| `tools/` | Utility scripts (e.g., ensure-submodules.py) |
| `Makefile`, `configure` | Unix/Linux entry points |
| `make.bat`, `configure.bat` | Windows entry points |
| `BSDmakefile` | FreeBSD entry point |
| `.github/` | CI/CD workflows and automation scripts |

For detailed information about the project structure, see [Project Structure](#2.3).

## Next Steps

For developers working on Frida:

- **Building from Source** - See [Building from Source](#2.1) for detailed build instructions, configuration options, and platform-specific requirements.

- **Dependency Management** - See [Dependency Management](#2.2) for information about Git submodules, `.wrap` files, and the dependency resolution system.

- **Project Structure** - See [Project Structure](#2.3) for a comprehensive guide to the repository layout and organization.

- **CI/CD Pipeline** - See [CI/CD Pipeline](#4) for information about the continuous integration and release infrastructure.

- **Release Process** - See [Release Process](#4.3) for details on creating releases and managing versions across the multi-repository ecosystem.

**Sources:** [README.md:1-63]()

---

