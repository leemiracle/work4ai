<!-- source: DeepWiki mcp.deepwiki.com · repo frida/frida · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



This document provides an introduction to the Frida project, its purpose as a dynamic instrumentation toolkit, and a high-level summary of the repository structure and key components. This page serves as the entry point for understanding the Frida codebase organization.

For detailed information on building Frida from source, see [Building from Source](#2.1). For comprehensive platform support documentation, see [Supported Platforms](#1.3). For CI/CD infrastructure details, see [CI/CD Pipeline](#4).

## What is Frida?

Frida is a dynamic instrumentation toolkit designed for developers, reverse-engineers, and security researchers [README.md:3-4](). It enables runtime inspection and modification of application behavior across multiple platforms without requiring source code or recompilation. The toolkit provides programmatic access to process internals through multiple language bindings and a set of command-line utilities.

**Sources:** [README.md:3-4]()

## Repository Organization

The Frida repository follows a submodule-based architecture where the main repository at `https://github.com/frida/frida` serves as an orchestrator for multiple independent components. Each component is maintained as a separate Git repository and integrated as a submodule.

### Submodule Structure

```mermaid
graph TB
    subgraph "Main Repository"
        MAIN["frida/frida<br/>(Main Repository)"]
    end
    
    subgraph "Core Instrumentation"
        GUM["frida-gum<br/>subprojects/frida-gum"]
        CORE["frida-core<br/>subprojects/frida-core"]
    end
    
    subgraph "Language Bindings"
        PY["frida-python<br/>subprojects/frida-python"]
        NODE["frida-node<br/>subprojects/frida-node"]
        SWIFT["frida-swift<br/>subprojects/frida-swift"]
        CLR["frida-clr<br/>subprojects/frida-clr"]
        QML["frida-qml<br/>subprojects/frida-qml"]
        GO["frida-go<br/>subprojects/frida-go"]
    end
    
    subgraph "Utilities"
        TOOLS["frida-tools<br/>subprojects/frida-tools"]
    end
    
    subgraph "Build Infrastructure"
        RELENG["releng<br/>releng/"]
    end
    
    MAIN --> GUM
    MAIN --> CORE
    MAIN --> PY
    MAIN --> NODE
    MAIN --> SWIFT
    MAIN --> CLR
    MAIN --> QML
    MAIN --> GO
    MAIN --> TOOLS
    MAIN --> RELENG
```

**Diagram: Submodule Organization and Repository Locations**

The [.gitmodules:1-31]() file defines all submodule dependencies:

| Submodule | Path | Purpose |
|-----------|------|---------|
| `frida-gum` | `subprojects/frida-gum` | Low-level instrumentation library |
| `frida-core` | `subprojects/frida-core` | Core infrastructure and runtime components |
| `frida-python` | `subprojects/frida-python` | Python language bindings |
| `frida-node` | `subprojects/frida-node` | Node.js language bindings |
| `frida-swift` | `subprojects/frida-swift` | Swift language bindings |
| `frida-clr` | `subprojects/frida-clr` | .NET CLR language bindings |
| `frida-qml` | `subprojects/frida-qml` | Qt/QML language bindings |
| `frida-go` | `subprojects/frida-go` | Go language bindings |
| `frida-tools` | `subprojects/frida-tools` | CLI utilities and tools |
| `releng` | `releng/` | Release engineering and build tools |

**Sources:** [.gitmodules:1-31]()

## Core Components

### Instrumentation Libraries

**frida-gum** [.gitmodules:1-3]() provides the fundamental instrumentation engine, implementing low-level code manipulation, memory access, and hooking capabilities. It serves as the foundation for all higher-level Frida functionality.

**frida-core** [.gitmodules:4-6]() builds upon frida-gum to provide the core infrastructure, including:
- `frida-server`: Target device agent for remote instrumentation
- `frida-gadget`: Dynamic library for embedded instrumentation
- `frida-portal`: Portal service for network-based communication
- `frida-inject`: Injection utility for attaching to processes

For detailed information on these runtime components, see [Frida Server and Gadget](#3.4).

### Language Bindings

Frida provides programmatic access through multiple language bindings, each maintained as a separate submodule:

- **frida-python** [.gitmodules:7-9](): Python 3 bindings, distributed via PyPI
- **frida-node** [.gitmodules:10-12](): Node.js bindings, distributed via npm
- **frida-swift** [.gitmodules:13-15](): Swift language bindings for iOS/macOS development
- **frida-clr** [.gitmodules:16-18](): .NET CLR bindings for C# and other .NET languages
- **frida-qml** [.gitmodules:19-21](): Qt/QML bindings for Qt-based applications
- **frida-go** [.gitmodules:25-27](): Go language bindings

For comprehensive documentation of each binding, see [Language Bindings](#3.2).

### Command-Line Tools

The **frida-tools** [.gitmodules:22-24]() submodule provides CLI utilities for interactive use:

- `frida`: Interactive REPL for scripting and exploration
- `frida-ps`: List running processes
- `frida-ls-devices`: List available devices
- `frida-kill`: Terminate processes
- `frida-trace`: Function call tracing
- `frida-discover`: Protocol discovery and analysis

These tools require additional Python packages: `colorama`, `prompt-toolkit`, and `pygments` [README.md:34]().

For detailed CLI tools documentation, see [CLI Tools](#3.3).

### Release Engineering

The **releng** submodule [.gitmodules:28-30]() provides critical build and release infrastructure:
- Meson build system integration via `releng.meson_configure` and `releng.meson_make` Python modules
- Version management and release automation tools
- Shared build scripts and configurations used across all Frida components

This submodule is essential for the build process and must be initialized before compilation. For dependency management details, see [Dependency Management](#2.2).

**Sources:** [.gitmodules:1-31](), [README.md:29-34]()

## Installation and Distribution

### Distribution Channels

```mermaid
graph LR
    subgraph "Package Managers"
        PIP_TOOLS["pip install frida-tools"]
        PIP_FRIDA["pip install frida"]
        NPM["npm install frida"]
    end
    
    subgraph "Direct Downloads"
        GH_RELEASES["GitHub Releases<br/>github.com/frida/frida/releases"]
    end
    
    subgraph "Artifact Types"
        CLI_TOOLS["CLI Utilities<br/>(frida, frida-ps, etc.)"]
        PY_BINDINGS["Python Bindings<br/>(frida module)"]
        NODE_BINDINGS["Node.js Bindings<br/>(frida package)"]
        NATIVE_BINS["Native Binaries<br/>(platform-specific)"]
    end
    
    PIP_TOOLS --> CLI_TOOLS
    PIP_FRIDA --> PY_BINDINGS
    NPM --> NODE_BINDINGS
    GH_RELEASES --> NATIVE_BINS
    GH_RELEASES --> CLI_TOOLS
```

**Diagram: Installation Methods and Artifact Distribution**

### Prebuilt Binaries (Recommended)

Frida provides prebuilt binaries through multiple package managers [README.md:9-15]():

```bash
pip install frida-tools  # CLI tools
pip install frida        # Python bindings
npm install frida        # Node.js bindings
```

Pre-built binaries for all supported platforms are also available from the [releases page](https://github.com/frida/frida/releases) on GitHub [README.md:17-18]().

For comprehensive installation documentation, see [Installation](#1.2).

### Building from Source

For advanced users or contributors, Frida can be built from source [README.md:20-28]():

```bash
./configure --prefix=/custom/path  # Optional: specify installation prefix
make
```

The build process requires the `releng` submodule and uses Meson as the underlying build system. On Apple platforms (macOS, iOS, watchOS, tvOS), code-signing certificates must be configured via environment variables [README.md:36-58]():

```bash
export MACOS_CERTID="Apple Development: user@mail.com (XXXXXXXXXX)"
export IOS_CERTID="Apple Development: user@mail.com (XXXXXXXXXX)"
export WATCHOS_CERTID="Apple Development: user@mail.com (XXXXXXXXXX)"
export TVOS_CERTID="Apple Development: user@mail.com (XXXXXXXXXX)"
make
```

For detailed build instructions, see [Building from Source](#2.1).

**Sources:** [README.md:6-59]()

## Platform Support

Frida supports an extensive range of platforms and architectures:

| Platform Category | Platforms | Architectures |
|------------------|-----------|---------------|
| **Desktop** | Windows, macOS, Linux, FreeBSD | x86, x86_64, arm64, arm64e |
| **Mobile** | iOS, Android, watchOS, tvOS | arm64, arm64e, x86_64 (simulators) |
| **Embedded** | QNX | armeabi |

The build system produces over 30 distinct platform/architecture combinations, with separate builds for device and simulator targets on Apple platforms. Linux variants include both glibc and musl-based distributions, as well as big-endian architectures.

For a comprehensive platform coverage matrix, see [Supported Platforms](#1.3).

**Sources:** Based on CI/CD build matrix analysis from provided high-level diagrams

## Build System Overview

```mermaid
graph TB
    subgraph "Developer Interface"
        MAKE_CMD["make"]
        CONF_CMD["./configure"]
    end
    
    subgraph "Build Entry Points"
        MAKEFILE["Makefile"]
        CONFIGURE["configure script"]
    end
    
    subgraph "Dependency Management"
        ENSURE_SUB["tools/ensure-submodules.py"]
        GITMODULES[".gitmodules"]
    end
    
    subgraph "Build Backend"
        RELENG["releng submodule"]
        MESON["Meson Build System"]
    end
    
    subgraph "Build Artifacts"
        DEVKITS["Development Kits<br/>(frida-gum-devkit, frida-core-devkit)"]
        RUNTIME["Runtime Components<br/>(frida-server, frida-gadget)"]
        BINDINGS["Language Bindings<br/>(wheels, prebuilds, assemblies)"]
    end
    
    MAKE_CMD --> MAKEFILE
    CONF_CMD --> CONFIGURE
    
    MAKEFILE --> ENSURE_SUB
    CONFIGURE --> ENSURE_SUB
    
    ENSURE_SUB --> GITMODULES
    GITMODULES --> RELENG
    
    RELENG --> MESON
    
    MESON --> DEVKITS
    MESON --> RUNTIME
    MESON --> BINDINGS
```

**Diagram: Build System Flow from User Commands to Artifacts**

The build system uses a two-layer architecture:
1. **User-facing layer**: Traditional `make` and `./configure` commands [README.md:22-27]()
2. **Backend layer**: Meson build system accessed through the `releng` submodule

The `tools/ensure-submodules.py` script automatically initializes required submodules if they are missing, ensuring the build can proceed without manual Git submodule commands.

For detailed build system documentation, see [Building from Source](#2.1) and [Project Structure](#2.3).

**Sources:** [README.md:20-28](), [.gitmodules:1-31]()

## CI/CD Infrastructure

Frida employs a sophisticated continuous integration and delivery pipeline that manages:
- **Toolchain preparation**: Cross-compilation toolchains for Windows, macOS, and Linux
- **SDK building**: Platform-specific SDKs for all target platforms
- **Multi-platform builds**: Over 30 platform/architecture combinations
- **Packaging**: Creation of distributable archives and universal binaries
- **Publishing**: Automated release to PyPI, npm, GitHub Releases, and Debian repositories

The CI/CD system differentiates between production releases (triggered by Git tags) and development releases (triggered by main branch pushes), publishing to separate distribution channels.

For comprehensive CI/CD documentation, see [CI/CD Pipeline](#4) and its sub-sections.

**Sources:** Based on CI/CD analysis from provided high-level diagrams

## Development Workflow

Developers working on Frida should:

1. Clone the main repository with submodules
2. Configure build environment and code-signing (for Apple platforms)
3. Run `make` to build all components
4. Use the generated artifacts in the build directory

Contributors should familiarize themselves with:
- The submodule structure and dependency management ([Dependency Management](#2.2))
- The build system architecture ([Building from Source](#2.1))
- The release process ([Release Process](#4.3))

**Sources:** [README.md:1-63]()

## Additional Resources

- **Official Website**: [frida.re](https://frida.re/)
- **Documentation**: [frida.re/docs/home/](https://frida.re/docs/home/) [README.md:62]()
- **GitHub Repository**: [github.com/frida/frida](https://github.com/frida/frida)
- **Releases**: [github.com/frida/frida/releases](https://github.com/frida/frida/releases) [README.md:18]()

**Sources:** [README.md:62]()

---

